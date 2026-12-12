"""بوابة عقد ريل الرأس المتكلم المحلي (film.talkhead).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``talkhead`` في القلم الحي: مأخذ مصدر محلي
بلا مساس ببصمة وأبعاد، والسحابة أو الرفع أو تعديل
المصدر يحظران؛ كلمات نص مفرّغ موقّتة مرتبة بلا
تداخل داخل مدة المصدر وبثقة 0..1، والتداخل أو
الخارج يحظران والثقة المنخفضة تحذّر؛ مديات إزالة
صمت وحشو مقاسة لا تتداخل مع كلام محفوظ إلا
بإعلان، ومقاطع محفوظة تبلط الخرج بمدة وضغط
محسوبين، ومجسّات {t_s, expect_segment,
expect_word} تُتحقق ضد خط الخرج، وحالة أي زمن
حتمية ومُجزّأة؛ قص وجه 9:16 داخل إطار المصدر
والوجه داخل القص وهوامش أمان؛ قطع تعليقات تُبنى
من الكلمات المحفوظة بتغطية وسرعة مقاستين؛ جهارة
مقاسة ضد هدف معلن ضمن سماح، وتصدير mp4 مطلوب
بمعدل القطعة. نموذج wrg32786/aigent-talking-head
مدروس منها (Apache-2.0 حسب الإدراج كما دوّن
القلم؛ عقد فقط، المضيف خارجًا) — لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن محرر المضيف أو
تفريغه أو تصييره أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث talkhead وaigent في white_rose لم يجد
شيئًا): ``film.talkingcut`` قص بقواعد كلام،
و``film.cutlist`` قائمة قص غير مدمّرة،
و``film.bestcut`` اختيار أفضل لحظات،
و``film.editrun`` جولة تحرير مرحلية،
و``film.wordsync`` مزامنة توقيت كلمات،
و``film.liveface`` تتبع وجه حي؛ لا شيء قبلها
جمّع عقد الرأس المتكلم المحلي كاملًا: مصدر بلا
مساس وكلمات موقّتة وإزالة صمت وحشو ومقاطع
تبلط الخرج وإعادة تأطير وجه عمودية وقطع
تعليقات وجهارة مقاسة في عقد واحد.

- :func:`talkhead_compile` تجميع العقد.
- :func:`talkhead_at` حالة الخرج عند زمن.
- :func:`talkhead_export_json_text` تصدير JSON.
- :func:`talkhead_export_csv_text` تصدير CSV.
- :func:`talkhead_png_bytes` ورقة ريل PNG.
- :func:`talkhead_svg_text` أشرطة مقاطع SVG.
- :func:`talkhead_chapters_text` فصول المقاطع.
- :func:`talkhead_manifest_text` بيان الريل.
- البوابة ``talkhead_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, source, words, duration_s, fps, removals,
  segments, reframe, captions, loudness, exports,
  probes, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف wrg32786/aigent-talking-head
(Apache-2.0 حسب الإدراج، عقد فقط) ومحرره
وتفريغه وتصييره وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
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

CAPABILITY = "film.talkhead"

TALKHEAD_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(wrg32786/aigent-talking-head, Apache-2.0 per "
     "listing; local talking-head reel editor -- "
     "house pattern contract-only, host outside, no "
     "code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("source", "the source take declares id, label "
     "and hash and stays untouched and local-only: "
     "a cloud or uploading source, or a modified "
     "source hash, blocks"),
    ("transcript", "transcript words declare text "
     "with sorted, non-overlapping timings inside "
     "the source duration and confidence in 0..1; "
     "overlap, unsorted or outside words block and "
     "low-confidence words warn"),
    ("cuts", "silence/filler removal spans are "
     "measured; a removal overlapping kept speech "
     "blocks unless declared, kept segments tile "
     "the output with computed output duration and "
     "compression, and probes {t_s, expect_segment, "
     "expect_word} verify the output timeline, "
     "talkhead_at is deterministic and hashed, "
     "out-of-range refused"),
    ("reframe", "the face crop for vertical export "
     "is a 9:16 crop inside the source frame with "
     "the face box inside the crop; a crop outside "
     "the frame, a wrong aspect or a face outside "
     "the crop blocks and tight safe margins warn"),
    ("captions", "caption chunks are built from "
     "the kept words (or declared on the output "
     "timeline) with bounded words/chars per chunk; "
     "coverage under half the output blocks and "
     "over 4 words/s warns"),
    ("totals", "totals are measured: words, "
     "removals, segments, output duration, "
     "compression and caption coverage; loudness "
     "measured against the declared target (e.g. "
     "-14 LUFS) within tolerance, exports declare "
     "a required mp4 at the piece fps, and report, "
     "sheet, SVG, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
TALKHEAD_STATUSES = ("completed", "failed")
TALKHEAD_MAX_ITEMS = 65536
TALKHEAD_REMOVAL_KINDS = ("silence", "filler",
                          "retake", "other")
TALKHEAD_EXPORT_KINDS = ("mp4", "mov", "srt", "vtt",
                         "wav", "other")


def _talkhead_num(value, what):
    what = "talkhead " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _union(spans):
    total, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                total += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        total += cur[1] - cur[0]
    return total


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _talkhead_overlap(a_start, a_end, b_start, b_end):
    return max(0.0, min(a_end, b_end)
               - max(a_start, b_start))


def _talkhead_state(req, t_s):
    """Computed output state at ``t_s`` (output
    timeline): frame, kept segment, mapped source
    time, word and caption chunk on screen, crop;
    hashed, deterministic."""
    import hashlib as _hashlib
    import json as _json
    segment = None
    source_t = None
    for row in req["segments"]:
        if row["output_start_s"] <= t_s \
                < row["output_end_s"]:
            segment = row["id"]
            source_t = round(
                row["start_s"]
                + (t_s - row["output_start_s"]), 6)
            break
    word = None
    for row in req["words"]:
        if row["output_start_s"] is not None \
                and row["output_start_s"] <= t_s \
                < row["output_end_s"]:
            word = row["text"]
            break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "segment": segment,
             "source_t_s": source_t,
             "word": word, "caption": caption,
             "crop": req["reframe"]["crop"]}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def talkhead_compile(title, source, words,
                     duration_s=None, fps=30,
                     removals=None, segments=None,
                     reframe=None, captions=None,
                     loudness=None, exports=None,
                     probes=None):
    """Compile a local talking-head reel contract:
    an untouched local-only source take, timed
    transcript words, silence/filler removals, kept
    segments tiling the output, a 9:16 face
    crop/reframe, caption chunks from the kept
    words, a measured loudness target and declared
    exports. Distinct from talkingcut, cutlist,
    bestcut, editrun, wordsync and liveface (see
    the gate header)."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("talkhead title required")
    fps = _talkhead_num(fps, "fps")
    for name, value in (("words", words),
                        ("removals", removals),
                        ("segments", segments),
                        ("captions", captions),
                        ("exports", exports),
                        ("probes", probes)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > TALKHEAD_MAX_ITEMS):
            raise ValueError("talkhead %s must be a list"
                             % name)
    if not isinstance(source, dict):
        raise ValueError("talkhead source must be a dict")
    duration = 0.0 if duration_s is None else round(
        _talkhead_num(duration_s, "duration_s"), 6)
    src_w = _talkhead_num(source.get("width", 0),
                          "source width")
    src_h = _talkhead_num(source.get("height", 0),
                          "source height")
    source_row = {
        "id": str(source.get("id") or ""),
        "label": str(source.get("label") or ""),
        "hash": str(source.get("hash") or ""),
        "width": src_w, "height": src_h,
        "local_only": bool(source.get("local_only")),
        "cloud": bool(source.get("cloud")),
        "uploading": bool(source.get("uploading")),
        "untouched": bool(
            source.get("untouched", True))
        and not bool(source.get("modified"))}
    bad_source = []
    if not source_row["id"] or not source_row["hash"] \
            or src_w <= 0 or src_h <= 0:
        bad_source.append(source_row["id"] or "?")
    cloud_blocking = bool(
        not source_row["local_only"]
        or source_row["cloud"]
        or source_row["uploading"]
        or not source_row["untouched"])
    removal_rows, bad_removals = [], []
    for item in removals or []:
        if not isinstance(item, dict):
            raise ValueError(
                "talkhead removal must be a dict")
        rid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        start = round(_talkhead_num(
            item.get("start_s", 0.0),
            "removal start_s"), 6)
        end = round(_talkhead_num(
            item.get("end_s", 0.0),
            "removal end_s"), 6)
        if not rid or kind not in TALKHEAD_REMOVAL_KINDS \
                or end <= start or start < 0 \
                or (duration and end > duration):
            bad_removals.append(rid or "?")
        removal_rows.append({
            "id": rid,
            "label": str(item.get("label") or ""),
            "kind": kind, "start_s": start,
            "end_s": end,
            "declared_overlap": bool(
                item.get("declared_overlap"))})
    removal_rows.sort(key=lambda r: r["start_s"])
    segment_rows, bad_segments = [], []
    declared = segments is not None
    raw_segments = list(segments or [])
    if not declared and duration > 0:
        cursor = 0.0
        for row in removal_rows:
            if row["start_s"] > cursor:
                raw_segments.append({
                    "id": "keep-%d"
                    % (len(raw_segments) + 1),
                    "label": "kept",
                    "start_s": cursor,
                    "end_s": row["start_s"]})
            cursor = max(cursor, row["end_s"])
        if cursor < duration:
            raw_segments.append({
                "id": "keep-%d"
                % (len(raw_segments) + 1),
                "label": "kept", "start_s": cursor,
                "end_s": duration})
    output_cursor = 0.0
    prev_end = None
    for item in raw_segments:
        if not isinstance(item, dict):
            raise ValueError(
                "talkhead segment must be a dict")
        sid = str(item.get("id") or "")
        start = round(_talkhead_num(
            item.get("start_s", 0.0),
            "segment start_s"), 6)
        end = round(_talkhead_num(
            item.get("end_s", 0.0),
            "segment end_s"), 6)
        if not sid or end <= start or start < 0 \
                or (duration and end > duration) \
                or (prev_end is not None
                    and start < prev_end):
            bad_segments.append(sid or "?")
        span = max(end - start, 0.0)
        segment_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "start_s": start, "end_s": end,
            "output_start_s": round(output_cursor, 6),
            "output_end_s": round(
                output_cursor + span, 6)})
        output_cursor += span
        prev_end = max(prev_end or end, end)
    output_duration = round(output_cursor, 6)
    word_rows, bad_words, low_confidence = [], [], []
    prev_start = None
    prev_word_end = None
    for item in words or []:
        if not isinstance(item, dict):
            raise ValueError(
                "talkhead word must be a dict")
        text = str(item.get("text") or "")
        start = round(_talkhead_num(
            item.get("start_s"), "word start_s"), 6)
        end = round(_talkhead_num(
            item.get("end_s"), "word end_s"), 6)
        conf = _talkhead_num(
            item.get("confidence", 1.0),
            "word confidence")
        if not text or end <= start or start < 0 \
                or (duration and end > duration) \
                or conf < 0 or conf > 1 \
                or (prev_start is not None
                    and start < prev_start) \
                or (prev_word_end is not None
                    and start < prev_word_end):
            bad_words.append(text or "?")
        if conf < 0.6:
            low_confidence.append(text or "?")
        seg = None
        for row in segment_rows:
            if row["start_s"] <= start \
                    and end <= row["end_s"]:
                seg = row
                break
        out_start = out_end = None
        if seg is not None:
            out_start = round(
                seg["output_start_s"]
                + (start - seg["start_s"]), 6)
            out_end = round(
                seg["output_start_s"]
                + (end - seg["start_s"]), 6)
        word_rows.append({
            "text": text, "start_s": start,
            "end_s": end,
            "confidence": round(conf, 6),
            "segment": seg["id"] if seg else None,
            "output_start_s": out_start,
            "output_end_s": out_end})
        prev_start = start
        prev_word_end = max(prev_word_end or end, end)
    kept_words = [r for r in word_rows
                  if r["segment"] is not None]
    removal_speech = []
    for row in removal_rows:
        for word in kept_words:
            if _talkhead_overlap(
                    row["start_s"], row["end_s"],
                    word["start_s"],
                    word["end_s"]) > 0 \
                    and not row["declared_overlap"]:
                removal_speech.append(row["id"] or "?")
                break
    segment_removal = []
    for seg in segment_rows:
        for row in removal_rows:
            if _talkhead_overlap(
                    seg["start_s"], seg["end_s"],
                    row["start_s"], row["end_s"]) > 0 \
                    and not row["declared_overlap"]:
                segment_removal.append(seg["id"] or "?")
                break

    def _union(spans):
        total, cur = 0.0, None
        for start, end in sorted(spans):
            if end <= start:
                continue
            if cur is None or start > cur[1]:
                if cur is not None:
                    total += cur[1] - cur[0]
                cur = [start, end]
            else:
                cur[1] = max(cur[1], end)
        if cur is not None:
            total += cur[1] - cur[0]
        return total

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    removed_s = round(_union(
        [(r["start_s"], r["end_s"])
         for r in removal_rows]), 6)
    reframe = reframe or {}
    if not isinstance(reframe, dict):
        raise ValueError(
            "talkhead reframe must be a dict")
    crop_in = reframe.get("crop") or {}
    face_in = reframe.get("face") or {}
    if not isinstance(crop_in, dict) \
            or not isinstance(face_in, dict):
        raise ValueError(
            "talkhead crop/face must be dicts")

    def _box(box, what):
        return {
            "x": _talkhead_num(box.get("x", 0),
                               what + " x"),
            "y": _talkhead_num(box.get("y", 0),
                               what + " y"),
            "w": _talkhead_num(box.get("w", 0),
                               what + " w"),
            "h": _talkhead_num(box.get("h", 0),
                               what + " h")}

    crop = _box(crop_in, "crop")
    face = _box(face_in, "face")
    margin = _talkhead_num(
        reframe.get("safe_margin_px", 40),
        "safe_margin_px")
    crop_aspect = round(crop["w"] / crop["h"], 6) \
        if crop["h"] > 0 else 0.0
    bad_reframe = []
    if crop["w"] <= 0 or crop["h"] <= 0 \
            or crop["x"] < 0 or crop["y"] < 0 \
            or crop["x"] + crop["w"] > src_w \
            or crop["y"] + crop["h"] > src_h \
            or abs(crop_aspect - 9.0 / 16.0) > 0.02:
        bad_reframe.append("crop")
    face_margins = {
        "left": round(face["x"] - crop["x"], 6),
        "top": round(face["y"] - crop["y"], 6),
        "right": round(crop["x"] + crop["w"]
                       - (face["x"] + face["w"]), 6),
        "bottom": round(crop["y"] + crop["h"]
                        - (face["y"] + face["h"]), 6)}
    if face["w"] <= 0 or face["h"] <= 0 \
            or min(face_margins.values()) < 0:
        bad_reframe.append("face")
    tight_margin = bool(
        not bad_reframe
        and min(face_margins.values()) < margin)
    reframe_row = {
        "crop": crop, "face": face,
        "crop_aspect": crop_aspect,
        "face_margins": face_margins,
        "safe_margin_px": margin,
        "target_w": int(_talkhead_num(
            reframe.get("target_w", 1080),
            "target_w")),
        "target_h": int(_talkhead_num(
            reframe.get("target_h", 1920),
            "target_h"))}
    caption_rows, fast_captions = [], []
    big_chunks, timeline_outside = [], []
    if captions is None:
        chunk = []
        for word in kept_words + [None]:
            if word is not None and len(chunk) < 4 \
                    and len(" ".join(
                        [r["text"] for r in chunk]
                        + [word["text"]])) <= 32:
                chunk.append(word)
                continue
            if chunk:
                caption_rows.append({
                    "start_s": chunk[0][
                        "output_start_s"],
                    "end_s": chunk[-1][
                        "output_end_s"],
                    "text": " ".join(
                        r["text"] for r in chunk),
                    "words": [r["text"]
                              for r in chunk]})
            chunk = [word] if word is not None else []
    else:
        for scene in captions:
            if not isinstance(scene, dict):
                raise ValueError("caption must be a dict")
            start = _talkhead_num(scene.get("start_s"),
                                  "caption start_s")
            end = _talkhead_num(scene.get("end_s"),
                                "caption end_s")
            if end <= start:
                raise ValueError(
                    "caption needs start < end")
            text = str(scene.get("text") or "")
            cwords = text.split()
            caption_rows.append({
                "start_s": round(start, 6),
                "end_s": round(end, 6), "text": text,
                "words": cwords})
            if start < 0 or end > output_duration:
                timeline_outside.append(text[:24] or "?")
            if len(cwords) > 6 or len(text) > 42:
                big_chunks.append(text[:24] or "?")
    for row in caption_rows:
        span = max(row["end_s"] - row["start_s"], 1e-9)
        if len(row["words"]) / span > 4:
            fast_captions.append(row["text"][:24])
    caption_coverage = round(
        _union([(max(r["start_s"], 0.0),
                 min(r["end_s"], output_duration))
                for r in caption_rows])
        / output_duration, 6) \
        if output_duration > 0 else 0.0
    loudness = loudness or {}
    if not isinstance(loudness, dict):
        raise ValueError(
            "talkhead loudness must be a dict")
    target = _talkhead_num(
        loudness.get("target_lufs", -14),
        "target_lufs")
    measured = _talkhead_num(
        loudness.get("measured_lufs", target),
        "measured_lufs")
    tolerance = _talkhead_num(
        loudness.get("tolerance_lu", 1.0),
        "tolerance_lu")
    peak = _talkhead_num(
        loudness.get("true_peak_dbtp", -1.5),
        "true_peak_dbtp")
    loudness_row = {
        "target_lufs": target,
        "measured_lufs": measured,
        "tolerance_lu": tolerance,
        "true_peak_dbtp": peak,
        "drift_lu": round(abs(measured - target), 6)}
    loudness_bad = bool(
        tolerance <= 0
        or loudness_row["drift_lu"] > tolerance
        or peak > -1.0)
    loudness_drift = bool(
        not loudness_bad
        and loudness_row["drift_lu"] > 0.5 * tolerance)
    export_rows, bad_exports, fps_mismatch = [], [], []
    for item in exports or []:
        if not isinstance(item, dict):
            raise ValueError(
                "talkhead export must be a dict")
        eid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        efps = _talkhead_num(
            item.get("fps", fps), "export fps")
        frames = int(_talkhead_num(
            item.get("frames", 0), "export frames"))
        if not eid or kind not in TALKHEAD_EXPORT_KINDS:
            bad_exports.append(eid or "?")
        if kind == "mp4" and efps != fps:
            fps_mismatch.append(eid or "?")
        if kind == "mp4" and frames and output_duration \
                and frames != int(round(
                    output_duration * fps)):
            bad_exports.append(eid or "?")
        export_rows.append({
            "id": eid,
            "label": str(item.get("label") or ""),
            "kind": kind, "fps": efps,
            "frames": frames,
            "width": int(_talkhead_num(
                item.get("width", 0), "export width")),
            "height": int(_talkhead_num(
                item.get("height", 0),
                "export height"))})
    missing_mp4 = "mp4" not in {
        r["kind"] for r in export_rows}
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration_s")
    out = {"title": str(title), "source": source_row,
           "words": word_rows,
           "removals": removal_rows,
           "segments": segment_rows,
           "reframe": reframe_row,
           "captions": caption_rows,
           "loudness": loudness_row,
           "exports": export_rows,
           "duration_s": duration, "fps": fps,
           "output_duration_s": output_duration,
           "frames": int(round(output_duration * fps))
           if output_duration > 0 and fps > 0 else 0,
           "probes": [], "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown = []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "talkhead probe must be a dict")
        t_s = _talkhead_num(probe.get("t_s"),
                            "probe t_s")
        expect_seg = str(
            probe.get("expect_segment") or "")
        expect_word = str(
            probe.get("expect_word") or "")
        row = {"t_s": round(t_s, 6),
               "expect_segment": expect_seg,
               "expect_word": expect_word,
               "passed": False, "segment": None,
               "word": None}
        if t_s < 0 or t_s >= output_duration:
            probe_unknown.append(str(t_s))
        else:
            state = _talkhead_state(out, t_s)
            row["segment"] = state["segment"]
            row["word"] = state["word"]
            row["passed"] = bool(
                (not expect_seg
                 or expect_seg == row["segment"])
                and (not expect_word
                     or expect_word == row["word"]))
            if not row["passed"]:
                probe_mismatches.append(
                    "%s:%s/%s" % (t_s, expect_seg,
                                  expect_word))
        probe_rows.append(row)
    out["probes"] = probe_rows
    compression = round(output_duration / duration, 6) \
        if duration > 0 else 0.0
    out["stats"] = {
        "words": len(word_rows),
        "kept_words": len(kept_words),
        "removed_words": len(word_rows)
        - len(kept_words),
        "removals": len(removal_rows),
        "removed_s": removed_s,
        "segments": len(segment_rows),
        "exports": len(export_rows),
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "output_duration_s": output_duration,
        "compression": compression,
        "frames": out["frames"],
        "crop_aspect": crop_aspect,
        "caption_coverage": caption_coverage,
        "bad_format": bad_format,
        "bad_source": sorted(set(bad_source)),
        "source_unlabelled": not source_row["label"],
        "cloud_blocking": cloud_blocking,
        "bad_words": sorted(set(bad_words)),
        "low_confidence": sorted(set(low_confidence)),
        "bad_removals": sorted(set(bad_removals)),
        "removal_speech": sorted(set(removal_speech)),
        "bad_segments": sorted(set(bad_segments)),
        "segment_removal": sorted(set(segment_removal)),
        "bad_reframe": sorted(set(bad_reframe)),
        "tight_margin": tight_margin,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "loudness_bad": loudness_bad,
        "loudness_drift": loudness_drift,
        "bad_exports": sorted(set(bad_exports)),
        "fps_mismatch": sorted(set(fps_mismatch)),
        "missing_mp4": missing_mp4,
        "duplicate_segments": _dups(
            [r["id"] for r in segment_rows]),
        "duplicate_removals": _dups(
            [r["id"] for r in removal_rows]),
        "unlabelled": [r["id"] for r in segment_rows
                       if not r["label"]]
        + [r["id"] for r in removal_rows
           if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "timeline_outside": sorted(set(timeline_outside)),
        "no_words": not word_rows,
        "no_segments": not segment_rows,
        "heavy_compression": bool(
            segment_rows and compression < 0.5),
        "ship_ready": bool(
            word_rows and segment_rows
            and not bad_format and not bad_source
            and not cloud_blocking and not bad_words
            and not bad_removals
            and not removal_speech
            and not bad_segments
            and not segment_removal
            and not bad_reframe and not big_chunks
            and not loudness_bad and not bad_exports
            and not fps_mismatch and not missing_mp4
            and not probe_mismatches
            and not probe_unknown
            and not timeline_outside
            and caption_coverage >= 0.5)}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def talkhead_at(title, source, words, t_s, **kwargs):
    """Deterministic output state at ``t_s``:
    frame, kept segment, mapped source time, word
    and caption chunk on screen and crop, hashed;
    out-of-range refused."""
    req = talkhead_compile(title, source, words,
                           **kwargs)
    t_s = _talkhead_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["output_duration_s"]:
        raise ValueError(
            "talkhead t_s outside the output")
    return _talkhead_state(req, t_s)


def talkhead_export_json_text(title, source, words,
                              **kwargs):
    """The compiled talking-head contract as
    deterministic JSON."""
    import json as _json
    req = talkhead_compile(title, source, words,
                           **kwargs)
    return _json.dumps(req, sort_keys=True, indent=2) + "\n"


def talkhead_export_csv_text(title, source, words,
                             **kwargs):
    """One CSV row per kept segment in output order."""
    req = talkhead_compile(title, source, words,
                           **kwargs)
    lines = ["index,id,start_s,end_s,output_start_s,"
             "output_end_s"]
    for i, r in enumerate(req["segments"]):
        lines.append("%d,%s,%.3f,%.3f,%.3f,%.3f" % (
            i, r["id"], r["start_s"], r["end_s"],
            r["output_start_s"], r["output_end_s"]))
    return "\n".join(lines) + "\n"


def talkhead_chapters_text(title, source, words,
                           **kwargs):
    """Chapter lines at each kept segment's output
    start and each caption chunk."""
    req = talkhead_compile(title, source, words,
                           **kwargs)
    lines = []
    for r in req["segments"]:
        start = r["output_start_s"]
        lines.append("%02d:%02d %s source %.1f-%.1fs"
                     % (int(start) // 60,
                        int(start) % 60, r["id"],
                        r["start_s"], r["end_s"]))
    for r in req["captions"][:8]:
        start = r["start_s"]
        lines.append("%02d:%02d caption %s"
                     % (int(start) // 60,
                        int(start) % 60, r["text"]))
    return "\n".join(lines) + "\n"


def talkhead_manifest_text(title, source, words,
                           **kwargs):
    """Manifest: source, cuts, crop, loudness, hash."""
    req = talkhead_compile(title, source, words,
                           **kwargs)
    st = req["stats"]
    return ("talkhead %s\n"
            "source %s %gx%g local-only %s untouched "
            "%s duration %.1fs output %.1fs "
            "compression %.2f frames %d\n"
            "words %d kept %d removals %d removed "
            "%.1fs segments %d captions %d chunks "
            "%.0f%% crop %gx%g aspect %.3f loudness "
            "%.1f/%.1f LUFS exports %s\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["source"]["id"],
               req["source"]["width"],
               req["source"]["height"],
               req["source"]["local_only"],
               req["source"]["untouched"],
               req["duration_s"],
               req["output_duration_s"],
               st["compression"], req["frames"],
               st["words"], st["kept_words"],
               st["removals"], st["removed_s"],
               st["segments"], st["caption_chunks"],
               100 * st["caption_coverage"],
               req["reframe"]["crop"]["w"],
               req["reframe"]["crop"]["h"],
               st["crop_aspect"],
               req["loudness"]["measured_lufs"],
               req["loudness"]["target_lufs"],
               ",".join("%s:%s" % (r["id"], r["kind"])
                        for r in req["exports"]),
               st["ship_ready"], req["sha256"]))


def talkhead_png_bytes(title, source, words, **kwargs):
    """Talking-head sheet: source timeline with
    kept segments, removals and caption chunks,
    plus the vertical crop/face diagram."""
    import io as _io
    from PIL import Image, ImageDraw
    req = talkhead_compile(title, source, words,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 430), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "talkhead %s: source %s output %.1fs "
              "compression %.2f ship %s"
              % (req["title"], req["source"]["id"],
                 req["output_duration_s"],
                 st["compression"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "words %d kept %d removals %d removed "
              "%.1fs segments %d captions %.0f%% "
              "loudness %.1f LUFS"
              % (st["words"], st["kept_words"],
                 st["removals"], st["removed_s"],
                 st["segments"],
                 100 * st["caption_coverage"],
                 req["loudness"]["measured_lufs"]),
              fill=(200, 210, 230))
    total = max(req["duration_s"], 1e-9)
    rows = (("kept", req["segments"],
             (53, 165, 140), "start_s", "end_s"),
            ("removed", req["removals"],
             (220, 90, 90), "start_s", "end_s"))
    for i, (name, items, colour, a, b) in \
            enumerate(rows):
        y = 90 + i * 44
        draw.text((30, y + 5), name,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for r in items:
            x0 = 150 + 610 * r[a] / total
            x1 = 150 + 610 * r[b] / total
            draw.rectangle([x0, y + 3,
                            max(x1, x0 + 2), y + 23],
                           fill=colour)
            draw.text((x0 + 3, y + 6),
                      (r["id"] or "")[:10],
                      fill=(240, 240, 245))
    y = 190
    draw.text((30, y + 5), "captions",
              fill=(200, 210, 230))
    draw.rectangle([150, y, 760, y + 26],
                   fill=(52, 56, 72))
    out_total = max(req["output_duration_s"], 1e-9)
    for r in req["captions"]:
        x0 = 150 + 610 * r["start_s"] / out_total
        x1 = 150 + 610 * r["end_s"] / out_total
        draw.rectangle([x0, y + 3, max(x1, x0 + 2),
                        y + 23], fill=(233, 196, 106))
    draw.text((30, 240),
              "caption chunks %s"
              % " | ".join(r["text"]
                           for r in req["captions"][:3]),
              fill=(180, 240, 200))
    src_w = max(req["source"]["width"], 1)
    src_h = max(req["source"]["height"], 1)
    scale = min(240 / src_w, 130 / src_h)
    ox, oy = 820, 90
    draw.rectangle([ox, oy, ox + src_w * scale,
                    oy + src_h * scale],
                   outline=(200, 210, 230))
    crop = req["reframe"]["crop"]
    face = req["reframe"]["face"]
    draw.rectangle(
        [ox + crop["x"] * scale, oy + crop["y"] * scale,
         ox + (crop["x"] + crop["w"]) * scale,
         oy + (crop["y"] + crop["h"]) * scale],
        outline=(53, 165, 140), width=3)
    draw.rectangle(
        [ox + face["x"] * scale, oy + face["y"] * scale,
         ox + (face["x"] + face["w"]) * scale,
         oy + (face["y"] + face["h"]) * scale],
        outline=(233, 196, 106), width=2)
    draw.text((820, 232), "crop 9:16 face inside",
              fill=(200, 210, 230))
    state = _talkhead_state(
        req, req["output_duration_s"] / 2.0) \
        if req["output_duration_s"] > 0 else {
            "segment": None, "word": None}
    draw.text((30, 290),
              "mid segment %s word %s source_t %s"
              % (state["segment"], state["word"],
                 state.get("source_t_s")),
              fill=(180, 240, 200))
    draw.text((30, 320),
              "exports %s"
              % ",".join("%s:%s" % (r["id"], r["kind"])
                         for r in req["exports"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def talkhead_svg_text(title, source, words, **kwargs):
    """Kept/removed timeline bars and crop as SVG."""
    req = talkhead_compile(title, source, words,
                           **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["segments"], "#35a58c"),
            (req["removals"], "#dc5a5a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            out.append(
                '<rect id="%s" x="%.1f" y="%d" '
                'width="%.1f" height="24" fill="%s"/>'
                % (r["id"], x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, r["id"]))
    crop = req["reframe"]["crop"]
    face = req["reframe"]["face"]
    scale = 130 / max(req["source"]["height"], 1)
    out.append(
        '<rect x="820" y="40" width="%.1f" '
        'height="130" fill="none" stroke="#c8d2e6"/>'
        % (req["source"]["width"] * scale))
    out.append(
        '<rect x="%.1f" y="%.1f" width="%.1f" '
        'height="%.1f" fill="none" stroke="#35a58c"/>'
        % (820 + crop["x"] * scale,
           40 + crop["y"] * scale,
           crop["w"] * scale, crop["h"] * scale))
    out.append(
        '<rect x="%.1f" y="%.1f" width="%.1f" '
        'height="%.1f" fill="none" stroke="#e9c46a"/>'
        % (820 + face["x"] * scale,
           40 + face["y"] * scale,
           face["w"] * scale, face["h"] * scale))
    out.append(
        '<text x="30" y="260" fill="#b4f0c8" '
        'font-size="13">talkhead %s: %d words, %d '
        'segments, output %.1fs, captions %.0f%%</text>'
        % (req["title"], req["stats"]["words"],
           req["stats"]["segments"],
           req["output_duration_s"],
           100 * req["stats"]["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _talkhead_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "removals": d.get("removals"),
            "segments": d.get("segments"),
            "reframe": d.get("reframe"),
            "captions": d.get("captions"),
            "loudness": d.get("loudness"),
            "exports": d.get("exports"),
            "probes": d.get("probes")}


def _talkhead_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("talkhead-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("talkhead-licence", "error",
            "licence %r is not contract-only "
            "(wrg32786/aigent-talking-head, Apache-2.0 "
            "per listing, local talking-head reel "
            "contract; house pattern contract-only, "
            "host outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = talkhead_compile(
            d.get("title"), d.get("source"),
            d.get("words"), **_talkhead_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("talkhead-invalid-input", "error", str(exc),
            "declare a take the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"words": st["words"],
                 "kept_words": st["kept_words"],
                 "segments": st["segments"],
                 "output_duration_s":
                     st["output_duration_s"],
                 "compression": st["compression"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_words"] or st["no_segments"]:
            add("talkhead-empty", "error",
                "transcript words and kept segments "
                "must be declared",
                "declare words and kept segments",
                "storyboard")
        if st["bad_format"]:
            add("talkhead-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60, positive duration",
                "storyboard")
        if st["duplicate_segments"] \
                or st["duplicate_removals"]:
            add("talkhead-duplicate-id", "error",
                "duplicate segment/removal %s %s"
                % (st["duplicate_segments"],
                   st["duplicate_removals"]),
                "one id per row", "cuts")
        if st["bad_source"] or st["cloud_blocking"]:
            add("talkhead-source", "error",
                "bad source %s, or source not "
                "local-only/untouched or cloud/"
                "uploading" % (st["bad_source"],),
                "local-only untouched source take",
                "source")
        if st["bad_words"]:
            add("talkhead-transcript", "error",
                "bad transcript word %s (empty, "
                "overlapping, unsorted, outside the "
                "source, or confidence outside 0..1)"
                % (st["bad_words"],),
                "sorted timed words inside the take",
                "transcript")
        if st["bad_removals"] or st["removal_speech"] \
                or st["bad_segments"] \
                or st["segment_removal"]:
            add("talkhead-cuts", "error",
                "bad removal %s, removal overlapping "
                "kept speech %s, bad kept segment %s, "
                "or segment overlapping a removal %s"
                % (st["bad_removals"],
                   st["removal_speech"],
                   st["bad_segments"],
                   st["segment_removal"]),
                "removals clear of kept speech, "
                "segments tile the output", "cuts")
        if st["bad_reframe"]:
            add("talkhead-reframe", "error",
                "bad reframe %s (crop outside the "
                "source frame, aspect not 9:16, or "
                "face outside the crop)"
                % (st["bad_reframe"],),
                "9:16 crop inside the frame, face "
                "inside the crop", "reframe")
        if st["big_chunks"]:
            add("talkhead-caption-chunk", "error",
                "caption chunk over 6 words/42 chars: "
                "%s" % (st["big_chunks"],),
                "chunk captions from the words",
                "captions")
        if st["loudness_bad"]:
            add("talkhead-loudness", "error",
                "loudness %.1f LUFS drifts over "
                "tolerance from %.1f or true peak "
                "over -1 dBTP"
                % (proof["loudness"]["measured_lufs"],
                   proof["loudness"]["target_lufs"]),
                "measure to the declared target",
                "totals")
        if st["bad_exports"] or st["fps_mismatch"] \
                or st["missing_mp4"]:
            add("talkhead-exports", "error",
                "bad export %s, mp4 fps differs from "
                "piece fps %s, or required mp4 "
                "missing"
                % (st["bad_exports"],
                   st["fps_mismatch"]),
                "export an mp4 at piece fps",
                "totals")
        if st["probe_unknown"]:
            add("talkhead-unknown-probe", "error",
                "probe time outside the output: %s"
                % (st["probe_unknown"],),
                "probe inside the output", "cuts")
        if st["probe_mismatches"]:
            add("talkhead-probe-mismatch", "error",
                "probe segment/word differs: %s"
                % (st["probe_mismatches"],),
                "fix cuts or the probe; evaluation "
                "is deterministic", "cuts")
        if st["timeline_outside"]:
            add("talkhead-timeline-outside", "error",
                "caption outside the %.3fs output: %s"
                % (proof["output_duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the output",
                "captions")
        if st["caption_coverage"] < 0.5:
            add("talkhead-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "output"
                % (100 * st["caption_coverage"],),
                "caption at least half the output",
                "captions")
        if st["low_confidence"]:
            add("talkhead-low-confidence", "warning",
                "word(s) under 0.6 confidence: %s"
                % (st["low_confidence"],),
                "re-transcribe or fix by hand",
                "transcript")
        if st["tight_margin"]:
            add("talkhead-tight-margin", "warning",
                "face inside the crop but under the "
                "safe margin",
                "widen the crop or move the face",
                "reframe")
        if st["loudness_drift"]:
            add("talkhead-loudness-drift", "warning",
                "loudness drift over half the "
                "tolerance",
                "normalise closer to target",
                "totals")
        if st["heavy_compression"]:
            add("talkhead-heavy-compression",
                "warning",
                "output under half the source "
                "duration (compression %.2f)"
                % (st["compression"],),
                "check the removals are intended",
                "cuts")
        if st["source_unlabelled"] or st["unlabelled"]:
            add("talkhead-unlabelled", "warning",
                "unlabelled source/segment/removal "
                "%s" % (st["unlabelled"],),
                "label the source and every segment",
                "source")
        if st["fast_captions"]:
            add("talkhead-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captions")
        if complete:
            if rendered != proof:
                add("talkhead-rendered-mismatch",
                    "error",
                    "rendered talkhead compile differs "
                    "from talkhead_compile output",
                    "ship talkhead_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TALKHEAD_STATUSES:
        add("talkhead-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("talkhead-output-failed", "error",
            "talkhead marked failed",
            "recompile the reel; do not ship",
            "declared")
    return findings, complete, verified, facts


def _talkhead_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'talkhead', raw, accepted, errors_first=True)


def _talkhead_evaluate(d):
    return _gate_evaluate(_talkhead_raw_findings,
                          _talkhead_apply_accepted, d)


def _talkhead_normalise(d):
    return _gate_normalise(
        d, 'talkhead',
        ('board', 'licence', 'title', 'source',
         'words'),
        _talkhead_kwargs)


def talkhead_plan(d):
    """Plan the talkhead gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "source", "words", "duration_s", "fps",
    "removals", "segments", "reframe", "captions",
    "loudness", "exports", "probes",
    "rendered": <talkhead_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("talkhead", _talkhead_normalise,
                      _talkhead_evaluate, d)


def talkhead_check(plan):
    """Validate a :func:`talkhead_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("talkhead", "a",
                       _talkhead_evaluate,
                       talkhead_coverage, plan)


def talkhead_report(plan):
    """Gate result + per-code counts for one film."""
    return _gate_report(talkhead_check, talkhead_text,
                        plan)


def talkhead_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("talkhead", talkhead_check, plan)


def talkhead_coverage():
    """The seven talkhead guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared local talking-head
    contract itself (untouched local source, timed
    transcript, silence/filler removal, kept-segment
    output tiling, 9:16 face reframe, caption
    chunks, loudness target); the aigent-talking-head
    host editor (Apache-2.0 per listing, contract
    only), its transcription and rendering stay
    outside."""
    return _gate_coverage(
        TALKHEAD_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('source', 'covered',
          'local-only untouched take'),
         ('transcript', 'covered',
          'timed words, confidence'),
         ('cuts', 'covered',
          'removals, kept segments, probes'),
         ('reframe', 'covered',
          '9:16 crop, face, safe margins'),
         ('captions', 'covered',
          'chunks from kept words'),
         ('totals', 'covered',
          'loudness, mp4 export, totals')])


def _handler(payload):
    """حكم film.talkhead على حزمة معلنة.

    بحمولة فيها title وsource وwords بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("talkhead needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None \
                or bundle.get("words") is None:
            raise ValueError(
                "talkhead needs rendered, or "
                "title+source+words")
        bundle["rendered"] = talkhead_compile(
            bundle["title"], bundle["source"],
            bundle["words"], **_talkhead_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = talkhead_report(talkhead_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد ريل الرأس المتكلم المحلي: مأخذ "
        "مصدر محلي بلا مساس ببصمة والسحابة والرفع "
        "والتعديل يحظران، وكلمات مفرغة موقتة "
        "مرتبة بلا تداخل وبثقة، وإزالة صمت وحشو "
        "مقاسة ومقاطع محفوظة تبلط الخرج بمدة وضغط "
        "محسوبين، وقص وجه 9:16 داخل الإطار "
        "بهوامش أمان، وقطع تعليقات من الكلمات "
        "المحفوظة، وجهارة ضد هدف معلن، ومجسات "
        "مقطع وكلمة عند زمن تتحقق ضد المحسوب، "
        "وورقة PNG وأشرطة SVG وفصول وبيان "
        "وتصدير JSON وCSV قبل الشحن (talkhead "
        "local talking-head untouched source timed "
        "transcript silence filler removals kept "
        "segments face reframe captions loudness "
        "ship auditable)",
        "board{name}, licence, title, source, "
        "words, duration_s?, fps?, removals?, "
        "segments?, reframe?, captions?, "
        "loudness?, exports?, probes?, rendered? "
        "| title+source+words, accepted?"),
}
