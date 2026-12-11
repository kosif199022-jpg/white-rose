"""بوابة قصّ الوقفات الصامتة
(film.silencecut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``silencecut`` في القلم الحي (run 111):
الوحدة هنا هي الوقفة الصامتة نفسها — فترات صمت
معلنة بمعرّف وامتداد وذروة dB وعنوان، أو مشتقة
من عيّنات طاقة صوتية معلنة تحت عتبة dB — والمتداخلة
تندمج، والوقفة عند العتبة أو بعدها تُقصّ إلى حشوة
محفوظة (نصفها كل جهة، وكاملة عند الحواف)، والأقصر
تبقى كاملة والطويلة المحفوظة تُسمّى، والمقاطع
المحفوظة الصغيرة جدًا بين قصّين تندمج باستعادة
القصّ الأصغر المجاور. قائمة قرارات التحرير تربط
كل مقطع محفوظ من زمن المصدر إلى زمن الخرج، وزمن
المصدر والخرج يبحث كلٌّ منهما عن الآخر عبرها
والواقع داخل قصّ يُسمّي قصّه، والتعليقات تُعاد
خريطتها إلى زمن الخرج فالساقطة كليًا داخل قصّ
تسقط والممتدة عبره تُحصر وكلاهما يُعدّ، وتغطية
تعليقات الخرج وسرعتها تُقاس، وورقة PNG وخريطة
SVG وفصول وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
OhMyShot مدروس منها (GPL-3.0 record-only
DO-NOT-EMBED كما دوّنه القلم؛ المضيف نفسه غير
مضمّن ولا أي رندر MP4) — عقد فقط، لا مضيف ولا
كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.vad_gate`` يقسّم الكلام والصمت بعتبة
تكيّفية قياسًا، و``film.word_caption`` يجمع ترجمة
كلمات مؤقّتة، و``film.snapwords`` قصّ يلتصق
بالكلمات الكاملة، و``film.retake`` يختار أفضل
لقطة لكل كلمة ويلحمها؛ لا شيء قبلها قصّ وقفات
صامتة معلنة أو مشتقة من الطاقة إلى حشوة محفوظة
مع قائمة قرارات تحرير وإعادة تعيين للتعليقات.

- :func:`silencecut_compile` كشف الوقفات وقصّها
  وقائمة التحرير.
- :func:`silencecut_at` زمن مصدر/خرج عبر القائمة.
- :func:`silencecut_png_bytes` ورقة اتصال PNG.
- :func:`silencecut_svg_text` خريطة الوقفات
  والقصّات والمحفوظ SVG.
- :func:`silencecut_chapters_text` فصول المقاطع
  المحفوظة.
- :func:`silencecut_manifest_text` بيان القصّات
  والمحفوظ والتعليقات.
- البوابة ``silencecut_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, intervals, duration_s, fps, threshold_s,
  keep_pad_s, min_kept_s, max_cut_fraction,
  captions, speech, energy_samples, energy_step_s,
  silence_db, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف OhMyShot وأي رندر MP4 يبقون
خارجًا؛ البوابة تكشف الوقفات من فترات أو طاقة
معلنة فقط وتقصّها وتعيد تعيين التعليقات هنا
محليًا وتحكم عليها.
"""

import hashlib
import io
import json
import math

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

CAPABILITY = "film.silencecut"

SILENCECUT_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(OhMyShot GPL-3.0 record-only, DO-NOT-EMBED; "
     "recorder host stays outside, no code copied)"),
    ("tracked", "silence intervals carry id, span, "
     "peak_db and label, or are derived from declared "
     "audio-energy samples under a dB threshold; "
     "unlabelled, outside, duplicate-id, out-of-order "
     "and duplicate-start intervals named"),
    ("detected", "overlapping silences merge; pauses "
     "at or past the threshold are cut candidates, "
     "shorter pauses stay whole and long kept pauses "
     "are named"),
    ("cut", "each cut pause is trimmed to the kept pad "
     "(half each side, full pad at the edges); tiny "
     "kept segments merge by restoring the smaller "
     "neighbouring cut; the edit decision list maps "
     "every kept segment source to output time and "
     "the cut fraction is measured against its cap"),
    ("remapped", "source and output time look up each "
     "other through the edit list; a source time "
     "inside a cut names the cut, out-of-range times "
     "are refused"),
    ("captioned", "captions remap into output time; "
     "captions fully inside cuts drop and straddling "
     "captions clamp, both counted; output caption "
     "coverage and reading speed measured"),
    ("rendered", "contact sheet, SVG map, chapters and "
     "manifest compiled deterministically and hashed; "
     "tampered blocks"),
)
SILENCECUT_STATUSES = ("completed", "failed")
SILENCECUT_MAX_INTERVALS = 65536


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


