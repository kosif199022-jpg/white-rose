"""Check declared 2D or 3D contact anchors over exactly sampled frame windows."""
import argparse
import json
from math import dist, hypot
from pathlib import Path

MAX_FRAMES = 10_000
MAX_INPUT = 16 * 1024 * 1024


def point(value, dimensions=2):
    if (not isinstance(value, list) or len(value) != dimensions or
            any(type(x) not in (int, float) or not -1e6 <= x <= 1e6 for x in value)):
        raise ValueError(f"Expected {dimensions} finite coordinates in the declared space")
    return value


def span(ranges, frame):
    if ranges and ranges[-1][1] + 1 == frame:
        ranges[-1][1] = frame
    else:
        ranges.append([frame, frame])


def audit(job):
    if not isinstance(job, dict):
        raise ValueError("Expected a contact audit object")
    space = job.get("space", "image")
    if space not in ("world", "image"):
        raise ValueError("Unknown contact coordinate space")
    world = space == "world"
    dimensions = 3 if world else 2
    first = job.get("first_frame", 0)
    if type(first) is not int or not 0 <= first <= 10_000_000:
        raise ValueError("Invalid first frame")
    tracks = job.get("tracks")
    if not isinstance(tracks, dict) or not 2 <= len(tracks) <= 32:
        raise ValueError("Declare 2–32 named tracks")
    count = None
    for name, samples in tracks.items():
        if (not isinstance(name, str) or not name.strip() or len(name) > 80 or
                not isinstance(samples, list) or not 1 <= len(samples) <= MAX_FRAMES):
            raise ValueError("Invalid track name or length")
        if count is None:
            count = len(samples)
        if len(samples) != count:
            raise ValueError("Track samples must cover the same frame window")
        for p in samples:
            if p is not None:
                point(p, dimensions)
    checks = job.get("checks")
    if not isinstance(checks, list) or not 1 <= len(checks) <= 128:
        raise ValueError("Declare 1–128 contact checks")
    reports, seen = [], set()
    for spec in checks:
        if not isinstance(spec, dict):
            raise ValueError("Invalid contact check")
        key, anchor, follower = (spec.get(k) for k in ("id", "anchor", "follower"))
        if (not isinstance(key, str) or not key.strip() or len(key) > 80 or key in seen or
                not isinstance(anchor, str) or not isinstance(follower, str) or
                anchor == follower or anchor not in tracks or follower not in tracks):
            raise ValueError("Use a unique check ID and two distinct tracks")
        direction = None
        if "direction" in spec:
            if world:
                raise ValueError("A third marker is supported only in 2D image space")
            name = spec["direction"]
            if (not isinstance(name, str) or name in (anchor, follower)
                    or name not in tracks):
                raise ValueError("Direction must name a third, distinct track")
            direction = tracks[name]
        seen.add(key)
        start, end = spec.get("start"), spec.get("end")
        if type(start) is not int or type(end) is not int or not first <= start < end <= first+count:
            raise ValueError("Contact end is exclusive and window must fit the sampled range")
        offset = point(spec.get("offset", [0] * dimensions), dimensions)
        tol = spec.get("tolerance")
        if type(tol) not in (int, float) or not 0 <= tol <= 1e6:
            raise ValueError("Explicit nonnegative tolerance required")
        missing, slips = [], []
        maximum, worst, checked = None, None, 0
        for f in range(start, end):
            a, b = tracks[anchor][f-first], tracks[follower][f-first]
            if a is None or b is None:
                span(missing, f)
                continue
            expected_offset = offset
            if direction is not None:
                marker = direction[f-first]
                if marker is None:
                    span(missing, f)
                    continue
                ux, uy = marker[0]-a[0], marker[1]-a[1]
                length = hypot(ux, uy)
                if length < 1:
                    span(missing, f)
                    continue
                ux, uy = ux/length, uy/length
                ox, oy = offset
                expected_offset = (ox*ux - oy*uy, ox*uy + oy*ux)
            checked += 1
            distance = dist([y - x for x, y in zip(a, b)], expected_offset)
            if maximum is None or distance > maximum:
                maximum, worst = distance, f
            if distance > tol:
                span(slips, f)
        reports.append({"id": key, "checked_frames": checked,
                        "expected_frames": end-start, "max_error": maximum,
                        "worst_frame": worst, "slip_ranges": slips, "missing_ranges": missing,
                        "offset_space": "anchor_local" if direction is not None else space,
                        "passed": not missing and not slips})
    return {"passed": all(r["passed"] for r in reports), "units": "blender_units" if world else "pixels",
            "method": "declared_relative_3d_contact" if world else "declared_relative_2d_contact", "checks": reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    args = parser.parse_args()
    if not args.job.is_file() or args.job.stat().st_size > MAX_INPUT:
        parser.error("Choose a local JSON file no larger than 16 MiB")
    try:
        report = audit(json.loads(args.job.read_bytes()))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
