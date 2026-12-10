"""جدول اللقطات المغلق ومانيفست السبرايت: توليد حقيقي + بوابة حكم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرتي
``shot_sheet_*`` و``sprite_manifest_*`` في القلم الحي (نموذجا
جدول لقطات مغلق بمجموع كلي معروف، وأطلس بمانيفست يستهلكه
المشغّل). الفكرة والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة
قياسية فقط، بلا استيراد من القلم وبلا نسخ حرفي.

قدرتان، لكلٍّ ست ضمانات وبوابة plan/check/report/text/coverage
وإعفاءات ``accepted`` بكود دقيق + سبب مكتوب:

- ``film.shot_sheet``: :func:`shot_sheet_schedule` يوسّع جدول
  لقطات (مدة، عدد رسومات، ones/twos) إلى إطارات عند fps معيّن
  مع ملخص لكل ثانية، والبوابة تحكم على الجدول ضد المقاس:
  إعلان، مجموع كلي من (8، 12، 20) يطابق المعلن ويلتصق بلا
  فجوات، بطل واحد حصته التحذيرية فوق 60%، لوحة ألوان مغلقة،
  رسومات غير البطل ضمن الحد، حوار حرفي ومهمة مكتملة.
- ``film.sprite_manifest``: :func:`sprite_manifest_compile`
  يبني مانيفست مشغّل من صورة وإطارات (rects/pivots) وحركات
  بخطوط زمنية من fps/holds، والبوابة تحكم: لا rects متداخلة
  أو خارج الصورة، مراجع حقيقية، fps صادق حتى 60، انحراف
  pivot محدود (تحذير فوق 0.15 وخطأ فوق 0.35)، تطابق مقاس
  الصورة والإطارات المقاسة، واكتمال المهمة.

التحذير وحده يسحب ``*_verified`` وبالتالي الجاهزية، حتى لو
أُعفي منه؛ الإعفاء يزيل الملاحظة من الحكم لا من القياس.
"""

import math

# ---------------------------------------------------------- ثوابت مشتركة

STATUSES = ("completed", "failed")

SHOT_SHEET_GUARANTEES = (
    ("declared", "الفيلم وسطر القصة مُعلنان"),
    ("runtime", "المجموع الكلي معروف واللقطات تلتصق بلا فجوات"),
    ("hero", "لقطة بطل واحدة بالضبط وحصتها غير مهيمنة"),
    ("palette", "ألوان التصيير داخل اللوحة المغلقة"),
    ("drawings", "رسومات غير البطل ضمن الحد"),
    ("output", "الحوار حرفي والمقاس يطابق الجدول والمهمة مكتملة"),
)
SHOT_SHEET_TOTALS = (8.0, 12.0, 20.0)
SHOT_SHEET_MAX_DRAWINGS = 3
SHOT_SHEET_HERO_SHARE_WARN = 0.60
SHOT_SHEET_TIME_TOL = 0.05

SPRITE_GUARANTEES = (
    ("declared", "الفيلم وصورة الأطلس مُعلنان"),
    ("frames", "مستطيلات الإطارات داخل الصورة وغير متداخلة"),
    ("animations", "الحركات تشير لإطارات حقيقية وكل إطار مستعمل"),
    ("timing", "fps صادق والمجاميع تساوي مدد الخط الزمني"),
    ("pivot", "المرتكزات في المدى وثابتة داخل كل حركة"),
    ("output", "المقاس المقاس يطابق المانيفست والمهمة مكتملة"),
)
SPRITE_MIN_FRAMES = 2
SPRITE_FPS_MAX = 60.0
SPRITE_PIVOT_WARN = 0.15
SPRITE_PIVOT_MAX = 0.35
SPRITE_TIME_TOL = 0.01


