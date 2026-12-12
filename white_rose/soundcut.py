"""بوابة عقد القطع المرتكز على الصوت محليًا
(film.soundcut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من
دراسة بوابة ``soundcut`` في القلم الحي: مصدر
محلي فقط مبصوم بمدة موجبة لا يُلمس أبدًا
(original_modified وcloud وuploading كلها
باطلة) والعمل على نسخة خاصة hardlink في
نسخة منفصلة مبصومة بدورها، وتعديلات نص فريدة
مصنفة filler/stutter/retake/dead_signoff/
meaning بنص معلن — ما لا يحمل معنى يُطبَّق
تلقائيًا وأي تعديل meaning يحجب ما لم يكن
approved، وخطاف بنص داخل أول 3 ثوانٍ — ومقاطع
تبلط القطعة من الطرف للطرف محاذاة للإطارات
عند fps وكل مدخل/مخرج مصدر داخل مدة المصدر
بطول مطابق وحدود القطع مرتكزة على بداية
ونهاية الصوت المقاستين voice_start/voice_stop
ضمن 0.05 ثانية (القطع على الصوت لا على النص
المفرّغ، وأزمنة النص قد تختلف) وشريحة نَفَس
محفوظة بحد أقصى 0.15 ثانية عند gain_db بحد
أقصى -40 (قرب الصمت) والأعلى أو الأطول يحجب
ومقطع بلا وسم يحذّر، وتعليقات من الخط الزمني
فقط: كل تعليق يسمي مقطعًا محفوظًا ويجلس داخله
على المخرج ومدى مصدره داخل مدى مصدر المقطع
المحفوظ (تعليق يغطي مصدرًا محذوفًا يحجب)
وقطع محدودة تغطي نصف القطعة على الأقل، وفحص
بالاستماع: listened صحيحة وتطابق نص
transcript_match بحد أدنى 0.95 وعدم الاستماع
يحجب الشحن، وتصدير MP4 مبصوم بنسبة
9:16/16:9/1:1 بمقاس يطابقها وإطارات تحقق
تساوي المدة × المعدل وبصمة مطابقة، ومجسّات
{t_s, expect_segment} تتحقق ضد الحالة
المحسوبة وحالة أي زمن حتمية ومُجزّأة. نموذج
MarioRodrigues10/shorts مدروس منها (MIT
موثقة ببحث ويب 2026-12-12، 10 نجوم، كما
دوّنها القلم؛ عقد فقط، المضيف خارجًا) — لا
محرر ولا وكيل ولا تفريغ ولا كود ولا نص
مضمّن، ولا يُدّعى أن المضيف أو محرره شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث soundcut وshorts في white_rose لم
يجد شيئًا): ``film.silencecut`` إزالة صمت،
و``film.talkingcut`` قطع رأس متكلم،
و``film.txedit`` تحرير بالنص المفرّغ،
و``film.retake`` اختيار إعادة؛ لا شيء قبلها
جمّع مصدرًا محليًا لا يُلمس بنسخة hardlink
خاصة مع تعديلات معنى بموافقة وقطع مرتكزة على
الصوت بشرائح نَفَس وتعليقات خط زمني فقط وفحص
استماع في بوابة واحدة.

- :func:`soundcut_compile` تجميع العقد.
- :func:`soundcut_at` حالة القطعة عند زمن.
- :func:`soundcut_png_bytes` ورقة مقاطع PNG.
- :func:`soundcut_svg_text` أشرطة مقاطع SVG.
- :func:`soundcut_chapters_text` فصول المقاطع.
- :func:`soundcut_manifest_text` بيان القطع.
- :func:`soundcut_export_json_text` تصدير JSON.
- :func:`soundcut_export_csv_text` تصدير CSV.
- البوابة ``soundcut_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, source, script_edits, segments, hook,
  exports, verification, captions, probes,
  duration_s, fps, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف MarioRodrigues10/shorts (MIT
كما دوّنها القلم، عقد فقط) ومحرره ووكيله
وتفريغه يبقون خارجًا؛ البوابة تجمّع وتقيّم
وتحكم هنا محليًا.
"""

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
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

CAPABILITY = "film.soundcut"