def _derive_energy(samples, step, silence_level,
                   duration):
    """Quiet runs of declared energy samples become
    silence intervals (level at/under the dB line)."""
    if not isinstance(samples, (list, tuple)):
        raise ValueError("energy_samples must be a list")
    if len(samples) > SILENCECUT_MAX_INTERVALS:
        raise ValueError("too many energy samples")
    levels = []
    for index, raw in enumerate(samples):
        if isinstance(raw, dict):
            level = _num(raw.get("db",
                                 raw.get("peak_db")),
                         "energy db")
            at = _num(raw.get("t_s", index * step),
                      "energy t_s")
        else:
            level = _num(raw, "energy db")
            at = index * step
        levels.append((at, level))
    derived, run_start = [], None
    for at, level in levels + [(None, None)]:
        quiet = level is not None \
            and level <= silence_level
        if quiet and run_start is None:
            run_start = at
        elif not quiet and run_start is not None:
            end = at if at is not None else min(
                duration, levels[-1][0] + step)
            derived.append({
                "id": "energy-%d" % (len(derived) + 1),
                "start_s": run_start, "end_s": end,
                "label": "energy silence",
                "peak_db": silence_level})
            run_start = None
    return derived


def _parse_intervals(raw_intervals, duration):
    parsed, seen_ids, duplicate_ids = [], set(), []
    starts, duplicate_starts, out_of_order = set(), 0, 0
    prev_start = None
    for index, raw in enumerate(raw_intervals):
        if not isinstance(raw, dict):
            raise ValueError("interval must be a dict")
        iid = str(raw.get("id")
                  or "pause-%d" % (index + 1)).strip()
        if iid in seen_ids:
            duplicate_ids.append(iid)
        seen_ids.add(iid)
        start = _num(raw.get("start_s",
                             raw.get("start")), "start_s")
        end = _num(raw.get("end_s", raw.get("end")),
                   "end_s")
        if end <= start:
            raise ValueError("interval span invalid")
        if prev_start is not None and start < prev_start:
            out_of_order += 1
        prev_start = start
        if round(start, 6) in starts:
            duplicate_starts += 1
        starts.add(round(start, 6))
        peak = raw.get("peak_db")
        parsed.append({
            "id": iid,
            "label": str(raw.get("label") or "").strip(),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "peak_db": None if peak is None else round(
                _num(peak, "peak_db"), 3),
            "outside": start < 0 or end > duration})
    return parsed, duplicate_ids, duplicate_starts, \
        out_of_order


def _merge_pauses(parsed, duration):
    """Overlapping/adjacent silences merge, clamped
    into the clip; first non-empty label wins."""
    merged = []
    for item in sorted(parsed,
                       key=lambda p: p["start_s"]):
        start = max(0.0, item["start_s"])
        end = min(duration, item["end_s"])
        if end <= start:
            continue
        if merged and start <= merged[-1]["end_s"] + 1e-9:
            merged[-1]["end_s"] = round(
                max(merged[-1]["end_s"], end), 6)
            merged[-1]["ids"].append(item["id"])
            if item["label"] and not merged[-1]["label"]:
                merged[-1]["label"] = item["label"]
        else:
            merged.append({"start_s": round(start, 6),
                           "end_s": round(end, 6),
                           "label": item["label"],
                           "ids": [item["id"]]})
    for pause in merged:
        pause["duration_s"] = round(
            pause["end_s"] - pause["start_s"], 6)
    return merged


