"""Audit per-frame clearance of explicitly declared 3D sphere proxies."""

import argparse
import json
import math
from pathlib import Path

MAX_FRAMES = 10_000
MAX_SPHERES = 64
MAX_CHECKS = 128
MAX_JSON = 64 * 1024 * 1024
EPS = 1e-9


def _bounded(value, what, *, lower=-1e6):
    if type(value) not in (int, float) or not lower <= value <= 1e6:
        raise ValueError(f"{what} must be finite and within [{lower}, 1000000]")
    return float(value)


def _span(ranges, frame, step=1):
    if ranges and ranges[-1][1] == frame - step:
        ranges[-1][1] = frame
    else:
        ranges.append([frame, frame])


def audit(job):
    """Return sampled frame ranges requiring review, not a mesh intersection verdict."""
    if not isinstance(job, dict):
        raise ValueError("expected a clearance job object")
    fps, first, count = (job.get(k) for k in ("fps", "first_frame", "frame_count"))
    if not (type(fps) is int and 1 <= fps <= 240 and type(first) is int
            and 0 <= first <= 10_000_000 and type(count) is int and 1 <= count <= MAX_FRAMES):
        raise ValueError("invalid fps, first_frame, or frame_count")
    steps = job.get("steps_per_frame", 1)
    if type(steps) is not int or steps not in (1, 2, 4, 8):
        raise ValueError("steps_per_frame must be 1, 2, 4 or 8")
    sample_count = (count - 1) * steps + 1
    if sample_count > MAX_FRAMES:
        raise ValueError("too many clearance samples")
    raw = job.get("spheres")
    if not isinstance(raw, dict) or not 2 <= len(raw) <= MAX_SPHERES:
        raise ValueError("expected 2–64 declared sphere proxies")
    radii = {}
    for name, value in raw.items():
        if not isinstance(name, str) or not name.strip() or len(name) > 96:
            raise ValueError("invalid sphere name")
        radii[name] = _bounded(value, "sphere radius", lower=0)
        if radii[name] <= 0:
            raise ValueError("sphere radii must be positive")
    pairs = job.get("checks")
    if not isinstance(pairs, list) or not 1 <= len(pairs) <= MAX_CHECKS:
        raise ValueError("expected 1–128 clearance checks")
    reports = []
    seen = set()
    for check in pairs:
        if not isinstance(check, dict):
            raise ValueError("invalid check")
        key, a, b = (check.get(k) for k in ("id", "a", "b"))
        if not isinstance(key, str) or not key.strip() or key in seen or len(key) > 96:
            raise ValueError("missing or duplicate check ID")
        if not isinstance(a, str) or not isinstance(b, str) or a == b or a not in radii or b not in radii:
            raise ValueError("each check must name two different declared spheres")
        seen.add(key)
        reports.append({
            "id": key, "a": a, "b": b, "required_gap": _bounded(check.get("min_gap", 0), "min_gap", lower=0),
            "worst_frame": None, "min_measured_gap": None,
            "failed_ranges": [], "overlap_ranges": [],
        })
    frames = job.get("frames")
    if not isinstance(frames, list) or len(frames) != sample_count:
        raise ValueError("frames must match sample count; no missing samples allowed")
    ids = set(radii)
    for i, row in enumerate(frames):
        frame, substep = first + i // steps, i % steps
        if not isinstance(row, dict) or type(row.get("frame")) is not int or row["frame"] != frame:
            raise ValueError("frame samples must be contiguous and ordered")
        actual_substep = row.get("substep", 0 if steps == 1 else None)
        if type(actual_substep) is not int or actual_substep != substep:
            raise ValueError("subframe samples must be contiguous and ordered")
        expected = frame if substep == 0 else frame + substep / steps
        positions = row.get("positions")
        if not isinstance(positions, dict) or set(positions) != ids:
            raise ValueError("positions must include every declared sphere, once per frame")
        pts = {}
        for name, pos in positions.items():
            if not isinstance(pos, list) or len(pos) != 3:
                raise ValueError("positions must be xyz triples")
            pts[name] = [_bounded(x, "position") for x in pos]
        for r in reports:
            a, b = r["a"], r["b"]
            gap = math.dist(pts[a], pts[b]) - (radii[a] + radii[b])
            if r["min_measured_gap"] is None or gap < r["min_measured_gap"] - EPS:
                r["min_measured_gap"] = gap
                r["worst_frame"] = expected
            if gap < r["required_gap"] - EPS:
                _span(r["failed_ranges"], expected, 1 / steps)
            if gap < -EPS:
                _span(r["overlap_ranges"], expected, 1 / steps)
    return {
        "method": "sampled_world_spheres", "fps": fps, "first_frame": first,
        "last_frame": first + count - 1, "frames_checked": count,
        **({"steps_per_frame": steps, "samples_checked": sample_count} if steps > 1 else {}),
        "passed": not any(r["failed_ranges"] for r in reports), "checks": reports,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as source:
            raw = source.read(MAX_JSON + 1)
        if len(raw) > MAX_JSON:
            raise ValueError("clearance JSON exceeds 64 MiB")
        report = audit(json.loads(raw))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