def _num(value):
    """رقم حقيقي منتهٍ → float، وغير ذلك None (bool ليس رقمًا)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _text(value):
    return str(value or "").strip()


def _finding(code, severity, message, hint, guarantee):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint, "guarantee": guarantee}


def _apply_accepted(findings, accepted, prefix):
    """إعفاءات بكود مطابق وسبب؛ غير ذلك خطأ إضافي بذاته."""
    known = {f["code"] for f in findings}
    waived, extra = [], []
    for entry in accepted if isinstance(accepted, list) else []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        if not _text(entry.get("reason")):
            extra.append(_finding(
                prefix + "-accept-no-reason", "error",
                "قُبلت ملاحظة %r بلا سبب" % (code,),
                "اقبل بكودها الدقيق وسبب مكتوب", "accepted"))
        elif code not in known:
            extra.append(_finding(
                prefix + "-accept-unknown-code", "error",
                "الكود المقبول %r لا يطابق ملاحظة هنا" % (code,),
                "اقبل فقط ملاحظة رفعتها البوابة فعلًا", "accepted"))
        elif code not in waived:
            waived.append(code)
    kept = [f for f in findings if f["code"] not in waived]
    return kept + extra, waived


def _accepted_of(d):
    out = []
    for entry in (d.get("accepted") or []) if isinstance(d, dict) else []:
        entry = entry if isinstance(entry, dict) else {}
        out.append({"code": entry.get("code"),
                    "reason": entry.get("reason")})
    return out


def _verdict(findings, waived, complete, verified, facts, ready_key,
             verified_key):
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "waived": waived,
            ready_key: errors == 0 and complete and verified,
            "complete": complete, verified_key: verified,
            "facts": facts}


def _report(check, text):
    by_code = {}
    for f in check["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    check["by_code"] = by_code
    check["text"] = text
    return check


def _summary(label, ready_key, check):
    lines = ["%s: %d خطأ، %d تحذير، %s=%s — %s"
             % (label, check["errors"], check["warnings"], ready_key,
                check[ready_key],
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in check["findings"]]
    return "\n".join(lines)


def _coverage(guarantees, pipeline):
    return {"total": len(guarantees), "enforced": len(guarantees),
            "guarantees": [g[0] for g in guarantees],
            "pipeline": [{"stage": s, "status": st, "note": note}
                         for s, st, note in pipeline]}


# ============================================================ جدول اللقطات

def _hex(value):
    if not isinstance(value, str):
        return None
    h = value.strip().lower()
    if len(h) != 7 or h[0] != "#" or any(
            c not in "0123456789abcdef" for c in h[1:]):
        return None
    return h


def _is_hero(shot):
    return bool(shot.get("sakuga") or shot.get("hero"))


def shot_sheet_schedule(sheet, fps=12):
    """وسّع جدول لقطات إلى إطارات عند ``fps`` إطارًا بالثانية.

    كل لقطة: ``{name, seconds, drawings, start?, sakuga?/hero?,
    exposure?: "ones"|"twos", fast_on_ones?: [أسماء]}``. التمثيل
    افتراضيًا على twos (الرسمة تثبت إطارين) والعناصر السريعة على
    ones؛ رسومات اللقطة تتوزع بالتساوي على إطاراتها. ``start``
    الغائب يُشتق تراكميًا من مدد ما قبله. يعيد الإطارات وملخصًا
    لكل ثانية (لقطاتها وعدد رسوماتها الظاهرة). مدخل فاسد يرفع
    ``ValueError``؛ صدق المجموع الكلي حكم البوابة لا المجدول.
    """
    if not isinstance(sheet, dict) \
            or not isinstance(sheet.get("shots"), list) \
            or not sheet["shots"]:
        raise ValueError("gates_sheet_sprite: sheet with shots required")
    if isinstance(fps, bool) or not isinstance(fps, int) \
            or not 1 <= fps <= 60:
        raise ValueError("gates_sheet_sprite: fps int in 1..60 required")
    frames, clock = [], 0.0
    for shot in sheet["shots"]:
        if not isinstance(shot, dict):
            raise ValueError("gates_sheet_sprite: shot must be a dict")
        name = _text(shot.get("name"))
        seconds = _num(shot.get("seconds", shot.get("duration")))
        start = _num(shot.get("start"))
        drawings = shot.get("drawings")
        exposure = _text(shot.get("exposure") or "twos").lower()
        if not name or seconds is None or seconds <= 0 \
                or (start is not None and start < 0) \
                or isinstance(drawings, bool) \
                or not isinstance(drawings, int) or drawings < 1 \
                or exposure not in ("ones", "twos"):
            raise ValueError(
                "gates_sheet_sprite: shot needs name/seconds/drawings"
                " and exposure ones|twos")
        if start is None:
            start = clock
        count = int(round(seconds * fps))
        if count < 1:
            raise ValueError(
                "gates_sheet_sprite: shot shorter than one frame")
        step = 1 if exposure == "ones" else 2
        fast = [str(e) for e in shot.get("fast_on_ones") or ()]
        for i in range(count):
            frames.append({
                "frame": len(frames),
                "t": round(start + i / fps, 6),
                "shot": name,
                "drawing": min(drawings - 1, i * drawings // count),
                "exposure": step,
                "new_drawing": i % step == 0,
                "hero": _is_hero(shot),
                "fast_on_ones": list(fast)})
        clock = start + seconds
    total = _num(sheet.get("total_seconds"))
    per_second = []
    span = int(math.ceil(clock - 1e-9)) if clock > 0 else 0
    for sec in range(span):
        inside = [f for f in frames if sec <= f["t"] < sec + 1]
        per_second.append({
            "second": sec,
            "frames": len(inside),
            "shots": sorted({f["shot"] for f in inside}),
            "drawings_shown": len({(f["shot"], f["drawing"])
                                   for f in inside})})
    return {"fps": fps,
            "total_seconds": total if total is not None
            else round(clock, 6),
            "frame_count": len(frames),
            "frames": frames, "per_second": per_second}


def _shot_sheet_evaluate(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append(_finding(code, severity, message, hint, guarantee))

    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    sheet = d.get("sheet") if isinstance(d.get("sheet"), dict) else {}
    measured = d.get("measured") \
        if isinstance(d.get("measured"), dict) else {}
    shots = [s if isinstance(s, dict) else {}
             for s in sheet.get("shots") or []]
    mshots = [s if isinstance(s, dict) else {}
              for s in measured.get("shots") or []]
    palette = [_hex(h) for h in sheet.get("palette") or ()]
    palette_set = {h for h in palette if h}
    facts = {"shots": len(shots), "total_seconds": None,
             "declared_total": _num(sheet.get("total_seconds")),
             "hero_shots": 0, "hero_share": None,
             "palette_size": len(palette_set), "outside_hexes": [],
             "max_nonhero_drawings": None, "measured_total": None,
             "total_drawings": None}
    complete = True

    if not _text(film.get("name")):
        add("shot-sheet-film-unnamed", "error", "لا اسم فيلم مُعلن",
            "سمِّ الفيلم صاحب الجدول", "declared")
        complete = False
    if not _text(sheet.get("logline")):
        add("shot-sheet-no-logline", "error", "لا سطر قصة للجدول",
            "فعل سطر القصة هو لقطة البطل", "declared")
        complete = False
    if not shots:
        add("shot-sheet-no-shots", "error", "الجدول بلا لقطات",
            "جمّع الجدول قبل الرسم", "runtime")
        complete = False
    if not palette_set or None in palette:
        add("shot-sheet-palette-open", "error",
            "اللوحة فارغة أو فيها لون فاسد",
            "أغلق سكربت الألوان: ألوان الجدول فقط", "palette")
        complete = False

    names = [_text(s.get("name")) for s in shots]
    if shots and (not all(names) or len(set(names)) != len(names)):
        add("shot-sheet-shot-names", "error",
            "أسماء اللقطات يجب أن تكون غير فارغة وفريدة",
            "سمِّ كل لقطة مرة واحدة", "declared")
        complete = False

    total = facts["declared_total"]
    seconds = [_num(s.get("seconds", s.get("duration"))) for s in shots]
    starts = [_num(s.get("start")) for s in shots]
    if shots and (total is None or None in seconds or None in starts
                  or any(s <= 0 for s in seconds if s is not None)):
        add("shot-sheet-times-missing", "error",
            "بدايات/مدد اللقطات أو المجموع الكلي مفقودة",
            "كل لقطة تعلن start وseconds", "runtime")
        complete = False
    elif shots:
        summed = sum(seconds)
        facts["total_seconds"] = round(summed, 6)
        if not any(abs(total - t) < 1e-9 for t in SHOT_SHEET_TOTALS) \
                or abs(summed - total) > SHOT_SHEET_TIME_TOL:
            add("shot-sheet-runtime-total", "error",
                "اللقطات تجمع %.3fث والمجموع المعلن %sث؛ "
                "المجاميع المعروفة 8/12/20ث" % (summed, total),
                "أعد توقيت اللقطات لمجموع معروف", "runtime")
        clock = 0.0
        for shot, start, secs in zip(shots, starts, seconds):
            if abs(start - clock) > SHOT_SHEET_TIME_TOL:
                add("shot-sheet-runtime-gap", "error",
                    "لقطة %r تبدأ عند %.3fث والمتوقع %.3fث"
                    % (shot.get("name"), start, clock),
                    "اللقطات تلتصق بلا فجوات ولا تراكب", "runtime")
                break
            clock += secs

    heroes = [s for s in shots if _is_hero(s)]
    facts["hero_shots"] = len(heroes)
    if shots and len(heroes) != 1:
        add("shot-sheet-hero-count", "error",
            "%d لقطة بطل معلنة، والمسموح واحدة بالضبط" % len(heroes),
            "اصرف الميزانية على فعل سطر القصة وحده", "hero")
    elif heroes and facts["total_seconds"]:
        share = (_num(heroes[0].get(
            "seconds", heroes[0].get("duration"))) or 0.0) \
            / facts["total_seconds"]
        facts["hero_share"] = round(share, 6)
        if share > SHOT_SHEET_HERO_SHARE_WARN:
            add("shot-sheet-hero-dominant", "warning",
                "لقطة البطل %.0f%% من زمن الفيلم" % (share * 100),
                "بطلٌ هو معظم الفيلم ليس بطلًا", "hero")

    by_name = {_text(m.get("name")): m for m in mshots}
    if shots and set(by_name) != set(names):
        add("shot-sheet-measured-mismatch", "error",
            "اللقطات المقاسة %s لا تطابق الجدول %s"
            % (sorted(by_name), sorted(names)),
            "قِس كل لقطة جدول ولا شيء زائدًا", "output")
        complete = False
    elif shots:
        outside, used = [], set()
        mtotal, max_nonhero, total_drawings = 0.0, 0, 0
        for shot, secs in zip(shots, seconds):
            m = by_name[_text(shot.get("name"))]
            msec = _num(m.get("seconds", m.get("duration")))
            if msec is None or secs is None \
                    or abs(msec - secs) > SHOT_SHEET_TIME_TOL:
                add("shot-sheet-measured-seconds", "error",
                    "لقطة %r صُيّرت %sث والجدول يقول %sث"
                    % (shot.get("name"), msec, secs),
                    "صيّر توقيت الجدول كما هو", "runtime")
            else:
                mtotal += msec
            for h in m.get("hexes_used") or ():
                hx = _hex(h)
                if hx is None or hx not in palette_set:
                    outside.append(str(h))
                else:
                    used.add(hx)
            drawings = m.get("drawings")
            if isinstance(drawings, bool) \
                    or not isinstance(drawings, int) or drawings < 1:
                add("shot-sheet-drawings-unmeasured", "error",
                    "لقطة %r بلا عدد رسومات مقاس" % (shot.get("name"),),
                    "عدّ الرسومات المصيّرة فعلًا", "drawings")
                complete = False
            else:
                total_drawings += drawings
                if not _is_hero(shot):
                    max_nonhero = max(max_nonhero, drawings)
                    if drawings > SHOT_SHEET_MAX_DRAWINGS:
                        add("shot-sheet-drawings-budget", "error",
                            "لقطة غير البطل %r استعملت %d رسومات "
                            "والحد %d" % (shot.get("name"), drawings,
                                          SHOT_SHEET_MAX_DRAWINGS),
                            "البطل وحده يتجاوز الحد", "drawings")
        facts["measured_total"] = round(mtotal, 6)
        facts["max_nonhero_drawings"] = max_nonhero or None
        facts["total_drawings"] = total_drawings or None
        facts["outside_hexes"] = sorted(set(outside))
        if outside:
            add("shot-sheet-palette-outside", "error",
                "التصيير استعمل ألوانًا خارج الجدول: %s"
                % "، ".join(sorted(set(outside))),
                "سكربت ألوان مغلق: لا ألوان مخترعة", "palette")
        unused = sorted(palette_set - used)
        if unused and not outside:
            add("shot-sheet-palette-unused", "warning",
                "ألوان جدول لم تُصيَّر أبدًا: %s" % "، ".join(unused),
                "احذفها من الجدول أو استعملها", "palette")

    if str(measured.get("dialogue_spoken") or "") \
            != str(sheet.get("dialogue") or ""):
        add("shot-sheet-dialogue-verbatim", "error",
            "الحوار المنطوق ليس سطر الجدول حرفيًا",
            "الحوار حرفي أو لا حوار", "output")
    status = measured.get("status")
    if status not in STATUSES:
        add("shot-sheet-status-unknown", "error",
            "حالة التصيير %r ليست completed/failed" % (status,),
            "أبلغ حالة المهمة بصدق", "output")
        complete = False
    elif status == "failed":
        add("shot-sheet-output-failed", "error", "مهمة التصيير فشلت",
            "أصلح التصيير قبل التسليم", "output")

    errors = sum(1 for f in findings if f["severity"] == "error")
    verified = complete and errors == 0 and len(findings) == errors
    final, waived = _apply_accepted(findings, d.get("accepted"),
                                    "shot-sheet")
    return final, waived, complete, verified, facts


def shot_sheet_plan(d):
    """خطة بوابة جدول لقطات واحدة وحكمها.

    ``d``: ``{"film": {"name"}, "sheet": {logline, total_seconds,
    palette[], dialogue, shots[{name, start, seconds, drawings,
    sakuga}]}, "measured": {"status", "shots": [{name, seconds,
    drawings, hexes_used[]}], "dialogue_spoken"}, "accepted": [...]}``.
    ``shot_sheet_ready`` يلزم صفر أخطاء + اكتمال + تحقق بلا تحذير.
    """
    if not isinstance(d, dict):
        raise ValueError("gates_sheet_sprite: shot sheet bundle dict")
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    plan = {"film": {"name": film.get("name")},
            "sheet": d.get("sheet") or {},
            "measured": d.get("measured") or {},
            "accepted": _accepted_of(d)}
    findings, waived, complete, verified, facts = \
        _shot_sheet_evaluate(plan)
    plan.update({"kind": "shot_sheet"})
    plan.update(_verdict(findings, waived, complete, verified, facts,
                         "shot_sheet_ready", "shot_sheet_verified"))
    return plan


def shot_sheet_check(plan):
    """أعد اشتقاق الحكم من خطة؛ لا تثق بملاحظاتها المخزنة."""
    if not isinstance(plan, dict) or plan.get("kind") != "shot_sheet":
        raise ValueError("gates_sheet_sprite: not a shot_sheet_plan dict")
    findings, waived, complete, verified, facts = \
        _shot_sheet_evaluate(plan)
    result = _verdict(findings, waived, complete, verified, facts,
                      "shot_sheet_ready", "shot_sheet_verified")
    result["coverage"] = shot_sheet_coverage()
    return result


def shot_sheet_report(plan):
    """حكم البوابة + عدّ لكل كود + نص ملخص."""
    return _report(shot_sheet_check(plan), shot_sheet_text(plan))


def shot_sheet_text(plan):
    return _summary("جدول اللقطات", "shot_sheet_ready",
                    shot_sheet_check(plan))


def shot_sheet_coverage():
    """الضمانات الست منفذة كلها + تغطية خط الإنتاج بصدق."""
    return _coverage(SHOT_SHEET_GUARANTEES, [
        ("declared", "covered", "الفيلم وسطر القصة مُعلنان"),
        ("runtime", "covered", "مجموع معروف والتصاق بلا فجوات"),
        ("hero", "covered", "بطل واحد وحصة محذّرة فوق 60%"),
        ("palette", "covered", "ألوان التصيير داخل اللوحة المغلقة"),
        ("drawings", "covered", "حد رسومات غير البطل مقاس"),
        ("output", "covered", "حوار حرفي ومقاس مطابق وحالة مكتملة"),
        ("schedule", "covered", "shot_sheet_schedule يوسّع الإطارات"),
        ("render", "new", "رسم الإطارات مهمة العارض"),
    ])


# ========================================================== مانيفست السبرايت

def sprite_manifest_compile(image, width, height, frames, animations):
    """ابنِ مانيفست أطلس يستهلكه المشغّل مباشرة.

    ``frames``: ``[{name, x, y, width, height, pivot?: [px, py]}]``
    (أو ``rect: [x, y, w, h]`` بدل الحقول). ``animations``:
    ``[{name, fps, loop?, frames: [اسم أو {frame, hold}]}]`` حيث
    ``hold`` عدّ نبضات fps (افتراضي 1). يعيد ``{version, meta:
    {image, size}, frames: {name: {rect, pivot}}, animations:
    {name: {fps, loop, total_seconds, timeline: [{frame, start,
    duration}]}}}``. مدخل فاسد البنية يرفع ``ValueError``؛ صدق
    الهندسة (تداخل، خروج، انحراف مرتكز) حكم البوابة لا المجمّع.
    """
    if not _text(image):
        raise ValueError("gates_sheet_sprite: image name required")
    w, h = _num(width), _num(height)
    if not w or not h or w <= 0 or h <= 0 \
            or int(w) != w or int(h) != h:
        raise ValueError(
            "gates_sheet_sprite: atlas width/height positive ints")
    if not isinstance(frames, list) or not frames:
        raise ValueError("gates_sheet_sprite: frames required")
    out_frames = {}
    for frame in frames:
        frame = frame if isinstance(frame, dict) else {}
        name = _text(frame.get("name"))
        rect = frame.get("rect")
        if isinstance(rect, (list, tuple)) and len(rect) == 4:
            vals = [_num(v) for v in rect]
        else:
            vals = [_num(frame.get(k))
                    for k in ("x", "y", "width", "height")]
        if not name or name in out_frames or None in vals \
                or vals[2] <= 0 or vals[3] <= 0:
            raise ValueError(
                "gates_sheet_sprite: frame needs unique name + rect")
        pivot = frame.get("pivot") or [0.5, 0.5]
        if not isinstance(pivot, (list, tuple)) or len(pivot) != 2 \
                or None in [_num(v) for v in pivot]:
            raise ValueError("gates_sheet_sprite: pivot must be [px, py]")
        out_frames[name] = {
            "rect": [int(v) if float(v).is_integer() else v
                     for v in vals],
            "pivot": [float(pivot[0]), float(pivot[1])]}
    if not isinstance(animations, list) or not animations:
        raise ValueError("gates_sheet_sprite: animations required")
    out_anims = {}
    for anim in animations:
        anim = anim if isinstance(anim, dict) else {}
        name = _text(anim.get("name"))
        fps = _num(anim.get("fps"))
        refs = anim.get("frames")
        if not name or name in out_anims or not fps or fps <= 0 \
                or not isinstance(refs, list) or not refs:
            raise ValueError(
                "gates_sheet_sprite: animation needs name/fps/frames")
        timeline, clock = [], 0.0
        for ref in refs:
            if isinstance(ref, dict):
                fname = _text(ref.get("frame"))
                hold = _num(ref.get("hold", 1))
            else:
                fname, hold = _text(ref), 1.0
            if fname not in out_frames or not hold or hold <= 0:
                raise ValueError(
                    "gates_sheet_sprite: animation frame %r "
                    "unknown/bad hold" % (fname,))
            duration = hold / fps
            timeline.append({"frame": fname,
                             "start": round(clock, 6),
                             "duration": round(duration, 6)})
            clock += duration
        out_anims[name] = {"fps": fps, "loop": bool(anim.get("loop")),
                           "total_seconds": round(clock, 6),
                           "timeline": timeline}
    return {"version": 1,
            "meta": {"image": _text(image), "size": [int(w), int(h)]},
            "frames": out_frames, "animations": out_anims}


def _pivot_of(frame):
    pivot = frame.get("pivot") if isinstance(frame, dict) else None
    if not isinstance(pivot, (list, tuple)) or len(pivot) != 2:
        return None
    vals = [_num(v) for v in pivot]
    if None in vals or not all(0.0 <= v <= 1.0 for v in vals):
        return None
    return (vals[0], vals[1])


def _sprite_evaluate(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append(_finding(code, severity, message, hint, guarantee))

    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    man = d.get("manifest") if isinstance(d.get("manifest"), dict) else {}
    measured = d.get("measured") \
        if isinstance(d.get("measured"), dict) else {}
    meta = man.get("meta") if isinstance(man.get("meta"), dict) else {}
    size = meta.get("size") if isinstance(meta.get("size"),
                                          (list, tuple)) else []
    aw = _num(size[0]) if len(size) == 2 else None
    ah = _num(size[1]) if len(size) == 2 else None
    frames = man.get("frames") if isinstance(man.get("frames"),
                                             dict) else {}
    anims = man.get("animations") \
        if isinstance(man.get("animations"), dict) else {}
    facts = {"frames": len(frames), "animations": len(anims),
             "atlas_size": [aw, ah], "unused_frames": [],
             "max_pivot_drift": None, "totals": {},
             "overlap_pairs": []}
    complete = True

    if not _text(film.get("name")):
        add("sprite-manifest-film-unnamed", "error",
            "لا اسم فيلم مُعلن", "سمِّ الفيلم صاحب الأطلس", "declared")
        complete = False
    if not _text(meta.get("image")) or not aw or not ah \
            or aw <= 0 or ah <= 0:
        add("sprite-manifest-image-undeclared", "error",
            "صورة الأطلس أو مقاسها غير مُعلن",
            "أعلن meta.image وmeta.size", "declared")
        complete = False
    elif any(int(v) & (int(v) - 1) for v in (aw, ah)):
        add("sprite-manifest-npot", "warning",
            "الأطلس %sx%s ليس قوة للعدد 2" % (aw, ah),
            "أطلس قوة-2 يُرفع في كل مكان", "declared")
    if len(frames) < SPRITE_MIN_FRAMES:
        add("sprite-manifest-too-few-frames", "error",
            "%d إطار: مانيفست الواحد مجرد ملف" % len(frames),
            "ارصّ إطارين على الأقل", "frames")
        complete = False
    if not anims:
        add("sprite-manifest-no-animations", "error",
            "لا حركات معلنة", "مانيفست بلا حركة صورة", "animations")
        complete = False

    rects = {}
    for name, frame in frames.items():
        frame = frame if isinstance(frame, dict) else {}
        rect = frame.get("rect") \
            if isinstance(frame.get("rect"), (list, tuple)) else []
        vals = [_num(v) for v in rect] if len(rect) == 4 else [None]
        if None in vals or vals[2] <= 0 or vals[3] <= 0:
            add("sprite-manifest-bad-rect", "error",
                "إطار %r بلا مستطيل صادق" % (name,),
                "كل إطار يعلن x/y/width/height", "frames")
            complete = False
            continue
        rects[name] = vals
        if aw and ah and (vals[0] < 0 or vals[1] < 0
                          or vals[0] + vals[2] > aw
                          or vals[1] + vals[3] > ah):
            add("sprite-manifest-rect-outside", "error",
                "مستطيل إطار %r %s يهرب من أطلس %sx%s"
                % (name, vals, aw, ah),
                "أعد الرصّ أو كبّر الأطلس", "frames")
        if _pivot_of(frame) is None:
            add("sprite-manifest-pivot-outside", "error",
                "مرتكز إطار %r %s خارج 0..1"
                % (name, frame.get("pivot")),
                "المرتكز مُطبَّع داخل الإطار", "pivot")
    names = sorted(rects)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ra, rb = rects[a], rects[b]
            if ra[0] < rb[0] + rb[2] and rb[0] < ra[0] + ra[2] \
                    and ra[1] < rb[1] + rb[3] \
                    and rb[1] < ra[1] + ra[3]:
                facts["overlap_pairs"].append([a, b])
                add("sprite-manifest-rect-overlap", "error",
                    "إطارا %r و%r متداخلان في الأطلس" % (a, b),
                    "أعد الرصّ مع حشو", "frames")

    used, drifts = set(), []
    for aname, anim in anims.items():
        anim = anim if isinstance(anim, dict) else {}
        fps = _num(anim.get("fps"))
        if not fps or fps <= 0 or fps > SPRITE_FPS_MAX:
            add("sprite-manifest-fps-invalid", "error",
                "fps حركة %r هو %r خارج 1..%s"
                % (aname, anim.get("fps"), SPRITE_FPS_MAX),
                "أعلن fps قابلًا للتشغيل", "timing")
        timeline = anim.get("timeline") \
            if isinstance(anim.get("timeline"), list) else []
        if len(timeline) < 2:
            add("sprite-manifest-anim-too-short", "warning",
                "حركة %r فيها %d مدخل خط زمني"
                % (aname, len(timeline)),
                "إطار واحد صورة ثابتة لا حركة", "animations")
        total, clock, pivots = 0.0, 0.0, []
        for entry in timeline:
            entry = entry if isinstance(entry, dict) else {}
            fname = entry.get("frame")
            if fname not in frames:
                add("sprite-manifest-frame-ref-missing", "error",
                    "حركة %r تشير لإطار مفقود %r" % (aname, fname),
                    "أشر لإطارات مرصوصة فقط", "animations")
                continue
            used.add(fname)
            duration = _num(entry.get("duration"))
            start = _num(entry.get("start"))
            if not duration or duration <= 0 or start is None \
                    or abs(start - clock) > SPRITE_TIME_TOL:
                add("sprite-manifest-timeline-broken", "error",
                    "مدخل %r في حركة %r يكسر الخط الزمني"
                    % (fname, aname),
                    "جمّع الخط الزمني ولا توقّته يدويًا", "timing")
                if duration and duration > 0:
                    clock += duration
                    total += duration
                continue
            clock += duration
            total += duration
            pivot = _pivot_of(frames[fname])
            if pivot is not None:
                pivots.append(pivot)
        facts["totals"][aname] = round(total, 6)
        declared = _num(anim.get("total_seconds"))
        if declared is None or abs(declared - total) > SPRITE_TIME_TOL:
            add("sprite-manifest-total-mismatch", "error",
                "حركة %r تعلن %sث والخط الزمني يجمع %.3fث"
                % (aname, declared, total),
                "المجموع المعلن يساوي مجموع المدد", "timing")
        if len(pivots) >= 2:
            drift = max(math.hypot(x - pivots[0][0], y - pivots[0][1])
                        for x, y in pivots)
            drifts.append(drift)
            if drift > SPRITE_PIVOT_MAX:
                add("sprite-manifest-pivot-drift", "error",
                    "مرتكز حركة %r يهيم %.2f: اهتزاز مرئي"
                    % (aname, drift),
                    "ثبّت كل إطار على المرتكز نفسه", "pivot")
            elif drift > SPRITE_PIVOT_WARN:
                add("sprite-manifest-pivot-drift", "warning",
                    "مرتكز حركة %r ينحرف %.2f" % (aname, drift),
                    "ثبّت المرتكز قبل التسليم", "pivot")
    facts["max_pivot_drift"] = round(max(drifts), 6) if drifts else None
    unused = sorted(set(frames) - used)
    facts["unused_frames"] = unused
    if unused and anims:
        add("sprite-manifest-frames-unused", "warning",
            "إطارات مرصوصة لم تتحرك أبدًا: %s" % "، ".join(unused),
            "حرّكها أو احذفها من الأطلس", "animations")

    msize = measured.get("image_size") \
        if isinstance(measured.get("image_size"), (list, tuple)) else []
    if aw and ah and [_num(v) for v in msize] != [aw, ah]:
        add("sprite-manifest-measured-size", "error",
            "الصورة المقاسة %s لا تطابق مانيفست %sx%s"
            % (msize, aw, ah),
            "سلّم الصورة التي يصفها المانيفست", "output")
        complete = False
    present = measured.get("frames_present")
    if not isinstance(present, list) \
            or sorted(map(str, present)) != sorted(frames):
        add("sprite-manifest-measured-frames", "error",
            "الإطارات المقاسة لا تطابق المانيفست",
            "قِس كل إطار مانيفست ولا شيء زائدًا", "output")
        complete = False
    status = measured.get("status")
    if status not in STATUSES:
        add("sprite-manifest-status-unknown", "error",
            "حالة المهمة %r ليست completed/failed" % (status,),
            "أبلغ حالة المهمة بصدق", "output")
        complete = False
    elif status == "failed":
        add("sprite-manifest-output-failed", "error",
            "مهمة الأطلس فشلت", "أصلح الرصّ قبل التسليم", "output")

    errors = sum(1 for f in findings if f["severity"] == "error")
    verified = complete and errors == 0 and len(findings) == errors
    final, waived = _apply_accepted(findings, d.get("accepted"),
                                    "sprite-manifest")
    return final, waived, complete, verified, facts


def sprite_manifest_plan(d):
    """خطة بوابة مانيفست سبرايت واحدة وحكمها.

    ``d``: ``{"film": {"name"}, "manifest": <ناتج
    sprite_manifest_compile>, "measured": {"status",
    "image_size": [w, h], "frames_present": [أسماء]},
    "accepted": [...]}``. ``sprite_manifest_ready`` يلزم صفر
    أخطاء + اكتمال + تحقق بلا تحذير.
    """
    if not isinstance(d, dict):
        raise ValueError("gates_sheet_sprite: sprite bundle dict")
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    plan = {"film": {"name": film.get("name")},
            "manifest": d.get("manifest") or {},
            "measured": d.get("measured") or {},
            "accepted": _accepted_of(d)}
    findings, waived, complete, verified, facts = _sprite_evaluate(plan)
    plan.update({"kind": "sprite_manifest"})
    plan.update(_verdict(findings, waived, complete, verified, facts,
                         "sprite_manifest_ready",
                         "sprite_manifest_verified"))
    return plan


def sprite_manifest_check(plan):
    """أعد اشتقاق الحكم من خطة؛ لا تثق بملاحظاتها المخزنة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "sprite_manifest":
        raise ValueError(
            "gates_sheet_sprite: not a sprite_manifest_plan dict")
    findings, waived, complete, verified, facts = _sprite_evaluate(plan)
    result = _verdict(findings, waived, complete, verified, facts,
                      "sprite_manifest_ready", "sprite_manifest_verified")
    result["coverage"] = sprite_manifest_coverage()
    return result


