"""بوابة الكاميرا ذات الإطارات المفتاحية
(film.camkey).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``camkey`` في القلم الحي (run 105): المؤلف
يعلن الكاميرا نفسها — إطارات مفتاحية بزمن ومركز
وتكبير ودوران وتخفيف لكل مقطع وعنوان ونقطة
تركيز اختيارية — وكل مقطع يستوفي المركز
ولوغاريتم التكبير والدوران والتركيز إطارًا
إطارًا تحت تخفيفه المعلن (خطي، smoothstep،
ease-in/out/in-out، cubic-bezier)، وتثبت الكاميرا
قبل أول إطار مفتاحي وبعد آخره، ويُحصر القصّ
داخل الإطار كل إطار. مسافة المقطع وسرعتاه
المتوسطة والذروة ومقاطع الثبات (dwell) وطول
المسار واحتواء التركيز المعلن وتغطية التعليقات
وسرعتها تُقاس، وورقة PNG وخريطة SVG وفصول
وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
code-dev-pro/tilo-motion-studio مدروس منها
(MIT كما دوّنه القلم per-listing؛ المضيف نفسه
غير مضمّن ولا أي رندر MP4) — عقد فقط، لا مضيف
ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.settlezoom`` مفتاحية تكبير مشتقة من
استقرار المؤشر، و``film.clickblock`` كتل تكبير
من النقرات، و``film.focuszone`` مناطق تركيز
واسعة، و``film.edgesettle`` مرساة آلة حالة
بمنطقة ميتة؛ لا شيء قبلها أخذ إطارات كاميرا
مفتاحية يعلنها المؤلف بمركز وتكبير ودوران
وتخفيف لكل مقطع ونقطة تركيز واستوفاها
لوغاريتميًا مع قياس الثبات والاحتواء.

- :func:`camkey_compile` استيفاء المسار المعلن
  وقياس الثبات والمسار والاحتواء.
- :func:`camkey_at` الكاميرا عند زمن.
- :func:`camkey_png_bytes` ورقة اتصال PNG.
- :func:`camkey_svg_text` خريطة المسار
  والمقاطع SVG.
- :func:`camkey_chapters_text` فصول المقاطع.
- :func:`camkey_manifest_text` بيان الإطارات
  المفتاحية والكاميرا.
- البوابة ``camkey_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, keyframes, duration_s, fps, width,
  height, max_zoom, captions, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق +
  سبب.

حد صريح: مضيف tilo-motion-studio وأي رندر MP4
يبقون خارجًا؛ البوابة تستوفي الإطارات المفتاحية
المعلنة هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.camkey"

CAMKEY_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(code-dev-pro/tilo-motion-studio MIT-per-"
     "listing; host stays outside, no code copied)"),
    ("keyframed", "author-declared keyframes carry "
     "time, centre, zoom, rotation, per-segment "
     "easing, label and optional focus point; "
     "unlabelled, out-of-order and duplicate-time "
     "keyframes named"),
    ("interpolated", "each segment interpolates "
     "centre, log-zoom, rotation and focus per "
     "frame under its declared easing (linear, "
     "smoothstep, ease-in/out/in-out, cubic-"
     "bezier); holds before first/after last"),
    ("framed", "crop clamped in frame every frame; "
     "segment distance/mean/peak speed, dwell/hold "
     "stretches, path length and declared-focus "
     "containment measured"),
    ("captioned", "caption coverage and reading "
     "speed measured"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
CAMKEY_STATUSES = ("completed", "failed")
CAMKEY_MAX_KEYFRAMES = 16384
CAMKEY_EASINGS = ("linear", "smoothstep", "ease-in",
                  "ease-out", "ease-in-out",
                  "cubic-bezier")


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


def _ease(name, u, bezier=None):
    """Eased fraction for one segment position."""
    u = min(1.0, max(0.0, u))
    if name == "linear":
        return u
    if name == "smoothstep":
        return u * u * (3.0 - 2.0 * u)
    if name == "ease-in":
        return u * u * u
    if name == "ease-out":
        return 1.0 - (1.0 - u) ** 3
    if name == "ease-in-out":
        return (4.0 * u ** 3 if u < 0.5
                else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0)
    x1, y1, x2, y2 = bezier or (0.42, 0.0, 0.58, 1.0)
    lo, hi, t = 0.0, 1.0, u
    for _ in range(40):
        mt = 1.0 - t
        x = (3 * mt * mt * t * x1 + 3 * mt * t * t * x2
             + t ** 3)
        if abs(x - u) < 1e-9:
            break
        if x < u:
            lo = t
        else:
            hi = t
        t = (lo + hi) / 2.0
    mt = 1.0 - t
    return (3 * mt * mt * t * y1 + 3 * mt * t * t * y2
            + t ** 3)


def _parse_keyframes(keyframes, duration, width,
                     height):
    if not isinstance(keyframes, list):
        raise ValueError("keyframes must be a list")
    if len(keyframes) > CAMKEY_MAX_KEYFRAMES:
        raise ValueError("too many keyframes")
    parsed, out_of_order, prev_t = [], 0, None
    for index, raw in enumerate(keyframes):
        if not isinstance(raw, dict):
            raise ValueError("keyframe must be a dict")
        t = _num(raw.get("t_s", raw.get("t")),
                 "keyframe t_s")
        if t < 0 or t > duration:
            raise ValueError("keyframe time invalid")
        if prev_t is not None and t < prev_t:
            out_of_order += 1
        prev_t = t
        centre = raw.get("centre", raw.get("center"))
        if centre is None:
            centre = [raw.get("x"), raw.get("y")]
        if not isinstance(centre, (list, tuple)) \
                or len(centre) != 2:
            raise ValueError("keyframe centre [x, y]")
        cx = _num(centre[0], "keyframe centre x")
        cy = _num(centre[1], "keyframe centre y")
        zoom = _num(raw.get("zoom",
                            raw.get("scale", 1.0)),
                    "keyframe zoom")
        if zoom <= 0:
            raise ValueError("keyframe zoom > 0")
        rotation = _num(
            raw.get("rotation_deg",
                    raw.get("rotation", 0.0)),
            "keyframe rotation_deg")
        easing = str(raw.get("easing")
                     or "smoothstep").strip().lower() \
            .replace("_", "-")
        if easing not in CAMKEY_EASINGS:
            raise ValueError(
                "keyframe easing %r unknown" % easing)
        bezier = raw.get("bezier")
        if bezier is not None:
            if not isinstance(bezier, (list, tuple)) \
                    or len(bezier) != 4:
                raise ValueError(
                    "bezier [x1, y1, x2, y2]")
            bezier = [_num(v, "bezier") for v in bezier]
            if not (0 <= bezier[0] <= 1
                    and 0 <= bezier[2] <= 1):
                raise ValueError("bezier x in 0..1")
        focus = raw.get("focus")
        if focus is not None:
            if not isinstance(focus, (list, tuple)) \
                    or len(focus) != 2:
                raise ValueError("keyframe focus [x, y]")
            focus = [round(_num(focus[0], "focus x"), 3),
                     round(_num(focus[1], "focus y"), 3)]
        parsed.append({
            "id": "kf-%d" % (index + 1),
            "index": index,
            "t_s": round(t, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "zoom": round(zoom, 6),
            "rotation_deg": round(rotation, 6),
            "easing": easing, "bezier": bezier,
            "label": str(raw.get("label")
                         or "").strip(),
            "focus": focus,
            "inside": 0 <= cx <= width
            and 0 <= cy <= height,
            "focus_inside": focus is None or (
                0 <= focus[0] <= width
                and 0 <= focus[1] <= height)})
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


class _Track:
    """Declared keyframes sampled per frame: holds at
    the ends, eases centre/log-zoom/rotation/focus
    inside each segment."""

    def __init__(self, ordered, width, height):
        self.ordered = ordered
        self.width = width
        self.height = height

    def state_at(self, t):
        ordered = self.ordered
        if not ordered:
            return (self.width / 2.0, self.height / 2.0,
                    1.0, 0.0, None, None)
        if t <= ordered[0]["t_s"]:
            k = ordered[0]
            return (k["centre"][0], k["centre"][1],
                    k["zoom"], k["rotation_deg"],
                    k["focus"], None)
        for pos in range(1, len(ordered)):
            b = ordered[pos]
            if t <= b["t_s"]:
                a = ordered[pos - 1]
                span = max(b["t_s"] - a["t_s"], 1e-9)
                u = _ease(a["easing"],
                          (t - a["t_s"]) / span,
                          a["bezier"])
                focus = None
                if a["focus"] and b["focus"]:
                    focus = [
                        a["focus"][0] + (b["focus"][0]
                                         - a["focus"][0]) * u,
                        a["focus"][1] + (b["focus"][1]
                                         - a["focus"][1]) * u]
                elif a["focus"] or b["focus"]:
                    focus = a["focus"] or b["focus"]
                return (
                    a["centre"][0] + (b["centre"][0]
                                      - a["centre"][0]) * u,
                    a["centre"][1] + (b["centre"][1]
                                      - a["centre"][1]) * u,
                    math.exp(math.log(a["zoom"])
                             + (math.log(b["zoom"])
                                - math.log(a["zoom"])) * u),
                    a["rotation_deg"]
                    + (b["rotation_deg"]
                       - a["rotation_deg"]) * u,
                    focus, "seg-%d" % pos)
        k = ordered[-1]
        return (k["centre"][0], k["centre"][1],
                k["zoom"], k["rotation_deg"],
                k["focus"], None)


def camkey_compile(title, keyframes, duration_s,
                   fps=30, width=1920, height=1080,
                   max_zoom=4.0, captions=None):
    """Compile a declared camera-keyframe track;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("camkey title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    max_zoom = _num(max_zoom, "max_zoom")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if max_zoom < 1.0:
        raise ValueError("max_zoom >= 1")
    parsed, out_of_order = _parse_keyframes(
        keyframes, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t_s"], e["index"]))
    duplicate_times = sum(
        1 for a, b in zip(ordered, ordered[1:])
        if abs(a["t_s"] - b["t_s"]) < 1e-9)
    aspect = width / height
    frames = int(round(duration * fps))
    dt = 1.0 / fps
    track_obj = _Track(ordered, width, height)
    track, crop_ratios = [], []
    travel = peak_speed = 0.0
    prev = None
    contained = counted = clamped_frames = 0
    hold_frames = 0
    seg_peak = {}
    for frame in range(frames + 1):
        t = frame * dt
        cx, cy, zoom, rotation, focus, seg_id = \
            track_obj.state_at(min(t, duration))
        eff_zoom = min(max(zoom, 1.0), max_zoom)
        crop_w = width / eff_zoom
        crop_h = crop_w / aspect
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        if abs(left + crop_w / 2.0 - cx) > 0.01 \
                or abs(top + crop_h / 2.0 - cy) > 0.01:
            clamped_frames += 1
        if focus is not None:
            counted += 1
            if left <= focus[0] <= left + crop_w \
                    and top <= focus[1] \
                    <= top + crop_h:
                contained += 1
        crop_ratios.append(crop_w * crop_h
                           / (width * height))
        speed = 0.0
        if prev is not None:
            step = math.hypot(cx - prev[0],
                              cy - prev[1])
            travel += step
            speed = step * fps
            peak_speed = max(peak_speed, speed)
            if seg_id:
                seg_peak[seg_id] = max(
                    seg_peak.get(seg_id, 0.0), speed)
        if speed < 5.0:
            hold_frames += 1
        prev = (cx, cy)
        track.append({
            "frame": frame, "t": round(t, 6),
            "zoom": round(eff_zoom, 6),
            "declared_zoom": round(zoom, 6),
            "rotation_deg": round(rotation, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3),
                     round(crop_h, 3)],
            "focus": ([round(focus[0], 3),
                       round(focus[1], 3)]
                      if focus else None),
            "segment": seg_id})
    segments = []
    dwell_s = longest_dwell = 0.0
    longest_gap = 0.0
    for pos in range(1, len(ordered)):
        a, b = ordered[pos - 1], ordered[pos]
        span = b["t_s"] - a["t_s"]
        dist = math.hypot(b["centre"][0] - a["centre"][0],
                          b["centre"][1] - a["centre"][1])
        dwell = (dist < 1.0
                 and abs(b["zoom"] - a["zoom"]) < 0.001
                 and abs(b["rotation_deg"]
                         - a["rotation_deg"]) < 0.01)
        if dwell and span > 0:
            dwell_s += span
            longest_dwell = max(longest_dwell, span)
        longest_gap = max(longest_gap, span)
        segments.append({
            "id": "seg-%d" % pos,
            "from": a["id"], "to": b["id"],
            "start_s": a["t_s"], "end_s": b["t_s"],
            "label": b["label"] or a["label"],
            "easing": a["easing"],
            "distance_px": round(dist, 3),
            "mean_speed_px_s": round(dist / span, 3)
            if span > 0 else 0.0,
            "peak_speed_px_s": round(
                seg_peak.get("seg-%d" % pos, 0.0), 3),
            "zoom_from": a["zoom"],
            "zoom_to": b["zoom"],
            "dwell": bool(dwell and span > 0)})
    spans, caption_coverage, fast = _captions(
        captions, duration)
    stats = {
        "keyframes": len(parsed),
        "segments": len(segments),
        "easings": {name: sum(
            1 for k in parsed if k["easing"] == name)
            for name in CAMKEY_EASINGS},
        "unlabelled": [k["id"] for k in parsed
                       if not k["label"]],
        "outside_keyframes": [k["id"] for k in parsed
                              if not k["inside"]],
        "outside_focus": [k["id"] for k in parsed
                          if not k["focus_inside"]],
        "focus_keyframes": sum(
            1 for k in parsed if k["focus"]),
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
        "declared_max_zoom": round(max(
            (k["zoom"] for k in parsed), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "max_rotation_deg": round(max(
            (abs(k["rotation_deg"]) for k in parsed),
            default=0.0), 6),
        "path_length_px": round(travel, 3),
        "peak_speed_px_s": round(peak_speed, 3),
        "dwell_s": round(dwell_s, 6),
        "longest_dwell_s": round(longest_dwell, 6),
        "dwell_segments": sum(
            1 for s in segments if s["dwell"]),
        "hold_frames": hold_frames,
        "longest_gap_s": round(longest_gap, 6),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "no_keyframes": not parsed}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "max_zoom": max_zoom, "frames": frames,
        "declared_keyframes": parsed,
        "samples": track, "segments": segments,
        "captions": spans, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def camkey_at(title, keyframes, duration_s, time_s,
              **kwargs):
    """Camera state at ``time_s``."""
    req = camkey_compile(title, keyframes,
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
            "rotation_deg": sample["rotation_deg"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "focus": sample["focus"],
            "segment": sample["segment"]}


def camkey_chapters_text(title, keyframes,
                         duration_s, **kwargs):
    """One chapter line per segment."""
    req = camkey_compile(title, keyframes,
                         duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s %.0fpx peak %.0fpx/s%s"
        % (s["id"], s["start_s"], s["end_s"],
           s["easing"], s["label"] or "unlabelled",
           s["distance_px"], s["peak_speed_px_s"],
           " dwell" if s["dwell"] else "")
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def camkey_manifest_text(title, keyframes,
                         duration_s, **kwargs):
    """Keyframe/camera manifest."""
    req = camkey_compile(title, keyframes,
                         duration_s, **kwargs)
    st = req["stats"]
    lines = ["# camkey %s %.3fs %d frames %d keyframes "
             "%d segments contained %.0f%% max %.2fx "
             "path %.0fpx dwell %.2fs captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["keyframes"],
                st["segments"],
                100 * st["containment"],
                st["max_zoom_used"],
                st["path_length_px"], st["dwell_s"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for kf in req["declared_keyframes"]:
        lines.append(
            "keyframe %s %.3fs centre %g,%g zoom %.2f "
            "rot %.1f %s %s"
            % (kf["id"], kf["t_s"], kf["centre"][0],
               kf["centre"][1], kf["zoom"],
               kf["rotation_deg"], kf["easing"],
               kf["label"] or "unlabelled"))
    lines.append(
        "camera path %.0fpx peak %.0fpx/s clamped %df "
        "duplicate-times %d out-of-order %d"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["clamped_frames"], st["duplicate_times"],
           st["out_of_order"]))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def camkey_png_bytes(title, keyframes, duration_s,
                     **kwargs):
    """Contact sheet: keyframe path + crops."""
    from PIL import Image, ImageDraw
    req = camkey_compile(title, keyframes,
                         duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "camkey %s: %.1fs %d keyframes %d segments "
              "contained %.0f%% path %.0fpx"
              % (req["title"], st["duration_s"],
                 st["keyframes"], st["segments"],
                 100 * st["containment"],
                 st["path_length_px"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    path = [(90 + s["centre"][0] * sx,
             60 + s["centre"][1] * sy)
            for s in req["samples"][::5]]
    if len(path) > 1:
        draw.line(path, fill=(240, 240, 245), width=2)
    for pos, kf in enumerate(req["declared_keyframes"]):
        colour = _COLOURS[pos % len(_COLOURS)]
        x = 90 + kf["centre"][0] * sx
        y = 60 + kf["centre"][1] * sy
        draw.ellipse([x - 6, y - 6, x + 6, y + 6],
                     outline=colour, width=2)
        draw.text((x + 9, y - 6),
                  "%s %s %.2fx" % (kf["id"],
                                   kf["label"],
                                   kf["zoom"]),
                  fill=colour)
        if kf["focus"]:
            fx = 90 + kf["focus"][0] * sx
            fy = 60 + kf["focus"][1] * sy
            draw.line([fx - 5, fy, fx + 5, fy],
                      fill=colour)
            draw.line([fx, fy - 5, fx, fy + 5],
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
        draw.text((x0 + 4, 448), seg["id"],
                  fill=(20, 20, 28))
    lines = [
        "dwell %.2fs in %d segment(s) hold %df "
        "captions %.0f%% max %.2fx mean %.2fx"
        % (st["dwell_s"], st["dwell_segments"],
           st["hold_frames"],
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"]),
        "easings %s" % (", ".join(
            "%s %d" % kv for kv in st["easings"].items()
            if kv[1]) or "none"),
        "camera path %.0fpx peak %.0fpx/s clamped %df"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["clamped_frames"]),
        "camkey sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def camkey_svg_text(title, keyframes, duration_s,
                    **kwargs):
    """Keyframe path + segments as SVG."""
    req = camkey_compile(title, keyframes,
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
        "%.1f,%.1f" % (40 + s["centre"][0] * sx,
                       40 + s["centre"][1] * sy)
        for s in req["samples"][::5])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#f0f0f5" stroke-width="2"/>' % points)
    for pos, kf in enumerate(req["declared_keyframes"]):
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="6" '
            'fill="none" stroke="%s" stroke-width="2"/>'
            % (40 + kf["centre"][0] * sx,
               40 + kf["centre"][1] * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s %.2fx</text>'
            % (40 + kf["centre"][0] * sx + 9,
               40 + kf["centre"][1] * sy + 4, colour,
               kf["id"], kf["label"], kf["zoom"]))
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
        'font-size="13">camkey %s: %.1fs, '
        '%d keyframes, %d segments, dwell %.2fs, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["keyframes"], st["segments"],
           st["dwell_s"], 100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "max_zoom": d.get("max_zoom", 4.0),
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
        add("camkey-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("camkey-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT (tilo-motion-studio per "
            "listing); host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = camkey_compile(
            d.get("title"), d.get("keyframes"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("camkey-invalid-input", "error", str(exc),
            "declare keyframes the compiler can hold",
            "keyframed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"keyframes": st["keyframes"],
                 "segments": st["segments"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_keyframes"]:
            add("camkey-no-keyframes", "error",
                "no camera keyframes declared",
                "declare at least one keyframe",
                "keyframed")
        if st["outside_keyframes"] \
                or st["outside_focus"]:
            add("camkey-keyframe-outside", "error",
                "keyframe centre(s) %s / focus %s "
                "outside the frame"
                % (st["outside_keyframes"],
                   st["outside_focus"]),
                "keep centres and focus in frame",
                "keyframed")
        if st["counted_frames"] \
                and st["containment"] < 0.9:
            add("camkey-containment", "error",
                "declared focus inside crop only %.0f%% "
                "of frames" % (100 * st["containment"]),
                "centre keyframes on their focus or "
                "lower the zoom", "framed")
        if st["caption_coverage"] < 0.5:
            add("camkey-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled"]:
            add("camkey-unlabelled", "warning",
                "unlabelled keyframe(s) %s"
                % (st["unlabelled"],),
                "label every keyframe", "keyframed")
        if st["declared_max_zoom"] > 2.8:
            add("camkey-excessive-zoom", "warning",
                "declared zoom reaches %.2fx"
                % st["declared_max_zoom"],
                "crop is very tight; pull back",
                "framed")
        if st["peak_speed_px_s"] > 2400:
            add("camkey-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "lengthen the segment; camera whips",
                "framed")
        if st["max_rotation_deg"] > 15:
            add("camkey-excessive-rotation", "warning",
                "rotation reaches %.1fdeg"
                % st["max_rotation_deg"],
                "keep spatial tilt readable", "framed")
        if st["clamped_frames"]:
            add("camkey-clamped-centre", "warning",
                "crop clamped off declared centre on "
                "%d frame(s)" % st["clamped_frames"],
                "move centres in from the edges",
                "framed")
        if st["fast_captions"]:
            add("camkey-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("camkey-idle-gap", "warning",
                "longest keyframe gap %.2fs"
                % st["longest_gap_s"],
                "add a keyframe or trim the stretch",
                "captioned")
        if st["out_of_order"]:
            add("camkey-out-of-order", "warning",
                "%d keyframe(s) out of time order"
                % st["out_of_order"],
                "sort the keyframe list", "keyframed")
        if st["duplicate_times"]:
            add("camkey-duplicate-time", "warning",
                "%d duplicate keyframe time(s)"
                % st["duplicate_times"],
                "one keyframe per time", "keyframed")
        if complete:
            if rendered != proof:
                add("camkey-rendered-mismatch", "error",
                    "rendered track differs from "
                    "camkey_compile output",
                    "ship camkey_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CAMKEY_STATUSES:
        add("camkey-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("camkey-output-failed", "error",
            "camkey marked failed",
            "recompile the track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "camkey", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("camkey bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "keyframes": d.get("keyframes"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def camkey_plan(d):
    """Plan the camera-keyframe gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "keyframes", "duration_s", "fps", "width",
    "height", "max_zoom", "captions", "rendered":
    <camkey_compile output>, "status", "accepted":
    [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("camkey", _normalise,
                      _evaluate, d)


def camkey_check(plan):
    """Validate a :func:`camkey_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("camkey", "a", _evaluate,
                       camkey_coverage, plan)


def camkey_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(camkey_check, camkey_text,
                        plan)


def camkey_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("camkey", camkey_check, plan)


def camkey_coverage():
    """The six camera-keyframe guarantees, all
    enforced, plus honest pipeline coverage: this
    module interpolates the declared keyframes under
    their easings, clamps the crop, measures
    dwell/path/containment and compiles chapters/
    manifest itself; the tilo-motion-studio host
    that inspired the shape and any MP4 render
    stay outside."""
    return {"total": len(CAMKEY_GUARANTEES),
            "enforced": len(CAMKEY_GUARANTEES),
            "guarantees": [g[0] for g in
                           CAMKEY_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "keyframed",
                 "status": "covered",
                 "note": "declared spatial keyframes"},
                {"stage": "interpolated",
                 "status": "covered",
                 "note": "per-segment easing, "
                         "log-zoom"},
                {"stage": "framed",
                 "status": "covered",
                 "note": "clamped crop, dwell, path"},
                {"stage": "captioned",
                 "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "sheet, SVG, chapters, "
                         "manifest"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    keyframes, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("camkey needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("keyframes") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "camkey needs rendered, or "
                "title+keyframes+duration_s")
        bundle["rendered"] = camkey_compile(
            bundle["title"], bundle["keyframes"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = camkey_report(camkey_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الكاميرا ذات الإطارات المفتاحية: "
        "المؤلف يعلن إطارات بزمن ومركز وتكبير "
        "ودوران وتخفيف لكل مقطع (خطي وsmoothstep "
        "وease وcubic-bezier) وعنوان ونقطة تركيز، "
        "وكل مقطع يستوفي المركز ولوغاريتم التكبير "
        "والدوران والتركيز إطارًا إطارًا وتثبت "
        "الكاميرا قبل الأول وبعد الأخير ويُحصر "
        "القصّ داخل الإطار، ومسافة المقطع وسرعتاه "
        "ومقاطع الثبات وطول المسار واحتواء التركيز "
        "وتغطية التعليقات تُقاس، وورقة PNG وخريطة "
        "SVG وفصول وبيان قبل الشحن",
        "board{name}, licence, title, keyframes, "
        "duration_s, fps?, width?, height?, "
        "max_zoom?, captions?, rendered? | "
        "title+keyframes+duration_s, accepted?"),
}