def _plan_cuts(merged, duration, threshold, keep_pad):
    """Pauses at/past the threshold trim to the kept
    pad; shorter long pauses are named as kept."""
    cuts, long_kept = [], []
    for pause in merged:
        if pause["duration_s"] >= threshold:
            if pause["start_s"] <= 0:
                cut_start = 0.0
                cut_end = pause["end_s"] - keep_pad
            elif pause["end_s"] >= duration:
                cut_start = pause["start_s"] + keep_pad
                cut_end = duration
            else:
                cut_start = pause["start_s"] \
                    + keep_pad / 2.0
                cut_end = pause["end_s"] - keep_pad / 2.0
            if cut_end > cut_start:
                cuts.append({
                    "pause_ids": list(pause["ids"]),
                    "label": pause["label"],
                    "pause_start_s": pause["start_s"],
                    "pause_end_s": pause["end_s"],
                    "source_start_s": round(cut_start, 6),
                    "source_end_s": round(cut_end, 6),
                    "saved_s": round(cut_end - cut_start,
                                     6)})
        elif pause["duration_s"] >= 0.6:
            long_kept.append(pause["ids"][0])
    return cuts, long_kept


def _kept_spans(cuts, duration):
    spans, cursor = [], 0.0
    for cut in sorted(cuts,
                      key=lambda c: c["source_start_s"]):
        if cut["source_start_s"] > cursor:
            spans.append([cursor, cut["source_start_s"]])
        cursor = max(cursor, cut["source_end_s"])
    if cursor < duration:
        spans.append([cursor, duration])
    return spans


def _merge_tiny(cuts, duration, min_kept):
    """A tiny kept segment between two cuts merges by
    restoring the smaller neighbouring cut."""
    merged_tiny = 0
    while True:
        spans = _kept_spans(cuts, duration)
        tiny = None
        for i, span in enumerate(spans):
            if 0 < i < len(spans) - 1 \
                    and span[1] - span[0] < min_kept:
                tiny = span
                break
        if tiny is None or len(cuts) < 2:
            break
        ordered = sorted(
            cuts, key=lambda c: c["source_start_s"])
        before = [c for c in ordered
                  if c["source_end_s"] <= tiny[0] + 1e-9]
        after = [c for c in ordered
                 if c["source_start_s"] >= tiny[1] - 1e-9]
        if not before or not after:
            break
        drop = min((before[-1], after[0]),
                   key=lambda c: c["saved_s"])
        cuts = [c for c in cuts if c is not drop]
        merged_tiny += 1
    return cuts, merged_tiny


def _build_kept(cuts, duration):
    kept, output_cursor = [], 0.0
    for i, span in enumerate(_kept_spans(cuts, duration)):
        length = span[1] - span[0]
        kept.append({
            "id": "keep-%d" % (i + 1),
            "source_start_s": round(span[0], 6),
            "source_end_s": round(span[1], 6),
            "output_start_s": round(output_cursor, 6),
            "output_end_s": round(output_cursor + length,
                                  6),
            "duration_s": round(length, 6)})
        output_cursor += length
    return kept, round(output_cursor, 6)


def _parse_spans(rows, duration, kind, field=None):
    field = field or kind
    spans = []
    for raw in rows or []:
        if not isinstance(raw, dict):
            raise ValueError("%s must be a dict" % kind)
        start = _num(raw.get("start_s"),
                     "%s start_s" % field)
        end = _num(raw.get("end_s"), "%s end_s" % field)
        if start < 0 or end <= start or end > duration:
            raise ValueError("%s span invalid" % field)
        spans.append((round(start, 6), round(end, 6), raw))
    return spans


def _captions(captions, kept, duration,
              output_duration):
    spans = [{"start_s": start, "end_s": end,
              "text": str(raw.get("text") or "").strip()}
             for start, end, raw in _parse_spans(
                 captions, duration, "caption")]
    remapped, dropped, clamped = [], [], []
    for cap in spans:
        pieces = []
        for seg in kept:
            lo = max(cap["start_s"], seg["source_start_s"])
            hi = min(cap["end_s"], seg["source_end_s"])
            if hi > lo:
                pieces.append((lo, hi, seg))
        if not pieces:
            dropped.append(cap["text"][:24] or "caption")
            continue
        kept_len = sum(hi - lo for lo, hi, _ in pieces)
        out_start = pieces[0][2]["output_start_s"] \
            + pieces[0][0] - pieces[0][2]["source_start_s"]
        out_end = pieces[-1][2]["output_start_s"] \
            + pieces[-1][1] - pieces[-1][2]["source_start_s"]
        was_clamped = kept_len < (cap["end_s"]
                                  - cap["start_s"]) - 1e-9
        if was_clamped:
            clamped.append(cap["text"][:24] or "caption")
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
            / max(c["output_end_s"] - c["output_start_s"],
                  1e-9) > 4.0]
    coverage = round(covered / output_duration, 6) \
        if output_duration else 0.0
    return spans, remapped, dropped, clamped, coverage, fast


