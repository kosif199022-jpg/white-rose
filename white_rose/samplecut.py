"""
بوابة عقد التحرير بالعيّنة أولًا (film.samplecut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``samplecut`` في القلم الحي: مصدر لقطات محلي
فقط مبصوم وغير مرفوع، ومولّدات صورة/صوت/فيديو خارجية
تحجب ما لم تعلن الإعدادات تصريحًا صريحًا، وكل إعداد
تحرير مقترح ومؤكد قبل التصيير (نسبة
9:16/16:9/1:1/4:5 وأسلوب تعليق وهدف جهارة) وبصمة
الإعدادات المعلنة تُعاد حسابها من المؤكدة فتغيير
إعداد بعد التأكيد يحجب، ومقاطع تبلط القطعة محاذاة
للإطارات مصنفة speech/motion/broll بسبب قطعها
(pause/breath/mistake/false_start/none) مفحوصًا ضد
الموجة ومقطع بلا وسم يحذّر، وعيّنة 8–15 ثانية (أو
القطعة كلها إن أقصر) تُصيَّر من بصمة الإعدادات
المؤكدة ومعتمدة ومعتمدة قبل التصيير الكامل فعيّنة
غير معتمدة أو متأخرة أو مخالفة البصمة تحجب التصدير،
وتعليقات داخل مقطعها المسمى بقطع محدودة تغطي نصف
القطعة على الأقل وكل تعليق موثّق بـOCR: قراءة OCR
تطابق نص التعليق بثقة 0.9 على الأقل، ومشاهد حركة
داخل مقطعها بقالب معلن ورخصة معلنة لكل أصل
نموذج/خط/وسائط مضمّن ورخصة غير معلنة تحجب، وصوت مقاس
ضمن 1 LUFS من الهدف وقمة حقيقية ‎-1 dBTP على الأكثر،
وتصدير MP4 مبصوم بنسبة مؤكدة بمقاسها وإطارات تحقق
تساوي المدة × المعدل وبصمة مطابقة وقائمة تحقق
مكتملة، ومجسّات {t_s, expect_segment} تتحقق ضد
الحالة المحسوبة وحالة أي زمن حتمية ومُجزّأة. نموذج
soumatheusgomes/editonny مدروس منها (MIT لكود الطرف
الأول موثقة ببحث ويب 2026-12-12 كما دوّنها القلم؛
مهارة وكيل محلية: فحص اللقطات واقتراح كل إعداد
وانتظار التأكيد وقطع
الوقفات/الأنفاس/الأخطاء/البدايات الخاطئة ضد الموجة
وتعليقات مفحوصة بـOCR محلي وضبط صوت وإعادة تأطير
ومراجعة عيّنة 8–15 ثانية قبل تصدير MP4 المفحوص،
ومولّدات خارجية بتصريح صريح فقط،
والنماذج/الخطوط/الوسائط المضمّنة تحتفظ برخصها؛ عقد
فقط، المضيف ووكيله ومفرّغه وOCR ومُصيِّره خارجًا) —
لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف أو وكيله
أو OCRه شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛ بحث
samplecut وeditonny في white_rose لم يجد شيئًا):
``film.soundcut`` قطعات مرساة بالصوت،
و``film.txedit`` تحرير نصي، و``film.talkhead`` رأس
متكلم؛ لا شيء قبلها ربط بصمة إعدادات مؤكدة بعيّنة
8–15 ثانية معتمدة تُصيَّر قبل التصدير الكامل مع
تعليقات موثّقة بـOCR ورخص وسائط لكل مشهد في بوابة
واحدة.

- :func:`samplecut_settings_hash` بصمة الإعدادات
المؤكدة. - :func:`samplecut_compile` تجميع العقد. -
:func:`samplecut_at` حالة القطعة عند زمن. -
:func:`samplecut_png_bytes` ورقة مقاطع PNG. -
:func:`samplecut_svg_text` أشرطة مقاطع SVG. -
:func:`samplecut_chapters_text` فصول المقاطع. -
:func:`samplecut_manifest_text` بيان العيّنة. -
:func:`samplecut_export_json_text` تصدير JSON. -
:func:`samplecut_export_csv_text` تصدير CSV. -
البوابة
``samplecut_plan/check/report/text/coverage`` تحكم
على الحزمة {board, licence, title, source, segments,
settings, sample, captions, scenes, audio, exports,
verification, probes, duration_s, fps, rendered,
status, accepted} بثماني ضمانات. الإعفاءات بكود دقيق
+ سبب. الفحص مربوط بمصنع ``gate_check_fn`` المشترك
(تدقيق القلم 198).

حد صريح: مضيف soumatheusgomes/editonny (MIT كما
دوّنها القلم، عقد فقط) ووكيله ومفرّغه وOCRه
ومُصيِّره يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم
هنا محليًا.
"""

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.samplecut"

