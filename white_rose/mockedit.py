"""بوابة عقد جلسة التحرير بالوكيل (film.mockedit).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``mockedit`` في القلم الحي: مأخذ مصدر محلي
بلا مساس ببصمة وأبعاد، والسحابة أو الرفع أو تعديل
المصدر يحظران؛ كلمات نص مفرّغ موقّتة مرتبة بلا
تداخل داخل مدة المصدر وبثقة 0..1؛ سجل مكالمات
أدوات MCP مرتب (أداة وبصمة وسائط ونتيجة) والمدمّرة
منها قابلة للتراجع حتمًا والفاشلة تحذّر؛ مقترحات
قص تهبط على حدود الكلمات ضمن سماح معلن، والمطبّق
منها معتمد من المستخدم فقط والمرفوض أو المعلّق لا
يطبّق أبدًا، ومقاطع محفوظة تبلط الخرج بمدة وضغط
محسوبين، ومجسّات {t_s, expect_segment,
expect_word} تُتحقق ضد خط الخرج، وحالة أي زمن
حتمية ومُجزّأة مع قص المتكلم المستوفى؛ مفاتيح
تأطير متكلم مرتبة داخل مدة الخرج بقص 9:16 داخل
إطار المصدر وقفزة قص كبيرة تحذّر؛ قطع تعليقات
تُبنى من الكلمات المحفوظة بأسلوب معلن (خط وحجم
ولون وموضع وحدود كلمات/حروف) بتغطية وسرعة
مقاستين؛ جهارة مقاسة ضد هدف معلن ضمن سماح،
وتصدير mp4 مطلوب بمعدل القطعة. نموذج
NirjharBhattacharjee/mockingbird مدروس منها (MIT
حسب README كما دوّن القلم؛ عقد فقط، المضيف
خارجًا) — لا مضيف ولا كود ولا نص مضمّن، ولا
يُدّعى أن محرر المضيف أو تفريغه أو تصييره شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث mockedit وmockingbird في white_rose لم يجد
شيئًا): ``film.talkhead`` ريل رأس متكلم محلي
كامل، و``film.cutlist`` قائمة قص غير مدمّرة،
و``film.editrun`` جولة تحرير مرحلية،
و``film.tackdiff`` فرق تعديلات وكيل بنقطة
استعادة، و``film.bestcut`` اختيار أفضل لحظات؛
لا شيء قبلها جمّع عقد جلسة التحرير بالوكيل نفسه:
سجل مكالمات MCP ببصمات وسائط ومدمّرات قابلة
للتراجع، وقص على حدود الكلمات باعتماد المستخدم،
ومفاتيح تأطير متكلم، وأسلوب تعليقات وجهارة في
عقد واحد.

- :func:`mockedit_compile` تجميع العقد.
- :func:`mockedit_at` حالة الخرج عند زمن.
- :func:`mockedit_export_json_text` تصدير JSON.
- :func:`mockedit_export_csv_text` تصدير CSV.
- :func:`mockedit_png_bytes` ورقة جلسة PNG.
- :func:`mockedit_svg_text` أشرطة مقاطع SVG.
- :func:`mockedit_chapters_text` فصول المقاطع.
- :func:`mockedit_manifest_text` بيان الجلسة.
- البوابة ``mockedit_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, source, words, duration_s, fps, cuts,
  tool_calls, framing, caption_style, captions,
  loudness, exports, probes, boundary_tolerance_s,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف NirjharBhattacharjee/mockingbird
(MIT حسب README، عقد فقط) ومحرره وتفريغه
وتصييره يبقون خارجًا؛ البوابة تجمّع وتقيّم
وتحكم هنا محليًا.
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

CAPABILITY = "film.mockedit"

MOCKEDIT_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(NirjharBhattacharjee/mockingbird, MIT per "
     "README; local agent-edit session contract -- "
     "house pattern contract-only, host outside, no "
     "code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("source", "the source take declares id, label "
     "and hash and stays untouched and local-only: "
     "a cloud or uploading source, or a modified "
     "source hash, blocks"),
    ("session", "the MCP tool-call log declares "
     "ordered calls (tool, args hash, result); a "
     "destructive call that is not undoable, an "
     "out-of-order sequence or a missing args hash "
     "blocks and a failed call warns"),
    ("cuts", "cut proposals land only on word "
     "boundaries within the declared tolerance; "
     "every applied cut is user-approved, a "
     "rejected or pending cut never applies, kept "
     "segments tile the output and probes "
     "{t_s, expect_segment, expect_word} verify "
     "the output timeline, mockedit_at is "
     "deterministic and hashed, out-of-range "
     "refused"),
    ("framing", "speaker-framing keyframes are "
     "sorted inside the output duration with a "
     "9:16 crop inside the source frame; an "
     "unsorted, outside or wrong-aspect keyframe "
     "blocks and a large crop jump warns"),
    ("captions", "caption chunks are built from "
     "the kept words (or declared on the output "
     "timeline) in the declared caption style "
     "with bounded words/chars per chunk; "
     "coverage under half the output blocks and "
     "over 4 words/s warns"),
    ("totals", "totals are measured: words, "
     "proposals, applied cuts, tool calls, output "
     "duration and caption coverage; loudness "
     "measured against the declared target (e.g. "
     "-14 LUFS) within tolerance, exports declare "
     "a required mp4 at the piece fps, and report, "
     "sheet, SVG, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
MOCKEDIT_STATUSES = ("completed", "failed")
MOCKEDIT_MAX_ITEMS = 65536
MOCKEDIT_CUT_STATUSES = ("approved", "rejected",
                         "pending")
MOCKEDIT_CALL_RESULTS = ("ok", "failed")
MOCKEDIT_EXPORT_KINDS = ("mp4", "mov", "srt", "vtt",
                         "wav", "other")


def _mockedit_num(value, what):
    what = "mockedit " + what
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


def _overlap(a_start, a_end, b_start, b_end):
    return max(0.0, min(a_end, b_end)
               - max(a_start, b_start))


def _rows(value, name):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > MOCKEDIT_MAX_ITEMS):
        raise ValueError("mockedit %s must be a list"
                         % name)
    return value or []


def _mockedit_state(req, t_s):
    """حالة الخرج المحسوبة عند ``t_s`` (خط الخرج):
    إطار ومقطع محفوظ وزمن مصدر مُسقَط وكلمة وقطعة
    تعليق على الشاشة وقص متكلم مستوفى وعدّات
    الجلسة؛ مُجزّأة وحتمية."""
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
    crop = None
    keys = req["framing"]["keyframes"]
    if keys:
        if t_s <= keys[0]["t_s"]:
            crop = dict(keys[0]["crop"])
        elif t_s >= keys[-1]["t_s"]:
            crop = dict(keys[-1]["crop"])
        else:
            for a, b in zip(keys, keys[1:]):
                if a["t_s"] <= t_s < b["t_s"]:
                    span = max(b["t_s"] - a["t_s"],
                               1e-9)
                    mix = (t_s - a["t_s"]) / span
                    crop = {
                        k: round(a["crop"][k]
                                 + mix
                                 * (b["crop"][k]
                                    - a["crop"][k]), 6)
                        for k in ("x", "y", "w", "h")}
                    break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "segment": segment,
             "source_t_s": source_t,
             "word": word, "caption": caption,
             "crop": crop,
             "applied_cuts": sum(
                 1 for r in req["cuts"]
                 if r["applied"]),
             "tool_calls": len(req["tool_calls"])}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state



def mockedit_compile(title, source, words,
                     duration_s=None, fps=30,
                     cuts=None, tool_calls=None,
                     framing=None, caption_style=None,
                     captions=None, loudness=None,
                     exports=None, probes=None,
                     boundary_tolerance_s=0.05):
    """تجمّع عقد جلسة تحرير بالوكيل: مأخذ مصدر
    محلي بلا مساس، كلمات مفرّغة موقّتة، سجل
    مكالمات أدوات MCP مرتب، مقترحات قص على حدود
    الكلمات اعتمدها المستخدم أو رفضها، مفاتيح
    تأطير متكلم، قطع تعليقات بأسلوب من الكلمات
    المحفوظة، هدف جهارة مقاس وتصديرات معلنة.
    يختلف عن talkhead وcutlist وeditrun (انظر
    رأس البوابة)."""
    if not str(title or "").strip():
        raise ValueError("mockedit title required")
    fps = _mockedit_num(fps, "fps")
    tolerance = _mockedit_num(
        boundary_tolerance_s, "boundary_tolerance_s")
    words = _rows(words, "words")
    cuts = _rows(cuts, "cuts")
    tool_calls = _rows(tool_calls, "tool_calls")
    captions = _rows(captions, "captions") \
        if captions is not None else None
    exports = _rows(exports, "exports")
    probes = _rows(probes, "probes")
    if not isinstance(source, dict):
        raise ValueError("mockedit source must be a dict")
    duration = 0.0 if duration_s is None else round(
        _mockedit_num(duration_s, "duration_s"), 6)
    src_w = _mockedit_num(source.get("width", 0),
                          "source width")
    src_h = _mockedit_num(source.get("height", 0),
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
    word_rows, bad_words, low_confidence = [], [], []
    prev_start = None
    prev_word_end = None
    for item in words:
        if not isinstance(item, dict):
            raise ValueError(
                "mockedit word must be a dict")
        text = str(item.get("text") or "")
        start = round(_mockedit_num(
            item.get("start_s"), "word start_s"), 6)
        end = round(_mockedit_num(
            item.get("end_s"), "word end_s"), 6)
        conf = _mockedit_num(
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
        word_rows.append({
            "text": text, "start_s": start,
            "end_s": end,
            "confidence": round(conf, 6),
            "segment": None,
            "output_start_s": None,
            "output_end_s": None})
        prev_start = start
        prev_word_end = max(prev_word_end or end, end)
    boundaries = sorted(
        {0.0, duration}
        | {r["start_s"] for r in word_rows}
        | {r["end_s"] for r in word_rows})

    def _on_boundary(t):
        return any(abs(t - b) <= tolerance + 1e-9
                   for b in boundaries)

    cut_rows, bad_cuts = [], []
    off_boundary, unapproved_applied = [], []
    for item in cuts:
        if not isinstance(item, dict):
            raise ValueError(
                "mockedit cut must be a dict")
        cid = str(item.get("id") or "")
        status = str(item.get("status") or "") \
            .strip().lower()
        start = round(_mockedit_num(
            item.get("start_s", 0.0),
            "cut start_s"), 6)
        end = round(_mockedit_num(
            item.get("end_s", 0.0), "cut end_s"), 6)
        applied = bool(item.get("applied"))
        if not cid \
                or status not in MOCKEDIT_CUT_STATUSES \
                or end <= start or start < 0 \
                or (duration and end > duration):
            bad_cuts.append(cid or "?")
        if not _on_boundary(start) \
                or not _on_boundary(end):
            off_boundary.append(cid or "?")
        if applied and status != "approved":
            unapproved_applied.append(cid or "?")
        cut_rows.append({
            "id": cid,
            "label": str(item.get("label") or ""),
            "kind": str(item.get("kind") or ""),
            "start_s": start, "end_s": end,
            "status": status, "applied": applied})
    applied_cuts = sorted(
        [r for r in cut_rows if r["applied"]],
        key=lambda r: r["start_s"])
    for a, b in zip(applied_cuts, applied_cuts[1:]):
        if _overlap(a["start_s"], a["end_s"],
                    b["start_s"], b["end_s"]) > 0:
            bad_cuts.append(b["id"] or "?")
    segment_rows = []
    if duration > 0:
        cursor = 0.0
        spans = []
        for row in applied_cuts:
            if row["start_s"] > cursor:
                spans.append((cursor, row["start_s"]))
            cursor = max(cursor, row["end_s"])
        if cursor < duration:
            spans.append((cursor, duration))
        output_cursor = 0.0
        for start, end in spans:
            segment_rows.append({
                "id": "keep-%d"
                % (len(segment_rows) + 1),
                "label": "kept",
                "start_s": round(start, 6),
                "end_s": round(end, 6),
                "output_start_s": round(
                    output_cursor, 6),
                "output_end_s": round(
                    output_cursor + end - start, 6)})
            output_cursor += end - start
    output_duration = round(
        sum(r["end_s"] - r["start_s"]
            for r in segment_rows), 6)
    for word in word_rows:
        for row in segment_rows:
            if row["start_s"] <= word["start_s"] \
                    and word["end_s"] <= row["end_s"]:
                word["segment"] = row["id"]
                word["output_start_s"] = round(
                    row["output_start_s"]
                    + word["start_s"]
                    - row["start_s"], 6)
                word["output_end_s"] = round(
                    row["output_start_s"]
                    + word["end_s"]
                    - row["start_s"], 6)
                break
    kept_words = [r for r in word_rows
                  if r["segment"] is not None]
    call_rows, bad_calls = [], []
    destructive_not_undoable, failed_calls = [], []
    prev_seq = None
    for item in tool_calls:
        if not isinstance(item, dict):
            raise ValueError(
                "mockedit tool call must be a dict")
        seq = int(_mockedit_num(
            item.get("seq", 0), "tool call seq"))
        tool = str(item.get("tool") or "")
        args_hash = str(item.get("args_hash") or "")
        result = str(item.get("result") or "") \
            .strip().lower()
        destructive = bool(item.get("destructive"))
        undoable = bool(item.get("undoable"))
        if not tool or not args_hash \
                or result not in MOCKEDIT_CALL_RESULTS \
                or seq <= 0 \
                or (prev_seq is not None
                    and seq <= prev_seq):
            bad_calls.append(tool or "?")
        if destructive and not undoable:
            destructive_not_undoable.append(
                tool or "?")
        if result == "failed":
            failed_calls.append(tool or "?")
        call_rows.append({
            "seq": seq, "tool": tool,
            "label": str(item.get("label") or ""),
            "args_hash": args_hash,
            "result": result,
            "destructive": destructive,
            "undoable": undoable})
        prev_seq = seq if prev_seq is None \
            else max(prev_seq, seq)
    framing = framing or {}
    if not isinstance(framing, dict):
        raise ValueError(
            "mockedit framing must be a dict")
    keyframes_in = framing.get("keyframes") or []
    if not isinstance(keyframes_in, (list, tuple)) \
            or len(keyframes_in) > MOCKEDIT_MAX_ITEMS:
        raise ValueError(
            "mockedit keyframes must be a list")
    key_rows, bad_framing = [], []
    prev_t = None
    for item in keyframes_in:
        if not isinstance(item, dict):
            raise ValueError(
                "mockedit keyframe must be a dict")
        t_s = round(_mockedit_num(
            item.get("t_s", 0.0), "keyframe t_s"), 6)
        crop_in = item.get("crop") or {}
        if not isinstance(crop_in, dict):
            raise ValueError(
                "mockedit crop must be a dict")
        crop = {
            "x": _mockedit_num(crop_in.get("x", 0),
                               "crop x"),
            "y": _mockedit_num(crop_in.get("y", 0),
                               "crop y"),
            "w": _mockedit_num(crop_in.get("w", 0),
                               "crop w"),
            "h": _mockedit_num(crop_in.get("h", 0),
                               "crop h")}
        aspect = round(crop["w"] / crop["h"], 6) \
            if crop["h"] > 0 else 0.0
        if t_s < 0 or t_s > output_duration \
                or (prev_t is not None and t_s <= prev_t) \
                or crop["w"] <= 0 or crop["h"] <= 0 \
                or crop["x"] < 0 or crop["y"] < 0 \
                or crop["x"] + crop["w"] > src_w \
                or crop["y"] + crop["h"] > src_h \
                or abs(aspect - 9.0 / 16.0) > 0.02:
            bad_framing.append(str(t_s))
        key_rows.append({
            "t_s": t_s, "crop": crop,
            "speaker": str(item.get("speaker") or ""),
            "aspect": aspect})
        prev_t = t_s if prev_t is None \
            else max(prev_t, t_s)
    crop_jump = bool(any(
        abs(b["crop"]["x"] - a["crop"]["x"])
        > 0.25 * src_w
        for a, b in zip(key_rows, key_rows[1:])))
    framing_row = {
        "keyframes": key_rows,
        "target_w": int(_mockedit_num(
            framing.get("target_w", 1080),
            "target_w")),
        "target_h": int(_mockedit_num(
            framing.get("target_h", 1920),
            "target_h"))}
    style = caption_style or {}
    if not isinstance(style, dict):
        raise ValueError(
            "mockedit caption_style must be a dict")
    style_row = {
        "font": str(style.get("font") or ""),
        "size_px": _mockedit_num(
            style.get("size_px", 64), "caption size"),
        "colour": str(style.get("colour") or ""),
        "position": str(
            style.get("position") or "bottom"),
        "max_words": int(_mockedit_num(
            style.get("max_words", 4),
            "caption max_words")),
        "max_chars": int(_mockedit_num(
            style.get("max_chars", 32),
            "caption max_chars"))}
    bad_style = []
    if not style_row["font"] or not style_row["colour"] \
            or style_row["size_px"] <= 0 \
            or style_row["max_words"] <= 0 \
            or style_row["max_chars"] <= 0 \
            or style_row["position"] not in (
                "bottom", "top", "middle"):
        bad_style.append("caption_style")
    removed_s = round(_union(
        [(r["start_s"], r["end_s"])
         for r in applied_cuts]), 6)
    caption_rows, fast_captions = [], []
    big_chunks, timeline_outside = [], []
    if captions is None:
        chunk = []
        limit_w = max(style_row["max_words"], 1)
        limit_c = max(style_row["max_chars"], 1)
        for word in kept_words + [None]:
            if word is not None \
                    and len(chunk) < limit_w \
                    and len(" ".join(
                        [r["text"] for r in chunk]
                        + [word["text"]])) <= limit_c:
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
            start = _mockedit_num(scene.get("start_s"),
                                  "caption start_s")
            end = _mockedit_num(scene.get("end_s"),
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
            "mockedit loudness must be a dict")
    target = _mockedit_num(
        loudness.get("target_lufs", -14),
        "target_lufs")
    measured = _mockedit_num(
        loudness.get("measured_lufs", target),
        "measured_lufs")
    loud_tol = _mockedit_num(
        loudness.get("tolerance_lu", 1.0),
        "tolerance_lu")
    peak = _mockedit_num(
        loudness.get("true_peak_dbtp", -1.5),
        "true_peak_dbtp")
    loudness_row = {
        "target_lufs": target,
        "measured_lufs": measured,
        "tolerance_lu": loud_tol,
        "true_peak_dbtp": peak,
        "drift_lu": round(abs(measured - target), 6)}
    loudness_bad = bool(
        loud_tol <= 0
        or loudness_row["drift_lu"] > loud_tol
        or peak > -1.0)
    loudness_drift = bool(
        not loudness_bad
        and loudness_row["drift_lu"] > 0.5 * loud_tol)
    export_rows, bad_exports, fps_mismatch = [], [], []
    for item in exports:
        if not isinstance(item, dict):
            raise ValueError(
                "mockedit export must be a dict")
        eid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        efps = _mockedit_num(
            item.get("fps", fps), "export fps")
        frames = int(_mockedit_num(
            item.get("frames", 0), "export frames"))
        if not eid or kind not in MOCKEDIT_EXPORT_KINDS:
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
            "width": int(_mockedit_num(
                item.get("width", 0), "export width")),
            "height": int(_mockedit_num(
                item.get("height", 0),
                "export height"))})
    missing_mp4 = "mp4" not in {
        r["kind"] for r in export_rows}
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration_s")
    if tolerance < 0:
        bad_format.append("boundary_tolerance_s")
    out = {"title": str(title), "source": source_row,
           "words": word_rows, "cuts": cut_rows,
           "tool_calls": call_rows,
           "segments": segment_rows,
           "framing": framing_row,
           "caption_style": style_row,
           "captions": caption_rows,
           "loudness": loudness_row,
           "exports": export_rows,
           "duration_s": duration, "fps": fps,
           "boundary_tolerance_s": tolerance,
           "output_duration_s": output_duration,
           "frames": int(round(output_duration * fps))
           if output_duration > 0 and fps > 0 else 0,
           "probes": [], "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown = []
    for probe in probes:
        if not isinstance(probe, dict):
            raise ValueError(
                "mockedit probe must be a dict")
        t_s = _mockedit_num(probe.get("t_s"),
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
            state = _mockedit_state(out, t_s)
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
    pending = [r["id"] for r in cut_rows
               if r["status"] == "pending"]
    rejected = [r["id"] for r in cut_rows
                if r["status"] == "rejected"]
    out["stats"] = {
        "words": len(word_rows),
        "kept_words": len(kept_words),
        "removed_words": len(word_rows)
        - len(kept_words),
        "proposals": len(cut_rows),
        "applied_cuts": len(applied_cuts),
        "approved_cuts": sum(
            1 for r in cut_rows
            if r["status"] == "approved"),
        "rejected_cuts": len(rejected),
        "pending_cuts": len(pending),
        "removed_s": removed_s,
        "tool_calls": len(call_rows),
        "destructive_calls": sum(
            1 for r in call_rows if r["destructive"]),
        "segments": len(segment_rows),
        "keyframes": len(key_rows),
        "exports": len(export_rows),
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "output_duration_s": output_duration,
        "compression": compression,
        "frames": out["frames"],
        "caption_coverage": caption_coverage,
        "bad_format": bad_format,
        "bad_source": sorted(set(bad_source)),
        "source_unlabelled": not source_row["label"],
        "cloud_blocking": cloud_blocking,
        "bad_words": sorted(set(bad_words)),
        "low_confidence": sorted(set(low_confidence)),
        "bad_cuts": sorted(set(bad_cuts)),
        "off_boundary": sorted(set(off_boundary)),
        "unapproved_applied": sorted(
            set(unapproved_applied)),
        "bad_calls": sorted(set(bad_calls)),
        "destructive_not_undoable": sorted(
            set(destructive_not_undoable)),
        "failed_calls": sorted(set(failed_calls)),
        "bad_framing": sorted(set(bad_framing)),
        "crop_jump": crop_jump,
        "bad_style": bad_style,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "loudness_bad": loudness_bad,
        "loudness_drift": loudness_drift,
        "bad_exports": sorted(set(bad_exports)),
        "fps_mismatch": sorted(set(fps_mismatch)),
        "missing_mp4": missing_mp4,
        "duplicate_cuts": _dups(
            [r["id"] for r in cut_rows]),
        "duplicate_calls": _dups(
            [str(r["seq"]) for r in call_rows]),
        "pending": pending,
        "unlabelled": [r["id"] for r in cut_rows
                       if not r["label"]]
        + [r["tool"] for r in call_rows
           if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "timeline_outside": sorted(set(timeline_outside)),
        "no_words": not word_rows,
        "no_segments": not segment_rows,
        "no_calls": not call_rows,
        "no_keyframes": not key_rows,
        "ship_ready": bool(
            word_rows and segment_rows and call_rows
            and key_rows
            and not bad_format and not bad_source
            and not cloud_blocking and not bad_words
            and not bad_cuts and not off_boundary
            and not unapproved_applied
            and not bad_calls
            and not destructive_not_undoable
            and not bad_framing and not bad_style
            and not big_chunks
            and not loudness_bad and not bad_exports
            and not fps_mismatch and not missing_mp4
            and not probe_mismatches
            and not probe_unknown
            and not timeline_outside
            and caption_coverage >= 0.5)}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out



def mockedit_at(title, source, words, t_s, **kwargs):
    """حالة خرج حتمية عند ``t_s``: إطار ومقطع
    محفوظ وزمن مصدر مُسقَط وكلمة وقطعة تعليق على
    الشاشة وقص متكلم مستوفى وعدّات جلسة، مُجزّأة؛
    خارج المدى يُرفض."""
    req = mockedit_compile(title, source, words,
                           **kwargs)
    t_s = _mockedit_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["output_duration_s"]:
        raise ValueError(
            "mockedit t_s outside the output")
    return _mockedit_state(req, t_s)


def mockedit_export_json_text(title, source, words,
                              **kwargs):
    """عقد جلسة التحرير بالوكيل المجمّع JSON
    حتميًا."""
    req = mockedit_compile(title, source, words,
                           **kwargs)
    return json.dumps(req, sort_keys=True, indent=2) + "\n"


def mockedit_export_csv_text(title, source, words,
                             **kwargs):
    """صف CSV لكل مكالمة أداة MCP بترتيب seq."""
    req = mockedit_compile(title, source, words,
                           **kwargs)
    lines = ["seq,tool,args_hash,result,"
             "destructive,undoable"]
    for r in req["tool_calls"]:
        lines.append("%d,%s,%s,%s,%s,%s" % (
            r["seq"], r["tool"], r["args_hash"],
            r["result"], r["destructive"],
            r["undoable"]))
    return "\n".join(lines) + "\n"


def mockedit_chapters_text(title, source, words,
                           **kwargs):
    """سطور فصول عند بداية خرج كل مقطع محفوظ وكل
    قطعة تعليق."""
    req = mockedit_compile(title, source, words,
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


def mockedit_manifest_text(title, source, words,
                           **kwargs):
    """بيان: مصدر وجلسة وقص وتأطير وأسلوب تعليق
    وجهارة وبصمة."""
    req = mockedit_compile(title, source, words,
                           **kwargs)
    st = req["stats"]
    return ("mockedit %s\n"
            "source %s %gx%g local-only %s untouched "
            "%s duration %.1fs output %.1fs "
            "compression %.2f frames %d\n"
            "words %d kept %d proposals %d applied "
            "%d rejected %d pending %d removed %.1fs "
            "tool calls %d destructive %d keyframes "
            "%d captions %d chunks %.0f%% style %s "
            "%gpx %s loudness %.1f/%.1f LUFS "
            "exports %s\n"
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
               st["proposals"], st["applied_cuts"],
               st["rejected_cuts"], st["pending_cuts"],
               st["removed_s"], st["tool_calls"],
               st["destructive_calls"],
               st["keyframes"], st["caption_chunks"],
               100 * st["caption_coverage"],
               req["caption_style"]["font"],
               req["caption_style"]["size_px"],
               req["caption_style"]["position"],
               req["loudness"]["measured_lufs"],
               req["loudness"]["target_lufs"],
               ",".join("%s:%s" % (r["id"], r["kind"])
                        for r in req["exports"]),
               st["ship_ready"], req["sha256"]))


def mockedit_png_bytes(title, source, words, **kwargs):
    """ورقة تحرير بالوكيل: خط مصدر بمقاطع محفوظة
    وقص مطبّق، قطع تعليقات، سجل مكالمات MCP وقص
    مفاتيح تأطير."""
    import io as _io
    from PIL import Image, ImageDraw
    req = mockedit_compile(title, source, words,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 430), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "mockedit %s: source %s output %.1fs "
              "compression %.2f ship %s"
              % (req["title"], req["source"]["id"],
                 req["output_duration_s"],
                 st["compression"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "words %d kept %d proposals %d applied "
              "%d rejected %d tool calls %d "
              "keyframes %d captions %.0f%% "
              "loudness %.1f LUFS"
              % (st["words"], st["kept_words"],
                 st["proposals"], st["applied_cuts"],
                 st["rejected_cuts"],
                 st["tool_calls"], st["keyframes"],
                 100 * st["caption_coverage"],
                 req["loudness"]["measured_lufs"]),
              fill=(200, 210, 230))
    total = max(req["duration_s"], 1e-9)
    rows = (("kept", req["segments"],
             (53, 165, 140)),
            ("cut", [r for r in req["cuts"]
                     if r["applied"]],
             (220, 90, 90)))
    for i, (name, items, colour) in enumerate(rows):
        y = 90 + i * 44
        draw.text((30, y + 5), name,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for r in items:
            x0 = 150 + 610 * r["start_s"] / total
            x1 = 150 + 610 * r["end_s"] / total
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
    for i, key in enumerate(
            req["framing"]["keyframes"]):
        crop = key["crop"]
        draw.rectangle(
            [ox + crop["x"] * scale,
             oy + crop["y"] * scale,
             ox + (crop["x"] + crop["w"]) * scale,
             oy + (crop["y"] + crop["h"]) * scale],
            outline=(53, 165, 140) if i == 0
            else (233, 196, 106), width=2)
    draw.text((820, 232), "framing keys 9:16",
              fill=(200, 210, 230))
    draw.text((30, 290),
              "mcp %s"
              % " > ".join(
                  "%d:%s" % (r["seq"], r["tool"])
                  for r in req["tool_calls"][:6]),
              fill=(180, 240, 200))
    state = _mockedit_state(
        req, req["output_duration_s"] / 2.0) \
        if req["output_duration_s"] > 0 else {
            "segment": None, "word": None}
    draw.text((30, 320),
              "mid segment %s word %s source_t %s "
              "exports %s"
              % (state["segment"], state["word"],
                 state.get("source_t_s"),
                 ",".join("%s:%s" % (r["id"],
                                     r["kind"])
                          for r in req["exports"])),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def mockedit_svg_text(title, source, words, **kwargs):
    """أشرطة خط محفوظ/مقصوص وقص تأطير SVG."""
    req = mockedit_compile(title, source, words,
                           **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["segments"], "#35a58c"),
            ([r for r in req["cuts"] if r["applied"]],
             "#dc5a5a"))):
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
    scale = 130 / max(req["source"]["height"], 1)
    out.append(
        '<rect x="820" y="40" width="%.1f" '
        'height="130" fill="none" stroke="#c8d2e6"/>'
        % (req["source"]["width"] * scale))
    for key in req["framing"]["keyframes"]:
        crop = key["crop"]
        out.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" '
            'stroke="#35a58c"/>'
            % (820 + crop["x"] * scale,
               40 + crop["y"] * scale,
               crop["w"] * scale, crop["h"] * scale))
    out.append(
        '<text x="30" y="260" fill="#b4f0c8" '
        'font-size="13">mockedit %s: %d words, %d '
        'applied cuts, %d tool calls, output %.1fs, '
        'captions %.0f%%</text>'
        % (req["title"], req["stats"]["words"],
           req["stats"]["applied_cuts"],
           req["stats"]["tool_calls"],
           req["output_duration_s"],
           100 * req["stats"]["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"



def _mockedit_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "cuts": d.get("cuts"),
            "tool_calls": d.get("tool_calls"),
            "framing": d.get("framing"),
            "caption_style": d.get("caption_style"),
            "captions": d.get("captions"),
            "loudness": d.get("loudness"),
            "exports": d.get("exports"),
            "probes": d.get("probes"),
            "boundary_tolerance_s": d.get(
                "boundary_tolerance_s", 0.05)}


def _mockedit_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("mockedit-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("mockedit-licence", "error",
            "licence %r is not contract-only "
            "(NirjharBhattacharjee/mockingbird, MIT "
            "per README, local agent-edit session "
            "contract; house pattern contract-only, "
            "host outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = mockedit_compile(
            d.get("title"), d.get("source"),
            d.get("words"), **_mockedit_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("mockedit-invalid-input", "error", str(exc),
            "declare a session the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"words": st["words"],
                 "kept_words": st["kept_words"],
                 "applied_cuts": st["applied_cuts"],
                 "tool_calls": st["tool_calls"],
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
        checks = [
            (st["no_words"] or st["no_segments"]
             or st["no_calls"] or st["no_keyframes"],
             "mockedit-empty",
             "transcript words, kept segments, "
             "MCP tool calls and framing "
             "keyframes must be declared",
             "declare words, calls and keyframes",
             "storyboard"),
            (st["bad_format"], "mockedit-format",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, positive duration",
             "storyboard"),
            (st["duplicate_cuts"]
             or st["duplicate_calls"],
             "mockedit-duplicate-id",
             "duplicate cut/call %s %s"
             % (st["duplicate_cuts"],
                st["duplicate_calls"]),
             "one id per row", "cuts"),
            (st["bad_source"] or st["cloud_blocking"],
             "mockedit-source",
             "bad source %s, or source not "
             "local-only/untouched or cloud/"
             "uploading" % (st["bad_source"],),
             "local-only untouched source take",
             "source"),
            (st["bad_words"], "mockedit-transcript",
             "bad transcript word %s (empty, "
             "overlapping, unsorted, outside the "
             "source, or confidence outside 0..1)"
             % (st["bad_words"],),
             "sorted timed words inside the take",
             "cuts"),
            (st["bad_cuts"] or st["off_boundary"]
             or st["unapproved_applied"],
             "mockedit-cuts",
             "bad cut proposal %s, cut off a word "
             "boundary %s, or applied cut not "
             "user-approved %s"
             % (st["bad_cuts"],
                st["off_boundary"],
                st["unapproved_applied"]),
             "word-boundary cuts, applied only "
             "when approved", "cuts"),
            (st["bad_calls"]
             or st["destructive_not_undoable"],
             "mockedit-session",
             "bad MCP tool call %s (unordered, "
             "missing tool/args hash, unknown "
             "result), or destructive call not "
             "undoable %s"
             % (st["bad_calls"],
                st["destructive_not_undoable"]),
             "ordered calls with args hashes, "
             "destructive ops undoable",
             "session"),
            (st["bad_framing"], "mockedit-framing",
             "bad framing keyframe %s (unsorted, "
             "outside the output, crop outside "
             "the source frame, or aspect not "
             "9:16)" % (st["bad_framing"],),
             "sorted 9:16 crops inside the frame",
             "framing"),
            (st["bad_style"] or st["big_chunks"],
             "mockedit-caption-chunk",
             "bad caption style or caption chunk "
             "over 6 words/42 chars: %s"
             % (st["big_chunks"],),
             "declare a style, chunk captions "
             "from the words", "captions"),
            (st["loudness_bad"], "mockedit-loudness",
             "loudness %.1f LUFS drifts over "
             "tolerance from %.1f or true peak "
             "over -1 dBTP"
             % (proof["loudness"]["measured_lufs"],
                proof["loudness"]["target_lufs"]),
             "measure to the declared target",
             "totals"),
            (st["bad_exports"] or st["fps_mismatch"]
             or st["missing_mp4"],
             "mockedit-exports",
             "bad export %s, mp4 fps differs from "
             "piece fps %s, or required mp4 "
             "missing"
             % (st["bad_exports"],
                st["fps_mismatch"]),
             "export an mp4 at piece fps",
             "totals"),
            (st["probe_unknown"],
             "mockedit-unknown-probe",
             "probe time outside the output: %s"
             % (st["probe_unknown"],),
             "probe inside the output", "cuts"),
            (st["probe_mismatches"],
             "mockedit-probe-mismatch",
             "probe segment/word differs: %s"
             % (st["probe_mismatches"],),
             "fix cuts or the probe; evaluation "
             "is deterministic", "cuts"),
            (st["timeline_outside"],
             "mockedit-timeline-outside",
             "caption outside the %.3fs output: %s"
             % (proof["output_duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the output",
             "captions"),
            (st["caption_coverage"] < 0.5,
             "mockedit-caption-coverage",
             "captions cover only %.0f%% of the "
             "output"
             % (100 * st["caption_coverage"],),
             "caption at least half the output",
             "captions"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        warnings = [
            (st["low_confidence"],
             "mockedit-low-confidence",
             "word(s) under 0.6 confidence: %s"
             % (st["low_confidence"],),
             "re-transcribe or fix by hand",
             "cuts"),
            (st["pending"], "mockedit-pending-cuts",
             "cut proposal(s) still pending user "
             "decision: %s" % (st["pending"],),
             "approve or reject every proposal",
             "cuts"),
            (st["failed_calls"],
             "mockedit-failed-call",
             "MCP tool call(s) failed: %s"
             % (st["failed_calls"],),
             "retry or drop the failed call",
             "session"),
            (st["crop_jump"], "mockedit-crop-jump",
             "framing crop jumps over a quarter "
             "of the frame width between keys",
             "add a keyframe or ease the move",
             "framing"),
            (st["loudness_drift"],
             "mockedit-loudness-drift",
             "loudness drift over half the "
             "tolerance",
             "normalise closer to target",
             "totals"),
            (st["source_unlabelled"]
             or st["unlabelled"],
             "mockedit-unlabelled",
             "unlabelled source/cut/call %s"
             % (st["unlabelled"],),
             "label the source and every row",
             "source"),
            (st["fast_captions"],
             "mockedit-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captions"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix, stage)
        if complete:
            if rendered != proof:
                add("mockedit-rendered-mismatch",
                    "error",
                    "rendered mockedit compile differs "
                    "from mockedit_compile output",
                    "ship mockedit_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in MOCKEDIT_STATUSES:
        add("mockedit-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("mockedit-output-failed", "error",
            "mockedit marked failed",
            "recompile the session; do not ship",
            "declared")
    return findings, complete, verified, facts


def _mockedit_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'mockedit', raw, accepted, errors_first=True)


def _mockedit_evaluate(d):
    return _gate_evaluate(_mockedit_raw_findings,
                          _mockedit_apply_accepted, d)


def _mockedit_normalise(d):
    return _gate_normalise(
        d, 'mockedit',
        ('board', 'licence', 'title', 'source',
         'words'),
        _mockedit_kwargs)


def mockedit_plan(d):
    """تخطّط بوابة mockedit. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "source", "words", "duration_s", "fps",
    "cuts", "tool_calls", "framing",
    "caption_style", "captions", "loudness",
    "exports", "probes", "boundary_tolerance_s",
    "rendered": <mockedit_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("mockedit", _mockedit_normalise,
                      _mockedit_evaluate, d)


