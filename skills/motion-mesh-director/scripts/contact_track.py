#!/usr/bin/env python3
"""Contact slip audit: does a follower marker stay where it should relative to an anchor?

Use it for a hand on a prop, a prop in a palm, a foot on a moving platform. Every track
is a per-frame list of [x, y] pixels, or null where the marker could not be read.

Job (JSON):
  {"first_frame": 0,
   "tracks": {"palm": [[x,y]|null, ...], "star": [...], "wrist": [...]},
   "checks": [{"id": "star_in_palm", "anchor": "palm", "follower": "star",
               "start": 0, "end": 24,          # end is exclusive
               "offset": [0.5, -0.25], "tolerance": 1.5,
               "direction": "wrist"}]}         # optional third marker

Without `direction`, `offset` is in pixels on the image axes. With `direction`, the
offset lives in the anchor's own frame: x runs along the anchor->direction vector and
one unit equals that vector's length, y is perpendicular (x turned +90 degrees). So the
expected point rotates and scales with the hand. `tolerance` is always in pixels.

A frame with a missing marker is never counted as good: missing evidence fails the check.
Run with --example to print a working job. Exit code 1 when any check fails.
"""
import argparse
import json
import math
import sys


def _runs(frames):
    """[3, 4, 5, 9] -> [[3, 5], [9, 9]] (inclusive ranges)."""
    out = []
    for f in frames:
        if out and out[-1][1] == f - 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def _point(p):
    return (isinstance(p, (list, tuple)) and len(p) == 2
            and all(isinstance(c, (int, float)) and math.isfinite(c) for c in p))


def audit(job):
    tracks, first = job["tracks"], int(job.get("first_frame", 0))
    lengths = {len(t) for t in tracks.values()}
    if len(lengths) != 1:
        raise ValueError("all tracks must cover the same frames")
    count = lengths.pop()
    for name, track in tracks.items():
        if any(p is not None and not _point(p) for p in track):
            raise ValueError(f"track {name!r}: each sample must be [x, y] or null")
    reports = []
    for c in job["checks"]:
        names = [c["anchor"], c["follower"]] + ([c["direction"]] if c.get("direction") else [])
        if len(set(names)) != len(names) or any(n not in tracks for n in names):
            raise ValueError(f"check {c.get('id')!r}: needs distinct, declared tracks")
        start, end, tol = int(c["start"]), int(c["end"]), float(c["tolerance"])
        if not first <= start < end <= first + count or tol < 0:
            raise ValueError(f"check {c['id']!r}: window must fit the tracks, tolerance >= 0")
        ox, oy = c.get("offset", [0, 0])
        missing, slips, worst, worst_frame, checked = [], [], None, None, 0
        for f in range(start, end):
            pts = [tracks[n][f - first] for n in names]
            if any(p is None for p in pts):
                missing.append(f)
                continue
            a, b = pts[0], pts[1]
            ex, ey = ox, oy
            if len(pts) == 3:
                ux, uy = pts[2][0] - a[0], pts[2][1] - a[1]
                if math.hypot(ux, uy) < 1e-9:      # no direction, no frame
                    missing.append(f)
                    continue
                ex, ey = ox * ux - oy * uy, ox * uy + oy * ux
            err = math.hypot(b[0] - a[0] - ex, b[1] - a[1] - ey)
            checked += 1
            if worst is None or err > worst:
                worst, worst_frame = err, f
            if err > tol:
                slips.append(f)
        reports.append({
            "id": c["id"], "checked_frames": checked, "expected_frames": end - start,
            "max_error": None if worst is None else round(worst, 4), "worst_frame": worst_frame,
            "tolerance": tol, "slip_ranges": _runs(slips), "missing_ranges": _runs(missing),
            "offset_space": "anchor_frame" if len(names) == 3 else "image_pixels",
            "passed": not slips and not missing})
    return {"passed": all(r["passed"] for r in reports), "units": "pixels",
            "method": "declared 2D marker tracks, one view", "checks": reports}


def example():
    """A star resting in a palm that swings 40 degrees and grows 20 %; it slips from frame 18."""
    palm, wrist, star = [], [], []
    for f in range(24):
        ang, size = math.radians(40 * f / 23), 80 * (1 + 0.2 * f / 23)
        p = [400 + 3 * f, 300 - 2 * f]
        u = [size * math.cos(ang), size * math.sin(ang)]
        slip = 0.6 * max(0, f - 17)
        palm.append(p)
        wrist.append([p[0] + u[0], p[1] + u[1]])
        star.append([round(p[0] + 0.5 * u[0] + 0.25 * u[1] + slip, 3),
                     round(p[1] + 0.5 * u[1] - 0.25 * u[0], 3)])
    return {"first_frame": 0, "tracks": {"palm": palm, "wrist": wrist, "star": star},
            "checks": [{"id": "star_in_palm_hold", "anchor": "palm", "follower": "star",
                        "direction": "wrist", "start": 0, "end": 18,
                        "offset": [0.5, -0.25], "tolerance": 1.5}]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--example", action="store_true", help="print a working job and exit")
    a = ap.parse_args(argv)
    if a.example or not a.job:
        print(json.dumps(example()))
        return 0
    try:
        report = audit(json.load(open(a.job)))
    except (KeyError, TypeError, ValueError) as e:
        print(f"bad job: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
