"""بوابات التسليم السبع: نشر وموتيف وشحن وتصدير واعتماد وحتمية ومزامنة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة عائلات
``film_check.py`` في القلم الحي عند نقطة التثبيت 3a9a48c
(دراسة فقط — لا نسخ حرفي ولا استيراد؛ الرسائل العربية والصياغة
هنا من الصفر، وأكواد الملاحظات والعتبات محفوظة لتوافق المعنى).

كل بوابة: ``*_plan`` يبني خطة من بيانات مُعلنة، و``*_check``
يعيد اشتقاق الملاحظات من الخطة ولا يثق بقائمتها المخزنة،
و``*_report`` يضيف عدّ الأكواد ونصًا وتغطية الضمانات،
و``*_coverage`` يسمّي ما لا تفعله البوابة بصدق (قياس مُعلن
لا يُعاد قياسه هنا؛ لا ffprobe ولا فكّ ترميز ولا رندر).

قاعدة مشتركة: الخطأ يمنع، والتحذير لا يمنع؛ و``ok`` تعني
صفر أخطاء، أما جاهزية التسليم (``*_ready``) فتتطلب فوقها
الشرط البشري/الإثباتي الخاص بكل بوابة — الفحص الآلي وحده
لا يُسلّم أبدًا. و``verdict`` هي ``ships`` عند الجاهزية
و``blocked`` فيما عدا ذلك. المكتبة القياسية فقط.
"""
import copy

# ------------------------------------------------------------ عتبات مدروسة
LUFS_MIN, LUFS_MAX = -16.0, -14.0
PUBLISH_FPS = (24, 25, 30, 60)
PUBLISH_CONTAINERS = ("mp4",)
PUBLISH_ASPECTS = ((9, 16), (16, 9))
PUBLISH_MIN_SHORT_SIDE = 720
BLOCKED_LICENCES = ("", "unknown", "unlicensed", "none", "copyleft",
                    "gpl", "gpl-2.0", "gpl-3.0", "agpl", "agpl-3.0")
MOTIF_KINDS = ("lower_third", "countdown", "text_fx", "headline",
               "stamp", "paper", "sticker", "custom")
SHIP_NARRATION_MIN_COVERAGE = 0.95
SHIP_DURATION_TOL_S = 0.05
EXPORT_AV_MAX_DRIFT_S = 0.10
EXPORT_TRUE_PEAK_MAX_DBTP = -1.0
EXPORT_OPENING_HOLD_MAX_S = 5.0
EXPORT_GENERATED_MAX_SHARE = 0.5
EXPORT_PREVIOUS_SIMILARITY_MAX = 0.8
SEGMENT_TOTAL_TOL_S = 0.10
SEGMENT_TOL_S = 0.05
SEGMENT_WARN_S = 0.02
TWO_GATE_PREVIEW_HEIGHT = 720
TWO_GATE_FINAL_HEIGHTS = (720, 1080)
TWO_GATE_VERDICTS = ("approved", "changes_requested", "rejected")

GUARANTEES = {
    "film_publish_gate": (
        ("format", "الحاوية والأبعاد وfps والمدة مُعلنة داخل حدود المنصة"),
        ("audio", "مسارات صوت مسماة وعلوّها داخل ‎-16..-14 LUFS"),
        ("licence", "كل أصل له رخصة/مصدر؛ لا غير مرخّص ولا copyleft"),
        ("captions", "الكلام المنطوق له ترجمة موقّتة داخل الفيلم"),
        ("visual", "إنسان رأى الرندر النهائي واعتمده"),
        ("review", "أخطاء البوابات الأخرى محلولة أو متنازل عنها بسبب")),
    "motif_review": (
        ("motifs", "كل تراكب موتيف معلن بنوع معروف ومدى داخل الفيلم وحتمي"),
        ("custom", "الموتيف المخصص لا يُشحن بلا وصفة مكتوبة"),
        ("diff", "تعديلات الوكيل من نقطة استعادة وكل تغيير مسرد"),
        ("decision", "فرق الخط الزمني معتمد أو مُلغى قبل الشحن"),
        ("tacks", "لا سؤال مثبّت زمنيًا مفتوح أو قديم يُشحن"),
        ("review", "إنسان اعتمد رندر الموتيف والفرق")),
    "ship_gate": (
        ("measured", "الملف المُسلّم مقاس من MP4 فعلي ويطابق الإعلان"),
        ("loudness", "العلوّ المقاس داخل ‎-16..-14 LUFS"),
        ("narration", "كل إشارة تعليق مغطاة والتغطية ≥ 0.95"),
        ("frames", "إطارات من الملف الفعلي رآها إنسان قبل الشحن"),
        ("versions", "نسخة جديدة ثابتة بعد آخر تغيير بلا كتابة فوق سابق"),
        ("accepted", "القبول بكود دقيق وسبب فقط")),
    "export_check": (
        ("lengths", "مدتا الصوت والفيديو تتفقان ضمن 0.10 ث"),
        ("frames", "لا إطارات سوداء داخل الفيلم (مقاسة)"),
        ("loudness", "العلوّ ‎-16..-14 LUFS والقمة الحقيقية ≤ ‎-1 dBTP"),
        ("sfx", "كل مؤثر مُعلن موجود فعلًا في المزيج المقاس"),
        ("fresh", "ملف الفيلم أحدث من كل مدخلاته"),
        ("checksum", "SHA-256 المسجل يطابق الفعلي"),
        ("beats", "ورقة فحص بأول وآخر إطار لكل نبضة قُرئت واعتُمدت"),
        ("taste", "ملاحظات الذوق تُسرد تحذيرًا ولا تُفشل الفيلم أبدًا")),
    "two_gate_approval": (
        ("intent", "سجل نية معتمد من إنسان مسمى قبل أي رندر"),
        ("preview", "معاينة 720p تحمل حكمًا بشريًا مسجلًا"),
        ("resolution", "النهائي 720p إلا إن بُرّر 1080p كتابة"),
        ("verdict", "المرفوض لا يتقدم، والمطلوب تغييره يُعالج كله"),
        ("order", "الاعتمادات بالترتيب: نية ثم معاينة ثم نهائي"),
        ("accepted", "التنازل بكود دقيق وسبب فقط")),
    "determinism": (
        ("closure", "كل مدخل يغيّر بكسلًا داخل إغلاق مهشّش المحتوى"),
        ("seed", "كل سحب عشوائي مبذور من البذرة المعلنة"),
        ("clock", "الزمن من ساعة إطارات كسرية لا ساعة حائط"),
        ("repeat", "رندران لنفس الإغلاق بهاشات إطارات متطابقة SHA-256"),
        ("env", "بيئة الرندر مثبّتة وإصدارات أدواتها مسجلة"),
        ("stale", "هاش إغلاق الرندر يطابق المدخلات الحالية")),
    "segment_sync": (
        ("segments", "كل مقطع تعليق معلن باسم ومدة موجبة"),
        ("total", "مجموع المدد يطابق مدة الصوت ضمن 0.10 ث"),
        ("measured", "مدة كل مقطع المقاسة تطابق المعلنة ضمن 0.05 ث"),
        ("coverage", "المقاطع تغطي الصوت كله بلا فجوات ولا تداخل"),
        ("done", "المشهد أعلن الانتهاء وآخر إطار يبلغ نهاية الصوت"),
        ("accepted", "التنازل بكود دقيق وسبب فقط")),
}

