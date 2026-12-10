"""بوابة كاميرا الحافة والاستقرار (film.edgesettle).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``edgesettle`` في القلم الحي (run 103، هبطت
كاملة أثناء الدفعة فضُمّنت بالترتيب): المرساة
آلة حالة — تثبت بينما يهتز المؤشر داخل منطقة
ميتة حولها (الحركات الدقيقة تُكبت وتُعدّ) ولا
يعاد تثبيتها إلا عند حافة: يخرج المؤشر من
المنطقة الميتة ثم يستقر داخل نصف قطر الاستقرار
مدة الاستقرار، أو حدث نقر/مفتاح. ولكل إطار يخفّ
مركز القصّ ولوغاريتم مقياسه أسيًّا نحو المرساة
عند التكبير المعلن ويُحصر داخل الإطار،
والمشغّلات والمكبوتات وزمن الثبات ومسافة
الكاميرا وذروة سرعتها واحتواء المؤشر داخل
القصّ وتغطية التعليقات تُقاس، وورقة PNG وخريطة
SVG وفصول وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
KunalSiyag/gpu-recorder-rs مدروس منها (MIT كما
دوّنه القلم؛ المضيف المسجّل نفسه غير مضمّن ولا
أي رندر MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.settlezoom`` الاستقرارات تصير مفتاحية
تكبير، و``film.activeregion`` مستطيلات نشاط
تتّحد في قصّ، و``film.clickblock`` كتل تكبير
قابلة للتحرير؛ لا شيء قبلها جعل المرساة آلة
حالة تثبت عبر اهتزاز المنطقة الميتة وتعيد
التثبيت عند حافة استقرار أو نقر/مفتاح فقط مع
عدّ الحركات الدقيقة المكبوتة والخروجات غير
المستقرة.

- :func:`edgesettle_compile` آلة حالة المرساة
  وتخفيف القصّ وقياس الاحتواء.
- :func:`edgesettle_at` الكاميرا عند زمن.
- :func:`edgesettle_png_bytes` ورقة اتصال PNG.
- :func:`edgesettle_svg_text` خريطة المسار
  والمراسي SVG.
- :func:`edgesettle_chapters_text` فصول المقاطع.
- :func:`edgesettle_manifest_text` بيان المشغّلات
  والثبات والكاميرا.
- البوابة ``edgesettle_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  deadzone_px, settle_radius_px, settle_s, zoom,
  smoothing_tau_s, captions, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق +
  سبب.

حد صريح: مضيف gpu-recorder-rs المسجّل وأي رندر
MP4 يبقون خارجًا؛ البوابة تبني الكاميرا على سجل
النقاط المعلن هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.edgesettle"

EDGESETTLE_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(KunalSiyag/gpu-recorder-rs MIT per post)"),
    ("logged", "timestamped cursor/activity points "
     "parsed with kind and label; outside, "
     "unlabelled and out-of-order named"),
    ("edge-triggered", "the camera anchor only "
     "re-anchors on an edge: cursor exits the "
     "deadzone then settles within the settle "
     "radius for settle_s, or a click/key edge; "
     "micro-moves inside the deadzone are "
     "suppressed and counted"),
    ("held", "anchor and scale hold through jitter; "
     "per frame centre and log-scale ease "
     "exponentially toward the anchor, crop "
     "clamped in frame; triggers, hold time, "
     "travel/peak and cursor containment "
     "measured"),
    ("captioned", "caption coverage and reading "
     "speed measured; long event gaps named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
EDGESETTLE_STATUSES = ("completed", "failed")
EDGESETTLE_MAX_EVENTS = 16384
EDGESETTLE_KINDS = ("move", "click", "key")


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
    if len(events) > EDGESETTLE_MAX_EVENTS:
        raise ValueError("too many events")
    parsed, out_of_order, prev_t = [], 0, None
    for index, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event must be a dict")
        t = _num(raw.get("t_s", raw.get("t")),
                 "event t_s")
        x = _num(raw.get("x"), "event x")
        y = _num(raw.get("y"), "event y")
        kind = str(raw.get("kind") or "move") \
            .strip().lower()
        if kind not in EDGESETTLE_KINDS:
            raise ValueError(
                "event kind %r unknown" % kind)
        if t < 0 or t > duration:
            raise ValueError("event time invalid")
        if prev_t is not None and t < prev_t:
            out_of_order += 1
        prev_t = t
        parsed.append({
            "id": "ev-%d" % (index + 1),
            "index": index,
            "t_s": round(t, 6), "x": round(x, 3),
            "y": round(y, 3), "kind": kind,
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


class _AnchorMachine:
    """Edge-triggered anchor: holds through deadzone
    jitter, re-anchors on settle/click/key edges."""

    def __init__(self, width, height, zoom):
        self.anchor = (width / 2.0, height / 2.0)
        self.target_zoom = 1.0
        self.zoom = zoom
        self.candidate = None
        self.candidate_since = None
        self.excursion_open = False
        self.unsettled = 0
        self.suppressed = 0
        self.triggers = []
        self.segments = []

    def fire(self, t, kind, point, label, duration):
        dist = math.hypot(point[0] - self.anchor[0],
                          point[1] - self.anchor[1])
        self.triggers.append({
            "id": "tr-%d" % (len(self.triggers) + 1),
            "t_s": round(t, 6), "kind": kind,
            "x": round(point[0], 3),
            "y": round(point[1], 3),
            "label": label,
            "from": [round(self.anchor[0], 3),
                     round(self.anchor[1], 3)],
            "distance_px": round(dist, 3)})
        if self.segments:
            self.segments[-1]["end_s"] = round(t, 6)
        self.segments.append({
            "id": "seg-%d" % (len(self.segments) + 1),
            "start_s": round(t, 6),
            "end_s": round(duration, 6),
            "kind": kind, "label": label,
            "anchor": [round(point[0], 3),
                       round(point[1], 3)]})
        self.anchor = point
        self.target_zoom = self.zoom
        self.candidate = None
        self.candidate_since = None
        self.excursion_open = False

    def event(self, event, deadzone_px, duration):
        """One log point; True when an edge fired."""
        cursor = (event["x"], event["y"])
        dist = math.hypot(cursor[0] - self.anchor[0],
                          cursor[1] - self.anchor[1])
        if event["kind"] in ("click", "key"):
            self.fire(event["t_s"], event["kind"],
                      cursor, event["label"], duration)
            return True
        if dist <= deadzone_px:
            self.suppressed += 1
            if self.excursion_open:
                self.unsettled += 1
                self.excursion_open = False
            self.candidate = None
            self.candidate_since = None
        else:
            self.excursion_open = True
        return False

    def settle_check(self, t, cursor, ordered,
                     deadzone_px, settle_radius_px,
                     settle_s, duration):
        """Per-frame settle test outside the deadzone."""
        dist = math.hypot(cursor[0] - self.anchor[0],
                          cursor[1] - self.anchor[1])
        if dist <= deadzone_px:
            self.candidate = None
            self.candidate_since = None
            return False
        if self.candidate is None or math.hypot(
                cursor[0] - self.candidate[0],
                cursor[1] - self.candidate[1]) \
                > settle_radius_px:
            self.candidate = cursor
            self.candidate_since = t
            return False
        if t - self.candidate_since < settle_s:
            return False
        label = ""
        for event in reversed(ordered):
            if event["t_s"] <= t and event["label"]:
                label = event["label"]
                break
        self.fire(t, "settle", cursor, label, duration)
        return True


def edgesettle_compile(title, events, duration_s,
                       fps=30, width=1920,
                       height=1080, deadzone_px=260,
                       settle_radius_px=90,
                       settle_s=0.35, zoom=1.8,
                       smoothing_tau_s=0.35,
                       captions=None):
    """Compile an edge-triggered settle/hold camera
    from a timestamped point log; structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("edgesettle title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    deadzone_px = _num(deadzone_px, "deadzone_px")
    settle_radius_px = _num(settle_radius_px,
                            "settle_radius_px")
    settle_s = _num(settle_s, "settle_s")
    zoom = _num(zoom, "zoom")
    smoothing_tau_s = _num(smoothing_tau_s,
                           "smoothing_tau_s")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if deadzone_px <= 0 or settle_radius_px <= 0:
        raise ValueError("deadzone/settle radius > 0")
    if settle_s < 0 or zoom < 1.0:
        raise ValueError("settle_s >= 0, zoom >= 1")
    if smoothing_tau_s <= 0:
        raise ValueError("smoothing_tau_s > 0")
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t_s"], e["index"]))
    aspect = width / height
    frames = int(round(duration * fps))
    dt = 1.0 / fps
    machine = _AnchorMachine(width, height, zoom)
    cx, cy = machine.anchor
    log_zoom = 0.0
    cursor = None
    event_pos = 0
    track, ratios = [], []
    travel = peak_speed = 0.0
    prev = None
    contained = counted = 0
    counts = {"hold": 0, "settling": 0, "idle": 0}
    longest_gap = 0.0
    last_event_t = 0.0
    for event in ordered:
        longest_gap = max(
            longest_gap, event["t_s"] - last_event_t)
        last_event_t = event["t_s"]
    if ordered:
        longest_gap = max(longest_gap,
                          duration - last_event_t)
    for frame in range(frames + 1):
        t = frame * dt
        fired = False
        while event_pos < len(ordered) \
                and ordered[event_pos]["t_s"] <= t:
            event = ordered[event_pos]
            event_pos += 1
            cursor = (event["x"], event["y"])
            if machine.event(event, deadzone_px,
                             duration):
                fired = True
        if cursor is not None and not fired:
            if machine.settle_check(
                    t, cursor, ordered, deadzone_px,
                    settle_radius_px, settle_s,
                    duration):
                fired = True
        if frame:
            alpha = 1.0 - math.exp(
                -dt / smoothing_tau_s)
            cx += (machine.anchor[0] - cx) * alpha
            cy += (machine.anchor[1] - cy) * alpha
            log_zoom += (math.log(machine.target_zoom)
                         - log_zoom) * alpha
        scale = min(math.exp(log_zoom), zoom)
        crop_w = width / scale
        crop_h = crop_w / aspect
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        if machine.candidate is not None:
            state = "settling"
        elif machine.target_zoom > 1.0:
            state = "hold"
        else:
            state = "idle"
        counts[state] += 1
        if cursor is not None:
            counted += 1
            if left <= cursor[0] <= left + crop_w \
                    and top <= cursor[1] \
                    <= top + crop_h:
                contained += 1
        ratios.append(crop_w * crop_h
                      / (width * height))
        if prev is not None:
            step = math.hypot(cx - prev[0],
                              cy - prev[1])
            travel += step
            peak_speed = max(peak_speed, step * fps)
        prev = (cx, cy)
        track.append({
            "frame": frame, "t": round(t, 6),
            "state": state, "trigger": fired,
            "zoom": round(scale, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3),
                     round(crop_h, 3)],
            "anchor": [round(machine.anchor[0], 3),
                       round(machine.anchor[1], 3)],
            "cursor": [round(cursor[0], 3),
                       round(cursor[1], 3)]
            if cursor is not None else None})
    if machine.excursion_open:
        machine.unsettled += 1
    for seg in machine.segments:
        seg["duration_s"] = round(
            seg["end_s"] - seg["start_s"], 6)
    spans, caption_coverage, fast = _captions(
        captions, duration)
    triggers = machine.triggers
    stats = {
        "events": len(parsed),
        "triggers": len(triggers),
        "settle_triggers": sum(
            1 for tr in triggers
            if tr["kind"] == "settle"),
        "edge_triggers": sum(
            1 for tr in triggers
            if tr["kind"] in ("click", "key")),
        "clicks": sum(1 for e in parsed
                      if e["kind"] == "click"),
        "keys": sum(1 for e in parsed
                    if e["kind"] == "key"),
        "suppressed_micro_moves": machine.suppressed,
        "unsettled_excursions": machine.unsettled,
        "duration_s": round(duration, 6),
        "frames": frames,
        "hold_frames": counts["hold"],
        "settling_frames": counts["settling"],
        "idle_frames": counts["idle"],
        "hold_s": round(counts["hold"] * dt, 6),
        "longest_hold_s": round(max(
            (s["duration_s"]
             for s in machine.segments),
            default=0.0), 6),
        "containment": round(contained / counted, 6)
        if counted else 0.0,
        "crop_area_ratio": round(
            sum(ratios) / len(ratios), 6)
        if ratios else 1.0,
        "max_zoom": round(max(
            (s["zoom"] for s in track), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "camera_travel_px": round(travel, 3),
        "peak_speed_px_s": round(peak_speed, 3),
        "longest_gap_s": round(longest_gap, 6),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "outside_events": [e["id"] for e in parsed
                           if not e["inside"]],
        "unlabelled_events": [
            e["id"] for e in parsed
            if e["kind"] in ("click", "key")
            and not e["label"]],
        "out_of_order": out_of_order,
        "no_events": not parsed}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "deadzone_px": deadzone_px,
        "settle_radius_px": settle_radius_px,
        "settle_s": settle_s, "zoom": zoom,
        "smoothing_tau_s": smoothing_tau_s,
        "frames": frames,
        "declared_events": parsed,
        "samples": track, "triggers": triggers,
        "segments": machine.segments,
        "captions": spans, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def edgesettle_at(title, events, duration_s, time_s,
                  **kwargs):
    """Edge-settle camera state at ``time_s``."""
    req = edgesettle_compile(title, events,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "state": sample["state"],
            "zoom": sample["zoom"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "anchor": sample["anchor"],
            "cursor": sample["cursor"]}


def edgesettle_chapters_text(title, events,
                             duration_s, **kwargs):
    """One chapter line per anchor segment."""
    req = edgesettle_compile(title, events,
                             duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s anchor %.0f,%.0f"
        % (s["id"], s["start_s"], s["end_s"],
           s["kind"], s["label"] or "unlabelled",
           s["anchor"][0], s["anchor"][1])
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def edgesettle_manifest_text(title, events,
                             duration_s, **kwargs):
    """Trigger/hold/camera manifest."""
    req = edgesettle_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# edgesettle %s %.3fs %d frames "
             "%d events %d triggers (%d settle "
             "%d edge) suppressed %d hold %.2fs "
             "contained %.0f%% max %.2fx "
             "captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["events"],
                st["triggers"], st["settle_triggers"],
                st["edge_triggers"],
                st["suppressed_micro_moves"],
                st["hold_s"],
                100 * st["containment"],
                st["max_zoom"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for tr in req["triggers"]:
        lines.append(
            "trigger %s %.3fs %s %s at %.0f,%.0f "
            "from %.0f,%.0f distance %.0fpx"
            % (tr["id"], tr["t_s"], tr["kind"],
               tr["label"] or "unlabelled",
               tr["x"], tr["y"],
               tr["from"][0], tr["from"][1],
               tr["distance_px"]))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s "
        "hold frames %d settling %d idle %d "
        "longest hold %.2fs unsettled %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["hold_frames"],
           st["settling_frames"], st["idle_frames"],
           st["longest_hold_s"],
           st["unsettled_excursions"]))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def edgesettle_png_bytes(title, events, duration_s,
                         **kwargs):
    """Contact sheet: cursor path, anchors, triggers."""
    from PIL import Image, ImageDraw
    req = edgesettle_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "edgesettle %s: %.1fs %d events "
              "%d triggers suppressed %d "
              "contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["events"], st["triggers"],
                 st["suppressed_micro_moves"],
                 100 * st["containment"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for pos, seg in enumerate(req["segments"]):
        colour = _COLOURS[pos % len(_COLOURS)]
        ax, ay = seg["anchor"]
        r = req["deadzone_px"] * sx
        draw.ellipse([90 + ax * sx - r, 60 + ay * sy - r,
                      90 + ax * sx + r,
                      60 + ay * sy + r],
                     outline=colour, width=2)
        draw.ellipse([90 + ax * sx - 6, 60 + ay * sy - 6,
                      90 + ax * sx + 6,
                      60 + ay * sy + 6],
                     fill=colour)
        draw.text((90 + ax * sx + 10,
                   60 + ay * sy - 18),
                  "%s %s %s" % (seg["id"], seg["kind"],
                                 seg["label"]),
                  fill=colour)
    for sample in req["samples"][::15]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(240, 240, 245), width=1)
    path = [(90 + e["x"] * sx, 60 + e["y"] * sy)
            for e in req["declared_events"]]
    if len(path) > 1:
        draw.line(path, fill=(240, 240, 245), width=2)
    for event in req["declared_events"]:
        if event["kind"] in ("click", "key"):
            ex = 90 + event["x"] * sx
            ey = 60 + event["y"] * sy
            draw.line([ex - 8, ey, ex + 8, ey],
                      fill=(255, 120, 120), width=3)
            draw.line([ex, ey - 8, ex, ey + 8],
                      fill=(255, 120, 120), width=3)
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_COLOURS[pos % len(_COLOURS)])
        draw.text((x0 + 4, 448), seg["id"],
                  fill=(20, 20, 28))
    lines = [
        "settle %d edge %d clicks %d keys %d "
        "captions %.0f%% max %.2fx mean %.2fx"
        % (st["settle_triggers"], st["edge_triggers"],
           st["clicks"], st["keys"],
           100 * st["caption_coverage"],
           st["max_zoom"], st["mean_zoom"]),
        "hold %.2fs longest %.2fs settling %d "
        "idle %d unsettled %d"
        % (st["hold_s"], st["longest_hold_s"],
           st["settling_frames"], st["idle_frames"],
           st["unsettled_excursions"]),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "edgesettle sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def edgesettle_svg_text(title, events, duration_s,
                        **kwargs):
    """Cursor path + anchors/deadzones as SVG."""
    req = edgesettle_compile(title, events,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    points = " ".join(
        "%.1f,%.1f" % (40 + e["x"] * sx,
                       40 + e["y"] * sy)
        for e in req["declared_events"])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#f0f0f5" stroke-width="2"/>' % points)
    for pos, seg in enumerate(req["segments"]):
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        ax, ay = seg["anchor"]
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" '
            'fill="none" stroke="%s" '
            'stroke-width="2"/>'
            % (40 + ax * sx, 40 + ay * sy,
               req["deadzone_px"] * sx, colour))
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="6" '
            'fill="%s"/>'
            % (40 + ax * sx, 40 + ay * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s %s</text>'
            % (40 + ax * sx + 10, 40 + ay * sy - 6,
               colour, seg["id"], seg["kind"],
               seg["label"]))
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
        'font-size="13">edgesettle %s: %.1fs, %d '
        'events, %d triggers, suppressed %d, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["events"], st["triggers"],
           st["suppressed_micro_moves"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "deadzone_px": d.get("deadzone_px", 260),
            "settle_radius_px":
                d.get("settle_radius_px", 90),
            "settle_s": d.get("settle_s", 0.35),
            "zoom": d.get("zoom", 1.8),
            "smoothing_tau_s":
                d.get("smoothing_tau_s", 0.35),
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
        add("edgesettle-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("edgesettle-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the gpu-recorder-rs host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = edgesettle_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("edgesettle-invalid-input", "error",
            str(exc),
            "declare events the compiler can hold",
            "logged")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "triggers": st["triggers"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_events"]:
            add("edgesettle-no-events", "error",
                "no cursor/activity events declared",
                "declare a timestamped point log",
                "logged")
        if st["outside_events"]:
            add("edgesettle-event-outside", "error",
                "event(s) outside the frame: %s"
                % (st["outside_events"],),
                "keep events in frame", "logged")
        if st["events"] and st["containment"] < 0.9:
            add("edgesettle-containment", "error",
                "cursor inside crop only %.0f%% of "
                "frames" % (100 * st["containment"]),
                "widen deadzone, lower zoom or settle "
                "faster", "held")
        if st["caption_coverage"] < 0.5:
            add("edgesettle-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled_events"]:
            add("edgesettle-unlabelled", "warning",
                "unlabelled click/key event(s): %s"
                % (st["unlabelled_events"],),
                "label edges for chapters", "logged")
        if st["events"] and not st["clicks"] \
                and not st["keys"]:
            add("edgesettle-no-clicks", "warning",
                "no click/key edges in the log",
                "declare click/key edges or accept "
                "settle-only", "edge-triggered")
        if st["triggers"] > max(
                4, st["duration_s"] / 1.5):
            add("edgesettle-excessive-triggers",
                "warning",
                "%d re-anchors in %.1fs"
                % (st["triggers"], st["duration_s"]),
                "widen the deadzone; camera chases",
                "edge-triggered")
        if st["unsettled_excursions"]:
            add("edgesettle-unsettled", "warning",
                "%d deadzone exit(s) never settled"
                % st["unsettled_excursions"],
                "cursor left and came back unheld",
                "edge-triggered")
        if st["peak_speed_px_s"] > 2400:
            add("edgesettle-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "raise smoothing tau; camera whips",
                "held")
        if st["fast_captions"]:
            add("edgesettle-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 3.0:
            add("edgesettle-idle-gap", "warning",
                "longest no-event gap %.2fs"
                % st["longest_gap_s"],
                "trim the idle stretch or add activity",
                "captioned")
        if st["out_of_order"]:
            add("edgesettle-out-of-order", "warning",
                "%d event(s) out of time order"
                % st["out_of_order"],
                "sort the event log", "logged")
        if complete:
            if rendered != proof:
                add("edgesettle-rendered-mismatch",
                    "error",
                    "rendered camera differs from "
                    "edgesettle_compile output",
                    "ship edgesettle_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in EDGESETTLE_STATUSES:
        add("edgesettle-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("edgesettle-output-failed", "error",
            "edgesettle marked failed",
            "recompile the camera; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "edgesettle", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "edgesettle bundle must be a dict")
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


def edgesettle_plan(d):
    """Plan the edge-settle camera gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "fps", "width",
    "height", "deadzone_px", "settle_radius_px",
    "settle_s", "zoom", "smoothing_tau_s",
    "captions", "rendered": <edgesettle_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("edgesettle", _normalise,
                      _evaluate, d)


def edgesettle_check(plan):
    """Validate an :func:`edgesettle_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("edgesettle", "a", _evaluate,
                       edgesettle_coverage, plan)


def edgesettle_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(edgesettle_check,
                        edgesettle_text, plan)


def edgesettle_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("edgesettle", edgesettle_check,
                      plan)


def edgesettle_coverage():
    """The six edge-settle guarantees, all enforced,
    plus honest pipeline coverage: this module
    holds the anchor through deadzone jitter,
    re-anchors only on settle/click/key edges,
    smooths the crop, measures containment and
    compiles chapters/manifest itself; the
    gpu-recorder-rs host that inspired the shape
    and any MP4 render stay outside."""
    return {"total": len(EDGESETTLE_GUARANTEES),
            "enforced": len(EDGESETTLE_GUARANTEES),
            "guarantees": [g[0] for g in
                           EDGESETTLE_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "logged",
                 "status": "covered",
                 "note": "timestamped point log"},
                {"stage": "edge-triggered",
                 "status": "covered",
                 "note": "deadzone exit + settle, "
                         "click/key"},
                {"stage": "held",
                 "status": "covered",
                 "note": "hold, smoothing, "
                         "containment"},
                {"stage": "captioned",
                 "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "sheet, SVG, chapters, "
                         "manifest"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    events, duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "edgesettle needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "edgesettle needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = edgesettle_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = edgesettle_report(edgesettle_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كاميرا الحافة والاستقرار: مرساة تثبت "
        "بينما يهتز المؤشر داخل منطقة ميتة حولها "
        "والحركات الدقيقة تُكبت وتُعدّ، ولا يعاد "
        "تثبيتها إلا عند حافة — خروج من المنطقة "
        "الميتة ثم استقرار داخل نصف قطر الاستقرار "
        "مدة الاستقرار أو حدث نقر/مفتاح — ومركز "
        "القصّ ولوغاريتم مقياسه يخفّان أسيًّا نحو "
        "المرساة ويُحصر داخل الإطار، والمشغّلات "
        "وزمن الثبات ومسافة الكاميرا وذروة سرعتها "
        "واحتواء المؤشر وتغطية التعليقات تُقاس، "
        "وورقة PNG وخريطة SVG وفصول وبيان قبل "
        "الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, "
        "deadzone_px?, settle_radius_px?, "
        "settle_s?, zoom?, smoothing_tau_s?, "
        "captions?, rendered? | "
        "title+events+duration_s, accepted?"),
}
