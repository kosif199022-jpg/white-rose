"""بوابة طاقة الحركة (film.motionenergy).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``motionenergy`` في القلم الحي (run146):
عناصر معلنة بمعرّف وعنوان ووزن وإطارات مفتاحية
(زمن وx وy وحجم وعتامة مُطبَّعة) تُستوفى حتميًا
لكل إطار، فتُجمع سرعة كل عنصر ومعدل حجمه
وعتامته موزونة في مسار طاقة حركة بمتوسط وذروة،
وتُقاس مناطق الموت تحت العتبة (الطويلة تحظر)
والطفرات فوق المتوسط، وتُعيَّن لقطات ثابتة
بكود زمني موزعة بالتساوي مع إزاحات قشر بصل،
ويُصدَّر المسار JSON وCSV، وتُقاس تغطية
التعليقات. نموذج litterthanlit/continuity مدروس
منها (Apache-2.0 حسب القائمة فقط، رخصة غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
برنامج استمرارية حقيقي نُفّذ أو لُقطت لقطات.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.inkstudio`` يجمّع خلايا وأشباح
قشر بصل، وبوابات ``gates_motion`` تفحص توقيت
ومزامنة شفاه وتعبيرًا، و``motion.craft`` حرفة
قوس وحلقات وضغط/تمدد، وrig_motion هيكل أطراف؛
لا شيء قبلها حوّل إطارات عناصر معلنة إلى مسار
طاقة حركة لكل إطار بمناطق موت وطفرات ولقطات
ثابتة بكود زمني وإزاحات قشر بصل.

- :func:`motionenergy_compile` تجميع مسار الطاقة.
- :func:`motionenergy_at` الطاقة وحالة العناصر
  عند لحظة.
- :func:`motionenergy_track_json_text` مسار JSON.
- :func:`motionenergy_track_csv_text` مسار CSV.
- :func:`motionenergy_png_bytes` ورقة طاقة PNG.
- :func:`motionenergy_svg_text` مخطط طاقة SVG.
- :func:`motionenergy_chapters_text` فصول اللقطات.
- :func:`motionenergy_manifest_text` بيان التجميع.
- البوابة ``motionenergy_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, elements, duration_s, fps, captions,
  dead_threshold, dead_min_s, spike_factor, stills,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف litterthanlit/continuity (رخصة غير
موثقة، عقد فقط) ولقط اللقطات وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.motionenergy"

MOTIONENERGY_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(litterthanlit/continuity Apache-2.0 per listing "
     "only, licence unverified; host stays outside, "
     "no code copied)"),
    ("elements", "every element declares an id, a "
     "weight and keyframes; duplicate ids, malformed "
     "elements and zero-weight elements are measured, "
     "never guessed"),
    ("keyframes", "every keyframe declares a time and "
     "normalised x/y/scale/opacity; duplicate times, "
     "out-of-order declarations and keyframes outside "
     "the timeline are measured, never guessed"),
    ("energy", "declared keyframes are interpolated "
     "deterministically per frame; per-element speed, "
     "scale rate and opacity rate combine into a "
     "weighted motion-energy track with mean and peak"),
    ("deadzones", "sustained energy under the dead "
     "threshold is measured as dead zones (long ones "
     "block) and energy far above the mean is measured "
     "as spikes"),
    ("stills", "timecoded contact-sheet stills are "
     "sampled evenly across the piece and onion-skin "
     "strip offsets/alphas are compiled; the energy "
     "track exports as JSON and CSV"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
MOTIONENERGY_STATUSES = ("completed", "failed")
MOTIONENERGY_MAX_ITEMS = 65536
MOTIONENERGY_DEAD_THRESHOLD = 0.02
MOTIONENERGY_DEAD_MIN_S = 1.0
MOTIONENERGY_SPIKE_FACTOR = 3.0
MOTIONENERGY_DEFAULT_STILLS = 12
MOTIONENERGY_ONION_OFFSETS = (-2, -1, 0, 1, 2)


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
            or len(value) > MOTIONENERGY_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _element_rows(elements, duration):
    rows, bad_elements, bad_keys = [], [], []
    outside, out_of_order = [], []
    for item in elements or []:
        if not isinstance(item, dict):
            raise ValueError("element must be a dict")
        eid = _text(item, "id")
        weight = _num(item.get("weight", 1.0),
                      "element weight")
        raw_keys = item.get("keyframes")
        _check_list("keyframes", raw_keys)
        keys = []
        for key in raw_keys or []:
            if not isinstance(key, dict):
                raise ValueError("keyframe must be a dict")
            when = _num(key.get("t"), "keyframe t")
            x = _num(key.get("x"), "keyframe x")
            y = _num(key.get("y"), "keyframe y")
            scale = _num(key.get("scale", 1.0),
                         "keyframe scale")
            opacity = _num(key.get("opacity", 1.0),
                           "keyframe opacity")
            if not (-1.0 <= x <= 2.0) \
                    or not (-1.0 <= y <= 2.0) \
                    or scale <= 0 or scale > 10.0 \
                    or not (0.0 <= opacity <= 1.0):
                bad_keys.append("%s@%.3f" % (eid or "?", when))
            if when < 0 or when > duration + 1e-9:
                outside.append(eid or "?")
            keys.append({"t": round(when, 6),
                         "x": round(x, 6),
                         "y": round(y, 6),
                         "scale": round(scale, 6),
                         "opacity": round(opacity, 6)})
        declared = [k["t"] for k in keys]
        if declared != sorted(declared):
            out_of_order.append(eid or "?")
        if len(set(declared)) != len(declared):
            bad_keys.append("%s@dup" % (eid or "?"))
        keys.sort(key=lambda k: k["t"])
        if not eid or not keys or weight < 0 \
                or weight > 10.0:
            bad_elements.append(eid or "?")
        rows.append({"id": eid, "label": _text(item, "label"),
                     "weight": round(weight, 6),
                     "keyframes": keys})
    return rows, bad_elements, bad_keys, outside, out_of_order


def _sample(keys, when):
    """Interpolated state + rates at one time."""
    if not keys:
        return (0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0)
    if len(keys) == 1 or when < keys[0]["t"] \
            or when >= keys[-1]["t"]:
        k = keys[0] if (len(keys) == 1
                        or when < keys[0]["t"]) else keys[-1]
        return (k["x"], k["y"], k["scale"], k["opacity"],
                0.0, 0.0, 0.0)
    for a, b in zip(keys, keys[1:]):
        if a["t"] <= when < b["t"]:
            span = b["t"] - a["t"]
            if span <= 0:
                continue
            f = (when - a["t"]) / span
            return (
                a["x"] + f * (b["x"] - a["x"]),
                a["y"] + f * (b["y"] - a["y"]),
                a["scale"] + f * (b["scale"] - a["scale"]),
                a["opacity"] + f * (b["opacity"]
                                    - a["opacity"]),
                math.hypot((b["x"] - a["x"]) / span,
                           (b["y"] - a["y"]) / span),
                (b["scale"] - a["scale"]) / span,
                (b["opacity"] - a["opacity"]) / span)
    k = keys[-1]
    return (k["x"], k["y"], k["scale"], k["opacity"],
            0.0, 0.0, 0.0)


def _runs(values, predicate):
    runs, start = [], None
    for index, value in enumerate(values):
        if predicate(value) and start is None:
            start = index
        if not predicate(value) and start is not None:
            runs.append((start, index))
            start = None
    if start is not None:
        runs.append((start, len(values)))
    return runs


def _timecode(when, fps):
    frame = int(round(when * fps))
    secs, ff = divmod(frame, fps)
    mins, ss = divmod(secs, 60)
    hh, mm = divmod(mins, 60)
    return "%02d:%02d:%02d:%02d" % (hh, mm, ss, ff)


def _caption_rows(captions, duration, outside):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, covered, fast


def _dups(rows):
    seen = {}
    for row in rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def motionenergy_compile(title, elements, duration_s,
                         fps=24, captions=None,
                         dead_threshold=(
                             MOTIONENERGY_DEAD_THRESHOLD),
                         dead_min_s=MOTIONENERGY_DEAD_MIN_S,
                         spike_factor=(
                             MOTIONENERGY_SPIKE_FACTOR),
                         stills=MOTIONENERGY_DEFAULT_STILLS):
    """Compile a declared motion-energy contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("motionenergy title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    threshold = _num(dead_threshold, "dead_threshold")
    if threshold < 0:
        raise ValueError("dead_threshold >= 0")
    dead_min = _num(dead_min_s, "dead_min_s")
    if dead_min <= 0:
        raise ValueError("dead_min_s must be positive")
    spike = _num(spike_factor, "spike_factor")
    if spike <= 1.0:
        raise ValueError("spike_factor must exceed 1")
    still_count = _num(stills, "stills")
    if still_count != int(still_count) \
            or not (1 <= still_count <= 256):
        raise ValueError("stills must be 1..256")
    still_count = int(still_count)
    _check_list("elements", elements)
    _check_list("captions", captions)

    element_rows, bad_elements, bad_keyframes, \
        timeline_outside, out_of_order_ids = \
        _element_rows(elements, duration)

    total_frames = max(1, int(round(duration * fps_value)))
    track = []
    for frame in range(total_frames):
        when = frame / fps_value
        rows, total = [], 0.0
        for row in element_rows:
            x, y, scale, opacity, speed, srate, orate = \
                _sample(row["keyframes"], when)
            energy = row["weight"] * (
                speed + 0.5 * abs(srate) + abs(orate))
            total += energy
            rows.append({
                "id": row["id"],
                "x": round(x, 6), "y": round(y, 6),
                "scale": round(scale, 6),
                "opacity": round(opacity, 6),
                "speed": round(speed, 6),
                "scale_rate": round(srate, 6),
                "opacity_rate": round(orate, 6),
                "energy": round(energy, 6)})
        track.append({"frame": frame,
                      "t": round(when, 6),
                      "energy": round(total, 6),
                      "elements": rows})
    energies = [r["energy"] for r in track]
    mean_energy = sum(energies) / len(energies) \
        if energies else 0.0
    peak_energy = max(energies) if energies else 0.0
    peak_row = max(track, key=lambda r: r["energy"]) \
        if track else {"t": 0.0, "frame": 0}

    dead_zones = []
    for a, b in _runs(energies, lambda v: v < threshold):
        span = (b - a) / fps_value
        if span >= dead_min - 1e-9:
            dead_zones.append({
                "start_s": round(a / fps_value, 6),
                "end_s": round(b / fps_value, 6),
                "duration_s": round(span, 6),
                "frames": b - a,
                "mean_energy": round(
                    sum(energies[a:b]) / (b - a), 6),
                "long": bool(span >= 2 * dead_min - 1e-9)})
    spike_limit = max(spike * mean_energy, threshold)
    spikes = []
    for a, b in _runs(energies, lambda v: v > spike_limit):
        peak_i = max(range(a, b), key=lambda i: energies[i])
        spikes.append({
            "start_s": round(a / fps_value, 6),
            "end_s": round(b / fps_value, 6),
            "frames": b - a,
            "peak_energy": round(energies[peak_i], 6),
            "peak_at_s": round(peak_i / fps_value, 6)})

    still_rows = []
    for index in range(still_count):
        when = (index + 0.5) * duration / still_count
        frame = min(total_frames - 1,
                    int(round(when * fps_value)))
        still_rows.append({
            "index": index, "t": round(when, 6),
            "frame": frame,
            "timecode": _timecode(when, fps_value),
            "energy": track[frame]["energy"]
            if track else 0.0})
    onion = [{"offset_frames": off,
              "offset_s": round(off / fps_value, 6),
              "alpha": 1.0 if off == 0
              else round(0.5 / abs(off), 6)}
             for off in MOTIONENERGY_ONION_OFFSETS]

    caption_rows, cap_covered, fast_captions = \
        _caption_rows(captions, duration, timeline_outside)
    labels = {}
    for row in element_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    element_energy = {}
    for row in element_rows:
        vals = [r["elements"][i]["energy"]
                for i, e in enumerate(element_rows)
                if e["id"] == row["id"]
                for r in track]
        element_energy[row["id"]] = {
            "mean": round(sum(vals) / len(vals), 6)
            if vals else 0.0,
            "peak": round(max(vals), 6) if vals else 0.0}
    static = [r["id"] for r in element_rows
              if element_energy[r["id"]]["peak"] <= 0.0]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "dead_threshold": round(threshold, 6),
        "dead_min_s": round(dead_min, 6),
        "spike_factor": round(spike, 6),
        "elements": element_rows,
        "track": track,
        "dead_zones": dead_zones,
        "spikes": spikes,
        "stills": still_rows,
        "onion": onion,
        "captions": caption_rows,
        "stats": {
            "elements": len(element_rows),
            "keyframes": sum(len(r["keyframes"])
                             for r in element_rows),
            "total_frames": total_frames,
            "mean_energy": round(mean_energy, 6),
            "peak_energy": round(peak_energy, 6),
            "peak_at_s": round(peak_row["t"], 6),
            "peak_frame": peak_row["frame"],
            "element_energy": element_energy,
            "dead_zones": len(dead_zones),
            "dead_zone_spans": [
                [z["start_s"], z["end_s"]]
                for z in dead_zones],
            "long_dead_zones": [
                [z["start_s"], z["end_s"]]
                for z in dead_zones if z["long"]],
            "spikes": len(spikes),
            "spike_peaks": [s["peak_at_s"] for s in spikes],
            "stills": len(still_rows),
            "bad_elements": sorted(set(bad_elements)),
            "bad_keyframes": sorted(set(bad_keyframes)),
            "duplicate_elements": _dups(element_rows),
            "timeline_outside":
                sorted(set(timeline_outside)),
            "unlabelled": [r["id"] for r in element_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "out_of_order": sorted(set(out_of_order_ids)),
            "static_elements": static,
            "unused_elements": [r["id"] for r in element_rows
                                if r["weight"] == 0],
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_elements": not element_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def motionenergy_at(title, elements, duration_s, time_s,
                    **kwargs):
    """Energy + per-element state at one time;
    out-of-range refused."""
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    frame = min(req["stats"]["total_frames"] - 1,
                int(round(when * req["fps"])))
    row = req["track"][frame]
    return {
        "t": round(when, 6),
        "frame": frame,
        "energy": row["energy"],
        "mean_energy": req["stats"]["mean_energy"],
        "peak_energy": req["stats"]["peak_energy"],
        "elements": {e["id"]: e for e in row["elements"]},
        "in_dead_zone": any(
            z["start_s"] <= when < z["end_s"]
            for z in req["dead_zones"]),
        "next_still": next(
            (s for s in req["stills"] if s["t"] >= when),
            None)}


def motionenergy_track_json_text(title, elements,
                                 duration_s, **kwargs):
    """Exportable per-frame energy track as JSON text."""
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "mean_energy": req["stats"]["mean_energy"],
               "peak_energy": req["stats"]["peak_energy"],
               "peak_at_s": req["stats"]["peak_at_s"],
               "sha256": req["sha256"],
               "elements": req["elements"],
               "track": req["track"],
               "dead_zones": req["dead_zones"],
               "spikes": req["spikes"],
               "stills": req["stills"],
               "onion": req["onion"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def motionenergy_track_csv_text(title, elements,
                                duration_s, **kwargs):
    """Per-frame energy rows as CSV text."""
    payload = json.loads(motionenergy_track_json_text(
        title, elements, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "t", "energy"]
                    + [e["id"] for e in payload["elements"]])
    for row in payload["track"]:
        writer.writerow(
            [row["frame"], row["t"], row["energy"]]
            + [e["energy"] for e in row["elements"]])
    return buffer.getvalue()


def motionenergy_chapters_text(title, elements,
                               duration_s, **kwargs):
    """One chapter line per still + dead/spike rows."""
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    rows = []
    for still in req["stills"]:
        rows.append(
            "still %d %s frame %d t %.2f energy %.4f"
            % (still["index"], still["timecode"],
               still["frame"], still["t"],
               still["energy"]))
    for zone in req["dead_zones"]:
        rows.append(
            "dead-zone %.2f-%.2f %.2fs mean %.4f%s"
            % (zone["start_s"], zone["end_s"],
               zone["duration_s"], zone["mean_energy"],
               " long" if zone["long"] else ""))
    for spike in req["spikes"]:
        rows.append(
            "spike %.2f-%.2f peak %.4f at %.2f"
            % (spike["start_s"], spike["end_s"],
               spike["peak_energy"], spike["peak_at_s"]))
    rows.append("onion " + " ".join(
        "%+d@%.2f" % (o["offset_frames"], o["alpha"])
        for o in req["onion"]))
    return "\n".join(rows) + "\n"


def motionenergy_manifest_text(title, elements,
                               duration_s, **kwargs):
    """Motionenergy manifest with energy counts."""
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    st = req["stats"]
    rows = ["# motionenergy %s %.3fs %dfps %d elements "
            "%d frames mean %.4f peak %.4f at %.2fs "
            "dead %d spikes %d stills %d "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["elements"], st["total_frames"],
               st["mean_energy"], st["peak_energy"],
               st["peak_at_s"], st["dead_zones"],
               st["spikes"], st["stills"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["elements"]:
        rows.append(
            "element %s weight %.2f keys %d mean %.4f "
            "peak %.4f %s"
            % (row["id"], row["weight"],
               len(row["keyframes"]),
               st["element_energy"][row["id"]]["mean"],
               st["element_energy"][row["id"]]["peak"],
               row["label"]))
    rows.append(
        "dead %s spikes %s static %s unused %s"
        % (st["dead_zone_spans"] or "none",
           st["spike_peaks"] or "none",
           st["static_elements"] or "none",
           st["unused_elements"] or "none"))
    return "\n".join(rows) + "\n"


def motionenergy_png_bytes(title, elements, duration_s,
                           **kwargs):
    """Energy chart + dead zones + stills ticks sheet."""
    from PIL import Image, ImageDraw
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    st = req["stats"]
    height = 500 + min(len(req["elements"]), 6) * 22
    img = Image.new("RGB", (1100, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "motionenergy %s: %d elements %d frames "
              "mean %.4f peak %.4f"
              % (req["title"], st["elements"],
                 st["total_frames"], st["mean_energy"],
                 st["peak_energy"]),
              fill=(240, 240, 245))
    duration = max(req["duration_s"], 0.001)
    peak = max(st["peak_energy"] * 1.15, 0.001)
    x0, x1, y0, y1 = 60, 1050, 80, 360
    draw.rectangle([x0, y0, x1, y1],
                   outline=(200, 200, 215), width=2)
    for zone in req["dead_zones"]:
        zx0 = x0 + int((x1 - x0) * zone["start_s"]
                       / duration)
        zx1 = x0 + int((x1 - x0) * zone["end_s"]
                       / duration)
        draw.rectangle([zx0, y0, max(zx1, zx0 + 3), y1],
                       fill=(90, 40, 50))
    thresh_y = y1 - int((y1 - y0)
                        * req["dead_threshold"] / peak)
    draw.line([x0, thresh_y, x1, thresh_y],
              fill=(240, 130, 160), width=2)
    mean_y = y1 - int((y1 - y0) * st["mean_energy"] / peak)
    draw.line([x0, mean_y, x1, mean_y],
              fill=(130, 180, 250), width=1)
    points = []
    for row in req["track"]:
        px = x0 + int((x1 - x0) * row["t"] / duration)
        py = y1 - int((y1 - y0) * row["energy"] / peak)
        points.append((px, py))
    if len(points) > 1:
        draw.line(points, fill=(242, 194, 48), width=3)
    for still in req["stills"]:
        sx = x0 + int((x1 - x0) * still["t"] / duration)
        draw.line([sx, y1, sx, y1 + 26],
                  fill=(120, 220, 160), width=2)
        draw.text((sx - 14, y1 + 30), still["timecode"][3:],
                  fill=(180, 240, 200))
    for index, row in enumerate(req["elements"][:6]):
        ey = y1 + 62 + index * 22
        draw.text((30, ey),
                  "%s mean %.4f peak %.4f %s"
                  % (row["id"],
                     st["element_energy"][row["id"]]["mean"],
                     st["element_energy"][row["id"]]["peak"],
                     row["label"]),
                  fill=(240, 240, 245))
    notes = [
        "dead %d spikes %d stills %d captions %.0f%% "
        "static %s"
        % (st["dead_zones"], st["spikes"], st["stills"],
           100 * st["caption_coverage"],
           st["static_elements"] or "none"),
        "motionenergy sha %s" % req["sha256"][:16]]
    y = height - 52
    for note in notes:
        draw.text((30, y), note[:88], fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def motionenergy_svg_text(title, elements, duration_s,
                          **kwargs):
    """Energy polyline + stills ticks as SVG."""
    req = motionenergy_compile(title, elements,
                               duration_s, **kwargs)
    duration = max(req["duration_s"], 0.001)
    peak = max(req["stats"]["peak_energy"], 0.001)
    height = 460
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for zone in req["dead_zones"]:
        zx = 60 + int(990 * zone["start_s"] / duration)
        zw = max(3, int(990 * (zone["end_s"]
                               - zone["start_s"])
                        / duration))
        out.append(
            '<rect id="dead-%d" x="%d" y="60" width="%d" '
            'height="280" fill="#5a2832"/>'
            % (zx, zx, zw))
    points = " ".join(
        "%d,%d" % (60 + int(990 * r["t"] / duration),
                   340 - int(280 * r["energy"] / peak))
        for r in req["track"])
    out.append(
        '<polyline id="energy" points="%s" fill="none" '
        'stroke="#f2c230" stroke-width="3"/>' % points)
    for still in req["stills"]:
        sx = 60 + int(990 * still["t"] / duration)
        out.append(
            '<line id="still-%d" x1="%d" y1="340" x2="%d" '
            'y2="366" stroke="#78dca0" stroke-width="2"/>'
            % (still["index"], sx, sx))
        out.append(
            '<text x="%d" y="384" fill="#b4f0c8" '
            'font-size="11">%s</text>'
            % (sx - 22, still["timecode"]))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">motionenergy %s: mean %.4f, '
        'peak %.4f, dead %d, spikes %d</text>'
        % (height - 20, req["title"],
           req["stats"]["mean_energy"],
           req["stats"]["peak_energy"],
           req["stats"]["dead_zones"],
           req["stats"]["spikes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "captions": d.get("captions"),
            "dead_threshold": d.get(
                "dead_threshold",
                MOTIONENERGY_DEAD_THRESHOLD),
            "dead_min_s": d.get(
                "dead_min_s", MOTIONENERGY_DEAD_MIN_S),
            "spike_factor": d.get(
                "spike_factor", MOTIONENERGY_SPIKE_FACTOR),
            "stills": d.get(
                "stills", MOTIONENERGY_DEFAULT_STILLS)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("motionenergy-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("motionenergy-licence", "error",
            "licence %r is not contract-only "
            "(litterthanlit/continuity Apache-2.0 per "
            "listing only, licence unverified; host "
            "outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = motionenergy_compile(
            d.get("title"), d.get("elements"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("motionenergy-invalid-input", "error", str(exc),
            "declare elements the compiler can hold",
            "elements")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"elements": st["elements"],
                 "frames": st["total_frames"],
                 "mean_energy": st["mean_energy"],
                 "peak_energy": st["peak_energy"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_elements"], "motionenergy-empty",
             "error", "no elements declared",
             "declare moving elements", "elements"),
            (st["duplicate_elements"],
             "motionenergy-duplicate-id", "error",
             "duplicate element id(s) %s"
             % (st["duplicate_elements"],),
             "one id per element", "elements"),
            (st["bad_elements"], "motionenergy-bad-element",
             "error", "bad element(s) %s"
             % (st["bad_elements"],),
             "id, weight 0..10, keyframes present",
             "elements"),
            (st["bad_keyframes"],
             "motionenergy-bad-keyframe", "error",
             "bad keyframe(s) %s" % (st["bad_keyframes"],),
             "x/y normalised, scale, opacity, "
             "unique times", "keyframes"),
            (st["long_dead_zones"],
             "motionenergy-dead-zone-long", "error",
             "dead zone(s) at least %.1fs: %s"
             % (2 * proof["dead_min_s"],
                st["long_dead_zones"]),
             "keep something moving or cut the hold",
             "deadzones"),
            (st["timeline_outside"],
             "motionenergy-timeline-outside", "error",
             "keyframe/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep keyframes inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "motionenergy-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline" % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "motionenergy-unlabelled",
             "warning", "unlabelled id(s) %s"
             % (st["unlabelled"],),
             "label every element", "elements"),
            (st["dead_zones"] and not st["long_dead_zones"],
             "motionenergy-dead-zone", "warning",
             "dead zone(s): %s" % (st["dead_zone_spans"],),
             "add motion or shorten the hold", "deadzones"),
            (st["spikes"], "motionenergy-spike", "warning",
             "energy spike(s) at %s" % (st["spike_peaks"],),
             "ease the fastest move", "deadzones"),
            (st["static_elements"], "motionenergy-static",
             "warning", "element(s) never move: %s"
             % (st["static_elements"],),
             "animate or drop static elements", "energy"),
            (st["unused_elements"], "motionenergy-unused",
             "warning", "zero-weight element(s): %s"
             % (st["unused_elements"],),
             "weight or drop declared elements",
             "elements"),
            (st["duplicate_labels"],
             "motionenergy-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per element", "elements"),
            (st["out_of_order"], "motionenergy-out-of-order",
             "warning",
             "keyframes declared out of time order: %s"
             % (st["out_of_order"],),
             "declare keyframes in timeline order",
             "keyframes"),
            (st["fast_captions"],
             "motionenergy-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed", "captioned"),
        ]
        for flag, code, severity, message, hint, guarantee \
                in checks:
            if flag:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("motionenergy-rendered-mismatch", "error",
                    "rendered motionenergy compile differs "
                    "from motionenergy_compile output",
                    "ship motionenergy_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in MOTIONENERGY_STATUSES:
        add("motionenergy-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("motionenergy-output-failed", "error",
            "motionenergy marked failed",
            "recompile the energy; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "motionenergy", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "motionenergy",
        ("board", "licence", "title", "elements",
         "duration_s"),
        _compile_kwargs)


def motionenergy_plan(d):
    """Plan the motionenergy gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "elements", "duration_s", "fps", "captions",
    "dead_threshold", "dead_min_s", "spike_factor",
    "stills", "rendered":
    <motionenergy_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("motionenergy", _normalise,
                      _evaluate, d)


def motionenergy_check(plan):
    """Validate a :func:`motionenergy_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("motionenergy", "a", _evaluate,
                       motionenergy_coverage, plan)


def motionenergy_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(motionenergy_check,
                        motionenergy_text, plan)


def motionenergy_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("motionenergy",
                      motionenergy_check, plan)


def motionenergy_coverage():
    """The seven motionenergy guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared keyframes itself (per-frame energy,
    dead zones, spikes, timecoded stills, onion
    offsets, track JSON/CSV export, caption coverage);
    the continuity host (litterthanlit/continuity
    Apache-2.0 per listing only, licence unverified,
    contract only), render capture and host file
    write stay outside."""
    return _gate_coverage(
        MOTIONENERGY_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("elements", "covered",
             "weight, keyframes, duplicate/static checks"),
            ("keyframes", "covered",
             "normalised x/y/scale/opacity, order, bounds"),
            ("energy", "covered",
             "per-frame speed/scale/opacity energy track"),
            ("deadzones", "covered",
             "dead zones, long blocks, spikes"),
            ("stills", "covered",
             "timecoded stills, onion offsets, JSON/CSV"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, elements,
    duration_s} فيُجمَّع المسار هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("motionenergy needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("elements") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "motionenergy needs rendered, or "
                "title+elements+duration_s")
        bundle["rendered"] = motionenergy_compile(
            bundle["title"], bundle["elements"],
            bundle["duration_s"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = motionenergy_report(motionenergy_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة طاقة الحركة: عناصر معلنة بوزن "
        "وإطارات مفتاحية مُطبَّعة تُستوفى لكل "
        "إطار فتُجمع السرعة ومعدل الحجم والعتامة "
        "موزونة في مسار طاقة بمتوسط وذروة ومناطق "
        "موت وطفرات ولقطات ثابتة بكود زمني "
        "وإزاحات قشر بصل ومسار JSON وCSV، "
        "والطويل الميت وخارج الخط والقاصّ "
        "يحظرون، وورقة طاقة PNG ومخطط SVG "
        "وفصول وبيان قبل الشحن "
        "(motionenergy motion energy keyframes "
        "elements weight dead zones spikes "
        "stills onion track continuity)",
        "board{name}, licence, title, elements, "
        "duration_s, fps?, captions?, "
        "dead_threshold?, dead_min_s?, "
        "spike_factor?, stills?, rendered? | "
        "title+elements+duration_s, accepted?"),
}
