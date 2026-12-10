"""بوابة تحويل التدرج اللوني إلى LUT (film.grade_lut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``grade_lut_*`` في القلم الحي (هبطت على main بعد ``7ba084c``
حتى ``27a2fcc``): تدرج لوني يُحكم عليه على لقطة ثابتة واحدة
يجب أن يطبَّق identically على كل إطار، فتُخبز العمليات
البكسلية في جدول ``.cube`` ثلاثي حتمي (33³ افتراضيًا) يطبّقه
ffmpeg (lut3d) إطارًا بعد إطار. الفكرة والعتبات مدروسة؛ الكود
هنا من الصفر بمكتبة قياسية فقط، بلا استيراد من القلم وبلا نسخ
حرفي وبلا أي مسار مدفوع/بريستات خارجية.

- :func:`grade_lut_pixel` التدرج المباشر لبكسل واحد (تعريض،
  توازن أبيض، تباين حول الرمادي الأوسط، تشبع حول إضاءة
  Rec.709، ثم ASC-CDL slope/offset/power) بلا قصّ.
- :func:`grade_lut_compile` يخبز الوصفة فعلًا في شبكة
  ``size³`` ونص ``.cube`` بهاش sha256، ويقيس نعومة الشبكة
  ورتابة منحنى الرمادي من الشبكة نفسها.
- :func:`grade_lut_parse` يعيد قراءة ``.cube``،
  و:func:`grade_lut_apply` يعاين الشبكة ثلاثي الخطية،
  و:func:`grade_lut_measure` يبرهن على بكسلات لقطة حقيقية:
  خطأ التطبيق مقابل التدرج المباشر ونسبة القصّ.
- البوابة ``grade_lut_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source, measured, accepted} بست ضمانات:
  إعلان الفيلم واللوك واللقطة، سلامة مدى كل مقبض وCDL، اكتمال
  الشبكة وقابلية إعادة قراءتها، وفاء LUT للتدرج على اللقطة،
  أمان القصّ ورتابة الرمادي، واكتمال الخبز بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده
  يسحب ``grade_lut_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تخبز وتحكم فقط؛ تطبيق LUT على الفيديو نفسه
(ffmpeg lut3d) خطوة إنتاج خارجية لا تنفذها الوردة هنا.
"""

import hashlib

CAPABILITY = "film.grade_lut"

GRADE_LUT_GUARANTEES = (
    ("declared", "الفيلم واسم اللوك واللقطة الثابتة مُعلنة"),
    ("recipe", "كل مقبض تدرج وCDL داخل مداه السليم"),
    ("lattice", "الشبكة size³ كاملة و.cube يُعاد قراءته نظيفًا"),
    ("fidelity", "LUT يعيد إنتاج التدرج المباشر على البكسلات"),
    ("safety", "قصّ قليل ومنحنى رمادي رتيب وشبكة ناعمة"),
    ("output", "الخبز اكتمل والهاش مثبّت"),
)
GRADE_LUT_STATUSES = ("completed", "failed")
GRADE_LUT_SIZES = (17, 33, 65)
GRADE_LUT_DEFAULT_SIZE = 33
# مديات وعتبات مدروسة من بوابة القلم (grade-to-LUT gate):
GRADE_LUT_RANGES = {
    "exposure_ev": (-2.0, 2.0),
    "contrast": (0.5, 1.5),
    "saturation": (0.0, 2.0),
    "temperature": (-1.0, 1.0),
    "tint": (-1.0, 1.0),
}
CDL_RANGES = {"slope": (0.5, 1.5), "offset": (-0.2, 0.2),
              "power": (0.5, 2.0)}
MEAN_ERR_WARN = 0.002
MEAN_ERR_MAX = 0.008
MAX_ERR_WARN = 0.02
MAX_ERR_MAX = 0.05
CLIP_WARN = 0.03
CLIP_MAX = 0.12
STEP_WARN = 0.09
STEP_MAX = 0.16
GREY_DROP_MAX = 0.01
_LUMA = (0.2126, 0.7152, 0.0722)  # Rec.709


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def normalise_recipe(recipe):
    """وصفة كاملة بقيم افتراضية محايدة؛ غير الرقمي يُهمل."""
    recipe = recipe if isinstance(recipe, dict) else {}
    out = {"exposure_ev": 0.0, "contrast": 1.0,
           "saturation": 1.0, "temperature": 0.0, "tint": 0.0,
           "slope": [1.0, 1.0, 1.0], "offset": [0.0, 0.0, 0.0],
           "power": [1.0, 1.0, 1.0]}
    for key in GRADE_LUT_RANGES:
        if _num(recipe.get(key)):
            out[key] = float(recipe[key])
    for key in CDL_RANGES:
        value = recipe.get(key)
        if isinstance(value, (list, tuple)) and len(value) == 3 \
                and all(_num(v) for v in value):
            out[key] = [float(v) for v in value]
    return out


