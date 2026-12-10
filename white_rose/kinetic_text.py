"""بوابة النص الحركي المُعيَّن إطارًا بإطار (film.kinetic_text).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``kinetic_text_sample`` و``kinetic_text_*`` في القلم الحي
(هبطت على main بعد ``3fb9d7f`` حتى ``9f24d00``): بوابات
التوقيت تتحقق من توقيتات الكلمات لكن لا شيء كان يُعيّن
الحركة نفسها. هنا تتحول كلمات كاملة موقّتة إلى تحويلات
لكل إطار (شفافية وصعود وتكبير الكلمة النشطة) بثابت
«التشكيل مرة واحدة»: سلسلة الكلمة مطابقة بايتًا ببايت في
كل إطار ولا تُقسَّم حرفًا حرفًا أبدًا (التقسيم يكسر ربط
العربية)، وتُقاس قفزات إطار-لإطار قياسًا فلا تقفز الحركة
قفزًا مفاجئًا. الفكرة والعتبات مدروسة من القلم؛ الكود هنا
من الصفر بمكتبة قياسية فقط، بلا استيراد من القلم وبلا
نسخ حرفي.

الفرق عن القائم: ``text.kinetic_words`` يجعل كل كلمة تعمل
ما تقوله معنويًا على شبكة نبضات (يسقط/يدور/يكبر)، و
``film.lyric_anchor`` يصنع التوقيتات؛ هذه الوحدة تُعيّن
حركة دخول/تأكيد/خروج كلمات كاملة موقّتة أصلًا إطارًا
بإطار وتحكم على نعومتها قبل الرسم، فتغذّي راسم sprites
كلمات لاحقًا.

- :func:`kinetic_text_sample` عيّنة إطارات {frame, t,
  words[{word, index, visible, active, opacity, dy_px,
  scale}]} + حقائق مقاسة (عدد الإطارات، أقصى قفزات صعود/
  شفافية/تكبير، أقصى تكبير، إطارات نشطة، shaped_once)
  مثبّتة بهاش sha256 للإطارات.
- البوابة ``kinetic_text_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{words, timings}, measured,
  accepted} بست ضمانات: إعلان، توقيت مرتب سليم، تشكيل
  كامل حرفي في كل إطار، حركة بلا قفز، تأكيد الكلمة
  النشطة ثم استقرارها، ومخرج مكتمل بهاش. الإعفاءات
  ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``kinetic_text_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تُعيّن وتحكم؛ رسم sprites الكلمات وتركيبها
على اللقطة خطوة لاحقة خارجها، والتوقيتات يجب أن تأتي من
نص موقّت حقيقي لا تقسيمًا متساويًا.
"""

import hashlib
import json
import math

CAPABILITY = "film.kinetic_text"

KINETIC_TEXT_GUARANTEES = (
    ("declared", "الفيلم والكلمات ومصدر التوقيت مُعلنة"),
    ("timing", "الكلمات مرتبة ومددها وfps سليمة"),
    ("shaped", "كلمات كاملة حرفية في كل إطار"),
    ("motion", "قفزات الإطارات محدودة بلا قفز مفاجئ"),
    ("emphasis", "الكلمة النشطة مؤكدة ثم تستقر"),
    ("output", "العيّنة اكتملت وهاشها مثبّت"),
)
KINETIC_TEXT_STATUSES = ("completed", "failed")
DY_JUMP_WARN_PX = 10.0
DY_JUMP_MAX_PX = 18.0
OPACITY_JUMP_WARN = 0.35
OPACITY_JUMP_MAX = 0.50
SCALE_MIN = 1.05
SCALE_MAX = 1.25
SETTLE_S = 0.18


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(value)


