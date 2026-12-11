"""Stage 5/6b, real part: automatic skinning of a drawing from a 2D skeleton.

* A skeleton is a list of bones ``{"name", "parent", "head": (x, y), "tail": (x, y)}``, parents
  before children.
* ``bone_heat_weights`` gives every mesh vertex a weight per bone with the "bone heat" method of
  Baran & Popovic 2007 (Pinocchio), in 2D: for each bone b solve (L + H) w_b = H p_b on the mesh,
  where L is the mesh Laplacian, H the diagonal heat 1 / d^2 to the nearest bone and p_b = 1 where b
  is that nearest bone. Weights are smooth across the mesh, non-negative and sum to 1.
  (Pinocchio also drops bones a vertex cannot see; here every bone counts.)
* ``pose_matrices`` runs forward kinematics: each bone turns by its angle about its own head, after
  its parent has moved; the root can also be moved and turned.
* ``Skin.deform`` is linear blend skinning: v' = sum_b w_b M_b v.
* ``Skin.deform(..., refine=True)`` keeps the vertices that belong to a single bone where skinning
  puts them and solves the rest with ``animate.Igarashi`` - the rigid fix for the soft, shrinking
  joints of plain blend skinning.

    V, T = animate.grid_mesh(W, H, 8, mask)
    sk = skin.Skin(V, T, bones)
    Q = sk.deform({"forearm": 0.8})
    frame = animate.warp(image, V, T, Q)

Numpy only, deterministic.
"""
from __future__ import annotations

import math

import numpy as np

from living_pen import animate