def grade_lut_pixel(pixel, recipe):
    """التدرج المباشر لبكسل [r,g,b] في 0..1، بلا قصّ للمخرجات."""
    r = normalise_recipe(recipe)
    ev = 2.0 ** r["exposure_ev"]
    gains = (ev * (1.0 + 0.12 * r["temperature"]),
             ev * (1.0 + 0.06 * r["tint"]),
             ev * (1.0 - 0.12 * r["temperature"]))
    x = [float(pixel[i]) * gains[i] for i in range(3)]
    x = [(v - 0.5) * r["contrast"] + 0.5 for v in x]
    luma = sum(_LUMA[i] * x[i] for i in range(3))
    x = [luma + (v - luma) * r["saturation"] for v in x]
    out = []
    for i in range(3):
        v = x[i] * r["slope"][i] + r["offset"][i]
        power = r["power"][i]
        if power != 1.0:
            v = abs(v) ** power * (1.0 if v >= 0 else -1.0)
        out.append(v)
    return out


def _clamp01(values):
    return [min(1.0, max(0.0, v)) for v in values]


def grade_lut_compile(recipe, size=GRADE_LUT_DEFAULT_SIZE,
                      title="white-rose-grade"):
    """اخبز الوصفة في LUT ‏.cube (الأحمر أسرع، الأزرق أبطأ).

    يعيد نص cube والشبكة والعدد والهاش وأكبر خطوة جار وأسوأ
    هبوط في منحنى الرمادي — كلها مقاسة من الشبكة المخبوزة.
    """
    size = int(size)
    if size not in GRADE_LUT_SIZES:
        raise ValueError("LUT size must be one of %r"
                         % (GRADE_LUT_SIZES,))
    r = normalise_recipe(recipe)
    denom = size - 1
    entries = [
        _clamp01(grade_lut_pixel(
            (ri / denom, gi / denom, bi / denom), r))
        for bi in range(size)
        for gi in range(size)
        for ri in range(size)]
    lines = ['TITLE "%s"' % str(title).replace('"', "'"),
             "LUT_3D_SIZE %d" % size,
             "DOMAIN_MIN 0.0 0.0 0.0",
             "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += ["%.6f %.6f %.6f" % tuple(e) for e in entries]
    cube = "\n".join(lines) + "\n"
    max_step = 0.0
    for idx, entry in enumerate(entries):
        if idx % size + 1 < size:
            nxt = entries[idx + 1]
            max_step = max(max_step, max(
                abs(nxt[i] - entry[i]) for i in range(3)))
    ramp = []
    for i in range(size):
        e = entries[i * size * size + i * size + i]
        ramp.append(sum(_LUMA[c] * e[c] for c in range(3)))
    worst_drop = max(
        [ramp[i - 1] - ramp[i] for i in range(1, size)] or [0.0])
    return {"status": "completed", "title": str(title),
            "size": size, "recipe": r, "entries": entries,
            "entry_count": len(entries), "cube": cube,
            "sha256": hashlib.sha256(
                cube.encode("utf-8")).hexdigest(),
            "max_step": round(max_step, 6),
            "grey_worst_drop": round(worst_drop, 6),
            "black": [round(v, 6) for v in entries[0]],
            "white": [round(v, 6) for v in entries[-1]]}


def grade_lut_parse(cube):
    """أعد قراءة نص .cube: الحجم والعنوان والمداخل والأخطاء."""
    size, title, entries, errors = None, "", [], []
    for raw in str(cube or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head = line.split(None, 1)[0].upper()
        if head == "TITLE":
            title = line[5:].strip().strip('"')
        elif head == "LUT_3D_SIZE":
            try:
                size = int(line.split()[1])
            except (IndexError, ValueError):
                errors.append("bad LUT_3D_SIZE line")
        elif head in ("DOMAIN_MIN", "DOMAIN_MAX", "LUT_1D_SIZE",
                      "LUT_1D_INPUT_RANGE", "LUT_3D_INPUT_RANGE"):
            continue
        else:
            parts = line.split()
            try:
                if len(parts) != 3:
                    raise ValueError
                entries.append([float(p) for p in parts])
            except ValueError:
                errors.append("bad entry line %r" % line[:40])
    if size is None:
        errors.append("LUT_3D_SIZE missing")
    elif len(entries) != size ** 3:
        errors.append("entries %d != %d^3" % (len(entries), size))
    return {"size": size, "title": title, "entries": entries,
            "entry_count": len(entries), "errors": errors}


def grade_lut_apply(entries, size, pixels):
    """عاين الشبكة ثلاثي الخطية لكل بكسل؛ المخرجات مقصوصة 0..1."""
    size = int(size)
    out = []
    for pixel in pixels or []:
        pos = [min(1.0, max(0.0, float(pixel[i]))) * (size - 1)
               for i in range(3)]
        lo = [min(size - 2, int(v)) for v in pos]
        fr = [pos[i] - lo[i] for i in range(3)]
        acc = [0.0, 0.0, 0.0]
        for db in (0, 1):
            for dg in (0, 1):
                for dr in (0, 1):
                    weight = ((fr[0] if dr else 1.0 - fr[0])
                              * (fr[1] if dg else 1.0 - fr[1])
                              * (fr[2] if db else 1.0 - fr[2]))
                    entry = entries[(lo[2] + db) * size * size
                                    + (lo[1] + dg) * size
                                    + lo[0] + dr]
                    for i in range(3):
                        acc[i] += weight * float(entry[i])
        out.append(_clamp01(acc))
    return out


def grade_lut_measure(compiled, pixels):
    """ابرِهن LUT مخبوزًا على بكسلات لقطة: خطأ التطبيق مقابل
    التدرج المباشر، نسبة القصّ، ومتوسط الإزاحة عن الأصل."""
    pixels = [[float(v) for v in p] for p in (pixels or [])]
    graded = grade_lut_apply(compiled["entries"],
                             compiled["size"], pixels)
    errors, clipped, shift = [], 0, 0.0
    for pixel, via_lut in zip(pixels, graded):
        direct_raw = grade_lut_pixel(pixel, compiled["recipe"])
        if any(v < 0.0 or v > 1.0 for v in direct_raw):
            clipped += 1
        direct = _clamp01(direct_raw)
        errors.append(max(abs(via_lut[i] - direct[i])
                          for i in range(3)))
        shift += sum(abs(via_lut[i] - pixel[i])
                     for i in range(3)) / 3.0
    n = len(pixels) or 1
    return {"samples": len(pixels),
            "mean_apply_error": round(sum(errors) / n, 6),
            "max_apply_error": round(
                max(errors) if errors else 0.0, 6),
            "clipped_share": round(clipped / n, 6),
            "mean_shift": round(shift / n, 6)}


def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    recipe = normalise_recipe(measured.get("recipe"))
    size = measured.get("size")
    size = size if isinstance(size, int) \
        and not isinstance(size, bool) else 0
    facts = {"size": size,
             "entry_count": measured.get("entry_count"),
             "samples": measured.get("samples"),
             "mean_apply_error": measured.get("mean_apply_error"),
             "max_apply_error": measured.get("max_apply_error"),
             "clipped_share": measured.get("clipped_share"),
             "mean_shift": measured.get("mean_shift"),
             "max_step": measured.get("max_step"),
             "grey_worst_drop": measured.get("grey_worst_drop"),
             "sha256": measured.get("sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("grade-lut-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("look", "") or "").strip() \
            or not str(source.get("still", "") or "").strip():
        add("grade-lut-source-undeclared", "error",
            "look name / test still not declared",
            "declare source.look and source.still", "declared")
        complete = False
    for key, (low, high) in GRADE_LUT_RANGES.items():
        if not low <= recipe[key] <= high:
            add("grade-lut-recipe-out-of-range", "error",
                "%s %.3f outside %.2f..%.2f"
                % (key, recipe[key], low, high),
                "keep grade knobs in the sane range", "recipe")
    for key, (low, high) in CDL_RANGES.items():
        if any(not low <= v <= high for v in recipe[key]):
            add("grade-lut-recipe-out-of-range", "error",
                "CDL %s %r outside %.2f..%.2f"
                % (key, recipe[key], low, high),
                "keep CDL terms in the sane range", "recipe")
    if size not in GRADE_LUT_SIZES:
        add("grade-lut-size-invalid", "error",
            "LUT size %r is not one of %r" % (size, GRADE_LUT_SIZES),
            "bake at 17, 33 or 65", "lattice")
        complete = False
    elif measured.get("entry_count") != size ** 3:
        add("grade-lut-entry-count", "error",
            "entries %r != %d^3"
            % (measured.get("entry_count"), size),
            "the lattice must be complete", "lattice")
    parse_errors = measured.get("parse_errors")
    if isinstance(parse_errors, list) and parse_errors:
        add("grade-lut-parse-errors", "error",
            ".cube re-parse raised %d error(s): %s"
            % (len(parse_errors), parse_errors[0]),
            "ship a .cube ffmpeg can read", "lattice")
    samples = measured.get("samples")
    if not isinstance(samples, int) or samples <= 0:
        add("grade-lut-no-still-probe", "error",
            "no still pixels probed",
            "probe the LUT on a real still first", "fidelity")
        complete = False
    mean_err = measured.get("mean_apply_error")
    if _num(mean_err) and mean_err > MEAN_ERR_MAX:
        add("grade-lut-apply-error-high", "error",
            "mean apply error %.5f (max %.5f)"
            % (mean_err, MEAN_ERR_MAX),
            "bake a finer lattice or soften the grade", "fidelity")
    elif _num(mean_err) and mean_err > MEAN_ERR_WARN:
        add("grade-lut-apply-error-warn", "warning",
            "mean apply error %.5f" % mean_err,
            "check banding on the still", "fidelity")
    max_err = measured.get("max_apply_error")
    if _num(max_err) and max_err > MAX_ERR_MAX:
        add("grade-lut-apply-peak-high", "error",
            "peak apply error %.5f (max %.5f)"
            % (max_err, MAX_ERR_MAX),
            "a colour is landing far from the grade", "fidelity")
    elif _num(max_err) and max_err > MAX_ERR_WARN:
        add("grade-lut-apply-peak-warn", "warning",
            "peak apply error %.5f" % max_err,
            "inspect the worst colour on the still", "fidelity")
    clipped = measured.get("clipped_share")
    if _num(clipped) and clipped > CLIP_MAX:
        add("grade-lut-clipping-high", "error",
            "%.1f%% of still pixels clip (max %.0f%%)"
            % (clipped * 100, CLIP_MAX * 100),
            "pull exposure/contrast back", "safety")
    elif _num(clipped) and clipped > CLIP_WARN:
        add("grade-lut-clipping-warn", "warning",
            "%.1f%% of still pixels clip" % (clipped * 100),
            "check highlights/shadows on the still", "safety")
    drop = measured.get("grey_worst_drop")
    if _num(drop) and drop > GREY_DROP_MAX:
        add("grade-lut-grey-nonmonotonic", "error",
            "grey ramp drops %.4f (tones would invert)" % drop,
            "fix slope/power so greys stay ordered", "safety")
    step = measured.get("max_step")
    if _num(step) and step > STEP_MAX:
        add("grade-lut-lattice-rough", "error",
            "largest lattice step %.4f (max %.2f)"
            % (step, STEP_MAX),
            "the grade is too steep for the lattice", "safety")
    elif _num(step) and step > STEP_WARN:
        add("grade-lut-lattice-rough-warn", "warning",
            "largest lattice step %.4f" % step,
            "watch for banding", "safety")
    if not str(measured.get("sha256", "") or "").strip():
        add("grade-lut-sha-missing", "error",
            "no sha256 pinned for the .cube",
            "pin the baked file hash", "output")
        complete = False
    status = measured.get("status")
    if status not in GRADE_LUT_STATUSES:
        add("grade-lut-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("grade-lut-output-failed", "error",
            "the LUT compile job failed",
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
                "code": "grade-lut-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no reason"
                           % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "grade-lut-accept-unknown-code",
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
        raise ValueError("grade lut bundle must be a dict")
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
    # نص cube والشبكة خارج قاموس الخطة؛ الهاش يثبّتهما.
    measured.pop("cube", None)
    measured.pop("entries", None)
    return {"film": {"name": film.get("name")},
            "source": {"look": source.get("look"),
                       "still": source.get("still")},
            "measured": measured, "accepted": accepted}


def grade_lut_plan(bundle):
    """خطط لبوابة grade-to-LUT للوك واحد.

    ``bundle`` هو {film{name}, source{look, still},
    measured: ناتج grade_lut_compile مدمجًا مع برهان
    grade_lut_measure وparse_errors, accepted[]}.
    ``grade_lut_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (وصفة سليمة، شبكة كاملة قابلة للقراءة، LUT يعيد التدرج
    على اللقطة، قصّ قليل، رمادي رتيب، هاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "grade_lut", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "grade_lut_ready": errors == 0 and complete and verified,
        "complete": complete, "grade_lut_verified": verified,
        "facts": facts})
    return normalised


def grade_lut_check(plan):
    """تحقق من قاموس grade_lut_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) or plan.get("kind") != "grade_lut":
        raise ValueError("not a grade_lut_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "grade_lut_ready": errors == 0 and complete and verified,
            "complete": complete, "grade_lut_verified": verified,
            "facts": facts, "coverage": grade_lut_coverage()}


def grade_lut_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل LUT واحد."""
    result = grade_lut_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = grade_lut_text(plan)
    return result


def grade_lut_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = grade_lut_check(plan)
    lines = ["grade_lut: %d error(s), %d warning(s), "
             "grade_lut_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["grade_lut_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def grade_lut_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم واللوك واللقطة مُعلنة"),
        ("recipe", "covered", "المقابض وCDL في مديات سليمة"),
        ("lattice", "covered", "size³ وcube يُعاد قراءته"),
        ("fidelity", "covered", "خطأ التطبيق مقابل التدرج"),
        ("safety", "covered", "القصّ ورتابة الرمادي"),
        ("output", "covered", "هاش مثبّت وشغل مكتمل"),
        ("bake", "covered", "grade_lut_compile يكتب .cube"),
        ("apply", "new", "ffmpeg lut3d يطبّقه إطارًا إطارًا"),
    ]
    return {"total": len(GRADE_LUT_GUARANTEES),
            "enforced": len(GRADE_LUT_GUARANTEES),
            "guarantees": [g[0] for g in GRADE_LUT_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {recipe, pixels[], size?, title?, film,
    source} فيُخبز LUT ويُبرهن على البكسلات هنا (mode: "bake")؛
    بلا قياس وبلا وصفة/بكسلات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("grade_lut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    cube = None
    if not isinstance(bundle.get("measured"), dict):
        recipe = bundle.get("recipe")
        pixels = bundle.get("pixels")
        if not isinstance(recipe, dict) \
                or not isinstance(pixels, list) or not pixels:
            raise ValueError(
                "grade_lut needs measured, or recipe + pixels")
        compiled = grade_lut_compile(
            recipe, size=bundle.get("size")
            or GRADE_LUT_DEFAULT_SIZE,
            title=bundle.get("title") or "white-rose-grade")
        measured = {k: v for k, v in compiled.items()
                    if k not in ("cube", "entries")}
        measured.update(grade_lut_measure(compiled, pixels))
        measured["parse_errors"] = \
            grade_lut_parse(compiled["cube"])["errors"]
        bundle["measured"] = measured
        cube = compiled["cube"]
        mode = "bake"
    report = grade_lut_report(grade_lut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if cube is not None:
        # نص cube نفسه مخرج مفيد جاهز للحفظ/ffmpeg:
        report["cube"] = cube
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تحويل التدرج اللوني إلى LUT: اخبز وصفة تعريض/"
        "توازن أبيض/تباين/تشبع/CDL في .cube حتمي 33³، وأعد "
        "قراءته وابرِهنه على بكسلات لقطة حقيقية، واحكم على "
        "الإعلان والوصفة والشبكة والوفاء والأمان والهاش",
        "film{name}, source{look,still}, measured? | "
        "recipe{} + pixels[] + size?, accepted?"),
}