def mockedit_check(plan):
    """تتحقق من قاموس :func:`mockedit_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("mockedit", "a",
                       _mockedit_evaluate,
                       mockedit_coverage, plan)


def mockedit_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(mockedit_check, mockedit_text,
                        plan)


def mockedit_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة."""
    return _gate_text("mockedit", mockedit_check, plan)


def mockedit_coverage():
    """ضمانات mockedit السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد جلسة التحرير بالوكيل المعلن بنفسها (مصدر
    محلي بلا مساس، سجل مكالمات MCP، قص على حدود
    الكلمات باعتماد المستخدم، مفاتيح تأطير متكلم،
    تعليقات بأسلوب، هدف جهارة)؛ محرر مضيف
    mockingbird (MIT حسب README، عقد فقط)
    وتفريغه وتصييره يبقون خارجًا."""
    return _gate_coverage(
        MOCKEDIT_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('source', 'covered',
          'local-only untouched take'),
         ('session', 'covered',
          'MCP calls, args hashes, undoable'),
         ('cuts', 'covered',
          'word-boundary approved cuts, probes'),
         ('framing', 'covered',
          'speaker keyframes, 9:16 crop'),
         ('captions', 'covered',
          'styled chunks from kept words'),
         ('totals', 'covered',
          'loudness, mp4 export, totals')])


