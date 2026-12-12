"""بوابة عقد تحرير النص المفرّغ وتصدير NLE
(film.txedit).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``txedit`` في القلم الحي: مصدر محلي محصور
في مساحة العمل ومبصوم، وتفريغ محلي على مستوى
الكلمة بمحرك وبصمة نموذج معلنين وكلمات فريدة
مرتبة غير متداخلة داخل المصدر، وقصّات صمت أو
إعادة أو نطاقات كلمات لا تتداخل وتسمّي بالضبط
الكلمات التي تزيلها (قصّ الصمت لا يزيل كلمة)
ولا حافة قصّ تقصّ كلمة، ومقاطع خرج تبلط القطعة
وتحاسب عن كل ثانية محذوفة، وكل تعديل خطوة
واحدة قابلة للتراجع بسلسلة بصمات قبل/بعد
ومؤشر تراجع/إعادة داخل قائمة الخطوات، وتصدير
MP4 مبصوم زائد FCPXML 1.10 عند عدد إطارات
الخرج وxmeml ببصمة SRT جانبية، وفحص قصّ
متحقق (إطارات = مدة الخرج × المعدل، بصمة
تطابق MP4، جهارة مستوية، مقاس منصة)،
وتعليقات تغطي القطعة بقطع محدودة، ومجسّات
{t_s, expect_word, expect_segment} تُتحقق ضد
حالة الخرج، وحالة أي زمن حتمية ومُجزّأة.
نموذج MakeMyClip/editor مدروس منها (MIT per
listing كما دوّنه القلم؛ عقد فقط، المضيف
خارجًا) — لا مضيف ولا وكيل ولا محرك تفريغ
ولا كود ولا نص مضمّن، ولا يُدّعى أن المضيف
أو محركه شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث txedit في white_rose لم يجد
شيئًا): ``film.coedit`` سجل أفعال مشترك وسجل
عمليات، و``film.tackdiff`` مراجعة فروق تعديل
الوكيل، و``film.undostack`` تاريخ تراجع؛ لا
شيء قبلها جمّع قصّ نطاقات الكلمات المرتبط
بتفريغ محلي ومقاطع خرج تحاسب عن كل ثانية
محذوفة وسلسلة خطوات قابلة للتراجع وتصدير
FCPXML/xmeml في بوابة واحدة.

- :func:`txedit_compile` تجميع العقد.
- :func:`txedit_step_hash` رابط سلسلة الخطوات.
- :func:`txedit_at` حالة الخرج عند زمن.
- :func:`txedit_export_json_text` تصدير JSON.
- :func:`txedit_export_csv_text` تصدير CSV.
- :func:`txedit_png_bytes` ورقة مقاطع PNG.
- :func:`txedit_svg_text` أشرطة مقاطع SVG.
- :func:`txedit_chapters_text` فصول المقاطع.
- :func:`txedit_manifest_text` بيان الخطوات.
- البوابة ``txedit_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, words, segments, source, transcript,
  cuts, steps, cursor, exports, verification,
  captions, probes, duration_s, fps, rendered,
  status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف MakeMyClip/editor (MIT per
listing، عقد فقط) ووكيله ومحرك التفريغ يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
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

CAPABILITY = "film.txedit"

TXEDIT_GUARANTEES = (
    ("declared", "title and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks; the source "
     "is local, hashed and workspace-confined"),
    ("transcript", "the transcript is local and "
     "word-level: engine and model hash are "
     "declared, and words are unique, ordered, "
     "non-overlapping and inside the source"),
    ("cuts", "cuts are silence, retake or "
     "word ranges inside the source and do not "
     "overlap; word/retake cuts name exactly "
     "the words they remove, silence cuts "
     "remove no word, no cut edge clips a "
     "word, and output segments tile the piece "
     "accounting for every removed second"),
    ("steps", "every edit is one undoable "
     "step: seq increases by one, the "
     "before/after hash chain recomputes via "
     "txedit_step_hash, and the undo/redo "
     "cursor sits inside the step list"),
    ("nle", "interchange exports are a hashed "
     "mp4 plus FCPXML 1.10 at the output frame "
     "count and xmeml with an SRT sidecar "
     "hash, so the cut opens in a pro editor"),
    ("cutcheck", "the cut check is verified: "
     "frames equal output duration times fps, "
     "the hash matches the mp4, loudness is "
     "even, the aspect is a platform shape and "
     "no cut edge may clip a word"),
    ("totals", "totals are measured: words "
     "kept/removed, cuts by kind, removed "
     "seconds, steps, segments, frames, "
     "caption coverage with bounded chunks; "
     "probes {t_s, expect_word, "
     "expect_segment} verify output state, "
     "txedit_at is deterministic and hashed, "
     "out-of-range refused, and report, sheet, "
     "SVG, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
TXEDIT_STATUSES = ("completed", "failed")
TXEDIT_MAX_ITEMS = 65536
TXEDIT_CUT_KINDS = ("silence", "retake", "words")
TXEDIT_EXPORT_KINDS = ("mp4", "fcpxml", "xmeml")
TXEDIT_ASPECTS = ("9:16", "1:1", "4:5", "16:9")


def _txedit_num(value, what):
    what = "txedit " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def txedit_step_hash(prev_hash, seq, kind,
                     after_hash):
    """رابط سلسلة بصمة خطوة قابلة للتراجع
    (أول 16 حرفًا سداسيًا)."""
    payload = "|".join((str(prev_hash), str(seq),
                        str(kind), str(after_hash)))
    return hashlib.sha256(
        payload.encode()).hexdigest()[:16]


def _txedit_state(req, t_s):
    """حالة خرج محسوبة عند ``t_s``: إطار ومقطع
    نشط وزمن مصدر وكلمة وتعليق؛ مُجزّأة وحتمية."""
    seg = None
    for row in req["segments"]:
        if row["start_s"] <= t_s < row["end_s"]:
            seg = row
            break
    source_t = None
    word = None
    if seg is not None:
        source_t = round(seg["source_start_s"]
                         + (t_s - seg["start_s"]), 6)
        for row in req["words"]:
            if row["start_s"] <= source_t \
                    < row["end_s"]:
                word = row["text"]
                break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "segment": seg["id"] if seg else None,
             "source_t_s": source_t,
             "word": word, "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def txedit_compile(title, words, segments,
                   source=None, transcript=None,
                   cuts=None, steps=None, cursor=None,
                   exports=None, verification=None,
                   captions=None, probes=None,
                   duration_s=None, fps=24):
    """تجمّع عقد تحرير نص مفرّغ: مصدر محلي
    وتفريغ على مستوى الكلمة وقصّات صمت/إعادة/
    نطاقات كلمات ومقاطع خرج تحاسب عن الثواني
    المحذوفة وخطوات قابلة للتراجع وتصدير
    mp4/FCPXML/xmeml وفحص قصّ وتعليقات
    ومجسّات. ترفع ValueError على أشكال مشوّهة؛
    الانتهاكات الدلالية تهبط في ``stats``."""
    if not str(title or "").strip():
        raise ValueError("txedit title required")
    fps = _txedit_num(fps, "fps")
    if fps <= 0:
        raise ValueError(
            "txedit fps must be positive")
    for name, value in (("words", words),
                        ("segments", segments),
                        ("cuts", cuts),
                        ("steps", steps),
                        ("exports", exports),
                        ("captions", captions),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError(
                "txedit %s must be a list" % name)
        if isinstance(value, list) and len(
                value) > TXEDIT_MAX_ITEMS:
            raise ValueError(
                "txedit %s too large" % name)
    source_out = None
    bad_source = []
    source_duration = 0.0
    if not isinstance(source, dict) \
            or not source.get("local") \
            or not source.get("workspace_confined") \
            or not str(source.get("hash")
                       or "").strip():
        bad_source.append("source")
    else:
        try:
            source_duration = _txedit_num(
                source.get("duration_s"),
                "source duration_s")
        except Exception:
            bad_source.append("source")
        if source_duration <= 0:
            bad_source.append("source")
        else:
            source_out = {
                "local": True,
                "workspace_confined": True,
                "hash": source["hash"],
                "duration_s": source_duration}
    transcript_out = None
    bad_transcript = []
    if not isinstance(transcript, dict) \
            or not transcript.get("local") \
            or not str(transcript.get("engine")
                       or "").strip() \
            or not str(transcript.get("model_hash")
                       or "").strip():
        bad_transcript.append("transcript")
    else:
        transcript_out = {
            "local": True,
            "engine": transcript["engine"],
            "model_hash": transcript["model_hash"],
            "language": str(
                transcript.get("language") or "")}
    word_rows = []
    bad_words = []
    duplicate_words = []
    unlabelled = []
    seen = set()
    prev_end = 0.0
    for row in words or []:
        try:
            start = _txedit_num(row.get("start_s"),
                                "word start_s")
            end = _txedit_num(row.get("end_s"),
                              "word end_s")
        except Exception:
            bad_words.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id")
                           or "").strip() \
                or not str(row.get("text")
                           or "").strip() \
                or end <= start or start < prev_end \
                or (source_duration
                    and end > source_duration):
            bad_words.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row["id"] in seen:
            duplicate_words.append(row["id"])
            continue
        seen.add(row["id"])
        prev_end = end
        if not str(row.get("speaker")
                   or "").strip():
            unlabelled.append(row["id"])
        word_rows.append({
            "id": row["id"], "text": row["text"],
            "start_s": start, "end_s": end,
            "speaker": str(row.get("speaker") or "")})
    cut_rows = []
    bad_cuts = []
    cut_word_mismatch = []
    removed_word_ids = set()
    removed_s = 0.0
    cuts_by_kind = {k: 0 for k in TXEDIT_CUT_KINDS}
    prev_end = 0.0
    dict_cuts = [r for r in (cuts or [])
                 if isinstance(r, dict)]
    dict_cuts.sort(key=lambda r: r.get("start_s") or 0)
    for row in dict_cuts:
        try:
            start = _txedit_num(row.get("start_s"),
                                "cut start_s")
            end = _txedit_num(row.get("end_s"),
                              "cut end_s")
        except Exception:
            bad_cuts.append(str(row.get("id")))
            continue
        if row.get("kind") not in TXEDIT_CUT_KINDS \
                or end <= start or start < prev_end \
                or (source_duration
                    and end > source_duration):
            bad_cuts.append(str(row.get("id")))
            continue
        inside = [w["id"] for w in word_rows
                  if w["start_s"] >= start - 1e-6
                  and w["end_s"] <= end + 1e-6]
        clipped = [w["id"] for w in word_rows
                   if w["start_s"] < end - 1e-6
                   and w["end_s"] > start + 1e-6
                   and w["id"] not in inside]
        declared = list(row.get("word_ids") or [])
        if clipped \
                or (row["kind"] == "silence"
                    and (inside or declared)) \
                or (row["kind"] != "silence"
                    and sorted(declared)
                    != sorted(inside)):
            cut_word_mismatch.append(
                str(row.get("id")))
        prev_end = end
        removed_s += end - start
        removed_word_ids.update(inside)
        cuts_by_kind[row["kind"]] += 1
        cut_rows.append({
            "id": str(row.get("id") or ""),
            "kind": row["kind"], "start_s": start,
            "end_s": end, "word_ids": declared})
    seg_rows = []
    bad_segments = []
    duplicate_segments = []
    seen = set()
    for row in segments or []:
        try:
            start = _txedit_num(row.get("start_s"),
                                "segment start_s")
            end = _txedit_num(row.get("end_s"),
                              "segment end_s")
            s_start = _txedit_num(
                row.get("source_start_s"),
                "segment source_start_s")
            s_end = _txedit_num(
                row.get("source_end_s"),
                "segment source_end_s")
        except Exception:
            bad_segments.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id")
                           or "").strip() \
                or end <= start or s_end <= s_start \
                or abs((end - start)
                       - (s_end - s_start)) > 1e-6 \
                or (source_duration
                    and s_end > source_duration):
            bad_segments.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row["id"] in seen:
            duplicate_segments.append(row["id"])
            continue
        seen.add(row["id"])
        seg_rows.append({
            "id": row["id"], "start_s": start,
            "end_s": end, "source_start_s": s_start,
            "source_end_s": s_end})
    seg_rows.sort(key=lambda r: r["start_s"])
    if duration_s is not None:
        duration = _txedit_num(duration_s,
                               "duration_s")
    else:
        duration = max(
            [r["end_s"] for r in seg_rows],
            default=0.0)
    if duration <= 0:
        raise ValueError(
            "txedit duration_s must be positive")
    tiling = []
    cursor_s = 0.0
    for r in seg_rows:
        if abs(r["start_s"] - cursor_s) > 1e-6:
            tiling.append(r["id"])
        cursor_s = r["end_s"]
    if seg_rows and abs(cursor_s - duration) > 1e-6:
        tiling.append("end")
    accounted = []
    if source_duration and abs(
            duration
            - (source_duration - removed_s)) > 1e-6:
        accounted.append("duration")
    step_rows = []
    bad_steps = []
    chain_breaks = []
    not_undoable = []
    prev_hash = str(source.get("hash")) \
        if isinstance(source, dict) else "genesis"
    expect_seq = 1
    for row in steps or []:
        if not isinstance(row, dict) \
                or not str(row.get("kind")
                           or "").strip() \
                or not str(row.get("after_hash")
                           or "").strip():
            bad_steps.append(
                str(row.get("seq"))
                if isinstance(row, dict)
                else repr(row))
            continue
        seq = row.get("seq")
        if seq != expect_seq:
            bad_steps.append(str(seq))
        expect_seq = (seq + 1) \
            if isinstance(seq, int) \
            else expect_seq + 1
        if not row.get("undoable"):
            not_undoable.append(str(seq))
        want = txedit_step_hash(
            prev_hash, seq, row["kind"],
            row["after_hash"])
        if row.get("before_hash") != prev_hash \
                or row.get("hash") != want:
            chain_breaks.append(str(seq))
        prev_hash = str(row.get("hash") or want)
        step_rows.append({
            "seq": seq, "kind": row["kind"],
            "summary": str(row.get("summary") or ""),
            "undoable": bool(row.get("undoable")),
            "before_hash": str(
                row.get("before_hash") or ""),
            "after_hash": row["after_hash"],
            "hash": str(row.get("hash") or "")})
    cursor_out = len(step_rows) \
        if cursor is None else cursor
    bad_cursor = []
    if not isinstance(cursor_out, int) \
            or isinstance(cursor_out, bool) \
            or cursor_out < 0 \
            or cursor_out > len(step_rows):
        bad_cursor.append("cursor")
        cursor_out = len(step_rows)
    frames = int(round(duration * fps))
    export_rows = []
    bad_exports = []
    for row in exports or []:
        if not isinstance(row, dict) \
                or row.get("kind") \
                not in TXEDIT_EXPORT_KINDS \
                or not str(row.get("hash")
                           or "").strip() \
                or (row["kind"] == "fcpxml"
                    and (str(row.get("version"))
                         != "1.10"
                         or row.get("frames")
                         != frames)) \
                or (row["kind"] == "xmeml"
                    and not str(row.get("srt_hash")
                                or "").strip()) \
                or (row["kind"] == "mp4"
                    and row.get("fps") != fps):
            bad_exports.append(
                str(row.get("kind"))
                if isinstance(row, dict)
                else repr(row))
            continue
        export_rows.append({
            "kind": row["kind"], "hash": row["hash"],
            "version": str(row.get("version") or ""),
            "frames": row.get("frames"),
            "fps": row.get("fps"),
            "srt_hash": str(
                row.get("srt_hash") or "")})
    export_kinds = [r["kind"] for r in export_rows]
    mp4 = None
    for r in export_rows:
        if r["kind"] == "mp4":
            mp4 = r
            break
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames \
            or mp4 is None \
            or verification.get("hash") != mp4["hash"] \
            or verification.get("aspect") \
            not in TXEDIT_ASPECTS \
            or verification.get("cut_flags") != 0 \
            or not isinstance(
                verification.get("loudness_lufs"),
                (int, float)) \
            or not -16.0 \
            <= verification["loudness_lufs"] <= -13.0:
        bad_verification.append("verification")
    caption_rows = []
    big_chunks = []
    fast_captions = []
    timeline_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            timeline_outside.append(repr(row))
            continue
        try:
            start = _txedit_num(row.get("start_s"),
                                "caption start_s")
            end = _txedit_num(row.get("end_s"),
                              "caption end_s")
        except Exception:
            timeline_outside.append(
                str(row.get("text")))
            continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 \
                or end > duration \
                or not text.strip():
            timeline_outside.append(text[:24])
            continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) \
                / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start,
                             "end_s": end,
                             "text": text})
    coverage = min(covered / duration, 1.0) \
        if duration else 0.0
    probe_rows = []
    probe_unknown = []
    probe_mismatches = []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row))
            continue
        try:
            t_s = _txedit_num(row.get("t_s"),
                              "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s")))
            continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s))
            continue
        state = _txedit_state(
            {"segments": seg_rows, "words": word_rows,
             "captions": caption_rows, "fps": fps},
            t_s)
        passed = (row.get("expect_word") is None
                  or row["expect_word"]
                  == state["word"]) and \
            (row.get("expect_segment") is None
             or row["expect_segment"]
             == state["segment"])
        if not passed:
            probe_mismatches.append(
                [t_s, row.get("expect_word"),
                 state["word"],
                 row.get("expect_segment"),
                 state["segment"]])
        probe_rows.append({
            "t_s": t_s,
            "expect_word": row.get("expect_word"),
            "expect_segment":
                row.get("expect_segment"),
            "word": state["word"],
            "segment": state["segment"],
            "passed": passed})
    stats = {
        "words": len(word_rows),
        "words_removed": len(removed_word_ids),
        "words_kept": len(word_rows)
        - len(removed_word_ids),
        "cuts": len(cut_rows),
        "cuts_by_kind": cuts_by_kind,
        "removed_s": round(removed_s, 6),
        "segments": len(seg_rows),
        "steps": len(step_rows),
        "cursor": cursor_out,
        "can_undo": cursor_out > 0,
        "can_redo": cursor_out < len(step_rows),
        "exports": len(export_rows),
        "export_kinds": export_kinds,
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "source_duration_s": source_duration,
        "head_hash": prev_hash,
        "bad_source": bad_source,
        "bad_transcript": bad_transcript,
        "bad_words": bad_words,
        "duplicate_words": duplicate_words,
        "bad_cuts": bad_cuts,
        "cut_word_mismatch": cut_word_mismatch,
        "bad_segments": bad_segments,
        "duplicate_segments": duplicate_segments,
        "tiling": tiling,
        "accounted": accounted,
        "bad_steps": bad_steps,
        "chain_breaks": chain_breaks,
        "not_undoable": not_undoable,
        "bad_cursor": bad_cursor,
        "bad_exports": bad_exports,
        "missing_mp4": "mp4" not in export_kinds,
        "missing_fcpxml":
            "fcpxml" not in export_kinds,
        "bad_verification": bad_verification,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled}
    stats["ship_ready"] = not any((
        bad_source, bad_transcript, bad_words,
        duplicate_words, bad_cuts,
        cut_word_mismatch, bad_segments,
        duplicate_segments, tiling, accounted,
        bad_steps, chain_breaks, not_undoable,
        bad_cursor, bad_exports,
        stats["missing_mp4"],
        stats["missing_fcpxml"], bad_verification,
        big_chunks, timeline_outside, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "source": source_out,
           "transcript": transcript_out,
           "words": word_rows, "cuts": cut_rows,
           "segments": seg_rows, "steps": step_rows,
           "cursor": cursor_out,
           "exports": export_rows,
           "verification": dict(verification)
           if isinstance(verification, dict)
           else None,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def txedit_at(title, words, segments, t_s, **kwargs):
    """حالة خرج عند ``t_s``؛ خارج المدى يُرفض."""
    req = txedit_compile(title, words, segments,
                         **kwargs)
    t_s = _txedit_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "txedit t_s %r outside the piece"
            % (t_s,))
    return _txedit_state(req, t_s)


def txedit_png_bytes(title, words, segments,
                     **kwargs):
    """ورقة مقاطع وتعليقات بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = txedit_compile(title, words, segments,
                         **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16),
              "txedit %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140)]
    for label, items, y in (
            ("segments", req["segments"], 50),
            ("captions", req["captions"], 100)):
        draw.text((30, y + 5), label,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for i, r in enumerate(items):
            x0 = 150 + 610 * r["start_s"] / total
            x1 = 150 + 610 * r["end_s"] / total
            draw.rectangle(
                [x0, y + 3, max(x1, x0 + 2), y + 23],
                fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text(
                    (x0 + 3, y + 6),
                    str(r.get("id") or r["text"])[:12],
                    fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 170),
              "words %d kept %d removed %d "
              "cuts %d steps %d"
              % (st["words"], st["words_kept"],
                 st["words_removed"], st["cuts"],
                 st["steps"]),
              fill=(180, 240, 200))
    draw.text((30, 200),
              "segments %d frames %d captions "
              "%.0f%% exports %s"
              % (st["segments"], req["frames"],
                 100 * st["caption_coverage"],
                 ",".join(st["export_kinds"])),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def txedit_svg_text(title, words, segments,
                    **kwargs):
    """أشرطة مقاطع وتعليقات SVG."""
    req = txedit_compile(title, words, segments,
                         **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["segments"], "#35a58c"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18,
                   r.get("id") or r["text"][:12]))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">txedit %s: %d cuts, '
        '%d steps, captions %.0f%%</text>'
        % (req["title"], st["cuts"], st["steps"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def txedit_chapters_text(title, words, segments,
                         **kwargs):
    req = txedit_compile(title, words, segments,
                         **kwargs)
    lines = ["# txedit chapters: %s" % req["title"]]
    for r in req["segments"]:
        lines.append("%.3f %s source %.3f-%.3f"
                     % (r["start_s"], r["id"],
                        r["source_start_s"],
                        r["source_end_s"]))
    return "\n".join(lines) + "\n"


def txedit_manifest_text(title, words, segments,
                         **kwargs):
    req = txedit_compile(title, words, segments,
                         **kwargs)
    st = req["stats"]
    lines = ["txedit manifest: %s" % req["title"],
             "words: %d kept: %d removed: %d "
             "cuts: %d steps: %d segments: %d"
             % (st["words"], st["words_kept"],
                st["words_removed"], st["cuts"],
                st["steps"], st["segments"]),
             "removed_s: %.3f head: %s"
             % (st["removed_s"], st["head_hash"]),
             "sha256: %s" % req["sha256"]]
    for r in req["steps"]:
        lines.append("step %s %s %s"
                     % (r["seq"], r["kind"],
                        r["hash"]))
    for r in req["exports"]:
        lines.append("export %s %s"
                     % (r["kind"], r["hash"]))
    return "\n".join(lines) + "\n"


def txedit_export_json_text(title, words, segments,
                            **kwargs):
    req = txedit_compile(title, words, segments,
                         **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def txedit_export_csv_text(title, words, segments,
                           **kwargs):
    req = txedit_compile(title, words, segments,
                         **kwargs)
    lines = ["seq,kind,undoable,hash"]
    for r in req["steps"]:
        lines.append("%s,%s,%s,%s"
                     % (r["seq"], r["kind"],
                        r["undoable"], r["hash"]))
    return "\n".join(lines) + "\n"


def _txedit_kwargs(d):
    return {"source": d.get("source"),
            "transcript": d.get("transcript"),
            "cuts": d.get("cuts"),
            "steps": d.get("steps"),
            "cursor": d.get("cursor"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"),
            "probes": d.get("probes"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24)}


def _txedit_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("txedit-board-undeclared", "error",
            "transcript edit name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("txedit-licence", "error",
            "licence %r is not contract-only "
            "(MakeMyClip/editor, MIT per listing; "
            "transcript-edit contract; house "
            "pattern contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = txedit_compile(
            d.get("title"), d.get("words"),
            d.get("segments"), **_txedit_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("txedit-invalid-input", "error", str(exc),
            "declare a transcript edit the "
            "compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"words": st["words"],
                 "words_kept": st["words_kept"],
                 "words_removed":
                     st["words_removed"],
                 "cuts": st["cuts"],
                 "cuts_by_kind": st["cuts_by_kind"],
                 "removed_s": st["removed_s"],
                 "steps": st["steps"],
                 "segments": st["segments"],
                 "frames": proof["frames"],
                 "export_kinds": st["export_kinds"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("txedit-bad-source", st["bad_source"],
             "source not local/confined/hashed",
             "keep media local in the workspace",
             "declared"),
            ("txedit-bad-transcript",
             st["bad_transcript"],
             "transcript not local with "
             "engine/model hash",
             "transcribe locally and declare "
             "the model", "transcript"),
            ("txedit-bad-word",
             st["bad_words"]
             or st["duplicate_words"],
             "bad/duplicate words %s"
             % (st["bad_words"]
                + st["duplicate_words"],),
             "unique ordered words inside "
             "the source", "transcript"),
            ("txedit-bad-cut", st["bad_cuts"],
             "bad cuts %s" % (st["bad_cuts"],),
             "silence/retake/words cuts inside "
             "the source", "cuts"),
            ("txedit-cut-word-mismatch",
             st["cut_word_mismatch"],
             "cuts naming the wrong words or "
             "clipping one %s"
             % (st["cut_word_mismatch"],),
             "name exactly the removed words; "
             "never clip a word", "cuts"),
            ("txedit-bad-segment",
             st["bad_segments"]
             or st["duplicate_segments"],
             "bad/duplicate segments %s"
             % (st["bad_segments"]
                + st["duplicate_segments"],),
             "segments keep source length", "cuts"),
            ("txedit-tiling", st["tiling"],
             "segments do not tile: %s"
             % (st["tiling"],),
             "tile the output without gaps", "cuts"),
            ("txedit-unaccounted", st["accounted"],
             "output duration is not source "
             "minus removed seconds",
             "account for every removed second",
             "cuts"),
            ("txedit-bad-step", st["bad_steps"],
             "bad steps %s" % (st["bad_steps"],),
             "seq +1 with kind and after hash",
             "steps"),
            ("txedit-chain-break",
             st["chain_breaks"],
             "step hash chain breaks at %s"
             % (st["chain_breaks"],),
             "recompute the undoable step chain",
             "steps"),
            ("txedit-not-undoable",
             st["not_undoable"],
             "steps that cannot be undone %s"
             % (st["not_undoable"],),
             "every edit is one undoable step",
             "steps"),
            ("txedit-bad-cursor", st["bad_cursor"],
             "undo/redo cursor outside the steps",
             "keep the cursor inside the "
             "step list", "steps"),
            ("txedit-bad-export", st["bad_exports"],
             "bad exports %s"
             % (st["bad_exports"],),
             "mp4 at fps, FCPXML 1.10 at frame "
             "count, xmeml with SRT", "nle"),
            ("txedit-missing-mp4",
             st["missing_mp4"], "no mp4 export",
             "export the rendered mp4", "nle"),
            ("txedit-missing-fcpxml",
             st["missing_fcpxml"],
             "no FCPXML export",
             "export FCPXML for the pro editor",
             "nle"),
            ("txedit-unverified-cut",
             st["bad_verification"],
             "cut check not verified "
             "(frames/hash/loudness/aspect/flags)",
             "verify the cut before shipping",
             "cutcheck"),
            ("txedit-big-caption", st["big_chunks"],
             "caption chunks over 42 chars %s"
             % (st["big_chunks"],),
             "bound caption chunks", "totals"),
            ("txedit-caption-outside",
             st["timeline_outside"],
             "captions outside the piece %s"
             % (st["timeline_outside"],),
             "keep captions inside the piece",
             "totals"),
            ("txedit-probe-unknown",
             st["probe_unknown"],
             "probes outside the piece %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "totals"),
            ("txedit-probe-mismatch",
             st["probe_mismatches"],
             "probe mismatches %s"
             % (st["probe_mismatches"],),
             "fix the edit or the probe",
             "totals"),
        )
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("txedit-caption-coverage", "error",
                "captions cover only %.0f%% of "
                "the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "totals")
        if st["unlabelled"]:
            add("txedit-unlabelled", "warning",
                "words without a speaker %s"
                % (st["unlabelled"],),
                "label every speaker", "transcript")
        if st["fast_captions"]:
            add("txedit-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("txedit-rendered-mismatch",
                    "error",
                    "rendered txedit compile "
                    "differs from txedit_compile "
                    "output",
                    "ship txedit_compile(...) "
                    "verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in TXEDIT_STATUSES:
        add("txedit-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("txedit-output-failed", "error",
            "txedit marked failed",
            "recompile the transcript edit; "
            "do not ship", "declared")
    return findings, complete, verified, facts


def _txedit_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'txedit', raw, accepted, errors_first=True)


def _txedit_evaluate(d):
    return _gate_evaluate(_txedit_raw_findings,
                          _txedit_apply_accepted, d)


def _txedit_normalise(d):
    return _gate_normalise(
        d, 'txedit',
        ('board', 'licence', 'title', 'words',
         'segments'),
        _txedit_kwargs)


def txedit_plan(d):
    """تخطّط بوابة txedit. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "words", "segments", "source", "transcript",
    "cuts", "steps", "cursor", "exports",
    "verification", "captions", "probes",
    "duration_s", "fps", "rendered":
    <txedit_compile output>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("txedit", _txedit_normalise,
                      _txedit_evaluate, d)


def txedit_check(plan):
    """تتحقق من قاموس :func:`txedit_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("txedit", "a",
                       _txedit_evaluate,
                       txedit_coverage, plan)


def txedit_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(txedit_check, txedit_text,
                        plan)


txedit_text = _gate_text_fn("txedit",
    txedit_check, doc='ملخص سطر واحد + سطر لكل نتيجة.')


def txedit_coverage():
    """ضمانات txedit السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد تحرير النص المفرّغ المعلن بنفسها (تفريغ
    محلي على مستوى الكلمة، قصّ نطاقات كلمات/
    صمت/إعادة، مقاطع محاسبة، سلسلة خطوات قابلة
    للتراجع، تصدير mp4/FCPXML/xmeml، فحص قصّ،
    تعليقات)؛ مضيف MakeMyClip/editor (MIT per
    listing، عقد فقط) ووكيله ومحرك التفريغ
    يبقون خارجًا."""
    return _gate_coverage(
        TXEDIT_GUARANTEES,
        [('declared', 'covered',
          'local confined source, '
          'contract-only licence'),
         ('transcript', 'covered',
          'local word-level transcript, '
          'ordered words'),
         ('cuts', 'covered',
          'word/silence/retake cuts, '
          'accounted segments'),
         ('steps', 'covered',
          'undoable step hash chain, cursor'),
         ('nle', 'covered',
          'mp4 plus FCPXML 1.10 and xmeml/SRT'),
         ('cutcheck', 'covered',
          'frames, hash, loudness, aspect, '
          'no clipped word'),
         ('totals', 'covered',
          'captions, probes, hashed state')])


def _handler(payload):
    """حكم film.txedit على حزمة معلنة.

    بحمولة فيها title وwords وsegments بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "txedit needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("words") is None \
                or bundle.get("segments") is None:
            raise ValueError(
                "txedit needs rendered, or "
                "title+words+segments")
        bundle["rendered"] = txedit_compile(
            bundle["title"], bundle["words"],
            bundle["segments"],
            **_txedit_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = txedit_report(txedit_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد تحرير النص المفرّغ وتصدير "
        "NLE: مصدر محلي محصور ومبصوم، وتفريغ "
        "محلي على مستوى الكلمة بمحرك وبصمة "
        "نموذج، وقصّ صمت وإعادة ونطاقات كلمات "
        "يسمّي الكلمات المزالة بالضبط ولا يقصّ "
        "كلمة، ومقاطع خرج تبلط القطعة وتحاسب "
        "عن كل ثانية محذوفة، وكل تعديل خطوة "
        "قابلة للتراجع بسلسلة بصمات ومؤشر "
        "تراجع وإعادة، وتصدير MP4 وFCPXML "
        "1.10 وxmeml ببصمة SRT، وفحص قصّ "
        "متحقق بالإطارات والبصمة والجهارة "
        "والمقاس، ومجسات كلمة ومقطع عند زمن "
        "تتحقق ضد المحسوب، وورقة PNG وأشرطة "
        "SVG وفصول وبيان وتصدير JSON وCSV "
        "قبل الشحن (txedit transcript editing "
        "word cuts silence retake undoable "
        "steps FCPXML xmeml NLE export cut "
        "check captions probes ship auditable "
        "MakeMyClip editor)",
        "board{name}, licence, title, words, "
        "segments, source?, transcript?, cuts?, "
        "steps?, cursor?, exports?, "
        "verification?, captions?, probes?, "
        "duration_s?, fps?, "
        "rendered? | title+words+segments, "
        "accepted?"),
}
