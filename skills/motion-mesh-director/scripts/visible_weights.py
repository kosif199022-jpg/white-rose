#!/usr/bin/env python3
"""Visibility-aware skin weights for a 2D mesh inside a mask (alpha silhouette).

Plain distance weights let a finger be pulled by the bone of the finger next to it,
because that bone is close in pixels even though there is a gap between the fingers.
Here a bone only counts for a vertex when the straight line from the vertex to the
nearest point of the bone stays inside the mask. A line that crosses the gap leaves the
mask, so the neighbouring finger's bone gets weight 0.

Steps: 1/(d + eps)^2 distance weights -> zero the bones a vertex cannot see -> a vertex
that sees no bone keeps its nearest one -> a few Laplacian smoothing passes over mesh
edges (hidden bones stay at 0) -> rows are non-negative and sum to 1.

    V, T = grid_mesh(mask, step=6)
    W = visible_weights(V, T, bones, mask)
    Q = skin(V, W, pose_transforms(bones, {"index": 0.4}))
    stretch = rigidity(V, T, Q)          # 0 = rigid; use it as an anti-stretch gate

Job (JSON) for the CLI:
  {"mask": {"size": [w, h], "rects": [[x0, y0, x1, y1], ...]},   # or "mask_png": "hand.png"
   "step": 5, "passes": 3,
   "bones": [{"name": "palm", "head": [x, y], "tail": [x, y]},
             {"name": "index", "parent": "palm", "head": [...], "tail": [...]}],
   "pose": {"index": 0.35},                                      # radians about the head
   "max_rigidity": 0.08,
   "forbid": [{"region": [x0, y0, x1, y1], "bone": "middle", "max_weight": 0.01}]}
Run with --example for a working job. Exit code 1 when a gate fails.

This is still a 2D texture-mesh rig. It stops cross-finger pulling; it is not a 3D hand.
"""
import argparse
import json
import math
import sys

import numpy as np


def grid_mesh(mask, step):
    """Vertices (n, 2) as x, y and triangles (m, 3) for grid cells whose 4 corners are inside the mask."""
    mask = np.asarray(mask, bool)
    h, w = mask.shape
    xs, ys = np.arange(0, w, step), np.arange(0, h, step)
    inside = mask[np.ix_(ys, xs)]
    cell = inside[:-1, :-1] & inside[:-1, 1:] & inside[1:, :-1] & inside[1:, 1:]
    index = -np.ones(inside.shape, int)
    used = np.zeros(inside.shape, bool)
    for dy in (0, 1):
        for dx in (0, 1):
            used[dy:dy + cell.shape[0], dx:dx + cell.shape[1]] |= cell
    index[used] = np.arange(used.sum())
    gy, gx = np.nonzero(used)
    V = np.column_stack([xs[gx], ys[gy]]).astype(float)
    cy, cx = np.nonzero(cell)
    a, b, c, d = index[cy, cx], index[cy, cx + 1], index[cy + 1, cx], index[cy + 1, cx + 1]
    T = np.concatenate([np.column_stack([a, b, d]), np.column_stack([a, d, c])])
    return V, T


def _nearest_on_bone(V, head, tail):
    head, tail = np.asarray(head, float), np.asarray(tail, float)
    d = tail - head
    t = np.clip((V - head) @ d / max(float(d @ d), 1e-12), 0, 1)
    return head + t[:, None] * d


def _sees(V, P, mask):
    """True where the straight segment V[i] -> P[i] stays inside the mask (sampled every ~0.5 px)."""
    h, w = mask.shape
    n = int(np.ceil(np.linalg.norm(P - V, axis=1).max() * 2)) + 2
    ok = np.ones(len(V), bool)
    for s in np.linspace(0, 1, n):
        q = np.rint(V + s * (P - V)).astype(int)
        inb = (q[:, 0] >= 0) & (q[:, 0] < w) & (q[:, 1] >= 0) & (q[:, 1] < h)
        ok &= inb & mask[np.clip(q[:, 1], 0, h - 1), np.clip(q[:, 0], 0, w - 1)]
    return ok


def distance_weights(V, bones, eps=1.0):
    """Plain inverse-square distance weights (the thing that bleeds across gaps)."""
    V = np.asarray(V, float)
    D = np.stack([np.linalg.norm(V - _nearest_on_bone(V, b["head"], b["tail"]), axis=1) for b in bones], 1)
    W = 1.0 / (D + eps) ** 2
    return W / W.sum(1, keepdims=True)


def visible_weights(V, T, bones, mask, eps=1.0, passes=3, lam=0.5):
    V, mask = np.asarray(V, float), np.asarray(mask, bool)
    near = [_nearest_on_bone(V, b["head"], b["tail"]) for b in bones]
    D = np.stack([np.linalg.norm(V - p, axis=1) for p in near], 1)
    allowed = np.stack([_sees(V, p, mask) for p in near], 1)
    blind = ~allowed.any(1)                          # sees nothing: keep the nearest bone
    allowed[blind, D[blind].argmin(1)] = True
    W = allowed / (D + eps) ** 2
    W /= W.sum(1, keepdims=True)
    A = np.zeros((len(V), len(V)))                   # mesh adjacency
    for i, j in ((0, 1), (1, 2), (2, 0)):
        A[T[:, i], T[:, j]] = A[T[:, j], T[:, i]] = 1
    deg = np.maximum(A.sum(1, keepdims=True), 1)
    for _ in range(passes):
        W = ((1 - lam) * W + lam * (A @ W) / deg) * allowed
        W /= W.sum(1, keepdims=True)
    return W


