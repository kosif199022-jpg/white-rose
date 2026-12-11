"""بوابة إشارات الموسيقى والمؤثرات (film.reelcue).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``reelcue`` في القلم الحي (run144): إشارات
معلنة بأنواع score/sfx/sting/ambience ببداية ونهاية
وكسب وخبو ومفتاح ومقام وإيقاع وضربات في المازورة،
تُجمَّع إلى شبكة مازورة/ضربة بانحراف نقاط الضرب
بالملي ثانية، وتداخلات من النوع نفسه تتصادم،
ونوافذ حوار تُخفَّض تحتها الإشارات الصاخبة أو
تحجبها، وهامش علوّ صوت مقدَّر من الكسب المعلن عند
أعلى لحظة، وفجوات تغطية الموسيقى، وجدول إشارات
قابل للتصدير JSON وCSV، وتغطية تعليقات. نموذج
ReelCue مدروس منها (bmz404/ReelCue MIT حسب القائمة
فقط، رخصة غير موثقة كما دوّن القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ، ولا
يُدّعى أن برنامج إشارات حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.foleychamber`` يرتّب مصادر فولي في غرفة،
وبوابات الإيقاع والمزامنة تحاذي موجات وكلمات؛ لا
شيء قبلها جمّع إشارات موسيقى ومؤثرات معلنة إلى
شبكة إيقاع ونقاط ضرب وتداخلات وخفض تحت الحوار
وهامش علوّ وفجوات تغطية.

- :func:`reelcue_compile` تجميع جدول الإشارات.
- :func:`reelcue_at` الإشارات النشطة عند لحظة.
- :func:`reelcue_cuesheet_json_text` جدول JSON.
- :func:`reelcue_cuesheet_csv_text` جدول CSV.
- :func:`reelcue_png_bytes` ورقة مسارات PNG.
- :func:`reelcue_svg_text` مخطط مسارات SVG.
- :func:`reelcue_chapters_text` فصول الإشارات.
- :func:`reelcue_manifest_text` بيان التجميع.
- البوابة ``reelcue_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, cues,
  duration_s, fps, dialogue, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف ReelCue (رخصة غير موثقة، عقد فقط)
ورندر الصوت وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيس وتحكم هنا محليًا.
"""

import csv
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
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.reelcue"

