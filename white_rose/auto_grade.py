"""بوابة التدرج اللوني التلقائي (film.auto_grade).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``auto_grade_*`` في القلم الحي (هبطت على main بعد ``27a2fcc``
حتى ``3860dd5`` مؤقتًا): لقطة ثابتة تحت إضاءة مختلطة تحمل
صبغة لونية وتعريضًا خاطئًا قبل أي لوك إبداعي، فتُقاس اللقطة
فعلًا (تقدير مضيء shades-of-grey بمعيار Minkowski، وسيط
الإضاءة ونسبها المئوية، متوسط التشبع)، ويُحلّ تصحيح حقيقي
(مكاسب توازن أبيض كـCDL slope + تعريض EV + تباين وتشبع
لطيفان) في شكل الوصفة نفسها التي يخبزها ``film.grade_lut``،
ثم يُطبَّق على بكسلات اللقطة ويُعاد القياس: لا تشحن البوابة
إلا إذا زالت الصبغة وهبط الوسيط قرب الهدف وقلّ القصّ.
الفكرة والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي وبلا أي مسار مدفوع.

- :func:`auto_grade_measure` قياس حقيقي من البكسلات.
- :func:`auto_grade_correct` حلّ + تطبيق + إعادة قياس، مع
  هاش sha256 للوصفة؛ الوصفة تُغذّي grade_lut_compile كما هي.
- البوابة ``auto_grade_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, measured, accepted} بست
  ضمانات: إعلان، قياس كافٍ، وصفة في مديات سليمة، حيادية
  الصبغة، تعريض على الهدف بقصّ قليل، ومخرج مكتمل بهاش.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``auto_grade_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: الوحدة تقيس وتصحّح وتحكم على لقطة ثابتة فقط؛
خبز الوصفة في .cube قدرة ``film.grade_lut``، وتطبيقها على
الفيديو (ffmpeg lut3d) خطوة إنتاج خارجية، واللوك الإبداعي
يبقى قرار المالك.
"""

import hashlib
import json
import math

from . import grade_lut

CAPABILITY = "film.auto_grade"

AUTO_GRADE_GUARANTEES = (
    ("declared", "الفيلم واللقطة الثابتة المصدر مُعلنان"),
    ("measured", "بكسلات لقطة كافية قِيست فعلًا"),
    ("correction", "الوصفة داخل مديات التدرج السليمة"),
    ("neutrality", "الصبغة اللونية أُزيلت لا نُقلت"),
    ("exposure", "وسيط الإضاءة قرب الهدف وقصّ قليل"),
    ("output", "التصحيح اكتمل وهاش الوصفة مثبّت"),
)
AUTO_GRADE_STATUSES = ("completed", "failed")
MIN_SAMPLES = 100
TARGET_MID = 0.42
CAST_WARN = 0.04
CAST_MAX = 0.08
MEDIAN_WARN = (0.36, 0.48)
MEDIAN_MAX = (0.30, 0.55)
CLIP_WARN = 0.03
CLIP_MAX = 0.12
EV_MAX = 1.5
GAIN_RANGE = (0.5, 1.5)
_LUMA = (0.2126, 0.7152, 0.0722)  # Rec.709


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def _clean_pixels(pixels):
    out = []
    for pixel in pixels or []:
        try:
            out.append([min(1.0, max(0.0, float(pixel[i])))
                        for i in range(3)])
        except (TypeError, ValueError, IndexError):
            continue
    return out