def _frames_hash(frames):
    canonical = json.dumps(frames, sort_keys=True,
                           separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _ease_out_cubic(u):
    u = min(1.0, max(0.0, u))
    return 1.0 - (1.0 - u) ** 3


def _parse_words(words):
    rows = []
    for entry in words or []:
        if isinstance(entry, dict):
            word = str(entry.get("word", ""))
            start, end = entry.get("start_s"), entry.get("end_s")
        else:
            try:
                seq = list(entry)
                word, start, end = str(seq[0]), seq[1], seq[2]
            except (TypeError, IndexError):
                raise ValueError(
                    "words entries need {word, start_s, end_s}")
        if not _num(start) or not _num(end):
            raise ValueError(
                "word timings must be finite numbers")
        rows.append((word, float(start), float(end)))
    return rows


def kinetic_text_sample(words, fps=30, enter_s=0.32,
                        exit_s=0.25, rise_px=28.0,
                        highlight_scale=1.12):
    """عيّن حركة كلمات كاملة موقّتة إطارًا بإطار.

    ``words`` قائمة {word, start_s, end_s} (توقيتات نص
    حقيقية، لا تقسيم متساوٍ). كل كلمة تصعد وتظهر تدريجيًا
    خلال ``enter_s``، وتحمل ``highlight_scale`` وهي الكلمة
    النشطة (المنطوقة)، وتستقر إلى 1.0 بعد نهايتها، وتبقى
    على السطر، ويخفت السطر كله خلال ``exit_s`` بعد آخر
    كلمة. يعيد إطارات بتحويلات لكل كلمة + حقائق قفز/تشكيل
    مقاسة مثبّتة بهاش sha256. بلا كلمات أو fps/دخول غير
    صالح: status=failed وإطارات فارغة.
    """
    rows = _parse_words(words)
    if not _num(fps):
        raise ValueError("fps must be a number")
    fps = int(fps)
    for name, value in (("enter_s", enter_s),
                        ("exit_s", exit_s),
                        ("rise_px", rise_px),
                        ("highlight_scale", highlight_scale)):
        if not _num(value):
            raise ValueError("%s must be a finite number" % name)
    failed = {"status": "failed", "word_count": len(rows),
              "fps": fps, "frame_count": 0, "duration_s": 0.0,
              "words": [], "frames": [], "shaped_once": False,
              "max_dy_jump_px": 0.0, "max_opacity_jump": 0.0,
              "max_scale_jump": 0.0, "max_scale": 1.0,
              "active_frames": 0, "sha256": _frames_hash([])}
    if not rows or fps <= 0 or enter_s <= 0 or exit_s < 0:
        return failed
    duration = max(end for _w, _s, end in rows) + float(exit_s)
    frame_count = int(round(duration * fps)) + 1
    fade_start = duration - float(exit_s)
    frames = []
    for i in range(frame_count):
        t = i / fps
        if exit_s > 0 and t > fade_start:
            exit_fade = max(0.0, 1.0 - (t - fade_start)
                            / float(exit_s))
        else:
            exit_fade = 1.0
        states = []
        for idx, (word, start, end) in enumerate(rows):
            if t < start:
                states.append({"word": word, "index": idx,
                               "visible": False, "active": False,
                               "opacity": 0.0,
                               "dy_px": round(float(rise_px), 3),
                               "scale": 1.0})
                continue
            enter_p = _ease_out_cubic((t - start)
                                      / float(enter_s))
            active = start <= t < end
            if active:
                scale_p = enter_p
            elif t >= end:
                scale_p = 1.0 - _ease_out_cubic(
                    (t - end) / SETTLE_S)
            else:
                scale_p = 0.0
            scale = 1.0 + (float(highlight_scale) - 1.0) \
                * min(1.0, max(0.0, scale_p))
            states.append({
                "word": word, "index": idx, "visible": True,
                "active": bool(active),
                "opacity": round(enter_p * exit_fade, 4),
                "dy_px": round(float(rise_px)
                               * (1.0 - enter_p), 3),
                "scale": round(scale, 4)})
        frames.append({"frame": i, "t": round(t, 4),
                       "words": states})
    declared = [w for w, _s, _e in rows]
    shaped_once = all(
        [st["word"] for st in fr["words"]] == declared
        for fr in frames)
    max_dy = max_op = max_sc = 0.0
    for prev, nxt in zip(frames, frames[1:]):
        for a, b in zip(prev["words"], nxt["words"]):
            if a["visible"] and b["visible"]:
                max_dy = max(max_dy,
                             abs(b["dy_px"] - a["dy_px"]))
                max_op = max(max_op,
                             abs(b["opacity"] - a["opacity"]))
                max_sc = max(max_sc,
                             abs(b["scale"] - a["scale"]))
    return {"status": "completed", "word_count": len(rows),
            "fps": fps, "frame_count": frame_count,
            "duration_s": round(duration, 4),
            "enter_s": float(enter_s), "exit_s": float(exit_s),
            "rise_px": float(rise_px),
            "highlight_scale": float(highlight_scale),
            "words": [{"word": w, "start_s": st, "end_s": en}
                      for w, st, en in rows],
            "frames": frames, "shaped_once": shaped_once,
            "max_dy_jump_px": round(max_dy, 3),
            "max_opacity_jump": round(max_op, 4),
            "max_scale_jump": round(max_sc, 4),
            "max_scale": round(max(
                st["scale"] for fr in frames
                for st in fr["words"]), 4),
            "active_frames": sum(
                1 for fr in frames
                if any(st["active"] for st in fr["words"])),
            "sha256": _frames_hash(frames)}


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
    facts = {key: measured.get(key) for key in (
        "word_count", "fps", "frame_count", "duration_s",
        "shaped_once", "max_dy_jump_px", "max_opacity_jump",
        "max_scale", "active_frames", "sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("kinetic-text-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("timings", "") or "").strip():
        add("kinetic-text-timings-undeclared", "error",
            "timing source not declared",
            "declare source.timings", "declared")
        complete = False
    declared = source.get("words")
    declared = declared if isinstance(declared, list) else []
    if len(declared) < 3:
        add("kinetic-text-words-undeclared", "error",
            "declared words missing or under 3",
            "declare source.words (at least 3)", "declared")
        complete = False
    words = measured.get("words")
    words = words if isinstance(words, list) else []
    ordered = bool(words) and all(
        isinstance(w, dict)
        and _num(w.get("start_s")) and _num(w.get("end_s"))
        and w["end_s"] - w["start_s"] >= 0.12
        for w in words) and all(
        words[i + 1]["start_s"] >= words[i]["end_s"] - 0.001
        for i in range(len(words) - 1))
    fps = measured.get("fps")
    if not ordered or not _num(fps) or not 12 <= fps <= 60:
        add("kinetic-text-timing-bad", "error",
            "word timings unordered/short or fps %r insane"
            % (fps,),
            "ordered transcript timings, fps 12-60", "timing")
        complete = False
    frames = measured.get("frames")
    frames = frames if isinstance(frames, list) else []
    frame_words_ok = bool(frames) and all(
        isinstance(fr, dict)
        and [st.get("word") for st in fr.get("words", [])
             if isinstance(st, dict)] == list(declared)
        for fr in frames)
    if measured.get("shaped_once") is not True \
            or not frame_words_ok:
        add("kinetic-text-shaped-broken", "error",
            "a frame splits or alters a declared word",
            "animate whole shaped words only", "shaped")
        complete = False
    dy = measured.get("max_dy_jump_px")
    if not _num(dy) or dy > DY_JUMP_MAX_PX:
        add("kinetic-text-dy-pop", "error",
            "max rise jump %r px/frame pops" % (dy,),
            "lengthen enter_s or shrink rise_px", "motion")
    elif dy > DY_JUMP_WARN_PX:
        add("kinetic-text-dy-jump", "warning",
            "max rise jump %.1f px/frame" % dy,
            "check the entrance on the sheet", "motion")
    op = measured.get("max_opacity_jump")
    if not _num(op) or op > OPACITY_JUMP_MAX:
        add("kinetic-text-opacity-pop", "error",
            "max opacity jump %r/frame pops" % (op,),
            "lengthen enter_s", "motion")
    elif op > OPACITY_JUMP_WARN:
        add("kinetic-text-opacity-jump", "warning",
            "max opacity jump %.2f/frame" % op,
            "check the fade on the sheet", "motion")
    scale = measured.get("max_scale")
    if not _num(scale) or not SCALE_MIN <= scale <= SCALE_MAX \
            or not measured.get("active_frames"):
        add("kinetic-text-emphasis-bad", "error",
            "active scale %r or no active frames" % (scale,),
            "highlight_scale 1.05-1.25 while spoken",
            "emphasis")
    if _frames_hash(frames) != str(measured.get("sha256", "")
                                   or ""):
        add("kinetic-text-sha-mismatch", "error",
            "sha256 does not pin the frames",
            "pin the exact sampling shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in KINETIC_TEXT_STATUSES:
        add("kinetic-text-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("kinetic-text-output-failed", "error",
            "the kinetic sampling failed",
            "fix the sampling before shipping", "output")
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
                "code": "kinetic-text-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "kinetic-text-accept-unknown-code",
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
        raise ValueError("kinetic_text bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    measured = dict(bundle.get("measured") or {})
    return {"film": {"name": film.get("name")},
            "source": {"words": source.get("words"),
                       "timings": source.get("timings")},
            "measured": measured, "accepted": accepted}


def kinetic_text_plan(bundle):
    """خطط لبوابة النص الحركي.

    ``bundle`` هو {film{name}, source{words[], timings},
    measured: ناتج kinetic_text_sample, accepted[]}.
    ``kinetic_text_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (إعلان وتوقيت وتشكيل كامل وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "kinetic_text", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "kinetic_text_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "kinetic_text_verified": verified,
        "facts": facts})
    return normalised


def kinetic_text_check(plan):
    """تحقق من قاموس kinetic_text_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "kinetic_text":
        raise ValueError("not a kinetic_text_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "kinetic_text_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "kinetic_text_verified": verified,
            "facts": facts,
            "coverage": kinetic_text_coverage()}


def kinetic_text_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل عيّنة واحد."""
    result = kinetic_text_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = kinetic_text_text(plan)
    return result


def kinetic_text_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = kinetic_text_check(plan)
    lines = ["kinetic_text: %d error(s), %d warning(s), "
             "kinetic_text_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["kinetic_text_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def kinetic_text_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم والكلمات والتوقيت مُعلنة"),
        ("timing", "covered", "توقيتات كلمات مرتبة من النص"),
        ("shaped", "covered", "كلمات كاملة وربطها سليم"),
        ("motion", "covered", "حدود قفزات كل إطار مقاسة"),
        ("emphasis", "covered", "تكبير الكلمة النشطة ثم استقرار"),
        ("output", "covered", "هاش عيّنة الإطارات مثبّت"),
        ("render", "new", "sprites كلمات تُركَّب لاحقًا"),
    ]
    return {"total": len(KINETIC_TEXT_GUARANTEES),
            "enforced": len(KINETIC_TEXT_GUARANTEES),
            "guarantees": [g[0] for g in KINETIC_TEXT_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words[{word,start_s,end_s}], fps?,
    enter_s?, exit_s?, rise_px?, highlight_scale?, film,
    source} فتُعيَّن الحركة هنا فعلًا (mode: "sample")؛
    بلا قياس وبلا كلمات موقّتة تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("kinetic_text needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        words = bundle.get("words") or bundle.get("timed_words")
        if not isinstance(words, list) or not words:
            raise ValueError(
                "kinetic_text needs measured, or timed words")
        bundle["measured"] = kinetic_text_sample(
            words,
            fps=bundle.get("fps", 30),
            enter_s=bundle.get("enter_s", 0.32),
            exit_s=bundle.get("exit_s", 0.25),
            rise_px=bundle.get("rise_px", 28.0),
            highlight_scale=bundle.get("highlight_scale", 1.12))
        if not source.get("words"):
            bundle["source"] = dict(
                source,
                words=[w["word"] for w in
                       bundle["measured"]["words"]])
        mode = "sample"
    report = kinetic_text_report(kinetic_text_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "sample":
        report["frames"] = bundle["measured"]["frames"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة النص الحركي: عيّن حركة كلمات الدعاء/الغنائية "
        "الكاملة الموقّتة إطارًا بإطار (صعود وشفافية وتكبير "
        "الكلمة النشطة ثم استقرارها وخفت السطر) بثابت "
        "التشكيل مرة واحدة فلا تُقسَّم كلمة عربية حرفًا "
        "حرفًا، وقس قفزات الإطارات بهاش مثبّت، واحكم على "
        "الإعلان والتوقيت والتشكيل والحركة والتأكيد والمخرج "
        "— بخلاف kinetic_words التي تجعل الكلمة تعمل ما "
        "تقوله معنويًا، هذه تُعيّن الحركة نفسها وتحكم على "
        "نعومتها قبل الرسم",
        "film{name}, source{words[], timings}, measured? | "
        "words[{word,start_s,end_s}] + fps? + enter_s? + "
        "exit_s? + rise_px? + highlight_scale?, accepted?"),
}