REELCUE_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(bmz404/ReelCue MIT per listing only, licence "
     "unverified; host stays outside, no code copied)"),
    ("cues", "every cue declares an id, a kind "
     "(score/sfx/sting/ambience), a start and an end "
     "or duration, gain and fades; duplicate ids and "
     "malformed cues are measured, never guessed"),
    ("grid", "score and sting cues declare tempo and "
     "beats per bar; bar/beat position, hit-point "
     "snap and offset in milliseconds are compiled, "
     "and hits off grid beyond tolerance block"),
    ("overlap", "same-kind cue overlaps clash and "
     "block; cross-kind overlaps and gaps in score "
     "coverage are measured across the timeline"),
    ("ducking", "dialogue windows are declared; a loud "
     "cue over dialogue without sufficient ducking "
     "masks dialogue and blocks, duck depth and "
     "timing are compiled per cue"),
    ("headroom", "loudness headroom is estimated from "
     "declared gains at the loudest instant; clipping "
     "blocks, tight headroom warns, and the cue sheet "
     "exports as JSON text and CSV text"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
REELCUE_STATUSES = ("completed", "failed")
REELCUE_MAX_ITEMS = 65536
REELCUE_KINDS = ("score", "sfx", "sting", "ambience")
REELCUE_MODES = ("major", "minor", "dorian", "phrygian",
                 "lydian", "mixolydian", "locrian",
                 "harmonic-minor", "melodic-minor")
REELCUE_HIT_TOLERANCE_MS = 50.0
REELCUE_MASK_GAIN_DB = -18.0
REELCUE_DUCK_MIN_DB = -6.0
REELCUE_TIGHT_HEADROOM_DB = 3.0
REELCUE_GAP_WARN_S = 0.5
REELCUE_LONG_CUE_S = 20.0
REELCUE_FAST_TEMPO_BPM = 180.0

_LANE_RGB = {"score": (242, 194, 48),
             "sfx": (120, 220, 160),
             "sting": (240, 130, 160),
             "ambience": (130, 180, 250)}
_LANE_HEX = {"score": "#f2c230", "sfx": "#78dca0",
             "sting": "#f082a0", "ambience": "#82b4fa"}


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > REELCUE_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _span(item, what):
    """(start, end) from start_s + end_s/duration_s."""
    start = _num(item.get("start_s"), what + " start_s")
    if item.get("end_s") is not None:
        end = _num(item.get("end_s"), what + " end_s")
    elif item.get("duration_s") is not None:
        end = start + _num(item.get("duration_s"),
                           what + " duration_s")
    else:
        raise ValueError(
            what + " needs end_s or duration_s")
    return start, end


def _dialogue_rows(dialogue):
    rows, bad = [], []
    for item in dialogue or []:
        if not isinstance(item, dict):
            raise ValueError(
                "dialogue element must be a dict")
        did, label = _text(item, "id"), _text(item, "label")
        start, end = _span(item, "dialogue")
        if not did or end <= start:
            bad.append(did or "?")
        rows.append({"id": did, "label": label,
                     "start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "duration_s": round(end - start, 6)})
    rows.sort(key=lambda r: (r["start_s"], r["id"]))
    return rows, bad


def _hit_rows(item, cid, start, end, beat_s, beats):
    """Compiled hit points + off-grid markers for a cue."""
    raw = item.get("hit_points") or []
    if not isinstance(raw, (list, tuple)):
        raise ValueError("cue hit_points must be a list")
    hits, off_grid = [], []
    for hit in raw:
        if isinstance(hit, dict):
            when = _num(hit.get("time_s",
                                hit.get("start_s")),
                        "hit time_s")
            label = _text(hit, "label")
        else:
            when, label = _num(hit, "hit time_s"), ""
        if beat_s:
            steps = round((when - start) / beat_s)
            snapped = start + steps * beat_s
            offset_ms = (when - snapped) * 1000.0
            bar = int(steps // beats) + 1
            beat = int(steps % beats) + 1
        else:
            snapped, offset_ms, bar, beat = when, 0.0, \
                None, None
        off = abs(offset_ms) > REELCUE_HIT_TOLERANCE_MS
        if off or when < start - 1e-9 \
                or when > end + 1e-9:
            off_grid.append("%s@%.3f" % (cid or "?", when))
        hits.append({"time_s": round(when, 6),
                     "label": label,
                     "snapped_s": round(snapped, 6),
                     "offset_ms": round(offset_ms, 3),
                     "bar": bar, "beat": beat,
                     "off_grid": bool(off)})
    return hits, off_grid


def _cue_rows(cues, duration):
    """Cue rows plus measured contract violations."""
    rows, bad, bad_tempos = [], [], []
    off_grid, outside = [], []
    for item in cues or []:
        if not isinstance(item, dict):
            raise ValueError("cue must be a dict")
        cid, label = _text(item, "id"), _text(item, "label")
        kind = _text(item, "kind").lower()
        start, end = _span(item, "cue")
        gain = _num(item.get("gain_db", -12.0),
                    "cue gain_db")
        fade_in = _num(item.get("fade_in_s", 0.0),
                       "cue fade_in_s")
        fade_out = _num(item.get("fade_out_s", 0.0),
                        "cue fade_out_s")
        duck = bool(item.get("duck_under_dialogue"))
        duck_db = _num(item.get("duck_db", -12.0),
                       "cue duck_db")
        key, mode = _text(item, "key"), \
            _text(item, "mode").lower()
        tempo = None
        if item.get("tempo_bpm") is not None:
            tempo = _num(item.get("tempo_bpm"),
                         "cue tempo_bpm")
        beats = 4
        if item.get("beats_per_bar") is not None:
            raw_beats = _num(item.get("beats_per_bar"),
                             "cue beats_per_bar")
            beats = int(raw_beats) \
                if raw_beats == int(raw_beats) else raw_beats
        if kind in ("score", "sting") and tempo is None:
            bad_tempos.append(cid or "?")
        if tempo is not None \
                and not (30.0 <= tempo <= 300.0):
            bad_tempos.append(cid or "?")
        if not isinstance(beats, int) \
                or not (1 <= beats <= 12):
            bad_tempos.append(cid or "?")
            beats = 4
        if not cid or kind not in REELCUE_KINDS \
                or end <= start \
                or not (-60.0 <= gain <= 6.0) \
                or fade_in < 0 or fade_out < 0 \
                or fade_in + fade_out > max(end - start, 0.0) \
                or duck_db > 0 or duck_db < -36.0 \
                or (mode and mode not in REELCUE_MODES) \
                or (key and key[0].upper() not in "ABCDEFG"):
            bad.append(cid or "?")
        if start < 0 or end > duration + 1e-9:
            outside.append(cid or "?")
        beat_s = 60.0 / tempo if tempo and tempo > 0 \
            else None
        bar_s = beat_s * beats if beat_s else None
        hits, hit_off = _hit_rows(item, cid, start, end,
                                  beat_s, beats)
        off_grid.extend(hit_off)
        if beat_s:
            steps = round(start / beat_s)
            start_offset = (start - steps * beat_s) * 1000.0
            bars = (end - start) / bar_s
        else:
            start_offset, bars = 0.0, None
        rows.append({
            "id": cid, "label": label, "kind": kind,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(end - start, 6),
            "tempo_bpm": round(tempo, 6) if tempo else None,
            "beats_per_bar": beats,
            "beat_s": round(beat_s, 6) if beat_s else None,
            "bar_s": round(bar_s, 6) if bar_s else None,
            "bars": round(bars, 6)
            if bars is not None else None,
            "start_offset_ms": round(start_offset, 3),
            "key": key, "mode": mode,
            "gain_db": round(gain, 6),
            "fade_in_s": round(fade_in, 6),
            "fade_out_s": round(fade_out, 6),
            "duck_under_dialogue": duck,
            "duck_db": round(duck_db, 6),
            "hit_points": hits})
    declared = [r["id"] for r in rows]
    rows.sort(key=lambda r: (r["start_s"], r["id"]))
    return rows, bad, bad_tempos, off_grid, outside, \
        declared != [r["id"] for r in rows]


def _union(spans, duration):
    """Covered seconds + merged spans clipped to piece."""
    covered, merged, current = 0.0, [], None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                merged.append(tuple(current))
                covered += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        merged.append(tuple(current))
        covered += current[1] - current[0]
    return covered, merged


def reelcue_compile(title, cues, duration_s, fps=24,
                    dialogue=None, captions=None):
    """Compile a declared score/SFX cue contract.

    Structural problems raise; contract violations are
    measured in stats, never guessed away."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("reelcue title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    for name, value in (("cues", cues),
                        ("dialogue", dialogue),
                        ("captions", captions)):
        _check_list(name, value)

    dialogue_rows, bad_dialogue = _dialogue_rows(dialogue)
    cue_rows, bad_cues, bad_tempos, hit_off_grid, \
        timeline_outside, out_of_order = \
        _cue_rows(cues, duration)

    overlaps, clashes = [], []
    for index, left in enumerate(cue_rows):
        for right in cue_rows[index + 1:]:
            lo = max(left["start_s"], right["start_s"])
            hi = min(left["end_s"], right["end_s"])
            if hi <= lo:
                continue
            clash = left["kind"] == right["kind"]
            overlaps.append({
                "a": left["id"], "b": right["id"],
                "kinds": [left["kind"], right["kind"]],
                "start_s": round(lo, 6),
                "end_s": round(hi, 6),
                "overlap_s": round(hi - lo, 6),
                "clash": clash})
            if clash:
                clashes.append(
                    "%s+%s" % (left["id"], right["id"]))

    masking, ducking, dialogue_used = [], [], set()
    for cue in cue_rows:
        for window in dialogue_rows:
            lo = max(cue["start_s"], window["start_s"])
            hi = min(cue["end_s"], window["end_s"])
            if hi <= lo:
                continue
            dialogue_used.add(window["id"])
            ducked = cue["duck_under_dialogue"] \
                and cue["duck_db"] <= REELCUE_DUCK_MIN_DB
            effective = cue["gain_db"] + (
                cue["duck_db"] if ducked else 0.0)
            ducking.append({
                "cue": cue["id"],
                "dialogue": window["id"],
                "start_s": round(lo, 6),
                "end_s": round(hi, 6),
                "overlap_s": round(hi - lo, 6),
                "ducked": bool(ducked),
                "duck_db": cue["duck_db"] if ducked else 0.0,
                "effective_gain_db": round(effective, 6)})
            if cue["gain_db"] > REELCUE_MASK_GAIN_DB \
                    and not ducked:
                masking.append("%s>%s" % (cue["id"],
                                          window["id"]))
    for window in dialogue_rows:
        if window["start_s"] < 0 \
                or window["end_s"] > duration + 1e-9:
            timeline_outside.append(window["id"] or "?")

    peak, peak_at = 0.0, 0.0
    instants = sorted({0.0}
                      | {r["start_s"] for r in cue_rows}
                      | {w["start_s"]
                         for w in dialogue_rows})
    for when in instants:
        if when < 0 or when >= duration:
            continue
        in_dialogue = any(
            w["start_s"] <= when < w["end_s"]
            for w in dialogue_rows)
        total = 0.0
        for cue in cue_rows:
            if cue["start_s"] <= when < cue["end_s"]:
                gain = cue["gain_db"]
                if in_dialogue \
                        and cue["duck_under_dialogue"]:
                    gain += cue["duck_db"]
                total += 10.0 ** (gain / 20.0)
        if total > peak:
            peak, peak_at = total, when
    headroom_db = -20.0 * math.log10(peak) \
        if peak > 0 else None

    score_covered, score_spans = _union(
        [(r["start_s"], r["end_s"]) for r in cue_rows
         if r["kind"] == "score"], duration)
    gaps, cursor = [], 0.0
    for start, end in score_spans:
        if start - cursor > REELCUE_GAP_WARN_S:
            gaps.append({"start_s": round(cursor, 6),
                         "end_s": round(start, 6),
                         "gap_s": round(start - cursor, 6)})
        cursor = max(cursor, end)
    if duration - cursor > REELCUE_GAP_WARN_S:
        gaps.append({"start_s": round(cursor, 6),
                     "end_s": round(duration, 6),
                     "gap_s": round(duration - cursor, 6)})

    caption_rows, caption_spans, fast_captions = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        words_per_s = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(words_per_s, 6)})
        caption_spans.append((start, end))
        if words_per_s > 4.0:
            fast_captions.append(text[:24])
    caption_covered, _merged = _union(caption_spans,
                                      duration)

    seen, labels = {}, {}
    for row in cue_rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    for row in cue_rows + dialogue_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "cues": cue_rows, "dialogue": dialogue_rows,
        "overlaps": overlaps, "ducking": ducking,
        "score_gaps": gaps, "captions": caption_rows,
        "stats": {
            "cues": len(cue_rows),
            "kinds": {kind: sum(
                1 for r in cue_rows if r["kind"] == kind)
                for kind in REELCUE_KINDS},
            "dialogue_windows": len(dialogue_rows),
            "total_frames": int(round(duration * fps_value)),
            "hit_points": sum(len(r["hit_points"])
                              for r in cue_rows),
            "max_hit_offset_ms": round(max(
                (abs(h["offset_ms"]) for r in cue_rows
                 for h in r["hit_points"]), default=0.0), 3),
            "overlaps": len(overlaps),
            "clashes": sorted(set(clashes)),
            "masking": sorted(set(masking)),
            "ducked_windows": sum(
                1 for d in ducking if d["ducked"]),
            "peak_linear": round(peak, 6),
            "peak_at_s": round(peak_at, 6),
            "headroom_db": round(headroom_db, 6)
            if headroom_db is not None else None,
            "score_coverage": round(
                score_covered / duration, 6),
            "score_gap_s": round(
                sum(g["gap_s"] for g in gaps), 6),
            "bad_cues": sorted(set(bad_cues)),
            "bad_tempos": sorted(set(bad_tempos)),
            "bad_dialogue": sorted(set(bad_dialogue)),
            "duplicate_cues": sorted(
                k for k, v in seen.items() if v > 1),
            "hit_off_grid": sorted(set(hit_off_grid)),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in
                           cue_rows + dialogue_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "gap_cues": ["%.2f-%.2f" % (g["start_s"],
                                        g["end_s"])
                         for g in gaps],
            "long_cues": [r["id"] for r in cue_rows
                          if r["duration_s"]
                          > REELCUE_LONG_CUE_S],
            "fast_tempos": [r["id"] for r in cue_rows
                            if r["tempo_bpm"]
                            and r["tempo_bpm"]
                            > REELCUE_FAST_TEMPO_BPM],
            "tight_headroom": bool(
                headroom_db is not None
                and 0.0 <= headroom_db
                < REELCUE_TIGHT_HEADROOM_DB),
            "unused_dialogue": [
                w["id"] for w in dialogue_rows
                if w["id"] not in dialogue_used],
            "out_of_order": bool(out_of_order),
            "caption_coverage": round(
                caption_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_cues": not cue_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def reelcue_at(title, cues, duration_s, time_s, **kwargs):
    """Active cues, ducking and next hit at one time;
    out-of-range refused."""
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    active = [r for r in req["cues"]
              if r["start_s"] <= when < r["end_s"]
              or (when == req["duration_s"]
                  and r["end_s"] == when)]
    windows = [w for w in req["dialogue"]
               if w["start_s"] <= when < w["end_s"]]
    hits = [(h["time_s"], r["id"]) for r in req["cues"]
            for h in r["hit_points"] if h["time_s"] >= when]
    next_hit = min(hits) if hits else None
    return {
        "t": round(when, 6),
        "frame": int(round(when * req["fps"])),
        "active": [r["id"] for r in active],
        "kinds": [r["kind"] for r in active],
        "dialogue": [w["id"] for w in windows],
        "ducked": [r["id"] for r in active
                   if windows and r["duck_under_dialogue"]],
        "effective_gain_db": {
            r["id"]: round(r["gain_db"] + (
                r["duck_db"] if windows
                and r["duck_under_dialogue"] else 0.0), 6)
            for r in active},
        "next_hit": ({"time_s": next_hit[0],
                      "cue": next_hit[1]}
                     if next_hit else None)}


def reelcue_cuesheet_json_text(title, cues, duration_s,
                               **kwargs):
    """Exportable cue sheet as JSON text."""
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "headroom_db": req["stats"]["headroom_db"],
               "score_coverage":
                   req["stats"]["score_coverage"],
               "sha256": req["sha256"],
               "cues": req["cues"],
               "dialogue": req["dialogue"],
               "overlaps": req["overlaps"],
               "ducking": req["ducking"],
               "score_gaps": req["score_gaps"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def reelcue_cuesheet_csv_text(title, cues, duration_s,
                              **kwargs):
    """Cue-sheet rows as CSV text."""
    payload = json.loads(reelcue_cuesheet_json_text(
        title, cues, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["cue", "label", "kind", "start_s",
                     "end_s", "duration_s", "tempo_bpm",
                     "beats_per_bar", "key", "mode",
                     "gain_db", "fade_in_s", "fade_out_s",
                     "duck_under_dialogue", "duck_db",
                     "hit_points"])
    for row in payload["cues"]:
        writer.writerow([
            row["id"], row["label"], row["kind"],
            row["start_s"], row["end_s"], row["duration_s"],
            row["tempo_bpm"], row["beats_per_bar"],
            row["key"], row["mode"], row["gain_db"],
            row["fade_in_s"], row["fade_out_s"],
            row["duck_under_dialogue"], row["duck_db"],
            len(row["hit_points"])])
    return buffer.getvalue()


def reelcue_chapters_text(title, cues, duration_s, **kwargs):
    """One chapter line per cue + dialogue + hit rows."""
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    rows = []
    for cue in req["cues"]:
        rows.append(
            "cue %s %s %.2f-%.2f tempo %s key %s %s "
            "gain %.1f duck %s %s"
            % (cue["id"], cue["kind"], cue["start_s"],
               cue["end_s"], cue["tempo_bpm"],
               cue["key"] or "none", cue["mode"] or "none",
               cue["gain_db"],
               cue["duck_db"] if cue["duck_under_dialogue"]
               else "off", cue["label"]))
        for hit in cue["hit_points"]:
            rows.append(
                "hit %s %.3f bar %s beat %s offset %.1fms %s"
                % (cue["id"], hit["time_s"], hit["bar"],
                   hit["beat"], hit["offset_ms"],
                   hit["label"]))
    for window in req["dialogue"]:
        rows.append(
            "dialogue %s %.2f-%.2f %s"
            % (window["id"], window["start_s"],
               window["end_s"], window["label"]))
    return "\n".join(rows) + "\n"


def reelcue_manifest_text(title, cues, duration_s, **kwargs):
    """Reelcue manifest with cue counts."""
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# reelcue %s %.3fs %dfps %d cues "
            "score %d sfx %d sting %d ambience %d "
            "hits %d headroom %s score-cover %.0f%% "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["cues"], st["kinds"]["score"],
               st["kinds"]["sfx"], st["kinds"]["sting"],
               st["kinds"]["ambience"], st["hit_points"],
               st["headroom_db"],
               100 * st["score_coverage"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for cue in req["cues"]:
        rows.append(
            "cue %s %s %.2f-%.2f tempo %s gain %.1f %s"
            % (cue["id"], cue["kind"], cue["start_s"],
               cue["end_s"], cue["tempo_bpm"],
               cue["gain_db"], cue["label"]))
    rows.append(
        "clashes %s masking %s gaps %s"
        % (st["clashes"] or "none",
           st["masking"] or "none",
           st["gap_cues"] or "none"))
    return "\n".join(rows) + "\n"


def _lanes(req):
    """(lane name, rows) per kind + dialogue lane."""
    return [(lane, req["dialogue"] if lane == "dialogue"
             else [r for r in req["cues"]
                   if r["kind"] == lane])
            for lane in list(REELCUE_KINDS) + ["dialogue"]]


def reelcue_png_bytes(title, cues, duration_s, **kwargs):
    """Cue lanes per kind + dialogue + hit sheet."""
    from PIL import Image, ImageDraw
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 760), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "reelcue %s: %d cues score %d sfx %d "
              "sting %d ambience %d hits %d"
              % (req["title"], st["cues"],
                 st["kinds"]["score"], st["kinds"]["sfx"],
                 st["kinds"]["sting"],
                 st["kinds"]["ambience"], st["hit_points"]),
              fill=(240, 240, 245))
    duration = max(req["duration_s"], 0.001)
    for index, (lane, rows) in enumerate(_lanes(req)):
        y0 = 70 + index * 92
        draw.rectangle([30, y0, 1070, y0 + 76],
                       outline=(200, 200, 215), width=2)
        draw.text((40, y0 + 6), lane, fill=(240, 240, 245))
        for row in rows:
            x0 = 150 + int(900 * row["start_s"] / duration)
            x1 = 150 + int(900 * row["end_s"] / duration)
            colour = (200, 200, 215) if lane == "dialogue" \
                else _LANE_RGB[lane]
            draw.rectangle([x0, y0 + 28, max(x1, x0 + 4),
                            y0 + 62], fill=(52, 72, 110),
                           outline=colour)
            draw.text((x0 + 4, y0 + 34),
                      "%s %s" % (row["id"],
                                 row["label"][:18]),
                      fill=(240, 240, 245))
            for hit in row.get("hit_points") or []:
                hx = 150 + int(
                    900 * hit["time_s"] / duration)
                draw.line([hx, y0 + 24, hx, y0 + 68],
                          fill=colour, width=2)
    notes = [
        "headroom %s dB peak %.3f at %.2fs score-cover "
        "%.0f%% gaps %s"
        % (st["headroom_db"], st["peak_linear"],
           st["peak_at_s"], 100 * st["score_coverage"],
           st["gap_cues"] or "none"),
        "clashes %s masking %s ducked %d captions %.0f%%"
        % (st["clashes"] or "none",
           st["masking"] or "none", st["ducked_windows"],
           100 * st["caption_coverage"]),
        "reelcue sha %s" % req["sha256"][:16]]
    y = 560
    for note in notes:
        draw.text((30, y), note[:88], fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def reelcue_svg_text(title, cues, duration_s, **kwargs):
    """Cue lanes + hit marks as SVG."""
    req = reelcue_compile(title, cues, duration_s, **kwargs)
    duration = max(req["duration_s"], 0.001)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="640">',
           '<rect width="1100" height="640" '
           'fill="#181820"/>']
    for index, (lane, rows) in enumerate(_lanes(req)):
        y0 = 50 + index * 100
        out.append(
            '<rect id="lane-%s" x="30" y="%d" width="1040" '
            'height="84" fill="none" stroke="#c8c8d7" '
            'stroke-width="2"/>' % (lane, y0))
        out.append(
            '<text x="40" y="%d" fill="#f0f0f5" '
            'font-size="13">%s</text>' % (y0 + 20, lane))
        for row in rows:
            x0 = 150 + int(900 * row["start_s"] / duration)
            width = max(4, int(900 * (
                row["end_s"] - row["start_s"]) / duration))
            colour = "#c8c8d7" if lane == "dialogue" \
                else _LANE_HEX[lane]
            out.append(
                '<rect id="cue-%s" x="%d" y="%d" width="%d" '
                'height="40" fill="#34486e" stroke="%s"/>'
                % (row["id"], x0, y0 + 30, width, colour))
            out.append(
                '<text x="%d" y="%d" fill="#f0f0f5" '
                'font-size="12">%s %s</text>'
                % (x0 + 4, y0 + 54, row["id"], row["label"]))
            for hit in row.get("hit_points") or []:
                hx = 150 + int(
                    900 * hit["time_s"] / duration)
                out.append(
                    '<line id="hit-%s-%.3f" x1="%d" y1="%d" '
                    'x2="%d" y2="%d" stroke="%s" '
                    'stroke-width="2"/>'
                    % (row["id"], hit["time_s"], hx, y0 + 26,
                       hx, y0 + 76, colour))
    out.append(
        '<text x="30" y="590" fill="#b4f0c8" '
        'font-size="13">reelcue %s: %d cues, hits %d, '
        'headroom %s dB</text>'
        % (req["title"], req["stats"]["cues"],
           req["stats"]["hit_points"],
           req["stats"]["headroom_db"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "dialogue": d.get("dialogue"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("reelcue-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("reelcue-licence", "error",
            "licence %r is not contract-only "
            "(bmz404/ReelCue MIT per listing only, licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = reelcue_compile(
            d.get("title"), d.get("cues"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("reelcue-invalid-input", "error", str(exc),
            "declare cues the compiler can hold", "cues")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cues": st["cues"],
                 "hit_points": st["hit_points"],
                 "headroom_db": st["headroom_db"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_cues"], "reelcue-empty-cues", "error",
             "no cues declared",
             "declare score/SFX cues", "cues"),
            (st["duplicate_cues"], "reelcue-duplicate-id",
             "error",
             "duplicate cue id(s) %s"
             % (st["duplicate_cues"],),
             "one id per cue", "cues"),
            (st["bad_cues"] or st["bad_dialogue"],
             "reelcue-bad-cue", "error",
             "bad cue(s) %s bad dialogue %s"
             % (st["bad_cues"], st["bad_dialogue"]),
             "kind, span, gain, fades, key/mode", "cues"),
            (st["bad_tempos"], "reelcue-bad-tempo", "error",
             "bad or missing tempo on cue(s): %s"
             % (st["bad_tempos"],),
             "score/sting tempo 30..300, beats/bar 1..12",
             "grid"),
            (st["hit_off_grid"], "reelcue-hit-off-grid",
             "error",
             "hit point(s) off grid beyond %.0fms: %s"
             % (REELCUE_HIT_TOLERANCE_MS,
                st["hit_off_grid"]),
             "snap hits to the bar/beat grid", "grid"),
            (st["clashes"], "reelcue-overlap-clash", "error",
             "same-kind cue overlap(s): %s"
             % (st["clashes"],),
             "separate same-kind cues", "overlap"),
            (st["masking"], "reelcue-dialogue-masking",
             "error",
             "loud cue(s) mask dialogue: %s"
             % (st["masking"],),
             "duck under dialogue or lower gain", "ducking"),
            (st["headroom_db"] is not None
             and st["headroom_db"] < 0,
             "reelcue-clipping", "error",
             "estimated peak %.3f clips (headroom "
             "%.2f dB)" % (st["peak_linear"],
                            st["headroom_db"] or 0.0),
             "lower gains for headroom", "headroom"),
            (st["timeline_outside"],
             "reelcue-timeline-outside", "error",
             "cue/dialogue/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep cues inside the duration", "captioned"),
            (st["caption_coverage"] < 0.5,
             "reelcue-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline" % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "reelcue-unlabelled",
             "warning",
             "unlabelled id(s) %s" % (st["unlabelled"],),
             "label every cue and dialogue window", "cues"),
            (st["gap_cues"], "reelcue-score-gap", "warning",
             "score coverage gap(s): %s"
             % (st["gap_cues"],),
             "cover or declare the silence", "overlap"),
            (st["long_cues"], "reelcue-long-cue", "warning",
             "cue(s) over %.0fs: %s"
             % (REELCUE_LONG_CUE_S, st["long_cues"]),
             "split long cues", "cues"),
            (st["fast_tempos"], "reelcue-fast-tempo",
             "warning",
             "tempo over %.0f bpm on: %s"
             % (REELCUE_FAST_TEMPO_BPM,
                st["fast_tempos"]),
             "check the tempo declaration", "grid"),
            (st["tight_headroom"], "reelcue-tight-headroom",
             "warning",
             "headroom only %.2f dB"
             % (st["headroom_db"] or 0.0,),
             "leave loudness headroom", "headroom"),
            (st["unused_dialogue"], "reelcue-unused",
             "warning",
             "dialogue window(s) under no cue: %s"
             % (st["unused_dialogue"],),
             "use or drop declared windows", "ducking"),
            (st["duplicate_labels"],
             "reelcue-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per item", "cues"),
            (st["out_of_order"], "reelcue-out-of-order",
             "warning", "cues declared out of start order",
             "declare cues in timeline order", "cues"),
            (st["fast_captions"], "reelcue-fast-caption",
             "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed", "captioned"),
        ]
        for fired, code, severity, message, hint, \
                guarantee in checks:
            if fired:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("reelcue-rendered-mismatch", "error",
                    "rendered reelcue compile differs "
                    "from reelcue_compile output",
                    "ship reelcue_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in REELCUE_STATUSES:
        add("reelcue-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("reelcue-output-failed", "error",
            "reelcue marked failed",
            "recompile the cues; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "reelcue", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "reelcue",
        ("board", "licence", "title", "cues",
         "duration_s"),
        _compile_kwargs)


def reelcue_plan(d):
    """Plan the reelcue gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "cues", "duration_s", "fps", "dialogue",
    "captions", "rendered":
    <reelcue_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("reelcue", _normalise,
                      _evaluate, d)


def reelcue_check(plan):
    """Validate a :func:`reelcue_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("reelcue", "a",
                       _evaluate,
                       reelcue_coverage, plan)


def reelcue_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(reelcue_check,
                        reelcue_text, plan)


def reelcue_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("reelcue",
                      reelcue_check, plan)


def reelcue_coverage():
    """The seven reelcue guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared cues itself (kinds, spans,
    tempo bar/beat grid, hit offsets, overlaps,
    dialogue ducking, headroom, score gaps, cue-sheet
    JSON/CSV export, caption coverage); the cue host
    (bmz404/ReelCue MIT per listing only, licence
    unverified, contract only), audio rendering and
    host file write stay outside."""
    return _gate_coverage(
        REELCUE_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("cues", "covered",
             "kinds, spans, gain, fades, key/mode"),
            ("grid", "covered",
             "tempo, bars/beats, hit offsets"),
            ("overlap", "covered",
             "same-kind clashes, score gaps"),
            ("ducking", "covered",
             "dialogue windows, duck depth/timing"),
            ("headroom", "covered",
             "peak estimate, cue-sheet JSON/CSV"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, cues,
    duration_s} فيُجمَّع الجدول هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("reelcue needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cues") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "reelcue needs rendered, or "
                "title+cues+duration_s")
        bundle["rendered"] = reelcue_compile(
            bundle["title"], bundle["cues"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = reelcue_report(reelcue_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إشارات الموسيقى والمؤثرات: إشارات "
        "معلنة score وsfx وsting وambience ببداية "
        "ونهاية وكسب وخبو ومفتاح ومقام وإيقاع "
        "وضربات مازورة ونقاط ضرب تُجمَّع إلى شبكة "
        "مازورة وضربة بانحراف ملي ثانية وتداخلات "
        "نوع واحد متصادمة وخفض تحت نوافذ الحوار أو "
        "حجبها وهامش علوّ صوت وفجوات تغطية موسيقى "
        "وجدول إشارات JSON وCSV، وخارج الشبكة "
        "والمتصادم والحاجب والقاصّ والمجهول يحظرون، "
        "وورقة مسارات PNG ومخطط SVG وفصول وبيان "
        "قبل الشحن (reelcue score sfx sting ambience "
        "cues tempo bar beat hit points ducking "
        "dialogue headroom cue sheet)",
        "board{name}, licence, title, cues, "
        "duration_s, fps?, dialogue?, captions?, "
        "rendered? | title+cues+duration_s, "
        "accepted?"),
}
