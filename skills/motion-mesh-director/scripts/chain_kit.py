#!/usr/bin/env python3
"""Chains for curves: N-joint IK, a frame-rate independent follower and a Verlet strand.

* fabrik(points, target)  - reach a target with any number of joints; the root stays put
  and every bone keeps its length (spine, tail, arm with a wrist, long finger).
* critically_damped_follow(current, velocity, target, half_life, dt) - closed-form
  critically damped spring. No overshoot, stable for any dt, and one step of dt gives the
  same answer as two steps of dt/2, so 24 and 48 fps renders match.
* Strand - Verlet rope with pinned points and circle colliders, for hair, a scarf, a
  strap. Pin point 0 to the head each frame and step once per frame (or more).

All three are deterministic: bake their output into the curve files and lock the hashes.

Job (JSON) for the CLI:
  {"fabrik": {"points": [[x,y], ...], "target": [x,y], "tol": 1e-6, "max_iter": 60},
   "strand": {"root": [x,y], "n": 12, "length": 1.0, "direction": [0,1],
              "fps": 24, "substeps": 2, "gravity": [0, 9.81],
              "anchor": [[x,y], ...],                       # pin of point 0 per frame
              "colliders": [{"center": [x,y], "radius": r}],
              "max_length_error": 0.02}}
Run with --example for a working job. Exit code 1 when the target is reachable but missed,
a bone length changed, the strand stretched past the limit or a point sits in a collider.
"""
import argparse
import json
import math
import sys

import numpy as np

# w * half_life, where (1 + x) * exp(-x) = 1/2: the spring closes half the gap in half_life.
_HALF = 1.0
for _ in range(60):
    _HALF = math.log(2 * (1 + _HALF))


def fabrik(points, target, tol=1e-6, max_iter=50):
    """Returns (new_points, iterations). An unreachable target gives a straight chain toward it."""
    p = np.array(points, float)
    target = np.asarray(target, float)
    bones = np.linalg.norm(np.diff(p, axis=0), axis=1)
    root = p[0].copy()

    def place(src, dst, length):          # move dst so it sits `length` away from src
        v = dst - src
        d = np.linalg.norm(v)
        return src + (v / d if d > 1e-12 else np.eye(len(src))[0]) * length

    if np.linalg.norm(target - root) >= bones.sum():
        for i in range(1, len(p)):
            p[i] = place(p[i - 1], target, bones[i - 1])
        return p, 0
    for it in range(1, max_iter + 1):
        p[-1] = target                                      # backward: tip on the target
        for i in range(len(p) - 2, -1, -1):
            p[i] = place(p[i + 1], p[i], bones[i])
        p[0] = root                                         # forward: root back home
        for i in range(1, len(p)):
            p[i] = place(p[i - 1], p[i], bones[i - 1])
        if np.linalg.norm(p[-1] - target) < tol:
            break
    return p, it


def critically_damped_follow(current, velocity, target, half_life, dt):
    """Exact step of x'' = -2w x' - w^2 (x - target). Returns (position, velocity)."""
    x, v, goal = np.asarray(current, float), np.asarray(velocity, float), np.asarray(target, float)
    if half_life <= 0:
        return goal.copy(), np.zeros_like(v)
    w = _HALF / half_life
    gap = x - goal
    k = v + w * gap
    decay = math.exp(-w * dt)
    return goal + (gap + k * dt) * decay, (v - w * k * dt) * decay


