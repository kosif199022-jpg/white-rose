"""Render local transparent artwork on a compiled cartoon timing chart."""

import argparse
import json
import math
from pathlib import Path

from .toontime import _toontime_state, toontime_compile
from .xsheet_render import _composites, _load_assets, _write_png_sequence

MAX_ACTIONS = 64
MAX_STOPS = 512


def _timing(job):
    if not isinstance(job, dict):
        raise ValueError("expected a cartoon timing job")
    fps, duration = job.get("fps", 24), job.get("duration_s")
    if not (type(fps) is int and 1 <= fps <= 120 and type(duration) in (int, float)
            and 0 < duration <= 720 and 1 <= round(duration * fps) <= 720):
        raise ValueError("expected an integer rate and 1–720 frames")
    actions = job.get("actions")
    if not isinstance(actions, list) or not 1 <= len(actions) <= MAX_ACTIONS:
        raise ValueError("expected 1–64 actions")
    for a in actions:
        if not isinstance(a, dict):
            raise ValueError("expected an action object")
        start, end = a.get("start_frame"), a.get("end_frame")
        if not (type(start) is type(end) is int and 0 <= start < end <= round(duration * fps)):
            raise ValueError("action frame interval outside the timing chart")
        if a.get("squash", 0) != 0 or a.get("smear"):
            raise ValueError("this renderer supports placement only, not squash or smears")
        if type(a.get("moving_hold", False)) is not bool:
            raise ValueError("moving_hold must be true or false")
        if not all(isinstance(a.get(k), str) and a[k].strip() == a[k] and a[k]
                   for k in ("id", "actor")):
            raise ValueError("action and actor IDs must be non-empty text with no outer whitespace")
        for key in ("from_xy", "to_xy"):
            xy = a.get(key, [0, 0])
            if not (isinstance(xy, list) and len(xy) == 2 and
                    all(type(v) in (int, float) and abs(v) <= 16384 for v in xy)):
                raise ValueError(f"invalid {key} placement")
        arc = a.get("arc", 0)
        if type(arc) not in (int, float) or not 0 <= arc <= 16384:
            raise ValueError("invalid arc")
        exp = a.get("exposure", 2)
        if type(exp) not in (str, int):
            raise ValueError("invalid exposure")
        phases = a.get("phases")
        if not isinstance(phases, dict) or any(type(n) is not int for n in phases.values()):
            raise ValueError("action phases must use integer frames")
    plan = toontime_compile(job.get("title"), actions, duration, fps=fps,
                            probes=job.get("probes"), captions=job.get("captions"))
    if not plan["stats"]["ship_ready"]:
        raise ValueError("invalid timing: check actions, phase totals, overlaps and probes")
    if plan["stats"]["drawings"] > MAX_STOPS:
        raise ValueError("too many exposed poses; use a shorter shot")
    if any(not math.isfinite(s[k]) for a in plan["actions"] for s in a["spacing"] for k in ("x", "y")):
        raise ValueError("invalid computed placement")
    return plan


def _placement_windows(action):
    if action["moving_hold"]:
        # Keep the original artwork, but evaluate its position at each frame.
        for i in range(action["start_frame"], action["end_frame"]):
            pose = _toontime_state([action], i)["active"][0]
            yield i, i + 1, (pose["x"], pose["y"])
    else:
        slots = action["spacing"]
        for i, point in enumerate(slots):
            end = slots[i + 1]["frame"] if i + 1 < len(slots) else action["end_frame"]
            yield point["frame"], end, (point["x"], point["y"])


def export_toon_timing(job, output, *, asset_root):
    """Export a chart as a transparent PNG sequence."""
    output = Path(output)
    if output.suffix.lower() != ".zip" or output.exists():
        raise ValueError("pick a new .zip output")
    plan = _timing(job)
    fps = plan["fps"]
    sprites = job.get("sprites")
    if not isinstance(sprites, dict):
        raise ValueError("sprites must map actor IDs to prepared local PNGs")
    actors = list(dict.fromkeys(a["actor"] for a in plan["actions"]))
    if set(sprites) != set(actors) or not 1 <= len(actors) <= 16:
        raise ValueError("supply a sprite for every active actor (maximum 16)")
    assets = {actor: {"sprite": sprites[actor]} for actor in actors}
    frames = [{"layers": {}, "pegbar": {}} for _ in range(plan["total_frames"])]
    for a in plan["actions"]:
        actor = a["actor"]
        for start, end, xy in _placement_windows(a):
            for frame in frames[start:end]:
                frame["layers"][actor] = "sprite"
                frame["pegbar"][actor] = xy
    exposure = {"layers": [{"id": actor} for actor in actors], "frames": frames}
    drawings, size = _load_assets(assets, exposure, Path(asset_root).resolve())
    report = {
        "frames": len(frames), "fps": fps, "duration_s": len(frames) / fps,
        "canvas": list(size), "codec": "png", "alpha": True, "toontime_sha256": plan["sha256"],
    }
    _write_png_sequence(output, _composites(exposure, drawings, size), report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as source:
            data = source.read(524_289)
        if len(data) > 524_288:
            raise ValueError("job JSON exceeds 512 KiB")
        print(json.dumps(export_toon_timing(json.loads(data), args.output,
                                           asset_root=args.job.resolve().parent)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