def sprite_manifest_report(plan):
    """حكم البوابة + عدّ لكل كود + نص ملخص."""
    return _report(sprite_manifest_check(plan),
                   sprite_manifest_text(plan))


def sprite_manifest_text(plan):
    return _summary("مانيفست السبرايت", "sprite_manifest_ready",
                    sprite_manifest_check(plan))


def sprite_manifest_coverage():
    """الضمانات الست منفذة كلها + تغطية خط الإنتاج بصدق."""
    return _coverage(SPRITE_GUARANTEES, [
        ("declared", "covered", "الفيلم وصورة الأطلس مُعلنان"),
        ("frames", "covered", "مستطيلات داخل الصورة وغير متداخلة"),
        ("animations", "covered", "مراجع حقيقية وكل إطار مستعمل"),
        ("timing", "covered", "fps والمجاميع صادقة"),
        ("pivot", "covered", "انحراف المرتكز مقاس لكل حركة"),
        ("output", "covered", "المقاس المقاس يطابق المانيفست"),
        ("compile", "covered",
         "sprite_manifest_compile يبني الخطوط الزمنية"),
        ("render", "new", "تشغيل الأطلس مهمة المشغّل"),
    ])


# ---------------------------------------------------------- ربط السجل

def _film_name(payload):
    film = payload.get("film")
    if isinstance(film, dict):
        return film.get("name")
    return film