# ما لا تفعله كل بوابة (مراحل «new» الصادقة في التغطية)
_NOT_DONE = {
    "film_publish_gate": (("decode", "لا فكّ ترميز ولا ffprobe؛ يُوثق بالإعلان"),
                          ("platform_limits", "حدود المنصة مُعلنة لا تُجلب حية")),
    "motif_review": (("render", "لا إعادة رندر لإثبات تطابق البكسل"),
                     ("checkpoint_restore", "نقطة الاستعادة مُعلنة لا تُمارَس")),
    "ship_gate": (("measure", "لا ffprobe هنا؛ القياسات مُعلنة"),
                  ("frame_extract", "الإطارات مُعلنة مُعادة لا تُستخرج هنا")),
    "export_check": (("measure", "لا ffprobe ولا مسح إطارات هنا"),
                     ("frame_extract", "إطارات الورقة مُعلنة الحضور")),
    "two_gate_approval": (("watch", "لا تحقق أن إنسانًا شاهد فعلًا"),
                          ("measure", "الأطوال مُعلنة لا تُقاس هنا")),
    "determinism": (("measure", "هاشات الإطارات مُعلنة لا تُعاد بالرندر"),
                    ("hash", "هاشات الإغلاق مُعلنة لا تُحسب من الملفات")),
    "segment_sync": (("measure", "المدد مُعلنة لا تُقاس من الصوت"),
                     ("observe", "إشارة الانتهاء مُعلنة لا تُرصد")),
}

_READY_KEY = {"film_publish_gate": "publish_ready",
              "motif_review": "ship_ready", "ship_gate": "ship_ready",
              "export_check": "export_ready",
              "two_gate_approval": "two_gate_ready",
              "determinism": "determinism_ready",
              "segment_sync": "segment_sync_ready"}


def _num(value, default=None):
    if isinstance(value, bool):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    return value if isinstance(value, list) else []


def _text(value):
    return str(value or "").strip()


class _Findings:
    def __init__(self):
        self.items = []

    def add(self, code, severity, message, hint, guarantee):
        self.items.append({"code": code, "severity": severity,
                           "message": message, "hint": hint,
                           "guarantee": guarantee})


def _apply_accepted(raw, accepted, prefix):
    """تنازل بكود دقيق + سبب فقط؛ القبول الباطل ملاحظة بذاته."""
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], _Findings()
    for entry in _list(accepted):
        entry = _dict(entry)
        code, reason = entry.get("code"), _text(entry.get("reason"))
        if not reason:
            extra.add(prefix + "-accept-no-reason", "error",
                      "قُبلت ملاحظة %r بلا سبب" % (code,),
                      "اقبل بكود دقيق وسبب مكتوب", "accepted")
        elif code not in raw_codes:
            extra.add(prefix + "-accept-unknown-code", "error",
                      "الكود المقبول %r لا يطابق ملاحظة" % (code,),
                      "اقبل فقط ما رفعته هذه البوابة فعلًا", "accepted")
        elif code not in waived:
            waived.append(code)
    return [f for f in raw if f["code"] not in waived] + extra.items, waived


def _coverage(kind):
    pipeline = [{"stage": g, "status": "covered", "note": note}
                for g, note in GUARANTEES[kind]]
    pipeline += [{"stage": s, "status": "new", "note": note}
                 for s, note in _NOT_DONE[kind]]
    return {"total": len(GUARANTEES[kind]),
            "enforced": len(GUARANTEES[kind]),
            "guarantees": [g for g, _ in GUARANTEES[kind]],
            "pipeline": pipeline}


def _finish(kind, data, findings, ready, extra=None):
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    plan = copy.deepcopy(data) if isinstance(data, dict) else {}
    plan.update({"kind": kind, "findings": findings, "errors": errors,
                 "warnings": warnings, "ok": errors == 0,
                 _READY_KEY[kind]: errors == 0 and bool(ready),
                 "verdict": "ships" if errors == 0 and ready else "blocked"})
    if extra:
        plan.update(extra)
    return plan


def _check(kind, plan, evaluate):
    if not isinstance(plan, dict) or plan.get("kind") != kind:
        raise ValueError("not a %s plan dict" % kind)
    findings, ready, extra = evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    result = {"ok": errors == 0, "errors": errors, "warnings": warnings,
              "findings": findings,
              _READY_KEY[kind]: errors == 0 and bool(ready),
              "verdict": "ships" if errors == 0 and ready else "blocked",
              "coverage": _coverage(kind)}
    result.update(extra or {})
    return result


