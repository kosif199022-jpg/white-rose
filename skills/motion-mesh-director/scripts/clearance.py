#!/usr/bin/env python3
"""Clearance checks: do two things pass through each other?

(a) spheres(job): cheap 3D proxies. Put a sphere on the hand, the prop, the head; give
    each a world position per frame. For every declared pair the gate reports the smallest
    gap (centre distance minus both radii), the frame where it happens, the frames where
    the gap is below `min_gap` and the frames where the spheres overlap. `substeps` adds
    linearly interpolated samples between frames, so a fast pass-through between two
    frames is still caught. Spheres are proxies: a pass is not proof that meshes miss.

(b) silhouettes(a, b): two alpha-mask sequences of the same canvas (lists of 2D arrays,
    or folders of PNG frames read in name order). Reports overlap pixels per frame and
    frames inside `require_visible` ranges where one of the masks is empty.

Job (JSON):
  {"spheres": {"first_frame": 0, "substeps": 4,
               "radii": {"hand": 0.09, "star": 0.05},
               "positions": {"hand": [[x,y,z], ...], "star": [[x,y,z], ...]},
               "checks": [{"id": "hand_star", "a": "hand", "b": "star", "min_gap": 0.0}]},
   "silhouettes": {"a": "masks/hand", "b": "masks/star", "threshold": 128,
                   "allowed_overlap": 0, "require_visible": [[0, 23]]}}
Either block may be left out. Run with --example for a working job. Exit code 1 on failure.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

EPS = 1e-9


def _runs(values, step):
    out = []
    for v in values:
        if out and abs(v - out[-1][1] - step) < 1e-9:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def spheres(job):
    radii, first = job["radii"], int(job.get("first_frame", 0))
    sub = int(job.get("substeps", 1))
    if sub < 1:
        raise ValueError("substeps must be >= 1")
    pos = {k: np.asarray(v, float) for k, v in job["positions"].items()}
    counts = {len(p) for p in pos.values()}
    if len(counts) != 1 or any(p.ndim != 2 or p.shape[1] != 3 for p in pos.values()):
        raise ValueError("every sphere needs one [x, y, z] per frame, same frame count")
    if set(pos) != set(radii) or any(r <= 0 for r in radii.values()):
        raise ValueError("radii and positions must name the same spheres, radii > 0")
    if not all(np.isfinite(p).all() for p in pos.values()):
        raise ValueError("positions must be finite")
    n = counts.pop()
    t = np.linspace(0, n - 1, (n - 1) * sub + 1)              # sample times in frames
    i0 = np.minimum(t.astype(int), max(n - 2, 0))
    frac = (t - i0)[:, None]
    fine = {k: p[i0] * (1 - frac) + p[np.minimum(i0 + 1, n - 1)] * frac for k, p in pos.items()}
    reports = []
    for c in job["checks"]:
        a, b, need = c["a"], c["b"], float(c.get("min_gap", 0.0))
        if a == b or a not in radii or b not in radii:
            raise ValueError(f"check {c.get('id')!r} must name two different declared spheres")
        gap = np.linalg.norm(fine[a] - fine[b], axis=1) - radii[a] - radii[b]
        k = int(gap.argmin())
        frames = first + t
        reports.append({
            "id": c["id"], "a": a, "b": b, "required_gap": need,
            "min_gap": round(float(gap[k]), 6), "worst_frame": round(float(frames[k]), 4),
            "failed_ranges": _runs([round(float(f), 4) for f in frames[gap < need - EPS]], 1 / sub),
            "overlap_ranges": _runs([round(float(f), 4) for f in frames[gap < -EPS]], 1 / sub)})
    return {"passed": not any(r["failed_ranges"] for r in reports), "frames": n, "samples": len(t),
            "method": "sampled world-space sphere proxies", "checks": reports}


def _masks(source, threshold):
    if isinstance(source, (str, Path)):
        import cv2
        files = sorted(Path(source).glob("*.png"))
        if not files:
            raise ValueError(f"no PNG frames in {source}")
        for f in files:
            img = cv2.imread(str(f), cv2.IMREAD_UNCHANGED)
            if img is None:
                raise ValueError(f"cannot read {f}")
            alpha = img[..., 3] if img.ndim == 3 and img.shape[2] == 4 else img.reshape(*img.shape[:2], -1)[..., 0]
            yield alpha >= threshold
    else:
        for m in source:
            m = np.asarray(m)
            yield m if m.dtype == bool else m >= threshold


def silhouettes(a, b, threshold=128, allowed_overlap=0, require_visible=(), first_frame=0):
    A, B = list(_masks(a, threshold)), list(_masks(b, threshold))
    if not A or len(A) != len(B):
        raise ValueError("both sequences need the same, non-zero number of frames")
    if any(m.shape != A[0].shape for m in A + B):
        raise ValueError("all masks must share one canvas size")
    per_frame, overlap, missing = [], [], []
    need = {f for lo, hi in require_visible for f in range(lo, hi + 1)}
    if need and not need <= set(range(first_frame, first_frame + len(A))):
        raise ValueError("require_visible must lie inside the sequence")
    for i, (m, n) in enumerate(zip(A, B)):
        f = first_frame + i
        count = int(np.count_nonzero(m & n))
        per_frame.append(count)
        if count > allowed_overlap:
            overlap.append(f)
        if f in need and not (m.any() and n.any()):
            missing.append(f)
    worst = int(np.argmax(per_frame))
    return {"passed": not overlap and not missing, "frames": len(A),
            "overlap_pixels": per_frame, "max_overlap_pixels": per_frame[worst],
            "worst_frame": first_frame + worst, "allowed_overlap": allowed_overlap,
            "overlap_ranges": _runs(overlap, 1), "missing_visibility_ranges": _runs(missing, 1),
            "method": "screen-space alpha mask overlap"}


def run(job):
    out = {}
    if "spheres" in job:
        out["spheres"] = spheres(job["spheres"])
    if "silhouettes" in job:
        s = dict(job["silhouettes"])
        out["silhouettes"] = silhouettes(s.pop("a"), s.pop("b"), **s)
    if not out:
        raise ValueError("job needs a 'spheres' or a 'silhouettes' block")
    out["passed"] = all(v["passed"] for v in out.values())
    return out


def example():
    """A star (r 0.05) drops into a cupped hand (r 0.09) and stops just above it."""
    n = 12
    star = [[0.0, round(max(0.16, 1.0 - 0.09 * f), 4), 0.0] for f in range(n)]
    return {"spheres": {"first_frame": 0, "substeps": 4, "radii": {"hand": 0.09, "star": 0.05},
                        "positions": {"hand": [[0.0, 0.0, 0.0]] * n, "star": star},
                        "checks": [{"id": "hand_star", "a": "hand", "b": "star", "min_gap": 0.01}]}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--example", action="store_true", help="print a working job and exit")
    a = ap.parse_args(argv)
    if a.example or not a.job:
        print(json.dumps(example()))
        return 0
    try:
        report = run(json.load(open(a.job)))
    except (KeyError, TypeError, ValueError) as e:
        print(f"bad job: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