SAMPLECUT_GUARANTEES = (
    ("declared", "title and contract-only licence are declared; a claimed non-contract licence blocks"),
    ("source", "the footage source is local-only and hashed, uploaded false; external image/voice/video generators block unless settings declare explicit authorisation"),
    ("settings", "every edit setting is proposed and confirmed before rendering: aspect 9:16/16:9/1:1/4:5, caption style, audio loudness target; the declared settings sha256 recomputes from the confirmed settings, so changing a setting after confirmation blocks"),
    ("segments", "segments tile the piece frame-aligned, each kinded speech/motion/broll with its cut reason (pause/breath/mistake/false_start/none) checked against the waveform; an unlabelled segment warns"),
    ("sample", "an 8-15 second sample (or the whole piece when shorter) is rendered from the confirmed settings hash, approved, and approved before the full render; an unapproved, late or settings-mismatched sample blocks the export"),
    ("captions", "captions sit inside their named segment, bounded chunks cover at least half the piece, and each caption is OCR-verified: the OCR read-back matches the caption text at confidence at least 0.9"),
    ("scenes", "motion scenes sit inside their named segment with a declared template and a declared licence for every bundled model/font/media asset; an undeclared licence blocks"),
    ("ship", "audio measured within 1 LUFS of target with true peak at most -1 dBTP; hashed mp4 export at the confirmed aspect sized to the ratio, verification frames equal duration times fps with matching hash and a completed checklist; probes {t_s, expect_segment} verify state, samplecut_at deterministic and hashed, out-of-range refused; report, sheet, SVG, manifest and export JSON/CSV compiled deterministically and hashed"),
)
SAMPLECUT_STATUSES = ("completed", "failed")
SAMPLECUT_MAX_ITEMS = 65536
SAMPLECUT_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9),
                     "1:1": (1, 1), "4:5": (4, 5)}
SAMPLECUT_SEGMENT_KINDS = ("speech", "motion", "broll")
SAMPLECUT_CUT_REASONS = ("pause", "breath", "mistake",
                         "false_start", "none")
SAMPLECUT_SETTINGS_KEYS = ("aspect", "caption_style",
                           "target_lufs", "cut_pauses",
                           "external_generators_authorized")


def _samplecut_num(value, what):
    return _gate_num_finite_named(
        value, "samplecut " + what)


def _samplecut_sha(value):
    import re as _re
    return bool(_re.fullmatch(r"[0-9a-f]{64}", str(value or "")))


