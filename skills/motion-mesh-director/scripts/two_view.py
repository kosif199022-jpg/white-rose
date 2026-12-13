#!/usr/bin/env python3
"""Second-angle gate: do two readings of the same motion agree, bone by bone?

A pose that looks right from the front can be wrong in depth. Read each bone's angle per
frame from a front view and from a side view (or from the rig and from a tracked render),
then compare:

  warn  when a bone differs by more than 5 degrees on any frame,
  fail  when a bone differs by more than 10 degrees on any frame,
  fail  when the RMS difference over all bones and frames is above 3 degrees.

Angles are compared on the circle, so 359 and 1 differ by 2 degrees.

Job (JSON):
  {"front": {"bones": {"forearm": [deg, ...], "hand": [...]}},
   "side":  {"bones": {"forearm": [deg, ...], "hand": [...]}}}
or joint tracks, which are turned into angles first:
  {"front_tracks": {"elbow": [[x,y], ...], "wrist": [...]},
   "side_tracks":  {"elbow": [[z,y], ...], "wrist": [...]},
   "bones": {"forearm": ["elbow", "wrist"]}}

Track mode assumes two orthographic views at right angles with the same scale and the
same vertical axis: front gives (x, y), side gives (z, y). Each view's own vertical
reading is combined with the shared horizontal length to give an elevation angle, so the
two angles differ exactly when the views cannot belong to one 3D bone. It does not
correct perspective. Run with --example for a working job. Exit code 1 on failure.
"""
import argparse
import json
import math
import sys

WARN_DEG, FAIL_DEG, RMS_MAX_DEG = 5.0, 10.0, 3.0


def angle_diff(a, b):
    """Smallest absolute difference between two angles in degrees (0..180)."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def bone_angles(tracks, bones):
    """In-plane angle (degrees, atan2(dy, dx)) of each bone per frame from 2D joint tracks."""
    out = {}
    for name, (a, b) in bones.items():
        out[name] = [math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
                     for p, q in zip(tracks[a], tracks[b])]
    return out


def angles_from_views(front_tracks, side_tracks, bones):
    """Elevation of each bone as each view reads it (see module docstring for the assumptions)."""
    views = {"front": {"bones": {}}, "side": {"bones": {}}}
    for name, (a, b) in bones.items():
        f, s = [], []
        for fa, fb, sa, sb in zip(front_tracks[a], front_tracks[b], side_tracks[a], side_tracks[b]):
            horizontal = math.hypot(fb[0] - fa[0], sb[0] - sa[0])
            f.append(math.degrees(math.atan2(fb[1] - fa[1], horizontal)))
            s.append(math.degrees(math.atan2(sb[1] - sa[1], horizontal)))
        views["front"]["bones"][name], views["side"]["bones"][name] = f, s
    return views


def gate(job):
    if "front_tracks" in job:
        job = angles_from_views(job["front_tracks"], job["side_tracks"], job["bones"])
    front, side = job["front"]["bones"], job["side"]["bones"]
    errors, warnings, bones, squares = [], [], [], []
    for name in sorted(set(front) ^ set(side)):
        errors.append(f"bone {name!r} was read in one view only")
    if not set(front) & set(side):
        errors.append("no bone was read in both views")
    for name in sorted(set(front) & set(side)):
        a, b = front[name], side[name]
        if not a or len(a) != len(b):
            errors.append(f"bone {name!r}: {len(a)} front frames vs {len(b)} side frames")
            continue
        diffs = [angle_diff(x, y) for x, y in zip(a, b)]
        worst = max(diffs)
        frame = diffs.index(worst)
        squares += [d * d for d in diffs]
        status = "fail" if worst > FAIL_DEG else "warn" if worst > WARN_DEG else "ok"
        bones.append({"bone": name, "max_deg": round(worst, 3), "worst_frame": frame, "status": status})
        if status == "fail":
            errors.append(f"bone {name!r} differs {worst:.1f} deg at frame {frame} (limit {FAIL_DEG})")
        elif status == "warn":
            warnings.append(f"bone {name!r} differs {worst:.1f} deg at frame {frame} (warn {WARN_DEG})")
    rms = math.sqrt(sum(squares) / len(squares)) if squares else None
    if rms is not None and rms > RMS_MAX_DEG:
        errors.append(f"RMS difference {rms:.2f} deg is above {RMS_MAX_DEG}")
    worst = max(bones, key=lambda r: r["max_deg"], default=None)
    return {"passed": not errors, "rms_deg": None if rms is None else round(rms, 3),
            "worst_bone": worst and worst["bone"], "worst_deg": worst and worst["max_deg"],
            "limits": {"warn_deg": WARN_DEG, "fail_deg": FAIL_DEG, "rms_max_deg": RMS_MAX_DEG},
            "bones": bones, "warnings": warnings, "errors": errors,
            "visual_review_required": True}


def example():
    """An arm reaching forward; the side view reads the wrist a little differently."""
    n = 12
    forearm = [20 + 3 * i for i in range(n)]
    return {"front": {"bones": {"forearm": forearm, "hand": [178 + i for i in range(n)]}},
            "side": {"bones": {"forearm": [a + 1.5 * math.sin(i) for i, a in enumerate(forearm)],
                               "hand": [-182 + i + 2.0 for i in range(n)]}}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--example", action="store_true", help="print a working job and exit")
    a = ap.parse_args(argv)
    if a.example or not a.job:
        print(json.dumps(example()))
        return 0
    try:
        report = gate(json.load(open(a.job)))
    except (KeyError, TypeError, ValueError, IndexError) as e:
        print(f"bad job: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
