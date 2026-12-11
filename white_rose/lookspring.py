"""بوابة كاميرا المؤشر الاستباقية النابضية
(film.lookspring).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``lookspring`` في القلم الحي (run 106):
قياس مؤشر (أحداث بزمن وموضع ونوع
move/click/key وعنوان) يُستوفى خطيًا بين
العينات، وهدف الكاميرا هو موضع المؤشر بعد
``lookahead_s`` فيسبق الإطار المؤشر، فإذا بقي
الهدف المتوقع داخل ``deadzone_px`` من المرساة
ثبتت المرساة (اهتزاز مكبوت ومعدود) وإلا أعيدت
المرساة وعُدّ مشغّل، والمركز يتبع المرساة
بنابض من الدرجة الثانية (صلابة ونسبة تخميد)
يُكامل إطارًا إطارًا والتكبير يسهل لوغاريتميًا
والقصّ محصور داخل الإطار. التقدم ووقت المنطقة
الميتة والمشغّلات والمسار والذروة وخطأ المؤشر
والاحتواء وتغطية التعليقات وسرعتها تُقاس،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع
حتميًا وتُهشَّم. نموذج EdSimz Recorder مدروس
منها (MIT كما دوّنه القلم per-post؛ المضيف نفسه
غير مضمّن ولا أي رندر MP4) — عقد فقط، لا مضيف
ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.edgesettle`` مرساة آلة حالة بمنطقة ميتة
تُشغَّل عند الحافة والاستقرار، و``film.springcam``
نابض نحو أهداف النقرات مع إعادة توقيت الخمول،
و``film.camkey`` إطارات كاميرا يعلنها المؤلف؛
لا شيء قبلها جعل هدف الكاميرا موضع المؤشر
المستقبلي بعد زمن استباق مع منطقة ميتة حول
المرساة ونابض درجة ثانية وقياس التقدم والخطأ.

- :func:`lookspring_compile` تجميع المسار
  الاستباقي النابضي وقياسه.
- :func:`lookspring_at` الكاميرا عند زمن.
- :func:`lookspring_png_bytes` ورقة اتصال PNG.
- :func:`lookspring_svg_text` خريطة المسارات SVG.
- :func:`lookspring_chapters_text` فصول المقاطع.
- :func:`lookspring_manifest_text` بيان الأحداث
  والكاميرا.
- البوابة ``lookspring_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  zoom, max_zoom, lookahead_s, deadzone_px,
  stiffness, damping_ratio, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف EdSimz Recorder وأي رندر MP4
يبقون خارجًا؛ البوابة تتنبأ وتكامل النابض هنا
محليًا وتحكم عليه.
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
from .gate_report import gate_coverage as _gate_coverage

CAPABILITY = "film.lookspring"

LOOKSPRING_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(EdSimz Recorder MIT-per-post; recorder host "
     "stays outside, no code copied)"),
    ("tracked", "cursor telemetry events carry time, "
     "position, kind (move/click/key) and label; "
     "unlabelled actions, out-of-order and "
     "duplicate-time events named"),
    ("lookahead", "camera target is the cursor "
     "position lookahead_s ahead, so the frame "
     "leads the cursor; mean/max lead measured"),
    ("deadzone", "predicted target inside "
     "deadzone_px of the anchor holds the anchor "
     "(jitter suppressed and counted); leaving the "
     "deadzone re-anchors and counts a trigger"),
    ("sprung", "centre follows the anchor under a "
     "second-order spring (stiffness, damping "
     "ratio) integrated per frame, zoom eases in "
     "log space, crop clamped in frame; travel, "
     "peak speed, cursor error and containment "
     "measured"),
    ("captioned", "caption coverage and reading "
     "speed measured"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
LOOKSPRING_STATUSES = ("completed", "failed")
LOOKSPRING_MAX_EVENTS = 65536
LOOKSPRING_KINDS = ("move", "click", "key")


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


def _parse_events(events, duration, width, height):
    if not isinstance(events, list):
        raise ValueError("events must be a list")
    if len(events) > LOOKSPRING_MAX_EVENTS:
        raise ValueError("too many events")
    parsed, out_of_order, prev_t = [], 0, None
    for index, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event must be a dict")
        t = _num(raw.get("t_s", raw.get("t")),
                 "event t_s")
        if t < 0 or t > duration:
            raise ValueError("event time invalid")
        if prev_t is not None and t < prev_t:
            out_of_order += 1
        prev_t = t
        pos = raw.get("pos", raw.get("position"))
        if pos is None:
            pos = [raw.get("x"), raw.get("y")]
        if not isinstance(pos, (list, tuple)) \
                or len(pos) != 2:
            raise ValueError("event pos [x, y]")
        x = _num(pos[0], "event x")
        y = _num(pos[1], "event y")
        kind = str(raw.get("kind") or "move") \
            .strip().lower()
        if kind not in LOOKSPRING_KINDS:
            raise ValueError(
                "event kind %r unknown" % kind)
        parsed.append({
            "id": "ev-%d" % (index + 1),
            "index": index,
            "t_s": round(t, 6),
            "pos": [round(x, 3), round(y, 3)],
            "kind": kind,
            "label": str(raw.get("label")
                         or "").strip(),
            "inside": 0 <= x <= width
            and 0 <= y <= height})
    return parsed, out_of_order


def _captions(captions, duration):
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start \
                or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor_t = covered = 0.0
    for span in sorted(spans,
                       key=lambda s: s["start_s"]):
        if span["end_s"] > cursor_t:
            covered += span["end_s"] - max(
                cursor_t, span["start_s"])
            cursor_t = span["end_s"]
    fast = [s["text"][:24] for s in spans
            if s["text"] and len(s["text"].split())
            / (s["end_s"] - s["start_s"]) > 4.0]
    return spans, round(covered / duration, 6), fast


class _Cursor:
    """Telemetry interpolated linearly between
    samples, held at both ends."""

    def __init__(self, ordered, width, height):
        self.ordered = ordered
        self.width = width
        self.height = height

    def at(self, t):
        ordered = self.ordered
        if not ordered:
            return (self.width / 2.0,
                    self.height / 2.0)
        if t <= ordered[0]["t_s"]:
            return tuple(ordered[0]["pos"])
        for pos in range(1, len(ordered)):
            b = ordered[pos]
            if t <= b["t_s"]:
                a = ordered[pos - 1]
                span = max(b["t_s"] - a["t_s"], 1e-9)
                u = (t - a["t_s"]) / span
                return (
                    a["pos"][0] + (b["pos"][0]
                                   - a["pos"][0]) * u,
                    a["pos"][1] + (b["pos"][1]
                                   - a["pos"][1]) * u)
        return tuple(ordered[-1]["pos"])


def lookspring_compile(title, events, duration_s,
                       fps=30, width=1920, height=1080,
                       zoom=1.8, max_zoom=4.0,
                       lookahead_s=0.35,
                       deadzone_px=90.0,
                       stiffness=28.0,
                       damping_ratio=1.0,
                       captions=None):
    """Compile a look-ahead spring cursor camera;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("lookspring title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    zoom = _num(zoom, "zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    lookahead = _num(lookahead_s, "lookahead_s")
    deadzone = _num(deadzone_px, "deadzone_px")
    stiffness = _num(stiffness, "stiffness")
    damping = _num(damping_ratio, "damping_ratio")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if zoom < 1.0 or max_zoom < 1.0:
        raise ValueError("zoom/max_zoom >= 1")
    if lookahead < 0 or deadzone < 0:
        raise ValueError("lookahead_s/deadzone_px >= 0")
    if stiffness <= 0 or damping <= 0:
        raise ValueError("stiffness/damping_ratio > 0")
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t_s"], e["index"]))
    duplicate_times = sum(
        1 for a, b in zip(ordered, ordered[1:])
        if abs(a["t_s"] - b["t_s"]) < 1e-9)
    cursor_obj = _Cursor(ordered, width, height)
    aspect = width / height
    frames = int(round(duration * fps))
    dt = 1.0 / fps
    eff_zoom = min(zoom, max_zoom)
    centre = [width / 2.0, height / 2.0]
    anchor = list(cursor_obj.at(
        min(lookahead, duration)))
    vel = [0.0, 0.0]
    log_zoom = 0.0
    damp_c = 2.0 * damping * math.sqrt(stiffness)
    track, leads, errors, crop_ratios = [], [], [], []
    travel = peak_speed = 0.0
    prev = None
    contained = clamped_frames = 0
    deadzone_frames = triggers = 0
    was_dead = False
    for frame in range(frames + 1):
        t = min(frame * dt, duration)
        cursor = cursor_obj.at(t)
        predicted = cursor_obj.at(
            min(t + lookahead, duration))
        lead = math.hypot(predicted[0] - cursor[0],
                          predicted[1] - cursor[1])
        leads.append(lead)
        if math.hypot(predicted[0] - anchor[0],
                      predicted[1] - anchor[1]) \
                <= deadzone:
            deadzone_frames += 1
            in_dead = True
        else:
            anchor = [predicted[0], predicted[1]]
            in_dead = False
            if was_dead or frame == 0:
                triggers += 1
        was_dead = in_dead
        if frame:
            for axis in (0, 1):
                accel = (stiffness
                         * (anchor[axis] - centre[axis])
                         - damp_c * vel[axis])
                vel[axis] += accel * dt
                centre[axis] += vel[axis] * dt
            log_zoom += (math.log(eff_zoom) - log_zoom) \
                * min(1.0, 3.0 * dt)
        cur_zoom = math.exp(log_zoom)
        crop_w = width / cur_zoom
        crop_h = crop_w / aspect
        left = min(max(centre[0] - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(centre[1] - crop_h / 2.0, 0.0),
                  height - crop_h)
        if abs(left + crop_w / 2.0 - centre[0]) > 0.01 \
                or abs(top + crop_h / 2.0
                       - centre[1]) > 0.01:
            clamped_frames += 1
        if left <= cursor[0] <= left + crop_w \
                and top <= cursor[1] <= top + crop_h:
            contained += 1
        crop_ratios.append(crop_w * crop_h
                           / (width * height))
        errors.append(math.hypot(
            centre[0] - cursor[0],
            centre[1] - cursor[1]))
        speed = 0.0
        if prev is not None:
            step = math.hypot(centre[0] - prev[0],
                              centre[1] - prev[1])
            travel += step
            speed = step * fps
            peak_speed = max(peak_speed, speed)
        prev = tuple(centre)
        track.append({
            "frame": frame, "t": round(frame * dt, 6),
            "zoom": round(cur_zoom, 6),
            "centre": [round(centre[0], 3),
                       round(centre[1], 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3),
                     round(crop_h, 3)],
            "cursor": [round(cursor[0], 3),
                       round(cursor[1], 3)],
            "predicted": [round(predicted[0], 3),
                          round(predicted[1], 3)],
            "anchor": [round(anchor[0], 3),
                       round(anchor[1], 3)],
            "in_deadzone": in_dead,
            "lead_px": round(lead, 3)})
    segments = []
    longest_gap = 0.0
    for pos in range(1, len(ordered)):
        a, b = ordered[pos - 1], ordered[pos]
        span = b["t_s"] - a["t_s"]
        longest_gap = max(longest_gap, span)
        segments.append({
            "id": "seg-%d" % pos,
            "from": a["id"], "to": b["id"],
            "start_s": a["t_s"], "end_s": b["t_s"],
            "label": b["label"] or a["label"],
            "kind": b["kind"],
            "distance_px": round(math.hypot(
                b["pos"][0] - a["pos"][0],
                b["pos"][1] - a["pos"][1]), 3)})
    spans, caption_coverage, fast = _captions(
        captions, duration)
    counted = len(track)
    stats = {
        "events": len(parsed),
        "moves": sum(1 for e in parsed
                     if e["kind"] == "move"),
        "clicks": sum(1 for e in parsed
                      if e["kind"] == "click"),
        "keys": sum(1 for e in parsed
                    if e["kind"] == "key"),
        "segments": len(segments),
        "unlabelled": [e["id"] for e in parsed
                       if e["kind"] != "move"
                       and not e["label"]],
        "outside_events": [e["id"] for e in parsed
                           if not e["inside"]],
        "duplicate_times": duplicate_times,
        "out_of_order": out_of_order,
        "duration_s": round(duration, 6),
        "frames": frames,
        "containment": round(contained / counted, 6)
        if counted else 0.0,
        "contained_frames": contained,
        "counted_frames": counted,
        "clamped_frames": clamped_frames,
        "crop_area_ratio": round(
            sum(crop_ratios) / len(crop_ratios), 6)
        if crop_ratios else 1.0,
        "max_zoom_used": round(max(
            (s["zoom"] for s in track), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "path_length_px": round(travel, 3),
        "peak_speed_px_s": round(peak_speed, 3),
        "deadzone_frames": deadzone_frames,
        "deadzone_s": round(deadzone_frames / fps, 6),
        "triggers": triggers,
        "mean_lead_px": round(
            sum(leads) / len(leads), 3) if leads else 0.0,
        "max_lead_px": round(max(leads), 3)
        if leads else 0.0,
        "mean_cursor_error_px": round(
            sum(errors) / len(errors), 3)
        if errors else 0.0,
        "max_cursor_error_px": round(max(errors), 3)
        if errors else 0.0,
        "final_error_px": round(errors[-1], 3)
        if errors else 0.0,
        "longest_gap_s": round(longest_gap, 6),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "no_events": not parsed}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "zoom": zoom, "max_zoom": max_zoom,
        "lookahead_s": lookahead,
        "deadzone_px": deadzone,
        "stiffness": stiffness,
        "damping_ratio": damping,
        "frames": frames,
        "declared_events": parsed,
        "samples": track, "segments": segments,
        "captions": spans, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def lookspring_at(title, events, duration_s, time_s,
                  **kwargs):
    """Camera state at ``time_s``."""
    req = lookspring_compile(title, events,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "zoom": sample["zoom"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "cursor": sample["cursor"],
            "predicted": sample["predicted"],
            "anchor": sample["anchor"],
            "in_deadzone": sample["in_deadzone"],
            "lead_px": sample["lead_px"]}


def lookspring_chapters_text(title, events,
                             duration_s, **kwargs):
    """One chapter line per telemetry segment."""
    req = lookspring_compile(title, events,
                             duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s %.0fpx"
        % (s["id"], s["start_s"], s["end_s"],
           s["kind"], s["label"] or "unlabelled",
           s["distance_px"])
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def lookspring_manifest_text(title, events,
                             duration_s, **kwargs):
    """Look-ahead spring camera manifest."""
    req = lookspring_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# lookspring %s %.3fs %d frames %d events "
             "%d clicks contained %.0f%% max %.2fx "
             "lead %.0fpx deadzone %.2fs triggers %d "
             "captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["events"],
                st["clicks"],
                100 * st["containment"],
                st["max_zoom_used"],
                st["mean_lead_px"], st["deadzone_s"],
                st["triggers"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for ev in req["declared_events"]:
        lines.append(
            "event %s %.3fs %s %g,%g %s"
            % (ev["id"], ev["t_s"], ev["kind"],
               ev["pos"][0], ev["pos"][1],
               ev["label"] or "unlabelled"))
    lines.append(
        "camera path %.0fpx peak %.0fpx/s error mean "
        "%.0fpx max %.0fpx clamped %df "
        "duplicate-times %d out-of-order %d"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["mean_cursor_error_px"],
           st["max_cursor_error_px"],
           st["clamped_frames"], st["duplicate_times"],
           st["out_of_order"]))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def lookspring_png_bytes(title, events, duration_s,
                         **kwargs):
    """Contact sheet: cursor/predicted/camera paths."""
    from PIL import Image, ImageDraw
    req = lookspring_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "lookspring %s: %.1fs %d events %d clicks "
              "contained %.0f%% lead %.0fpx"
              % (req["title"], st["duration_s"],
                 st["events"], st["clicks"],
                 100 * st["containment"],
                 st["mean_lead_px"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for key, colour, width_px in (
            ("cursor", (150, 150, 170), 1),
            ("predicted", (232, 179, 75), 1),
            ("centre", (240, 240, 245), 2)):
        path = [(90 + s[key][0] * sx,
                 60 + s[key][1] * sy)
                for s in req["samples"][::5]]
        if len(path) > 1:
            draw.line(path, fill=colour, width=width_px)
    for pos, ev in enumerate(req["declared_events"]):
        if ev["kind"] == "move":
            continue
        colour = _COLOURS[pos % len(_COLOURS)]
        x = 90 + ev["pos"][0] * sx
        y = 60 + ev["pos"][1] * sy
        draw.ellipse([x - 6, y - 6, x + 6, y + 6],
                     outline=colour, width=2)
        draw.text((x + 9, y - 6),
                  "%s %s" % (ev["id"], ev["label"]),
                  fill=colour)
    for sample in req["samples"][::30]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(120, 130, 160), width=1)
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_COLOURS[pos % len(_COLOURS)])
    lines = [
        "deadzone %.2fs triggers %d captions %.0f%% "
        "max %.2fx mean %.2fx"
        % (st["deadzone_s"], st["triggers"],
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"]),
        "cursor grey, predicted gold, camera white",
        "camera path %.0fpx peak %.0fpx/s clamped %df "
        "error mean %.0fpx max %.0fpx"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["clamped_frames"],
           st["mean_cursor_error_px"],
           st["max_cursor_error_px"]),
        "lookspring sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def lookspring_svg_text(title, events, duration_s,
                        **kwargs):
    """Cursor/predicted/camera paths as SVG."""
    req = lookspring_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    for key, colour in (("cursor", "#9696aa"),
                        ("predicted", "#e8b34b"),
                        ("centre", "#f0f0f5")):
        points = " ".join(
            "%.1f,%.1f" % (40 + s[key][0] * sx,
                           40 + s[key][1] * sy)
            for s in req["samples"][::5])
        parts.append(
            '<polyline points="%s" fill="none" '
            'stroke="%s" stroke-width="2"/>'
            % (points, colour))
    for pos, ev in enumerate(req["declared_events"]):
        if ev["kind"] == "move":
            continue
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="6" '
            'fill="none" stroke="%s" stroke-width="2"/>'
            % (40 + ev["pos"][0] * sx,
               40 + ev["pos"][1] * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s</text>'
            % (40 + ev["pos"][0] * sx + 9,
               40 + ev["pos"][1] * sy + 4, colour,
               ev["id"], ev["label"]))
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x = 40 + seg["start_s"] / total * 880
        w = (seg["end_s"] - seg["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w,
               _COLOURS_HEX[pos % len(_COLOURS_HEX)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">lookspring %s: %.1fs, '
        '%d events, %d clicks, deadzone %.2fs, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["events"], st["clicks"],
           st["deadzone_s"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "zoom": d.get("zoom", 1.8),
            "max_zoom": d.get("max_zoom", 4.0),
            "lookahead_s": d.get("lookahead_s", 0.35),
            "deadzone_px": d.get("deadzone_px", 90.0),
            "stiffness": d.get("stiffness", 28.0),
            "damping_ratio": d.get("damping_ratio", 1.0),
            "captions": d.get("captions")}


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
        add("lookspring-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("lookspring-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT (EdSimz per post); "
            "host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = lookspring_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("lookspring-invalid-input", "error", str(exc),
            "declare telemetry the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "clicks": st["clicks"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_events"]:
            add("lookspring-no-events", "error",
                "no cursor events declared",
                "declare cursor telemetry", "tracked")
        if st["outside_events"]:
            add("lookspring-event-outside", "error",
                "event(s) %s outside the frame"
                % (st["outside_events"],),
                "keep cursor positions in frame",
                "tracked")
        if st["counted_frames"] \
                and st["containment"] < 0.9:
            add("lookspring-containment", "error",
                "cursor inside crop only %.0f%% of frames"
                % (100 * st["containment"]),
                "lower the zoom, widen the deadzone or "
                "stiffen the spring", "sprung")
        if st["caption_coverage"] < 0.5:
            add("lookspring-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled"]:
            add("lookspring-unlabelled", "warning",
                "unlabelled action(s) %s"
                % (st["unlabelled"],),
                "label every click/key", "tracked")
        if proof["zoom"] > 2.8:
            add("lookspring-excessive-zoom", "warning",
                "declared zoom reaches %.2fx"
                % proof["zoom"],
                "crop is very tight; pull back",
                "sprung")
        if st["peak_speed_px_s"] > 2400:
            add("lookspring-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "soften the spring or lengthen the move",
                "sprung")
        if proof["damping_ratio"] < 0.7:
            add("lookspring-underdamped", "warning",
                "damping ratio %.2f will oscillate"
                % proof["damping_ratio"],
                "raise damping toward 1.0", "sprung")
        if proof["deadzone_px"] > 300:
            add("lookspring-deadzone-large", "warning",
                "deadzone %.0fpx swallows real moves"
                % proof["deadzone_px"],
                "shrink the deadzone", "deadzone")
        if proof["lookahead_s"] > 1.0:
            add("lookspring-lookahead-large", "warning",
                "lookahead %.2fs leads too far"
                % proof["lookahead_s"],
                "shorten the lookahead", "lookahead")
        if st["clamped_frames"]:
            add("lookspring-clamped-centre", "warning",
                "crop clamped off camera centre on "
                "%d frame(s)" % st["clamped_frames"],
                "keep the cursor in from the edges",
                "sprung")
        if st["fast_captions"]:
            add("lookspring-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("lookspring-idle-gap", "warning",
                "longest telemetry gap %.2fs"
                % st["longest_gap_s"],
                "sample the cursor or trim the stretch",
                "captioned")
        if st["out_of_order"]:
            add("lookspring-out-of-order", "warning",
                "%d event(s) out of time order"
                % st["out_of_order"],
                "sort the telemetry list", "tracked")
        if st["duplicate_times"]:
            add("lookspring-duplicate-time", "warning",
                "%d duplicate event time(s)"
                % st["duplicate_times"],
                "one event per time", "tracked")
        if complete:
            if rendered != proof:
                add("lookspring-rendered-mismatch",
                    "error",
                    "rendered track differs from "
                    "lookspring_compile output",
                    "ship lookspring_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LOOKSPRING_STATUSES:
        add("lookspring-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("lookspring-output-failed", "error",
            "lookspring marked failed",
            "recompile the track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "lookspring", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "lookspring bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "events": d.get("events"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def lookspring_plan(d):
    """Plan the look-ahead spring gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "fps", "width",
    "height", "zoom", "max_zoom", "lookahead_s",
    "deadzone_px", "stiffness", "damping_ratio",
    "captions", "rendered": <lookspring_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("lookspring", _normalise,
                      _evaluate, d)


def lookspring_check(plan):
    """Validate a :func:`lookspring_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("lookspring", "a", _evaluate,
                       lookspring_coverage, plan)


def lookspring_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(lookspring_check,
                        lookspring_text, plan)


def lookspring_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("lookspring",
                      lookspring_check, plan)


def lookspring_coverage():
    """The seven look-ahead spring guarantees, all
    enforced, plus honest pipeline coverage: this
    module interpolates the telemetry, predicts
    ahead, holds the deadzone, integrates the
    spring, clamps the crop and compiles chapters/
    manifest itself; the EdSimz recorder host that
    inspired the shape and any MP4 render stay
    outside."""
    return _gate_coverage(
        LOOKSPRING_GUARANTEES,
        [("declared", "covered", "board, MIT licence"),
         ("tracked", "covered",
          "cursor telemetry declared"),
         ("lookahead", "covered",
          "predicted cursor target"),
         ("deadzone", "covered",
          "anchor hold, jitter suppressed"),
         ("sprung", "covered",
          "spring centre, clamped crop"),
         ("captioned", "covered",
          "coverage, reading speed"),
         ("rendered", "covered",
          "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    events, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "lookspring needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "lookspring needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = lookspring_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = lookspring_report(lookspring_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كاميرا المؤشر الاستباقية النابضية: "
        "قياس مؤشر بأحداث زمن وموضع ونوع وعنوان "
        "يُستوفى خطيًا، وهدف الكاميرا موضع المؤشر "
        "بعد زمن استباق فيسبقه الإطار، والهدف داخل "
        "منطقة ميتة حول المرساة يثبّتها ويكبت "
        "الاهتزاز والخروج يعيد المرساة ويعدّ "
        "مشغّلًا، والمركز يتبع بنابض درجة ثانية "
        "بصلابة وتخميد والتكبير لوغاريتمي والقصّ "
        "محصور، والتقدم ووقت المنطقة الميتة وخطأ "
        "المؤشر والاحتواء وتغطية التعليقات تُقاس، "
        "وورقة PNG وخريطة SVG وفصول وبيان قبل "
        "الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, zoom?, "
        "max_zoom?, lookahead_s?, deadzone_px?, "
        "stiffness?, damping_ratio?, captions?, "
        "rendered? | title+events+duration_s, "
        "accepted?"),
}
