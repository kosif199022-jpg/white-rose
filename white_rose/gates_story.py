"""بوابات القصة والإخراج: 13 بوابة قرار قبل التسليم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة بوابات
القلم الحي عند نقطة التثبيت HEAD 3a9a48c (أمر مالك
2026-12-10): ``project_bible`` و``checkin`` و``studio_review``
و``critic`` و``explainer_rubric`` و``render_oracle`` في
``engine/film_check.py``، و``six_beat`` و``project_truth`` في
``engine/film_pipeline.py``، و``style_crosswalk`` (39 أسلوبًا)
في ``engine/film_styles.py``، و``camera_moves`` في
``engine/film_camera.py``، و``lyric_story`` و``lyric_align``
و``live_lyrics`` و``rtl_caption`` و``tashkeel`` في
``engine/film_typography.py``.

التنفيذ هنا من الصفر بمكتبة Python القياسية وحدها: لا استيراد
من القلم، لا نسخ حرفي، لا copyleft. الكتالوجات والعتبات
المدروسة محفوظة كبيانات (39 أسلوبًا بحالاتها 9 مغطاة/11
جزئية/19 جديدة، 17 حركة كاميرا + 10 انتقالات بمعاملاتها
وحالاتها، عتبات الصوت والتعرّض والقراءة)، والصياغات والبنية
للوردة.

دمج موثّق: ``rtl_caption`` و``tashkeel`` ليستا قدرتين
مستقلتين هنا؛ هما فحصان فرعيان داخل ``text.lyric_align``
و``text.live_lyrics`` (انظر :func:`rtl_line_findings` و
:func:`tashkeel_line_findings`)، فيُفحص نص كل سطر كلمات
اتجاهًا وتشكيلًا قبل أن يمرّ التوقيت أو التمرير. انحراف
واحد معلن: القلم يقارن النص المرسوم بناتج محرّك تشكيل
خارجي؛ هنا لا محرّك تشكيل (stdlib فقط)، فالمقارنة على ترتيب
الكلمات البصري المتوقع، والنص المحروق بأشكال عرض
(presentation forms) يُقبل كمُشكَّل دون التحقق من ترتيبه
الداخلي — التشكيل نفسه مهمة المُصيِّر لا البوابة.

كل بوابة: ``*_plan`` يبني/يتحقق من المدخل، ``*_check``
يعيد اشتقاق النتائج من المدخل المخزّن (لا يثق بقائمة نتائج
جاهزة)، ``*_report`` يجمع الفحص ونصًا عربيًا. الأخطاء تمنع
التسليم (``ok=False``) والتحذيرات تمرّ. المدخل المشوّه
بنيويًا (مفاتيح ناقصة/زائدة، درجات خارج النطاق) يرفع
``ValueError`` يسمّي البديل، كما في النمط المدروس.
"""

import math
import re
import unicodedata

# ------------------------------------------------------------ أدوات عامة

LOUDNESS_BAND = (-16.0, -14.0)     # LUFS: نطاق قبول المكس
TRUE_PEAK_MAX_DB = -1.5             # سقف الذروة الحقيقية
READ_CHARS_PER_SECOND = 15.0        # سرعة قراءة الترجمة
MIN_SUBTITLE_S = 0.5                # أقل زمن بقاء ترجمة
MAX_CHARS_PER_LINE = 42             # أقصى حروف سطر الكلمات
MAX_CHARS_STRETCH = 50              # تمديد الكلمة الأخيرة


def _finding(code, severity, message, hint="", **extra):
    row = {"code": code, "severity": severity,
           "message": message, "hint": hint}
    row.update(extra)
    return row


def _counts(findings):
    errors = sum(1 for f in findings if f["severity"] == "error")
    return errors, len(findings) - errors


def _by_code(findings):
    out = {}
    for f in findings:
        out[f["code"]] = out.get(f["code"], 0) + 1
    return out


def _num(value):
    """float أو None إن لم يكن عددًا حقيقيًا (bool مرفوض)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _text_lines(findings):
    return ["[%s] %s" % (f["code"], f["message"]) for f in findings]


# ============================================ 1) direct.project_bible
# رحلة تسع مراحل بموافقات منفصلة للسيناريو والدليل البصري
# والستوري بورد؛ مراسٍ للشخصيات والأماكن، لقطات بمعرّفات،
# قرارات استمرارية، خطوة آمنة تالية، ونقطة حفظ قابلة للنسخ.

BIBLE_STAGES = ("discovery", "screenplay", "visual_bible",
                "storyboard", "sound", "setup", "generate",
                "review", "deliver")
BIBLE_APPROVAL_STAGES = ("screenplay", "visual_bible", "storyboard")
BIBLE_STAGE_STATUSES = ("done", "in_progress", "pending")
BIBLE_ANCHOR_MIN = 8
BIBLE_GUARANTEES = ("journey", "approvals", "anchors", "shots",
                    "continuity", "checkpoint")


def _bible_rows(raw, keys):
    rows = []
    for item in raw if isinstance(raw, list) else []:
        item = item if isinstance(item, dict) else {}
        rows.append({k: item.get(k) for k in keys})
    return rows


def _bible_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("gates_story: project_bible must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    bible = d.get("bible") if isinstance(d.get("bible"), dict) else {}
    checkpoint = d.get("checkpoint") \
        if isinstance(d.get("checkpoint"), dict) else {}
    return {
        "film": {"name": film.get("name")},
        "stages": _bible_rows(d.get("stages"), ("stage", "status")),
        "approvals": _bible_rows(d.get("approvals"),
                                 ("stage", "approved", "revision")),
        "bible": {
            "characters": _bible_rows(bible.get("characters"),
                                      ("name", "anchor")),
            "locations": _bible_rows(bible.get("locations"),
                                     ("name", "anchor")),
            "shots": _bible_rows(bible.get("shots"),
                                 ("id", "character", "location")),
            "continuity": _bible_rows(bible.get("continuity"),
                                      ("shot", "decision")),
            "issues": _bible_rows(bible.get("issues"),
                                  ("text", "shot", "open")),
            "next_step": bible.get("next_step")},
        "checkpoint": {"text": checkpoint.get("text"),
                       "copies": checkpoint.get("copies")},
        "accepted": _bible_rows(d.get("accepted"), ("code", "reason")),
    }


def _bible_raw(d):
    """نتائج خام + (اكتمال، قابلية استئناف) قبل قبول أي تجاوز."""
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append(_finding(code, severity, message, hint,
                                 guarantee=guarantee))

    film_ok = bool(str(d["film"].get("name") or "").strip())
    if not film_ok:
        add("project-bible-no-film", "error",
            "لا اسم فيلم معلن", "سمِّ الفيلم الذي يخصه الدليل",
            "journey")
    seen, declared, status_of = {}, [], {}
    for row in d["stages"]:
        slug, status = row["stage"], row["status"]
        if slug not in BIBLE_STAGES:
            add("project-bible-unknown-stage", "error",
                "المرحلة %r ليست من مراحل الرحلة التسع" % (slug,),
                "استخدم: " + "، ".join(BIBLE_STAGES), "journey")
        elif slug in seen:
            add("project-bible-duplicate-stage", "error",
                "مرحلة %s معلنة مرتين" % slug,
                "أعلن كل مرحلة مرة واحدة", "journey")
        else:
            seen[slug] = row
            declared.append(slug)
            status_of[slug] = status
        if status not in BIBLE_STAGE_STATUSES:
            add("project-bible-bad-status", "error",
                "حالة مرحلة %s هي %r" % (slug, status),
                "الحالة: done أو in_progress أو pending", "journey")
    for slug in BIBLE_STAGES:
        if slug not in seen:
            add("project-bible-missing-stage", "error",
                "مرحلة %s غير معلنة" % slug,
                "أعلن المراحل التسع كلها", "journey")
    if declared != [s for s in BIBLE_STAGES if s in declared]:
        add("project-bible-stage-order", "error",
            "المراحل ليست بترتيب الرحلة",
            "رتّبها: " + " ← ".join(BIBLE_STAGES), "journey")
    stages_complete = declared == list(BIBLE_STAGES)

    approved = {}
    for row in d["approvals"]:
        stage = row["stage"]
        if isinstance(stage, (list, tuple)):
            if len(stage) != 1:
                add("project-bible-bulk-approval", "error",
                    "سجل موافقة واحد يسمّي %d مراحل — لا توافق "
                    "على الثلاث دفعة واحدة" % len(stage),
                    "وافق على السيناريو والدليل البصري والستوري "
                    "بورد في سجلات منفصلة", "approvals")
                continue
            stage = stage[0]
        if stage not in BIBLE_APPROVAL_STAGES:
            add("project-bible-approval-unknown-stage", "error",
                "موافقة لمرحلة %r لا تأخذ موافقات" % (stage,),
                "الموافقات للسيناريو والدليل البصري والستوري "
                "بورد فقط", "approvals")
            continue
        if not row["approved"]:
            continue
        rev = row["revision"]
        if not (isinstance(rev, int) and not isinstance(rev, bool)
                and rev >= 1):
            add("project-bible-approval-no-revision", "error",
                "موافقة %s بلا رقم مراجعة" % stage,
                "سجّل رقم المراجعة المعتمدة", "approvals")
        approved[stage] = True
    for slug in BIBLE_APPROVAL_STAGES:
        if status_of.get(slug) == "done" and slug not in approved:
            add("project-bible-no-approval", "error",
                "مرحلة %s منتهية بلا موافقة" % slug,
                "وافق عليها في سجلها قبل إعلان انتهائها",
                "approvals")
    if status_of.get("generate") == "done" and any(
            s not in approved for s in BIBLE_APPROVAL_STAGES):
        add("project-bible-generate-before-approval", "error",
            "التوليد منتهٍ وموافقة ناقصة — الجلسة الأولى تنتهي "
            "بخطة لا بفيديو مُصيَّر",
            "أكمل الموافقات الثلاث قبل التوليد", "approvals")

    bible = d["bible"]
    characters = bible["characters"]
    if not characters:
        add("project-bible-no-characters", "error",
            "لا شخصية معلنة", "أعلن شخصية واحدة على الأقل بمرساة",
            "anchors")
    char_names, anchored = set(), False
    for kind, rows, names in (("شخصية", characters, char_names),
                              ("مكان", bible["locations"], set())):
        for row in rows:
            name = row["name"]
            anchor = str(row["anchor"] or "").strip()
            if name:
                names.add(name)
            if not name or not anchor:
                add("project-bible-anchor-missing", "error",
                    "%s %r بلا مرساة" % (kind, name or "?"),
                    "أعطِ كل %s مرساة تثبّت مظهره" % kind, "anchors")
            elif len(anchor) < BIBLE_ANCHOR_MIN:
                add("project-bible-anchor-stub", "warning",
                    "مرساة %s طولها %d حروف — بذرة لا مرساة"
                    % (name, len(anchor)),
                    "اكتب مرساة تثبّت المظهر لا مجرد اسم", "anchors")
            elif kind == "شخصية":
                anchored = True
        if kind == "مكان":
            loc_names = names

    shots = bible["shots"]
    if not shots:
        add("project-bible-no-shots", "error",
            "لا لقطة معلنة", "أعلن لقطة واحدة على الأقل بمعرّف",
            "shots")
    shot_ids, shot_ok = set(), False
    for row in shots:
        shot_id = row["id"]
        if not shot_id:
            add("project-bible-shot-no-id", "error",
                "لقطة بلا معرّف", "أعطِ كل لقطة معرّفًا مثل S01",
                "shots")
        elif shot_id in shot_ids:
            add("project-bible-duplicate-shot", "error",
                "اللقطة %s معلنة مرتين" % shot_id,
                "أعلن كل معرّف لقطة مرة واحدة", "shots")
        else:
            shot_ids.add(shot_id)
            shot_ok = True
        if row["character"] and row["character"] not in char_names:
            add("project-bible-shot-unknown-character", "error",
                "اللقطة %s تسمّي شخصية %r غير معلنة"
                % (shot_id or "?", row["character"]),
                "صوّر فقط شخصيات الدليل المُرساة", "shots")
        if row["location"] and row["location"] not in loc_names:
            add("project-bible-shot-unknown-location", "error",
                "اللقطة %s تسمّي مكانًا %r غير معلن"
                % (shot_id or "?", row["location"]),
                "صوّر فقط أماكن الدليل المُرساة", "shots")
    for row in bible["continuity"]:
        if row["shot"] not in shot_ids:
            add("project-bible-continuity-unknown-shot", "error",
                "قرار استمرارية يسمّي لقطة %r غير معلنة"
                % (row["shot"],),
                "ثبّت كل قرار استمرارية على لقطة معلنة",
                "continuity")
    for row in bible["issues"]:
        if row["open"] and (not row["shot"]
                            or row["shot"] not in shot_ids):
            add("project-bible-issue-no-shot", "warning",
                "مسألة مفتوحة بلا لقطة معلنة: %s"
                % (str(row["text"] or "").strip() or "?"),
                "ثبّت كل مسألة مفتوحة على لقطتها", "continuity")
    next_step = str(bible.get("next_step") or "").strip()
    if not next_step:
        add("project-bible-no-next-step", "error",
            "لا خطوة آمنة تالية معلنة",
            "أعلن الخطوة الآمنة التالية ليُستأنف المشروع",
            "continuity")
    checkpoint = d["checkpoint"]
    cp_text = str(checkpoint.get("text") or "").strip()
    if not cp_text:
        add("project-bible-no-checkpoint", "error",
            "لا نص نقطة حفظ معلن",
            "اكتب نقطة الحفظ التي تستأنف المشروع في محادثة أو "
            "وكيل آخر", "checkpoint")
    copies = checkpoint.get("copies") is True
    if checkpoint and not copies:
        add("project-bible-checkpoint-not-copyable", "warning",
            "نقطة الحفظ غير موسومة قابلة للنسخ",
            "وسمها قابلة للنسخ لتُستأنف في أي مكان", "checkpoint")
    complete = bool(film_ok and stages_complete and anchored
                    and shot_ok and cp_text)
    resumable = bool(cp_text and copies and next_step)
    return findings, complete, resumable


def _bible_evaluate(d):
    raw, complete, resumable = _bible_raw(d)
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for row in d["accepted"]:
        code = row.get("code")
        reason = str(row.get("reason") or "").strip()
        if not reason:
            extra.append(_finding(
                "project-bible-accept-no-reason", "error",
                "النتيجة %r مقبولة بلا سبب" % (code,),
                "اقبل نتيجة بكودها الدقيق وسببها فقط",
                guarantee="accepted"))
        elif code not in raw_codes:
            extra.append(_finding(
                "project-bible-accept-unknown-code", "error",
                "الكود المقبول %r لا يطابق نتيجة على هذا الدليل"
                % (code,),
                "اقبل فقط نتيجة أثارتها البوابة فعلًا",
                guarantee="accepted"))
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived] + extra
    return final, waived, complete, resumable


def project_bible_plan(d):
    """خطة دليل مشروع: تطبيع + نتائج مشتقة + اكتمال/استئناف."""
    norm = _bible_normalise(d)
    findings, waived, complete, resumable = _bible_evaluate(norm)
    errors, warnings = _counts(findings)
    plan = dict(norm)
    plan.update({"kind": "project_bible", "findings": findings,
                 "waived": waived, "complete": complete,
                 "resumable": resumable, "errors": errors,
                 "warnings": warnings,
                 "ok": errors == 0 and complete and resumable})
    return plan


def project_bible_check(plan):
    """إعادة اشتقاق نتائج الدليل من المدخل المخزّن."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "project_bible":
        raise ValueError("gates_story: not a project_bible_plan dict")
    norm = _bible_normalise(plan)
    findings, waived, complete, resumable = _bible_evaluate(norm)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0 and complete and resumable,
            "errors": errors, "warnings": warnings,
            "findings": findings, "waived": waived,
            "complete": complete, "resumable": resumable,
            "guarantees": list(BIBLE_GUARANTEES),
            "stages": len(norm["stages"]),
            "shots": len(norm["bible"]["shots"])}