def _seg_dist(P, a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = b - a
    L2 = float(d @ d) or 1e-12
    t = np.clip(((P - a) @ d) / L2, 0.0, 1.0)
    return np.linalg.norm(P - (a + t[:, None] * d), axis=1)


def check_bones(bones):
    names = set()
    for b in bones:
        for k in ("name", "head", "tail"):
            if k not in b:
                raise ValueError(f"bone needs {k!r}: {b}")
        if b["name"] in names:
            raise ValueError(f"duplicate bone {b['name']!r}")
        if b.get("parent") is not None and b["parent"] not in names:
            raise ValueError(f"bone {b['name']!r}: parent {b['parent']!r} must come before it")
        names.add(b["name"])
    if not bones:
        raise ValueError("a skeleton needs at least one bone")
    return [b["name"] for b in bones]


def bone_heat_weights(V, T, bones, eps=1.0):
    """(n_vertices, n_bones) weights: non-negative, rows sum to 1."""
    check_bones(bones)
    V = np.asarray(V, np.float64)
    n = len(V)
    D = np.stack([_seg_dist(V, b["head"], b["tail"]) for b in bones], 1)
    nearest = D.argmin(1)
    dmin = D[np.arange(n), nearest]
    H = 1.0 / (dmin + eps) ** 2
    A = np.zeros((n, n))                                   # uniform graph Laplacian of the mesh
    for tri in np.asarray(T, np.int64):
        for k in range(3):
            i, j = tri[k], tri[(k + 1) % 3]
            A[i, j] = A[j, i] = 1.0
    L = np.diag(A.sum(1)) - A
    iu = np.nonzero(np.triu(A))
    h2 = float(np.mean(np.sum((V[iu[0]] - V[iu[1]]) ** 2, 1))) if len(iu[0]) else 1.0
    M = L / h2 + np.diag(H)                                # Laplacian in the same units (1/px^2) as the heat
    P = np.zeros((n, len(bones)))
    P[np.arange(n), nearest] = 1.0
    Wt = np.linalg.solve(M, H[:, None] * P)
    Wt = np.clip(Wt, 0.0, None)
    s = Wt.sum(1, keepdims=True)
    Wt = np.where(s > 1e-12, Wt / np.maximum(s, 1e-12), P)
    return Wt


def _rot_about(theta, c):
    cth, sth = math.cos(theta), math.sin(theta)
    R = np.array([[cth, -sth], [sth, cth]])
    c = np.asarray(c, np.float64)
    M = np.eye(3)
    M[:2, :2] = R
    M[:2, 2] = c - R @ c
    return M


def pose_matrices(bones, pose, root_offset=(0.0, 0.0)):
    """3x3 world matrices per bone (rest -> posed). `pose` maps bone name -> angle (radians, + = clockwise
    on screen, since y points down). `root_offset` moves the whole skeleton."""
    names = check_bones(bones)
    unknown = sorted(set(pose) - set(names))
    if unknown:
        raise ValueError(f"unknown bones in pose: {unknown}")
    world = {}
    move = np.eye(3)
    move[:2, 2] = root_offset
    for b in bones:
        local = _rot_about(float(pose.get(b["name"], 0.0)), b["head"])
        parent = world[b["parent"]] if b.get("parent") is not None else move
        world[b["name"]] = parent @ local
    return [world[nm] for nm in names]


class Skin:
    def __init__(self, V, T, bones, eps=1.0, rigid_weight=0.99):
        self.V = np.asarray(V, np.float64)
        self.T = np.asarray(T, np.int64)
        self.bones = bones
        self.names = check_bones(bones)
        self.W = bone_heat_weights(self.V, self.T, bones, eps)
        self.rigid_weight = rigid_weight
        self._solver = None

    def deform(self, pose, root_offset=(0.0, 0.0), refine=False):
        Ms = pose_matrices(self.bones, pose, root_offset)
        Vh = np.column_stack([self.V, np.ones(len(self.V))])
        Q = np.zeros_like(self.V)
        for k, M in enumerate(Ms):
            Q += self.W[:, k:k + 1] * (Vh @ M.T)[:, :2]
        if not refine:
            return Q
        if self._solver is None:
            handles = np.where(self.W.max(1) >= self.rigid_weight)[0]
            if len(handles) == 0 or len(handles) == len(self.V):
                return Q
            self._handles = handles
            self._solver = animate.Igarashi(self.V, self.T, handles)
        return self._solver.solve(Q[self._handles])

    def bone_points(self, pose, root_offset=(0.0, 0.0)):
        """Posed (head, tail) of every bone, for drawing the skeleton over a frame."""
        out = []
        for b, M in zip(self.bones, pose_matrices(self.bones, pose, root_offset)):
            h = M @ np.array([*b["head"], 1.0])
            t = M @ np.array([*b["tail"], 1.0])
            out.append((tuple(h[:2]), tuple(t[:2])))
        return out


def render_program(spec, base_dir="."):
    """Pose a local picture with a skeleton and return (RGB uint8 frame, report).

    spec = {"image": "arm.png", "bones": [...], "pose": {"fore": -0.8}, "root_offset": [0, 0],
            "step": 8, "refine": true, "pad": 0, "background": [255, 255, 255]}
    Bone coordinates are in the picture's pixels; ``pad`` adds a transparent border around it.
    The mesh covers the picture's opaque pixels (alpha > 0), or the non-white ones for an RGB picture.
    """
    from pathlib import Path

    from PIL import Image

    if not isinstance(spec, dict):
        raise ValueError("skin spec must be a JSON object")
    path = Path(base_dir) / spec["image"]
    with Image.open(path) as im:
        img = im.convert("RGBA")
    pad = int(spec.get("pad", 0))
    if not 0 <= pad <= 512:
        raise ValueError("pad must be within 0..512")
    if pad:                                   # room for limbs that swing outside the picture
        big = Image.new("RGBA", (img.size[0] + 2 * pad, img.size[1] + 2 * pad), (0, 0, 0, 0))
        big.paste(img, (pad, pad))
        img = big
    if max(img.size) > 2048:
        raise ValueError("image larger than 2048 px")
    a = np.asarray(img)
    mask = a[..., 3] > 0
    if mask.all():
        mask = (a[..., :3].astype(int).sum(-1) < 735)
        a = a.copy()
        a[..., 3] = np.where(mask, 255, 0)
        img = Image.fromarray(a, "RGBA")
    step = int(spec.get("step", 8))
    if not 3 <= step <= 64:
        raise ValueError("step must be within 3..64")
    V, T = animate.grid_mesh(img.size[0], img.size[1], step, _grow(mask, step))
    if len(T) == 0:
        raise ValueError("the picture has no opaque pixels to skin")
    bones = [dict(b, head=(b["head"][0] + pad, b["head"][1] + pad), tail=(b["tail"][0] + pad, b["tail"][1] + pad))
             for b in spec["bones"]]
    sk = Skin(V, T, bones)
    Q = sk.deform(spec.get("pose", {}), tuple(spec.get("root_offset", (0, 0))), bool(spec.get("refine", True)))
    out = animate.warp(img, V, T, Q)
    bg = Image.new("RGBA", out.size, tuple(spec.get("background", (255, 255, 255))) + (255,))
    bg.alpha_composite(out)
    rest = np.linalg.norm(V[T] - V[T[:, [1, 2, 0]]], axis=2)
    posed = np.linalg.norm(Q[T] - Q[T[:, [1, 2, 0]]], axis=2)
    rep = {"vertices": int(len(V)), "triangles": int(len(T)), "bones": sk.names,
           "rigidity": round(float(np.mean(np.abs(posed - rest) / np.maximum(rest, 1e-9))), 5)}
    return np.asarray(bg.convert("RGB")), rep


def _grow(mask, r):
    """Mask dilated by about r px so the mesh covers the edge pixels too."""
    m = mask.copy()
    for _ in range(max(1, r // 2)):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
