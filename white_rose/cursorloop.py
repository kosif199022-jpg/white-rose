"""بوابة حلقة المؤشر والارتداد والتمايل
(film.cursorloop).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``cursorloop`` في القلم الحي (run 115):
الوحدة هنا هي مقطع قياس المؤشر المعلن نفسه —
مقاطع بمعرّف وامتداد وعنوان ونقاط طريق ووضع
حلقة (تكرار يلتفّ إلى البداية، وذهاب وإياب
ينعكس، وارتداد ينعكس بتسهيل عند الطرفين،
وتمايل يزيح عموديًا على المسار بإزاحة جيبية
تتلاشى عند لحام الحلقة) تُجمَّع إلى مواضع مؤشر
لكل إطار، وخطأ إغلاق الحلقة (مسافة البداية
والنهاية) وانقطاع السرعة عند اللحام يُقاسان لكل
مقطع ولا يُفترضان، وعدد الارتدادات وأقصى
سعة تمايل وطول المسار وذروة سرعة المؤشر وزمن
الخمول تُقاس من المسار المجمّع، وتغطية
التعليقات وسرعة القراءة تُقاس، وورقة PNG
وخريطة SVG وفصول وبيان تُجمَّع حتميًا وتُهشَّم.
نموذج Recordly مدروس منها (AGPL كما دوّنه
القلم: تسجيل فقط DO-NOT-EMBED، المضيف نفسه غير
مضمّن ولا أي رندر MP4) — عقد فقط، لا مضيف ولا
كود منسوخ، وادّعاء ترخيص قابل للتضمين يُحظر.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.aidemo`` حركة مسهّلة واحدة بين
خطوات معلنة، و``film.openscreen`` تنعيم عيّنات
مؤشر مسجّلة داخل تحرير مقاطع، و``film.recordly``
إطارات مشروع بمناطق تكبير، و``film.autokast``
أحداث مؤشر خام؛ لا شيء قبلها جمّع مقاطع مؤشر
معلنة تلتفّ نقاطها بلا لحام مرئي مع قياس خطأ
الإغلاق وانقطاع سرعة اللحام.

- :func:`cursorloop_compile` تجميع المقاطع إلى
  مواضع لكل إطار وقياسها.
- :func:`cursorloop_at` موضع المؤشر عند زمن.
- :func:`cursorloop_png_bytes` ورقة اتصال PNG.
- :func:`cursorloop_svg_text` خريطة المسارات
  والخط الزمني SVG.
- :func:`cursorloop_chapters_text` فصول المقاطع.
- :func:`cursorloop_manifest_text` بيان الحلقة.
- البوابة ``cursorloop_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, segments, duration_s, fps, captions,
  closure_cap_px, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Recordly (AGPL، تسجيل فقط) وأي
رندر MP4 يبقون خارجًا، وقياس المؤشر معلن فقط
(لا تسجيل شاشة هنا)؛ البوابة تجمّع وتربط
وتحكم هنا محليًا.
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
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.cursorloop"

CURSORLOOP_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (Recordly is AGPL, record-only; "
     "recorder host stays outside, no code copied)"),
    ("tracked", "cursor segments carry id, span, "
     "label, waypoints and loop mode; unlabelled, "
     "outside, duplicate-id, out-of-order, "
     "duplicate-start and overlapping segments named"),
    ("looped", "declared telemetry compiled to "
     "per-frame cursor positions: repeat wraps, "
     "pingpong reverses, bounce eases at the ends, "
     "sway adds a perpendicular sinusoidal offset "
     "decaying to zero at the loop seam"),
    ("seamed", "loop closure error (start/end "
     "distance) and velocity discontinuity at the "
     "seam measured per segment; closure over the "
     "declared cap blocks, seam jumps warn"),
    ("measured", "bounce count, sway maximum "
     "amplitude, path length, peak cursor speed "
     "and idle-gap time measured from the compiled "
     "per-frame track"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
CURSORLOOP_STATUSES = ("completed", "failed")
CURSORLOOP_MAX_SEGMENTS = 65536
CURSORLOOP_MODES = ("repeat", "pingpong", "bounce",
                    "sway")
CURSORLOOP_EASINGS = ("linear", "ease_in", "ease_out",
                      "ease_in_out")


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


def _ease(name, u):
    """Bounce easing curve at normalised phase *u*."""
    if name == "ease_in":
        return u * u
    if name == "ease_out":
        return 1.0 - (1.0 - u) * (1.0 - u)
    if name == "ease_in_out":
        return u * u * (3.0 - 2.0 * u)
    return u


def _path_at(points, u):
    """Interpolate waypoints (t normalised 0..1)."""
    if u <= points[0]["u"]:
        return points[0]["x"], points[0]["y"]
    for a, b in zip(points, points[1:]):
        if u <= b["u"]:
            span = max(b["u"] - a["u"], 1e-12)
            f = (u - a["u"]) / span
            return (a["x"] + f * (b["x"] - a["x"]),
                    a["y"] + f * (b["y"] - a["y"]))
    return points[-1]["x"], points[-1]["y"]


def _parse_points(raw, sid, cycle):
    raw_points = raw.get("points") \
        or raw.get("waypoints")
    if not isinstance(raw_points, (list, tuple)) \
            or len(raw_points) < 2:
        raise ValueError(
            "segment %s needs >= 2 points" % sid)
    points = []
    for item in raw_points:
        if not isinstance(item, dict):
            raise ValueError("point must be a dict")
        pt = _num(item.get("t", 0.0), "point t")
        px = _num(item.get("x"), "point x")
        py = _num(item.get("y"), "point y")
        if pt < 0 or pt > cycle + 1e-9:
            raise ValueError(
                "point t outside loop cycle")
        points.append({"t": round(pt, 6),
                       "u": round(pt / cycle, 9),
                       "x": round(px, 6),
                       "y": round(py, 6)})
    if any(b["t"] < a["t"] for a, b in
           zip(points, points[1:])):
        raise ValueError("points out of time order")
    return points


def _seam_measures(mode, points, cycle):
    """Closure error and seam velocity jump of one
    segment: reversing modes close by construction,
    wrapping modes must land back on their start."""
    first, last = points[0], points[-1]
    if mode in ("pingpong", "bounce"):
        closure = 0.0
    else:
        closure = math.hypot(last["x"] - first["x"],
                             last["y"] - first["y"])

    def velocity(a, b):
        dt = max((b["u"] - a["u"]) * cycle, 1e-9)
        return ((b["x"] - a["x"]) / dt,
                (b["y"] - a["y"]) / dt)

    v_start = velocity(points[0], points[1])
    v_end = velocity(points[-2], points[-1])
    if mode in ("pingpong", "bounce"):
        seam_v = math.hypot(v_start[0] + v_end[0],
                            v_start[1] + v_end[1])
    else:
        seam_v = math.hypot(v_start[0] - v_end[0],
                            v_start[1] - v_end[1])
    return closure, seam_v


def _parse_segments(segments, duration):
    if segments is None:
        segments = []
    if not isinstance(segments, (list, tuple)):
        raise ValueError("segments must be a list")
    if len(segments) > CURSORLOOP_MAX_SEGMENTS:
        raise ValueError("too many segments")
    parsed, seen, duplicate_ids = [], set(), []
    for raw in segments:
        if not isinstance(raw, dict):
            raise ValueError("segment must be a dict")
        sid = str(raw.get("id") or "").strip()
        if not sid:
            raise ValueError("segment id required")
        if sid in seen and sid not in duplicate_ids:
            duplicate_ids.append(sid)
        seen.add(sid)
        start = _num(raw.get("start_s"),
                     "segment start_s")
        end = _num(raw.get("end_s"), "segment end_s")
        if end <= start:
            raise ValueError("segment span invalid")
        mode = str(raw.get("mode") or "repeat").strip()
        if mode not in CURSORLOOP_MODES:
            raise ValueError("unknown loop mode %r"
                             % (mode,))
        easing = str(raw.get("bounce_easing")
                     or "ease_in_out").strip()
        if easing not in CURSORLOOP_EASINGS:
            raise ValueError("unknown bounce easing %r"
                             % (easing,))
        loops = raw.get("loops", 1)
        if isinstance(loops, bool) \
                or not isinstance(loops, int) \
                or loops < 1 or loops > 10000:
            raise ValueError("loops must be int >= 1")
        amp = _num(raw.get("sway_amplitude_px", 0.0),
                   "sway_amplitude_px")
        freq = _num(raw.get("sway_frequency_hz", 0.0),
                    "sway_frequency_hz")
        if amp < 0 or freq < 0:
            raise ValueError("sway values >= 0")
        span = end - start
        cycle = span / loops
        points = _parse_points(raw, sid, cycle)
        closure, seam_v = _seam_measures(
            mode, points, cycle)
        parsed.append({
            "id": sid,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "label": str(raw.get("label") or "").strip(),
            "mode": mode, "loops": loops,
            "cycle_s": round(cycle, 6),
            "bounce_easing": easing,
            "sway_amplitude_px": round(amp, 6),
            "sway_frequency_hz": round(freq, 6),
            "points": points,
            "outside": start < 0 or end > duration,
            "closure_error_px": round(closure, 6),
            "seam_velocity_px_s": round(seam_v, 6),
            "bounces": loops if mode in (
                "pingpong", "bounce") else 0})
    return parsed, duplicate_ids


def _frame_position(seg, local):
    """Cursor xy, phase and sway offset at *local*
    seconds into one segment."""
    cycle = seg["cycle_s"]
    u = (local % cycle) / cycle
    if seg["mode"] == "pingpong":
        phase = 2 * u if u < 0.5 else 2 - 2 * u
    elif seg["mode"] == "bounce":
        tri = 2 * u if u < 0.5 else 2 - 2 * u
        phase = _ease(seg["bounce_easing"], tri)
    else:
        phase = u
    x, y = _path_at(seg["points"], phase)
    sway_px = 0.0
    if seg["mode"] == "sway" \
            and seg["sway_amplitude_px"] > 0:
        ahead = _path_at(seg["points"],
                         min(phase + 0.01, 1.0))
        dx, dy = ahead[0] - x, ahead[1] - y
        norm = math.hypot(dx, dy)
        if norm > 1e-9:
            envelope = math.sin(math.pi * u)
            sway_px = seg["sway_amplitude_px"] \
                * envelope * math.sin(
                    2 * math.pi
                    * seg["sway_frequency_hz"] * local)
            x += -dy / norm * sway_px
            y += dx / norm * sway_px
    return x, y, phase, sway_px


def _compile_frames(parsed, duration, fps):
    frame_count = int(round(duration * fps))
    if frame_count < 1 or frame_count > 10000000:
        raise ValueError("frame count out of range")
    frames, path_length, peak_speed = [], 0.0, 0.0
    sway_max, idle_frames, prev = 0.0, 0, None
    prev_seg = None
    for index in range(frame_count):
        t = index / fps
        seg = None
        for cand in parsed:
            if cand["start_s"] <= t < cand["end_s"]:
                seg = cand
                break
        if seg is None:
            idle_frames += 1
            frames.append({"frame": index,
                           "t": round(t, 6),
                           "segment": None, "mode": None,
                           "x": None, "y": None,
                           "phase": None,
                           "sway_px": 0.0})
            prev = None
            prev_seg = None
            continue
        local = t - seg["start_s"]
        x, y, phase, sway_px = _frame_position(
            seg, local)
        if seg["mode"] == "sway" \
                and seg["sway_amplitude_px"] > 0:
            sway_max = max(sway_max, abs(sway_px))
        if prev is not None and prev_seg == seg["id"]:
            step = math.hypot(x - prev[0], y - prev[1])
            path_length += step
            peak_speed = max(peak_speed, step * fps)
        prev = (x, y)
        prev_seg = seg["id"]
        frames.append({"frame": index, "t": round(t, 6),
                       "segment": seg["id"],
                       "mode": seg["mode"],
                       "x": round(x, 6),
                       "y": round(y, 6),
                       "phase": round(phase, 9),
                       "sway_px": round(sway_px, 6)})
    return frames, frame_count, idle_frames, \
        path_length, peak_speed, sway_max


def _parse_captions(captions, duration):
    caption_spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        caption_spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text") or "").strip()})
    cursor_t = covered = 0.0
    for cap_item in sorted(caption_spans,
                           key=lambda c: c["start_s"]):
        if cap_item["end_s"] > cursor_t:
            covered += cap_item["end_s"] - max(
                cursor_t, cap_item["start_s"])
            cursor_t = cap_item["end_s"]
    fast_captions = [
        c["text"][:24] for c in caption_spans
        if c["text"] and len(c["text"].split())
        / max(c["end_s"] - c["start_s"], 1e-9) > 4.0]
    return caption_spans, covered, fast_captions


def cursorloop_compile(title, segments, duration_s,
                       fps=30, captions=None,
                       closure_cap_px=32.0):
    """Compile declared cursor-loop telemetry to
    per-frame positions and measure the seam:
    repeat wraps, pingpong reverses, bounce
    reverses with easing at the ends, sway offsets
    perpendicular to the path with an envelope
    decaying to zero at the seam. Closure error
    and seam velocity discontinuity are measured,
    never assumed. Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("cursorloop title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    cap = _num(closure_cap_px, "closure_cap_px")
    if duration <= 0 or fps <= 0 or cap < 0:
        raise ValueError("duration/fps > 0, cap >= 0")
    parsed, duplicate_ids = _parse_segments(
        segments, duration)
    starts = [s["start_s"] for s in parsed]
    out_of_order = sum(1 for a, b in zip(starts,
                                         starts[1:])
                       if b < a)
    duplicate_starts = len(starts) - len(set(starts))
    overlaps = []
    ordered = sorted(parsed, key=lambda s: s["start_s"])
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"] - 1e-9:
            overlaps.append(b["id"])
    frames, frame_count, idle_frames, path_length, \
        peak_speed, sway_max = _compile_frames(
            parsed, duration, fps)
    caption_spans, covered, fast_captions = \
        _parse_captions(captions, duration)
    modes = {}
    for seg in parsed:
        modes[seg["mode"]] = modes.get(seg["mode"], 0) + 1
    closure_max = max([s["closure_error_px"]
                       for s in parsed] or [0.0])
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "closure_cap_px": round(cap, 6),
        "segments": parsed, "frames": frames,
        "captions": caption_spans,
        "stats": {
            "segments": len(parsed), "modes": modes,
            "frames": frame_count,
            "active_frames": frame_count - idle_frames,
            "idle_frames": idle_frames,
            "idle_gap_s": round(idle_frames / fps, 6),
            "duration_s": round(duration, 6),
            "closure_error_px": closure_max,
            "closure_cap_px": round(cap, 6),
            "closure_over": [s["id"] for s in parsed
                             if s["closure_error_px"]
                             > cap],
            "seam_jump": [s["id"] for s in parsed
                          if s["seam_velocity_px_s"]
                          > 600.0],
            "seam_velocity_max_px_s": max(
                [s["seam_velocity_px_s"]
                 for s in parsed] or [0.0]),
            "bounce_count": sum(s["bounces"]
                                for s in parsed),
            "sway_max_px": round(sway_max, 6),
            "sway_large": [s["id"] for s in parsed
                           if s["sway_amplitude_px"]
                           > 40.0],
            "path_length_px": round(path_length, 6),
            "peak_speed_px_s": round(peak_speed, 6),
            "fast_cursor": peak_speed > 1500.0,
            "captions": len(caption_spans),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "unlabelled": [s["id"] for s in parsed
                           if not s["label"]],
            "outside_segments": [s["id"] for s in parsed
                                 if s["outside"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "overlaps": overlaps,
            "no_segments": not parsed}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def cursorloop_at(title, segments, duration_s, time_s,
                  **kwargs):
    """Cursor position at one time; out-of-range
    times are refused, idle times name no segment."""
    req = cursorloop_compile(title, segments,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    index = min(int(t * req["fps"]),
                len(req["frames"]) - 1)
    frame = req["frames"][index]
    return {"t": round(t, 6), "frame": frame["frame"],
            "segment": frame["segment"],
            "mode": frame["mode"], "x": frame["x"],
            "y": frame["y"], "phase": frame["phase"],
            "sway_px": frame["sway_px"],
            "idle": frame["segment"] is None}


def cursorloop_chapters_text(title, segments,
                             duration_s, **kwargs):
    """One chapter line per cursor segment."""
    req = cursorloop_compile(title, segments,
                             duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s loops %d closure %.1fpx "
        "seam %.0fpx/s %s"
        % (s["id"], s["start_s"], s["end_s"], s["mode"],
           s["loops"], s["closure_error_px"],
           s["seam_velocity_px_s"], s["label"])
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def cursorloop_manifest_text(title, segments,
                             duration_s, **kwargs):
    """Cursor-loop compile manifest."""
    req = cursorloop_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# cursorloop %s %.3fs %d segments "
             "%d frames closure %.1fpx bounces %d "
             "sway %.1fpx path %.0fpx peak %.0fpx/s "
             "captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["segments"], st["frames"],
                st["closure_error_px"],
                st["bounce_count"], st["sway_max_px"],
                st["path_length_px"],
                st["peak_speed_px_s"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for seg in req["segments"]:
        lines.append(
            "segment %s %.3f..%.3f %s loops %d "
            "points %d closure %.1fpx seam %.0fpx/s %s"
            % (seg["id"], seg["start_s"], seg["end_s"],
               seg["mode"], seg["loops"],
               len(seg["points"]),
               seg["closure_error_px"],
               seg["seam_velocity_px_s"], seg["label"]))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append("idle %.3fs fast-cursor %s"
                 % (st["idle_gap_s"], st["fast_cursor"]))
    return "\n".join(lines) + "\n"


_MODE_RGB = {"repeat": (95, 209, 201),
             "pingpong": (150, 190, 255),
             "bounce": (232, 179, 75),
             "sway": (200, 120, 220)}
_MODE_HEX = {"repeat": "#5fd1c9", "pingpong": "#96beff",
             "bounce": "#e8b34b", "sway": "#c878dc"}


def _frame_bounds(req):
    xs = [f["x"] for f in req["frames"]
          if f["x"] is not None] or [0.0, 1.0]
    ys = [f["y"] for f in req["frames"]
          if f["y"] is not None] or [0.0, 1.0]
    return min(xs), max(xs), min(ys), max(ys)


def _frames_by_segment(req):
    by_seg = {}
    for frame in req["frames"]:
        if frame["segment"]:
            by_seg.setdefault(frame["segment"],
                              []).append(frame)
    return by_seg


def cursorloop_png_bytes(title, segments, duration_s,
                         **kwargs):
    """Contact sheet: cursor paths + timeline."""
    from PIL import Image, ImageDraw
    req = cursorloop_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "cursorloop %s: %.1fs %d segments "
              "closure %.1fpx bounces %d sway %.1fpx"
              % (req["title"], st["duration_s"],
                 st["segments"], st["closure_error_px"],
                 st["bounce_count"], st["sway_max_px"]),
              fill=(240, 240, 245))
    lo_x, hi_x, lo_y, hi_y = _frame_bounds(req)
    draw.rectangle([90, 60, 1010, 380], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    by_seg = _frames_by_segment(req)
    for seg in req["segments"]:
        pts = [(90 + (f["x"] - lo_x)
                / max(hi_x - lo_x, 1e-9) * 920,
                60 + (f["y"] - lo_y)
                / max(hi_y - lo_y, 1e-9) * 320)
               for f in by_seg.get(seg["id"], [])]
        if len(pts) > 1:
            draw.line(pts, fill=_MODE_RGB[seg["mode"]],
                      width=3)
        if pts:
            draw.ellipse([pts[0][0] - 6, pts[0][1] - 6,
                          pts[0][0] + 6, pts[0][1] + 6],
                         fill=(255, 255, 255))
            draw.text((pts[0][0] + 10, pts[0][1] - 6),
                      "%s %s" % (seg["id"], seg["mode"]),
                      fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    draw.text((90, 410), "timeline",
              fill=(180, 180, 195))
    draw.rectangle([90, 434, 1010, 500], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for seg in req["segments"]:
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        draw.rectangle([x0, 434, x1, 500],
                       fill=_MODE_RGB[seg["mode"]])
        draw.text((x0 + 4, 442),
                  "%s %s" % (seg["id"], seg["mode"]),
                  fill=(20, 20, 28))
    for cap_item in req["captions"]:
        x0 = 90 + cap_item["start_s"] / total * 920
        x1 = 90 + cap_item["end_s"] / total * 920
        draw.rectangle([x0, 514, x1, 534],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, 518), cap_item["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "path %.0fpx peak %.0fpx/s idle %.2fs "
        "seam max %.0fpx/s"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["idle_gap_s"],
           st["seam_velocity_max_px_s"]),
        "captions %.0f%% of timeline, closure cap "
        "%.0fpx" % (100 * st["caption_coverage"],
                    st["closure_cap_px"]),
        "teal repeat, blue pingpong, amber bounce, "
        "purple sway",
        "cursorloop sha %s" % req["sha256"][:16]]
    y = 556
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def cursorloop_svg_text(title, segments, duration_s,
                        **kwargs):
    """Cursor paths + timeline as SVG."""
    req = cursorloop_compile(title, segments,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    lo_x, hi_x, lo_y, hi_y = _frame_bounds(req)
    by_seg = _frames_by_segment(req)
    for seg in req["segments"]:
        pts = " ".join(
            "%.1f,%.1f" % (
                40 + (f["x"] - lo_x)
                / max(hi_x - lo_x, 1e-9) * 880,
                40 + (f["y"] - lo_y)
                / max(hi_y - lo_y, 1e-9) * 240)
            for f in by_seg.get(seg["id"], []))
        if pts:
            parts.append(
                '<polyline points="%s" fill="none" '
                'stroke="%s" stroke-width="3"/>'
                % (pts, _MODE_HEX[seg["mode"]]))
    total = max(st["duration_s"], 1e-9)
    parts.append('<rect x="40" y="310" width="880" '
                 'height="50" fill="#262c42"/>')
    for seg in req["segments"]:
        x = 40 + seg["start_s"] / total * 880
        w = (seg["end_s"] - seg["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="310" width="%.1f" '
            'height="50" fill="%s"/>'
            '<text x="%.1f" y="334" fill="#14141c" '
            'font-size="12">%s %s</text>'
            % (x, w, _MODE_HEX[seg["mode"]], x + 4,
               seg["id"], seg["mode"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">cursorloop %s: %.1fs, '
        'closure %.1fpx, bounces %d, sway %.1fpx, '
        'path %.0fpx, peak %.0fpx/s, captions '
        '%.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["closure_error_px"], st["bounce_count"],
           st["sway_max_px"], st["path_length_px"],
           st["peak_speed_px_s"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "captions": d.get("captions"),
            "closure_cap_px": d.get(
                "closure_cap_px", 32.0)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("cursorloop-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("cursorloop-licence", "error",
            "licence %r is not contract-only "
            "(Recordly is AGPL, record-only; "
            "contract only, host outside)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = cursorloop_compile(
            d.get("title"), d.get("segments"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("cursorloop-invalid-input", "error", str(exc),
            "declare segments the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "frames": st["frames"],
                 "closure_error_px":
                     st["closure_error_px"],
                 "bounce_count": st["bounce_count"],
                 "sway_max_px": st["sway_max_px"],
                 "path_length_px": st["path_length_px"],
                 "peak_speed_px_s":
                     st["peak_speed_px_s"],
                 "sha256": proof["sha256"]}
        if st["no_segments"]:
            add("cursorloop-no-segments", "error",
                "no cursor segments declared",
                "declare the cursor telemetry",
                "tracked")
        if st["duplicate_ids"]:
            add("cursorloop-duplicate-id", "error",
                "duplicate segment id(s) %s"
                % (st["duplicate_ids"],),
                "one id per segment", "tracked")
        if st["outside_segments"]:
            add("cursorloop-segment-outside", "error",
                "segment(s) %s outside the timeline"
                % (st["outside_segments"],),
                "keep segments inside the duration",
                "tracked")
        if st["closure_over"]:
            add("cursorloop-closure-error", "error",
                "loop closure over %.0fpx cap: %s "
                "(max %.1fpx)"
                % (st["closure_cap_px"],
                   st["closure_over"],
                   st["closure_error_px"]),
                "close the loop or raise the cap",
                "seamed")
        if st["caption_coverage"] < 0.5:
            add("cursorloop-caption-coverage", "error",
                "captions cover only %.0f%% of "
                "the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("cursorloop-unlabelled", "warning",
                "unlabelled segment(s) %s"
                % (st["unlabelled"],),
                "label every segment", "tracked")
        if st["seam_jump"]:
            add("cursorloop-seam-jump", "warning",
                "velocity discontinuity at the loop "
                "seam over 600px/s: %s"
                % (st["seam_jump"],),
                "match end/start velocity", "seamed")
        if st["sway_large"]:
            add("cursorloop-sway-large", "warning",
                "sway amplitude over 40px: %s"
                % (st["sway_large"],),
                "calm the sway", "looped")
        if st["fast_cursor"]:
            add("cursorloop-fast-cursor", "warning",
                "peak cursor speed %.0fpx/s over "
                "1500px/s" % st["peak_speed_px_s"],
                "slow the cursor path", "measured")
        if st["fast_captions"]:
            add("cursorloop-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["idle_gap_s"] > 0:
            add("cursorloop-idle-gap", "warning",
                "%.2fs with no cursor segment"
                % st["idle_gap_s"],
                "cover the timeline or accept idle",
                "measured")
        if st["overlaps"]:
            add("cursorloop-overlap", "warning",
                "segment(s) overlapping the previous: %s"
                % (st["overlaps"],),
                "one cursor segment at a time",
                "tracked")
        if st["out_of_order"]:
            add("cursorloop-out-of-order", "warning",
                "%d segment(s) out of start order"
                % st["out_of_order"],
                "sort the segment list", "tracked")
        if st["duplicate_starts"]:
            add("cursorloop-duplicate-start", "warning",
                "%d duplicate segment start(s)"
                % st["duplicate_starts"],
                "one segment per time", "tracked")
        if complete:
            if rendered != proof:
                add("cursorloop-rendered-mismatch",
                    "error",
                    "rendered cursor track differs from "
                    "cursorloop_compile output",
                    "ship cursorloop_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CURSORLOOP_STATUSES:
        add("cursorloop-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("cursorloop-output-failed", "error",
            "cursorloop marked failed",
            "recompile the cursor track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "cursorloop", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'cursorloop',
        ('board', 'licence', 'title', 'segments',
         'duration_s'), _compile_kwargs)


def cursorloop_plan(d):
    """Plan the cursor-loop gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "segments", "duration_s", "fps",
    "captions", "closure_cap_px", "rendered":
    <cursorloop_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors
    AND completeness AND verification."""
    return _gate_plan("cursorloop", _normalise,
                      _evaluate, d)


def cursorloop_check(plan):
    """Validate a :func:`cursorloop_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("cursorloop", "a", _evaluate,
                       cursorloop_coverage, plan)


def cursorloop_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(cursorloop_check,
                        cursorloop_text, plan)


def cursorloop_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("cursorloop", cursorloop_check,
                      plan)


def cursorloop_coverage():
    """The seven cursor-loop guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles declared cursor telemetry into
    a per-frame looped/bounced/swaying track,
    measures closure and seam velocity, and
    compiles chapters/manifest itself; the
    Recordly recorder host (AGPL, record-only,
    contract only) and any MP4 render stay
    outside."""
    return _gate_coverage(CURSORLOOP_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "cursor segments declared"),
        ("looped", "covered",
         "repeat/pingpong/bounce/sway per-frame"),
        ("seamed", "covered",
         "closure error + seam velocity measured"),
        ("measured", "covered",
         "bounces, sway, path, peak speed, idle"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    segments, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "cursorloop needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("segments") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "cursorloop needs rendered, or "
                "title+segments+duration_s")
        bundle["rendered"] = cursorloop_compile(
            bundle["title"], bundle["segments"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = cursorloop_report(
        cursorloop_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة حلقة المؤشر والارتداد والتمايل: "
        "مقاطع قياس مؤشر معلنة بنقاط طريق ووضع "
        "حلقة (تكرار يلتفّ وذهاب وإياب ينعكس "
        "وارتداد بتسهيل عند الطرفين وتمايل "
        "عمودي جيبي يتلاشى عند اللحام) تُجمَّع "
        "إلى مواضع لكل إطار، وخطأ إغلاق الحلقة "
        "وانقطاع سرعة اللحام يُقاسان لكل مقطع "
        "والإغلاق فوق السقف المعلن يحظر، وعدد "
        "الارتدادات وأقصى تمايل وطول المسار "
        "وذروة السرعة وزمن الخمول وتغطية "
        "التعليقات تُقاس، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, segments, "
        "duration_s, fps?, captions?, "
        "closure_cap_px?, rendered? | "
        "title+segments+duration_s, accepted?"),
}