def _percentile(sorted_values, q):
    if not sorted_values:
        return 0.0
    pos = q * (len(sorted_values) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    frac = pos - lo
    return sorted_values[lo] * (1.0 - frac) \
        + sorted_values[hi] * frac


def auto_grade_measure(pixels):
    """قِس لقطة: مضيء shades-of-grey (p=6)، صبغة القنوات،
    وسيط/مئويات الإضاءة ومتوسط التشبع — من البكسلات نفسها."""
    pixels = _clean_pixels(pixels)
    n = len(pixels)
    if n == 0:
        return {"samples": 0, "illuminant": [0.0, 0.0, 0.0],
                "cast": 0.0, "median_luma": 0.0,
                "p05_luma": 0.0, "p95_luma": 0.0,
                "mean_saturation": 0.0}
    norms = [(sum(p[i] ** 6 for p in pixels) / n) ** (1.0 / 6.0)
             for i in range(3)]
    grey = (norms[0] * norms[1] * norms[2]) ** (1.0 / 3.0) \
        if all(v > 0 for v in norms) else 0.0
    illuminant = [v / grey if grey else 0.0 for v in norms]
    cast = max(illuminant) - min(illuminant) if illuminant else 0.0
    lumas = sorted(sum(_LUMA[i] * p[i] for i in range(3))
                   for p in pixels)
    sats = [(max(p) - min(p)) / max(p) if max(p) > 0 else 0.0
            for p in pixels]
    return {"samples": n,
            "illuminant": [round(v, 6) for v in illuminant],
            "cast": round(cast, 6),
            "median_luma": round(_percentile(lumas, 0.5), 6),
            "p05_luma": round(_percentile(lumas, 0.05), 6),
            "p95_luma": round(_percentile(lumas, 0.95), 6),
            "mean_saturation": round(sum(sats) / n, 6)}


def _blend(value, strength):
    return 1.0 + (value - 1.0) * strength


def auto_grade_correct(pixels, target_mid=TARGET_MID,
                       strength=1.0):
    """حلّ التصحيح وطبّقه على بكسلات لقطة حقيقية.

    مكاسب التوازن الأبيض (مقلوب المضيء) تصبح CDL slope،
    وEV يرفع وسيط الإضاءة إلى ``target_mid``، والتباين يفتح
    انتشارًا مئويًا ضيقًا بلطف والتشبع ينزع نحو متوسط طبيعي
    — كلها ممزوجة بـ``strength`` نحو المحايد ومقصوصة لمديات
    grade-LUT السليمة، ثم إعادة قياس على المصحَّح. التعريض
    يُضبط مرة ثانية بعد أول تطبيق لأن التباين/التشبع يحرّكان
    الوسيط. الوصفة الناتجة تُغذّي grade_lut_compile كما هي.
    """
    pixels = _clean_pixels(pixels)
    before = auto_grade_measure(pixels)
    strength = min(1.0, max(0.0, float(strength)))
    target_mid = min(0.6, max(0.25, float(target_mid)))
    gains = []
    for v in before["illuminant"]:
        gain = 1.0 / v if v > 0 else 1.0
        gain = min(GAIN_RANGE[1], max(GAIN_RANGE[0], gain))
        gains.append(_blend(gain, strength))
    median = before["median_luma"]
    ev = math.log2(target_mid / median) if median > 0 else 0.0
    ev = min(EV_MAX, max(-EV_MAX, ev)) * strength
    spread = before["p95_luma"] - before["p05_luma"]
    contrast = 0.75 / spread if spread > 0 else 1.0
    contrast = _blend(min(1.20, max(0.90, contrast)), strength)
    sat = before["mean_saturation"]
    saturation = 0.35 / sat if sat > 0 else 1.0
    saturation = _blend(min(1.20, max(0.85, saturation)),
                        strength)
    recipe = {"exposure_ev": round(ev, 6),
              "contrast": round(contrast, 6),
              "saturation": round(saturation, 6),
              "temperature": 0.0, "tint": 0.0,
              "slope": [round(g, 6) for g in gains],
              "offset": [0.0, 0.0, 0.0],
              "power": [1.0, 1.0, 1.0]}
    corrected, clipped, after = [], 0, before
    for attempt in range(2):
        corrected, clipped = [], 0
        for pixel in pixels:
            raw = grade_lut.grade_lut_pixel(pixel, recipe)
            if any(v < 0.0 or v > 1.0 for v in raw):
                clipped += 1
            corrected.append([min(1.0, max(0.0, v)) for v in raw])
        after = auto_grade_measure(corrected)
        median_after = after["median_luma"]
        if median_after <= 0 or attempt == 1:
            break
        trim = math.log2(target_mid / median_after)
        recipe["exposure_ev"] = round(min(
            EV_MAX, max(-EV_MAX, recipe["exposure_ev"]
                        + trim * strength)), 6)
    n = len(pixels) or 1
    return {"status": "completed" if pixels else "failed",
            "samples": len(pixels),
            "target_mid": target_mid,
            "strength": strength,
            "recipe": recipe,
            "before": before, "after": after,
            "cast_before": before["cast"],
            "cast_after": after["cast"],
            "median_before": before["median_luma"],
            "median_after": after["median_luma"],
            "clipped_share": round(clipped / n, 6),
            "sha256": hashlib.sha256(json.dumps(
                recipe, sort_keys=True).encode(
                    "utf-8")).hexdigest()}


def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    recipe = grade_lut.normalise_recipe(measured.get("recipe"))
    facts = {"samples": measured.get("samples"),
             "strength": measured.get("strength"),
             "target_mid": measured.get("target_mid"),
             "cast_before": measured.get("cast_before"),
             "cast_after": measured.get("cast_after"),
             "median_before": measured.get("median_before"),
             "median_after": measured.get("median_after"),
             "clipped_share": measured.get("clipped_share"),
             "recipe": recipe,
             "sha256": measured.get("sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("auto-grade-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("still", "") or "").strip():
        add("auto-grade-source-undeclared", "error",
            "source still not declared",
            "declare source.still", "declared")
        complete = False
    samples = measured.get("samples")
    if not isinstance(samples, int) \
            or isinstance(samples, bool) \
            or samples < MIN_SAMPLES:
        add("auto-grade-too-few-samples", "error",
            "only %r still pixels measured (min %d)"
            % (samples, MIN_SAMPLES),
            "measure a real still, not a handful of pixels",
            "measured")
        complete = False
    strength = measured.get("strength")
    if not _num(strength) or not 0.0 < strength <= 1.0:
        add("auto-grade-strength-invalid", "error",
            "strength %r is not in (0, 1]" % (strength,),
            "blend the correction with strength in (0, 1]",
            "correction")
    for key, (low, high) in grade_lut.GRADE_LUT_RANGES.items():
        if not low <= recipe[key] <= high:
            add("auto-grade-recipe-out-of-range", "error",
                "%s %.3f outside %.2f..%.2f"
                % (key, recipe[key], low, high),
                "keep the correction in the sane range",
                "correction")
    if any(not GAIN_RANGE[0] <= v <= GAIN_RANGE[1]
           for v in recipe["slope"]):
        add("auto-grade-gain-out-of-range", "error",
            "white-balance gains %r outside %.2f..%.2f"
            % (recipe["slope"], GAIN_RANGE[0], GAIN_RANGE[1]),
            "a gain that large is a lighting problem, "
            "not a grade", "correction")
    cast_before = measured.get("cast_before")
    cast_after = measured.get("cast_after")
    if _num(cast_after) and cast_after > CAST_MAX:
        add("auto-grade-cast-remains", "error",
            "cast %.3f remains after correction (max %.2f)"
            % (cast_after, CAST_MAX),
            "the illuminant estimate did not neutralise",
            "neutrality")
    elif _num(cast_after) and cast_after > CAST_WARN:
        add("auto-grade-cast-warn", "warning",
            "cast %.3f remains after correction" % cast_after,
            "check skin tones on the still", "neutrality")
    if _num(cast_before) and _num(cast_after) \
            and cast_before > CAST_WARN \
            and cast_after >= cast_before:
        add("auto-grade-cast-not-improved", "error",
            "cast %.3f -> %.3f: correction made it no better"
            % (cast_before, cast_after),
            "re-measure; do not ship a correction that "
            "does not correct", "neutrality")
    median_after = measured.get("median_after")
    if _num(median_after):
        if not MEDIAN_MAX[0] <= median_after <= MEDIAN_MAX[1]:
            add("auto-grade-median-off-target", "error",
                "median luma %.3f after correction "
                "(allowed %.2f..%.2f)"
                % (median_after, MEDIAN_MAX[0], MEDIAN_MAX[1]),
                "exposure did not land; re-solve EV",
                "exposure")
        elif not MEDIAN_WARN[0] <= median_after <= MEDIAN_WARN[1]:
            add("auto-grade-median-warn", "warning",
                "median luma %.3f after correction"
                % median_after,
                "close to target, check the still", "exposure")
    clipped = measured.get("clipped_share")
    if _num(clipped) and clipped > CLIP_MAX:
        add("auto-grade-clipping-high", "error",
            "%.1f%% of still pixels clip (max %.0f%%)"
            % (clipped * 100, CLIP_MAX * 100),
            "lower strength or target_mid", "exposure")
    elif _num(clipped) and clipped > CLIP_WARN:
        add("auto-grade-clipping-warn", "warning",
            "%.1f%% of still pixels clip" % (clipped * 100),
            "check highlights/shadows on the still",
            "exposure")
    if not str(measured.get("sha256", "") or "").strip():
        add("auto-grade-sha-missing", "error",
            "no sha256 pinned for the recipe",
            "pin the correction recipe hash", "output")
        complete = False
    status = measured.get("status")
    if status not in AUTO_GRADE_STATUSES:
        add("auto-grade-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("auto-grade-output-failed", "error",
            "the auto-grade job failed",
            "fix the job before shipping", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "auto-grade-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "auto-grade-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("auto grade bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    measured = dict(bundle.get("measured") or {})
    return {"film": {"name": film.get("name")},
            "source": {"still": source.get("still")},
            "measured": measured, "accepted": accepted}


def auto_grade_plan(bundle):
    """خطط لبوابة التدرج التلقائي للقطة واحدة.

    ``bundle`` هو {film{name}, source{still},
    measured: ناتج auto_grade_correct, accepted[]}.
    ``auto_grade_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (صبغة مزالة، وسيط على الهدف، قصّ قليل، وصفة سليمة
    ومهشّمة، جاهزة للخبز عبر grade_lut_compile).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "auto_grade", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "auto_grade_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "auto_grade_verified": verified,
        "facts": facts})
    return normalised


def auto_grade_check(plan):
    """تحقق من قاموس auto_grade_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "auto_grade":
        raise ValueError("not an auto_grade_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "auto_grade_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "auto_grade_verified": verified,
            "facts": facts,
            "coverage": auto_grade_coverage()}


def auto_grade_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل تصحيح واحد."""
    result = auto_grade_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = auto_grade_text(plan)
    return result


def auto_grade_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = auto_grade_check(plan)
    lines = ["auto_grade: %d error(s), %d warning(s), "
             "auto_grade_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["auto_grade_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def auto_grade_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم واللقطة مُعلنان"),
        ("measured", "covered", "مضيء shades-of-grey وإضاءة"),
        ("correction", "covered", "مكاسب/EV/تباين/تشبع محلولة"),
        ("neutrality", "covered", "الصبغة تُعاد قياسها بعد التصحيح"),
        ("exposure", "covered", "الوسيط والقصّ يُعاد قياسهما"),
        ("output", "covered", "هاش الوصفة مثبّت"),
        ("bake", "covered", "الوصفة تُغذّي grade_lut_compile"),
        ("look", "new", "اللوك الإبداعي يبقى قرار المالك"),
    ]
    return {"total": len(AUTO_GRADE_GUARANTEES),
            "enforced": len(AUTO_GRADE_GUARANTEES),
            "guarantees": [g[0] for g in AUTO_GRADE_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {pixels[], strength?, target_mid?, film,
    source} فيُقاس ويُصحَّح ويُعاد القياس هنا (mode:
    "correct")؛ بلا قياس وبلا بكسلات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("auto_grade needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        pixels = bundle.get("pixels")
        if not isinstance(pixels, list) or not pixels:
            raise ValueError(
                "auto_grade needs measured, or pixels")
        bundle["measured"] = auto_grade_correct(
            pixels,
            target_mid=bundle.get("target_mid") or TARGET_MID,
            strength=bundle.get("strength")
            if _num(bundle.get("strength")) else 1.0)
        mode = "correct"
    report = auto_grade_report(auto_grade_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التدرج اللوني التلقائي: قِس لقطة ثابتة "
        "(مضيء shades-of-grey ووسيط إضاءة وتشبع)، وحلّ "
        "مكاسب توازن أبيض وتعريضًا وتباينًا وتشبعًا في وصفة "
        "grade-LUT، وطبّقها وأعد القياس، واحكم على الإعلان "
        "والقياس والوصفة والحيادية والتعريض والهاش",
        "film{name}, source{still}, measured? | "
        "pixels[] + strength? + target_mid?, accepted?"),
}