def samplecut_settings_hash(settings):
    """Canonical sha256 of the confirmed settings core."""
    import hashlib as _hashlib
    import json as _json
    core = {k: settings.get(k) for k in SAMPLECUT_SETTINGS_KEYS}
    return _hashlib.sha256(_json.dumps(
        core, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _samplecut_state(req, t_s):
    import hashlib as _hashlib
    import json as _json
    segment = next((r for r in req["segments"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    caption = next((r["text"] for r in req["captions"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    sample = req["sample"] or {}
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "segment": segment["id"] if segment else None,
             "kind": segment["kind"] if segment else None,
             "caption": caption,
             "in_sample": bool(sample) and
             sample.get("start_s", 0) <= t_s
             < sample.get("end_s", 0)}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return state


def samplecut_compile(title, source, segments, settings, sample,
                      captions=None, scenes=None, audio=None,
                      exports=None, verification=None, probes=None,
                      duration_s=None, fps=24):
    """Compile a sample-first talking-head edit contract: local
    hashed footage, settings confirmed and hash-bound, waveform-
    checked cuts, an approved 8-15s sample before the full
    render, OCR-verified captions, licence-declared motion
    scenes, loudness-checked audio, a hashed mp4 at the
    confirmed aspect, verification and probes. Raises ValueError
    on malformed shapes; semantic violations land in ``stats``."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("samplecut title required")
    fps = _samplecut_num(fps, "fps")
    if fps <= 0:
        raise ValueError("samplecut fps must be positive")
    for name, value in (("segments", segments),
                        ("captions", captions),
                        ("scenes", scenes), ("exports", exports),
                        ("probes", probes)):
        if value is not None and not isinstance(value, list):
            raise ValueError("samplecut %s must be a list" % name)
        if isinstance(value, list) and len(value) > SAMPLECUT_MAX_ITEMS:
            raise ValueError("samplecut %s too large" % name)
    bad_source = []
    source_row = None
    if not isinstance(source, dict) \
            or not str(source.get("id") or "").strip() \
            or not _samplecut_sha(source.get("sha256")) \
            or source.get("local_only") is not True \
            or source.get("uploaded") is not False:
        bad_source.append(str(source.get("id") or "source")
                          if isinstance(source, dict) else "source")
    if isinstance(source, dict):
        source_row = {"id": str(source.get("id") or ""),
                      "sha256": source.get("sha256"),
                      "local_only": source.get("local_only") is True,
                      "uploaded": source.get("uploaded") is True}
    bad_settings, unconfirmed, settings_hash_mismatch = [], [], []
    settings_row = None
    target_lufs = None
    if not isinstance(settings, dict):
        bad_settings.append("settings")
    else:
        try:
            target_lufs = _samplecut_num(settings.get("target_lufs"),
                                         "target_lufs")
        except Exception:
            target_lufs = None
        if settings.get("aspect") not in SAMPLECUT_ASPECTS \
                or not str(settings.get("caption_style")
                           or "").strip() \
                or target_lufs is None \
                or not -23.0 <= target_lufs <= -12.0 \
                or not isinstance(settings.get("cut_pauses"), bool) \
                or not isinstance(
                    settings.get("external_generators_authorized"),
                    bool):
            bad_settings.append("settings")
        if settings.get("confirmed") is not True:
            unconfirmed.append("settings")
        if settings.get("sha256") != samplecut_settings_hash(settings):
            settings_hash_mismatch.append("settings")
        settings_row = {k: settings.get(k)
                        for k in SAMPLECUT_SETTINGS_KEYS}
        settings_row["confirmed"] = settings.get("confirmed") is True
        settings_row["sha256"] = settings.get("sha256")
    external_authorized = isinstance(settings, dict) and \
        settings.get("external_generators_authorized") is True
    segment_rows, bad_segments, duplicate_segments = [], [], []
    unlabelled, unaligned, unchecked_cuts = [], [], []
    unauthorized_external = []
    seen = set()
    for row in segments or []:
        try:
            start = _samplecut_num(row.get("start_s"),
                                   "segment start_s")
            end = _samplecut_num(row.get("end_s"), "segment end_s")
        except Exception:
            bad_segments.append(str(row.get("id"))
                                if isinstance(row, dict)
                                else repr(row)); continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or end <= start or start < 0 \
                or row.get("kind") not in SAMPLECUT_SEGMENT_KINDS \
                or row.get("cut_reason") not in SAMPLECUT_CUT_REASONS:
            bad_segments.append(str(row.get("id"))
                                if isinstance(row, dict)
                                else repr(row)); continue
        if row["id"] in seen:
            duplicate_segments.append(row["id"]); continue
        seen.add(row["id"])
        if abs(start * fps - round(start * fps)) > 1e-6 \
                or abs(end * fps - round(end * fps)) > 1e-6:
            unaligned.append(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        if row.get("waveform_checked") is not True:
            unchecked_cuts.append(row["id"])
        if row.get("external_generator") is True \
                and not external_authorized:
            unauthorized_external.append(row["id"])
        segment_rows.append({
            "id": row["id"], "start_s": start, "end_s": end,
            "kind": row["kind"], "cut_reason": row["cut_reason"],
            "label": str(row.get("label") or ""),
            "waveform_checked":
                row.get("waveform_checked") is True,
            "external_generator":
                row.get("external_generator") is True})
    segment_rows.sort(key=lambda r: r["start_s"])
    duration = max([r["end_s"] for r in segment_rows], default=0.0)
    if duration <= 0:
        raise ValueError("samplecut duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(
            _samplecut_num(duration_s, "duration_s")
            - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = []
    cursor_s = 0.0
    for r in segment_rows:
        if abs(r["start_s"] - cursor_s) > 1e-6:
            tiling.append(r["id"])
        cursor_s = r["end_s"]
    frames = int(round(duration * fps))
    bad_sample, unapproved_sample, late_sample = [], [], []
    sample_settings_mismatch = []
    sample_row = None
    if not isinstance(sample, dict):
        bad_sample.append("sample")
    else:
        try:
            s_start = _samplecut_num(sample.get("start_s"),
                                     "sample start_s")
            s_end = _samplecut_num(sample.get("end_s"),
                                   "sample end_s")
        except Exception:
            s_start = s_end = None
        want_min = min(duration, 8.0)
        if s_start is None or s_end is None or s_start < 0 \
                or s_end > duration or s_end <= s_start \
                or s_end - s_start < want_min - 1e-6 \
                or s_end - s_start > 15.0 + 1e-6 \
                or not _samplecut_sha(sample.get("sha256")):
            bad_sample.append("sample")
        if sample.get("approved") is not True:
            unapproved_sample.append("sample")
        if sample.get("approved_before_full_render") is not True:
            late_sample.append("sample")
        if isinstance(settings, dict) \
                and sample.get("settings_sha256") \
                != settings.get("sha256"):
            sample_settings_mismatch.append("sample")
        sample_row = {"start_s": s_start, "end_s": s_end,
                      "sha256": sample.get("sha256"),
                      "settings_sha256":
                          sample.get("settings_sha256"),
                      "approved": sample.get("approved") is True,
                      "approved_before_full_render":
                          sample.get("approved_before_full_render")
                          is True}
    by_id = {r["id"]: r for r in segment_rows}
    caption_rows, big_chunks, fast_captions = [], [], []
    caption_outside, ocr_mismatch = [], []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            caption_outside.append(repr(row)); continue
        try:
            start = _samplecut_num(row.get("start_s"),
                                   "caption start_s")
            end = _samplecut_num(row.get("end_s"), "caption end_s")
            confidence = _samplecut_num(row.get("ocr_confidence"),
                                        "ocr_confidence")
        except Exception:
            caption_outside.append(str(row.get("text"))); continue
        text = str(row.get("text") or "")
        segment = by_id.get(row.get("segment"))
        if end <= start or start < 0 or end > duration \
                or not text.strip() or segment is None \
                or start < segment["start_s"] - 1e-9 \
                or end > segment["end_s"] + 1e-9:
            caption_outside.append(text[:24]); continue
        ocr_text = " ".join(str(row.get("ocr_text") or "").split())
        if ocr_text != " ".join(text.split()) or confidence < 0.9:
            ocr_mismatch.append(text[:24])
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start, "end_s": end,
                             "text": text,
                             "segment": segment["id"],
                             "ocr_text": ocr_text,
                             "ocr_confidence": confidence})
    coverage = min(covered / duration, 1.0) if duration else 0.0
    scene_rows, bad_scenes, unlicensed_scenes = [], [], []
    for row in scenes or []:
        if not isinstance(row, dict):
            bad_scenes.append(repr(row)); continue
        try:
            start = _samplecut_num(row.get("start_s"),
                                   "scene start_s")
            end = _samplecut_num(row.get("end_s"), "scene end_s")
        except Exception:
            bad_scenes.append(str(row.get("id"))); continue
        segment = by_id.get(row.get("segment"))
        if not str(row.get("id") or "").strip() \
                or not str(row.get("template") or "").strip() \
                or end <= start or segment is None \
                or start < segment["start_s"] - 1e-9 \
                or end > segment["end_s"] + 1e-9:
            bad_scenes.append(str(row.get("id"))); continue
        licences = row.get("asset_licences")
        if not isinstance(licences, list) or not licences \
                or any(not str(x or "").strip() for x in licences):
            unlicensed_scenes.append(row["id"])
        if row.get("external_generator") is True \
                and not external_authorized:
            unauthorized_external.append(row["id"])
        scene_rows.append({"id": row["id"], "start_s": start,
                           "end_s": end,
                           "segment": segment["id"],
                           "template": str(row["template"]),
                           "asset_licences": licences
                           if isinstance(licences, list) else [],
                           "external_generator":
                               row.get("external_generator") is True})
    bad_audio = []
    audio_row = None
    if not isinstance(audio, dict):
        bad_audio.append("audio")
    else:
        try:
            measured = _samplecut_num(audio.get("measured_lufs"),
                                      "measured_lufs")
            peak = _samplecut_num(audio.get("true_peak_dbtp"),
                                  "true_peak_dbtp")
        except Exception:
            measured = peak = None
        if measured is None or peak is None \
                or target_lufs is None \
                or abs(measured - target_lufs) > 1.0 or peak > -1.0:
            bad_audio.append("audio")
        audio_row = {"measured_lufs": measured,
                     "true_peak_dbtp": peak}
    export_rows, bad_exports, aspect_mismatch = [], [], []
    for row in exports or []:
        aspect = row.get("aspect") if isinstance(row, dict) else None
        width = row.get("width") if isinstance(row, dict) else None
        height = row.get("height") if isinstance(row, dict) else None
        ratio_ok = aspect in SAMPLECUT_ASPECTS \
            and isinstance(width, int) \
            and not isinstance(width, bool) \
            and isinstance(height, int) \
            and not isinstance(height, bool) \
            and width > 0 and height > 0 \
            and abs(width * SAMPLECUT_ASPECTS[aspect][1]
                    - height * SAMPLECUT_ASPECTS[aspect][0]) \
            <= max(SAMPLECUT_ASPECTS[aspect])
        if not isinstance(row, dict) or row.get("kind") != "mp4" \
                or not _samplecut_sha(row.get("sha256")) \
                or not ratio_ok:
            bad_exports.append(str(row.get("kind"))
                               if isinstance(row, dict)
                               else repr(row)); continue
        if isinstance(settings, dict) \
                and aspect != settings.get("aspect"):
            aspect_mismatch.append(aspect)
        export_rows.append({"kind": "mp4",
                            "sha256": row["sha256"],
                            "aspect": aspect, "width": width,
                            "height": height})
    mp4 = export_rows[0] if export_rows else None
    bad_verification = []
    checklist = verification.get("checklist") \
        if isinstance(verification, dict) else None
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames or mp4 is None \
            or verification.get("sha256") != mp4["sha256"] \
            or not isinstance(checklist, dict) \
            or any(checklist.get(k) is not True for k in
                   ("captions_checked", "audio_checked",
                    "aspect_checked", "sample_approved")):
        bad_verification.append("verification")
    probe_rows, probe_unknown, probe_mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row)); continue
        try:
            t_s = _samplecut_num(row.get("t_s"), "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s"))); continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s)); continue
        state = _samplecut_state(
            {"segments": segment_rows, "captions": caption_rows,
             "sample": sample_row, "fps": fps}, t_s)
        passed = (row.get("expect_segment") is None
                  or row["expect_segment"] == state["segment"])
        if not passed:
            probe_mismatches.append([t_s,
                                     row.get("expect_segment"),
                                     state["segment"]])
        probe_rows.append({"t_s": t_s,
                           "expect_segment":
                               row.get("expect_segment"),
                           "segment": state["segment"],
                           "in_sample": state["in_sample"],
                           "passed": passed})
    stats = {"segments": len(segment_rows),
             "segment_kinds": sorted({r["kind"]
                                      for r in segment_rows}),
             "cut_reasons": sorted({r["cut_reason"]
                                    for r in segment_rows}),
             "scenes": len(scene_rows),
             "aspect": mp4["aspect"] if mp4 else None,
             "sample_s": (sample_row["end_s"]
                          - sample_row["start_s"])
             if sample_row and sample_row["start_s"] is not None
             and sample_row["end_s"] is not None else None,
             "caption_coverage": coverage,
             "caption_chunks": len(caption_rows),
             "duration_s": duration,
             "bad_source": bad_source,
             "bad_settings": bad_settings,
             "unconfirmed_settings": unconfirmed,
             "settings_hash_mismatch": settings_hash_mismatch,
             "bad_segments": bad_segments,
             "duplicate_segments": duplicate_segments,
             "unaligned": unaligned, "tiling": tiling,
             "bad_duration": bad_duration,
             "unchecked_cuts": unchecked_cuts,
             "unauthorized_external": unauthorized_external,
             "bad_sample": bad_sample,
             "unapproved_sample": unapproved_sample,
             "late_sample": late_sample,
             "sample_settings_mismatch": sample_settings_mismatch,
             "big_chunks": big_chunks,
             "fast_captions": fast_captions,
             "caption_outside": caption_outside,
             "ocr_mismatch": ocr_mismatch,
             "bad_scenes": bad_scenes,
             "unlicensed_scenes": unlicensed_scenes,
             "bad_audio": bad_audio,
             "bad_exports": bad_exports,
             "aspect_mismatch": aspect_mismatch,
             "missing_mp4": mp4 is None,
             "bad_verification": bad_verification,
             "probe_unknown": probe_unknown,
             "probe_mismatches": probe_mismatches,
             "unlabelled": unlabelled}
    stats["ship_ready"] = not any((
        bad_source, bad_settings, unconfirmed,
        settings_hash_mismatch, bad_segments, duplicate_segments,
        unaligned, tiling, bad_duration, unchecked_cuts,
        unauthorized_external, bad_sample, unapproved_sample,
        late_sample, sample_settings_mismatch, big_chunks,
        caption_outside, ocr_mismatch, bad_scenes,
        unlicensed_scenes, bad_audio, bad_exports,
        aspect_mismatch, stats["missing_mp4"], bad_verification,
        probe_unknown, probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(), "source": source_row,
           "segments": segment_rows, "settings": settings_row,
           "sample": sample_row, "captions": caption_rows,
           "scenes": scene_rows, "audio": audio_row,
           "exports": export_rows,
           "verification": verification
           if isinstance(verification, dict) else None,
           "probes": probe_rows, "duration_s": duration,
           "fps": fps, "frames": frames, "stats": stats}
    req["sha256"] = _hashlib.sha256(_json.dumps(
        req, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return req


def samplecut_at(title, source, segments, settings, sample, t_s,
                 **kwargs):
    """State at ``t_s``; out-of-range refused."""
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    t_s = _samplecut_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError("samplecut t_s %r outside the piece"
                         % (t_s,))
    return _samplecut_state(req, t_s)


def samplecut_png_bytes(title, source, segments, settings, sample,
                        **kwargs):
    """Segment/sample/caption sheet as PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "samplecut %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106), (120, 160, 230),
               (220, 120, 140)]
    smp = req["sample"] or {}
    rows = (("segments", [(r["start_s"], r["end_s"], r["id"])
                          for r in req["segments"]], 50),
            ("sample", [(smp.get("start_s") or 0,
                         smp.get("end_s") or 0, "sample")], 100),
            ("captions", [(r["start_s"], r["end_s"], r["text"])
                          for r in req["captions"]], 150))
    for label, items, y in rows:
        draw.text((30, y + 5), label, fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26], fill=(52, 56, 72))
        for i, (start, end, name) in enumerate(items):
            x0 = 150 + 610 * start / total
            x1 = 150 + 610 * end / total
            draw.rectangle([x0, y + 3, max(x1, x0 + 2), y + 23],
                           fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6), str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 210), "segments %d scenes %d sample %ss"
              % (st["segments"], st["scenes"], st["sample_s"]),
              fill=(180, 240, 200))
    draw.text((30, 240), "aspect %s frames %d captions %.0f%%"
              % (st["aspect"], req["frames"],
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def samplecut_svg_text(title, source, segments, settings, sample,
                       **kwargs):
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="300">',
           '<rect width="1100" height="300" fill="#181820"/>']
    smp = req["sample"] or {}
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["segments"]], "#35a58c"),
            ([(smp.get("start_s") or 0, smp.get("end_s") or 0,
               "sample")], "#78a0e6"),
            ([(r["start_s"], r["end_s"], r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append('<rect x="150" y="%d" width="610" height="30" '
                   'fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append('<rect x="%.1f" y="%d" width="%.1f" '
                       'height="24" fill="%s"/>'
                       % (x, y + 3, w, colour))
            out.append('<text x="%.1f" y="%d" fill="#f0f0f5" '
                       'font-size="11">%s</text>'
                       % (x + 3, y + 18, name))
    st = req["stats"]
    out.append('<text x="30" y="220" fill="#b4f0c8" '
               'font-size="13">samplecut %s: %d segments, '
               'sample %ss, %s, captions %.0f%%</text>'
               % (req["title"], st["segments"], st["sample_s"],
                  st["aspect"], 100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def samplecut_chapters_text(title, source, segments, settings,
                            sample, **kwargs):
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    lines = ["# samplecut chapters: %s" % req["title"]]
    for r in req["segments"]:
        lines.append("%.3f %s %s cut %s %s"
                     % (r["start_s"], r["id"], r["kind"],
                        r["cut_reason"], r["label"]))
    return "\n".join(lines) + "\n"


def samplecut_manifest_text(title, source, segments, settings,
                            sample, **kwargs):
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    st = req["stats"]
    lines = ["samplecut manifest: %s" % req["title"],
             "segments: %d scenes: %d sample: %ss"
             % (st["segments"], st["scenes"], st["sample_s"]),
             "aspect: %s frames: %d" % (st["aspect"],
                                        req["frames"]),
             "sha256: %s" % req["sha256"]]
    if req["settings"]:
        lines.append("settings confirmed %s"
                     % str(req["settings"]["sha256"])[:16])
    for r in req["exports"]:
        lines.append("export %s %s %s" % (r["kind"], r["aspect"],
                                          r["sha256"][:16]))
    return "\n".join(lines) + "\n"


def samplecut_export_json_text(title, source, segments, settings,
                               sample, **kwargs):
    import json as _json
    return _json.dumps(samplecut_compile(
        title, source, segments, settings, sample, **kwargs),
        indent=2, sort_keys=True) + "\n"


def samplecut_export_csv_text(title, source, segments, settings,
                              sample, **kwargs):
    req = samplecut_compile(title, source, segments, settings,
                            sample, **kwargs)
    lines = ["segment,start_s,end_s,kind,cut_reason"]
    for r in req["segments"]:
        lines.append("%s,%.3f,%.3f,%s,%s"
                     % (r["id"], r["start_s"], r["end_s"],
                        r["kind"], r["cut_reason"]))
    return "\n".join(lines) + "\n"


def _samplecut_kwargs(d):
    return {"captions": d.get("captions"),
            "scenes": d.get("scenes"), "audio": d.get("audio"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "probes": d.get("probes"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24)}


def _samplecut_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("samplecut-board-undeclared", "error",
            "samplecut name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("samplecut-licence", "error",
            "licence %r is not contract-only "
            "(soumatheusgomes/editonny, MIT first-party code "
            "verified via web search 2026-12-12; sample-first "
            "talking-head edit contract; house pattern "
            "contract-only, host/agent/transcriber/OCR/renderer "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = samplecut_compile(
            d.get("title"), d.get("source"), d.get("segments"),
            d.get("settings"), d.get("sample"),
            **_samplecut_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("samplecut-invalid-input", "error", str(exc),
            "declare a samplecut the compiler can hold",
            "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "segment_kinds": st["segment_kinds"],
                 "cut_reasons": st["cut_reasons"],
                 "scenes": st["scenes"], "aspect": st["aspect"],
                 "sample_s": st["sample_s"],
                 "frames": proof["frames"],
                 "caption_coverage": st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("samplecut-bad-source", st["bad_source"], "source invalid: %s" % (st["bad_source"],), "local-only hashed footage, uploaded false", "source"),
            ("samplecut-unauthorized-external", st["unauthorized_external"], "external generators without authorisation %s" % (st["unauthorized_external"],), "authorise external generators explicitly or drop them", "source"),
            ("samplecut-bad-settings", st["bad_settings"], "settings invalid: aspect/caption_style/target_lufs", "declare aspect, caption style and loudness target", "settings"),
            ("samplecut-unconfirmed-settings", st["unconfirmed_settings"], "settings not confirmed", "propose every setting and wait for confirmation", "settings"),
            ("samplecut-settings-hash", st["settings_hash_mismatch"], "settings sha256 does not recompute", "re-confirm the exact settings; hash binds them", "settings"),
            ("samplecut-bad-segment", st["bad_segments"] or st["duplicate_segments"], "bad/duplicate segments %s" % (st["bad_segments"] + st["duplicate_segments"],), "unique segments, kind speech/motion/broll, declared cut reason", "segments"),
            ("samplecut-unaligned", st["unaligned"], "segments not frame-aligned %s" % (st["unaligned"],), "align segment bounds to whole frames", "segments"),
            ("samplecut-tiling", st["tiling"], "segments do not tile: %s" % (st["tiling"],), "tile the piece end to end", "segments"),
            ("samplecut-bad-duration", st["bad_duration"], "declared duration_s differs from the segments", "match duration_s to the segments", "segments"),
            ("samplecut-unchecked-cut", st["unchecked_cuts"], "cuts not checked against the waveform %s" % (st["unchecked_cuts"],), "waveform_checked true on every segment", "segments"),
            ("samplecut-bad-sample", st["bad_sample"], "sample invalid: 8-15s inside the piece, hashed", "render an 8-15 second sample", "sample"),
            ("samplecut-unapproved-sample", st["unapproved_sample"], "sample not approved", "approve the sample before the full render", "sample"),
            ("samplecut-late-sample", st["late_sample"], "sample approved after the full render", "approved_before_full_render must be true", "sample"),
            ("samplecut-sample-settings", st["sample_settings_mismatch"], "sample rendered from different settings", "sample settings_sha256 must equal the confirmed settings hash", "sample"),
            ("samplecut-big-caption", st["big_chunks"], "caption chunks over 42 chars %s" % (st["big_chunks"],), "bound caption chunks", "captions"),
            ("samplecut-caption-outside", st["caption_outside"], "captions outside their segment %s" % (st["caption_outside"],), "caption inside the named segment", "captions"),
            ("samplecut-ocr-mismatch", st["ocr_mismatch"], "captions failing OCR read-back %s" % (st["ocr_mismatch"],), "OCR text must match the caption at confidence >= 0.9", "captions"),
            ("samplecut-bad-scene", st["bad_scenes"], "bad motion scenes %s" % (st["bad_scenes"],), "scenes inside their segment with a template", "scenes"),
            ("samplecut-unlicensed-scene", st["unlicensed_scenes"], "scenes with undeclared asset licences %s" % (st["unlicensed_scenes"],), "declare every bundled model/font/media licence", "scenes"),
            ("samplecut-bad-audio", st["bad_audio"], "audio off target or true peak over -1 dBTP", "measure within 1 LUFS of target, peak <= -1", "ship"),
            ("samplecut-bad-export", st["bad_exports"], "bad exports %s" % (st["bad_exports"],), "hashed mp4 sized to its aspect ratio", "ship"),
            ("samplecut-aspect-mismatch", st["aspect_mismatch"], "export aspect != confirmed aspect %s" % (st["aspect_mismatch"],), "export at the confirmed aspect", "settings"),
            ("samplecut-missing-mp4", st["missing_mp4"], "no mp4 export", "export the rendered mp4", "ship"),
            ("samplecut-unverified", st["bad_verification"], "verification frames/hash/checklist incomplete", "verify frames, hash and the full checklist", "ship"),
            ("samplecut-probe-unknown", st["probe_unknown"], "probes outside the piece %s" % (st["probe_unknown"],), "probe inside the piece", "ship"),
            ("samplecut-probe-mismatch", st["probe_mismatches"], "probe mismatches %s" % (st["probe_mismatches"],), "fix the segments or the probe", "ship"),
        )
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("samplecut-caption-coverage", "error",
                "captions cover only %.0f%% of the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece", "captions")
        if st["unlabelled"]:
            add("samplecut-unlabelled", "warning",
                "segments without a label %s" % (st["unlabelled"],),
                "label every segment", "segments")
        if st["fast_captions"]:
            add("samplecut-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed", "captions")
        if complete:
            if rendered != proof:
                add("samplecut-rendered-mismatch", "error",
                    "rendered samplecut compile differs from "
                    "samplecut_compile output",
                    "ship samplecut_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in SAMPLECUT_STATUSES:
        add("samplecut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("samplecut-output-failed", "error",
            "samplecut marked failed",
            "recompile the samplecut; do not ship", "declared")
    return findings, complete, verified, facts


def _samplecut_apply_accepted(raw, accepted):
    return _gate_apply_accepted('samplecut', raw, accepted,
                                errors_first=True)


def _samplecut_evaluate(d):
    return _gate_evaluate(_samplecut_raw_findings,
                          _samplecut_apply_accepted, d)


def _samplecut_normalise(d):
    return _gate_normalise(d, 'samplecut', ('board', 'licence', 'title', 'source', 'segments', 'settings', 'sample'), _samplecut_kwargs)


def samplecut_plan(d):
    """Plan the samplecut gate. ``d`` is {"board": {"name"},
    "licence": "contract-only", "title", "source", "segments",
    "settings", "sample", "captions", "scenes", "audio",
    "exports", "verification", "probes", "duration_s", "fps",
    "rendered": <samplecut_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness AND verification."""
    return _gate_plan("samplecut", _samplecut_normalise,
                      _samplecut_evaluate, d)


samplecut_check = _gate_check_fn(
    "samplecut", "a", _samplecut_evaluate,
    "samplecut_coverage",
    doc="تتحقق من قاموس :func:`samplecut_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


samplecut_report = _gate_report_fn(
    "samplecut", samplecut_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


samplecut_text = _gate_text_fn("samplecut",
    samplecut_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def samplecut_coverage():
    """The eight samplecut guarantees, all enforced, plus honest
    pipeline coverage: the Pen compiles and evaluates the
    declared sample-first edit contract itself (confirmed
    hash-bound settings, waveform-checked cuts, approved 8-15s
    sample before the full render, OCR-verified captions,
    licence-declared scenes, loudness and mp4 verification);
    the host/agent/transcriber/OCR/renderer (MIT first-party,
    contract only) stay outside."""
    return _gate_coverage(SAMPLECUT_GUARANTEES, [
        ('declared', 'covered', 'contract-only licence declared'),
        ('source', 'covered', 'local hashed footage, external generators need authorisation'),
        ('settings', 'covered', 'confirmed settings, hash recomputes'),
        ('segments', 'covered', 'segments tile, waveform-checked cut reasons'),
        ('sample', 'covered', '8-15s sample approved before full render, settings hash bound'),
        ('captions', 'covered', 'bounded captions, OCR read-back matches'),
        ('scenes', 'covered', 'motion scenes with declared asset licences'),
        ('ship', 'covered', 'loudness, mp4 aspect verification, checklist, probes')])

# --- springseq frame-deterministic spring choreography gate (haidrrrry/claude-remotion-skill model, 2026-12-12) ---
# haidrrrry/claude-remotion-skill (MIT verified STUDIED 118 +
# web search 2026-12-12, 1718 stars; agent skill for Remotion
# motion graphics: springs, staggered choreography, colour
# grades, film grain, Ken Burns, word-synced captions, sound
# design, mandatory render -> inspect frames -> fix ->
# re-render loop). Contract-only house pattern: the Pen
# compiles/evaluates the declared frame-deterministic spring
# choreography itself (spring step response computed here);
# host/agent/Remotion/renderer stay outside, no code/text
# copied, claimed non-contract licence blocks. Distinct from
# showreel (frame capture) and bridges remotion_project (file
# map): none binds spring/stagger/clamp parameters per
# sequence to an inspected-frames fix loop with a changed


def _handler(payload):
    """حكم film.samplecut على حزمة معلنة.

    بحمولة فيها title وsource وsegments وsettings وsample
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "samplecut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None or bundle.get("segments") is None or bundle.get("settings") is None or bundle.get("sample") is None:
            raise ValueError(
                "samplecut needs rendered, or "
                "title+source+segments+settings+sample")
        bundle["rendered"] = samplecut_compile(
            bundle["title"], bundle["source"],
            bundle["segments"], bundle["settings"],
            bundle["sample"],
            **_samplecut_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = samplecut_report(samplecut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد التحرير بالعيّنة أولًا محليًا: مصدر لقطات محلي فقط مبصوم وغير مرفوع ومولّدات خارجية تحجب بلا تصريح صريح، وإعدادات مقترحة ومؤكدة قبل التصيير ببصمة تُعاد حسابها فتغييرها بعد التأكيد يحجب، ومقاطع تبلط القطعة محاذاة للإطارات مصنفة speech/motion/broll بسبب قطع مفحوص ضد الموجة، وعيّنة 8–15 ثانية من بصمة الإعدادات المؤكدة معتمدة قبل التصيير الكامل، وتعليقات داخل مقطعها تغطي نصف القطعة موثّقة بقراءة OCR مطابقة بثقة 0.9 على الأقل، ومشاهد حركة بقالب ورخص أصول معلنة، وصوت ضمن 1 LUFS من الهدف وقمة \u200e-1 dBTP، وتصدير MP4 مبصوم بنسبة مؤكدة وتحقق إطارات وبصمة وقائمة مكتملة، ومجسّات مقطع عند زمن تتحقق ضد المحسوب، وورقة PNG وأشرطة SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (samplecut editonny sample-first talking-head edit confirmed settings hash approved sample OCR captions waveform cuts probes ship auditable)',
        'board{name}, licence, title, source, segments, settings, sample, captions?, scenes?, audio?, exports?, verification?, probes?, duration_s?, fps?, rendered? | title+source+segments+settings+sample, accepted?'),
}
