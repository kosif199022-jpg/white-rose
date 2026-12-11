"""بوابة قاعدة الكلام في قصّ الشاشة
(film.talkingcut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``talkingcut`` في القلم الحي (run 112):
الوحدة هنا هي مقطع التفريغ النصي المعلن نفسه —
مقاطع بمعرّف وامتداد وعنوان ونص ونوع معلن وثقة
وحضور رأس متكلم — تُصنَّف كلامًا أو كتابة أو
صمتًا أو حشوًا أو إعادة، فالكلام والحركة يمران
بالسرعة الحقيقية، والكتابة تُسرَّع بالعامل
المعلن، والصمت والحشو والإعادات المستبدَلة
تسقط (الأخذة الأخيرة من سطر مكرر تبقى)، وقائمة
قرارات القصّ تربط كل مقطع باقٍ من زمن المصدر
إلى زمن الخرج ونسبة الساقط تُقاس مقابل سقفها،
وزمنا المصدر والخرج يبحث كلٌّ منهما عن الآخر
عبر القائمة مع احترام سرعة الكتابة، والتعليقات
تُعاد خريطتها إلى زمن الخرج فما وقع داخل ساقط
يسقط وما امتدّ عبره يُقصّ وكلاهما يُعدّ، وتغطية
التعليقات وسرعة القراءة وتغطية الرأس المتكلم
تُقاس، وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع
حتميًا وتُهشَّم. نموذج Screencast Director مدروس
منها (ترخيصه غير موثّق كما دوّنه القلم؛ المضيف
نفسه غير مضمّن ولا أي رندر MP4) — عقد فقط، لا
مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.retake`` يلحم أخذات صوتية مقابل نص،
و``film.vad_gate`` يكشف نشاط الصوت،
و``film.word_caption`` ينظّف الحشو داخل تعليقات
الكلمات، و``film.cueseg`` يقطّع الإشارات؛ لا شيء
قبلها طبّق قاعدة الكلام على مقاطع تفريغ معلنة:
كلام بسرعته، كتابة مسرّعة، صمت وحشو وإعادة
ساقطة، مع إعادة خريطة التعليقات وتغطية الرأس.

- :func:`talkingcut_compile` تصنيف المقاطع وقصّها
  وبناء قائمة القرارات وقياسها.
- :func:`talkingcut_at` زمن المصدر/الخرج عبر القائمة.
- :func:`talkingcut_png_bytes` ورقة اتصال PNG.
- :func:`talkingcut_svg_text` خريطة المقاطع
  والساقط والباقي SVG.
- :func:`talkingcut_chapters_text` فصول المقاطع الباقية.
- :func:`talkingcut_manifest_text` بيان القصّ.
- البوابة ``talkingcut_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, segments, duration_s, fps, typing_speed,
  max_drop_fraction, drop_filler, drop_retakes,
  captions, head, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Screencast Director وأي رندر MP4
يبقون خارجًا، والمقاطع معلنة فقط (لا تفريغ صوتي
هنا)؛ البوابة تصنّف وتقصّ وتعيد الخريطة وتحكم
هنا محليًا.
"""

import hashlib
import io
import json
import math
import re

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

CAPABILITY = "film.talkingcut"