def silencecut_compile(title, intervals, duration_s,
                       fps=30, threshold_s=0.8,
                       keep_pad_s=0.35, min_kept_s=0.4,
                       max_cut_fraction=0.6,
                       captions=None, speech=None,
                       energy_samples=None,
                       energy_step_s=0.1,
                       silence_db=-45.0):
    """Compile a silent-pause removal edit list;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("silencecut title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    threshold = _num(threshold_s, "threshold_s")
    keep_pad = _num(keep_pad_s, "keep_pad_s")
    min_kept = _num(min_kept_s, "min_kept_s")
    max_cut = _num(max_cut_fraction, "max_cut_fraction")
    step = _num(energy_step_s, "energy_step_s")
    silence_level = _num(silence_db, "silence_db")
    if duration <= 0 or fps <= 0:
        raise ValueError("duration/fps > 0")
    if threshold <= 0 or keep_pad < 0 or min_kept < 0:
        raise ValueError("threshold > 0, pad/min_kept >= 0")
    if keep_pad >= threshold:
        raise ValueError("keep_pad_s must be < threshold_s")
    if not 0 < max_cut <= 1 or step <= 0:
        raise ValueError("max_cut_fraction in (0,1], "
                         "energy_step_s > 0")
    if intervals is None:
        intervals = []
    if not isinstance(intervals, (list, tuple)):
        raise ValueError("intervals must be a list")
    if len(intervals) > SILENCECUT_MAX_INTERVALS:
        raise ValueError("too many intervals")
    derived = False
    raw_intervals = list(intervals)
    if not raw_intervals and energy_samples:
        derived = True
        raw_intervals = _derive_energy(
            energy_samples, step, silence_level, duration)
    parsed, duplicate_ids, duplicate_starts, \
        out_of_order = _parse_intervals(
            raw_intervals, duration)
    merged = _merge_pauses(parsed, duration)
    cuts, long_kept = _plan_cuts(
        merged, duration, threshold, keep_pad)
    cuts, merged_tiny = _merge_tiny(
        cuts, duration, min_kept)
    cuts = sorted(cuts, key=lambda c: c["source_start_s"])
    for i, cut in enumerate(cuts):
        cut["id"] = "cut-%d" % (i + 1)
    kept, output_duration = _build_kept(cuts, duration)
    removed = round(sum(c["saved_s"] for c in cuts), 6)
    caption_spans, remapped, dropped, clamped, \
        caption_coverage, fast = _captions(
            captions, kept, duration, output_duration)
    speech_spans = [{
        "start_s": start, "end_s": end,
        "label": str(raw.get("label") or "").strip()}
        for start, end, raw in _parse_spans(
            speech, duration, "speech segment",
            "speech")]
    kept_pauses = [p for p in merged
                   if p["duration_s"] < threshold]
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "threshold_s": threshold,
        "keep_pad_s": keep_pad, "min_kept_s": min_kept,
        "max_cut_fraction": max_cut,
        "derived_from_energy": derived,
        "intervals": parsed, "pauses": merged,
        "cuts": cuts, "kept": kept,
        "captions": caption_spans,
        "remapped_captions": remapped,
        "speech": speech_spans,
        "stats": {
            "intervals": len(parsed),
            "pauses": len(merged),
            "cuts": len(cuts),
            "kept_segments": len(kept),
            "duration_s": round(duration, 6),
            "output_duration_s": output_duration,
            "removed_s": removed,
            "cut_fraction": round(removed / duration, 6),
            "speedup": round(duration / output_duration, 6)
            if output_duration else 0.0,
            "max_saved_s": round(max(
                (c["saved_s"] for c in cuts), default=0.0), 6),
            "mean_saved_s": round(removed / len(cuts), 6)
            if cuts else 0.0,
            "merged_tiny": merged_tiny,
            "tiny_kept": [s["id"] for s in kept
                          if s["duration_s"] < min_kept],
            "long_pauses_kept": long_kept,
            "longest_kept_pause_s": round(max(
                (p["duration_s"] for p in kept_pauses),
                default=0.0), 6),
            "captions": len(caption_spans),
            "captions_dropped": dropped,
            "captions_clamped": clamped,
            "caption_coverage": caption_coverage,
            "fast_captions": fast,
            "speech_segments": len(speech_spans),
            "unlabelled": [p["id"] for p in parsed
                           if not p["label"]],
            "outside_intervals": [p["id"] for p in parsed
                                  if p["outside"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "no_intervals": not parsed,
            "no_kept": not kept or output_duration <= 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def silencecut_at(title, intervals, duration_s, time_s,
                  direction="source", **kwargs):
    """Map one time through the edit list; a source
    time inside a cut names the cut and join point."""
    req = silencecut_compile(title, intervals,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if direction == "source":
        if t < 0 or t >= req["duration_s"]:
            raise ValueError("time %ss outside 0..%ss"
                             % (t, req["duration_s"]))
        for seg in req["kept"]:
            if seg["source_start_s"] <= t \
                    < seg["source_end_s"]:
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(
                            seg["output_start_s"] + t
                            - seg["source_start_s"], 6),
                        "kept": True,
                        "segment_id": seg["id"],
                        "cut_id": None}
        for cut in req["cuts"]:
            if cut["source_start_s"] <= t \
                    < cut["source_end_s"]:
                join = sum(
                    s["duration_s"] for s in req["kept"]
                    if s["source_end_s"]
                    <= cut["source_start_s"] + 1e-9)
                return {"direction": direction,
                        "source_s": round(t, 6),
                        "output_s": round(join, 6),
                        "kept": False, "segment_id": None,
                        "cut_id": cut["id"]}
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
                            seg["source_start_s"] + t
                            - seg["output_start_s"], 6),
                        "kept": True,
                        "segment_id": seg["id"],
                        "cut_id": None}
        raise ValueError("time %ss unmapped" % t)
    raise ValueError("direction must be source or output")


def silencecut_chapters_text(title, intervals, duration_s,
                             **kwargs):
    """One chapter line per kept segment."""
    req = silencecut_compile(title, intervals,
                             duration_s, **kwargs)
    lines = [
        "%s out %.3f..%.3f src %.3f..%.3f %.2fs"
        % (s["id"], s["output_start_s"], s["output_end_s"],
           s["source_start_s"], s["source_end_s"],
           s["duration_s"])
        for s in req["kept"]]
    return "\n".join(lines) + ("\n" if lines else "")


def silencecut_manifest_text(title, intervals, duration_s,
                             **kwargs):
    """Silent-pause removal manifest."""
    req = silencecut_compile(title, intervals,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# silencecut %s %.3fs -> %.3fs removed %.3fs "
             "(%.0f%%) %d cuts %d kept captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["output_duration_s"], st["removed_s"],
                100 * st["cut_fraction"], st["cuts"],
                st["kept_segments"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for cut in req["cuts"]:
        lines.append(
            "cut %s src %.3f..%.3f saved %.3fs %s"
            % (cut["id"], cut["source_start_s"],
               cut["source_end_s"], cut["saved_s"],
               cut["label"] or "unlabelled"))
    for seg in req["kept"]:
        lines.append(
            "keep %s src %.3f..%.3f out %.3f..%.3f"
            % (seg["id"], seg["source_start_s"],
               seg["source_end_s"], seg["output_start_s"],
               seg["output_end_s"]))
    for cap in req["remapped_captions"]:
        lines.append(
            "caption out %.3f..%.3f %s%s"
            % (cap["output_start_s"], cap["output_end_s"],
               cap["text"],
               " clamped" if cap["clamped"] else ""))
    lines.append(
        "dropped %d clamped %d merged-tiny %d speedup %.2fx"
        % (len(st["captions_dropped"]),
           len(st["captions_clamped"]), st["merged_tiny"],
           st["speedup"]))
    return "\n".join(lines) + "\n"


_PALETTE_RGB = [(95, 209, 201), (150, 190, 255),
                (160, 230, 140), (232, 140, 200),
                (255, 160, 120)]
_PALETTE_HEX = ["#5fd1c9", "#96beff", "#a0e68c",
                "#e88cc8", "#ffa078"]


def silencecut_png_bytes(title, intervals, duration_s,
                         **kwargs):
    """Contact sheet: source pauses/cuts, output kept."""
    from PIL import Image, ImageDraw
    req = silencecut_compile(title, intervals,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "silencecut %s: %.1fs -> %.1fs removed %.2fs "
              "(%.0f%%) %d cuts"
              % (req["title"], st["duration_s"],
                 st["output_duration_s"], st["removed_s"],
                 100 * st["cut_fraction"], st["cuts"]),
              fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    draw.text((90, 60), "source", fill=(180, 180, 195))
    draw.rectangle([90, 84, 1010, 150], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for pause in req["pauses"]:
        x0 = 90 + pause["start_s"] / total * 920
        x1 = 90 + pause["end_s"] / total * 920
        draw.rectangle([x0, 84, x1, 150],
                       fill=(232, 179, 75))
        draw.text((x0 + 4, 92),
                  pause["label"] or pause["ids"][0],
                  fill=(20, 20, 28))
    for cut in req["cuts"]:
        x0 = 90 + cut["source_start_s"] / total * 920
        x1 = 90 + cut["source_end_s"] / total * 920
        draw.rectangle([x0, 118, x1, 150],
                       fill=(220, 70, 70))
        draw.text((x0 + 4, 126),
                  "%s -%.2fs" % (cut["id"], cut["saved_s"]),
                  fill=(255, 255, 255))
    for cap in req["captions"]:
        x0 = 90 + cap["start_s"] / total * 920
        x1 = 90 + cap["end_s"] / total * 920
        draw.rectangle([x0, 164, x1, 184],
                       outline=(150, 190, 255), width=1)
    draw.text((90, 210), "output", fill=(180, 180, 195))
    draw.rectangle([90, 234, 1010, 300], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    out_total = max(st["output_duration_s"], 1e-9)
    for i, seg in enumerate(req["kept"]):
        x0 = 90 + seg["output_start_s"] / out_total * 920
        x1 = 90 + seg["output_end_s"] / out_total * 920
        draw.rectangle([x0, 234, x1, 300],
                       fill=_PALETTE_RGB[
                           i % len(_PALETTE_RGB)])
        draw.text((x0 + 4, 242),
                  "%s src %.1f..%.1f"
                  % (seg["id"], seg["source_start_s"],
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
        "kept %d segments, pad %.2fs kept per cut, "
        "speedup %.2fx, captions %.0f%% of output"
        % (st["kept_segments"], req["keep_pad_s"],
           st["speedup"], 100 * st["caption_coverage"]),
        "dropped %d clamped %d merged-tiny %d "
        "longest kept pause %.2fs"
        % (len(st["captions_dropped"]),
           len(st["captions_clamped"]), st["merged_tiny"],
           st["longest_kept_pause_s"]),
        "amber = silence, red = removed, colour = kept "
        "output, blue outline = captions",
        "silencecut sha %s" % req["sha256"][:16]]
    y = 380
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def silencecut_svg_text(title, intervals, duration_s,
                        **kwargs):
    """Pauses/cuts/kept timeline as SVG."""
    req = silencecut_compile(title, intervals,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    total = max(st["duration_s"], 1e-9)
    parts.append('<rect x="40" y="50" width="880" '
                 'height="60" fill="#262c42"/>')
    for pause in req["pauses"]:
        x = 40 + pause["start_s"] / total * 880
        w = pause["duration_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="50" width="%.1f" '
            'height="60" fill="#e8b34b"/>'
            '<text x="%.1f" y="68" fill="#14141c" '
            'font-size="12">%s</text>'
            % (x, w, x + 4,
               pause["label"] or pause["ids"][0]))
    for cut in req["cuts"]:
        x = 40 + cut["source_start_s"] / total * 880
        w = cut["saved_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="82" width="%.1f" '
            'height="28" fill="#dc4646"/>'
            '<text x="%.1f" y="100" fill="#ffffff" '
            'font-size="12">%s -%.2fs</text>'
            % (x, w, x + 4, cut["id"], cut["saved_s"]))
    out_total = max(st["output_duration_s"], 1e-9)
    parts.append('<rect x="40" y="160" width="880" '
                 'height="60" fill="#262c42"/>')
    for i, seg in enumerate(req["kept"]):
        x = 40 + seg["output_start_s"] / out_total * 880
        w = seg["duration_s"] / out_total * 880
        parts.append(
            '<rect x="%.1f" y="160" width="%.1f" '
            'height="60" fill="%s"/>'
            '<text x="%.1f" y="184" fill="#14141c" '
            'font-size="12">%s src %.1f..%.1f</text>'
            % (x, w, _PALETTE_HEX[i % len(_PALETTE_HEX)],
               x + 4, seg["id"], seg["source_start_s"],
               seg["source_end_s"]))
    parts.append(
        '<text x="40" y="280" fill="#b4b4c3" '
        'font-size="13">silencecut %s: %.1fs -&gt; %.1fs, '
        '%d cuts, removed %.2fs (%.0f%%), captions '
        '%.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["output_duration_s"], st["cuts"],
           st["removed_s"], 100 * st["cut_fraction"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "threshold_s": d.get("threshold_s", 0.8),
            "keep_pad_s": d.get("keep_pad_s", 0.35),
            "min_kept_s": d.get("min_kept_s", 0.4),
            "max_cut_fraction": d.get("max_cut_fraction",
                                      0.6),
            "captions": d.get("captions"),
            "speech": d.get("speech"),
            "energy_samples": d.get("energy_samples"),
            "energy_step_s": d.get("energy_step_s", 0.1),
            "silence_db": d.get("silence_db", -45.0)}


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
        add("silencecut-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("silencecut-licence", "error",
            "licence %r is not contract-only (OhMyShot "
            "is GPL-3.0 record-only, DO-NOT-EMBED)"
            % (d.get("licence"),),
            "declare contract-only; the OhMyShot host "
            "stays outside, no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = silencecut_compile(
            d.get("title"), d.get("intervals"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("silencecut-invalid-input", "error", str(exc),
            "declare intervals the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"intervals": st["intervals"],
                 "cuts": st["cuts"],
                 "kept_segments": st["kept_segments"],
                 "removed_s": st["removed_s"],
                 "output_duration_s":
                     st["output_duration_s"],
                 "cut_fraction": st["cut_fraction"],
                 "sha256": proof["sha256"]}
        if st["no_intervals"]:
            add("silencecut-no-intervals", "error",
                "no silence intervals declared",
                "declare the silence log or energy "
                "samples", "tracked")
        if st["no_kept"]:
            add("silencecut-no-kept", "error",
                "nothing kept after cutting",
                "lower the threshold or keep more pad",
                "cut")
        if st["duplicate_ids"]:
            add("silencecut-duplicate-id", "error",
                "duplicate interval id(s) %s"
                % (st["duplicate_ids"],),
                "one id per interval", "tracked")
        if st["outside_intervals"]:
            add("silencecut-interval-outside", "error",
                "interval(s) %s outside the clip"
                % (st["outside_intervals"],),
                "keep intervals inside the duration",
                "tracked")
        if st["cut_fraction"] > proof["max_cut_fraction"]:
            add("silencecut-cut-fraction", "error",
                "cuts remove %.0f%% past the %.0f%% cap"
                % (100 * st["cut_fraction"],
                   100 * proof["max_cut_fraction"]),
                "raise the cap or keep longer pads", "cut")
        if st["caption_coverage"] < 0.5:
            add("silencecut-caption-coverage", "error",
                "remapped captions cover only %.0f%% of "
                "the output"
                % (100 * st["caption_coverage"]),
                "caption at least half the output",
                "captioned")
        if st["unlabelled"]:
            add("silencecut-unlabelled", "warning",
                "unlabelled interval(s) %s"
                % (st["unlabelled"],),
                "label every pause", "tracked")
        if st["long_pauses_kept"]:
            add("silencecut-long-pause-kept", "warning",
                "long pause(s) kept whole: %s"
                % (st["long_pauses_kept"],),
                "lower the threshold to cut them",
                "detected")
        if st["cuts"] > 12:
            add("silencecut-many-cuts", "warning",
                "%d cuts is a jumpy edit" % st["cuts"],
                "raise the threshold", "cut")
        if st["tiny_kept"]:
            add("silencecut-tiny-kept-segment", "warning",
                "tiny kept segment(s) %s"
                % (st["tiny_kept"],),
                "merge or drop slivers", "cut")
        if st["captions_dropped"]:
            add("silencecut-caption-dropped", "warning",
                "caption(s) dropped inside cuts: %s"
                % (st["captions_dropped"],),
                "move captions onto kept speech",
                "captioned")
        if st["captions_clamped"]:
            add("silencecut-caption-clamped", "warning",
                "caption(s) clamped by cuts: %s"
                % (st["captions_clamped"],),
                "check straddling captions", "captioned")
        if st["fast_captions"]:
            add("silencecut-fast-caption", "warning",
                "caption(s) over 4 words/s after remap: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_kept_pause_s"] > 1.5:
            add("silencecut-idle-gap", "warning",
                "longest kept pause %.2fs"
                % st["longest_kept_pause_s"],
                "cut or fill the idle gap", "detected")
        if st["out_of_order"]:
            add("silencecut-out-of-order", "warning",
                "%d interval(s) out of start order"
                % st["out_of_order"],
                "sort the interval list", "tracked")
        if st["duplicate_starts"]:
            add("silencecut-duplicate-start", "warning",
                "%d duplicate interval start(s)"
                % st["duplicate_starts"],
                "one pause per time", "tracked")
        if complete:
            if rendered != proof:
                add("silencecut-rendered-mismatch", "error",
                    "rendered edit list differs from "
                    "silencecut_compile output",
                    "ship silencecut_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SILENCECUT_STATUSES:
        add("silencecut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("silencecut-output-failed", "error",
            "silencecut marked failed",
            "recompile the edit list; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "silencecut", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "silencecut bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "intervals": d.get("intervals"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def silencecut_plan(d):
    """Plan the silent-pause removal gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "intervals", "duration_s", "fps",
    "threshold_s", "keep_pad_s", "min_kept_s",
    "max_cut_fraction", "captions", "speech",
    "energy_samples", "energy_step_s", "silence_db",
    "rendered": <silencecut_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("silencecut", _normalise,
                      _evaluate, d)