def _handler(payload):
    """حكم film.mockedit على حزمة معلنة.

    بحمولة فيها title وsource وwords بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("mockedit needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None \
                or bundle.get("words") is None:
            raise ValueError(
                "mockedit needs rendered, or "
                "title+source+words")
        bundle["rendered"] = mockedit_compile(
            bundle["title"], bundle["source"],
            bundle["words"], **_mockedit_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = mockedit_report(mockedit_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد جلسة التحرير بالوكيل: مأخذ "
        "مصدر محلي بلا مساس ببصمة والسحابة والرفع "
        "والتعديل يحظران، وسجل مكالمات أدوات MCP "
        "مرتب ببصمات وسائط والمدمّرة قابلة "
        "للتراجع، وقص على حدود الكلمات باعتماد "
        "المستخدم والمرفوض أو المعلّق لا يطبّق، "
        "ومقاطع محفوظة تبلط الخرج بمدة وضغط "
        "محسوبين، ومفاتيح تأطير متكلم بقص 9:16 "
        "داخل الإطار، وقطع تعليقات بأسلوب معلن "
        "من الكلمات المحفوظة، وجهارة ضد هدف "
        "معلن، ومجسات مقطع وكلمة عند زمن تتحقق "
        "ضد المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(mockedit agent-edit session MCP tool "
        "calls args hash undoable word-boundary "
        "approved cuts speaker framing caption "
        "style loudness ship auditable mockingbird)",
        "board{name}, licence, title, source, "
        "words, duration_s?, fps?, cuts?, "
        "tool_calls?, framing?, caption_style?, "
        "captions?, loudness?, exports?, probes?, "
        "boundary_tolerance_s?, rendered? "
        "| title+source+words, accepted?"),
}