def _shot_sheet_handler(payload):
    """جدول وحده (وضع تخطيط) أو حزمة كاملة بمقاس.

    جدول: ``{"sheet": {...}, "film"?, "fps"?, "accepted"?}`` أو
    الجدول نفسه مباشرة ``{shots, total_seconds, logline,
    palette, dialogue}`` — يُجدول ويُحكم عليه بمقاس مُركّب من
    الجدول نفسه (``mode: "planning"``، اتساق داخلي لا إثبات
    تصيير). حزمة: أضف ``measured`` فيُحكم على المقاس الحقيقي
    (``mode: "measured"``). يعيد ``schedule`` (أو None إن فسدت
    بنية اللقطات) + تقرير البوابة دائمًا.
    """
    if not isinstance(payload, dict):
        raise ValueError("gates_sheet_sprite needs a dict payload")
    sheet = payload.get("sheet") \
        if isinstance(payload.get("sheet"), dict) else payload
    fps = payload.get("fps", 12)
    try:
        schedule = shot_sheet_schedule(sheet, fps=fps)
    except ValueError:
        schedule = None
    measured = payload.get("measured")
    mode = "measured" if isinstance(measured, dict) else "planning"
    if mode == "planning":
        shots = [s if isinstance(s, dict) else {}
                 for s in sheet.get("shots") or []]
        palette = [h for h in (_hex(x) for x in sheet.get("palette")
                               or ()) if h]
        measured = {
            "status": "completed",
            "dialogue_spoken": sheet.get("dialogue") or "",
            "shots": [{
                "name": s.get("name"),
                "seconds": s.get("seconds", s.get("duration")),
                "drawings": s.get("drawings"),
                # اللوحة كلها على أول لقطة: اتساق تخطيطي فقط.
                "hexes_used": palette if i == 0 else [],
            } for i, s in enumerate(shots)]}
    plan = shot_sheet_plan({
        "film": {"name": _film_name(payload) or "white-rose"},
        "sheet": sheet, "measured": measured,
        "accepted": payload.get("accepted") or []})
    report = shot_sheet_report(plan)
    report["capability"] = "film.shot_sheet"
    report["mode"] = mode
    report["schedule"] = schedule
    return report