def silencecut_check(plan):
    """Validate a :func:`silencecut_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("silencecut", "a", _evaluate,
                       silencecut_coverage, plan)


def silencecut_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(silencecut_check,
                        silencecut_text, plan)


def silencecut_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("silencecut",
                      silencecut_check, plan)


def silencecut_coverage():
    """The seven silent-pause removal guarantees, all
    enforced, plus honest pipeline coverage: this
    module detects pauses from declared intervals or
    energy samples, cuts them to the kept pad, merges
    tiny kept segments, remaps captions and compiles
    chapters/manifest itself; the OhMyShot recorder
    host (GPL-3.0, record-only) and any MP4 render
    stay outside."""
    return _gate_coverage(SILENCECUT_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "silence log or energy samples declared"),
        ("detected", "covered",
         "merged pauses, threshold candidates"),
        ("cut", "covered",
         "kept pad, tiny merge, edit list, cap"),
        ("remapped", "covered",
         "source/output lookup through the list"),
        ("captioned", "covered",
         "drop/clamp counted, coverage, speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    intervals, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "silencecut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("duration_s") is None \
                or (bundle.get("intervals") is None
                    and not bundle.get("energy_samples")):
            raise ValueError(
                "silencecut needs rendered, or "
                "title+intervals+duration_s")
        bundle["rendered"] = silencecut_compile(
            bundle["title"], bundle.get("intervals"),
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = silencecut_report(
        silencecut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قصّ الوقفات الصامتة: فترات الصمت "
        "معلنة بمعرّف وامتداد وذروة dB وعنوان أو "
        "مشتقة من عيّنات طاقة معلنة، والمتداخلة "
        "تندمج والوقفة عند العتبة تُقصّ إلى حشوة "
        "محفوظة والأقصر تبقى كاملة والمقاطع "
        "المحفوظة الصغيرة تندمج، وقائمة قرارات "
        "التحرير تربط المصدر بالخرج والتعليقات "
        "تُعاد خريطتها فتسقط داخل القصّ وتُحصر "
        "عبره، ونسبة القصّ وتغطية التعليقات "
        "تُقاس، وورقة PNG وخريطة SVG وفصول "
        "وبيان قبل الشحن",
        "board{name}, licence, title, intervals, "
        "duration_s, fps?, threshold_s?, "
        "keep_pad_s?, min_kept_s?, "
        "max_cut_fraction?, captions?, speech?, "
        "energy_samples?, energy_step_s?, "
        "silence_db?, rendered? | "
        "title+intervals+duration_s, accepted?"),
}