SOUNDCUT_GUARANTEES = (
    ("declared", "title and contract-only licence are declared; a claimed non-contract licence blocks"),
    ("source", "the source is local-only and hashed with positive duration, original_modified/cloud/uploading all false (the user's original is never touched or sent anywhere), and work happens on a private_copy that is a hardlink in a separate instance, itself hashed"),
    ("script", "script edits are unique, kinded filler/stutter/retake/dead_signoff/meaning with text declared; filler/stutter/retake/dead_signoff may auto-apply, but a meaning edit blocks unless approved is true; a hook with text is declared inside the first 3 seconds"),
    ("cuts", "output segments tile the piece end to end frame-aligned at fps, each source in/out inside the source duration with matching length, cut boundaries anchored to the measured voice_start/voice_stop within 0.05s (cuts on the sound, not the transcript -- transcript times may differ); a kept breath sliver is at most 0.15s at gain_db at most -40 (near silence), a breath kept louder or longer blocks, breath removed with the pause is fine; an unlabelled segment warns"),
    ("captions", "captions come only from the timeline: each caption names a kept segment, sits inside that segment on the output, and its source range stays inside the segment's kept source range (a caption covering removed source blocks); bounded chunks cover at least half the piece"),
    ("listen", "the work is checked by listening: verification listened true with transcript_match at least 0.95; not listened blocks shipping"),
    ("ship", "hashed mp4 export at aspect 9:16/16:9/1:1 sized to the ratio, verification frames equal duration times fps with matching hash; probes {t_s, expect_segment} verify state, soundcut_at deterministic and hashed, out-of-range refused; report, sheet, SVG, manifest and export JSON/CSV compiled deterministically and hashed"),
)
SOUNDCUT_STATUSES = ("completed", "failed")
SOUNDCUT_MAX_ITEMS = 65536
SOUNDCUT_EDIT_KINDS = ("filler", "stutter", "retake", "dead_signoff",
                       "meaning")
SOUNDCUT_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}
SOUNDCUT_ANCHOR_TOL_S = 0.05
SOUNDCUT_MAX_BREATH_S = 0.15
SOUNDCUT_MAX_BREATH_GAIN_DB = -40.0
SOUNDCUT_HOOK_WITHIN_S = 3.0
SOUNDCUT_MIN_TRANSCRIPT_MATCH = 0.95


def _soundcut_num(value, what):
    what = "soundcut " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "%s must be a finite number" % what)
    return out


def _soundcut_sha(value):
    import re as _re
    return bool(_re.fullmatch(r"[0-9a-f]{64}", str(value or "")))


