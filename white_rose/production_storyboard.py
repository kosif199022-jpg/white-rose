"""Compile a Fastify-style storyboard and local asset bindings to exact frame cuts."""
from decimal import Decimal
import re


_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}
_ID = re.compile(r"[A-Za-z0-9_-]{1,48}")


def _ms(value):
    if type(value) not in (int, float):
        raise ValueError("storyboard times must be numeric seconds")
    seconds = Decimal(str(value))
    if not seconds.is_finite() or not 0 <= seconds <= 20:
        raise ValueError("storyboard times must be within 0–20 seconds")
    millis = seconds * 1000
    if millis != millis.to_integral_value():
        raise ValueError("storyboard times need millisecond precision or coarser")
    return int(millis)


def compile_storyboard(plan, bindings, fps, width, height):
    if type(plan.get("version")) is not int or plan["version"] != 1:
        raise ValueError("unsupported storyboard version")
    aspect = plan.get("aspect")
    if not isinstance(aspect, str) or aspect not in _ASPECTS:
        raise ValueError("unsupported storyboard aspect")
    w, h = _ASPECTS[aspect]
    if w * height != h * width:
        raise ValueError("storyboard aspect must match production dimensions")
    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 6:
        raise ValueError("production storyboard needs 1–6 scenes")
    if not isinstance(bindings, dict) or len(bindings) != len(scenes):
        raise ValueError("bind exactly one source for each storyboard scene")
    duration = _ms(plan.get("duration_seconds"))
    shots, cuts, seen = [], [], set()
    last_ms = 0
    for s in scenes:
        scene_id = s.get("id") if isinstance(s, dict) else None
        if not isinstance(scene_id, str) or not _ID.fullmatch(scene_id) or scene_id in seen:
            raise ValueError("storyboard needs unique scene IDs")
        seen.add(scene_id)
        start, end = _ms(s.get("start")), _ms(s.get("end"))
        if start != last_ms or end <= start:
            raise ValueError("storyboard scenes must be contiguous and ordered")
        source = bindings.get(scene_id)
        if not isinstance(source, dict) or set(source) - {"grade","reading_hold_frames"} != {"kind", "source"}:
            raise ValueError("each scene source needs an explicit kind and local file")
        # Snap cumulative boundaries, not individual durations, to avoid accumulated drift.
        a, b = [(ms * fps + 500) // 1000 for ms in (start, end)]
        shots.append({**source, "frames": b - a})
        cuts.append({"scene_id": scene_id, "start_ms": start, "end_ms": end,
                     "start_frame": a, "end_frame_exclusive": b})
        last_ms = end
    if last_ms != duration:
        raise ValueError("storyboard duration must match the end of the last scene")
    return shots, {"timing": "nearest_frame_on_production_fps", "source_duration_ms": duration, "scenes": cuts}