def _report(kind, capability, plan, check_fn, text_fn):
    result = check_fn(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result.update({"capability": capability, "by_code": by_code,
                   "text": text_fn(plan)})
    return result


def _summary_text(kind, label, plan, check_fn):
    result = check_fn(plan)
    lines = ["%s: %d خطأ و%d تحذير، %s=%s — %s"
             % (label, result["errors"], result["warnings"],
                _READY_KEY[kind], result[_READY_KEY[kind]],
                "SHIPS" if result["verdict"] == "ships" else "BLOCKED")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def _span(f, prefix, label, start, end, duration, guarantee):
    if start is None or end is None or end <= start:
        f.add(prefix + "-bad-span", "error",
              "%s مداه %s-%s ث ليس مدى موجبًا" % (label, start, end),
              "أعطِ بداية قبل النهاية", guarantee)
    elif duration > 0 and (start < 0 or end > duration):
        f.add(prefix + "-outside-film" if prefix == "motif"
              else prefix + "-outside", "error",
              "%s مداه %.2f-%.2f خارج فيلم %.2f ث"
              % (label, start, end, duration),
              "أبقِ المدى داخل 0..مدة الفيلم", guarantee)


# ------------------------------------------------------- بوابة النشر
def _publish_evaluate(film):
    film = _dict(film)
    f = _Findings()
    if not _text(film.get("title")):
        f.add("publish-no-title", "error", "الفيلم بلا عنوان",
              "سمِّ الفيلم في title", "format")
    duration = _num(film.get("duration_s"), 0.0) or 0.0
    if duration <= 0:
        f.add("publish-bad-duration", "error",
              "duration_s ‏%s ليست مدة موجبة" % duration,
              "أعلن مدة الرندر بالثواني", "format")
    width, height = _num(film.get("width")), _num(film.get("height"))
    if not width or not height or width <= 0 or height <= 0:
        f.add("publish-no-resolution", "error", "الماستر بلا أبعاد",
              "أعلن width/height", "format")
    else:
        if not any(abs(width / height - w / h) < 0.01
                   for w, h in PUBLISH_ASPECTS):
            f.add("publish-bad-aspect", "error",
                  "الماستر %dx%d لا 9:16 ولا 16:9" % (width, height),
                  "رندر عموديًا 9:16 أو أفقيًا 16:9", "format")
        if min(width, height) < PUBLISH_MIN_SHORT_SIDE:
            f.add("publish-below-hd", "warning",
                  "الضلع القصير %dpx تحت %dp" % (min(width, height),
                                                  PUBLISH_MIN_SHORT_SIDE),
                  "رندر %dp على الأقل" % PUBLISH_MIN_SHORT_SIDE, "format")
    fps = _num(film.get("fps"))
    if fps is None:
        f.add("publish-no-fps", "error", "لا fps معلن",
              "أعلن معدل الإطارات", "format")
    elif fps not in PUBLISH_FPS:
        f.add("publish-bad-fps", "error",
              "fps ‏%s ليس 24/25/30/60" % fps,
              "رندر بإحدى القيم الأربع", "format")
    if _text(film.get("container")).lower() not in PUBLISH_CONTAINERS:
        f.add("publish-bad-container", "error",
              "الحاوية %r ليست mp4" % film.get("container"),
              "صدّر الماستر mp4", "format")
    tracks = _list(film.get("audio_tracks"))
    if not tracks:
        f.add("publish-no-audio", "error", "لا مسارات صوت",
              "أعلن مسارًا واحدًا على الأقل", "audio")
    for i, track in enumerate(tracks):
        track = _dict(track)
        kind = track.get("kind") or "مسار %d" % i
        if not track.get("kind"):
            f.add("publish-audio-no-kind", "warning",
                  "المسار %d بلا نوع" % i,
                  "سمِّ كل مسار voiceover/music/sfx", "audio")
        loud = _num(track.get("loudness_lufs"))
        if loud is None:
            f.add("publish-audio-no-loudness", "error",
                  "المسار %r بلا علوّ معلن" % kind,
                  "قس علوّ المسار LUFS", "audio")
        elif loud < LUFS_MIN or loud > LUFS_MAX:
            f.add("publish-loudness-outside", "warning",
                  "المسار %r ‏%.1f LUFS خارج ‎-16..-14" % (kind, loud),
                  "امزج إلى ‎-16..-14 LUFS", "audio")
    for asset in _list(film.get("assets")):
        asset = _dict(asset)
        name = asset.get("name") or "أصل"
        licence = _text(asset.get("licence")).lower()
        if not licence:
            f.add("publish-asset-no-licence", "error",
                  "الأصل %r بلا رخصة" % name, "أعلن رخصة كل أصل", "licence")
        elif licence in BLOCKED_LICENCES:
            f.add("publish-asset-blocked-licence", "error",
                  "الأصل %r رخصته %r — ممنوع الشحن"
                  % (name, asset.get("licence")),
                  "استخدم أصلًا مرخّصًا أو صوت المرجع بمصدره", "licence")
        if asset.get("kind") == "reference-audio" \
                and not _text(asset.get("source")):
            f.add("publish-asset-no-source", "error",
                  "صوت المرجع %r بلا مصدر" % name,
                  "سمِّ المرجع في source", "licence")
    if film.get("has_words"):
        captions = _list(film.get("captions"))
        if not captions:
            f.add("publish-words-no-captions", "error",
                  "كلام منطوق بلا ترجمة", "أضف ترجمة موقّتة", "captions")
        for cap in captions:
            cap = _dict(cap)
            start, end = _num(cap.get("start_s")), _num(cap.get("end_s"))
            if start is None or end is None or end <= start or start < 0 \
                    or (duration > 0 and end > duration):
                f.add("publish-caption-outside", "error",
                      "ترجمة %s-%s ث خارج فيلم %.2f ث"
                      % (cap.get("start_s"), cap.get("end_s"), duration),
                      "أبقِ كل ترجمة داخل الفيلم", "captions")
    review = film.get("visual_review")
    approved = bool(_dict(review).get("approved")) if review else False
    if review is None:
        if film.get("publish"):
            f.add("publish-visual-missing", "error",
                  "نشر مطلوب بلا مراجعة بصرية بشرية",
                  "إنسان يرى الرندر النهائي ويعتمده", "visual")
        else:
            f.add("publish-visual-pending", "warning",
                  "لا مراجعة بصرية بعد — الآلي وحده لا ينشر",
                  "راجع واعتمد قبل النشر", "visual")
    elif not approved:
        f.add("publish-visual-not-approved", "error",
              "المراجعة البصرية لم تعتمد", "أصلح المُعلَّم وأعد المراجعة",
              "visual")
    elif not _text(_dict(review).get("reviewer")):
        f.add("publish-visual-no-reviewer", "warning",
              "اعتماد بصري بلا اسم مراجع", "سجّل من اعتمد", "visual")
    waived = set()
    for w in _list(film.get("waivers")):
        w = _dict(w)
        if not w.get("code"):
            f.add("publish-waiver-no-code", "error", "تنازل بلا كود",
                  "تنازل بكود الملاحظة", "review")
        elif not _text(w.get("reason")):
            f.add("publish-waiver-no-reason", "error",
                  "تنازل عن %r بلا سبب" % w["code"],
                  "كل تنازل يحتاج سببًا", "review")
        else:
            waived.add(w["code"])
    other = {o["code"] for o in map(_dict, _list(
        film.get("other_gate_findings")))
        if o.get("severity") == "error" and o.get("code")}
    for code in sorted(other - waived):
        f.add("publish-unresolved-finding", "error",
              "بوابة أخرى منعت %r ولم يُتنازل عنه" % code,
              "أصلحه أو تنازل بسبب", "review")
    for code in sorted(waived - other):
        f.add("publish-waiver-unknown-code", "warning",
              "تنازل %r لا يطابق منعًا" % code,
              "تنازل فقط عمّا رُفع فعلًا", "review")
    return f.items, approved, {"waived": sorted(waived & other)}


def film_publish_gate_plan(film, publish=None):
    data = copy.deepcopy(_dict(film))
    if publish is not None:
        data["publish"] = bool(publish)
    findings, ready, extra = _publish_evaluate(data)
    return _finish("film_publish_gate", data, findings, ready, extra)


def film_publish_gate_check(plan):
    return _check("film_publish_gate", plan, _publish_evaluate)


def film_publish_gate_report(plan):
    return _report("film_publish_gate", "edit.film_publish_gate", plan,
                   film_publish_gate_check, film_publish_gate_text)


def film_publish_gate_text(plan):
    return _summary_text("film_publish_gate", "بوابة النشر", plan,
                 film_publish_gate_check)


def film_publish_gate_coverage():
    return _coverage("film_publish_gate")


# ------------------------------------------------------- مراجعة الموتيف
def _motif_evaluate(film):
    film = _dict(film)
    f = _Findings()
    duration = _num(film.get("duration_s"), 0.0) or 0.0
    if duration <= 0:
        f.add("motif-bad-duration", "error",
              "duration_s ‏%s ليست مدة موجبة" % duration,
              "أعلن مدة الفيلم", "motifs")
    ship = bool(film.get("ship"))
    seen = set()
    for motif in _list(film.get("motifs")):
        motif = _dict(motif)
        name = motif.get("name") or "motif"
        kind = _text(motif.get("kind"))
        if kind not in MOTIF_KINDS:
            f.add("motif-unknown-kind", "error",
                  "الموتيف %r نوعه %r غير معروف" % (name, motif.get("kind")),
                  "استخدم نوعًا مدمجًا أو custom بوصفة", "motifs")
        if name in seen:
            f.add("motif-duplicate-name", "error",
                  "اسم الموتيف %r مكرر" % name, "اسم مستقل لكل موتيف",
                  "motifs")
        seen.add(name)
        _span(f, "motif", "الموتيف %r" % name, _num(motif.get("start_s")),
              _num(motif.get("end_s")), duration, "motifs")
        if motif.get("deterministic") is not True:
            f.add("motif-not-deterministic", "error",
                  "الموتيف %r غير حتمي" % name,
                  "رندر من كود إطارًا بإطار بلا ساعة/عشوائية", "motifs")
        if kind == "custom" and not _text(motif.get("recipe")):
            f.add("motif-custom-no-recipe", "error",
                  "موتيف مخصص %r بلا وصفة" % name,
                  "اكتب وصفة التأليف", "custom")
    diff = film.get("diff")
    if diff is not None:
        diff = _dict(diff)
        if not diff.get("checkpoint"):
            f.add("motif-diff-no-checkpoint", "error",
                  "فرق بلا نقطة استعادة", "ابدأ التعديل من نقطة استعادة",
                  "diff")
        for change in _list(diff.get("changes")):
            change = _dict(change)
            if change.get("kind") not in ("added", "removed", "modified"):
                f.add("motif-diff-unknown-kind", "error",
                      "تغيير نوعه %r غير معروف" % change.get("kind"),
                      "added/removed/modified فقط", "diff")
            start, end = _num(change.get("start_s")), _num(change.get("end_s"))
            if start is None or end is None or end <= start:
                f.add("motif-diff-bad-span", "error", "تغيير بمدى غير موجب",
                      "بداية قبل النهاية", "diff")
            elif duration > 0 and (start < 0 or end > duration):
                f.add("motif-diff-outside", "error", "تغيير خارج الفيلم",
                      "أبقِ التغيير داخل الفيلم", "diff")
            if not _text(change.get("detail")):
                f.add("motif-diff-no-detail", "error", "تغيير بلا تفصيل",
                      "فصّل كل تغيير", "diff")
        decision = diff.get("decision")
        if decision is None:
            if ship:
                f.add("motif-diff-undecided", "error",
                      "شحن مطلوب وفرق بلا قرار", "اعتمد الكل أو ألغِ الكل",
                      "decision")
            else:
                f.add("motif-diff-pending", "warning", "فرق بانتظار قرار",
                      "قرر قبل الشحن", "decision")
        elif decision == "approved":
            if not _text(diff.get("reviewer")):
                f.add("motif-diff-no-reviewer", "warning",
                      "اعتماد فرق بلا اسم مراجع", "سجّل من اعتمد", "decision")
        elif decision != "reverted":
            f.add("motif-diff-bad-decision", "error",
                  "قرار الفرق %r ليس approved/reverted" % decision,
                  "اعتمد الكل أو ألغِ الكل", "decision")
    for tack in _list(film.get("tacks")):
        tack = _dict(tack)
        label = tack.get("text") or "tack"
        status = tack.get("status")
        if tack.get("outdated"):
            f.add("motif-tack-outdated", "error",
                  "سؤال مثبّت %r صار قديمًا" % label,
                  "أعد طرحه على المحتوى الحالي أو احسمه", "tacks")
        elif status == "open":
            f.add("motif-tack-open", "error",
                  "سؤال مثبّت %r مفتوح" % label, "احسمه قبل الشحن", "tacks")
        elif status == "answered":
            f.add("motif-tack-unresolved", "warning",
                  "سؤال %r أُجيب ولم يُحسم" % label, "أغلقه resolved",
                  "tacks")
        elif status != "resolved":
            f.add("motif-tack-unknown-status", "error",
                  "حالة سؤال %r هي %r" % (label, status),
                  "open/answered/resolved فقط", "tacks")
        start, end = _num(tack.get("start_s")), _num(tack.get("end_s"))
        if start is None or end is None or end <= start:
            f.add("motif-tack-bad-span", "error",
                  "سؤال %r بمدى غير موجب" % label, "بداية قبل النهاية",
                  "tacks")
        elif duration > 0 and (start < 0 or end > duration):
            f.add("motif-tack-outside", "error",
                  "سؤال %r خارج الفيلم" % label, "ثبّته داخل الفيلم", "tacks")
    review = film.get("review")
    approved = bool(_dict(review).get("approved")) if review else False
    if review is None:
        if ship:
            f.add("motif-review-missing", "error",
                  "شحن بلا مراجعة بشرية للموتيف والفرق",
                  "إنسان يعتمد قبل الشحن", "review")
        else:
            f.add("motif-review-pending", "warning",
                  "لا مراجعة بشرية بعد — الآلي وحده لا يشحن",
                  "راجع واعتمد قبل الشحن", "review")
    elif not approved:
        f.add("motif-review-not-approved", "error",
              "المراجعة البشرية لم تعتمد", "أصلح المُعلَّم وأعد المراجعة",
              "review")
    elif not _text(_dict(review).get("reviewer")):
        f.add("motif-review-no-reviewer", "warning",
              "اعتماد بلا اسم مراجع", "سجّل من اعتمد", "review")
    return f.items, approved, {}


def motif_review_plan(film, ship=None):
    data = copy.deepcopy(_dict(film))
    if ship is not None:
        data["ship"] = bool(ship)
    findings, ready, extra = _motif_evaluate(data)
    return _finish("motif_review", data, findings, ready, extra)


def motif_review_check(plan):
    return _check("motif_review", plan, _motif_evaluate)


def motif_review_report(plan):
    return _report("motif_review", "edit.motif_review", plan,
                   motif_review_check, motif_review_text)


def motif_review_text(plan):
    return _summary_text("motif_review", "مراجعة الموتيف", plan, motif_review_check)


def motif_review_coverage():
    return _coverage("motif_review")


# ------------------------------------------------------- بوابة الشحن
def _ship_raw(delivery):
    delivery = _dict(delivery)
    f = _Findings()
    file_ = _dict(delivery.get("file"))
    if not _text(file_.get("path")):
        f.add("ship-no-file", "error", "لا ملف مُسلّم معلن",
              "سمِّ ملف التسليم", "measured")
    measured = _dict(file_.get("measured"))
    if not measured:
        f.add("ship-no-measurement", "error", "الملف بلا قياسات",
              "قس الملف الفعلي وأعلن قياساته", "measured")
    else:
        declared = _dict(file_.get("declared"))
        for field in ("duration_s", "width", "height", "fps"):
            dec, mea = _num(declared.get(field)), _num(measured.get(field))
            if dec is None or mea is None:
                continue
            mismatch = abs(dec - mea) > SHIP_DURATION_TOL_S \
                if field == "duration_s" else dec != mea
            if mismatch:
                f.add("ship-declared-mismatch", "error",
                      "المعلن %s=%s لا يطابق المقاس %s"
                      % (field, declared.get(field), measured.get(field)),
                      "أعد القياس أو صحّح الإعلان", "measured")
        if measured.get("has_audio") is not True:
            f.add("ship-no-audio", "error", "الملف المقاس بلا صوت",
                  "سلّم ملفًا بصوت", "measured")
        else:
            loud = _num(measured.get("loudness_lufs"))
            if loud is None:
                f.add("ship-loudness-missing", "error",
                      "لا علوّ مقاس", "قس العلوّ LUFS", "loudness")
            elif loud < LUFS_MIN or loud > LUFS_MAX:
                f.add("ship-loudness-out-of-range", "error",
                      "العلوّ المقاس %.1f خارج ‎-16..-14" % loud,
                      "امزج إلى ‎-16..-14 LUFS", "loudness")
    for cue in _list(_dict(delivery.get("narration")).get("cues")):
        cue = _dict(cue)
        if cue.get("covered") is not True:
            f.add("ship-narration-uncovered", "error",
                  "إشارة تعليق %r غير مغطاة" % (cue.get("text") or "cue"),
                  "غطِّها صوتيًا أو احذفها", "narration")
    coverage = _num(measured.get("narration_coverage"))
    if coverage is not None and coverage < SHIP_NARRATION_MIN_COVERAGE:
        f.add("ship-narration-coverage-low", "error",
              "تغطية التعليق %.2f تحت %.2f"
              % (coverage, SHIP_NARRATION_MIN_COVERAGE),
              "غطِّ التعليق الناقص قبل الشحن", "narration")
    frames = _dict(delivery.get("frames"))
    if frames.get("returned") is not True:
        f.add("ship-frames-not-returned", "error",
              "لا إطارات مُعادة من الملف الفعلي",
              "أعد إطارات من MP4 نفسه", "frames")
    review = frames.get("review")
    approved = False
    if review is None:
        if delivery.get("ship"):
            f.add("ship-visual-not-checked", "error",
                  "شحن وإطارات لم يرها إنسان", "انظر الإطارات واعتمد",
                  "frames")
        else:
            f.add("ship-visual-pending", "warning",
                  "المراجعة البصرية not_checked بعد",
                  "انظر الإطارات قبل الشحن", "frames")
    else:
        review = _dict(review)
        status = _text(review.get("status"))
        if status == "approved":
            approved = True
            if not _text(review.get("reviewer")):
                f.add("ship-visual-no-reviewer", "warning",
                      "اعتماد بصري بلا اسم", "سجّل من رأى الإطارات",
                      "frames")
        elif status == "not_checked":
            if delivery.get("ship"):
                f.add("ship-visual-not-checked", "error",
                      "شحن ومراجعة not_checked", "انظر الإطارات واعتمد",
                      "frames")
            else:
                f.add("ship-visual-pending", "warning",
                      "المراجعة البصرية not_checked بعد",
                      "انظر الإطارات قبل الشحن", "frames")
        elif status == "rejected":
            f.add("ship-visual-rejected", "error",
                  "المراجعة البصرية رفضت", "أصلح وأعد التسليم", "frames")
        else:
            f.add("ship-visual-unknown-status", "error",
                  "حالة مراجعة %r غير معروفة" % status,
                  "approved/not_checked/rejected فقط", "frames")
    version = _dict(delivery.get("version"))
    render = _num(version.get("render_version"))
    latest = _num(version.get("latest_change_version"))
    if render is not None and latest is not None and render < latest:
        f.add("ship-stale-render", "error",
              "رندر %s أقدم من آخر تغيير %s — ملف قديم"
              % (version.get("render_version"),
                 version.get("latest_change_version")),
              "أعد الرندر بعد آخر تغيير", "versions")
    number, previous = _num(version.get("number")), _num(version.get("previous"))
    if number is not None and previous is not None and number <= previous:
        f.add("ship-version-not-increased", "error",
              "نسخة %s لا تتجاوز السابقة %s"
              % (version.get("number"), version.get("previous")),
              "ارفع رقم النسخة", "versions")
    if version.get("overwrites_previous") is True:
        f.add("ship-overwrites-previous", "error",
              "التسليم يكتب فوق تسليم سابق", "سلّم نسخة جديدة ثابتة",
              "versions")
    return f.items, approved


def _ship_evaluate(delivery):
    raw, approved = _ship_raw(delivery)
    findings, waived = _apply_accepted(
        raw, _dict(delivery).get("accepted"), "ship")
    return findings, approved, {"waived": waived}


def ship_gate_plan(delivery, ship=None):
    data = copy.deepcopy(_dict(delivery))
    if ship is not None:
        data["ship"] = bool(ship)
    findings, ready, extra = _ship_evaluate(data)
    return _finish("ship_gate", data, findings, ready, extra)


def ship_gate_check(plan):
    return _check("ship_gate", plan, _ship_evaluate)


def ship_gate_report(plan):
    return _report("ship_gate", "edit.ship_gate", plan,
                   ship_gate_check, ship_gate_text)


def ship_gate_text(plan):
    return _summary_text("ship_gate", "بوابة الشحن", plan, ship_gate_check)


def ship_gate_coverage():
    return _coverage("ship_gate")


# ------------------------------------------------------- فحص التصدير
def _export_raw(export):
    export = _dict(export)
    f = _Findings()
    file_ = _dict(export.get("file"))
    if not _text(file_.get("path")):
        f.add("export-no-file", "error", "لا ملف تصدير معلن",
              "سمِّ ملف الفيلم", "lengths")
    measured = _dict(file_.get("measured"))
    if not measured:
        f.add("export-no-measurement", "error", "التصدير بلا قياسات",
              "قس الملف وأعلن قياساته", "lengths")
    else:
        audio_s = _num(measured.get("audio_duration_s"))
        video_s = _num(measured.get("video_duration_s"))
        if audio_s is None or video_s is None:
            f.add("export-av-length-missing", "error",
                  "مدة صوت أو فيديو مقاسة ناقصة", "قس المدتين", "lengths")
        elif abs(audio_s - video_s) > EXPORT_AV_MAX_DRIFT_S:
            f.add("export-av-length-mismatch", "error",
                  "الصوت %.2f والفيديو %.2f يفترقان فوق 0.10 ث"
                  % (audio_s, video_s), "طابق المدتين قبل الرفع", "lengths")
        black = _num(measured.get("black_frames_interior"))
        if black is None:
            f.add("export-black-frames-missing", "error",
                  "لا عدّ إطارات سوداء داخلية", "امسح الإطارات السوداء",
                  "frames")
        elif black > 0:
            f.add("export-black-frames", "error",
                  "%d إطار أسود داخل الفيلم" % black,
                  "أصلح الفجوات السوداء", "frames")
        loud = _num(measured.get("loudness_lufs"))
        if loud is None:
            f.add("export-loudness-missing", "error", "لا علوّ مقاس",
                  "قس العلوّ LUFS", "loudness")
        elif loud < LUFS_MIN or loud > LUFS_MAX:
            f.add("export-loudness-out-of-range", "error",
                  "العلوّ %.1f خارج ‎-16..-14" % loud,
                  "امزج إلى ‎-16..-14 LUFS", "loudness")
        peak = _num(measured.get("true_peak_dbtp"))
        if peak is None:
            f.add("export-true-peak-missing", "error",
                  "لا قمة حقيقية مقاسة", "قس true peak", "loudness")
        elif peak > EXPORT_TRUE_PEAK_MAX_DBTP:
            f.add("export-true-peak-high", "error",
                  "القمة الحقيقية %.1f فوق ‎-1 dBTP" % peak,
                  "اخفض القمة إلى ‎-1 أو أقل", "loudness")
        present = _list(measured.get("sfx_present"))
        for name in _list(measured.get("sfx_declared")):
            if name not in present:
                f.add("export-sfx-missing", "error",
                      "المؤثر %r معلن وغير موجود في المزيج" % name,
                      "ضعه في المزيج أو احذف إعلانه", "sfx")
        film_mtime = _num(measured.get("mtime"))
        if film_mtime is None:
            f.add("export-freshness-unknown", "error",
                  "لا زمن تعديل للفيلم", "أعلن mtime الفيلم ومدخلاته",
                  "fresh")
        else:
            newest = None
            for inp in _list(measured.get("inputs")):
                mtime = _num(_dict(inp).get("mtime"))
                if mtime is not None and (newest is None or mtime > newest):
                    newest = mtime
            if newest is not None and newest > film_mtime:
                f.add("export-stale-film", "error",
                      "مدخل أحدث من الفيلم — تصدير قديم",
                      "أعد التصدير من المدخلات الحالية", "fresh")
        sha, recorded = measured.get("sha256"), measured.get("recorded_sha256")
        if not sha or not recorded:
            f.add("export-checksum-missing", "error",
                  "SHA-256 فعلي أو مسجل ناقص", "سجّل الهاش بجانب الفيلم",
                  "checksum")
        elif str(sha) != str(recorded):
            f.add("export-checksum-mismatch", "error",
                  "الهاش المسجل لا يطابق الفعلي",
                  "أعد حساب الهاش أو أعد التصدير", "checksum")
    for beat in _list(export.get("beats")):
        beat = _dict(beat)
        for key, label in (("first_frame", "الأول"), ("last_frame", "الأخير")):
            if beat.get(key) is not True:
                f.add("export-beat-missing-frame", "error",
                      "نبضة %r ينقصها إطارها %s في الورقة"
                      % (beat.get("id") or "beat", label),
                      "ضع أول وآخر إطار لكل نبضة", "beats")
    sheet = _dict(export.get("sheet"))
    upload = bool(export.get("upload"))
    approved = False
    if not sheet:
        if upload:
            f.add("export-sheet-missing", "error",
                  "رفع بلا ورقة فحص نبضات", "ابنِ الورقة واقرأها", "beats")
        else:
            f.add("export-sheet-pending", "warning",
                  "لا ورقة فحص بعد", "ابنِها قبل الرفع", "beats")
    else:
        if sheet.get("read") is not True:
            if upload:
                f.add("export-sheet-not-read", "error",
                      "رفع وورقة الفحص لم تُقرأ", "اقرأها قبل الإبلاغ",
                      "beats")
            else:
                f.add("export-sheet-pending", "warning",
                      "ورقة الفحص لم تُقرأ بعد", "اقرأها قبل الرفع", "beats")
        review = sheet.get("review")
        if review is None:
            if upload:
                f.add("export-sheet-not-approved", "error",
                      "رفع بلا اعتماد بشري للورقة", "إنسان يعتمد الورقة",
                      "beats")
            else:
                f.add("export-sheet-pending", "warning",
                      "لا اعتماد بشري للورقة بعد", "اعتمد قبل الرفع",
                      "beats")
        else:
            review = _dict(review)
            status = _text(review.get("status"))
            if status == "approved":
                approved = True
                if not _text(review.get("reviewer")):
                    f.add("export-sheet-no-reviewer", "warning",
                          "اعتماد ورقة بلا اسم", "سجّل من اعتمد", "beats")
            elif status == "rejected":
                f.add("export-sheet-rejected", "error",
                      "الورقة مرفوضة بشريًا", "أصلح وأعد الفحص", "beats")
            elif upload:
                f.add("export-sheet-not-approved", "error",
                      "رفع وحالة الورقة %r" % status, "اعتمد الورقة أولًا",
                      "beats")
            else:
                f.add("export-sheet-pending", "warning",
                      "اعتماد الورقة معلّق (%r)" % status,
                      "اعتمد قبل الرفع", "beats")
    taste = _dict(export.get("taste"))
    hold = _num(taste.get("opening_hold_s"))
    if hold is not None and hold > EXPORT_OPENING_HOLD_MAX_S:
        f.add("export-taste-opening-hold", "warning",
              "الافتتاح يمسك صورة %.1f ث فوق 5" % hold,
              "قصّر الافتتاح (ذوق فقط، لا يمنع)", "taste")
    share = _num(taste.get("generated_share"))
    if share is not None and share > EXPORT_GENERATED_MAX_SHARE:
        f.add("export-taste-generated-share", "warning",
              "حصة اللقطات المولّدة %.2f فوق 0.5" % share,
              "قلّل المولّد (ذوق فقط، لا يمنع)", "taste")
    similar = _num(taste.get("previous_similarity"))
    if similar is not None and similar > EXPORT_PREVIOUS_SIMILARITY_MAX:
        f.add("export-taste-too-close", "warning",
              "التشابه مع السابق %.2f فوق 0.8" % similar,
              "نوّع عن الحلقات السابقة (ذوق فقط، لا يمنع)", "taste")
    return f.items, approved


def _export_evaluate(export):
    raw, approved = _export_raw(export)
    findings, waived = _apply_accepted(
        raw, _dict(export).get("accepted"), "export")
    unconfirmed = _list(_dict(_dict(export).get("sheet")).get("unconfirmed"))
    return findings, approved, {"waived": waived,
                                "unconfirmed": list(unconfirmed)}


def export_check_plan(export, upload=None):
    data = copy.deepcopy(_dict(export))
    if upload is not None:
        data["upload"] = bool(upload)
    findings, ready, extra = _export_evaluate(data)
    return _finish("export_check", data, findings, ready, extra)


def export_check_check(plan):
    return _check("export_check", plan, _export_evaluate)


def export_check_report(plan):
    return _report("export_check", "edit.export_check", plan,
                   export_check_check, export_check_text)


def export_check_text(plan):
    return _summary_text("export_check", "فحص التصدير", plan, export_check_check)


def export_check_coverage():
    return _coverage("export_check")


# ------------------------------------------------------- اعتماد البوابتين
def _two_gate_raw(d):
    d = _dict(d)
    f = _Findings()
    if not _text(_dict(d.get("film")).get("name")):
        f.add("two_gate-no-film", "error", "لا اسم فيلم معلن",
              "سمِّ الفيلم", "intent")
    intent = _dict(d.get("intent"))
    if not intent:
        f.add("two_gate-no-intent", "error", "لا سجل نية",
              "اكتب النية واعتمدها قبل الرندر", "intent")
    intent_approved = bool(intent.get("approved"))
    if intent and not intent_approved:
        f.add("two_gate-intent-unapproved", "error", "النية غير معتمدة",
              "اعتماد بشري قبل الرندر", "intent")
    if intent_approved and not _text(intent.get("reviewer")):
        f.add("two_gate-intent-unnamed", "warning",
              "اعتماد نية بلا اسم إنسان", "سمِّ المعتمِد", "intent")
    preview = _dict(d.get("preview"))
    verdict = preview.get("verdict")
    if not preview:
        f.add("two_gate-no-preview", "error", "لا معاينة",
              "رندر معاينة 720p أولًا", "preview")
    preview_height = _num(preview.get("height"))
    if preview and preview_height is None:
        f.add("two_gate-preview-no-height", "error", "معاينة بلا طول",
              "أعلن طول المعاينة", "preview")
    elif preview and preview_height != TWO_GATE_PREVIEW_HEIGHT:
        f.add("two_gate-preview-not-720", "error",
              "طول المعاينة %s ليس 720" % preview.get("height"),
              "المعاينة 720p", "preview")
    if preview and not verdict:
        f.add("two_gate-preview-no-verdict", "error",
              "معاينة بلا حكم بشري", "سجّل الحكم قبل النهائي", "preview")
    elif preview and verdict not in TWO_GATE_VERDICTS:
        f.add("two_gate-preview-bad-verdict", "error",
              "حكم المعاينة %r غير معروف" % verdict,
              "approved/changes_requested/rejected فقط", "preview")
    if preview and verdict and not _text(preview.get("reviewer")):
        f.add("two_gate-preview-unreviewed", "warning",
              "حكم معاينة بلا اسم مراجع", "سمِّ صاحب الحكم", "preview")
    final = _dict(d.get("final"))
    if not final:
        f.add("two_gate-no-final", "error", "لا رندر نهائي",
              "رندر النهائي بعد الحكم", "resolution")
    final_height = _num(final.get("height"))
    if final and final_height is None:
        f.add("two_gate-final-no-height", "error", "نهائي بلا طول",
              "أعلن طول النهائي", "resolution")
    elif final and final_height not in TWO_GATE_FINAL_HEIGHTS:
        f.add("two_gate-final-bad-height", "error",
              "طول النهائي %s ليس 720/1080" % final.get("height"),
              "النهائي 720p أو 1080p مبرّر", "resolution")
    elif final and final_height == 1080 \
            and not _text(final.get("justification_1080")):
        f.add("two_gate-final-not-720-unjustified", "error",
              "نهائي 1080p بلا تبرير مكتوب",
              "برّر 1080p كتابة أو ارجع 720p", "resolution")
    preview_at = _num(preview.get("rendered_at"))
    final_at = _num(final.get("rendered_at"))
    intent_at = _num(intent.get("approved_at"))
    verdict_at = _num(preview.get("verdict_at"))
    times = [t for t in (preview_at, final_at) if t is not None]
    if intent_approved and intent_at is not None and times \
            and intent_at > min(times):
        f.add("two_gate-intent-late", "error",
              "النية اعتُمدت %.1f بعد بدء أول رندر %.1f"
              % (intent_at, min(times)),
              "اعتمد النية قبل أي رندر", "order")
    if verdict == "rejected" and final:
        f.add("two_gate-rejected-proceeds", "error",
              "معاينة مرفوضة ومع ذلك يوجد نهائي",
              "لا نهائي من معاينة مرفوضة", "verdict")
    if verdict == "changes_requested":
        requested = [str(c) for c in _list(preview.get("changes_requested"))]
        addressed = [str(c) for c in _list(final.get("changes_addressed"))]
        missing = [c for c in requested if c not in addressed]
        if missing:
            f.add("two_gate-changes-unaddressed", "error",
                  "%d تغيير مطلوب غير معالَج: %s"
                  % (len(missing), "، ".join(missing)),
                  "عالج كل تغيير أو سجّل حكمًا جديدًا", "verdict")
    if final_at is not None and verdict_at is not None \
            and final_at < verdict_at:
        f.add("two_gate-final-before-preview", "error",
              "النهائي رُندر %.1f قبل حكم المعاينة %.1f"
              % (final_at, verdict_at),
              "انتظر حكم المعاينة قبل النهائي", "order")
    return f.items, intent_approved, verdict


def _two_gate_evaluate(d):
    raw, intent_approved, verdict = _two_gate_raw(d)
    findings, waived = _apply_accepted(raw, _dict(d).get("accepted"),
                                       "two_gate")
    ready = intent_approved and verdict == "approved"
    return findings, ready, {"waived": waived,
                             "intent_approved": intent_approved,
                             "preview_verdict": verdict}


def two_gate_approval_plan(d):
    data = copy.deepcopy(_dict(d))
    findings, ready, extra = _two_gate_evaluate(data)
    return _finish("two_gate_approval", data, findings, ready, extra)


def two_gate_approval_check(plan):
    return _check("two_gate_approval", plan, _two_gate_evaluate)


def two_gate_approval_report(plan):
    return _report("two_gate_approval", "edit.two_gate_approval", plan,
                   two_gate_approval_check, two_gate_approval_text)


def two_gate_approval_text(plan):
    return _summary_text("two_gate_approval", "اعتماد البوابتين", plan,
                 two_gate_approval_check)


def two_gate_approval_coverage():
    return _coverage("two_gate_approval")


# ------------------------------------------------------- الحتمية
def _is_sha(value):
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdefABCDEF" for c in value)


def _determinism_raw(d):
    d = _dict(d)
    f = _Findings()
    if not _text(_dict(d.get("film")).get("name")):
        f.add("determinism-no-film", "error", "لا اسم فيلم معلن",
              "سمِّ الفيلم", "closure")
    closure = _dict(d.get("closure"))
    inputs = _list(closure.get("inputs"))
    if not closure or not inputs:
        f.add("determinism-no-closure", "error",
              "لا إغلاق مدخلات مهشّش", "اجمع كل مدخل بهاشه", "closure")
    else:
        for entry in inputs:
            entry = _dict(entry)
            if not _is_sha(entry.get("sha256")):
                f.add("determinism-input-unhashed", "error",
                      "مدخل %r بلا SHA-256 صالح"
                      % (entry.get("path") or "input"),
                      "هشّش كل مدخل", "closure")
    closure_hash = closure.get("hash")
    if not _is_sha(closure_hash):
        f.add("determinism-no-closure-hash", "error",
              "الإغلاق بلا هاش كلي صالح", "هشّش الإغلاق كله", "closure")
    if d.get("seed") is None:
        f.add("determinism-no-seed", "error", "لا بذرة معلنة",
              "أعلن بذرة كل سحب عشوائي", "seed")
    random_ = _dict(d.get("random"))
    if not random_.get("seeded", True):
        f.add("determinism-unseeded-random", "error",
              "مصدر العشوائية غير مبذور من البذرة", "ابذر كل سحب", "seed")
    draws = _num(random_.get("unseeded_draws"), 0.0) or 0.0
    if draws > 0:
        f.add("determinism-unseeded", "error",
              "%d سحب غير مبذور أثناء الرندر" % int(draws),
              "ابذر كل سحب من البذرة المعلنة", "seed")
    clock = _dict(d.get("clock"))
    if clock.get("kind") != "rational":
        f.add("determinism-wall-clock", "error",
              "الساعة %r ليست ساعة إطارات كسرية" % clock.get("kind"),
              "الزمن = رقم الإطار / fps", "clock")
    else:
        fps = _num(clock.get("fps"))
        if fps is None or fps <= 0:
            f.add("determinism-bad-clock", "error",
                  "ساعة كسرية بلا fps موجب", "أعلن fps", "clock")
    renders = _list(d.get("renders"))
    repeat_verified = False
    if len(renders) < 2:
        f.add("determinism-no-repeat", "error",
              "أقل من رندرين — التكرار غير مثبت",
              "رندر مرتين وقارن الهاشات", "repeat")
    else:
        hashes, missing = [], False
        for render in renders:
            frame_hashes = _dict(render).get("frame_hashes")
            if not isinstance(frame_hashes, list) or not frame_hashes:
                missing = True
            else:
                hashes.append([str(h) for h in frame_hashes])
        if missing:
            f.add("determinism-no-frame-hashes", "error",
                  "رندر بلا هاشات إطارات", "سجّل SHA-256 لكل إطار",
                  "repeat")
        elif len({len(h) for h in hashes}) > 1:
            f.add("determinism-frame-count", "error",
                  "الرندران بعدد إطارات مختلف",
                  "نفس الإغلاق بنفس عدد الإطارات", "repeat")
        elif any(h != hashes[0] for h in hashes[1:]):
            first = next(i for i, h in enumerate(zip(*hashes))
                         if len(set(h)) > 1)
            f.add("determinism-hash-mismatch", "error",
                  "الرندران يختلفان عند الإطار %d" % first,
                  "ابحث عمّا تسرّب خارج الإغلاق", "repeat")
        else:
            repeat_verified = True
        if any(_dict(r).get("sampled") for r in renders):
            f.add("determinism-sampled-repeat", "warning",
                  "التكرار فُحص على عيّنة إطارات فقط",
                  "قارن كل هاش إطار", "repeat")
    env = _dict(d.get("env"))
    if not env.get("pinned"):
        f.add("determinism-env-unpinned", "error",
              "بيئة الرندر غير مثبّتة", "سجّل إصدار كل أداة", "env")
    else:
        for tool in _list(env.get("tools")):
            tool = _dict(tool)
            if not _text(tool.get("version")):
                f.add("determinism-tool-unversioned", "warning",
                      "أداة %r مثبّتة بلا إصدار مسجل"
                      % (tool.get("name") or "unnamed"),
                      "سجّل إصدار كل أداة", "env")
    render_hash = d.get("render_closure_hash")
    if _is_sha(closure_hash) and _is_sha(render_hash) \
            and render_hash != closure_hash:
        f.add("determinism-stale-render", "error",
              "هاش إغلاق الرندر لا يطابق المدخلات الحالية",
              "أعد الرندر من المدخلات الحالية", "stale")
    elif _is_sha(closure_hash) and not _is_sha(render_hash):
        f.add("determinism-no-render-hash", "warning",
              "الرندر بلا هاش إغلاق — حداثته غير مثبتة",
              "سجّل هاش الإغلاق بجانب كل رندر", "stale")
    return f.items, repeat_verified, closure_hash, render_hash


def _determinism_evaluate(d):
    raw, verified, closure_hash, render_hash = _determinism_raw(d)
    findings, waived = _apply_accepted(raw, _dict(d).get("accepted"),
                                       "determinism")
    return findings, verified, {"waived": waived,
                                "repeat_verified": verified,
                                "closure_hash": closure_hash,
                                "render_closure_hash": render_hash}


def determinism_plan(d):
    data = copy.deepcopy(_dict(d))
    findings, ready, extra = _determinism_evaluate(data)
    return _finish("determinism", data, findings, ready, extra)


def determinism_check(plan):
    return _check("determinism", plan, _determinism_evaluate)


def determinism_report(plan):
    return _report("determinism", "edit.determinism", plan,
                   determinism_check, determinism_text)


def determinism_text(plan):
    return _summary_text("determinism", "الحتمية", plan, determinism_check)


def determinism_coverage():
    return _coverage("determinism")


# ------------------------------------------------------- مزامنة المقاطع
def _segment_raw(d):
    d = _dict(d)
    f = _Findings()
    fps = _num(d.get("fps"), 30.0)
    if fps is None or fps <= 0:
        fps = 30.0
    frame = 1.0 / fps
    film = _dict(d.get("film"))
    if not _text(film.get("name")):
        f.add("segment_sync-no-film", "error", "لا اسم فيلم معلن",
              "سمِّ الفيلم", "segments")
    audio_s = _num(film.get("duration_s"))
    if audio_s is None or audio_s <= 0:
        f.add("segment_sync-no-audio", "error",
              "لا مدة صوت مقاسة معلنة", "قس الصوت وأعلن مدته", "total")
        audio_s = None
    segments = _list(d.get("segments"))
    if not segments:
        f.add("segment_sync-no-segments", "error",
              "لا مقاطع تعليق معلنة", "قسّم التعليق مقاطع مسماة",
              "segments")
    total_declared, timed = 0.0, []
    for i, entry in enumerate(segments):
        entry = _dict(entry)
        name = _text(entry.get("name"))
        label = name or (i + 1)
        if not name:
            f.add("segment_sync-unnamed-segment", "warning",
                  "المقطع %d بلا اسم" % (i + 1,),
                  "سمِّ كل مقطع ليُسمّى الانحراف", "segments")
        duration = _num(entry.get("duration_s"))
        if duration is None or duration <= 0:
            f.add("segment_sync-no-duration", "error",
                  "المقطع %r بلا مدة معلنة موجبة" % label,
                  "أعلن مدة موجبة لكل مقطع", "segments")
            continue
        total_declared += duration
        start = _num(entry.get("start_s"))
        if start is None or start < 0:
            f.add("segment_sync-no-start", "error",
                  "المقطع %r بلا زمن بداية" % label,
                  "أعلن بداية كل مقطع", "coverage")
            continue
        timed.append({"name": label, "start": start, "duration": duration})
        measured = _num(entry.get("measured_s"))
        if measured is None:
            f.add("segment_sync-no-measured", "error",
                  "المقطع %r بلا مدة مقاسة" % label,
                  "قس المقطع وسجّل مدته", "measured")
        else:
            drift = abs(measured - duration)
            if drift > SEGMENT_TOL_S:
                f.add("segment_sync-segment-drift", "error",
                      "المقطع %r ينحرف %.2f ث (معلن %.2f، مقاس %.2f)"
                      % (label, drift, duration, measured),
                      "أعد توقيت المقطع أو رندره", "measured")
            elif drift > SEGMENT_WARN_S:
                f.add("segment_sync-segment-drift-warn", "warning",
                      "المقطع %r ينحرف %.2f ث" % (label, drift),
                      "راقب الانحراف وأعد التوقيت إن كبر", "measured")
    if audio_s is not None and segments \
            and abs(total_declared - audio_s) > SEGMENT_TOTAL_TOL_S:
        f.add("segment_sync-total-drift", "error",
              "المقاطع تجمع %.2f ث والصوت %.2f ث"
              % (total_declared, audio_s),
              "اجعل المقاطع تجمع مدة الصوت", "total")
    if timed:
        if timed[0]["start"] > frame:
            f.add("segment_sync-late-start", "error",
                  "أول مقطع يبدأ %.2f ث لا صفر" % timed[0]["start"],
                  "ابدأ أول مقطع عند صفر", "coverage")
        for prev, cur in zip(timed, timed[1:]):
            prev_end = prev["start"] + prev["duration"]
            if cur["start"] < prev_end - frame:
                f.add("segment_sync-overlap", "error",
                      "المقطع %r يتداخل مع سابقه" % cur["name"],
                      "ألصق المقاطع بلا تداخل", "coverage")
            elif cur["start"] > prev_end + frame:
                f.add("segment_sync-gap", "error",
                      "فجوة قبل المقطع %r" % cur["name"],
                      "ألصق المقاطع بلا فجوات", "coverage")
        if audio_s is not None:
            last_end = timed[-1]["start"] + timed[-1]["duration"]
            if abs(last_end - audio_s) > frame:
                f.add("segment_sync-uncovered-tail", "error",
                      "آخر مقطع ينتهي %.2f والصوت %.2f"
                      % (last_end, audio_s),
                      "غطِّ الصوت حتى نهايته", "coverage")
    done = bool(d.get("done"))
    if not done:
        f.add("segment_sync-not-done", "error",
              "المشهد لم يعلن الانتهاء", "لا تقبل فيلمًا لم ينتهِ", "done")
    last_frame = _num(d.get("last_frame_s"))
    if last_frame is None:
        f.add("segment_sync-no-last-frame", "warning",
              "لا زمن آخر إطار معلن", "سجّل زمن آخر إطار", "done")
    elif audio_s is not None and last_frame < audio_s - frame:
        f.add("segment_sync-early-end", "error",
              "آخر إطار %.2f قبل نهاية الصوت %.2f"
              % (last_frame, audio_s),
              "مدّ المشهد لنهاية الصوت", "done")
    return f.items, done, audio_s, round(total_declared, 6)


def _segment_evaluate(d):
    raw, done, audio_s, total = _segment_raw(d)
    findings, waived = _apply_accepted(raw, _dict(d).get("accepted"),
                                       "segment_sync")
    return findings, done, {"waived": waived, "done": done,
                            "audio_s": audio_s, "total_declared_s": total}


def segment_sync_plan(d):
    data = copy.deepcopy(_dict(d))
    findings, ready, extra = _segment_evaluate(data)
    return _finish("segment_sync", data, findings, ready, extra)


def segment_sync_check(plan):
    return _check("segment_sync", plan, _segment_evaluate)


def segment_sync_report(plan):
    return _report("segment_sync", "edit.segment_sync", plan,
                   segment_sync_check, segment_sync_text)


def segment_sync_text(plan):
    return _summary_text("segment_sync", "مزامنة المقاطع", plan, segment_sync_check)


def segment_sync_coverage():
    return _coverage("segment_sync")


# ---------------------------------------------------------- ربط السجل
def _handler(plan_fn, report_fn, wrap_key=None):
    def handle(payload):
        if not isinstance(payload, dict):
            raise ValueError("payload must be a dict")
        data = payload.get(wrap_key) if wrap_key else None
        if not isinstance(data, dict):
            data = payload
        return report_fn(plan_fn(data))
    return handle


HANDLERS = {
    "edit.film_publish_gate": _handler(
        film_publish_gate_plan, film_publish_gate_report, "film"),
    "edit.motif_review": _handler(
        motif_review_plan, motif_review_report, "film"),
    "edit.ship_gate": _handler(ship_gate_plan, ship_gate_report, "delivery"),
    "edit.export_check": _handler(
        export_check_plan, export_check_report, "export"),
    "edit.two_gate_approval": _handler(
        two_gate_approval_plan, two_gate_approval_report),
    "edit.determinism": _handler(determinism_plan, determinism_report),
    "edit.segment_sync": _handler(segment_sync_plan, segment_sync_report),
}

INFO = {
    "edit.film_publish_gate": (
        "بوابة نشر الفيلم: صيغة وصوت ورخص وترجمة ومراجعة بصرية",
        "film{title,duration_s,width,height,fps,container,audio_tracks[],assets[],captions[],visual_review}"),
    "edit.motif_review": (
        "مراجعة الموتيف: تراكبات حتمية وفرق خط زمني وأسئلة مثبّتة",
        "film{duration_s,motifs[],diff,tacks[],review,ship?}"),
    "edit.ship_gate": (
        "بوابة شحن التسليم: قياس وعلوّ وتعليق وإطارات ونسخ ثابتة",
        "delivery{file,narration,frames,version,accepted[],ship?}"),
    "edit.export_check": (
        "فحص التصدير قبل الرفع: مدد وسواد وعلوّ ومؤثرات وهاش وذوق",
        "export{file,beats[],sheet,taste,accepted[],upload?}"),
    "edit.two_gate_approval": (
        "اعتماد البوابتين: نية معتمدة ثم معاينة 720p بحكم قبل النهائي",
        "film,intent,preview,final,accepted[]"),
    "edit.determinism": (
        "عقد الحتمية: إغلاق مهشّش وبذرة وساعة كسرية ورندران متطابقان",
        "film,closure,seed,random,clock,renders[],env,accepted[]"),
    "edit.segment_sync": (
        "مزامنة مدد المقاطع مع الصوت: مجموع وتغطية وانحراف وانتهاء",
        "film{name,duration_s},fps?,segments[],done,last_frame_s,accepted[]"),
}