def project_bible_report(plan):
    result = project_bible_check(plan)
    result["capability"] = "direct.project_bible"
    result["by_code"] = _by_code(result["findings"])
    lines = ["دليل المشروع: %d مرحلة، %d لقطة، مكتمل=%s، "
             "قابل للاستئناف=%s — %s"
             % (result["stages"], result["shots"],
                result["complete"], result["resumable"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 2) direct.checkin
# ثلاث بوابات بالترتيب قبل التحريك: قصة (جدول ضربات مرقّم
# حقائقه معتمدة) ← مظهر (إطاران كاملا الحجم على الأقل، كلٌّ
# بإبهام موافقة) ← ستوري بورد (إطار مفتاحي لكل ضربة يسمّي
# صوته وانتقاله). الموافقة ادّعاء: الفحص يعيد الاشتقاق.

CHECKIN_GATES = ("story", "look", "storyboard")
CHECKIN_DECISIONS = ("pending", "approved", "rejected",
                     "changes_requested")
CHECKIN_MIN_LOOK_FRAMES = 2


def _checkin_beats(beats):
    rows = []
    for i, raw in enumerate(beats or ()):
        if isinstance(raw, dict):
            rows.append({"beat": int(raw.get("beat", i + 1)),
                         "title": str(raw.get("title", "")),
                         "facts": [str(f) for f in
                                   raw.get("facts", ())]})
        else:
            rows.append({"beat": i + 1, "title": str(raw),
                         "facts": []})
    return rows


def _checkin_frames(frames):
    rows = []
    for raw in frames or ():
        if isinstance(raw, dict):
            rows.append({"frame": str(raw.get("frame", "")),
                         "approved": bool(raw.get("approved", False))})
        else:
            rows.append({"frame": str(raw), "approved": False})
    return rows


def _checkin_keyframes(keyframes):
    rows = []
    for raw in keyframes or ():
        if isinstance(raw, dict):
            rows.append({"beat": int(raw.get("beat", 0)),
                         "sound": str(raw.get("sound", "")),
                         "transition": str(raw.get("transition", ""))})
    return rows


def _checkin_findings(beats, facts, frames, keys, decisions):
    findings = []

    def add(gate, code, message, hint):
        findings.append(_finding(code, "error", message, hint,
                                 gate=gate))

    for gate in decisions:
        if gate not in CHECKIN_GATES:
            add(gate, "checkin-unknown-gate",
                "بوابة تسجيل وصول مجهولة %r" % gate,
                "البوابات: story ثم look ثم storyboard")
    for gate, decision in decisions.items():
        if gate in CHECKIN_GATES \
                and decision not in CHECKIN_DECISIONS:
            add(gate, "checkin-bad-decision",
                "قرار بوابة %s هو %r" % (gate, decision),
                "القرارات: pending/approved/rejected/"
                "changes_requested")
    approved = {g for g, d in decisions.items()
                if d == "approved" and g in CHECKIN_GATES}
    for i, gate in enumerate(CHECKIN_GATES):
        decision = decisions.get(gate, "pending")
        if decision == "pending":
            add(gate, "checkin-not-approved",
                "بوابة %s ما زالت معلّقة — وافق قبل التحريك" % gate,
                "شغّل فحص %s وسجّل قراره" % gate)
        elif decision in ("rejected", "changes_requested"):
            add(gate, "checkin-gate-blocked",
                "بوابة %s حالتها %s" % (gate, decision),
                "أصلح ما طلبه فحص %s وأعد الموافقة" % gate)
        if decision == "approved":
            for earlier in CHECKIN_GATES[:i]:
                if earlier not in approved:
                    add(gate, "checkin-order",
                        "بوابة %s معتمدة وقبلها %s غير معتمدة — "
                        "وافق على الرخيص بالترتيب" % (gate, earlier),
                        "وافق على %s أولًا ثم أعد موافقة %s"
                        % (earlier, gate))
    if decisions.get("story") == "approved":
        if not beats:
            add("story", "checkin-missing-evidence",
                "بوابة القصة معتمدة بلا جدول ضربات",
                "اكتب جدول الضربات المرقّم قبل الموافقة")
        else:
            numbers = [b["beat"] for b in beats]
            if sorted(numbers) != list(range(1, len(numbers) + 1)):
                add("story", "checkin-beat-gap",
                    "أرقام الضربات %s ليست 1..%d بالترتيب"
                    % (numbers, len(numbers)),
                    "رقّم الضربات 1، 2، 3… بلا فجوة")
            for beat in beats:
                if not beat["title"].strip():
                    add("story", "checkin-beat-no-title",
                        "الضربة %d بلا عنوان" % beat["beat"],
                        "أعطِ كل ضربة عنوانًا من سطر")
                for fact in beat["facts"]:
                    if fact not in facts:
                        add("story", "checkin-unapproved-fact",
                            "الضربة %d تستشهد بـ%r غير المعتمدة"
                            % (beat["beat"], fact),
                            "تحقق من الحقيقة وأضفها للمعتمدة أو "
                            "احذفها")
    if decisions.get("look") == "approved":
        if not frames:
            add("look", "checkin-missing-evidence",
                "بوابة المظهر معتمدة بلا إطارات أسلوب",
                "ارسم إطارات الأسلوب قبل الموافقة")
        else:
            if len(frames) < CHECKIN_MIN_LOOK_FRAMES:
                add("look", "checkin-too-few-frames",
                    "بوابة المظهر معتمدة بـ%d إطار — يلزم %d على "
                    "الأقل" % (len(frames), CHECKIN_MIN_LOOK_FRAMES),
                    "ارسم %d إطارات كاملة الحجم بإبهام موافقة لكلٍّ"
                    % CHECKIN_MIN_LOOK_FRAMES)
            for frame in frames:
                if not frame["approved"]:
                    add("look", "checkin-frame-unapproved",
                        "إطار الأسلوب %r بلا إبهام موافقة"
                        % frame["frame"],
                        "خذ إبهام موافقة على الإطار أو أعد رسمه")
    if decisions.get("storyboard") == "approved":
        if not keys:
            add("storyboard", "checkin-missing-evidence",
                "بوابة الستوري بورد معتمدة بلا إطارات مفتاحية",
                "ارسم إطارًا مفتاحيًا لكل ضربة قبل الموافقة")
        else:
            known = {b["beat"] for b in beats}
            keyed = set()
            for frame in keys:
                if frame["beat"] not in known:
                    add("storyboard", "checkin-keyframe-unknown-beat",
                        "إطار مفتاحي يسمّي ضربة %d غير موجودة"
                        % frame["beat"],
                        "وجّه الإطار المفتاحي لضربة حقيقية")
                else:
                    keyed.add(frame["beat"])
                if not frame["sound"].strip():
                    add("storyboard", "checkin-keyframe-no-sound",
                        "إطار ضربة %d بلا صوت مسمّى" % frame["beat"],
                        "سمِّ الصوت الذي يعزف على هذا الإطار")
                if not frame["transition"].strip():
                    add("storyboard",
                        "checkin-keyframe-no-transition",
                        "إطار ضربة %d بلا انتقال مسمّى"
                        % frame["beat"],
                        "سمِّ الانتقال الخارج من هذا الإطار")
            for beat in beats:
                if beat["beat"] not in keyed:
                    add("storyboard", "checkin-keyframe-missing",
                        "الضربة %d بلا إطار مفتاحي" % beat["beat"],
                        "ارسم إطارًا مفتاحيًا لكل ضربة")
    return findings


def checkin_plan(beats, approved_facts=(), look_frames=(),
                 keyframes=(), decisions=None):
    """خطة تسجيل الوصول الثلاثي لقطعة واحدة."""
    rows = _checkin_beats(beats)
    facts = [str(f) for f in (approved_facts or ())]
    frames = _checkin_frames(look_frames)
    keys = _checkin_keyframes(keyframes)
    dec = {g: "pending" for g in CHECKIN_GATES}
    for gate, decision in (decisions or {}).items():
        dec[str(gate)] = str(decision)
    findings = _checkin_findings(rows, facts, frames, keys, dec)
    errors, warnings = _counts(findings)
    return {"kind": "checkin", "beats": rows,
            "approved_facts": facts, "look_frames": frames,
            "keyframes": keys, "decisions": dec,
            "gates": [{"gate": g,
                       "decision": dec.get(g, "pending"),
                       "approved": dec.get(g) == "approved"}
                      for g in CHECKIN_GATES],
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def checkin_check(plan):
    if not isinstance(plan, dict) or plan.get("kind") != "checkin":
        raise ValueError("gates_story: not a checkin_plan dict")
    beats = _checkin_beats(plan.get("beats", ()))
    facts = [str(f) for f in plan.get("approved_facts", ())]
    frames = _checkin_frames(plan.get("look_frames", ()))
    keys = _checkin_keyframes(plan.get("keyframes", ()))
    dec = {str(g): str(d) for g, d in
           (plan.get("decisions") or {}).items()}
    for gate in CHECKIN_GATES:
        dec.setdefault(gate, "pending")
    findings = _checkin_findings(beats, facts, frames, keys, dec)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "gates": len(CHECKIN_GATES),
            "approved_gates": sum(1 for g in CHECKIN_GATES
                                  if dec.get(g) == "approved"),
            "beats": len(beats), "frames": len(frames),
            "keyframes": len(keys)}


def checkin_report(plan):
    result = checkin_check(plan)
    result["capability"] = "direct.checkin"
    result["by_code"] = _by_code(result["findings"])
    lines = ["تسجيل الوصول: %d/%d بوابات معتمدة، %d ضربة، "
             "%d إطار، %d إطار مفتاحي — %s"
             % (result["approved_gates"], result["gates"],
                result["beats"], result["frames"],
                result["keyframes"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 3) direct.studio_review
# حلقة مراجعة الاستوديو: ملاحظات عند ثانية محددة بقرارات
# مجمّعة، ورقة اتصال 20 نقطة، مراجع بسياق جديد 8 نقاط
# (النجاح ≥3/5)، فحص آلي بأربع عائلات فشل، ومكس مقاس.
# الحكم ship/fix/re-render؛ إعادة التصيير عند قرار re-render
# أو إطار مجمّد.

STUDIO_PASS = 3
STUDIO_MAX = 5
STUDIO_SEVERITIES = ("blocker", "major", "minor")
STUDIO_DECISIONS = ("fix", "approve", "re-render")
STUDIO_RESULTS = ("pass", "fail", "na")

STUDIO_CONTACT_SHEET = (
    ("subject_in_frame", "الموضوع داخل الإطار"),
    ("safe_margins", "هوامش آمنة 5%"),
    ("subject_big_enough", "الموضوع ≥60% من عرض الإطار"),
    ("no_cropped_text", "لا نص مقصوص عند الحافة"),
    ("text_readable", "النص مقروء بنظرة"),
    ("subtitle_long_enough", "الترجمة تبقى للقراءة (15 حرف/ث، ≥0.5ث)"),
    ("hook_text_visible", "نص الافتتاح في أول ثانية"),
    ("no_text_clash", "لا تصادم طبقات نص"),
    ("nothing_frozen", "لا لقطة مجمّدة"),
    ("no_flash", "لا وميض إضاءة حاد"),
    ("motion_continuous", "حركة في كل لقطة"),
    ("mix_in_band", "المكس -16..-14 LUFS وذروة ≤-1.5dB"),
    ("words_audible", "الكلمات مسموعة فوق الموسيقى"),
    ("one_idea_per_shot", "فكرة واحدة لكل لقطة"),
    ("hook_first_3s", "الخطاف في أول 3 ثوانٍ"),
    ("message_clear", "الرسالة واضحة لغريب"),
    ("ending_lands", "النهاية واضحة ومثبّتة"),
    ("light_consistent", "اتجاه الضوء ودفؤه متسقان"),
    ("character_consistent", "الشخصيتان متسقتان في كل لقطة"),
    ("palette_consistent", "الألوان داخل اللوحة المعتمدة"),
)
STUDIO_FRESH_POINTS = (
    ("first_impression", "الانطباع الأول"),
    ("message_clear", "وضوح الرسالة"),
    ("pacing", "الإيقاع"),
    ("text_readable", "قراءة النص"),
    ("sound_clean", "نظافة الصوت"),
    ("motion_alive", "حيوية الحركة"),
    ("ending_memorable", "نهاية لا تُنسى"),
    ("would_share", "يستحق المشاركة"),
)
STUDIO_VH_CATALOGUE = {
    "frozen_frame": ("إطار مجمّد", "أعد تصيير المدى بحركة أو اقصصه"),
    "flash": ("وميض", "خفّف القطع بتلاشٍ متقاطع أو اخفض ذروة الإطار"),
    "subtitle_too_short": ("ترجمة قصيرة البقاء",
                           "مدّدها إلى 0.5ث + ثانية لكل 15 حرفًا على الأقل"),
    "wrong_colour_tag": ("وسم لون خاطئ",
                         "أعد وسمه لأقرب لون في اللوحة المعتمدة"),
}
_STUDIO_KEYS = tuple(k for k, _ in STUDIO_CONTACT_SHEET)
_STUDIO_TITLES = dict(STUDIO_CONTACT_SHEET)
_FRESH_KEYS = tuple(k for k, _ in STUDIO_FRESH_POINTS)
_FRESH_TITLES = dict(STUDIO_FRESH_POINTS)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def studio_fresh_level(score):
    if score < STUDIO_PASS:
        return "below pass"
    if score == STUDIO_PASS:
        return "pass"
    if score == 4:
        return "reference"
    return "above reference"


def _studio_time(value, duration, what):
    value = _num(value)
    if value is None or not 0.0 <= value <= duration:
        raise ValueError("gates_story: %s must be seconds inside "
                         "the film (0..%.3f)" % (what, duration))
    return value


def _studio_colour(value, what):
    if not isinstance(value, str) or not _HEX_RE.match(value.strip()):
        raise ValueError("gates_story: %s must be a #RRGGBB string"
                         % what)
    return value.strip().lower()


def _score_map(scores, keys, maximum, what, notes, pass_at):
    """خريطة درجات كاملة بلا زائد/ناقص؛ دون النجاح يلزم سبب."""
    if scores is None:
        raise ValueError("gates_story: %s is required: all %d "
                         "points must be scored" % (what, len(keys)))
    if not isinstance(scores, dict):
        raise ValueError("gates_story: %s must be a dict" % what)
    extra = sorted(set(scores) - set(keys))
    if extra:
        raise ValueError("gates_story: unknown %s points: %s"
                         % (what, ", ".join(extra)))
    missing = [k for k in keys if k not in scores]
    if missing:
        raise ValueError("gates_story: missing %s points: %s"
                         % (what, ", ".join(missing)))
    clean = {}
    for key in keys:
        value = scores[key]
        if isinstance(value, bool) or not isinstance(value, int) \
                or not 0 <= value <= maximum:
            raise ValueError("gates_story: %s score %r must be an "
                             "int 0-%d" % (what, key, maximum))
        clean[key] = value
    clean_notes = {}
    for key, note in (notes or {}).items():
        if key not in keys:
            raise ValueError("gates_story: unknown %s point in "
                             "notes: %r" % (what, key))
        if not isinstance(note, str) or not note.strip():
            raise ValueError("gates_story: %s note %r must be "
                             "non-empty" % (what, key))
        clean_notes[key] = note.strip()
    for key, value in clean.items():
        if value < pass_at and key not in clean_notes:
            raise ValueError("gates_story: %s point %r scored %d "
                             "(below pass %d): name what to fix"
                             % (what, key, value, pass_at))
    return clean, clean_notes


def studio_review_plan(duration_s, notes=(), checklist=None,
                       checklist_notes=None, fresh_scores=None,
                       fresh_notes=None, frozen_spans=(), flashes=(),
                       subtitles=(), colour_tags=(), palette=(),
                       loudness_lufs=None, true_peak_db=None):
    """خطة مراجعة استوديو موثّقة المدخل بالكامل."""
    duration = _num(duration_s)
    if duration is None or duration <= 0:
        raise ValueError("gates_story: duration_s must be positive")
    clean_notes = []
    for note in notes or ():
        if not isinstance(note, dict):
            raise ValueError("gates_story: review notes must be dicts")
        for key in ("time_s", "text", "severity", "decision"):
            if key not in note:
                raise ValueError("gates_story: review note missing "
                                 "%r" % key)
        extra = sorted(set(note) - {"time_s", "shot", "text",
                                    "severity", "decision"})
        if extra:
            raise ValueError("gates_story: unknown review note "
                             "keys: %s" % ", ".join(extra))
        time_s = _studio_time(note["time_s"], duration, "note time_s")
        text = note["text"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("gates_story: review note text must "
                             "be non-empty")
        if note["severity"] not in STUDIO_SEVERITIES:
            raise ValueError("gates_story: severity must be one of "
                             "%s" % ", ".join(STUDIO_SEVERITIES))
        if note["decision"] not in STUDIO_DECISIONS:
            raise ValueError("gates_story: decision must be one of "
                             "%s" % ", ".join(STUDIO_DECISIONS))
        if note["severity"] == "blocker" \
                and note["decision"] == "approve":
            raise ValueError("gates_story: a blocker note at %.1f s "
                             "cannot be approved away — decide "
                             "'fix' or 're-render'" % time_s)
        shot = note.get("shot", "")
        if not isinstance(shot, str):
            raise ValueError("gates_story: note shot must be a string")
        clean_notes.append({"time_s": time_s, "shot": shot,
                            "text": text.strip(),
                            "severity": note["severity"],
                            "decision": note["decision"]})
    if checklist is None:
        raise ValueError("gates_story: checklist is required: all "
                         "20 contact-sheet checks must be answered")
    if not isinstance(checklist, dict):
        raise ValueError("gates_story: checklist must be a dict")
    extra = sorted(set(checklist) - set(_STUDIO_KEYS))
    if extra:
        raise ValueError("gates_story: unknown contact-sheet "
                         "checks: %s" % ", ".join(extra))
    missing = [k for k in _STUDIO_KEYS if k not in checklist]
    if missing:
        raise ValueError("gates_story: missing contact-sheet "
                         "checks: %s" % ", ".join(missing))
    clean_checklist = {}
    for key in _STUDIO_KEYS:
        if checklist[key] not in STUDIO_RESULTS:
            raise ValueError("gates_story: check %r must be "
                             "pass/fail/na" % key)
        clean_checklist[key] = checklist[key]
    clean_cl_notes = {}
    for key, note in (checklist_notes or {}).items():
        if key not in _STUDIO_KEYS:
            raise ValueError("gates_story: unknown check in notes: "
                             "%r" % key)
        if not isinstance(note, str) or not note.strip():
            raise ValueError("gates_story: checklist note %r must "
                             "be non-empty" % key)
        clean_cl_notes[key] = note.strip()
    for key, value in clean_checklist.items():
        if value == "fail" and key not in clean_cl_notes:
            raise ValueError("gates_story: check %r failed: name "
                             "what to fix" % key)
    clean_fresh, clean_fresh_notes = _score_map(
        fresh_scores, _FRESH_KEYS, STUDIO_MAX, "fresh_scores",
        fresh_notes, STUDIO_PASS)
    clean_spans = []
    for span in frozen_spans or ():
        if not isinstance(span, (tuple, list)) or len(span) != 2:
            raise ValueError("gates_story: frozen spans must be "
                             "(start, end) pairs")
        start = _studio_time(span[0], duration, "frozen start")
        end = _studio_time(span[1], duration, "frozen end")
        if end <= start:
            raise ValueError("gates_story: frozen span end must be "
                             "after start")
        clean_spans.append([start, end])
    clean_flashes = [_studio_time(t, duration, "flash time")
                     for t in flashes or ()]
    clean_subs = []
    for sub in subtitles or ():
        if not isinstance(sub, dict) or any(
                k not in sub for k in ("text", "start_s", "end_s")):
            raise ValueError("gates_story: subtitles need text/"
                             "start_s/end_s")
        if not isinstance(sub["text"], str) \
                or not sub["text"].strip():
            raise ValueError("gates_story: subtitle text must be "
                             "non-empty")
        start = _studio_time(sub["start_s"], duration,
                             "subtitle start_s")
        end = _studio_time(sub["end_s"], duration, "subtitle end_s")
        if end <= start:
            raise ValueError("gates_story: subtitle end must be "
                             "after start")
        clean_subs.append({"text": sub["text"].strip(),
                           "start_s": start, "end_s": end})
    clean_palette = [_studio_colour(c, "palette colour")
                     for c in palette or ()]
    clean_tags = []
    for tag in colour_tags or ():
        if not isinstance(tag, dict) or any(
                k not in tag for k in ("tag", "colour")):
            raise ValueError("gates_story: colour tags need "
                             "tag/colour")
        if not isinstance(tag["tag"], str) \
                or not tag["tag"].strip():
            raise ValueError("gates_story: colour tag name must "
                             "be non-empty")
        clean_tags.append({"tag": tag["tag"].strip(),
                           "colour": _studio_colour(
                               tag["colour"], "colour tag colour")})
    for label, value in (("loudness_lufs", loudness_lufs),
                         ("true_peak_db", true_peak_db)):
        if value is not None and _num(value) is None:
            raise ValueError("gates_story: %s must be a number"
                             % label)
    return {"kind": "studio_review", "duration_s": duration,
            "notes": clean_notes, "checklist": clean_checklist,
            "checklist_notes": clean_cl_notes,
            "fresh_scores": clean_fresh,
            "fresh_notes": clean_fresh_notes,
            "frozen_spans": clean_spans, "flashes": clean_flashes,
            "subtitles": clean_subs, "colour_tags": clean_tags,
            "palette": clean_palette,
            "loudness_lufs": (None if loudness_lufs is None
                              else float(loudness_lufs)),
            "true_peak_db": (None if true_peak_db is None
                             else float(true_peak_db))}


def _mix_blockers(loudness, true_peak, add):
    loudness_ok = true_peak_ok = None
    if loudness is not None:
        low, high = LOUDNESS_BAND
        loudness_ok = low <= loudness <= high
        if not loudness_ok:
            add("sound", "الصوت", 0.0,
                "علوّ المكس %.1f LUFS خارج نطاق %g..%g"
                % (loudness, low, high),
                "أعد المكس إلى -16..-14 LUFS وقِس بـebur128")
    if true_peak is not None:
        true_peak_ok = true_peak <= TRUE_PEAK_MAX_DB
        if not true_peak_ok:
            add("sound", "الصوت", 0.0,
                "الذروة الحقيقية %.1f dB فوق سقف %.1f dB"
                % (true_peak, TRUE_PEAK_MAX_DB),
                "اخفض الذروة الحقيقية إلى -1.5 dB أو أقل")
    return loudness_ok, true_peak_ok


def studio_review_check(plan):
    """حكم مراجعة الاستوديو: ship فقط بلا أي عائق."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "studio_review":
        raise ValueError("gates_story: not a studio_review_plan dict")
    blockers = []

    def add(kind, title, time_s, message, hint):
        blockers.append({"kind": kind, "title": title,
                         "time_s": float(time_s),
                         "message": message, "hint": hint})

    decisions = {"fix": 0, "approve": 0, "re-render": 0}
    for note in plan["notes"]:
        decisions[note["decision"]] += 1
        if note["decision"] != "approve":
            add("note", "ملاحظة مراجعة", note["time_s"],
                "%.1f ث [%s] %s — القرار %s"
                % (note["time_s"], note["severity"], note["text"],
                   note["decision"]),
                "طبّق الملاحظة ثم أعد مراجعة تلك الثانية")
    for key in _STUDIO_KEYS:
        if plan["checklist"][key] == "fail":
            note = plan.get("checklist_notes", {}).get(key, "")
            add("checklist", _STUDIO_TITLES[key], 0.0,
                "ورقة الاتصال: %s فشل — %s"
                % (_STUDIO_TITLES[key], note), "أصلحه: %s" % note)
    fresh = plan["fresh_scores"]
    fresh_levels = {k: studio_fresh_level(v)
                    for k, v in fresh.items()}
    for key in _FRESH_KEYS:
        if fresh[key] < STUDIO_PASS:
            note = plan.get("fresh_notes", {}).get(key, "")
            add("fresh", _FRESH_TITLES[key], 0.0,
                "سياق جديد: %s درجته %d/5 (%s) — %s"
                % (_FRESH_TITLES[key], fresh[key],
                   fresh_levels[key], note),
                "ارفع %s إلى %d/5 على الأقل: %s"
                % (_FRESH_TITLES[key], STUDIO_PASS, note))
    vh_failures = []

    def vh(kind, time_s, message):
        title, fix = STUDIO_VH_CATALOGUE[kind]
        failure = {"kind": kind, "title": title,
                   "time_s": float(time_s), "message": message,
                   "hint": fix}
        vh_failures.append(failure)
        blockers.append({"kind": "vh", "title": title,
                         "time_s": float(time_s),
                         "message": message, "hint": fix})

    for start, end in plan["frozen_spans"]:
        vh("frozen_frame", start,
           "مجمّد %.1f-%.1f ث: صورة ميتة" % (start, end))
    for time_s in plan["flashes"]:
        vh("flash", time_s, "وميض عند %.1f ث" % time_s)
    for sub in plan["subtitles"]:
        shown = sub["end_s"] - sub["start_s"]
        needed = max(MIN_SUBTITLE_S,
                     len(sub["text"]) / READ_CHARS_PER_SECOND)
        if shown < needed:
            vh("subtitle_too_short", sub["start_s"],
               "الترجمة %r على الشاشة %.2f ث وتحتاج %.2f ث"
               % (sub["text"], shown, needed))
    palette = set(plan["palette"])
    for tag in plan["colour_tags"]:
        if tag["colour"] not in palette:
            vh("wrong_colour_tag", 0.0,
               "وسم اللون %r هو %s خارج اللوحة"
               % (tag["tag"], tag["colour"]))
    loudness_ok, true_peak_ok = _mix_blockers(
        plan.get("loudness_lufs"), plan.get("true_peak_db"), add)
    if decisions["re-render"] > 0 or any(
            f["kind"] == "frozen_frame" for f in vh_failures):
        verdict = "re-render"
    elif blockers:
        verdict = "fix"
    else:
        verdict = "ship"
    return {"ok": verdict == "ship", "ships": verdict == "ship",
            "verdict": verdict, "blockers": blockers,
            "errors": len(blockers), "warnings": 0,
            "decisions": decisions,
            "checklist": dict(plan["checklist"]),
            "fresh": {k: {"score": fresh[k],
                          "level": fresh_levels[k]}
                      for k in _FRESH_KEYS},
            "vh_failures": vh_failures,
            "loudness_ok": loudness_ok,
            "true_peak_ok": true_peak_ok,
            "notes": list(plan["notes"]),
            "duration_s": plan["duration_s"]}


def studio_review_md(plan):
    """وثيقة REVIEW.md: الحكم والقوائم والقرارات المجمّعة."""
    result = studio_review_check(plan)
    lines = ["# REVIEW", "",
             "الحكم: **%s**" % result["verdict"].upper(), "",
             "## ورقة الاتصال (20 نقطة)", "",
             "| الفحص | النتيجة | الإصلاح |", "| --- | --- | --- |"]
    for key in _STUDIO_KEYS:
        lines.append("| %s | %s | %s |"
                     % (_STUDIO_TITLES[key],
                        result["checklist"][key],
                        plan.get("checklist_notes", {}).get(key, "")))
    lines += ["", "## سياق جديد (8 نقاط، النجاح ≥%d/5)"
              % STUDIO_PASS, "",
              "| النقطة | الدرجة | المستوى | الإصلاح |",
              "| --- | --- | --- | --- |"]
    for key in _FRESH_KEYS:
        point = result["fresh"][key]
        lines.append("| %s | %d/5 | %s | %s |"
                     % (_FRESH_TITLES[key], point["score"],
                        point["level"],
                        plan.get("fresh_notes", {}).get(key, "")))
    lines += ["", "## ملاحظات (عند ثانية محددة)", ""]
    if result["notes"]:
        lines += ["| الزمن | اللقطة | الخطورة | القرار | الملاحظة |",
                  "| --- | --- | --- | --- | --- |"]
        for note in result["notes"]:
            lines.append("| %.1f ث | %s | %s | %s | %s |"
                         % (note["time_s"], note["shot"] or "-",
                            note["severity"], note["decision"],
                            note["text"]))
    else:
        lines.append("لا ملاحظات.")
    lines += ["", "## الفحص الآلي", ""]
    if result["vh_failures"]:
        for failure in result["vh_failures"]:
            lines.append("- %s: %s — %s"
                         % (failure["title"], failure["message"],
                            failure["hint"]))
    else:
        lines.append("لا فشل آلي.")
    lines += ["", "## القرارات (مجمّعة)", "",
              "- fix: %d" % result["decisions"]["fix"],
              "- approve: %d" % result["decisions"]["approve"],
              "- re-render: %d" % result["decisions"]["re-render"],
              ""]
    return "\n".join(lines)


def studio_review_report(plan):
    result = studio_review_check(plan)
    result["capability"] = "direct.studio_review"
    passed = sum(1 for v in result["checklist"].values()
                 if v == "pass")
    failed = sum(1 for v in result["checklist"].values()
                 if v == "fail")
    fresh_avg = (sum(p["score"] for p in result["fresh"].values())
                 / len(result["fresh"]))
    result["text"] = "\n".join([
        "مراجعة الاستوديو: الحكم %s" % result["verdict"].upper(),
        "  ورقة الاتصال: %d/20 ناجح، %d فاشل" % (passed, failed),
        "  سياق جديد: %.1f/5 متوسط (النجاح ≥%d)"
        % (fresh_avg, STUDIO_PASS),
        "  ملاحظات: %d إصلاح، %d موافقة، %d إعادة تصيير"
        % (result["decisions"]["fix"], result["decisions"]["approve"],
           result["decisions"]["re-render"]),
        "  فحص آلي: %d فشل" % len(result["vh_failures"]),
        "يُسلَّم" if result["ships"]
        else "%s — %d عائق" % (result["verdict"].upper(),
                               len(result["blockers"]))])
    result["review_md"] = studio_review_md(plan)
    return result


# ============================================ 4) direct.critic
# ناقد مستقل عن المؤلف: 8 معايير بأدلة، التسليم عند ≥8/10
# في الكل، وأسوأ 3 مشاكل تُصلَح ثم تتكرر الجولة.

CRITIC_SHIP_SCORE = 8
CRITIC_MAX_SCORE = 10
CRITIC_FIX_COUNT = 3
CRITIC_CRITERIA = (
    ("readability", "كل عنصر يُقرأ"),
    ("collision", "لا تصادم"),
    ("label_alignment", "العناوين محاذاة"),
    ("text_contrast", "تباين النص"),
    ("safe_zones", "مناطق آمنة 9:16"),
    ("edge_cuts", "لا قصّ عند الحواف"),
    ("seam_continuity", "درزات نظيفة"),
    ("motion_alive", "حركة حية"),
)
_CRITIC_KEYS = tuple(k for k, _ in CRITIC_CRITERIA)
_CRITIC_TITLES = dict(CRITIC_CRITERIA)


def critic_plan(scores, evidence=None, round_no=1):
    """جولة ناقد: 8 درجات 0..10 + أدلة + رقم جولة موجب."""
    if not isinstance(scores, dict):
        raise ValueError("gates_story: critic scores must be a dict")
    missing = [k for k in _CRITIC_KEYS if k not in scores]
    if missing:
        raise ValueError("gates_story: critic scores missing: %s"
                         % ", ".join(missing))
    unknown = [k for k in scores if k not in _CRITIC_KEYS]
    if unknown:
        raise ValueError("gates_story: critic scores unknown: %s"
                         % ", ".join(unknown))
    clean = {}
    for key in _CRITIC_KEYS:
        value = _num(scores[key])
        if value is None or not 0.0 <= value <= CRITIC_MAX_SCORE:
            raise ValueError("gates_story: critic score %r must be "
                             "0..10" % key)
        clean[key] = round(value, 1)
    ev = {}
    if evidence is not None:
        if not isinstance(evidence, dict):
            raise ValueError("gates_story: critic evidence must "
                             "be a dict")
        for key, text in evidence.items():
            if key not in _CRITIC_KEYS:
                raise ValueError("gates_story: critic evidence "
                                 "unknown: %r" % key)
            ev[key] = str(text)
    if not isinstance(round_no, int) \
            or isinstance(round_no, bool) or round_no < 1:
        raise ValueError("gates_story: critic round_no must be a "
                         "positive integer")
    return {"kind": "critic", "scores": clean,
            "evidence": {k: ev.get(k, "") for k in _CRITIC_KEYS},
            "round_no": round_no}


def critic_check(plan):
    if not isinstance(plan, dict) or plan.get("kind") != "critic":
        raise ValueError("gates_story: not a critic_plan dict")
    findings = []
    for key in _CRITIC_KEYS:
        score = float(plan["scores"][key])
        if score < CRITIC_SHIP_SCORE:
            findings.append(_finding(
                "critic-below-ship", "error",
                "%s درجته %.1f/10 (يلزم ≥%d للتسليم): %s"
                % (_CRITIC_TITLES[key], score, CRITIC_SHIP_SCORE,
                   plan["evidence"].get(key)
                   or "لا دليل مسجل"),
                "أصلح %s إلى ≥%d/10 ثم أعد الدرجة من ورقة "
                "الاتصال/إطار الهاتف"
                % (_CRITIC_TITLES[key], CRITIC_SHIP_SCORE),
                where=key,
                amount_units=float(CRITIC_SHIP_SCORE - score)))
    ranked = sorted(_CRITIC_KEYS,
                    key=lambda k: (float(plan["scores"][k]),
                                   _CRITIC_KEYS.index(k)))
    errors = len(findings)
    return {"ok": errors == 0, "ship": errors == 0,
            "findings": findings, "errors": errors, "warnings": 0,
            "worst3": ranked[:CRITIC_FIX_COUNT],
            "min_score": min(float(plan["scores"][k])
                             for k in _CRITIC_KEYS),
            "round_no": plan["round_no"]}


def critic_report(plan):
    result = critic_check(plan)
    result["capability"] = "direct.critic"
    result["scores"] = dict(plan["scores"])
    worst = "، ".join("%s %.1f/10" % (k, float(plan["scores"][k]))
                      for k in result["worst3"])
    result["text"] = ("الناقد، جولة %d: 8 معايير، أسوأ 3: %s؛ "
                      "الأدنى %.1f/10 — %s"
                      % (plan["round_no"], worst,
                         result["min_score"],
                         "يُسلَّم" if result["ship"] else "لا يُسلَّم"))
    return result


# ============================================ 5) direct.explainer_rubric
# سلّم جودة فيديو شرح: 9 أبعاد 0..5؛ 2 نجاح، 3 مستوى مرجعي،
# وأي بُعد دون 2 لا يُسلَّم ويلزمه سبب مكتوب يسمّي الإصلاح.
# المكس المقاس: -16..-14 LUFS وذروة ≤-1.5 dB.

RUBRIC_PASS = 2
RUBRIC_REFERENCE = 3
RUBRIC_MAX = 5
RUBRIC_DIMENSIONS = (
    ("facts", "الحقائق", "كل رقم بمصدر وتاريخ"),
    ("metaphor", "الاستعارة/المادة", "استعارة بصرية أو مادة حقيقية لكل لقطة"),
    ("cueing", "الإشارة", "العناصر الرئيسية تهبط على الكلمات المفتاحية"),
    ("motion", "حركة مستمرة", "حركة صغيرة واحدة على الأقل لكل لقطة"),
    ("character", "الشخصية", "شخصية حاضرة بتعبير يتبع القصة"),
    ("accents", "اللمسات", "2-4 لمسات لكل مقطع على كلمة الهبوط"),
    ("layout", "التخطيط", "لا سحق؛ فراغ ≥30% وتسلسل واضح"),
    ("subtitles", "الترجمة", "متزامنة مع الصوت، كلمة كلمة"),
    ("sound", "الصوت", "صوت طبيعي وموسيقى مخفّضة تحته"),
)
_RUBRIC_KEYS = tuple(k for k, _, _ in RUBRIC_DIMENSIONS)
_RUBRIC_TITLES = {k: t for k, t, _ in RUBRIC_DIMENSIONS}
_RUBRIC_HINTS = {k: h for k, _, h in RUBRIC_DIMENSIONS}


def explainer_rubric_level(score):
    if score <= 0:
        return "absent"
    if score == 1:
        return "partial"
    if score == RUBRIC_PASS:
        return "pass"
    if score == RUBRIC_REFERENCE:
        return "reference"
    return "above reference"


def explainer_rubric_plan(scores, notes=None, loudness_lufs=None,
                          true_peak_db=None):
    clean, clean_notes = _score_map(scores, _RUBRIC_KEYS,
                                    RUBRIC_MAX, "scores", notes,
                                    RUBRIC_PASS)
    for label, value in (("loudness_lufs", loudness_lufs),
                         ("true_peak_db", true_peak_db)):
        if value is not None and _num(value) is None:
            raise ValueError("gates_story: %s must be a number"
                             % label)
    return {"kind": "explainer_rubric", "scores": clean,
            "notes": clean_notes,
            "loudness_lufs": (None if loudness_lufs is None
                              else float(loudness_lufs)),
            "true_peak_db": (None if true_peak_db is None
                             else float(true_peak_db))}


def explainer_rubric_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "explainer_rubric":
        raise ValueError("gates_story: not an explainer_rubric_plan "
                         "dict")
    scores = plan["scores"]
    notes = plan.get("notes", {})
    levels = {k: explainer_rubric_level(v)
              for k, v in scores.items()}
    blockers = []
    for key in _RUBRIC_KEYS:
        if scores[key] < RUBRIC_PASS:
            blockers.append({
                "dimension": key, "title": _RUBRIC_TITLES[key],
                "score": scores[key], "level": levels[key],
                "message": "%s درجته %d/5 (%s): لا يُسلَّم — %s"
                           % (_RUBRIC_TITLES[key], scores[key],
                              levels[key], notes.get(key, "")),
                "hint": "ارفع %s إلى %d/5 على الأقل: %s"
                        % (_RUBRIC_TITLES[key], RUBRIC_PASS,
                           _RUBRIC_HINTS[key])})

    def add(kind, title, time_s, message, hint):
        blockers.append({"dimension": "sound", "title": title,
                         "score": scores["sound"],
                         "level": levels["sound"],
                         "message": message, "hint": hint})

    loudness_ok, true_peak_ok = _mix_blockers(
        plan.get("loudness_lufs"), plan.get("true_peak_db"), add)
    return {"ok": not blockers, "ships": not blockers,
            "scores": dict(scores), "levels": levels,
            "blockers": blockers, "errors": len(blockers),
            "warnings": 0, "loudness_ok": loudness_ok,
            "true_peak_ok": true_peak_ok}


def explainer_rubric_report(plan):
    result = explainer_rubric_check(plan)
    result["capability"] = "direct.explainer_rubric"
    lines = ["سلّم الشرح (9 أبعاد، النجاح ≥%d/5، المرجعي %d/5):"
             % (RUBRIC_PASS, RUBRIC_REFERENCE)]
    for key in _RUBRIC_KEYS:
        lines.append("  %s: %d/5 %s"
                     % (_RUBRIC_TITLES[key], result["scores"][key],
                        result["levels"][key]))
    if plan.get("loudness_lufs") is not None:
        lines.append("  المكس: %.1f LUFS (%s)"
                     % (plan["loudness_lufs"],
                        "داخل النطاق" if result["loudness_ok"]
                        else "خارج النطاق"))
    if plan.get("true_peak_db") is not None:
        lines.append("  الذروة الحقيقية: %.1f dB (%s)"
                     % (plan["true_peak_db"],
                        "سليمة" if result["true_peak_ok"]
                        else "ساخنة جدًا"))
    lines.append("يُسلَّم" if result["ships"]
                 else "لا يُسلَّم — %d عائق" % len(result["blockers"]))
    result["text"] = "\n".join(lines)
    return result


# ============================================ 6) render.oracle
# وحي التصيير: 9 ثوابت رياضية على الإطار المُصيَّر — تأطير،
# خلوص كاميرا، قصّ جدران، حجب البطل (مع تسمية الحاجب)،
# تعرّض (وسيط/أسود/محترق)، خلو NaN/Inf، وتقارب — وسطر
# قياس مضغوط واحد. لا إبحار أعمى.

ORACLE_MIN_HERO_IN_FRAME = 0.99
ORACLE_MIN_CLEARANCE_M = 0.05
ORACLE_MIN_HERO_VISIBLE = 0.95
ORACLE_Y_P50 = (0.10, 0.85)
ORACLE_BLACK_MAX_PCT = 5.0
ORACLE_BLOWN_MAX_PCT = 5.0
ORACLE_MAX_VARIANCE = 0.002
ORACLE_INVARIANTS = (
    ("framing", "التأطير"),
    ("camera_clearance", "خلوص الكاميرا"),
    ("wall_clipping", "قصّ الجدران"),
    ("hero_occlusion", "حجب البطل"),
    ("exposure_p50", "وسيط التعرّض"),
    ("exposure_black", "مستوى الأسود"),
    ("exposure_blown", "الإبرازات المحترقة"),
    ("nan_free", "خلو NaN/Inf"),
    ("convergence", "التقارب"),
)
_ORACLE_KEYS = tuple(k for k, _ in ORACLE_INVARIANTS)
_ORACLE_TITLES = dict(ORACLE_INVARIANTS)
# مفتاح القياس -> (نوع، أدنى، أقصى)
ORACLE_MEASURES = {
    "hero_in_frame": ("fraction", 0.0, 1.0),
    "min_clearance_m": ("metres", 0.0, None),
    "clipped_faces": ("count", 0, None),
    "hero_visible": ("fraction", 0.0, 1.0),
    "y_p50": ("fraction", 0.0, 1.0),
    "black_pct": ("percent", 0.0, 100.0),
    "blown_pct": ("percent", 0.0, 100.0),
    "nan_pixels": ("count", 0, None),
    "inf_pixels": ("count", 0, None),
    "sample_variance": ("var", 0.0, None),
}


def _oracle_passes(key, m):
    if key == "framing":
        return m["hero_in_frame"] >= ORACLE_MIN_HERO_IN_FRAME
    if key == "camera_clearance":
        return m["min_clearance_m"] >= ORACLE_MIN_CLEARANCE_M
    if key == "wall_clipping":
        return m["clipped_faces"] == 0
    if key == "hero_occlusion":
        return m["hero_visible"] >= ORACLE_MIN_HERO_VISIBLE
    if key == "exposure_p50":
        return ORACLE_Y_P50[0] <= m["y_p50"] <= ORACLE_Y_P50[1]
    if key == "exposure_black":
        return m["black_pct"] <= ORACLE_BLACK_MAX_PCT
    if key == "exposure_blown":
        return m["blown_pct"] <= ORACLE_BLOWN_MAX_PCT
    if key == "nan_free":
        return m["nan_pixels"] == 0 and m["inf_pixels"] == 0
    if key == "convergence":
        return m["sample_variance"] <= ORACLE_MAX_VARIANCE
    raise ValueError("gates_story: unknown oracle invariant %r" % key)


def _oracle_measured(key, m):
    if key == "framing":
        return "البطل في الإطار %.2f (يلزم ≥%.2f)" % (
            m["hero_in_frame"], ORACLE_MIN_HERO_IN_FRAME)
    if key == "camera_clearance":
        return "أدنى خلوص %.3f م (يلزم ≥%.2f م)" % (
            m["min_clearance_m"], ORACLE_MIN_CLEARANCE_M)
    if key == "wall_clipping":
        return "%d وجه مقصوص (يلزم 0)" % m["clipped_faces"]
    if key == "hero_occlusion":
        text = "البطل ظاهر %.2f (يلزم ≥%.2f)" % (
            m["hero_visible"], ORACLE_MIN_HERO_VISIBLE)
        if m.get("occluder"):
            text += "، يحجبه %s" % m["occluder"]
        return text
    if key == "exposure_p50":
        return "وسيط الإضاءة %.2f (يلزم %.2f-%.2f)" % (
            m["y_p50"], ORACLE_Y_P50[0], ORACLE_Y_P50[1])
    if key == "exposure_black":
        return "أسود %.1f%% (يلزم ≤%.1f%%)" % (
            m["black_pct"], ORACLE_BLACK_MAX_PCT)
    if key == "exposure_blown":
        return "محترق %.1f%% (يلزم ≤%.1f%%)" % (
            m["blown_pct"], ORACLE_BLOWN_MAX_PCT)
    if key == "nan_free":
        return "%d NaN + %d Inf بكسل (يلزم 0)" % (
            m["nan_pixels"], m["inf_pixels"])
    if key == "convergence":
        return "تباين العيّنة %.4f (يلزم ≤%.3f)" % (
            m["sample_variance"], ORACLE_MAX_VARIANCE)
    raise ValueError("gates_story: unknown oracle invariant %r" % key)


def render_oracle_plan(measurements, frame=""):
    """قياسات إطار واحد: المفاتيح العشرة كلها بأرقام حقيقية."""
    if not isinstance(measurements, dict):
        raise ValueError("gates_story: oracle measurements must "
                         "be a dict")
    missing = [k for k in ORACLE_MEASURES if k not in measurements]
    if missing:
        raise ValueError("gates_story: oracle measurements "
                         "missing: %s" % ", ".join(missing))
    unknown = [k for k in measurements
               if k not in ORACLE_MEASURES and k != "occluder"]
    if unknown:
        raise ValueError("gates_story: oracle measurements "
                         "unknown: %s" % ", ".join(unknown))
    clean = {}
    for key, (kind, low, high) in ORACLE_MEASURES.items():
        value = _num(measurements[key])
        if value is None:
            raise ValueError("gates_story: oracle measure %r must "
                             "be a finite number" % key)
        if kind == "count" and value != int(value):
            raise ValueError("gates_story: oracle measure %r must "
                             "be an integer" % key)
        if value < low or (high is not None and value > high):
            raise ValueError("gates_story: oracle measure %r must "
                             "be %s..%s"
                             % (key, low,
                                "inf" if high is None else high))
        clean[key] = int(value) if kind == "count" else value
    occluder = measurements.get("occluder", "")
    if not isinstance(occluder, str):
        raise ValueError("gates_story: occluder must be a string")
    if not isinstance(frame, str):
        raise ValueError("gates_story: frame must be a string")
    return {"kind": "render_oracle", "measurements": clean,
            "occluder": occluder, "frame": frame}


def render_oracle_telemetry(plan, ok=None):
    """سطر قياس مضغوط واحد لتشغيل الوحي."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "render_oracle":
        raise ValueError("gates_story: not a render_oracle_plan dict")
    m = plan["measurements"]
    occl = "%.2f" % m["hero_visible"]
    if plan.get("occluder"):
        occl += " (%s)" % plan["occluder"]
    if ok is None:
        ok = render_oracle_check(plan)["ok"]
    return ("oracle %s: frame=%.2f clear=%.2fm clip=%d occl=%s "
            "Y50=%.2f blk=%.1f%% blow=%.1f%% nan=%d inf=%d "
            "var=%.4f — %s"
            % (plan["frame"] or "frame", m["hero_in_frame"],
               m["min_clearance_m"], m["clipped_faces"], occl,
               m["y_p50"], m["black_pct"], m["blown_pct"],
               m["nan_pixels"], m["inf_pixels"],
               m["sample_variance"], "PASS" if ok else "FAIL"))


def render_oracle_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "render_oracle":
        raise ValueError("gates_story: not a render_oracle_plan dict")
    m = dict(plan["measurements"])
    m["occluder"] = plan.get("occluder", "")
    findings, failed = [], []
    for key in _ORACLE_KEYS:
        if not _oracle_passes(key, m):
            failed.append(key)
            findings.append(_finding(
                "render-oracle-failed", "error",
                "%s فشل — %s" % (_ORACLE_TITLES[key],
                                  _oracle_measured(key, m)),
                "أصلح %s قبل التسليم وأعد التصيير والوحي"
                % _ORACLE_TITLES[key], where=key))
    errors = len(findings)
    return {"ok": errors == 0, "ship": errors == 0,
            "findings": findings, "errors": errors, "warnings": 0,
            "failed": failed,
            "telemetry": render_oracle_telemetry(plan,
                                                 ok=errors == 0)}


def render_oracle_report(plan):
    result = render_oracle_check(plan)
    result["capability"] = "render.oracle"
    result["measurements"] = dict(plan["measurements"])
    result["frame"] = plan["frame"]
    passed = len(_ORACLE_KEYS) - result["errors"]
    if result["failed"]:
        m = dict(plan["measurements"],
                 occluder=plan.get("occluder", ""))
        detail = "الفاشل: " + "، ".join(
            "%s (%s)" % (k, _oracle_measured(k, m))
            for k in result["failed"])
    else:
        detail = "الثوابت التسعة كلها ناجحة"
    result["text"] = ("وحي التصيير %s: %d/9 ثوابت ناجحة، %s — %s"
                      % (plan["frame"] or "frame", passed, detail,
                         "يُسلَّم" if result["ship"] else "لا يُسلَّم"))
    return result


# ============================================ 7) direct.six_beat
# قالب قصة ست ضربات لفيلم قصير: دخول ← استعداد ← فعل رئيسي
# (النتيجة تكبر متداخلة معه) ← انتهاء ومغادرة (الأثر يتداخل
# مع المغادرة وينهي الفيلم). المتسلسلة تتلامس، والمتداخلة
# تتداخل فعلًا، والفعل الرئيسي لا يقصر عن مقدمته.

SIX_BEATS = (
    ("come-in", "الدخول: شيء يدخل المشهد"),
    ("get-ready", "الاستعداد: يستعد للفعل"),
    ("main-action", "الفعل الرئيسي: الحدث نفسه"),
    ("result-grows", "النتيجة تكبر: الأثر ينمو أثناء الفعل"),
    ("finish-leave", "الانتهاء والمغادرة: ينتهي ويغادر"),
    ("aftermath", "ما بعد الحدث: الأثر يبقى"),
)
SIX_BEAT_IDS = tuple(b[0] for b in SIX_BEATS)
SIX_BEAT_MIN_S = 0.3
_EPS = 1e-9


def _six_beat_rows(beats):
    rows = []
    for i, raw in enumerate(beats or ()):
        raw = raw if isinstance(raw, dict) else {}
        start, end = _num(raw.get("start_s")), _num(raw.get("end_s"))
        if start is None or end is None:
            raise ValueError("gates_story: beat %d start_s/end_s "
                             "must be numbers" % (i + 1))
        rows.append({"id": str(raw.get("id", "beat %d" % (i + 1))),
                     "start_s": start, "end_s": end,
                     "action": str(raw.get("action", ""))})
    return rows


def _six_beat_findings(beats, duration):
    findings = []

    def add(severity, code, message, hint=""):
        findings.append(_finding(code, severity, message, hint))

    if not beats:
        add("error", "six-beat-empty-plan",
            "لا ضربات: قصة الست ضربات تحتاجها كلها",
            "أضف ضربة لكل معرّف بالترتيب")
        return findings
    ids = [b["id"] for b in beats]
    for beat_id in ids:
        if beat_id not in SIX_BEAT_IDS:
            add("error", "six-beat-unknown-beat",
                "ضربة مجهولة %r" % beat_id,
                "سمِّها إحدى الست: " + "، ".join(SIX_BEAT_IDS))
    for beat_id in SIX_BEAT_IDS:
        if ids.count(beat_id) > 1:
            add("error", "six-beat-duplicate-beat",
                "الضربة %r تظهر %d مرات"
                % (beat_id, ids.count(beat_id)),
                "أبقِ كل ضربة مرة واحدة بالضبط")
        if beat_id not in ids:
            add("error", "six-beat-missing-beat",
                "الضربة %r ناقصة" % beat_id,
                "أضف ضربة %s بفعلها ونافذتها" % beat_id)
    known = [b for b in beats if b["id"] in SIX_BEAT_IDS]
    order = [SIX_BEAT_IDS.index(b["id"]) for b in known]
    if order != sorted(order):
        add("error", "six-beat-out-of-order",
            "الضربات ليست بترتيب الست",
            "رتّبها: " + " ← ".join(SIX_BEAT_IDS))
    for b in beats:
        if not b["action"].strip():
            add("error", "six-beat-no-action",
                "الضربة %r بلا فعل مسمّى" % b["id"],
                "اكتب سطرًا يقول ما يحدث في هذه الضربة")
        if b["start_s"] < 0.0 or b["end_s"] > duration + _EPS \
                or b["end_s"] <= b["start_s"]:
            add("error", "six-beat-bad-window",
                "نافذة %r هي %.3f..%.3f ث خارج 0..%.3f أو فارغة"
                % (b["id"], b["start_s"], b["end_s"], duration),
                "أبقِ كل ضربة داخل الفيلم بنهاية بعد البداية")
        if b["end_s"] - b["start_s"] < SIX_BEAT_MIN_S:
            add("warning", "six-beat-short-beat",
                "الضربة %r تدوم %.2f ث، دون %.1f ث"
                % (b["id"], b["end_s"] - b["start_s"],
                   SIX_BEAT_MIN_S),
                "ضربة أقصر من %.1f ث تومض؛ وسّعها أو ادمجها "
                "بجارتها" % SIX_BEAT_MIN_S)
    by_id = {}
    for b in known:
        by_id.setdefault(b["id"], b)
    if "come-in" in by_id and by_id["come-in"]["start_s"] > _EPS:
        add("error", "six-beat-gap",
            "الفيلم يبدأ عند %.3f ث لكن الدخول يجب أن يبدأ عند 0"
            % by_id["come-in"]["start_s"],
            "ابدأ الدخول عند 0.0 ث")
    if "aftermath" in by_id and \
            by_id["aftermath"]["end_s"] < duration - _EPS:
        add("error", "six-beat-gap",
            "الأثر ينتهي عند %.3f ث قبل نهاية الفيلم %.3f ث"
            % (by_id["aftermath"]["end_s"], duration),
            "دع الأثر يجري لنهاية الفيلم")
    for first, second in (("come-in", "get-ready"),
                          ("get-ready", "main-action"),
                          ("main-action", "finish-leave")):
        if first in by_id and second in by_id:
            prev_end = by_id[first]["end_s"]
            nxt_start = by_id[second]["start_s"]
            if nxt_start > prev_end + _EPS:
                add("error", "six-beat-gap",
                    "%s تبدأ عند %.3f ث، بعد %.3f ث من انتهاء %s "
                    "(زمن ميت)" % (second, nxt_start,
                                   nxt_start - prev_end, first),
                    "ابدأ %s حين تنتهي %s" % (second, first))
            elif nxt_start < prev_end - _EPS:
                add("error", "six-beat-overlap",
                    "%s تبدأ عند %.3f ث قبل انتهاء %s عند %.3f ث"
                    % (second, nxt_start, first, prev_end),
                    "المتسلسلة تتلامس؛ التداخل للنتيجة والأثر فقط")
    for a_id, b_id, hint in (
            ("main-action", "result-grows",
             "دع النتيجة تبدأ بالنمو والفعل ما زال يجري"),
            ("finish-leave", "aftermath",
             "دع الأثر يبدأ والموضوع ما زال يغادر")):
        if a_id in by_id and b_id in by_id:
            a, b = by_id[a_id], by_id[b_id]
            if b["start_s"] >= a["end_s"] \
                    or b["end_s"] <= a["start_s"]:
                add("error", "six-beat-no-overlap",
                    "%s %.3f..%.3f ث لا تتداخل أبدًا مع %s "
                    "%.3f..%.3f ث" % (b_id, b["start_s"], b["end_s"],
                                      a_id, a["start_s"],
                                      a["end_s"]), hint)
    if "main-action" in by_id:
        action = by_id["main-action"]
        action_len = action["end_s"] - action["start_s"]
        for other in ("come-in", "get-ready"):
            if other in by_id:
                other_len = (by_id[other]["end_s"]
                             - by_id[other]["start_s"])
                if action_len < other_len:
                    add("error", "six-beat-main-action-short",
                        "الفعل الرئيسي يدوم %.2f ث، أقصر من %s "
                        "(%.2f ث)" % (action_len, other, other_len),
                        "الفعل الرئيسي قلب الفيلم؛ أعطه على الأقل "
                        "طول مقدمته")
                    break
    return findings


def six_beat_plan(beats, duration):
    """خطة فيلم قصير على قالب الست ضربات (المدة 0<..≤120 ث)."""
    duration = _num(duration)
    if duration is None or not 0.0 < duration <= 120.0:
        raise ValueError("gates_story: duration must be in "
                         "(0, 120] s")
    rows = _six_beat_rows(beats)
    findings = _six_beat_findings(rows, duration)
    errors, warnings = _counts(findings)
    return {"kind": "six_beat", "beats": rows,
            "duration": duration, "findings": findings,
            "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def six_beat_check(plan):
    if not isinstance(plan, dict) or plan.get("kind") != "six_beat":
        raise ValueError("gates_story: not a six_beat_plan dict")
    rows = _six_beat_rows(plan.get("beats", ()))
    duration = _num(plan.get("duration"))
    if duration is None or not 0.0 < duration <= 120.0:
        raise ValueError("gates_story: six_beat duration must be "
                         "in (0, 120] s")
    findings = _six_beat_findings(rows, duration)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "beats": len(rows), "duration": duration}


def six_beat_report(plan):
    result = six_beat_check(plan)
    result["capability"] = "direct.six_beat"
    result["by_code"] = _by_code(result["findings"])
    lines = ["قصة الست ضربات: %d ضربة على %.1f ث، %d خطأ، "
             "%d تحذير — %s"
             % (result["beats"], result["duration"],
                result["errors"], result["warnings"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 8) direct.project_truth
# مصدر حقيقة واحد: بيان مُصدَّر يسمّي كل لقطة ومقطع نص
# وإعداد تصدير؛ لقطات ذرّية بهاش sha256، تعديلات وكيل قابلة
# للتراجع، طبقات مولّدة منفصلة، أزمنة كلمات داخل لقطتها،
# وعلوّ تصدير معلن (-14 LUFS هدفًا، -16..-14 نطاقًا).

TRUTH_GUARANTEES = ("single-source", "atomic-snapshots",
                    "undoable-agent-edits", "split-generated-layers",
                    "word-times", "export-loudness")
TRUTH_SHOT_KINDS = ("video", "image", "generated", "audio", "text")
TRUTH_LUFS_TARGET = -14.0
_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _truth_normalise(project):
    if not isinstance(project, dict):
        raise ValueError("gates_story: project must be a dict")
    shots = []
    for i, raw in enumerate(project.get("shots") or ()):
        raw = raw if isinstance(raw, dict) else {}
        start = _num(raw.get("start_s", 0.0))
        duration = _num(raw.get("duration_s", 0.0))
        if start is None or duration is None:
            raise ValueError("gates_story: shot %d start_s/"
                             "duration_s must be numbers" % (i + 1))
        shots.append({
            "id": str(raw.get("id", "")), "start_s": start,
            "duration_s": duration,
            "source": str(raw.get("source", "")),
            "kind": str(raw.get("kind", "video")),
            "edited_by": str(raw.get("edited_by", "human")),
            "edited_version": raw.get("edited_version"),
            "template": str(raw.get("template", "")),
            "layers": list(raw.get("layers") or ())})
    texts = []
    for i, raw in enumerate(project.get("text_clips") or ()):
        raw = raw if isinstance(raw, dict) else {}
        words = []
        for j, wraw in enumerate(raw.get("words") or ()):
            wraw = wraw if isinstance(wraw, dict) else {}
            wstart = _num(wraw.get("start_s", 0.0))
            wend = _num(wraw.get("end_s", 0.0))
            if wstart is None or wend is None:
                raise ValueError("gates_story: text clip %d word "
                                 "%d times must be numbers"
                                 % (i + 1, j + 1))
            words.append({"text": str(wraw.get("text", "")),
                          "start_s": wstart, "end_s": wend})
        texts.append({"id": str(raw.get("id", "")),
                      "shot_id": str(raw.get("shot_id", "")),
                      "words": words,
                      "no_word_times": bool(
                          raw.get("no_word_times", False))})
    snapshots = []
    for raw in project.get("snapshots") or ():
        raw = raw if isinstance(raw, dict) else {}
        snapshots.append({"version": raw.get("version"),
                          "timestamp": str(raw.get("timestamp", "")),
                          "sha256": str(raw.get("sha256", ""))})
    export = project.get("export")
    export = export if isinstance(export, dict) else {}
    return {"name": str(project.get("name", "")),
            "version": project.get("version"),
            "current_sha256": str(project.get("current_sha256", "")),
            "shots": shots, "text_clips": texts,
            "snapshots": snapshots, "export": export}


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _truth_findings(proj):
    findings = []

    def add(severity, code, message, hint=""):
        findings.append(_finding(code, severity, message, hint))

    if not proj["name"].strip():
        add("error", "project-truth-no-name",
            "المشروع بلا اسم", "أعطِ البيان اسمًا غير فارغ")
    version = proj["version"]
    if not _is_int(version) or version < 1:
        add("error", "project-truth-bad-version",
            "إصدار المشروع %r ليس عددًا صحيحًا موجبًا" % (version,),
            "ابدأ بالإصدار 1 وارفعه عند كل حفظ")
    shots = proj["shots"]
    if not shots:
        add("error", "project-truth-no-shots",
            "لا لقطات: البيان يحتاج لقطة على الأقل",
            "أضف لقطة لكل مشهد بمصدرها ومداها")
    ids = [s["id"] for s in shots]
    reported_dup = set()
    for shot_id in ids:
        if not shot_id.strip():
            add("error", "project-truth-shot-no-id",
                "لقطة بلا معرّف", "أعطِ كل لقطة معرّفًا فريدًا")
        elif ids.count(shot_id) > 1 \
                and shot_id not in reported_dup:
            add("error", "project-truth-duplicate-shot-id",
                "معرّف اللقطة %r يظهر %d مرات"
                % (shot_id, ids.count(shot_id)),
                "أبقِ كل معرّف فريدًا لتسمّيه اللقطات الذرّية")
            reported_dup.add(shot_id)
    for s in shots:
        if s["start_s"] < 0.0 or s["duration_s"] <= 0.0:
            add("error", "project-truth-shot-bad-span",
                "اللقطة %r مداها %.3f..%.3f ث"
                % (s["id"], s["start_s"],
                   s["start_s"] + s["duration_s"]),
                "أعطِ كل لقطة مدة موجبة داخل الفيلم")
        if not s["source"].strip():
            add("error", "project-truth-shot-no-source",
                "اللقطة %r بلا مصدر" % s["id"],
                "سمِّ ملف الوسائط أو نوعه أو مولّده")
        if s["kind"] not in TRUTH_SHOT_KINDS:
            add("error", "project-truth-shot-bad-kind",
                "نوع اللقطة %r هو %r" % (s["id"], s["kind"]),
                "الأنواع: " + "، ".join(TRUTH_SHOT_KINDS))
        if s["edited_by"] not in ("human", "agent"):
            add("error", "project-truth-shot-bad-editor",
                "محرّر اللقطة %r هو %r" % (s["id"], s["edited_by"]),
                "قل من حرّر: human أو agent")
        if s["kind"] == "generated":
            if not s["template"].strip():
                add("error", "project-truth-generated-no-template",
                    "اللقطة المولّدة %r بلا قالب" % s["id"],
                    "سمِّ القالب الذي وُلّدت منه")
            if not s["layers"]:
                add("error", "project-truth-generated-no-layers",
                    "اللقطة المولّدة %r بلا طبقات" % s["id"],
                    "قسّمها لطبقاتها القابلة للتحرير")
    for prev, nxt in zip(shots, shots[1:]):
        prev_end = prev["start_s"] + prev["duration_s"]
        if nxt["start_s"] > prev_end + _EPS:
            add("error", "project-truth-shot-gap",
                "اللقطة %r تبدأ عند %.3f ث، بعد %.3f ث من انتهاء "
                "%r" % (nxt["id"], nxt["start_s"],
                        nxt["start_s"] - prev_end, prev["id"]),
                "ابدأ التالية حين تنتهي السابقة أو أعلن الفجوة "
                "لقطة")
        elif nxt["start_s"] < prev_end - _EPS:
            add("error", "project-truth-shot-overlap",
                "اللقطة %r تبدأ عند %.3f ث قبل انتهاء %r عند "
                "%.3f ث" % (nxt["id"], nxt["start_s"], prev["id"],
                            prev_end),
                "لقطات البيان الواحد تتلامس؛ التداخل لمسارات "
                "منفصلة")
    snapshots = proj["snapshots"]
    snap_versions = [s["version"] for s in snapshots]
    for snap in snapshots:
        if not _is_int(snap["version"]):
            add("error", "project-truth-snapshot-bad-version",
                "إصدار لقطة ذرّية %r ليس عددًا صحيحًا"
                % (snap["version"],),
                "أصدِر كل لقطة ذرّية بعدد صحيح")
        if not snap["timestamp"].strip():
            add("error", "project-truth-snapshot-bad-timestamp",
                "لقطة ذرّية بلا طابع زمني",
                "اختم كل لقطة بوقت أخذها")
        if not _HEX64_RE.match(snap["sha256"]):
            add("error", "project-truth-snapshot-bad-hash",
                "هاش لقطة ذرّية %r ليس 64 حرف hex"
                % snap["sha256"],
                "اهاش حالة البيان بـsha256 للقطة")
    if not snapshots:
        add("error", "project-truth-no-snapshots",
            "لا لقطات ذرّية: الحالة الحالية غير محفوظة",
            "خذ لقطة ذرّية للبيان قبل التصيير")
    else:
        ints = [v for v in snap_versions if _is_int(v)]
        if len(ints) != len(snap_versions) or any(
                b <= a for a, b in zip(ints, ints[1:])):
            add("error", "project-truth-snapshot-not-increasing",
                "إصدارات اللقطات الذرّية %s لا تتزايد"
                % (snap_versions,),
                "أصدِر اللقطات بالترتيب، كلٌّ أعلى من سابقتها")
        if ints and _is_int(version) and ints[-1] != version:
            add("error", "project-truth-snapshot-stale",
                "أحدث لقطة ذرّية إصدار %d والمشروع إصدار %d"
                % (ints[-1], version),
                "التقط الحالة الحالية ليتفق البيان وآخر لقطة")
        if ints and proj["current_sha256"] and \
                snapshots[-1]["sha256"] != proj["current_sha256"]:
            add("error", "project-truth-hash-mismatch",
                "هاش أحدث لقطة لا يطابق هاش البيان الحالي",
                "تغيّر البيان منذ آخر لقطة؛ التقطه مجددًا قبل "
                "التصيير")
    for s in shots:
        if s["edited_by"] != "agent":
            continue
        edit_v = s["edited_version"]
        if not _is_int(edit_v) or edit_v < 1:
            add("error", "project-truth-agent-edit-no-version",
                "اللقطة المعدّلة بالوكيل %r بلا إصدار تعديل"
                % s["id"],
                "سجّل في أي إصدار هبط تعديل الوكيل")
            continue
        ints = [v for v in snap_versions if _is_int(v)]
        if not any(v >= edit_v for v in ints):
            add("error", "project-truth-agent-edit-no-snapshot",
                "اللقطة %r (إصدار %d) بلا لقطة ذرّية عند تعديلها "
                "أو بعده" % (s["id"], edit_v),
                "التقط بعد كل تعديل وكيل ليبقى قابلًا للتراجع")
    shot_by_id = {s["id"]: s for s in shots if s["id"].strip()}
    for t in proj["text_clips"]:
        if not t["id"].strip():
            add("error", "project-truth-text-no-id",
                "مقطع نص بلا معرّف",
                "أعطِ كل مقطع نص معرّفًا فريدًا")
        shot = shot_by_id.get(t["shot_id"])
        if shot is None:
            add("error", "project-truth-text-no-shot",
                "مقطع النص %r يسمّي لقطة مجهولة %r"
                % (t["id"], t["shot_id"]),
                "اربط كل مقطع نص بلقطة في البيان")
        if not t["words"]:
            if t["no_word_times"]:
                add("warning", "project-truth-text-no-word-times",
                    "مقطع النص %r يعلن لا أزمنة كلمات" % t["id"],
                    "معلن وصادق: الكلمات تمتلئ بثبات لا كلمة كلمة")
            else:
                add("error", "project-truth-text-no-words",
                    "مقطع النص %r بلا أزمنة كلمات ولا إعلان"
                    % t["id"],
                    "أضف أزمنة الكلمات أو أعلن no_word_times")
            continue
        prev_end = None
        for w in t["words"]:
            if not w["text"].strip():
                add("error", "project-truth-word-no-text",
                    "كلمة فارغة في مقطع النص %r" % t["id"],
                    "كل كلمة موقّتة تحتاج نصها")
            if w["end_s"] <= w["start_s"]:
                add("error", "project-truth-word-bad-span",
                    "الكلمة %r في %r مداها %.3f..%.3f ث"
                    % (w["text"], t["id"], w["start_s"], w["end_s"]),
                    "الكلمة تحتاج نهاية بعد البداية")
            if shot is not None and (
                    w["start_s"] < shot["start_s"] - _EPS
                    or w["end_s"] > shot["start_s"]
                    + shot["duration_s"] + _EPS):
                add("error", "project-truth-word-out-of-shot",
                    "الكلمة %r في %r (%.3f..%.3f ث) خارج اللقطة "
                    "%r (%.3f..%.3f ث)"
                    % (w["text"], t["id"], w["start_s"], w["end_s"],
                       shot["id"], shot["start_s"],
                       shot["start_s"] + shot["duration_s"]),
                    "أبقِ كل كلمة داخل مدى لقطتها")
            if prev_end is not None \
                    and w["start_s"] < prev_end - _EPS:
                add("error", "project-truth-word-overlap",
                    "الكلمة %r في %r تبدأ عند %.3f ث قبل انتهاء "
                    "سابقتها عند %.3f ث"
                    % (w["text"], t["id"], w["start_s"], prev_end),
                    "أزمنة الكلمات بالترتيب وبلا تداخل")
            prev_end = max(prev_end or 0.0, w["end_s"])
    export = proj["export"]
    if not export:
        add("error", "project-truth-export-missing",
            "البيان لا يعلن تصديرًا",
            "أعلن صيغة التصدير وهدف علوّه")
    else:
        if not str(export.get("format", "")).strip():
            add("error", "project-truth-export-no-format",
                "التصدير بلا صيغة", "أعلن صيغة التصدير (mp4…)")
        loudness = export.get("loudness_lufs")
        if _num(loudness) is None:
            add("error", "project-truth-export-no-loudness",
                "التصدير بلا هدف علوّ",
                "أعلن علوّ التصدير بـLUFS (الهدف %.0f)"
                % TRUTH_LUFS_TARGET)
        elif not LOUDNESS_BAND[0] <= float(loudness) \
                <= LOUDNESS_BAND[1]:
            add("warning", "project-truth-loudness-outside",
                "علوّ التصدير %.1f LUFS خارج %.0f..%.0f"
                % (float(loudness), LOUDNESS_BAND[0],
                   LOUDNESS_BAND[1]),
                "الهدف %.0f LUFS؛ المكس نفسه يفحصه سلّم الشرح"
                % TRUTH_LUFS_TARGET)
    return findings


def project_truth_plan(project):
    """خطة بيان مشروع على نموذج مصدر الحقيقة الواحد."""
    proj = _truth_normalise(project)
    findings = _truth_findings(proj)
    errors, warnings = _counts(findings)
    return {"kind": "project_truth", "project": proj,
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def project_truth_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "project_truth":
        raise ValueError("gates_story: not a project_truth_plan dict")
    proj = _truth_normalise(plan.get("project", {}))
    findings = _truth_findings(proj)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "project": proj,
            "coverage": {"total": len(TRUTH_GUARANTEES),
                         "enforced": len(TRUTH_GUARANTEES),
                         "guarantees": list(TRUTH_GUARANTEES)},
            "shots": len(proj["shots"]),
            "snapshots": len(proj["snapshots"]),
            "words": sum(len(t["words"])
                         for t in proj["text_clips"])}


def project_truth_report(plan):
    result = project_truth_check(plan)
    result["capability"] = "direct.project_truth"
    result["by_code"] = _by_code(result["findings"])
    lines = ["حقيقة المشروع: %r إصدار %s، %d لقطة، %d لقطة "
             "ذرّية، %d كلمة — %s (%d خطأ، %d تحذير)؛ ضمانات "
             "%d/%d منفّذة"
             % (result["project"]["name"],
                result["project"]["version"], result["shots"],
                result["snapshots"], result["words"],
                "يُسلَّم" if result["ok"] else "محظور",
                result["errors"], result["warnings"],
                result["coverage"]["enforced"],
                result["coverage"]["total"])]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 9) look.style_crosswalk
# جدول عبور 39 أسلوبًا في 10 عائلات على ما يُصيَّر فعلًا:
# covered يُصيَّر، partial تقنيته مغطاة جزئيًا، new لا شيء
# يصيّره (اسم في قائمة برومبت أو فهرس ليس تغطية). العدّ
# المدروس: 9 مغطاة / 11 جزئية / 19 جديدة. الأسلوب الجديد
# لا يُسلَّم إلا بوصفة مكتوبة، والأسلوب الرئيسي واحد معلن.

STYLE_FAMILIES = (
    "drawn on a board", "hand-drawn and painted", "cartoon",
    "paper and puppets", "print and craft",
    "graphic and explainer", "3D look", "cinema eras",
    "screens and science", "abstract",
)
# slug -> (family, name, status, nearest studied renderer or None)
STYLES_39 = {
    "whiteboard": ("drawn on a board", "Whiteboard", "covered",
                   "whiteboard draw-script module"),
    "chalkboard": ("drawn on a board", "Chalkboard", "covered",
                   "chalkboard image recipe"),
    "notepad-doodle": ("drawn on a board", "Notepad doodle",
                       "partial", "notebook frame + sketchbook params"),
    "blueprint": ("drawn on a board", "Blueprint", "partial",
                  "blueprint frame only"),
    "pencil-sketch": ("hand-drawn and painted", "Pencil sketch",
                      "covered", "hand-drawn pencil params+renderer"),
    "urban-sketch": ("hand-drawn and painted", "Urban sketch",
                     "partial", "pencil/ink-sketch params"),
    "crayon-book": ("hand-drawn and painted", "Crayon book",
                    "covered", "hand-drawn crayon params+renderer"),
    "watercolour": ("hand-drawn and painted", "Watercolour",
                    "covered", "watercolor image recipe"),
    "one-line": ("hand-drawn and painted", "One line", "new", None),
    "cel-line-boil": ("hand-drawn and painted", "Cel line boil",
                      "partial", "crosshatch ink-line boil"),
    "flat-vector": ("cartoon", "Flat vector", "partial",
                    "flat palettes only, no renderer"),
    "80s-cel-anime": ("cartoon", "80s cel anime", "new", None),
    "stick-figure": ("cartoon", "Stick figure", "covered",
                     "whiteboard stick drawable"),
    "cut-out-collage": ("paper and puppets", "Cut-out collage",
                        "partial", "cut-paper torn-edge params"),
    "red-papercut": ("paper and puppets", "Red papercut", "new",
                     "cut-paper is a different craft"),
    "paper-pop-up": ("paper and puppets", "Paper pop-up", "new",
                     None),
    "shadow-puppet": ("paper and puppets", "Shadow puppet", "new",
                      None),
    "woodcut": ("print and craft", "Woodcut", "partial",
                "woodcut recipe palette only"),
    "engraving": ("print and craft", "Engraving", "new", None),
    "silkscreen-poster": ("print and craft", "Silkscreen poster",
                          "partial", "riso two-colour print params"),
    "ukiyo-e": ("print and craft", "Ukiyo-e", "covered",
                "ukiyoe image recipe"),
    "art-deco": ("print and craft", "Art deco", "new", None),
    "stained-glass": ("print and craft", "Stained glass", "new",
                      None),
    "memphis-diorama": ("graphic and explainer", "Memphis diorama",
                        "new", None),
    "sticker-explainer": ("graphic and explainer",
                          "Sticker explainer", "new", None),
    "math-diagram": ("graphic and explainer", "Math diagram",
                     "covered", "math grid/axis params+renderer"),
    "low-poly-island": ("3D look", "Low-poly island", "new", None),
    "brick-toy": ("3D look", "Brick toy", "new", None),
    "glass-product": ("3D look", "Glass product", "partial",
                      "clean-glass colour grade only"),
    "claymation": ("3D look", "Claymation", "new", None),
    "lidar-survey": ("3D look", "Lidar survey", "new", None),
    "silent-film": ("cinema eras", "Silent film", "partial",
                    "newsreel planner + 35mm frame"),
    "newsreel": ("cinema eras", "Newsreel", "covered",
                 "newsreel piece planner"),
    "pixel-art-rpg": ("screens and science", "Pixel art RPG",
                      "partial", "pixel params+renderer, no RPG screen"),
    "microscope": ("screens and science", "Microscope", "new", None),
    "hologram-hud": ("screens and science", "Hologram HUD", "new",
                     None),
    "circuit-board": ("screens and science", "Circuit board",
                      "new", None),
    "liquid-motion": ("abstract", "Liquid motion", "new", None),
    "generative-abstract": ("abstract", "Generative abstract",
                            "new", None),
}
STYLE_SLUGS = tuple(STYLES_39)


def style_crosswalk_coverage():
    """مجاميع الكتالوج + تفصيل العائلات، مشتقة كل مرة."""
    by_family = {f: {"covered": 0, "partial": 0, "new": 0,
                     "styles": []} for f in STYLE_FAMILIES}
    totals = {"covered": 0, "partial": 0, "new": 0}
    for slug, (family, _name, status, _src) in STYLES_39.items():
        totals[status] += 1
        by_family[family][status] += 1
        by_family[family]["styles"].append(slug)
    return {"total": len(STYLES_39), "covered": totals["covered"],
            "partial": totals["partial"], "new": totals["new"],
            "by_family": by_family}


def _style_normalise(styles, primary, recipes):
    if isinstance(styles, str) \
            or not isinstance(styles, (list, tuple)):
        raise ValueError("gates_story: styles must be a list of "
                         "style slugs")
    rows = []
    for slug in styles:
        if not isinstance(slug, str) or not slug.strip():
            raise ValueError("gates_story: every style must be a "
                             "non-empty slug")
        rows.append(slug.strip())
    if primary is not None and (not isinstance(primary, str)
                                or not primary.strip()):
        raise ValueError("gates_story: primary must be a slug or None")
    primary = primary.strip() if isinstance(primary, str) else None
    if recipes is None:
        recipes = {}
    if not isinstance(recipes, dict):
        raise ValueError("gates_story: recipes must be a dict "
                         "slug -> note")
    clean = {}
    for key, value in recipes.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError("gates_story: recipes map slugs to "
                             "note strings")
        clean[key.strip()] = value
    return rows, primary, clean


def _style_findings(styles, primary, recipes):
    findings = []

    def add(severity, code, message, hint=""):
        findings.append(_finding(code, severity, message, hint))

    if not styles:
        add("error", "style-crosswalk-empty",
            "لا أساليب: اختر واحدًا من الـ39 على الأقل",
            "اختر الأسلوب الرئيسي من الكتالوج")
        return findings
    for slug in styles:
        if slug not in STYLES_39:
            add("error", "style-crosswalk-unknown-style",
                "أسلوب مجهول %r" % slug,
                "سمِّه أحد أسماء الكتالوج الـ39 أو احذفه")
    seen = set()
    for slug in styles:
        if slug in seen:
            add("error", "style-crosswalk-duplicate-style",
                "الأسلوب %r مذكور %d مرات"
                % (slug, styles.count(slug)),
                "اذكر كل أسلوب مرة واحدة")
        seen.add(slug)
    if primary is None:
        add("error", "style-crosswalk-no-primary",
            "لا أسلوب رئيسي معلن", "سمِّ الأسلوب الرئيسي الواحد")
    elif primary not in styles:
        add("error", "style-crosswalk-primary-not-listed",
            "الأسلوب الرئيسي %r ليس في أساليب الفيلم" % primary,
            "أضفه للأساليب أو اختر مذكورًا")
    for slug in dict.fromkeys(styles):
        entry = STYLES_39.get(slug)
        if entry and entry[2] == "new" \
                and not (recipes.get(slug) or "").strip():
            add("error", "style-crosswalk-new-no-recipe",
                "الأسلوب الجديد %r بلا وصفة" % slug,
                "اكتب سطرًا كيف سيُرسم %r أو احذفه" % slug)
    if primary in STYLES_39:
        status = STYLES_39[primary][2]
        if status == "partial":
            add("warning", "style-crosswalk-primary-partial",
                "الأسلوب الرئيسي %r جزئي" % primary,
                "يُصيَّر جزء من المظهر فقط؛ أكمل المُصيِّر أو "
                "اختر رئيسيًا مغطى")
        elif status == "new":
            add("warning", "style-crosswalk-primary-new",
                "الأسلوب الرئيسي %r جديد" % primary,
                "لا مُصيِّر له بعد؛ الوصفة وعد لا مُصيِّر — ابنِه "
                "قبل التصوير")
    return findings


def style_crosswalk_plan(styles, primary=None, recipes=None):
    """خطة أساليب فيلم على جدول عبور الـ39."""
    rows, primary, clean = _style_normalise(styles, primary, recipes)
    findings = _style_findings(rows, primary, clean)
    errors, warnings = _counts(findings)
    return {"kind": "style_crosswalk", "styles": rows,
            "primary": primary, "recipes": clean,
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def style_crosswalk_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "style_crosswalk":
        raise ValueError("gates_story: not a style_crosswalk_plan "
                         "dict")
    rows, primary, clean = _style_normalise(
        plan.get("styles", ()), plan.get("primary"),
        plan.get("recipes"))
    findings = _style_findings(rows, primary, clean)
    errors, warnings = _counts(findings)
    chosen = {"covered": [], "partial": [], "new": []}
    for slug in dict.fromkeys(rows):
        entry = STYLES_39.get(slug)
        if entry is not None:
            chosen[entry[2]].append(slug)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "styles": rows, "primary": primary,
            "coverage": style_crosswalk_coverage(),
            "chosen": chosen}


def style_crosswalk_report(plan):
    result = style_crosswalk_check(plan)
    result["capability"] = "look.style_crosswalk"
    result["by_code"] = _by_code(result["findings"])
    coverage = result["coverage"]
    lines = ["جدول عبور الأساليب: %d أسلوب — %d مغطى، %d جزئي، "
             "%d جديد (الكتالوج %d/%d/%d من 39)، %d خطأ، "
             "%d تحذير — %s"
             % (len(result["styles"]),
                len(result["chosen"]["covered"]),
                len(result["chosen"]["partial"]),
                len(result["chosen"]["new"]),
                coverage["covered"], coverage["partial"],
                coverage["new"], result["errors"],
                result["warnings"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 10) direct.camera_moves
# تصنيف 17 حركة كاميرا + 10 انتقالات مشهد، كلٌّ بحالة تصيير
# صادقة: rendered تُرسم اليوم، partial جزئيًا، recipe وصفة
# فقط (تحذير لا صمت). المعاملات بنطاقاتها؛ حركتا مقياس أو
# حركتا تركيز أو تجميد مع حركة لا تتداخل؛ الانتقال 0.1-2.0ث
# ويقود للقطة تالية.

# slug -> (family, status, when, {param: spec})
# spec: (low, high) نطاق عددي (حدود صحيحة = معامل صحيح)،
# ("choice", (...)) اختيار، ("layer",) اسم طبقة عمق.
CAMERA_MOVES = {
    "orbit-depth": ("orbit", "rendered",
                    "الدوران حول الموضوع مع انفصال طبقات العمق",
                    {"degrees": (0.0, 180.0), "radius": (0.0, 0.5)}),
    "snap-zoom": ("zoom", "rendered",
                  "الاندفاع لتفصيل في خاطفة سريعة",
                  {"factor": (1.0, 2.0), "snap_s": (0.05, 0.5)}),
    "crane": ("vertical", "rendered",
              "الصعود أو الهبوط فوق المشهد كرافعة",
              {"travel_frac": (0.0, 1.0),
               "direction": ("choice", ("up", "down"))}),
    "crab-track": ("lateral", "rendered",
                   "الانزلاق جانبيًا مع الموضوع والبارالاكس سليم",
                   {"distance": (0.0, 1.0),
                    "direction": ("choice", ("left", "right"))}),
    "dolly-zoom": ("zoom", "partial",
                   "الخلفية تتنفس والموضوع ثابت",
                   {"zoom": (1.0, 2.0), "counter": (0.0, 1.0)}),
    "rack-focus": ("focus", "rendered",
                   "تسليم العين من طبقة لأخرى",
                   {"from_layer": ("layer",), "to_layer": ("layer",),
                    "max_blur": (0.0, 200.0)}),
    "foreground-pass": ("depth", "rendered",
                        "جسم قريب يجتاح أمام العدسة",
                        {"pass_frac": (0.0, 1.0)}),
    "pull-back": ("zoom", "rendered",
                  "كشف المشهد كله من تفصيل",
                  {"zoom": (0.0, 0.5)}),
    "freeze-frame": ("time", "rendered",
                     "إيقاف الزمن على إطار لتهبط جملة", {}),
    "pov-mask": ("mask", "recipe",
                 "الرؤية بعيني الشخصية مقنّعة",
                 {"mask": ("choice", ("circle", "keyhole",
                                      "binoculars")),
                  "feather": (0.0, 1.0)}),
    "time-ramp": ("time", "recipe",
                  "الإبطاء أو التسريع داخل لقطة",
                  {"speed": (0.1, 4.0)}),
    "dutch-tilt": ("angle", "recipe",
                   "إمالة الأفق لقلق لحظة",
                   {"angle_deg": (-30.0, 30.0)}),
    "tilt-shift": ("focus", "partial",
                   "المشهد مصغّرًا بشريط ضبابية",
                   {"blur_px": (0.0, 40.0), "band_frac": (0.1, 0.9)}),
    "focus-pulse": ("focus", "rendered",
                    "تنفّس التركيز دخولًا وخروجًا على نبضة",
                    {"pulses": (1, 5), "max_blur": (0.0, 200.0)}),
    "focus-hunt": ("focus", "rendered",
                   "العدسة تبحث ثم تجد الموضوع",
                   {"hunts": (1, 5), "max_blur": (0.0, 200.0)}),
    "handheld": ("shake", "rendered",
                 "كاميرا بشرية تتنفس على لحظة حقيقية",
                 {"amplitude_px": (0.0, 50.0),
                  "frequency_hz": (0.1, 30.0)}),
    "camera-push": ("zoom", "rendered",
                    "الميل البطيء نحو الموضوع",
                    {"zoom": (0.0, 0.5)}),
}
SCENE_TRANSITIONS = {
    "whip": ("recipe", "ضبابية بان سريع تمسح للمشهد التالي"),
    "zoom-through": ("recipe", "الغوص عبر الإطار للمشهد التالي"),
    "page-turn": ("recipe", "المشهد ينقلب كصفحة كتاب"),
    "tear-away": ("recipe", "الورق يتمزق كاشفًا التالي"),
    "tape-pull": ("recipe", "شريط لاصق ينزع المشهد"),
    "stamp-cut": ("recipe", "التالي يُختم فوق القديم"),
    "infinite-zoom": ("recipe", "زوم لا نهائي للمشهد التالي"),
    "pop-up-book": ("recipe", "التالي ينبثق ككتاب ورقي"),
    "keyhole": ("recipe", "إطلال من ثقب مفتاح"),
    "burn-away": ("recipe", "المشهد يحترق مبتعدًا"),
}
TRANSITION_MIN_S = 0.1
TRANSITION_MAX_S = 2.0
_SCALE_MOVES = frozenset({"snap-zoom", "camera-push", "pull-back",
                          "dolly-zoom"})
_FOCUS_MOVES = frozenset({"rack-focus", "focus-pulse", "focus-hunt"})


def camera_moves_coverage():
    counts = {"rendered": 0, "partial": 0, "recipe": 0}
    for entry in CAMERA_MOVES.values():
        counts[entry[1]] += 1
    return {"total": len(CAMERA_MOVES),
            "rendered": counts["rendered"],
            "partial": counts["partial"],
            "recipe": counts["recipe"],
            "transitions": len(SCENE_TRANSITIONS)}


def _param_default(spec):
    if spec and spec[0] == "choice":
        return spec[1][0]
    if spec and spec[0] == "layer":
        return None
    low, high = spec
    if isinstance(low, int) and isinstance(high, int):
        return (low + high) // 2
    return round((low + high) / 2.0, 3)


def _camera_normalise(shots):
    rows = []
    for raw in shots or []:
        raw = raw if isinstance(raw, dict) else {}
        duration = _num(raw.get("duration_s", 0.0))
        moves = []
        for m in raw.get("moves", ()) or ():
            m = m if isinstance(m, dict) else {}
            kind = str(m.get("kind", ""))
            entry = CAMERA_MOVES.get(kind)
            if entry is not None:
                given = m.get("params") or {}
                params = {name: given.get(name, _param_default(spec))
                          for name, spec in entry[3].items()}
            else:
                params = dict(m.get("params") or {})
            start = _num(m.get("start_s", 0.0))
            end = _num(m.get("end_s", raw.get("duration_s", 0.0)))
            moves.append({"kind": kind,
                          "start_s": 0.0 if start is None else start,
                          "end_s": 0.0 if end is None else end,
                          "params": params})
        trans = raw.get("transition_out")
        if trans is not None:
            trans = trans if isinstance(trans, dict) else {}
            tdur = _num(trans.get("duration_s", 0.0))
            trans = {"kind": str(trans.get("kind", "")),
                     "duration_s": 0.0 if tdur is None else tdur}
        rows.append({"id": str(raw.get("id", "")),
                     "duration_s": 0.0 if duration is None
                     else duration,
                     "moves": moves, "transition_out": trans})
    return rows


def _camera_findings(rows):
    findings = []

    def add(code, severity, message, hint):
        findings.append(_finding(code, severity, message, hint))

    seen_ids = set()
    for idx, shot in enumerate(rows):
        if not shot["id"]:
            add("camera-shot-no-id", "error",
                "اللقطة %d بلا معرّف" % (idx + 1),
                "أعطِ كل لقطة معرّفًا تسمّيه الحركات والانتقالات")
        elif shot["id"] in seen_ids:
            add("camera-move-duplicate-shot", "error",
                "معرّف اللقطة %r مستخدم مرتين" % shot["id"],
                "معرّفات اللقطات فريدة في خطة الحركات")
        else:
            seen_ids.add(shot["id"])
        duration = shot["duration_s"]
        duration_ok = duration > 0
        if not duration_ok:
            add("camera-shot-no-duration", "error",
                "مدة اللقطة %r هي %.2f ث"
                % (shot["id"] or idx + 1, duration),
                "اللقطة تحتاج مدة موجبة قبل أن تُنطق حركاتها")
        if not shot["moves"]:
            add("camera-move-static-shot", "warning",
                "اللقطة %r بلا حركة كاميرا" % shot["id"],
                "الثبات اختيار؛ قاعدة السينما تريد الكاميرا "
                "تتحرك ببطء")
        for move in shot["moves"]:
            kind = move["kind"]
            entry = CAMERA_MOVES.get(kind)
            if entry is None:
                add("camera-move-unknown-kind", "error",
                    "اللقطة %r تستخدم حركة مجهولة %r"
                    % (shot["id"], kind),
                    "اختر إحدى حركات الكتالوج الـ17")
                continue
            if duration_ok and (move["start_s"] < 0
                                or move["end_s"] > duration):
                add("camera-move-out-of-shot", "error",
                    "اللقطة %r حركة %s تجري %.2f-%.2f ث في لقطة "
                    "%.2f ث" % (shot["id"], kind, move["start_s"],
                                move["end_s"], duration),
                    "أبقِ كل حركة داخل لقطتها")
            if move["start_s"] >= move["end_s"]:
                add("camera-move-empty-span", "error",
                    "اللقطة %r حركة %s مداها %.2f-%.2f ث"
                    % (shot["id"], kind, move["start_s"],
                       move["end_s"]),
                    "الحركة تحتاج بداية قبل النهاية")
            for name, spec in entry[3].items():
                value = move["params"].get(name)
                if spec and spec[0] == "layer":
                    if not isinstance(value, str) \
                            or not value.strip():
                        add("camera-move-missing-param", "error",
                            "اللقطة %r حركة %s بلا طبقة %s"
                            % (shot["id"], kind, name),
                            "سمِّ الطبقة التي ينتقل التركيز منها/إليها")
                    continue
                if spec and spec[0] == "choice":
                    if value not in spec[1]:
                        add("camera-move-param-out-of-range", "error",
                            "اللقطة %r حركة %s معامل %s هو %r"
                            % (shot["id"], kind, name, value),
                            "اختر: " + "، ".join(spec[1]))
                    continue
                low, high = spec
                if isinstance(low, int) and isinstance(high, int):
                    ok = _is_int(value) and low <= value <= high
                else:
                    ok = _num(value) is not None \
                        and low <= float(value) <= high
                if not ok:
                    add("camera-move-param-out-of-range", "error",
                        "اللقطة %r حركة %s معامل %s هو %s خارج "
                        "%.3g-%.3g" % (shot["id"], kind, name, value,
                                       low, high),
                        "أبقِ كل معامل داخل نطاقه")
            if entry[1] == "recipe":
                add("camera-move-recipe-only", "warning",
                    "اللقطة %r حركة %s بلا مُصيِّر بعد"
                    % (shot["id"], kind),
                    "وصفة فقط: %s" % entry[2])
            elif entry[1] == "partial":
                add("camera-move-partial-render", "warning",
                    "اللقطة %r حركة %s تُصيَّر جزئيًا"
                    % (shot["id"], kind),
                    "تُصيَّر جزئيًا: %s" % entry[2])
        moves = shot["moves"]
        for i in range(len(moves)):
            for j in range(i + 1, len(moves)):
                a, b = moves[i], moves[j]
                if a["kind"] not in CAMERA_MOVES \
                        or b["kind"] not in CAMERA_MOVES:
                    continue
                if not (a["start_s"] < b["end_s"]
                        and b["start_s"] < a["end_s"]):
                    continue
                if a["kind"] in _SCALE_MOVES \
                        and b["kind"] in _SCALE_MOVES:
                    reason = "حركتا مقياس"
                elif a["kind"] in _FOCUS_MOVES \
                        and b["kind"] in _FOCUS_MOVES:
                    reason = "حركتا تركيز"
                elif "freeze-frame" in (a["kind"], b["kind"]):
                    reason = "تجميد مع حركة متحركة"
                else:
                    continue
                add("camera-move-conflict", "error",
                    "اللقطة %r: %s تتداخل مع %s (%s)"
                    % (shot["id"], a["kind"], b["kind"], reason),
                    "حركة واحدة لكل قناة في وقت؛ رتّبها متتابعة")
        trans = shot["transition_out"]
        if trans is not None:
            tentry = SCENE_TRANSITIONS.get(trans["kind"])
            if tentry is None:
                add("camera-transition-unknown-kind", "error",
                    "اللقطة %r تنتقل بمجهول %r"
                    % (shot["id"], trans["kind"]),
                    "اختر إحدى انتقالات الكتالوج العشر")
            if not (TRANSITION_MIN_S <= trans["duration_s"]
                    <= TRANSITION_MAX_S):
                add("camera-transition-duration", "error",
                    "انتقال اللقطة %r يدوم %.2f ث خارج %.1f-%.1f ث"
                    % (shot["id"], trans["duration_s"],
                       TRANSITION_MIN_S, TRANSITION_MAX_S),
                    "أبقِ الانتقالات بين 0.1 و2.0 ث")
            if idx == len(rows) - 1:
                add("camera-transition-no-next", "error",
                    "اللقطة %r أخيرة لكن لها انتقال خارج"
                    % shot["id"],
                    "الانتقال يحتاج لقطة تالية يصل إليها")
            elif tentry is not None and tentry[0] == "recipe":
                add("camera-transition-recipe-only", "warning",
                    "انتقال اللقطة %r نوع %r بلا مُصيِّر بعد"
                    % (shot["id"], trans["kind"]),
                    "وصفة فقط: %s" % tentry[1])
    return findings


def camera_moves_plan(shots):
    """خطة حركات كاميرا على كتالوج 17 حركة + 10 انتقالات."""
    rows = _camera_normalise(shots)
    findings = _camera_findings(rows)
    errors, warnings = _counts(findings)
    return {"kind": "camera_moves", "shots": rows,
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def camera_moves_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "camera_moves":
        raise ValueError("gates_story: not a camera_moves_plan dict")
    rows = _camera_normalise(plan.get("shots", ()))
    findings = _camera_findings(rows)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "shots": rows, "coverage": camera_moves_coverage(),
            "moves_used": sorted({m["kind"] for s in rows
                                  for m in s["moves"]}),
            "transitions_used": sorted(
                {s["transition_out"]["kind"] for s in rows
                 if s["transition_out"] is not None})}


def camera_moves_report(plan):
    result = camera_moves_check(plan)
    result["capability"] = "direct.camera_moves"
    result["by_code"] = _by_code(result["findings"])
    coverage = result["coverage"]
    n_moves = sum(len(s["moves"]) for s in result["shots"])
    lines = ["حركات الكاميرا: %d لقطة، %d حركة، %d انتقال — %s "
             "(%d خطأ، %d تحذير)؛ الكتالوج %d مُصيَّرة / %d "
             "جزئية / %d وصفة من %d"
             % (len(result["shots"]), n_moves,
                len(result["transitions_used"]),
                "يُسلَّم" if result["ok"] else "محظور",
                result["errors"], result["warnings"],
                coverage["rendered"], coverage["partial"],
                coverage["recipe"], coverage["total"])]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ---------------- فحصان فرعيان: rtl_caption + tashkeel (مدمجان)
# لا قدرة مستقلة لهما هنا؛ يُستدعيان على نص كل سطر داخل
# text.lyric_align وtext.live_lyrics. الاتجاه: أول حرف قوي
# يقرر القاعدة، وترتيب الكلمات البصري يعكس الجريات العربية
# ويُبقي اللاتينية/الأرقام بترتيبها، وعلامات الترقيم تلتصق
# بكلمتها، ولا محارف تحكم ثنائية الاتجاه، ولا تقسيم متساوٍ
# يخفي التوقيت. التشكيل: 14 علامة + امتداد نون الغنة، علامة
# واحدة للصوت على الحرف، شدة واحدة قبل صوتها (ترتيب
# U+FC5E–U+FC63)، ولا علامة بلا قاعدة أو على غير حرف عربي.

BIDI_CONTROLS = frozenset(
    "‎‏‪‫‬‭‮"
    "⁦⁧⁨⁩")
RTL_MAX_SWITCHES = 2


def _is_arabic_letter(ch):
    return ("؀" <= ch <= "ۿ" or "ݐ" <= ch <= "ݿ"
            or "ࢠ" <= ch <= "ࣿ") and ch.isalpha()


def _word_script(word):
    has_ar = any(_is_arabic_letter(c) for c in word)
    has_la = any(c.isalpha() and not _is_arabic_letter(c)
                 for c in word)
    if has_ar and has_la:
        return "mixed"
    if has_ar:
        return "arabic"
    if has_la:
        return "latin"
    if any(unicodedata.category(c).startswith("P") for c in word):
        return "punct"
    return "other"


def _base_direction(text):
    for ch in str(text):
        if ch.isalpha():
            return "rtl" if _is_arabic_letter(ch) else "ltr"
    return "ltr"


def _word_runs(words):
    runs = []
    for word in words:
        script = _word_script(word)
        if script == "punct" and runs:
            runs[-1].append(word)
            continue
        if runs and _word_script(runs[-1][0]) == script:
            runs[-1].append(word)
        else:
            runs.append([word])
    return runs


def rtl_visual_order(words, base="rtl"):
    """ترتيب الكلمات البصري المتوقع يسارًا ليمين لسطر."""
    words = [str(w) for w in words]
    if base != "rtl" or not words:
        return list(words)
    visual = []
    for run in reversed(_word_runs(words)):
        if _word_script(run[0]) == "arabic":
            visual.extend(reversed(run))
        else:
            visual.extend(run)
    return visual


def _has_presentation_form(text):
    return any("ﭐ" <= c <= "﷿" or "ﹰ" <= c <= "﻿"
               for c in text)


def rtl_line_findings(text, rendered_text=None, line_index=0):
    """فحص اتجاه سطر واحد (فحص فرعي مدمج، لا قدرة مستقلة).

    ``rendered_text`` ما حُرِق فعلًا إن عُرف: النص المنطقي
    الخام لعربي خطأ (يُرسم منفصلًا معكوسًا)، وترتيب كلمات
    مخالف للبصري المتوقع خطأ، وأشكال العرض تُقبل كمُشكَّلة
    (انحراف موثق في ترويسة الملف: لا محرك تشكيل هنا).
    """
    findings = []

    def add(code, message, hint, severity="error"):
        findings.append(_finding(code, severity, message, hint,
                                 line=line_index, subcheck="rtl"))

    text = str(text)
    if not text.strip():
        add("rtl-empty-line", "سطر الكلمات فارغ",
            "احذف السطر الفارغ أو أعطه نصه")
        return findings
    if any(c in BIDI_CONTROLS for c in text):
        add("rtl-bidi-control",
            "السطر يحمل محرف تحكم ثنائي الاتجاه",
            "احذف محارف التحكم — الاتجاه من أول حرف قوي")
    if len(text) > MAX_CHARS_STRETCH:
        add("rtl-line-too-long",
            "السطر %d حرفًا فوق حد التمديد %d"
            % (len(text), MAX_CHARS_STRETCH),
            "أعد اللف ليناسب %d حرفًا" % MAX_CHARS_PER_LINE)
    elif len(text) > MAX_CHARS_PER_LINE:
        add("rtl-long-line",
            "السطر %d حرفًا فوق حد %d"
            % (len(text), MAX_CHARS_PER_LINE),
            "أعد اللف إلا إن كان سطر التمديد الأخير",
            severity="warning")
    words = text.split()
    for pos, word in enumerate(words):
        if _word_script(word) == "punct":
            add("rtl-orphan-punctuation",
                "الكلمة %d %r ترقيم وحده" % (pos, word),
                "أبقِ الترقيم ملتصقًا بكلمته — ؟ وحيدة تهبط "
                "وسط الجملة")
            break
    switches = len(_word_runs(words)) - 1
    if switches > RTL_MAX_SWITCHES:
        add("rtl-many-switches",
            "السطر يبدّل الخط %d مرات" % switches,
            "سطر الكلمات يُقرأ أفضل بتبديلين على الأكثر "
            "(مصطلح لاتيني واحد مضمّن)؛ قسّم السطر",
            severity="warning")
    if rendered_text is not None:
        rendered = str(rendered_text)
        if any(_is_arabic_letter(c) for c in text):
            if _has_presentation_form(rendered):
                pass  # مُشكَّل بأشكال عرض: لا تحقق داخلي هنا
            elif rendered == text and \
                    rtl_visual_order(words, _base_direction(text)) \
                    != words:
                add("rtl-unshaped-export",
                    "النص المرسوم هو السلسلة المنطقية الخام",
                    "احرق النص البصري المُشكَّل — الخام يُرسم "
                    "منفصلًا معكوسًا")
            elif rendered.split() != rtl_visual_order(
                    words, _base_direction(text)):
                add("rtl-order-mismatch",
                    "ترتيب المرسوم %r لا يطابق البصري المتوقع %r"
                    % (rendered.split(),
                       rtl_visual_order(words,
                                        _base_direction(text))),
                    "أعد الرسم بالترتيب البصري؛ مصطلح لاتيني أو "
                    "؟ قفزت مكانها يحظر التسليم")
        elif rendered != text:
            add("rtl-order-mismatch",
                "سطر لاتيني رُسم %r والمتوقع %r" % (rendered, text),
                "احرق نص الكلمات كما كُتب")
    return findings


# كود -> (اسم، نوع)؛ نوع vowel/tanween/sukun صوت واحد للحرف.
TASHKEEL_MARKS = {
    0x064B: ("FATHATAN", "tanween"), 0x064C: ("DAMMATAN", "tanween"),
    0x064D: ("KASRATAN", "tanween"), 0x064E: ("FATHA", "vowel"),
    0x064F: ("DAMMA", "vowel"), 0x0650: ("KASRA", "vowel"),
    0x0651: ("SHADDA", "shadda"), 0x0652: ("SUKUN", "sukun"),
    0x0653: ("MADDAH", "maddah"), 0x0654: ("HAMZA ABOVE", "hamza"),
    0x0655: ("HAMZA BELOW", "hamza"),
    0x0656: ("SUBSCRIPT ALEF", "alef"),
    0x0657: ("INVERTED DAMMA", "vowel"),
    0x0670: ("SUPERSCRIPT ALEF", "alef"),
    0x0658: ("NOON GHUNNA", "ghunna"),   # امتداد قرآني معترف به
}
SHADDA_LIGATURES = {
    (0x0651, 0x064C): 0xFC5E, (0x0651, 0x064D): 0xFC5F,
    (0x0651, 0x064E): 0xFC60, (0x0651, 0x064F): 0xFC61,
    (0x0651, 0x0650): 0xFC62, (0x0651, 0x0670): 0xFC63,
}
_VOCALISATION = ("vowel", "tanween", "sukun")
_UNKNOWN_RANGES = ((0x064B, 0x065F), (0x0670, 0x0670),
                   (0x06D6, 0x06DC), (0x06DF, 0x06E8),
                   (0x06EA, 0x06ED))


def tashkeel_mark_name(ch):
    entry = TASHKEEL_MARKS.get(ord(ch))
    return entry[0] if entry else None


def shadda_ligature(vowel_ch):
    cp = SHADDA_LIGATURES.get((0x0651, ord(vowel_ch)))
    return chr(cp) if cp is not None else None


def _mark_kind(ch):
    entry = TASHKEEL_MARKS.get(ord(ch))
    if entry is not None:
        return entry[1]
    if unicodedata.category(ch) in ("Mn", "Me") or any(
            lo <= ord(ch) <= hi for lo, hi in _UNKNOWN_RANGES):
        return "unknown"
    return None


def _word_bases(word):
    """لكل حرف قاعدة علاماته بالترتيب + روابط شدة+صوت.

    التطويل (U+0640) شفاف: يمدّ الحرف السابق ولا يعيد ضبط
    القاعدة التي تلتصق بها العلامة.
    """
    bases, current = [], None
    for pos, ch in enumerate(word):
        if ch == "ـ":
            continue
        kind = _mark_kind(ch)
        if kind is not None:
            if current is None:
                bases.append({"char": None, "index": pos,
                              "marks": [(ch, kind, pos)]})
                current = bases[-1]
            else:
                current["marks"].append((ch, kind, pos))
            continue
        current = {"char": ch, "index": pos, "marks": []}
        bases.append(current)
    ligatures = []
    for base in bases:
        if base["char"] is None:
            continue
        if "shadda" not in [k for _, k, _ in base["marks"]]:
            continue
        for ch, kind, _ in base["marks"]:
            if kind in ("vowel", "tanween", "alef"):
                lig = shadda_ligature(ch)
                if lig is not None:
                    ligatures.append({
                        "base": base["char"], "vowel": ch,
                        "ligature": lig,
                        "ligature_cp": "U+%04X" % ord(lig)})
    return bases, ligatures


def tashkeel_line_findings(text, line_index=0):
    """فحص تشكيل سطر واحد (فحص فرعي مدمج، لا قدرة مستقلة)."""
    findings = []

    def add(code, message, hint):
        findings.append(_finding(code, "error", message, hint,
                                 line=line_index,
                                 subcheck="tashkeel"))

    text = str(text)
    if not text.strip():
        add("tashkeel-empty-line", "سطر الكلمات فارغ",
            "احذف السطر الفارغ أو أعطه نصه")
        return findings
    for word in text.split():
        bases, _ = _word_bases(word)
        for base in bases:
            if base["char"] is None:
                for ch, kind, _ in base["marks"]:
                    name = tashkeel_mark_name(ch) \
                        or "U+%04X" % ord(ch)
                    if kind == "unknown":
                        add("tashkeel-unknown-mark",
                            "علامة U+%04X في بدء %r ليست في جدول "
                            "التشكيل" % (ord(ch), word),
                            "علامة مركّبة غير مدرجة مقامرة خط")
                    else:
                        add("tashkeel-leading-mark",
                            "علامة %s في بدء %r بلا حرف قاعدة"
                            % (name, word),
                            "العلامة تجلس على حرف — انقلها بعد "
                            "قاعدتها")
                continue
            if not _is_arabic_letter(base["char"]):
                for ch, kind, _ in base["marks"]:
                    if kind == "unknown":
                        continue
                    add("tashkeel-mark-on-non-letter",
                        "علامة %s على %r وليس حرفًا عربيًا"
                        % (tashkeel_mark_name(ch)
                           or "U+%04X" % ord(ch), base["char"]),
                        "التشكيل على الحروف العربية فقط")
                continue
            kinds = [k for _, k, _ in base["marks"]]
            vocalisations = [k for k in kinds if k in _VOCALISATION]
            if len(vocalisations) > 1:
                add("tashkeel-double-vocalisation",
                    "القاعدة %r تحمل صوتين في %r"
                    % (base["char"], word),
                    "حرف واحد صوت واحد — أبقِ ما تحتاجه التلاوة")
            if kinds.count("shadda") > 1:
                add("tashkeel-double-shadda",
                    "القاعدة %r تحمل شدتين في %r"
                    % (base["char"], word),
                    "شدة واحدة لكل حرف — احذف المكررة")
            if "shadda" in kinds and vocalisations:
                first_vowel = next(i for i, k in enumerate(kinds)
                                   if k in _VOCALISATION)
                if first_vowel < kinds.index("shadda"):
                    add("tashkeel-shadda-after-vowel",
                        "القاعدة %r صوتها قبل شدتها في %r"
                        % (base["char"], word),
                        "الترتيب القانوني شدة ثم صوت — ترتيب "
                        "روابط U+FC5E–U+FC63")
            for ch, kind, _ in base["marks"]:
                if kind == "unknown":
                    add("tashkeel-unknown-mark",
                        "علامة U+%04X على %r ليست في جدول التشكيل"
                        % (ord(ch), base["char"]),
                        "علامة مركّبة غير مدرجة مقامرة خط")
    return findings


def _line_subchecks(text, rendered_text, line_index):
    """rtl + tashkeel على سطر؛ النص الفارغ تتولاه بوابته الأم."""
    if not str(text).strip():
        return []
    return (rtl_line_findings(text, rendered_text, line_index)
            + tashkeel_line_findings(text, line_index))


# ============================================ 11) text.lyric_story
# عقد قصة كلمات + بوابة مظهر: كل كلمة بمعرّف وبداية/نهاية
# خاصة داخل مقطعها بالترتيب، إبرازات وتموّجات تسمّي كلمات
# حقيقية، أحداث معروفة داخل المقطع، نوافذ زوم داخل الفيلم
# بلا تداخل، كتابة على توقيت كل كلمة (لا انتشار متساوٍ)،
# إعداد مسبق من 15 ومفاتيح أسلوب معروفة، والتصيير النهائي
# ينتظر 6 لقطات ثابتة + معاينة 8 ثوانٍ معتمدة.

LYRIC_PRESETS = (
    "vscode-dark", "glitch", "light", "dracula", "nord",
    "gruvbox", "monokai", "synthwave", "cyberpunk", "macos",
    "pastel", "terminal", "matrix", "amber-crt", "vim",
)
LYRIC_DEFAULT_PRESET = "vscode-dark"
LYRIC_EVENT_KINDS = frozenset(("autocomplete", "glitch", "bug"))
LYRIC_STYLE_KEYS = frozenset((
    "background", "text_color", "highlight_color", "font",
    "font_px", "window", "caret_color", "line_spacing"))
LYRIC_LOOK_STILLS = 6
LYRIC_PREVIEW_MIN_S = 8.0
LYRIC_WORD_MIN_S = 0.08
LYRIC_GUARANTEES = ("words", "marks", "events", "typing",
                    "style", "look")


def _lyric_story_normalise(story):
    if not isinstance(story, dict):
        raise ValueError("gates_story: story must be a dict")
    chunks = []
    for ci, raw in enumerate(story.get("chunks", []) or []):
        raw = raw if isinstance(raw, dict) else {}
        words = []
        for w in raw.get("words", []) or []:
            w = w if isinstance(w, dict) else {}
            words.append({"id": w.get("id"),
                          "text": str(w.get("text", "")),
                          "start_s": _num(w.get("start_s")),
                          "end_s": _num(w.get("end_s"))})
        events = []
        for e in raw.get("events", []) or []:
            e = e if isinstance(e, dict) else {}
            events.append({"kind": str(e.get("kind", "")),
                           "at_s": _num(e.get("at_s"))})
        zooms = []
        for z in raw.get("zoom_outs", []) or []:
            z = z if isinstance(z, dict) else {}
            zooms.append({"start_s": _num(z.get("start_s")),
                          "end_s": _num(z.get("end_s"))})
        chunks.append({
            "index": ci,
            "id": str(raw.get("id", "chunk %d" % ci)),
            "start_s": _num(raw.get("start_s")),
            "end_s": _num(raw.get("end_s")),
            "words": words,
            "highlights": list(raw.get("highlights", []) or []),
            "squiggles": list(raw.get("squiggles", []) or []),
            "events": events, "zoom_outs": zooms,
            "typing": str(raw.get("typing", "per-word"))})
    look = story.get("look")
    if isinstance(look, dict):
        look = {"stills": [_num(t) for t in
                           look.get("stills", []) or []],
                "preview_s": _num(look.get("preview_s")),
                "approved": bool(look.get("approved", False))}
    else:
        look = None
    return {"title": str(story.get("title", "")),
            "duration_s": _num(story.get("duration_s")) or 0.0,
            "preset": story.get("preset"),
            "chunks": chunks,
            "style": dict(story.get("style", {}) or {}),
            "look": look,
            "final_render": bool(story.get("final_render", False))}


def _lyric_story_findings(story):
    findings = []

    def add(code, severity, message, hint, chunk=None, word=None):
        findings.append(_finding(code, severity, message, hint,
                                 chunk=chunk, word=word))

    if not story["title"].strip():
        add("lyric-story-no-title", "error", "القصة بلا عنوان",
            "سمِّ الأغنية/القصة في title")
    duration = story["duration_s"]
    if duration <= 0:
        add("lyric-story-bad-duration", "error",
            "duration_s هي %s وليست موجبة" % duration,
            "أعطِ القصة مدة الأغنية بالثواني")
    preset = story["preset"]
    if preset is None:
        add("lyric-story-preset-default", "warning",
            "لا إعداد مسبق معلن؛ يُستخدم %r" % LYRIC_DEFAULT_PRESET,
            "أعلن أحد الإعدادات الـ15 في preset")
    elif preset not in LYRIC_PRESETS:
        add("lyric-story-unknown-preset", "error",
            "الإعداد %r ليس من الـ15" % (preset,),
            "اختر أحد أسماء الإعدادات الـ15")
    chunks = story["chunks"]
    if not chunks:
        add("lyric-story-no-chunks", "error", "القصة بلا مقاطع",
            "قسّم الكلمات لمقاطع بنطاقات كلمات")
    prev_chunk_end = None
    for chunk in chunks:
        cid = chunk["id"]
        cstart, cend = chunk["start_s"], chunk["end_s"]
        if cstart is None or cend is None:
            add("lyric-story-chunk-no-times", "error",
                "المقطع %r بلا start_s/end_s" % cid,
                "أعطِ كل مقطع بدايته ونهايته", chunk=cid)
            cstart = cstart if cstart is not None else 0.0
            cend = cend if cend is not None else 0.0
        elif cstart < 0 or cend <= cstart or (
                duration > 0 and cend > duration):
            add("lyric-story-chunk-outside", "error",
                "المقطع %r مداه %.2f-%.2f ث خارج فيلم %.2f ث"
                % (cid, cstart, cend, duration),
                "أبقِ كل مقطع داخل 0..duration_s", chunk=cid)
        if prev_chunk_end is not None and cstart < prev_chunk_end:
            add("lyric-story-chunk-overlap", "error",
                "المقطع %r يبدأ عند %.2f ث قبل انتهاء سابقه عند "
                "%.2f ث" % (cid, cstart, prev_chunk_end),
                "رتّب المقاطع زمنيًا بلا تداخل", chunk=cid)
        prev_chunk_end = max(prev_chunk_end or 0.0, cend)
        words = chunk["words"]
        if not words:
            add("lyric-story-chunk-no-words", "error",
                "المقطع %r بلا كلمات" % cid,
                "أعطِ كل مقطع نطاقات كلماته", chunk=cid)
        word_ids, prev_word_end = set(), None
        for wi, w in enumerate(words):
            wid = w["id"]
            if not wid:
                add("lyric-story-word-no-id", "error",
                    "مقطع %r كلمة %d بلا معرّف" % (cid, wi),
                    "أعطِ كل كلمة معرّفًا؛ الإبرازات تشير بالمعرّف",
                    chunk=cid)
            elif wid in word_ids:
                add("lyric-story-word-duplicate-id", "error",
                    "مقطع %r يكرر معرّف الكلمة %r" % (cid, wid),
                    "أعطِ كل كلمة معرّفًا فريدًا",
                    chunk=cid, word=wid)
            else:
                word_ids.add(wid)
            wstart, wend = w["start_s"], w["end_s"]
            if wstart is None or wend is None:
                add("lyric-story-word-no-times", "error",
                    "مقطع %r كلمة %r بلا start_s/end_s"
                    % (cid, wid),
                    "أعطِ كل كلمة توقيتها؛ لا تقسيم متساوٍ أبدًا",
                    chunk=cid, word=wid)
                continue
            if wend <= wstart:
                add("lyric-story-word-bad-span", "error",
                    "مقطع %r كلمة %r مداها %.2f-%.2f ث"
                    % (cid, wid, wstart, wend),
                    "كل كلمة نهاية بعد بداية", chunk=cid, word=wid)
            elif wstart < cstart or wend > cend:
                add("lyric-story-word-outside-chunk", "error",
                    "مقطع %r كلمة %r مداها %.2f-%.2f ث خارج "
                    "مقطعها %.2f-%.2f ث"
                    % (cid, wid, wstart, wend, cstart, cend),
                    "أبقِ كل نطاق كلمة داخل مقطعه",
                    chunk=cid, word=wid)
            if prev_word_end is not None and wstart < prev_word_end:
                add("lyric-story-word-overlap", "error",
                    "مقطع %r كلمة %r تبدأ عند %.2f ث قبل انتهاء "
                    "سابقتها عند %.2f ث"
                    % (cid, wid, wstart, prev_word_end),
                    "رتّب الكلمات زمنيًا بلا تداخل",
                    chunk=cid, word=wid)
            if wend > wstart \
                    and wend - wstart < LYRIC_WORD_MIN_S:
                add("lyric-story-word-very-short", "warning",
                    "مقطع %r كلمة %r تدوم %.2f ث، أسرع من أن "
                    "تُكتب وتُقرأ" % (cid, wid, wend - wstart),
                    "كلمة دون %.2f ث غير مقروءة؛ راجع المحاذاة"
                    % LYRIC_WORD_MIN_S, chunk=cid, word=wid)
            if prev_word_end is None or wend > prev_word_end:
                prev_word_end = wend
        for hid in chunk["highlights"]:
            if hid not in word_ids:
                add("lyric-story-highlight-unknown-word", "error",
                    "مقطع %r يبرز كلمة %r ليست من كلماته"
                    % (cid, hid),
                    "أبرز فقط كلمات المقطع الفعلية",
                    chunk=cid, word=hid)
        for sid in chunk["squiggles"]:
            if sid not in word_ids:
                add("lyric-story-squiggle-unknown-word", "error",
                    "مقطع %r يموّج كلمة %r ليست من كلماته"
                    % (cid, sid),
                    "موّج فقط كلمات المقطع الفعلية",
                    chunk=cid, word=sid)
        typing = chunk["typing"]
        if typing == "even":
            add("lyric-story-typing-even-spread", "error",
                "مقطع %r يكتب كلماته بانتشار متساوٍ على العبارة"
                % cid,
                "اجعل الكتابة per-word على توقيت كل كلمة",
                chunk=cid)
        elif typing != "per-word":
            add("lyric-story-typing-unknown", "error",
                "كتابة مقطع %r هي %r" % (cid, typing),
                "أعلن الكتابة per-word", chunk=cid)
        for ev in chunk["events"]:
            if ev["kind"] not in LYRIC_EVENT_KINDS:
                add("lyric-story-event-unknown-kind", "error",
                    "نوع حدث مقطع %r هو %r" % (cid, ev["kind"]),
                    "استخدم autocomplete أو glitch أو bug",
                    chunk=cid)
            if ev["at_s"] is None or ev["at_s"] < cstart \
                    or ev["at_s"] > cend:
                add("lyric-story-event-outside", "error",
                    "حدث مقطع %r نوع %r عند %s ث خارج مقطعه "
                    "%.2f-%.2f ث" % (cid, ev["kind"], ev["at_s"],
                                     cstart, cend),
                    "ضع كل حدث داخل مقطعه", chunk=cid)
        prev_zoom_end = None
        for z in chunk["zoom_outs"]:
            zstart, zend = z["start_s"], z["end_s"]
            if zstart is None or zend is None or zend <= zstart \
                    or zstart < 0 \
                    or (duration > 0 and zend > duration):
                add("lyric-story-zoom-outside", "error",
                    "نافذة زوم مقطع %r هي %s-%s ث خارج الفيلم"
                    % (cid, z["start_s"], z["end_s"]),
                    "أبقِ نوافذ الزوم داخل 0..duration_s",
                    chunk=cid)
            elif prev_zoom_end is not None \
                    and zstart < prev_zoom_end:
                add("lyric-story-zoom-overlap", "error",
                    "نافذة زوم مقطع %r تبدأ عند %.2f ث قبل "
                    "انتهاء سابقتها عند %.2f ث"
                    % (cid, zstart, prev_zoom_end),
                    "رتّب نوافذ الزوم زمنيًا بلا تداخل", chunk=cid)
            if zend is not None and (prev_zoom_end is None
                                     or zend > prev_zoom_end):
                prev_zoom_end = zend
    for key in story["style"]:
        if key not in LYRIC_STYLE_KEYS:
            add("lyric-story-style-unknown-key", "error",
                "تجاوز الأسلوب %r ليس مفتاحًا معروفًا" % key,
                "تجاوز فقط: " + "، ".join(sorted(LYRIC_STYLE_KEYS)))
    look = story["look"]
    if look is None:
        if story["final_render"]:
            add("lyric-story-look-missing", "error",
                "تصيير نهائي مطلوب بلا ورقة مظهر — صيّر %d "
                "ثابتات + معاينة %.0f ث أولًا"
                % (LYRIC_LOOK_STILLS, LYRIC_PREVIEW_MIN_S),
                "شغّل فحص المظهر واعتمده قبل النهائي")
        else:
            add("lyric-story-look-pending", "warning",
                "ورقة المظهر لم تُصيَّر بعد — %d ثابتات + "
                "معاينة %.0f ث قبل النهائي"
                % (LYRIC_LOOK_STILLS, LYRIC_PREVIEW_MIN_S),
                "شغّل فحص المظهر قبل التصيير النهائي")
    else:
        stills = look["stills"]
        if len(stills) < LYRIC_LOOK_STILLS:
            add("lyric-story-look-few-stills", "error",
                "ورقة المظهر %d ثابتة، يلزم %d"
                % (len(stills), LYRIC_LOOK_STILLS),
                "صيّر %d ثابتات عبر الفيلم" % LYRIC_LOOK_STILLS)
        for t in stills:
            if t is None or t < 0 or (duration > 0 and t > duration):
                add("lyric-story-look-still-outside", "error",
                    "ثابتة مظهر عند %s ث خارج فيلم %.2f ث"
                    % (t, duration),
                    "ضع كل ثابتة داخل 0..duration_s")
        preview = look["preview_s"]
        if preview is None or preview < LYRIC_PREVIEW_MIN_S:
            add("lyric-story-look-short-preview", "error",
                "معاينة المظهر %s ث، يلزم %.0f ث على الأقل"
                % (preview, LYRIC_PREVIEW_MIN_S),
                "صيّر معاينة %.0f ث على الأقل" % LYRIC_PREVIEW_MIN_S)
        if not look["approved"]:
            add("lyric-story-look-not-approved", "error",
                "ورقة المظهر والمعاينة غير معتمدتين بعد",
                "اعتمد ورقة المظهر قبل التصيير النهائي")
    return findings


def lyric_story_plan(story, final_render=None):
    """خطة عقد قصة كلمات؛ final_render يتجاوز علم القصة."""
    norm = _lyric_story_normalise(story)
    if final_render is not None:
        norm["final_render"] = bool(final_render)
    findings = _lyric_story_findings(norm)
    errors, warnings = _counts(findings)
    norm.update({"kind": "lyric_story", "findings": findings,
                 "words": sum(len(c["words"])
                              for c in norm["chunks"]),
                 "errors": errors, "warnings": warnings,
                 "ok": errors == 0})
    return norm


def lyric_story_check(plan):
    if not isinstance(plan, dict) \
            or plan.get("kind") != "lyric_story":
        raise ValueError("gates_story: not a lyric_story_plan dict")
    findings = _lyric_story_findings(_lyric_story_normalise(plan))
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "words": sum(len(c.get("words", []))
                         for c in plan.get("chunks", [])),
            "chunks": len(plan.get("chunks", [])),
            "coverage": {"total": len(LYRIC_GUARANTEES),
                         "enforced": len(LYRIC_GUARANTEES),
                         "guarantees": list(LYRIC_GUARANTEES),
                         "presets": len(LYRIC_PRESETS)}}


def lyric_story_report(plan):
    result = lyric_story_check(plan)
    result["capability"] = "text.lyric_story"
    result["by_code"] = _by_code(result["findings"])
    lines = ["قصة الكلمات: %d مقطع، %d كلمة، %d خطأ، %d تحذير "
             "— %s" % (result["chunks"], result["words"],
                       result["errors"], result["warnings"],
                       "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 12) text.lyric_align
# محاذاة ثم تصيير: توقيت كل كلمة aligned (مقاس من الصوت) أو
# placed (احتياطي لما لم يحسمه المحاذي) — المُوضَع يُبلَّغ
# ولا يُزوَّر كمُحاذى، ويمتلئ بثبات لا كلمة كلمة ولا يرتفع.
# الكلمة المُحاذاة تمتلئ 0..1 على مداها وترتفع عند انتهائها
# (12px على آخر 0.15ث، سقف 24px). نص كل سطر يمر بفحصي
# rtl/tashkeel الفرعيين المدمجين.

ALIGN_SOURCES = ("aligned", "placed")
FILL_LIFT_PX = 12.0
FILL_MAX_LIFT_PX = 24.0
FILL_LIFT_S = 0.15


def _even_split(rows, tolerance_s=0.001):
    """كشف التقسيم المتساوي: مدد واحدة وكلمات مختلفة."""
    if len(rows) < 2:
        return False
    durations = [float(r["end_s"]) - float(r["start_s"])
                 for r in rows]
    if len({str(r["word"]) for r in rows}) < 2:
        return False
    return all(abs(d - durations[0]) <= tolerance_s
               for d in durations)


def _align_line_findings(rows, line_index):
    findings = []

    def add(code, message, hint, severity="error"):
        findings.append(_finding(code, severity, message, hint,
                                 line=line_index))

    if not rows:
        add("lyric_align-missing-timings",
            "السطر بلا توقيتات كلمات",
            "أعطِ كل كلمة بدايتها ونهايتها بمصدر؛ لا توقيت من "
            "تقسيم متساوٍ أبدًا")
        return findings
    placed = [r for r in rows if r.get("source") == "placed"
              and r.get("start_s") is not None
              and r.get("end_s") is not None]
    if len(placed) >= 2 and _even_split(placed):
        add("lyric_align-even-split-placed",
            "الكلمات المُوضعة تتشارك مدة واحدة — الاحتياطي "
            "تقسيم متساوٍ",
            "أعد محاذاة السطر أو أعطِ المُوضعة مددًا مقاسة "
            "غير متساوية")
    prev_end = None
    for pos, row in enumerate(rows):
        word = str(row.get("word", ""))
        source = row.get("source")
        if source is None:
            add("lyric_align-missing-source",
                "الكلمة %d %r بلا مصدر توقيت" % (pos, word),
                "أعلن aligned أو placed لكل كلمة — غير المعلن "
                "يُقرأ مُحاذى ويخفي التزوير")
        elif source not in ALIGN_SOURCES:
            add("lyric_align-unknown-source",
                "الكلمة %d %r مصدرها مجهول %r" % (pos, word, source),
                "استخدم aligned أو placed")
        start, end = row.get("start_s"), row.get("end_s")
        if start is None or end is None:
            add("lyric_align-missing-timings",
                "الكلمة %d %r بلا بداية/نهاية" % (pos, word),
                "أعطِ كل كلمة توقيتها؛ لا تقسيم متساوٍ")
            continue
        start, end = float(start), float(end)
        if end <= start:
            add("lyric_align-bad-duration",
                "الكلمة %d %r مدتها صفر/سالبة (%.2f..%.2f ث)"
                % (pos, word, start, end),
                "الكلمة المغناة تحتاج مدى موجبًا")
        if prev_end is not None and start < prev_end:
            add("lyric_align-overlap",
                "الكلمة %d %r تبدأ عند %.2f ث قبل انتهاء سابقتها "
                "عند %.2f ث" % (pos, word, start, prev_end),
                "مديات الكلمات لا تتداخل بترتيب الغناء")
        prev_end = end if prev_end is None else max(prev_end, end)
        fill = str(row.get("fill", "steady" if source == "placed"
                           else "word"))
        if fill not in ("word", "steady"):
            add("lyric_align-unknown-fill",
                "الكلمة %d %r امتلاؤها مجهول %r" % (pos, word, fill),
                "استخدم word (للمُحاذاة) أو steady (للمُوضعة)")
        elif source == "placed" and fill == "word":
            add("lyric_align-placed-per-word-fill",
                "الكلمة المُوضعة %d %r تمتلئ كلمة كلمة"
                % (pos, word),
                "المُوضعة بلا لحظة غناء موثوقة — املأ السطر "
                "بثبات")
    if placed and len(placed) == len(rows):
        add("lyric_align-all-placed",
            "كل كلمات السطر مُوضعة — يمتلئ بثبات والتوقيت "
            "احتياطي",
            "أعد المحاذاة حين تستطيع؛ قابل للتسليم كامتلاء ثابت",
            severity="warning")
    return findings


def _align_placed(rows_by_line):
    return [{"line": i, "word": str(r.get("word", ""))}
            for i, rows in enumerate(rows_by_line)
            for r in rows if r.get("source") == "placed"]


def lyric_align_plan(lines, lift_px=FILL_LIFT_PX,
                     lift_s=FILL_LIFT_S):
    """خطة كلمات محاذاة-ثم-تصيير بصدق المُوضَع.

    ``lines`` قائمة ``{text, words:[{word, start_s, end_s,
    source, fill?}], rendered_text?}``. نص السطر (أو كلماته
    مجمّعة) يمر بفحصي rtl/tashkeel الفرعيين.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    lift_px, lift_s = _num(lift_px), _num(lift_s)
    if lift_px is None or not 0 <= lift_px <= FILL_MAX_LIFT_PX:
        raise ValueError("gates_story: lift_px must be 0..%s"
                         % FILL_MAX_LIFT_PX)
    if lift_s is None or not 0 <= lift_s <= 0.5:
        raise ValueError("gates_story: lift_s must be 0..0.5 s")
    rows_out, findings = [], []
    for i, raw in enumerate(lines or []):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            words_raw = raw.get("words")
            rendered = raw.get("rendered_text")
        else:
            text, words_raw, rendered = str(raw), None, None
        rows = []
        for pos, w in enumerate(words_raw or []):
            w = w if isinstance(w, dict) else {}
            source = w.get("source")
            fill = w.get("fill")
            if fill is None:
                fill = "steady" if source == "placed" else "word"
            start, end = _num(w.get("start_s")), _num(w.get("end_s"))
            rows.append({
                "index": pos, "word": str(w.get("word", "")),
                "start_s": start, "end_s": end,
                "duration_s": (end - start if start is not None
                               and end is not None else None),
                "source": source, "fill": str(fill)})
        line_text = text or " ".join(r["word"] for r in rows)
        line_findings = _align_line_findings(rows, i) \
            + _line_subchecks(line_text, rendered, i)
        findings.extend(line_findings)
        starts = [r["start_s"] for r in rows
                  if r["start_s"] is not None]
        ends = [r["end_s"] for r in rows if r["end_s"] is not None]
        rows_out.append({
            "index": i, "text": text, "rendered_text": rendered,
            "words": rows,
            "span_s": [min(starts), max(ends)]
            if starts and ends else None,
            "base": _base_direction(line_text),
            "visual_words": rtl_visual_order(
                line_text.split(), _base_direction(line_text)),
            "findings": line_findings})
    placed = _align_placed([r["words"] for r in rows_out])
    errors, warnings = _counts(findings)
    return {"kind": "lyric_align", "lift_px": lift_px,
            "lift_s": lift_s, "lines": rows_out,
            "placed": placed, "findings": findings,
            "words": sum(len(r["words"]) for r in rows_out),
            "placed_words": len(placed),
            "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def lyric_align_check(plan):
    """إعادة اشتقاق النتائج وتقرير المُوضَع من الصفوف."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "lyric_align":
        raise ValueError("gates_story: not a lyric_align_plan dict")
    findings, rows_by_line = [], []
    for line in plan.get("lines", []):
        rows = line.get("words", [])
        rows_by_line.append(rows)
        idx = line.get("index", 0)
        line_text = str(line.get("text", "")) or " ".join(
            str(r.get("word", "")) for r in rows)
        findings.extend(_align_line_findings(rows, idx))
        findings.extend(_line_subchecks(
            line_text, line.get("rendered_text"), idx))
    lift_px = _num(plan.get("lift_px", FILL_LIFT_PX))
    lift_s = _num(plan.get("lift_s", FILL_LIFT_S))
    if lift_px is None or lift_s is None \
            or not 0 <= lift_px <= FILL_MAX_LIFT_PX \
            or not 0 <= lift_s <= 0.5:
        findings.append(_finding(
            "lyric_align-bad-lift", "error",
            "lift_px %s / lift_s %s خارج النطاق"
            % (plan.get("lift_px"), plan.get("lift_s")),
            "lift_px بين 0 و%s وlift_s بين 0 و0.5 ث"
            % FILL_MAX_LIFT_PX, line=0))
    derived = _align_placed(rows_by_line)
    stored = plan.get("placed", [])
    if sorted((p.get("line"), p.get("word")) for p in stored) != \
            sorted((p.get("line"), p.get("word")) for p in derived):
        findings.append(_finding(
            "lyric_align-placed-unreported", "error",
            "تقرير المُوضَع المخزّن لا يطابق الكلمات المُوضعة "
            "في الصفوف",
            "التقرير يُشتق من الصفوف؛ لا تحرّره يدويًا", line=0))
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "words": sum(len(r) for r in rows_by_line),
            "placed": len(derived),
            "lines": len(plan.get("lines", []))}


def lyric_fill_frame(plan, line_index, t):
    """إطار امتلاء+ارتفاع حتمي لسطر عند زمن t.

    المُحاذاة تمتلئ 0..1 على مداها وترتفع في آخر lift_s
    وتبقى مرتفعة؛ المُوضعة تمتلئ بثبات على مدى السطر ولا
    ترتفع أبدًا. يرفع ValueError إن لم تنجح الخطة بالفحص.
    """
    if not isinstance(plan, dict) \
            or plan.get("kind") != "lyric_align":
        raise ValueError("gates_story: not a lyric_align_plan dict")
    result = lyric_align_check(plan)
    if not result["ok"]:
        raise ValueError(
            "gates_story: lyric_align plan has %d error(s): %s"
            % (result["errors"], ", ".join(sorted(
                {f["code"] for f in result["findings"]
                 if f["severity"] == "error"}))))
    lines = plan.get("lines", [])
    if line_index < 0 or line_index >= len(lines):
        raise IndexError("gates_story: line_index out of range")
    rows = lines[line_index].get("words", [])
    t = float(t)
    span_start = min(r["start_s"] for r in rows)
    span_end = max(r["end_s"] for r in rows)
    lift_px = float(plan.get("lift_px", FILL_LIFT_PX))
    lift_s = float(plan.get("lift_s", FILL_LIFT_S))
    out = []
    for r in rows:
        word = str(r.get("word", ""))
        start, end = float(r["start_s"]), float(r["end_s"])
        if r.get("source") == "placed":
            fill = min(1.0, max(0.0, (t - span_start)
                                / (span_end - span_start))) \
                if span_end > span_start else 0.0
            out.append({"word": word, "fill": round(fill, 4),
                        "lift_px": 0.0, "state": "steady"})
            continue
        if t < start:
            fill, lift, state = 0.0, 0.0, "waiting"
        elif t < end:
            fill = (t - start) / (end - start) if end > start else 1.0
            lift = lift_px * min(1.0, max(
                0.0, (t - (end - lift_s)) / lift_s)) \
                if lift_s > 0 else 0.0
            state = "filling"
        else:
            fill, lift, state = 1.0, lift_px, "lifted"
        out.append({"word": word, "fill": round(fill, 4),
                    "lift_px": round(lift, 4), "state": state})
    return {"line": line_index, "t": t, "words": out}


def lyric_align_report(plan):
    result = lyric_align_check(plan)
    result["capability"] = "text.lyric_align"
    result["by_code"] = _by_code(result["findings"])
    lines = ["محاذاة الكلمات: %d كلمة، %d مُوضعة، %d خطأ، "
             "%d تحذير — %s"
             % (result["words"], result["placed"],
                result["errors"], result["warnings"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ============================================ 13) text.live_lyrics
# تمرير كلمات حي: خطوة لكل سطر بعد الأول (أول خطوة 1.6ث ثم
# كل 1.2ث افتراضيًا)، السطر النشط مثبّت عند y=540px في
# 1080x1920 والأسطر على بعد 150px، انزلاق 0.5ث، شفافية
# الخامل 35/22/12/7/4% على مسافات 1..5 وضبابية 1.6..6px،
# كلمات السطر تبهت 45%→100% بعد 0.34ث على 0.22ث، نبضة على
# شبكة الخطوات، وانفجار 18 قلبًا 36-66px عند 5.05ث. نص كل
# سطر يمر بفحصي rtl/tashkeel الفرعيين المدمجين.

SCROLL_STEP_S = 1.2
SCROLL_FIRST_STEP_S = 1.6
SCROLL_TRANSITION_S = 0.5
SCROLL_TRAVEL_PX = 150.0
SCROLL_ACTIVE_Y_PX = 540.0
SCROLL_INACTIVE_SCALE = 0.88
SCROLL_OPACITIES = (0.35, 0.22, 0.12, 0.07, 0.04)
SCROLL_BLUR_MIN_PX = 1.6
SCROLL_BLUR_MAX_PX = 6.0
WORD_FADE_DELAY_S = 0.34
WORD_FADE_S = 0.22
WORD_FADE_FROM = 0.45
HEART_COUNT = 18
HEART_MIN_PX = 36
HEART_MAX_PX = 66
HEART_T_S = 5.05
HEART_BURST_S = 1.2
LYRICS_ACCENT = "#ff5b79"


def _heart_size(i):
    frac = (i * 0.618033988749895) % 1.0
    return round(HEART_MIN_PX
                 + (HEART_MAX_PX - HEART_MIN_PX) * frac, 1)


def live_lyrics_plan(lines, step_times=None, frame_width=1080,
                     frame_height=1920):
    """خطة تمرير كلمات حية (سطرا على الأقل، كلمات كاملة)."""
    lines = [str(x) for x in lines or []]
    if len(lines) < 2:
        raise ValueError("gates_story: live-lyrics scroll needs "
                         "at least 2 lines")
    if step_times is None:
        step_times = [round(SCROLL_FIRST_STEP_S + i * SCROLL_STEP_S,
                            3) for i in range(len(lines) - 1)]
    steps = []
    for t in step_times:
        value = _num(t)
        if value is None:
            raise ValueError("gates_story: step times must be "
                             "numbers")
        steps.append(round(value, 3))
    if len(steps) != len(lines) - 1:
        raise ValueError("gates_story: %d step times for %d lines "
                         "— need one step per line after the first"
                         % (len(steps), len(lines)))
    if any(b <= a for a, b in zip(steps, steps[1:])):
        raise ValueError("gates_story: step times must be "
                         "strictly increasing")
    if _num(frame_width) is None or _num(frame_height) is None \
            or float(frame_width) <= 0 or float(frame_height) <= 0:
        raise ValueError("gates_story: frame size must be positive")
    sy = float(frame_height) / 1920.0
    return {"kind": "live_lyrics", "lines": lines,
            "step_times": steps,
            "duration_s": round(steps[-1] + SCROLL_STEP_S, 3),
            "frame_width": float(frame_width),
            "frame_height": float(frame_height), "scale": sy,
            "step_s": SCROLL_STEP_S,
            "transition_s": SCROLL_TRANSITION_S,
            "travel_px": SCROLL_TRAVEL_PX * sy,
            "active_y_px": SCROLL_ACTIVE_Y_PX * sy,
            "beat_times": list(steps),
            "beat_pulse_s": SCROLL_STEP_S,
            "hearts": {"count": HEART_COUNT, "at_s": HEART_T_S,
                       "burst_s": HEART_BURST_S,
                       "sizes_px": [_heart_size(i)
                                    for i in range(HEART_COUNT)],
                       "accent": LYRICS_ACCENT}}


def _scroll_opacity(dist):
    pts = [(0.0, 1.0)] + [(float(i + 1), op)
                          for i, op in enumerate(SCROLL_OPACITIES)]
    if dist <= 0.0:
        return 1.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if dist <= x1:
            return y0 + (y1 - y0) * (dist - x0) / (x1 - x0)
    return SCROLL_OPACITIES[-1]


def _scroll_blur(dist, scale):
    if dist <= 0.0:
        return 0.0
    d = min(dist, 5.0)
    return (SCROLL_BLUR_MIN_PX
            + (SCROLL_BLUR_MAX_PX - SCROLL_BLUR_MIN_PX)
            * (d - 1.0) / 4.0) * scale


def _ease_in_out_cubic(x):
    x = min(1.0, max(0.0, float(x)))
    if x < 0.5:
        return 4.0 * x * x * x
    return 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0


def _word_fade_factor(plan, line_index, t):
    step = 0.0 if line_index == 0 \
        else plan["step_times"][line_index - 1]
    start = step + WORD_FADE_DELAY_S
    if t < start:
        return WORD_FADE_FROM
    if t >= start + WORD_FADE_S:
        return 1.0
    return WORD_FADE_FROM + (1.0 - WORD_FADE_FROM) \
        * (t - start) / WORD_FADE_S


def live_lyrics_frame(plan, t):
    """حالة تصيير كل سطر في التمرير عند زمن t."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "live_lyrics":
        raise ValueError("gates_story: not a live_lyrics_plan dict")
    t = float(t)
    steps = plan["step_times"]
    active = sum(1 for s in steps if s <= t)
    pos = float(active)
    for k, s in enumerate(steps):
        if s <= t < s + SCROLL_TRANSITION_S:
            pos = k + _ease_in_out_cubic(
                (t - s) / SCROLL_TRANSITION_S)
            break
        if t < s:
            break
    beat_phase = round(((t - steps[0]) % SCROLL_STEP_S)
                       / SCROLL_STEP_S, 4)
    if beat_phase >= 1.0:
        beat_phase = 0.0
    hearts = plan.get("hearts") or {}
    at_s = float(hearts.get("at_s", HEART_T_S))
    burst_s = float(hearts.get("burst_s", HEART_BURST_S))
    hearts_visible = at_s <= t < at_s + burst_s
    sy = float(plan.get("scale", 1.0))
    active_y = float(plan.get("active_y_px",
                              SCROLL_ACTIVE_Y_PX * sy))
    travel = float(plan.get("travel_px", SCROLL_TRAVEL_PX * sy))
    rows = []
    for i, line in enumerate(plan["lines"]):
        dist = abs(i - pos)
        opacity = _scroll_opacity(dist)
        factor = _word_fade_factor(plan, i, t)
        rows.append({
            "index": i, "text": line,
            "y": active_y + (i - pos) * travel,
            "scale": 1.0 - (1.0 - SCROLL_INACTIVE_SCALE)
                     * min(1.0, dist),
            "opacity": round(opacity, 4),
            "blur_px": round(_scroll_blur(dist, sy), 2),
            "words": [{"word": w,
                       "opacity": round(opacity * factor, 4)}
                      for w in line.split()]})
    return {"t": t, "active_index": active,
            "beat_phase": beat_phase,
            "hearts_visible": hearts_visible,
            "hearts": list(hearts.get("sizes_px", []))
                      if hearts_visible else [],
            "rows": rows}


def live_lyrics_check(plan, frame_width=None, frame_height=None):
    """فحص خطة التمرير + فحصا rtl/tashkeel على كل سطر."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "live_lyrics":
        raise ValueError("gates_story: not a live_lyrics_plan dict")
    findings = []

    def add(code, message, hint, line=0):
        findings.append(_finding(code, "error", message, hint,
                                 line=line))

    lines = [str(x) for x in plan.get("lines", [])]
    steps = [float(t) for t in plan.get("step_times", [])]
    for i, line in enumerate(lines):
        findings.extend(_line_subchecks(line, None, i))
    if len(lines) < 2:
        add("live-lyrics-too-few-lines",
            "تمرير الكلمات يحتاج سطرين على الأقل",
            "أضف سطرًا ثانيًا على الأقل")
        errors, warnings = _counts(findings)
        return {"ok": False, "errors": errors,
                "warnings": warnings, "findings": findings,
                "lines": len(lines), "steps": len(steps)}
    if len(steps) != len(lines) - 1:
        add("live-lyrics-step-count",
            "%d أزمنة خطوة لـ%d سطر — خطوة لكل سطر بعد الأول"
            % (len(steps), len(lines)),
            "طابِق عدد الخطوات مع الأسطر ناقص واحد")
        errors, warnings = _counts(findings)
        return {"ok": False, "errors": errors,
                "warnings": warnings, "findings": findings,
                "lines": len(lines), "steps": len(steps)}
    if any(b <= a for a, b in zip(steps, steps[1:])):
        add("live-lyrics-steps-not-increasing",
            "أزمنة الخطوات ليست متزايدة بصرامة",
            "رتّب الخطوات متزايدة")
        errors, warnings = _counts(findings)
        return {"ok": False, "errors": errors,
                "warnings": warnings, "findings": findings,
                "lines": len(lines), "steps": len(steps)}
    height = float(frame_height) if frame_height is not None \
        else float(plan.get("frame_height", 1920))
    sy = height / 1920.0
    active_y = SCROLL_ACTIVE_Y_PX * sy
    for a, b in zip(steps, steps[1:]):
        if b - a < SCROLL_TRANSITION_S - 1e-9:
            add("live-lyrics-steps-overlap",
                "خطوتا %.2f و%.2f ث بينهما %.2f ث دون انتقال "
                "%.1f ث — الانزلاقات تتداخل"
                % (a, b, b - a, SCROLL_TRANSITION_S),
                "باعد الخطوات %.1f ث على الأقل"
                % SCROLL_TRANSITION_S)
    for k, s in enumerate(steps):
        nxt = steps[k + 1] if k + 1 < len(steps) \
            else s + SCROLL_STEP_S
        fade_end = s + WORD_FADE_DELAY_S + WORD_FADE_S
        if fade_end > nxt + 1e-9:
            add("live-lyrics-fade-overruns",
                "بهت كلمات خطوة %.2f ث ينتهي عند %.2f ث بعد "
                "الخطوة التالية %.2f ث" % (s, fade_end, nxt),
                "باعد الخطوات لينتهي البهت قبل التالية", line=k + 1)
        settled = live_lyrics_frame(plan, s + SCROLL_TRANSITION_S)
        row = settled["rows"][k + 1]
        if abs(row["y"] - active_y) > 0.5:
            add("live-lyrics-active-y",
                "بعد خطوة %.2f ث السطر النشط عند y=%.1fpx لا "
                "y=%.0fpx" % (s, row["y"], active_y),
                "ثبّت النشط عند y النشط", line=k + 1)
        if abs(row["opacity"] - 1.0) > 1e-9:
            add("live-lyrics-active-opacity",
                "بعد خطوة %.2f ث شفافية النشط %.4f لا 1.0"
                % (s, row["opacity"]),
                "النشط بكامل الشفافية بعد الاستقرار", line=k + 1)
    settled = live_lyrics_frame(plan, steps[0] + SCROLL_TRANSITION_S)
    rows, act = settled["rows"], settled["active_index"]
    for side in (range(act - 1, -1, -1),
                 range(act + 1, len(rows))):
        prev_op, prev_blur = 1.0, 0.0
        for j in side:
            if rows[j]["opacity"] > prev_op + 1e-9:
                add("live-lyrics-opacity-rises",
                    "شفافية الخامل ترتفع مع المسافة (سطر %d)"
                    % j, "الشفافية تهبط مع المسافة", line=j)
                break
            prev_op = rows[j]["opacity"]
        for j in side:
            if rows[j]["blur_px"] < prev_blur - 1e-9:
                add("live-lyrics-blur-falls",
                    "ضبابية الخامل تهبط مع المسافة",
                    "الضبابية ترتفع مع المسافة", line=j)
                break
            prev_blur = rows[j]["blur_px"]
    hearts = plan.get("hearts", {})
    if hearts.get("count", 0) != HEART_COUNT:
        add("live-lyrics-heart-count",
            "انفجار القلوب %s قلبًا، يلزم %d"
            % (hearts.get("count"), HEART_COUNT),
            "18 قلبًا في الانفجار")
    for size in hearts.get("sizes_px", []):
        if not (HEART_MIN_PX <= size <= HEART_MAX_PX):
            add("live-lyrics-heart-size",
                "حجم قلب %spx خارج 36-66px" % size,
                "أحجام القلوب 36-66px")
            break
    duration = float(plan.get("duration_s", 0.0))
    if duration < steps[-1] + SCROLL_STEP_S - 1e-9:
        add("live-lyrics-short-hold",
            "الخطة تنتهي عند %.2f ث قبل نبضة السطر الأخير "
            "الكاملة (%.2f ث)" % (duration, steps[-1] + SCROLL_STEP_S),
            "امسك السطر الأخير نبضة كاملة")
    for i, line in enumerate(lines):
        if len(line) > MAX_CHARS_PER_LINE:
            add("live-lyrics-line-too-long",
                "السطر %d طوله %d حرفًا فوق حد %d"
                % (i, len(line), MAX_CHARS_PER_LINE),
                "قصّر السطر أو قسّمه", line=i)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "lines": len(lines), "steps": len(steps),
            "duration_s": duration}


def live_lyrics_report(plan, t=None):
    result = live_lyrics_check(plan)
    result["capability"] = "text.live_lyrics"
    result["by_code"] = _by_code(result["findings"])
    result["plan"] = {k: plan[k] for k in
                      ("lines", "step_times", "duration_s",
                       "active_y_px", "travel_px", "hearts")}
    if t is not None:
        result["frame"] = live_lyrics_frame(plan, t)
    lines = ["الكلمات الحية: %d سطر، %d خطوة، مدة %.2f ث، "
             "%d خطأ، %d تحذير — %s"
             % (result["lines"], result["steps"],
                result["duration_s"], result["errors"],
                result["warnings"],
                "يُسلَّم" if result["ok"] else "محظور")]
    result["text"] = "\n".join(lines + _text_lines(result["findings"]))
    return result


# ---------------------------------------------------------- ربط السجل

def _need(payload, key, cap):
    if not isinstance(payload, dict) or key not in payload:
        raise ValueError("gates_story: %s needs {%r: ...}"
                         % (cap, key))
    return payload[key]


def _h_project_bible(payload):
    return project_bible_report(
        project_bible_plan(_need(payload, "project",
                                 "direct.project_bible")))


def _h_checkin(payload):
    _need(payload, "beats", "direct.checkin")
    return checkin_report(checkin_plan(
        payload["beats"], payload.get("approved_facts", ()),
        payload.get("look_frames", ()),
        payload.get("keyframes", ()), payload.get("decisions")))


def _h_studio_review(payload):
    _need(payload, "duration_s", "direct.studio_review")
    return studio_review_report(studio_review_plan(
        payload["duration_s"], payload.get("notes", ()),
        payload.get("checklist"), payload.get("checklist_notes"),
        payload.get("fresh_scores"), payload.get("fresh_notes"),
        payload.get("frozen_spans", ()), payload.get("flashes", ()),
        payload.get("subtitles", ()),
        payload.get("colour_tags", ()), payload.get("palette", ()),
        payload.get("loudness_lufs"), payload.get("true_peak_db")))


def _h_critic(payload):
    return critic_report(critic_plan(
        _need(payload, "scores", "direct.critic"),
        payload.get("evidence"), payload.get("round_no", 1)))


def _h_explainer(payload):
    return explainer_rubric_report(explainer_rubric_plan(
        _need(payload, "scores", "direct.explainer_rubric"),
        payload.get("notes"), payload.get("loudness_lufs"),
        payload.get("true_peak_db")))


def _h_oracle(payload):
    return render_oracle_report(render_oracle_plan(
        _need(payload, "measurements", "render.oracle"),
        payload.get("frame", "")))


def _h_six_beat(payload):
    _need(payload, "beats", "direct.six_beat")
    _need(payload, "duration", "direct.six_beat")
    return six_beat_report(six_beat_plan(payload["beats"],
                                         payload["duration"]))


def _h_project_truth(payload):
    return project_truth_report(project_truth_plan(
        _need(payload, "project", "direct.project_truth")))


def _h_style(payload):
    return style_crosswalk_report(style_crosswalk_plan(
        _need(payload, "styles", "look.style_crosswalk"),
        payload.get("primary"), payload.get("recipes")))


def _h_camera(payload):
    return camera_moves_report(camera_moves_plan(
        _need(payload, "shots", "direct.camera_moves")))


def _h_lyric_story(payload):
    return lyric_story_report(lyric_story_plan(
        _need(payload, "story", "text.lyric_story"),
        payload.get("final_render")))


def _h_lyric_align(payload):
    plan = lyric_align_plan(
        _need(payload, "lines", "text.lyric_align"),
        payload.get("lift_px", FILL_LIFT_PX),
        payload.get("lift_s", FILL_LIFT_S))
    result = lyric_align_report(plan)
    if payload.get("frame_line") is not None:
        result["frame"] = lyric_fill_frame(
            plan, int(payload["frame_line"]),
            float(payload.get("frame_t", 0.0)))
    return result


def _h_live_lyrics(payload):
    plan = live_lyrics_plan(
        _need(payload, "lines", "text.live_lyrics"),
        payload.get("step_times"),
        payload.get("frame_width", 1080),
        payload.get("frame_height", 1920))
    return live_lyrics_report(plan, payload.get("t"))


HANDLERS = {
    "direct.project_bible": _h_project_bible,
    "direct.checkin": _h_checkin,
    "direct.studio_review": _h_studio_review,
    "direct.critic": _h_critic,
    "direct.explainer_rubric": _h_explainer,
    "render.oracle": _h_oracle,
    "direct.six_beat": _h_six_beat,
    "direct.project_truth": _h_project_truth,
    "look.style_crosswalk": _h_style,
    "direct.camera_moves": _h_camera,
    "text.lyric_story": _h_lyric_story,
    "text.lyric_align": _h_lyric_align,
    "text.live_lyrics": _h_live_lyrics,
}
INFO = {
    "direct.project_bible": (
        "بوابة دليل المشروع: تسع مراحل وموافقات منفصلة ومراسٍ "
        "ونقطة حفظ قابلة للنسخ", "project"),
    "direct.checkin": (
        "تسجيل الوصول الثلاثي: قصة ثم مظهر ثم ستوري بورد "
        "بالترتيب قبل التحريك",
        "beats, approved_facts?, look_frames?, keyframes?, "
        "decisions?"),
    "direct.studio_review": (
        "مراجعة الاستوديو: ورقة اتصال 20 وسياق جديد 8 وفحص "
        "آلي وحكم ship/fix/re-render",
        "duration_s, notes?, checklist, checklist_notes?, "
        "fresh_scores, fresh_notes?, frozen_spans?, flashes?, "
        "subtitles?, colour_tags?, palette?, loudness_lufs?, "
        "true_peak_db?"),
    "direct.critic": (
        "ناقد مستقل: 8 معايير، التسليم عند ≥8/10 وأسوأ 3 "
        "تُصلَح", "scores, evidence?, round_no?"),
    "direct.explainer_rubric": (
        "سلّم شرح 9 أبعاد 0..5: دون 2 لا يُسلَّم ومكس "
        "-16..-14 LUFS",
        "scores, notes?, loudness_lufs?, true_peak_db?"),
    "render.oracle": (
        "وحي التصيير: 9 ثوابت على الإطار وسطر قياس مضغوط",
        "measurements, frame?"),
    "direct.six_beat": (
        "قالب قصة ست ضربات: تلامس متسلسل وتداخل نتيجة/أثر",
        "beats, duration"),
    "direct.project_truth": (
        "مصدر حقيقة المشروع: بيان ولقطات ذرّية بهاش وتعديلات "
        "وكيل قابلة للتراجع", "project"),
    "look.style_crosswalk": (
        "جدول عبور 39 أسلوبًا بحالاتها؛ الجديد بوصفة والرئيسي "
        "واحد معلن", "styles, primary?, recipes?"),
    "direct.camera_moves": (
        "17 حركة كاميرا + 10 انتقالات بمعاملاتها وحالات "
        "تصييرها وتعارضاتها", "shots"),
    "text.lyric_story": (
        "عقد قصة كلمات وبوابة مظهر: 15 إعدادًا و6 ثابتات "
        "ومعاينة 8 ثوانٍ", "story, final_render?"),
    "text.lyric_align": (
        "محاذاة كلمات بصدق المُوضَع وامتلاء وارتفاع، مع فحصي "
        "rtl/tashkeel الفرعيين",
        "lines, lift_px?, lift_s?, frame_line?, frame_t?"),
    "text.live_lyrics": (
        "تمرير كلمات حي مثبّت النشط مع شفافية وضبابية وقلوب، "
        "مع فحصي rtl/tashkeel الفرعيين",
        "lines, step_times?, frame_width?, frame_height?, t?"),
}