def bone_rotation(head, angle):
    """3x3 matrix that turns points by `angle` radians about `head`."""
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, head[0] - c * head[0] + s * head[1]],
                     [s, c, head[1] - s * head[0] - c * head[1]],
                     [0, 0, 1.0]])


def pose_transforms(bones, pose):
    """Forward kinematics: each bone turns about its head after its parent has moved (parents first)."""
    world = {}
    for b in bones:
        parent = world[b["parent"]] if b.get("parent") else np.eye(3)
        world[b["name"]] = parent @ bone_rotation(b["head"], float(pose.get(b["name"], 0.0)))
    return [world[b["name"]] for b in bones]


def skin(V, weights, bone_transforms):
    """Linear blend skinning: v' = sum_b w_b * M_b * v, with one 3x3 matrix per bone."""
    Vh = np.column_stack([np.asarray(V, float), np.ones(len(V))])
    Q = np.zeros((len(V), 2))
    for k, M in enumerate(bone_transforms):
        Q += weights[:, k:k + 1] * (Vh @ np.asarray(M, float).T)[:, :2]
    return Q


def rigidity(V, T, Q):
    """Mean relative change of triangle edge lengths between V and Q (0 = perfectly rigid)."""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    rest = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    now = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1)
    return float(np.mean(np.abs(now - rest) / np.maximum(rest, 1e-9)))


def load_mask(spec):
    if "mask_png" in spec:
        import cv2
        img = cv2.imread(spec["mask_png"], cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError("cannot read mask_png")
        return (img[..., 3] if img.ndim == 3 and img.shape[2] == 4 else img.reshape(*img.shape[:2], -1)[..., 0]) > 127
    w, h = spec["mask"]["size"]
    mask = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in spec["mask"]["rects"]:
        mask[y0:y1, x0:x1] = True
    return mask


def run(job):
    mask, bones = load_mask(job), job["bones"]
    names = [b["name"] for b in bones]
    V, T = grid_mesh(mask, int(job.get("step", 5)))
    if not len(T):
        raise ValueError("the mask holds no full grid cell; use a smaller step")
    W = visible_weights(V, T, bones, mask, passes=int(job.get("passes", 3)))
    plain = distance_weights(V, bones)
    Q = skin(V, W, pose_transforms(bones, job.get("pose", {})))
    stretch, limit = rigidity(V, T, Q), float(job.get("max_rigidity", 0.08))
    errors, checks = [], []
    if stretch > limit:
        errors.append(f"rigidity {stretch:.4f} is above {limit}")
    for f in job.get("forbid", []):
        x0, y0, x1, y1 = f["region"]
        sel = (V[:, 0] >= x0) & (V[:, 0] <= x1) & (V[:, 1] >= y0) & (V[:, 1] <= y1)
        k = names.index(f["bone"])
        if not sel.any():
            errors.append(f"forbid region for {f['bone']!r} holds no vertex")
            continue
        got, before = float(W[sel, k].max()), float(plain[sel, k].max())
        checks.append({"bone": f["bone"], "vertices": int(sel.sum()), "max_weight": round(got, 5),
                       "plain_distance_max_weight": round(before, 5)})
        if got > float(f.get("max_weight", 0.01)):
            errors.append(f"bone {f['bone']!r} still pulls the region with weight {got:.3f}")
    return {"passed": not errors, "vertices": len(V), "triangles": len(T), "bones": names,
            "rigidity": round(stretch, 5), "max_rigidity": limit, "forbid": checks, "errors": errors,
            "method": "2D visibility-aware weights on a texture mesh, not a 3D hand"}


EXAMPLE = {
    "mask": {"size": [100, 110], "rects": [[10, 60, 91, 106], [20, 0, 41, 61], [50, 0, 71, 61]]},
    "step": 5, "passes": 3,
    "bones": [{"name": "palm", "head": [50, 100], "tail": [50, 70]},
              {"name": "index", "parent": "palm", "head": [30, 58], "tail": [30, 5]},
              {"name": "middle", "parent": "palm", "head": [60, 58], "tail": [60, 5]}],
    "pose": {"middle": 0.35}, "max_rigidity": 0.08,
    "forbid": [{"region": [20, 0, 40, 50], "bone": "middle", "max_weight": 0.01},
               {"region": [50, 0, 70, 50], "bone": "index", "max_weight": 0.01}],
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--example", action="store_true", help="print a working two-finger job and exit")
    a = ap.parse_args(argv)
    if a.example or not a.job:
        print(json.dumps(EXAMPLE))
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