class Strand:
    """Verlet rope: n points, equal rest lengths, pins and circle colliders."""

    def __init__(self, root, n=12, length=1.0, direction=(0.0, 1.0), damping=0.02, iterations=24):
        if n < 2:
            raise ValueError("a strand needs at least 2 points")
        d = np.asarray(direction, float)
        self.rest = length / (n - 1)
        self.p = np.asarray(root, float) + np.outer(np.arange(n) * self.rest, d / np.linalg.norm(d))
        self.prev = self.p.copy()
        self.damping, self.iterations = damping, iterations
        self.pins = {0: self.p[0].copy()}
        self.colliders = []

    def pin(self, index, position):
        self.pins[index] = np.asarray(position, float)

    def add_collider(self, center, radius):
        self.colliders.append((np.asarray(center, float), float(radius)))

    def step(self, dt, gravity=(0.0, 9.81), wind=(0.0, 0.0)):
        """Gravity points along +y by default (image coordinates, y down)."""
        acc = np.asarray(gravity, float) + np.asarray(wind, float)
        self.p, self.prev = self.p + (self.p - self.prev) * (1 - self.damping) + acc * dt * dt, self.p
        free = np.ones(len(self.p))
        free[list(self.pins)] = 0
        for _ in range(self.iterations):
            self._pin()
            for i in range(len(self.p) - 1):               # keep each segment at rest length
                share = free[i] + free[i + 1]
                d = self.p[i + 1] - self.p[i]
                dist = np.linalg.norm(d)
                if share == 0 or dist < 1e-12:
                    continue
                fix = d * (dist - self.rest) / dist / share
                self.p[i] += fix * free[i]
                self.p[i + 1] -= fix * free[i + 1]
            for c, r in self.colliders:                    # push points out to the surface
                d = self.p - c
                dist = np.linalg.norm(d, axis=1)
                hit = (dist < r) & (free > 0)
                d[dist < 1e-12] = (0.0, -1.0)
                self.p[hit] = c + d[hit] / np.maximum(dist[hit], 1e-12)[:, None] * r
        self._pin()
        return self.p

    def _pin(self):
        for i, pos in self.pins.items():
            self.p[i] = pos

    def length_error(self):
        """Worst relative change of a segment length."""
        seg = np.linalg.norm(np.diff(self.p, axis=0), axis=1)
        return float(np.max(np.abs(seg - self.rest)) / self.rest)

    def penetration(self):
        """Deepest a free point sits inside any collider (0 = none)."""
        free = [i for i in range(len(self.p)) if i not in self.pins]
        return max([float(np.max(r - np.linalg.norm(self.p[free] - c, axis=1))) for c, r in self.colliders] + [0.0])


def run(job):
    out, errors = {}, []
    if "fabrik" in job:
        f = job["fabrik"]
        src, tol = np.array(f["points"], float), float(f.get("tol", 1e-6))
        p, it = fabrik(src, f["target"], tol, int(f.get("max_iter", 50)))
        bones = np.linalg.norm(np.diff(src, axis=0), axis=1)
        reachable = bool(np.linalg.norm(np.subtract(f["target"], src[0])) < bones.sum())
        miss = float(np.linalg.norm(p[-1] - f["target"]))
        bone_err = float(np.max(np.abs(np.linalg.norm(np.diff(p, axis=0), axis=1) - bones)))
        out["fabrik"] = {"points": np.round(p, 6).tolist(), "iterations": it, "reachable": reachable,
                         "tip_error": round(miss, 9), "bone_error": bone_err}
        if reachable and miss > tol:
            errors.append(f"fabrik missed a reachable target by {miss:.2e}")
        if bone_err > 1e-9:
            errors.append(f"fabrik changed a bone length by {bone_err:.2e}")
    if "strand" in job:
        s = job["strand"]
        rope = Strand(s["root"], int(s.get("n", 12)), float(s.get("length", 1.0)),
                      s.get("direction", (0.0, 1.0)), float(s.get("damping", 0.02)))
        for c in s.get("colliders", []):
            rope.add_collider(c["center"], c["radius"])
        sub, fps = int(s.get("substeps", 2)), float(s.get("fps", 24))
        frames, worst_len, worst_pen = [], 0.0, 0.0
        for anchor in s["anchor"]:
            rope.pin(0, anchor)
            for _ in range(sub):
                rope.step(1 / fps / sub, s.get("gravity", (0.0, 9.81)), s.get("wind", (0.0, 0.0)))
            frames.append(np.round(rope.p, 5).tolist())
            worst_len, worst_pen = max(worst_len, rope.length_error()), max(worst_pen, rope.penetration())
        limit = float(s.get("max_length_error", 0.02))
        out["strand"] = {"frames": len(frames), "max_length_error": round(worst_len, 6), "limit": limit,
                         "max_penetration": round(worst_pen, 9), "last_frame": frames[-1]}
        if "out" in s:
            json.dump(frames, open(s["out"], "w"))
        if worst_len > limit:
            errors.append(f"strand stretched {worst_len:.3f} (limit {limit})")
        if worst_pen > 1e-6:
            errors.append(f"strand point inside a collider by {worst_pen:.2e}")
    if not out:
        raise ValueError("job needs a 'fabrik' or a 'strand' block")
    return {"passed": not errors, **out, "errors": errors}


def example():
    """A 4-bone arm reaching a star, and a braid swinging from a head that moves sideways past a shoulder."""
    return {"fabrik": {"points": [[0, 0], [0.3, 0], [0.6, 0], [0.9, 0], [1.2, 0]], "target": [0.7, -0.6]},
            "strand": {"root": [0, 0], "n": 10, "length": 1.0, "direction": [0, 1], "fps": 24, "substeps": 2,
                       "anchor": [[round(0.25 * math.sin(f / 6), 4), 0] for f in range(48)],
                       "colliders": [{"center": [0.15, 0.55], "radius": 0.18}], "max_length_error": 0.02}}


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