def _sprite_handler(payload):
    """مدخل تجميع أو مانيفست كامل، ويعيد manifest + report.

    تجميع: ``{"image", "width", "height", "frames": [...],
    "animations": [...], "film"?, "accepted"?}`` — يُجمَّع ثم
    يُحكم عليه بمقاس مُركّب من المانيفست (``mode: "compile"``).
    مانيفست: ``{"manifest": {...}, "measured"?, "film"?,
    "accepted"?}`` — بلا ``measured`` يُركَّب المقاس من
    المانيفست نفسه ويُعلن ذلك في ``mode``.
    """
    if not isinstance(payload, dict):
        raise ValueError("gates_sheet_sprite needs a dict payload")
    if isinstance(payload.get("manifest"), dict):
        manifest = payload["manifest"]
        mode = "measured" if isinstance(payload.get("measured"),
                                         dict) else "compile"
    elif "image" in payload and "frames" in payload:
        manifest = sprite_manifest_compile(
            payload.get("image"), payload.get("width"),
            payload.get("height"), payload.get("frames"),
            payload.get("animations"))
        mode = "compile"
    else:
        raise ValueError(
            "gates_sheet_sprite needs compile input "
            "{image,width,height,frames,animations} or {manifest}")
    measured = payload.get("measured")
    if not isinstance(measured, dict):
        meta = manifest.get("meta") \
            if isinstance(manifest.get("meta"), dict) else {}
        frames = manifest.get("frames") \
            if isinstance(manifest.get("frames"), dict) else {}
        measured = {"status": "completed",
                    "image_size": meta.get("size"),
                    "frames_present": sorted(frames)}
        mode = "compile"
    plan = sprite_manifest_plan({
        "film": {"name": _film_name(payload) or "white-rose"},
        "manifest": manifest, "measured": measured,
        "accepted": payload.get("accepted") or []})
    report = sprite_manifest_report(plan)
    report["capability"] = "film.sprite_manifest"
    report["mode"] = mode
    report["manifest"] = manifest
    return report


HANDLERS = {"film.shot_sheet": _shot_sheet_handler,
            "film.sprite_manifest": _sprite_handler}
INFO = {
    "film.shot_sheet": (
        "جدول لقطات مغلق: وسّعه لإطارات ones/twos عند fps واحكم "
        "على المجموع المعروف 8/12/20 والبطل الواحد واللوحة "
        "المغلقة وحد الرسومات والحوار الحرفي",
        "sheet{logline,total_seconds,palette,dialogue,shots[]}, "
        "film?, fps?, measured?, accepted?"),
    "film.sprite_manifest": (
        "جمّع مانيفست سبرايت للمشغّل من صورة وإطارات وحركات "
        "بخطوط زمنية fps/holds، واحكم على التداخل والمراجع "
        "وانحراف المرتكز وتطابق المقاس",
        "image, width, height, frames[], animations[], film?, "
        "accepted? | manifest, measured?, film?, accepted?"),
}