TALKINGCUT_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (Screencast Director licence "
     "unverified; recorder host stays outside, "
     "no code copied)"),
    ("tracked", "speech segments carry id, span, "
     "label, text, kind, confidence and "
     "talking-head presence; unlabelled, outside, "
     "duplicate-id, out-of-order, duplicate-start "
     "and overlapping segments named"),
    ("classified", "every segment is classified "
     "talking, typing, silence, filler or retake "
     "(declared kind wins; filler-only text and "
     "repeated lines are detected); low-confidence "
     "segments named"),
    ("cut", "talking and action play realtime, "
     "typing is sped up by the declared factor, "
     "silence, filler and superseded retakes drop "
     "(the later take of a repeated line is kept); "
     "the edit decision list maps every kept "
     "segment source to output time and the "
     "dropped fraction is measured against its cap"),
    ("remapped", "source and output time look up "
     "each other through the edit list, honouring "
     "typing speed; a source time inside a drop "
     "names the drop, out-of-range times refused"),
    ("captioned", "captions remap into output "
     "time through kept segments and typing "
     "speed; captions inside drops drop and "
     "straddling captions clamp, both counted; "
     "output caption coverage, reading speed and "
     "talking-head coverage measured"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
TALKINGCUT_STATUSES = ("completed", "failed")
TALKINGCUT_MAX_SEGMENTS = 65536
TALKINGCUT_KINDS = ("talking", "typing", "silence",
                    "filler", "retake", "action")
_FILLER_WORDS = frozenset((
    "um", "uh", "erm", "hmm", "mm", "mhm", "uhh",
    "umm", "er", "ah", "eh"))
_WORD_RE = re.compile(r"[0-9a-z\u0600-\u06ff]+")


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _norm_words(text):
    return _WORD_RE.findall(text.lower())


def _parse_segments(segments, duration):
    if segments is None:
        segments = []
    if not isinstance(segments, (list, tuple)):
        raise ValueError("segments must be a list")
    if len(segments) > TALKINGCUT_MAX_SEGMENTS:
        raise ValueError("too many segments")
    parsed, seen_ids, duplicate_ids = [], set(), []
    starts, duplicate_starts, out_of_order = set(), 0, 0
    prev_start = None
    for index, raw in enumerate(segments):
        if not isinstance(raw, dict):
            raise ValueError("segment must be a dict")
        sid = str(raw.get("id")
                  or "seg-%d" % (index + 1)).strip()
        if sid in seen_ids:
            duplicate_ids.append(sid)
        seen_ids.add(sid)
        start = _num(raw.get("start_s",
                             raw.get("start")), "start_s")
        end = _num(raw.get("end_s", raw.get("end")),
                   "end_s")
        if end <= start:
            raise ValueError("segment span invalid")
        if prev_start is not None and start < prev_start:
            out_of_order += 1
        prev_start = start
        if round(start, 6) in starts:
            duplicate_starts += 1
        starts.add(round(start, 6))
        kind = str(raw.get("kind") or "").strip().lower()
        if kind and kind not in TALKINGCUT_KINDS:
            raise ValueError("unknown segment kind %r"
                             % kind)
        conf = raw.get("confidence")
        conf = None if conf is None else _num(
            conf, "confidence")
        if conf is not None and not 0 <= conf <= 1:
            raise ValueError("confidence in [0,1]")
        parsed.append({
            "id": sid,
            "label": str(raw.get("label") or "").strip(),
            "text": str(raw.get("text") or "").strip(),
            "declared_kind": kind or None,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "confidence": None if conf is None
            else round(conf, 6),
            "head": bool(raw.get("head")),
            "outside": start < 0 or end > duration})
    return parsed, duplicate_ids, duplicate_starts, \
        out_of_order


def _classify(parsed, speed, drop_filler, drop_retakes):
    """Declared kind wins; filler-only text is filler,
    other text talking, empty silence. A talking line
    repeated later supersedes the earlier take."""
    for seg in parsed:
        words = _norm_words(seg["text"])
        if seg["declared_kind"]:
            seg["kind"] = seg["declared_kind"]
        elif words and all(w in _FILLER_WORDS
                           for w in words):
            seg["kind"] = "filler"
        elif words:
            seg["kind"] = "talking"
        else:
            seg["kind"] = "silence"
        seg["norm_text"] = " ".join(words)
    last_take = {}
    for seg in sorted(parsed, key=lambda s: s["start_s"]):
        if seg["kind"] == "talking" and seg["norm_text"]:
            last_take[seg["norm_text"]] = seg["id"]
    for seg in parsed:
        seg["superseded_by"] = None
        if seg["kind"] == "talking" and seg["norm_text"] \
                and last_take.get(seg["norm_text"]) \
                != seg["id"]:
            seg["superseded_by"] = \
                last_take[seg["norm_text"]]
        seg["speed"] = speed if seg["kind"] == "typing" \
            else 1.0
        drop_reason = None
        if seg["kind"] == "silence":
            drop_reason = "silence"
        elif seg["kind"] == "filler" and drop_filler:
            drop_reason = "filler"
        elif seg["kind"] == "retake" and drop_retakes:
            drop_reason = "retake-declared"
        elif seg["superseded_by"] and drop_retakes:
            drop_reason = "retake-superseded"
        if drop_reason:
            seg["decision"] = "drop"
            seg["reason"] = drop_reason
        else:
            seg["decision"] = "keep"
            seg["reason"] = seg["kind"]


def _layout(parsed, duration):
    """Overlaps and undeclared idle gaps over the
    start-ordered segments."""
    ordered = sorted(parsed, key=lambda s: s["start_s"])
    overlaps, idle_gaps, cursor_end = 0, [], 0.0
    for seg in ordered:
        if seg["start_s"] < cursor_end - 1e-9:
            overlaps += 1
        elif seg["start_s"] - cursor_end > 1.5:
            idle_gaps.append(round(
                seg["start_s"] - cursor_end, 6))
        cursor_end = max(cursor_end, seg["end_s"])
    if duration - cursor_end > 1.5:
        idle_gaps.append(round(duration - cursor_end, 6))
    return ordered, overlaps, idle_gaps


def _drop_entry(drops, seg, start, end, reason,
                duration_s=None):
    drops.append({
        "id": "drop-%d" % (len(drops) + 1),
        "segment_id": seg["id"],
        "kind": seg["kind"],
        "reason": reason,
        "source_start_s": round(start, 6),
        "source_end_s": round(end, 6),
        "duration_s": round(max(end - start, 0.0), 6)
        if duration_s is None else duration_s,
        "text": seg["text"],
        "superseded_by": seg["superseded_by"]})


def _edit_list(ordered, duration):
    """Kept segments with overlaps trimmed so the
    source/output mapping stays one-to-one."""
    kept, drops = [], []
    output_cursor = kept_until = 0.0
    for seg in ordered:
        start = max(0.0, seg["start_s"])
        end = min(duration, seg["end_s"])
        if seg["decision"] == "drop" or end <= start:
            _drop_entry(drops, seg, start, end,
                        seg["reason"])
            continue
        start = max(start, kept_until)
        if end <= start:
            _drop_entry(drops, seg, start, end,
                        "overlap-trimmed", duration_s=0.0)
            continue
        out_len = (end - start) / seg["speed"]
        kept.append({
            "id": "keep-%d" % (len(kept) + 1),
            "segment_id": seg["id"],
            "kind": seg["kind"],
            "label": seg["label"],
            "text": seg["text"],
            "speed": seg["speed"],
            "head": seg["head"],
            "source_start_s": round(start, 6),
            "source_end_s": round(end, 6),
            "output_start_s": round(output_cursor, 6),
            "output_end_s": round(
                output_cursor + out_len, 6),
            "duration_s": round(out_len, 6),
            "source_duration_s": round(end - start, 6)})
        output_cursor += out_len
        kept_until = end
    return kept, drops, round(output_cursor, 6)


def _parse_spans(rows, duration, what, with_text):
    spans = []
    for raw in rows or []:
        if not isinstance(raw, dict):
            raise ValueError("%s must be a dict" % what)
        start = _num(raw.get("start_s"),
                     "%s start_s" % what)
        end = _num(raw.get("end_s"), "%s end_s" % what)
        if start < 0 or end <= start or end > duration:
            raise ValueError("%s span invalid" % what)
        span = {"start_s": round(start, 6),
                "end_s": round(end, 6)}
        if with_text:
            span["text"] = str(
                raw.get("text") or "").strip()
        spans.append(span)
    return spans


def _remap_captions(caption_spans, kept):
    remapped, dropped_caps, clamped_caps = [], [], []
    for cap in caption_spans:
        pieces = []
        for seg in kept:
            lo = max(cap["start_s"],
                     seg["source_start_s"])
            hi = min(cap["end_s"], seg["source_end_s"])
            if hi > lo:
                pieces.append((lo, hi, seg))
        if not pieces:
            dropped_caps.append(
                cap["text"][:24] or "caption")
            continue
        kept_len = sum(hi - lo for lo, hi, _ in pieces)
        first, last = pieces[0], pieces[-1]
        out_start = first[2]["output_start_s"] + (
            first[0] - first[2]["source_start_s"]) \
            / first[2]["speed"]
        out_end = last[2]["output_start_s"] + (
            last[1] - last[2]["source_start_s"]) \
            / last[2]["speed"]
        was_clamped = kept_len < (
            cap["end_s"] - cap["start_s"]) - 1e-9
        if was_clamped:
            clamped_caps.append(
                cap["text"][:24] or "caption")
        remapped.append({
            "text": cap["text"],
            "source_start_s": cap["start_s"],
            "source_end_s": cap["end_s"],
            "output_start_s": round(out_start, 6),
            "output_end_s": round(out_end, 6),
            "clamped": was_clamped})
    cursor_t = covered = 0.0
    for cap in sorted(remapped,
                      key=lambda c: c["output_start_s"]):
        if cap["output_end_s"] > cursor_t:
            covered += cap["output_end_s"] - max(
                cursor_t, cap["output_start_s"])
            cursor_t = cap["output_end_s"]
    fast = [c["text"][:24] for c in remapped
            if c["text"] and len(c["text"].split())
            / max(c["output_end_s"]
                  - c["output_start_s"], 1e-9) > 4.0]
    return remapped, dropped_caps, clamped_caps, \
        covered, fast


def _head_measure(kept, head_spans):
    head_output = talking_output = 0.0
    talking_head_output = 0.0
    for seg in kept:
        if seg["kind"] == "talking":
            talking_output += seg["duration_s"]
        spans = [(h["start_s"], h["end_s"])
                 for h in head_spans]
        if seg["head"]:
            spans.append((seg["source_start_s"],
                          seg["source_end_s"]))
        merged = []
        for lo, hi in sorted(spans):
            lo = max(lo, seg["source_start_s"])
            hi = min(hi, seg["source_end_s"])
            if hi <= lo:
                continue
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        shown = sum(hi - lo for lo, hi in merged) \
            / seg["speed"]
        head_output += shown
        if seg["kind"] == "talking":
            talking_head_output += shown
    return head_output, talking_output, \
        talking_head_output


def talkingcut_compile(title, segments, duration_s,
                       fps=30, typing_speed=3.0,
                       max_drop_fraction=0.6,
                       drop_filler=True,
                       drop_retakes=True,
                       captions=None, head=None):
    """Compile a talking-rule draft edit list;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("talkingcut title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    speed = _num(typing_speed, "typing_speed")
    max_drop = _num(max_drop_fraction,
                    "max_drop_fraction")
    if duration <= 0 or fps <= 0:
        raise ValueError("duration/fps > 0")
    if not 1.0 <= speed <= 8.0:
        raise ValueError("typing_speed in [1,8]")
    if not 0 < max_drop <= 1:
        raise ValueError("max_drop_fraction in (0,1]")
    parsed, duplicate_ids, duplicate_starts, \
        out_of_order = _parse_segments(segments, duration)
    _classify(parsed, speed, drop_filler, drop_retakes)
    ordered, overlaps, idle_gaps = _layout(
        parsed, duration)
    kept, drops, output_duration = _edit_list(
        ordered, duration)
    dropped_s = round(
        sum(d["duration_s"] for d in drops), 6)
    compressed_s = round(sum(
        k["source_duration_s"] - k["duration_s"]
        for k in kept), 6)
    caption_spans = _parse_spans(
        captions, duration, "caption", True)
    # Pen caption dict order is start/end/text; the
    # span parser puts text last already.
    remapped, dropped_caps, clamped_caps, covered, \
        fast = _remap_captions(caption_spans, kept)
    head_spans = _parse_spans(head, duration, "head",
                              False)
    head_output, talking_output, talking_head = \
        _head_measure(kept, head_spans)
    kinds = {}
    for seg in parsed:
        kinds[seg["kind"]] = kinds.get(seg["kind"], 0) + 1
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "typing_speed": speed,
        "max_drop_fraction": max_drop,
        "drop_filler": bool(drop_filler),
        "drop_retakes": bool(drop_retakes),
        "segments": parsed, "kept": kept,
        "drops": drops,
        "captions": caption_spans,
        "remapped_captions": remapped,
        "head": head_spans,
        "stats": {
            "segments": len(parsed),
            "kinds": kinds,
            "kept_segments": len(kept),
            "dropped_segments": len(drops),
            "retakes_dropped": [
                d["segment_id"] for d in drops
                if d["reason"].startswith("retake")],
            "fillers_dropped": [
                d["segment_id"] for d in drops
                if d["reason"] == "filler"],
            "duration_s": round(duration, 6),
            "output_duration_s": output_duration,
            "dropped_s": dropped_s,
            "compressed_s": compressed_s,
            "drop_fraction": round(
                dropped_s / duration, 6),
            "speedup": round(
                duration / output_duration, 6)
            if output_duration else 0.0,
            "typing_source_s": round(sum(
                k["source_duration_s"] for k in kept
                if k["kind"] == "typing"), 6),
            "talking_output_s": round(talking_output, 6),
            "head_coverage": round(
                head_output / output_duration, 6)
            if output_duration else 0.0,
            "talking_head_coverage": round(
                talking_head / talking_output, 6)
            if talking_output else 0.0,
            "captions": len(caption_spans),
            "captions_dropped": dropped_caps,
            "captions_clamped": clamped_caps,
            "caption_coverage": round(
                covered / output_duration, 6)
            if output_duration else 0.0,
            "fast_captions": fast,
            "low_confidence": [
                s["id"] for s in parsed
                if s["confidence"] is not None
                and s["confidence"] < 0.5],
            "filler_kept": [
                k["segment_id"] for k in kept
                if k["kind"] == "filler"],
            "retake_kept": [
                k["segment_id"] for k in kept
                if k["kind"] == "retake"
                or any(s["id"] == k["segment_id"]
                       and s["superseded_by"]
                       for s in parsed)],
            "idle_gaps": idle_gaps,
            "overlaps": overlaps,
            "unlabelled": [s["id"] for s in parsed
                           if not s["label"]],
            "outside_segments": [
                s["id"] for s in parsed if s["outside"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "no_segments": not parsed,
            "no_kept": not kept
            or output_duration <= 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def talkingcut_at(title, segments, duration_s, time_s,
                  direction="source", **kwargs):
    """Map one time through the edit list, either
    direction; a source time inside a drop names the
    drop and the output join point."""
    req = talkingcut_compile(title, segments,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if direction == "source":
        if t < 0 or t >= req["duration_s"]:
            raise ValueError(
                "time %ss outside 0..%ss"
                % (t, req["duration_s"]))
        for seg in req["kept"]:
            if seg["source_start_s"] <= t \
                    < seg["source_end_s"]:
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(
                            seg["output_start_s"] + (
                                t - seg["source_start_s"])
                            / seg["speed"], 6),
                        "kept": True,
                        "segment_id": seg["segment_id"],
                        "keep_id": seg["id"],
                        "drop_id": None,
                        "kind": seg["kind"],
                        "speed": seg["speed"]}
        for drop in req["drops"]:
            if drop["source_start_s"] <= t \
                    < drop["source_end_s"]:
                join = sum(
                    s["duration_s"] for s in req["kept"]
                    if s["source_end_s"]
                    <= drop["source_start_s"] + 1e-9)
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(join, 6),
                        "kept": False,
                        "segment_id": drop["segment_id"],
                        "keep_id": None,
                        "drop_id": drop["id"],
                        "kind": drop["kind"],
                        "reason": drop["reason"]}
        raise ValueError("time %ss unmapped" % t)
    if direction == "output":
        total = req["stats"]["output_duration_s"]
        if t < 0 or t >= total:
            raise ValueError("time %ss outside 0..%ss"
                             % (t, total))
        for seg in req["kept"]:
            if seg["output_start_s"] <= t \
                    < seg["output_end_s"]:
                return {"direction": direction,
                        "output_s": round(t, 6),
                        "source_s": round(
                            seg["source_start_s"] + (
                                t - seg["output_start_s"])
                            * seg["speed"], 6),
                        "kept": True,
                        "segment_id": seg["segment_id"],
                        "keep_id": seg["id"],
                        "drop_id": None,
                        "kind": seg["kind"],
                        "speed": seg["speed"]}
        raise ValueError("time %ss unmapped" % t)
    raise ValueError("direction must be source or output")


def talkingcut_chapters_text(title, segments,
                             duration_s, **kwargs):
    """One chapter line per kept segment."""
    req = talkingcut_compile(title, segments,
                             duration_s, **kwargs)
    lines = [
        "%s %s out %.3f..%.3f src %.3f..%.3f %.2fs %s"
        % (s["id"], s["kind"], s["output_start_s"],
           s["output_end_s"], s["source_start_s"],
           s["source_end_s"], s["duration_s"],
           s["text"] or s["label"])
        for s in req["kept"]]
    return "\n".join(lines) + ("\n" if lines else "")


def talkingcut_manifest_text(title, segments,
                             duration_s, **kwargs):
    """Talking-rule draft edit manifest."""
    req = talkingcut_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# talkingcut %s %.3fs -> %.3fs dropped "
             "%.3fs (%.0f%%) compressed %.3fs %d kept "
             "%d dropped captions %.0f%% head %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["output_duration_s"], st["dropped_s"],
                100 * st["drop_fraction"],
                st["compressed_s"], st["kept_segments"],
                st["dropped_segments"],
                100 * st["caption_coverage"],
                100 * st["head_coverage"],
                req["sha256"][:16])]
    for drop in req["drops"]:
        lines.append(
            "drop %s %s %s src %.3f..%.3f %s"
            % (drop["id"], drop["segment_id"],
               drop["reason"], drop["source_start_s"],
               drop["source_end_s"], drop["text"]))
    for seg in req["kept"]:
        lines.append(
            "keep %s %s src %.3f..%.3f out %.3f..%.3f "
            "%.1fx %s"
            % (seg["id"], seg["segment_id"],
               seg["source_start_s"],
               seg["source_end_s"],
               seg["output_start_s"],
               seg["output_end_s"],
               seg["speed"], seg["text"] or seg["label"]))
    for cap in req["remapped_captions"]:
        lines.append(
            "caption out %.3f..%.3f %s%s"
            % (cap["output_start_s"],
               cap["output_end_s"], cap["text"],
               " clamped" if cap["clamped"] else ""))
    lines.append(
        "retakes %s fillers %s speedup %.2fx"
        % (st["retakes_dropped"], st["fillers_dropped"],
           st["speedup"]))
    return "\n".join(lines) + "\n"


_KIND_RGB = {"talking": (95, 209, 201),
             "typing": (150, 190, 255),
             "silence": (120, 120, 140),
             "filler": (232, 179, 75),
             "retake": (220, 70, 70),
             "action": (160, 230, 140)}
_KIND_HEX = {"talking": "#5fd1c9", "typing": "#96beff",
             "silence": "#78788c", "filler": "#e8b34b",
             "retake": "#dc4646", "action": "#a0e68c"}


def talkingcut_png_bytes(title, segments, duration_s,
                         **kwargs):
    """Contact sheet: source kinds/drops, output kept."""
    from PIL import Image, ImageDraw
    req = talkingcut_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "talkingcut %s: %.1fs -> %.1fs dropped "
              "%.2fs (%.0f%%) typing %.1fx"
              % (req["title"], st["duration_s"],
                 st["output_duration_s"],
                 st["dropped_s"],
                 100 * st["drop_fraction"],
                 req["typing_speed"]),
              fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    draw.text((90, 60), "source", fill=(180, 180, 195))
    draw.rectangle([90, 84, 1010, 150],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for seg in req["segments"]:
        x0 = 90 + max(seg["start_s"], 0) / total * 920
        x1 = 90 + min(seg["end_s"], total) / total * 920
        draw.rectangle([x0, 84, x1, 150],
                       fill=_KIND_RGB[seg["kind"]])
        draw.text((x0 + 4, 92),
                  "%s %s" % (seg["id"], seg["kind"]),
                  fill=(20, 20, 28))
    for drop in req["drops"]:
        x0 = 90 + drop["source_start_s"] / total * 920
        x1 = 90 + drop["source_end_s"] / total * 920
        draw.rectangle([x0, 124, x1, 150],
                       fill=(220, 70, 70))
        draw.text((x0 + 4, 130), drop["reason"],
                  fill=(255, 255, 255))
    for cap in req["captions"]:
        x0 = 90 + cap["start_s"] / total * 920
        x1 = 90 + cap["end_s"] / total * 920
        draw.rectangle([x0, 164, x1, 184],
                       outline=(150, 190, 255), width=1)
    draw.text((90, 210), "output", fill=(180, 180, 195))
    draw.rectangle([90, 234, 1010, 300],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    out_total = max(st["output_duration_s"], 1e-9)
    for seg in req["kept"]:
        x0 = 90 + seg["output_start_s"] / out_total * 920
        x1 = 90 + seg["output_end_s"] / out_total * 920
        draw.rectangle([x0, 234, x1, 300],
                       fill=_KIND_RGB[seg["kind"]])
        draw.text((x0 + 4, 242),
                  "%s src %.1f..%.1f"
                  % (seg["segment_id"],
                     seg["source_start_s"],
                     seg["source_end_s"]),
                  fill=(20, 20, 28))
    for cap in req["remapped_captions"]:
        x0 = 90 + cap["output_start_s"] / out_total * 920
        x1 = 90 + cap["output_end_s"] / out_total * 920
        draw.rectangle([x0, 314, x1, 334],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, 318), cap["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "kept %d dropped %d retakes %s fillers %s "
        "speedup %.2fx"
        % (st["kept_segments"], st["dropped_segments"],
           st["retakes_dropped"], st["fillers_dropped"],
           st["speedup"]),
        "captions %.0f%% of output, talking-head "
        "%.0f%% (talking %.0f%%), compressed %.2fs"
        % (100 * st["caption_coverage"],
           100 * st["head_coverage"],
           100 * st["talking_head_coverage"],
           st["compressed_s"]),
        "teal = talking, blue = typing, red = dropped",
        "talkingcut sha %s" % req["sha256"][:16]]
    y = 380
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def talkingcut_svg_text(title, segments, duration_s,
                        **kwargs):
    """Segments/drops/kept timeline as SVG."""
    req = talkingcut_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    total = max(st["duration_s"], 1e-9)
    parts.append('<rect x="40" y="50" width="880" '
                 'height="60" fill="#262c42"/>')
    for seg in req["segments"]:
        x = 40 + max(seg["start_s"], 0) / total * 880
        w = (min(seg["end_s"], total)
             - max(seg["start_s"], 0)) / total * 880
        parts.append(
            '<rect x="%.1f" y="50" width="%.1f" '
            'height="60" fill="%s"/>'
            '<text x="%.1f" y="68" fill="#14141c" '
            'font-size="12">%s %s</text>'
            % (x, w, _KIND_HEX[seg["kind"]], x + 4,
               seg["id"], seg["kind"]))
    for drop in req["drops"]:
        x = 40 + drop["source_start_s"] / total * 880
        w = drop["duration_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="82" width="%.1f" '
            'height="28" fill="#dc4646"/>'
            '<text x="%.1f" y="100" fill="#ffffff" '
            'font-size="12">%s</text>'
            % (x, w, x + 4, drop["reason"]))
    out_total = max(st["output_duration_s"], 1e-9)
    parts.append('<rect x="40" y="160" width="880" '
                 'height="60" fill="#262c42"/>')
    for seg in req["kept"]:
        x = 40 + seg["output_start_s"] / out_total * 880
        w = seg["duration_s"] / out_total * 880
        parts.append(
            '<rect x="%.1f" y="160" width="%.1f" '
            'height="60" fill="%s"/>'
            '<text x="%.1f" y="184" fill="#14141c" '
            'font-size="12">%s src %.1f..%.1f</text>'
            % (x, w, _KIND_HEX[seg["kind"]], x + 4,
               seg["segment_id"], seg["source_start_s"],
               seg["source_end_s"]))
    parts.append(
        '<text x="40" y="280" fill="#b4b4c3" '
        'font-size="13">talkingcut %s: %.1fs -&gt; '
        '%.1fs, dropped %.2fs (%.0f%%), captions '
        '%.0f%%, head %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["output_duration_s"], st["dropped_s"],
           100 * st["drop_fraction"],
           100 * st["caption_coverage"],
           100 * st["head_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "typing_speed": d.get("typing_speed", 3.0),
            "max_drop_fraction": d.get(
                "max_drop_fraction", 0.6),
            "drop_filler": d.get("drop_filler", True),
            "drop_retakes": d.get("drop_retakes", True),
            "captions": d.get("captions"),
            "head": d.get("head")}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("talkingcut-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("talkingcut-licence", "error",
            "licence %r is not contract-only "
            "(Screencast Director licence unverified; "
            "contract only, host outside)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = talkingcut_compile(
            d.get("title"), d.get("segments"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("talkingcut-invalid-input", "error", str(exc),
            "declare segments the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "kept_segments": st["kept_segments"],
                 "dropped_segments":
                     st["dropped_segments"],
                 "dropped_s": st["dropped_s"],
                 "output_duration_s":
                     st["output_duration_s"],
                 "drop_fraction": st["drop_fraction"],
                 "head_coverage": st["head_coverage"],
                 "sha256": proof["sha256"]}
        if st["no_segments"]:
            add("talkingcut-no-segments", "error",
                "no speech segments declared",
                "declare the transcript segments",
                "tracked")
        if st["no_kept"]:
            add("talkingcut-no-kept", "error",
                "nothing kept after the talking rule",
                "keep some talking segments", "cut")
        if st["duplicate_ids"]:
            add("talkingcut-duplicate-id", "error",
                "duplicate segment id(s) %s"
                % (st["duplicate_ids"],),
                "one id per segment", "tracked")
        if st["outside_segments"]:
            add("talkingcut-segment-outside", "error",
                "segment(s) %s outside the clip"
                % (st["outside_segments"],),
                "keep segments inside the duration",
                "tracked")
        if st["drop_fraction"] \
                > proof["max_drop_fraction"]:
            add("talkingcut-drop-fraction", "error",
                "drops remove %.0f%% past the %.0f%% cap"
                % (100 * st["drop_fraction"],
                   100 * proof["max_drop_fraction"]),
                "raise the cap or keep more", "cut")
        if st["caption_coverage"] < 0.5:
            add("talkingcut-caption-coverage", "error",
                "remapped captions cover only %.0f%% of "
                "the output"
                % (100 * st["caption_coverage"]),
                "caption at least half the output",
                "captioned")
        if st["unlabelled"]:
            add("talkingcut-unlabelled", "warning",
                "unlabelled segment(s) %s"
                % (st["unlabelled"],),
                "label every segment", "tracked")
        if st["filler_kept"]:
            add("talkingcut-filler-kept", "warning",
                "filler kept: %s" % (st["filler_kept"],),
                "drop filler-only segments",
                "classified")
        if st["retake_kept"]:
            add("talkingcut-retake-kept", "warning",
                "retake kept: %s" % (st["retake_kept"],),
                "keep only the later take",
                "classified")
        if st["low_confidence"]:
            add("talkingcut-low-confidence", "warning",
                "low-confidence segment(s) %s"
                % (st["low_confidence"],),
                "re-check the transcript", "classified")
        if st["dropped_segments"] > 12:
            add("talkingcut-many-drops", "warning",
                "%d drops is a jumpy edit"
                % st["dropped_segments"],
                "merge short segments", "cut")
        if proof["typing_speed"] > 4.0:
            add("talkingcut-typing-fast", "warning",
                "typing sped up %.1fx"
                % proof["typing_speed"],
                "keep typing readable", "cut")
        if st["captions_dropped"]:
            add("talkingcut-caption-dropped", "warning",
                "caption(s) dropped inside drops: %s"
                % (st["captions_dropped"],),
                "move captions onto kept speech",
                "captioned")
        if st["captions_clamped"]:
            add("talkingcut-caption-clamped", "warning",
                "caption(s) clamped by drops: %s"
                % (st["captions_clamped"],),
                "check straddling captions",
                "captioned")
        if st["fast_captions"]:
            add("talkingcut-fast-caption", "warning",
                "caption(s) over 4 words/s after "
                "remap: %s" % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["talking_output_s"] > 0 \
                and st["talking_head_coverage"] <= 0:
            add("talkingcut-head-absent", "warning",
                "talking output never shows the head",
                "declare talking-head presence",
                "captioned")
        if st["idle_gaps"]:
            add("talkingcut-idle-gap", "warning",
                "undeclared idle gap(s) %s"
                % (st["idle_gaps"],),
                "declare or cut the idle time",
                "tracked")
        if st["overlaps"]:
            add("talkingcut-overlap", "warning",
                "%d overlapping segment(s)"
                % st["overlaps"],
                "one segment per time", "tracked")
        if st["out_of_order"]:
            add("talkingcut-out-of-order", "warning",
                "%d segment(s) out of start order"
                % st["out_of_order"],
                "sort the segment list", "tracked")
        if st["duplicate_starts"]:
            add("talkingcut-duplicate-start", "warning",
                "%d duplicate segment start(s)"
                % st["duplicate_starts"],
                "one segment per time", "tracked")
        if complete:
            if rendered != proof:
                add("talkingcut-rendered-mismatch",
                    "error",
                    "rendered edit list differs from "
                    "talkingcut_compile output",
                    "ship talkingcut_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TALKINGCUT_STATUSES:
        add("talkingcut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("talkingcut-output-failed", "error",
            "talkingcut marked failed",
            "recompile the edit list; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "talkingcut", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "talkingcut bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "segments": d.get("segments"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def talkingcut_plan(d):
    """Plan the talking-rule gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "segments", "duration_s", "fps",
    "typing_speed", "max_drop_fraction",
    "drop_filler", "drop_retakes", "captions",
    "head", "rendered": <talkingcut_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("talkingcut", _normalise,
                      _evaluate, d)


def talkingcut_check(plan):
    """Validate a :func:`talkingcut_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("talkingcut", "a", _evaluate,
                       talkingcut_coverage, plan)


def talkingcut_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(talkingcut_check,
                        talkingcut_text, plan)


def talkingcut_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("talkingcut",
                      talkingcut_check, plan)


def talkingcut_coverage():
    """The seven talking-rule guarantees, all
    enforced, plus honest pipeline coverage: this
    module classifies declared transcript segments,
    keeps talking realtime, speeds typing, drops
    silence/filler/superseded retakes, remaps
    captions, measures talking-head coverage and
    compiles chapters/manifest itself; the
    Screencast Director recorder host (licence
    unverified, contract only) and any MP4 render
    stay outside."""
    return _gate_coverage(TALKINGCUT_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "transcript segments declared"),
        ("classified", "covered",
         "talking/typing/silence/filler/retake"),
        ("cut", "covered",
         "realtime talk, sped typing, drops, cap"),
        ("remapped", "covered",
         "source/output lookup through the list"),
        ("captioned", "covered",
         "drop/clamp counted, coverage, head"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    segments, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "talkingcut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("segments") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "talkingcut needs rendered, or "
                "title+segments+duration_s")
        bundle["rendered"] = talkingcut_compile(
            bundle["title"], bundle["segments"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = talkingcut_report(
        talkingcut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قاعدة الكلام في قصّ الشاشة: "
        "مقاطع تفريغ معلنة تُصنَّف كلامًا وكتابة "
        "وصمتًا وحشوًا وإعادة، فالكلام بسرعته "
        "الحقيقية والكتابة مسرّعة بالعامل المعلن "
        "والصمت والحشو والإعادات المستبدَلة "
        "ساقطة والأخذة الأخيرة باقية، وقائمة "
        "قرارات القصّ تربط المصدر بالخرج ونسبة "
        "الساقط مقابل سقفها، والتعليقات تُعاد "
        "خريطتها عبر سرعة الكتابة فالساقط داخل "
        "قصّ يسقط والممتد يُقصّ وكلاهما معدود، "
        "وتغطية التعليقات والرأس المتكلم تُقاس، "
        "وورقة PNG وخريطة SVG وفصول وبيان قبل "
        "الشحن",
        "board{name}, licence, title, segments, "
        "duration_s, fps?, typing_speed?, "
        "max_drop_fraction?, drop_filler?, "
        "drop_retakes?, captions?, head?, "
        "rendered? | title+segments+duration_s, "
        "accepted?"),
}