def _soundcut_state(req, t_s):
    import hashlib as _hashlib
    import json as _json
    segment = next((r for r in req["segments"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    caption = next((r["text"] for r in req["captions"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    state = {"t_s": round(t_s, 6), "frame": int(t_s * req["fps"]),
             "segment": segment["id"] if segment else None,
             "label": segment["label"] if segment else None,
             "source_t_s": round(segment["source_in_s"]
                                 + (t_s - segment["start_s"]), 6)
             if segment else None,
             "hook_active": t_s < SOUNDCUT_HOOK_WITHIN_S,
             "caption": caption}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return state


def soundcut_compile(title, source, script_edits, segments, hook=None,
                     exports=None, verification=None, captions=None,
                     probes=None, duration_s=None, fps=24):
    """Compile a sound-anchored cut contract: a local-only untouched
    hashed source worked on via a private hardlink copy, script
    edits (meaning edits approved first) with a hook in the first
    3 seconds, segments tiling the piece with cuts anchored to the
    measured voice start/stop and breath slivers near silence,
    timeline-only captions, a listen-check, a hashed mp4 export,
    verification and probes. Raises ValueError on malformed shapes;
    semantic violations land in ``stats``."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("soundcut title required")
    fps = _soundcut_num(fps, "fps")
    if fps <= 0:
        raise ValueError("soundcut fps must be positive")
    for name, value in (("script_edits", script_edits),
                        ("segments", segments), ("exports", exports),
                        ("captions", captions), ("probes", probes)):
        if value is not None and not isinstance(value, list):
            raise ValueError("soundcut %s must be a list" % name)
        if isinstance(value, list) and len(value) > SOUNDCUT_MAX_ITEMS:
            raise ValueError("soundcut %s too large" % name)
    bad_source, source_touched, bad_private_copy = [], [], []
    source_row = None
    source_duration = 0.0
    if not isinstance(source, dict):
        bad_source.append("source")
    else:
        try:
            source_duration = _soundcut_num(source.get("duration_s"),
                                            "source duration_s")
        except Exception:
            source_duration = 0.0
        if not str(source.get("id") or "").strip() \
                or not _soundcut_sha(source.get("sha256")) \
                or source_duration <= 0:
            bad_source.append(str(source.get("id") or "source"))
        if source.get("local_only") is not True \
                or source.get("original_modified") is not False \
                or source.get("cloud") is not False \
                or source.get("uploading") is not False:
            source_touched.append(str(source.get("id") or "source"))
        private = source.get("private_copy")
        if not isinstance(private, dict) \
                or private.get("hardlink") is not True \
                or private.get("separate_instance") is not True \
                or not _soundcut_sha(private.get("sha256")):
            bad_private_copy.append(str(source.get("id") or "source"))
            private = private if isinstance(private, dict) else {}
        source_row = {"id": str(source.get("id") or ""),
                      "sha256": source.get("sha256"),
                      "duration_s": source_duration,
                      "local_only": source.get("local_only") is True,
                      "original_modified":
                          source.get("original_modified") is True,
                      "cloud": source.get("cloud") is True,
                      "uploading": source.get("uploading") is True,
                      "private_copy": {
                          "hardlink": private.get("hardlink") is True,
                          "separate_instance":
                              private.get("separate_instance") is True,
                          "sha256": private.get("sha256")}}
    edit_rows, bad_edits, duplicate_edits = {}, [], []
    meaning_unapproved, unapplied_edits = [], []
    for row in script_edits or []:
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("kind") not in SOUNDCUT_EDIT_KINDS \
                or not str(row.get("text") or "").strip() \
                or not isinstance(row.get("approved"), bool):
            bad_edits.append(str(row.get("id")) if isinstance(row, dict)
                             else repr(row)); continue
        if row["id"] in edit_rows:
            duplicate_edits.append(row["id"]); continue
        if row["kind"] == "meaning" and row["approved"] is not True:
            meaning_unapproved.append(row["id"])
        if row.get("applied") is False:
            unapplied_edits.append(row["id"])
        edit_rows[row["id"]] = {"id": row["id"], "kind": row["kind"],
                                "text": str(row["text"]).strip(),
                                "approved": row["approved"],
                                "applied": row.get("applied") is not False}
    if not edit_rows:
        bad_edits.append("script_edits")
    bad_hook = []
    hook_row = None
    try:
        hook_at = _soundcut_num(hook.get("at_s"), "hook at_s") \
            if isinstance(hook, dict) else None
    except Exception:
        hook_at = None
    if not isinstance(hook, dict) \
            or not str(hook.get("text") or "").strip() \
            or hook_at is None \
            or not 0 <= hook_at < SOUNDCUT_HOOK_WITHIN_S:
        bad_hook.append("hook")
    else:
        hook_row = {"text": str(hook["text"]).strip(), "at_s": hook_at}
    segment_rows, bad_segments, duplicate_segments = [], [], []
    unanchored, breath_loud, unlabelled, unaligned = [], [], [], []
    seen = set()
    for row in segments or []:
        try:
            start = _soundcut_num(row.get("start_s"), "segment start_s")
            end = _soundcut_num(row.get("end_s"), "segment end_s")
            src_in = _soundcut_num(row.get("source_in_s"),
                                   "segment source_in_s")
            src_out = _soundcut_num(row.get("source_out_s"),
                                    "segment source_out_s")
            voice_start = _soundcut_num(row.get("voice_start_s"),
                                        "segment voice_start_s")
            voice_stop = _soundcut_num(row.get("voice_stop_s"),
                                       "segment voice_stop_s")
            breath = row.get("breath") if isinstance(row, dict) else None
            breath_s = _soundcut_num(breath.get("kept_s"),
                                     "breath kept_s") \
                if isinstance(breath, dict) else None
            breath_gain = _soundcut_num(breath.get("gain_db"),
                                        "breath gain_db") \
                if isinstance(breath, dict) and breath_s else 0.0
        except Exception:
            bad_segments.append(str(row.get("id"))
                                if isinstance(row, dict)
                                else repr(row)); continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or end <= start or start < 0 \
                or src_in < 0 or src_out <= src_in \
                or src_out > source_duration \
                or abs((src_out - src_in) - (end - start)) > 1e-6 \
                or voice_stop <= voice_start \
                or not isinstance(breath, dict) \
                or breath_s is None or breath_s < 0:
            bad_segments.append(str(row.get("id"))
                                if isinstance(row, dict)
                                else repr(row)); continue
        if row["id"] in seen:
            duplicate_segments.append(row["id"]); continue
        seen.add(row["id"])
        if abs(src_in - voice_start) > SOUNDCUT_ANCHOR_TOL_S \
                or abs(src_out - voice_stop) > SOUNDCUT_ANCHOR_TOL_S:
            unanchored.append(row["id"])
        if breath_s > 0 and (breath_s > SOUNDCUT_MAX_BREATH_S
                             or breath_gain
                             > SOUNDCUT_MAX_BREATH_GAIN_DB):
            breath_loud.append(row["id"])
        if abs(start * fps - round(start * fps)) > 1e-6 \
                or abs(end * fps - round(end * fps)) > 1e-6:
            unaligned.append(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        segment_rows.append({"id": row["id"], "start_s": start,
                             "end_s": end,
                             "label": str(row.get("label") or ""),
                             "source_in_s": src_in,
                             "source_out_s": src_out,
                             "voice_start_s": voice_start,
                             "voice_stop_s": voice_stop,
                             "transcript_start_s":
                                 row.get("transcript_start_s"),
                             "transcript_end_s":
                                 row.get("transcript_end_s"),
                             "breath": {"kept_s": breath_s,
                                        "gain_db": breath_gain}})
    segment_rows.sort(key=lambda r: r["start_s"])
    duration = max([r["end_s"] for r in segment_rows], default=0.0)
    if duration <= 0:
        raise ValueError("soundcut duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(_soundcut_num(duration_s, "duration_s")
                                      - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = []
    cursor_s = 0.0
    for r in segment_rows:
        if abs(r["start_s"] - cursor_s) > 1e-6:
            tiling.append(r["id"])
        cursor_s = r["end_s"]
    if segment_rows and abs(cursor_s - duration) > 1e-6:
        tiling.append("end")
    frames = int(round(duration * fps))
    export_rows, bad_exports = [], []
    for row in exports or []:
        aspect = row.get("aspect") if isinstance(row, dict) else None
        width = row.get("width") if isinstance(row, dict) else None
        height = row.get("height") if isinstance(row, dict) else None
        ratio_ok = aspect in SOUNDCUT_ASPECTS \
            and isinstance(width, int) and not isinstance(width, bool) \
            and isinstance(height, int) and not isinstance(height, bool) \
            and width > 0 and height > 0 \
            and abs(width * SOUNDCUT_ASPECTS[aspect][1]
                    - height * SOUNDCUT_ASPECTS[aspect][0]) \
            <= max(SOUNDCUT_ASPECTS[aspect])
        if not isinstance(row, dict) or row.get("kind") != "mp4" \
                or not _soundcut_sha(row.get("sha256")) or not ratio_ok:
            bad_exports.append(str(row.get("kind"))
                               if isinstance(row, dict)
                               else repr(row)); continue
        export_rows.append({"kind": "mp4", "sha256": row["sha256"],
                            "aspect": aspect, "width": width,
                            "height": height})
    mp4 = export_rows[0] if export_rows else None
    bad_verification, not_listened = [], []
    try:
        match = _soundcut_num(verification.get("transcript_match"),
                              "transcript_match") \
            if isinstance(verification, dict) else None
    except Exception:
        match = None
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames or mp4 is None \
            or verification.get("sha256") != mp4["sha256"]:
        bad_verification.append("verification")
    if not isinstance(verification, dict) \
            or verification.get("listened") is not True \
            or match is None or match < SOUNDCUT_MIN_TRANSCRIPT_MATCH:
        not_listened.append("verification")
    by_id = {r["id"]: r for r in segment_rows}
    caption_rows, big_chunks, fast_captions = [], [], []
    timeline_outside, caption_removed = [], []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            timeline_outside.append(repr(row)); continue
        try:
            start = _soundcut_num(row.get("start_s"), "caption start_s")
            end = _soundcut_num(row.get("end_s"), "caption end_s")
            cap_in = _soundcut_num(row.get("source_start_s"),
                                   "caption source_start_s")
            cap_out = _soundcut_num(row.get("source_end_s"),
                                    "caption source_end_s")
        except Exception:
            timeline_outside.append(str(row.get("text"))); continue
        text = str(row.get("text") or "")
        seg = by_id.get(row.get("segment"))
        if end <= start or start < 0 or end > duration \
                or not text.strip() or seg is None \
                or start < seg["start_s"] - 1e-9 \
                or end > seg["end_s"] + 1e-9:
            timeline_outside.append(text[:24]); continue
        if cap_in < seg["source_in_s"] - 1e-9 \
                or cap_out > seg["source_out_s"] + 1e-9 \
                or cap_out <= cap_in:
            caption_removed.append(text[:24]); continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start, "end_s": end,
                             "text": text, "segment": seg["id"],
                             "source_start_s": cap_in,
                             "source_end_s": cap_out})
    coverage = min(covered / duration, 1.0) if duration else 0.0
    probe_rows, probe_unknown, probe_mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row)); continue
        try:
            t_s = _soundcut_num(row.get("t_s"), "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s"))); continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s)); continue
        state = _soundcut_state(
            {"segments": segment_rows, "captions": caption_rows,
             "fps": fps}, t_s)
        passed = (row.get("expect_segment") is None
                  or row["expect_segment"] == state["segment"])
        if not passed:
            probe_mismatches.append([t_s, row.get("expect_segment"),
                                     state["segment"]])
        probe_rows.append({"t_s": t_s,
                           "expect_segment": row.get("expect_segment"),
                           "segment": state["segment"],
                           "source_t_s": state["source_t_s"],
                           "passed": passed})
    stats = {"edits": len(edit_rows),
             "edit_kinds": sorted({r["kind"]
                                   for r in edit_rows.values()}),
             "segments": len(segment_rows),
             "source_duration_s": source_duration,
             "removed_s": round(source_duration
                                - sum(r["source_out_s"]
                                      - r["source_in_s"]
                                      for r in segment_rows), 6),
             "max_anchor_error_s": max(
                 [max(abs(r["source_in_s"] - r["voice_start_s"]),
                      abs(r["source_out_s"] - r["voice_stop_s"]))
                  for r in segment_rows], default=0.0),
             "breath_slivers": sum(1 for r in segment_rows
                                   if r["breath"]["kept_s"] > 0),
             "hook_at_s": hook_row["at_s"] if hook_row else None,
             "transcript_match": match,
             "aspect": mp4["aspect"] if mp4 else None,
             "caption_coverage": coverage,
             "caption_chunks": len(caption_rows), "duration_s": duration,
             "bad_source": bad_source, "source_touched": source_touched,
             "bad_private_copy": bad_private_copy,
             "bad_edits": bad_edits, "duplicate_edits": duplicate_edits,
             "meaning_unapproved": meaning_unapproved,
             "bad_hook": bad_hook, "bad_segments": bad_segments,
             "duplicate_segments": duplicate_segments,
             "unanchored": unanchored, "breath_loud": breath_loud,
             "unaligned": unaligned, "tiling": tiling,
             "bad_duration": bad_duration, "bad_exports": bad_exports,
             "missing_mp4": mp4 is None,
             "bad_verification": bad_verification,
             "not_listened": not_listened, "big_chunks": big_chunks,
             "fast_captions": fast_captions,
             "timeline_outside": timeline_outside,
             "caption_removed": caption_removed,
             "probe_unknown": probe_unknown,
             "probe_mismatches": probe_mismatches,
             "unapplied_edits": unapplied_edits,
             "unlabelled": unlabelled}
    stats["ship_ready"] = not any((bad_source, source_touched,
        bad_private_copy, bad_edits, duplicate_edits,
        meaning_unapproved, bad_hook, bad_segments, duplicate_segments,
        unanchored, breath_loud, unaligned, tiling, bad_duration,
        bad_exports, stats["missing_mp4"], bad_verification,
        not_listened, big_chunks, timeline_outside, caption_removed,
        probe_unknown, probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(), "source": source_row,
           "script_edits": [edit_rows[k] for k in sorted(edit_rows)],
           "hook": hook_row, "segments": segment_rows,
           "exports": export_rows,
           "verification": verification if isinstance(verification, dict)
           else None,
           "captions": caption_rows, "probes": probe_rows,
           "duration_s": duration, "fps": fps, "frames": frames,
           "stats": stats}
    req["sha256"] = _hashlib.sha256(_json.dumps(
        req, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return req


def soundcut_at(title, source, script_edits, segments, t_s, **kwargs):
    """State at ``t_s``; out-of-range refused."""
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    t_s = _soundcut_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError("soundcut t_s %r outside the piece" % (t_s,))
    return _soundcut_state(req, t_s)


def soundcut_png_bytes(title, source, script_edits, segments, **kwargs):
    """Segment/source-range/caption sheet as PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "soundcut %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    source_total = max(req["stats"]["source_duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106), (120, 160, 230),
               (220, 120, 140)]
    rows = (("segments", [(r["start_s"], r["end_s"], r["id"], total)
                          for r in req["segments"]], 50),
            ("source", [(r["source_in_s"], r["source_out_s"], r["id"],
                         source_total) for r in req["segments"]], 100),
            ("captions", [(r["start_s"], r["end_s"], r["text"], total)
                          for r in req["captions"]], 150))
    for label, items, y in rows:
        draw.text((30, y + 5), label, fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26], fill=(52, 56, 72))
        for i, (start, end, name, span) in enumerate(items):
            x0 = 150 + 610 * start / span
            x1 = 150 + 610 * end / span
            draw.rectangle([x0, y + 3, max(x1, x0 + 2), y + 23],
                           fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6), str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 210), "edits %d segments %d removed %.1fs slivers %d"
              % (st["edits"], st["segments"], st["removed_s"],
                 st["breath_slivers"]), fill=(180, 240, 200))
    draw.text((30, 240), "kinds %s anchor %.3fs hook %.1fs"
              % (",".join(st["edit_kinds"]), st["max_anchor_error_s"],
                 st["hook_at_s"] or 0.0), fill=(180, 240, 200))
    draw.text((30, 270), "aspect %s frames %d captions %.0f%% match %s"
              % (st["aspect"], req["frames"],
                 100 * st["caption_coverage"], st["transcript_match"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def soundcut_svg_text(title, source, script_edits, segments, **kwargs):
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="300">',
           '<rect width="1100" height="300" fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["segments"]], "#35a58c"),
            ([(r["start_s"], r["end_s"], r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append('<rect x="150" y="%d" width="610" height="30" '
                   'fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append('<rect x="%.1f" y="%d" width="%.1f" height="24" '
                       'fill="%s"/>' % (x, y + 3, w, colour))
            out.append('<text x="%.1f" y="%d" fill="#f0f0f5" '
                       'font-size="11">%s</text>' % (x + 3, y + 18, name))
    st = req["stats"]
    out.append('<text x="30" y="220" fill="#b4f0c8" font-size="13">'
               'soundcut %s: %d edits, %d segments, %s, captions %.0f%%'
               '</text>' % (req["title"], st["edits"], st["segments"],
                            st["aspect"], 100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def soundcut_chapters_text(title, source, script_edits, segments,
                           **kwargs):
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    lines = ["# soundcut chapters: %s" % req["title"]]
    for r in req["segments"]:
        lines.append("%.3f %s source %.3f-%.3f voice %.3f-%.3f %s"
                     % (r["start_s"], r["id"], r["source_in_s"],
                        r["source_out_s"], r["voice_start_s"],
                        r["voice_stop_s"], r["label"]))
    return "\n".join(lines) + "\n"


def soundcut_manifest_text(title, source, script_edits, segments,
                           **kwargs):
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    st = req["stats"]
    lines = ["soundcut manifest: %s" % req["title"],
             "edits: %d segments: %d removed: %.1fs slivers: %d"
             % (st["edits"], st["segments"], st["removed_s"],
                st["breath_slivers"]),
             "aspect: %s anchor: %.3fs match: %s"
             % (st["aspect"], st["max_anchor_error_s"],
                st["transcript_match"]),
             "sha256: %s" % req["sha256"]]
    if req["source"]:
        lines.append("source %s local-only private hardlink %s"
                     % (req["source"]["id"],
                        str(req["source"]["private_copy"]["sha256"])
                        [:16]))
    for r in req["exports"]:
        lines.append("export %s %s %s" % (r["kind"], r["aspect"],
                                          r["sha256"][:16]))
    return "\n".join(lines) + "\n"


def soundcut_export_json_text(title, source, script_edits, segments,
                              **kwargs):
    import json as _json
    return _json.dumps(soundcut_compile(title, source, script_edits,
                                        segments, **kwargs),
                       indent=2, sort_keys=True) + "\n"


def soundcut_export_csv_text(title, source, script_edits, segments,
                             **kwargs):
    req = soundcut_compile(title, source, script_edits, segments,
                           **kwargs)
    lines = ["segment,start_s,end_s,source_in_s,source_out_s"]
    for r in req["segments"]:
        lines.append("%s,%.3f,%.3f,%.3f,%.3f"
                     % (r["id"], r["start_s"], r["end_s"],
                        r["source_in_s"], r["source_out_s"]))
    return "\n".join(lines) + "\n"


def _soundcut_kwargs(d):
    return {"hook": d.get("hook"), "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"), "probes": d.get("probes"),
            "duration_s": d.get("duration_s"), "fps": d.get("fps", 24)}


def _soundcut_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("soundcut-board-undeclared", "error",
            "soundcut name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("soundcut-licence", "error",
            "licence %r is not contract-only "
            "(MarioRodrigues10/shorts, MIT verified via web search "
            "2026-12-12; local short-form sound-anchored cut contract; "
            "house pattern contract-only, host/editor/agent and "
            "transcription outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = soundcut_compile(d.get("title"), d.get("source"),
                                 d.get("script_edits"),
                                 d.get("segments"),
                                 **_soundcut_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("soundcut-invalid-input", "error", str(exc),
            "declare a sound cut the compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"edits": st["edits"], "edit_kinds": st["edit_kinds"],
                 "segments": st["segments"],
                 "removed_s": st["removed_s"],
                 "breath_slivers": st["breath_slivers"],
                 "max_anchor_error_s": st["max_anchor_error_s"],
                 "hook_at_s": st["hook_at_s"],
                 "transcript_match": st["transcript_match"],
                 "aspect": st["aspect"], "frames": proof["frames"],
                 "caption_coverage": st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("soundcut-bad-source", st["bad_source"], "source invalid: %s" % (st["bad_source"],), "declare a hashed local source with positive duration", "source"),
            ("soundcut-source-touched", st["source_touched"], "original touched or sent away %s" % (st["source_touched"],), "local-only; never modify, cloud or upload the original", "source"),
            ("soundcut-bad-private-copy", st["bad_private_copy"], "private copy invalid %s" % (st["bad_private_copy"],), "work on a hashed private hardlink in a separate instance", "source"),
            ("soundcut-bad-edit", st["bad_edits"] or st["duplicate_edits"], "bad/duplicate script edits %s" % (st["bad_edits"] + st["duplicate_edits"],), "unique edits, kind filler/stutter/retake/dead_signoff/meaning, text declared", "script"),
            ("soundcut-meaning-unapproved", st["meaning_unapproved"], "meaning edits not approved %s" % (st["meaning_unapproved"],), "list meaning-carrying edits for approval first", "script"),
            ("soundcut-bad-hook", st["bad_hook"], "hook missing or outside the first 3 seconds", "declare a hook inside the first 3 seconds", "script"),
            ("soundcut-bad-segment", st["bad_segments"] or st["duplicate_segments"], "bad/duplicate segments %s" % (st["bad_segments"] + st["duplicate_segments"],), "unique segments, source range inside the source, lengths matching", "cuts"),
            ("soundcut-unanchored", st["unanchored"], "cuts not anchored to the voice %s" % (st["unanchored"],), "cut on the sound: within 0.05s of voice start/stop", "cuts"),
            ("soundcut-breath-loud", st["breath_loud"], "breath sliver too long or too loud %s" % (st["breath_loud"],), "sliver at most 0.15s at gain_db at most -40, or remove it", "cuts"),
            ("soundcut-unaligned", st["unaligned"], "segments not frame-aligned at fps %s" % (st["unaligned"],), "align segment bounds to whole frames", "cuts"),
            ("soundcut-tiling", st["tiling"], "segments do not tile: %s" % (st["tiling"],), "tile the piece end to end without gaps", "cuts"),
            ("soundcut-bad-duration", st["bad_duration"], "declared duration_s differs from the segments", "match duration_s to the segments", "cuts"),
            ("soundcut-bad-export", st["bad_exports"], "bad exports %s" % (st["bad_exports"],), "hashed mp4, aspect 9:16/16:9/1:1 sized to the ratio", "ship"),
            ("soundcut-missing-mp4", st["missing_mp4"], "no mp4 export", "export the rendered mp4", "ship"),
            ("soundcut-unverified", st["bad_verification"], "verification not frames/hash matched", "verify frames and hash before shipping", "ship"),
            ("soundcut-not-listened", st["not_listened"], "work not checked by listening, or transcript_match under 0.95", "listen to the cut and match the transcript", "listen"),
            ("soundcut-big-caption", st["big_chunks"], "caption chunks over 42 chars %s" % (st["big_chunks"],), "bound caption chunks", "captions"),
            ("soundcut-caption-outside", st["timeline_outside"], "captions outside their kept segment %s" % (st["timeline_outside"],), "caption only what is on the timeline", "captions"),
            ("soundcut-caption-removed", st["caption_removed"], "captions cover removed source %s" % (st["caption_removed"],), "transcribe only the kept timeline ranges", "captions"),
            ("soundcut-probe-unknown", st["probe_unknown"], "probes outside the piece %s" % (st["probe_unknown"],), "probe inside the piece", "ship"),
            ("soundcut-probe-mismatch", st["probe_mismatches"], "probe mismatches %s" % (st["probe_mismatches"],), "fix the cut or the probe", "ship"),
        )
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("soundcut-caption-coverage", "error",
                "captions cover only %.0f%% of the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece", "captions")
        if st["unapplied_edits"]:
            add("soundcut-unapplied-edit", "warning",
                "script edits not applied %s" % (st["unapplied_edits"],),
                "apply or drop declared edits", "script")
        if st["unlabelled"]:
            add("soundcut-unlabelled", "warning",
                "segments without a label %s" % (st["unlabelled"],),
                "label every segment", "cuts")
        if st["fast_captions"]:
            add("soundcut-fast-caption", "warning",
                "caption(s) over 4 words/s: %s" % (st["fast_captions"],),
                "slow captions to reading speed", "captions")
        if complete:
            if rendered != proof:
                add("soundcut-rendered-mismatch", "error",
                    "rendered soundcut compile differs from "
                    "soundcut_compile output",
                    "ship soundcut_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) else "completed"
    if status not in SOUNDCUT_STATUSES:
        add("soundcut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("soundcut-output-failed", "error", "soundcut marked failed",
            "recompile the sound cut; do not ship", "declared")
    return findings, complete, verified, facts


def _soundcut_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "soundcut", raw, accepted, errors_first=True)


def _soundcut_evaluate(d):
    return _gate_evaluate(_soundcut_raw_findings,
                          _soundcut_apply_accepted, d)


def _soundcut_normalise(d):
    return _gate_normalise(
        d, "soundcut",
        ("board", "licence", "title", "source",
         "script_edits", "segments"),
        _soundcut_kwargs)


def soundcut_plan(d):
    """تخطّط بوابة soundcut. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "source", "script_edits", "segments", "hook",
    "exports", "verification", "captions",
    "probes", "duration_s", "fps", "rendered":
    <soundcut_compile output>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("soundcut",
                      _soundcut_normalise,
                      _soundcut_evaluate, d)


def soundcut_check(plan):
    """تتحقق من قاموس :func:`soundcut_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("soundcut", "a",
                       _soundcut_evaluate,
                       soundcut_coverage, plan)


soundcut_report = _gate_report_fn(
    "soundcut", soundcut_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


soundcut_text = _gate_text_fn("soundcut",
    soundcut_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def soundcut_coverage():
    """ضمانات soundcut السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد القطع المرتكز على الصوت المعلن بنفسها
    (مصدر محلي لا يُلمس على نسخة hardlink
    خاصة، تعديلات نص بموافقة على المعنى وخطاف
    مبكر، قطع مرتكزة على الصوت وشرائح نَفَس
    قرب الصمت، تعليقات من الخط الزمني فقط،
    فحص بالاستماع، تحقق MP4)؛ المضيف ومحرره
    ووكيله وتفريغه (MIT كما دوّنها القلم، عقد
    فقط) يبقون خارجًا."""
    return _gate_coverage(SOUNDCUT_GUARANTEES, [
        ('declared', 'covered', 'contract-only licence declared'),
        ('source', 'covered', 'local-only untouched original, private hardlink copy'),
        ('script', 'covered', 'meaning edits approved first, hook in first 3 seconds'),
        ('cuts', 'covered', 'voice-anchored cuts, breath slivers near silence'),
        ('captions', 'covered', 'timeline-only captions, removed source blocks'),
        ('listen', 'covered', 'listened check, transcript match at least 0.95'),
        ('ship', 'covered', 'mp4 aspect verification, captions, probes, hashed state')])


def _handler(payload):
    """حكم film.soundcut على حزمة معلنة.

    بحمولة فيها title وsource وscript_edits
    وsegments بلا rendered يُجمَّع العقد هنا
    أولًا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "soundcut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None \
                or bundle.get("script_edits") is None \
                or bundle.get("segments") is None:
            raise ValueError(
                "soundcut needs rendered, or "
                "title+source+script_edits+segments")
        bundle["rendered"] = soundcut_compile(
            bundle["title"], bundle["source"],
            bundle["script_edits"],
            bundle["segments"],
            **_soundcut_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = soundcut_report(soundcut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد القطع المرتكز على الصوت "
        "محليًا: مصدر محلي فقط مبصوم لا يُلمس "
        "أبدًا (لا تعديل ولا سحابة ولا رفع) "
        "والعمل على نسخة خاصة hardlink في "
        "نسخة منفصلة، وتعديلات نص "
        "filler/stutter/retake/dead_signoff "
        "تلقائية وmeaning بموافقة أولًا وخطاف "
        "داخل أول 3 ثوانٍ، ومقاطع تبلط القطعة "
        "محاذاة للإطارات بحدود مرتكزة على "
        "بداية ونهاية الصوت المقاستين ضمن "
        "0.05 ثانية وشريحة نَفَس بحد أقصى "
        "0.15 ثانية عند -40dB أو أخفض، "
        "وتعليقات من الخط الزمني فقط داخل "
        "المقاطع المحفوظة تغطي نصف القطعة، "
        "وفحص بالاستماع بتطابق نص 0.95 على "
        "الأقل، وتصدير MP4 مبصوم بنسبة ومقاس "
        "يطابقها وتحقق إطارات وبصمة، ومجسات "
        "مقطع عند زمن تتحقق ضد المحسوب، "
        "وورقة PNG وأشرطة SVG وفصول وبيان "
        "وتصدير JSON وCSV قبل الشحن "
        "(soundcut shorts local sound-anchored "
        "cut voice breath hook script edits "
        "meaning approval private hardlink "
        "timeline captions listen check probes "
        "ship auditable)",
        "board{name}, licence, title, source, "
        "script_edits, segments, hook?, "
        "exports?, verification?, captions?, "
        "probes?, duration_s?, fps?, "
        "rendered? | "
        "title+source+script_edits+segments, "
        "accepted?"),
}
