"""Stage 5/6, real part: mesh animation of a drawing - as-rigid-as-possible (ARAP) deformation.

* ``grid_mesh`` lays a triangle mesh over the picture (optionally only where the alpha / mask is
  set, so the background does not bend with the character);
* ``ARAP`` deforms it from handle positions with the local-global solver of Sorkine & Alexa 2007
  ("As-Rigid-As-Possible Surface Modeling", here in 2D, cotangent weights clipped >= 0): every
  triangle stays as close to a rotation of itself as the handles allow, so limbs bend instead of
  shearing;
* ``warp`` renders the deformed picture by an affine map per triangle (inverse mapping, bilinear);
* ``flicker`` measures frame-to-frame jitter on pixels that should stay still, and ``flow`` gives
  optical flow when OpenCV is installed (Farneback), to check motion against the handles.

``Igarashi`` is the two-step, scale-adjusted, iteration-free solver of Igarashi et al. 2005, and
automatic skinning from a skeleton is in ``skin.py``. Not done (still prose): temporal coherence of
re-drawn lines. Numpy + Pillow; ``flow`` needs cv2.
"""
from __future__ import annotations

import numpy as np
from PIL import Image


def grid_mesh(width, height, step=16, mask=None):
    """(vertices (n,2) float x,y, triangles (m,3) int). With `mask` (HxW bool), keep triangles whose
    centre is inside it and drop unused vertices."""
    xs = np.linspace(0, width - 1, max(2, int(round((width - 1) / step)) + 1))
    ys = np.linspace(0, height - 1, max(2, int(round((height - 1) / step)) + 1))
    V = np.array([(x, y) for y in ys for x in xs], np.float64)
    nx = len(xs)
    T = []
    for r in range(len(ys) - 1):
        for c in range(nx - 1):
            a, b, d, e = r * nx + c, r * nx + c + 1, (r + 1) * nx + c, (r + 1) * nx + c + 1
            T += [(a, b, e), (a, e, d)]
    T = np.array(T, np.int64)
    if mask is not None:
        m = np.asarray(mask, bool)
        cen = V[T].mean(1)
        keep = m[np.clip(cen[:, 1].round().astype(int), 0, m.shape[0] - 1),
                 np.clip(cen[:, 0].round().astype(int), 0, m.shape[1] - 1)]
        T = T[keep]
        used = np.unique(T)
        remap = -np.ones(len(V), np.int64)
        remap[used] = np.arange(len(used))
        V, T = V[used], remap[T]
    return V, T


def _cot_weights(V, T):
    n = len(V)
    W = np.zeros((n, n))
    for tri in T:
        for k in range(3):
            i, j, o = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
            u, v = V[i] - V[o], V[j] - V[o]
            cross = abs(u[0] * v[1] - u[1] * v[0])
            cot = float(u @ v) / max(cross, 1e-12)
            W[i, j] += 0.5 * cot
            W[j, i] += 0.5 * cot
    return np.clip(W, 1e-4, None) * (W != 0)


class ARAP:
    """Pre-factor once for a mesh and a set of handle vertices, then solve for any handle positions."""

    def __init__(self, V, T, handles):
        self.V = np.asarray(V, np.float64)
        self.T = np.asarray(T, np.int64)
        self.h = np.asarray(handles, np.int64)
        if len(self.h) == 0:
            raise ValueError("ARAP needs at least one handle")
        n = len(self.V)
        self.W = _cot_weights(self.V, self.T)
        L = np.diag(self.W.sum(1)) - self.W
        self.free = np.setdiff1d(np.arange(n), self.h)
        self.L = L
        self.Lff = L[np.ix_(self.free, self.free)]
        self.Lfh = L[np.ix_(self.free, self.h)]
        self.nbr = [np.nonzero(self.W[i])[0] for i in range(n)]

    def solve(self, targets, iterations=10):
        """New vertex positions with handle i at targets[i]."""
        P = self.V
        Q = P.copy()
        Q[self.h] = np.asarray(targets, np.float64)
        # start: keep the original edge vectors (naive Laplacian editing)
        b0 = self.L @ P
        Q[self.free] = np.linalg.solve(self.Lff, b0[self.free] - self.Lfh @ Q[self.h])
        n = len(P)
        for _ in range(iterations):
            R = np.empty((n, 2, 2))
            for i in range(n):                                   # local step: best rotation per vertex
                js = self.nbr[i]
                e, f = P[i] - P[js], Q[i] - Q[js]
                S = (self.W[i, js][:, None] * e).T @ f
                U, _, Vt = np.linalg.svd(S)
                r = Vt.T @ U.T
                if np.linalg.det(r) < 0:
                    Vt[-1] *= -1
                    r = Vt.T @ U.T
                R[i] = r
            b = np.zeros((n, 2))                                 # global step
            for i in range(n):
                js = self.nbr[i]
                e = (P[i] - P[js])
                Rs = (R[i][None] + R[js]) * 0.5
                b[i] = (self.W[i, js][:, None] * np.einsum("kab,kb->ka", Rs, e)).sum(0)
            Q[self.free] = np.linalg.solve(self.Lff, b[self.free] - self.Lfh @ Q[self.h])
        return Q

    def rigidity(self, Q):
        """Mean |edge length change| / edge length over all triangle edges (0 = perfectly rigid)."""
        E = np.concatenate([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]])
        a = np.linalg.norm(self.V[E[:, 0]] - self.V[E[:, 1]], axis=1)
        b = np.linalg.norm(Q[E[:, 0]] - Q[E[:, 1]], axis=1)
        return float(np.mean(np.abs(b - a) / np.maximum(a, 1e-9)))


class Igarashi:
    """Igarashi, Moscovich & Hughes 2005, "As-Rigid-As-Possible Shape Manipulation": two linear steps.

    1. *Similarity step.* For each triangle and each of its three vertices, the vertex is written in
       the local frame of the opposite edge (v2 = v0 + x (v1 - v0) + y R90 (v1 - v0)); keeping those
       (x, y) is a quadratic energy in the vertex positions, solved once with the handles fixed.
       Triangles may rotate and scale uniformly.
    2. *Scale adjustment.* Each triangle of step 1 is replaced by the rest triangle rotated and moved
       onto it (no scaling, Procrustes), then the vertices are solved so every edge vector matches
       its fitted triangle's edge (a second least-squares solve). Limbs keep their size.

    Both systems are factored once per (mesh, handle set); a new pose is two back-substitutions,
    no iterations (unlike ``ARAP``).
    """

    def __init__(self, V, T, handles):
        self.V = np.asarray(V, np.float64)
        self.T = np.asarray(T, np.int64)
        self.h = np.asarray(handles, np.int64)
        if len(self.h) == 0:
            raise ValueError("Igarashi needs at least one handle")
        n = len(self.V)
        self.free = np.setdiff1d(np.arange(n), self.h)
        rows = []                                    # each row: dict(index -> 2x2 block) for one 2-vector
        self.local = []
        for tri in self.T:
            for k in range(3):
                i0, i1, i2 = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
                e = self.V[i1] - self.V[i0]
                d = self.V[i2] - self.V[i0]
                L2 = float(e @ e) or 1e-12
                x = float(d @ e) / L2
                y = float(d @ np.array([-e[1], e[0]])) / L2      # R90 e = (-e_y, e_x)
                self.local.append((x, y))
                I = np.eye(2)
                R = np.array([[0.0, -1.0], [1.0, 0.0]])
                # residual = v0 + x (v1 - v0) + y R (v1 - v0) - v2
                rows.append({i0: I - x * I - y * R, i1: x * I + y * R, i2: -I})
        A = np.zeros((2 * len(rows), 2 * n))
        for r, blocks in enumerate(rows):
            for idx, B in blocks.items():
                A[2 * r:2 * r + 2, 2 * idx:2 * idx + 2] += B
        G = A.T @ A
        fi = np.ravel(np.column_stack([2 * self.free, 2 * self.free + 1]))
        hi = np.ravel(np.column_stack([2 * self.h, 2 * self.h + 1]))
        self._fi, self._hi = fi, hi
        self._G1 = np.linalg.inv(G[np.ix_(fi, fi)]) @ G[np.ix_(fi, hi)]
        # step 2: edge-vector fit, separable in x and y (a graph Laplacian over triangle edges)
        E = np.concatenate([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]])
        self._edges = E
        B = np.zeros((len(E), n))
        B[np.arange(len(E)), E[:, 0]] = 1.0
        B[np.arange(len(E)), E[:, 1]] = -1.0
        self._B = B
        L = B.T @ B
        self._L2ff_inv = np.linalg.inv(L[np.ix_(self.free, self.free)])
        self._L2fh = L[np.ix_(self.free, self.h)]

    def similarity(self, targets):
        """Step 1 only: positions that keep every triangle similar to itself as far as possible."""
        Q = self.V.copy()
        Q[self.h] = np.asarray(targets, np.float64)
        flat = Q.ravel().copy()
        flat[self._fi] = -self._G1 @ flat[self._hi]
        return flat.reshape(-1, 2)

    def solve(self, targets):
        """Both steps: new vertex positions with handle i at targets[i]."""
        Q1 = self.similarity(targets)
        rhs = np.zeros((len(self._edges), 2))
        tri_of_edge = np.tile(np.arange(len(self.T)), 3)
        fitted = []
        for t, tri in enumerate(self.T):              # rest triangle rotated + moved onto step-1 triangle
            P, Qt = self.V[tri], Q1[tri]
            pc, qc = P.mean(0), Qt.mean(0)
            S = (P - pc).T @ (Qt - qc)
            U, _, Vt = np.linalg.svd(S)
            R = Vt.T @ U.T
            if np.linalg.det(R) < 0:
                Vt[-1] *= -1
                R = Vt.T @ U.T
            fitted.append((P - pc) @ R.T + qc)
        fitted = np.array(fitted)
        for k, (a, b) in enumerate(self._edges):
            t = tri_of_edge[k]
            tri = list(self.T[t])
            rhs[k] = fitted[t][tri.index(a)] - fitted[t][tri.index(b)]
        Q = Q1.copy()
        Q[self.h] = np.asarray(targets, np.float64)
        b = self._B.T @ rhs
        Q[self.free] = self._L2ff_inv @ (b[self.free] - self._L2fh @ Q[self.h])
        return Q

    def rigidity(self, Q):
        return ARAP.rigidity(self, Q)


def warp(image, V, T, Q, background=(0, 0, 0, 0)):
    """Render `image` (PIL) deformed from mesh V to Q: inverse affine map per triangle, bilinear."""
    src = np.asarray(image.convert("RGBA")).astype(np.float64)
    H, W = src.shape[:2]
    out = np.empty((H, W, 4))
    out[:] = background
    for tri in T:
        q = Q[tri]
        p = V[tri]
        x0, y0 = np.floor(q.min(0)).astype(int)
        x1, y1 = np.ceil(q.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        M = np.array([[q[1, 0] - q[0, 0], q[2, 0] - q[0, 0]], [q[1, 1] - q[0, 1], q[2, 1] - q[0, 1]]])
        det = np.linalg.det(M)
        if abs(det) < 1e-12:
            continue
        Mi = np.linalg.inv(M)
        dx, dy = xx - q[0, 0], yy - q[0, 1]
        u = Mi[0, 0] * dx + Mi[0, 1] * dy
        v = Mi[1, 0] * dx + Mi[1, 1] * dy
        inside = (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
        if not inside.any():
            continue
        sx = p[0, 0] + u * (p[1, 0] - p[0, 0]) + v * (p[2, 0] - p[0, 0])
        sy = p[0, 1] + u * (p[1, 1] - p[0, 1]) + v * (p[2, 1] - p[0, 1])
        sx, sy = np.clip(sx, 0, W - 1.001), np.clip(sy, 0, H - 1.001)
        ix, iy = sx.astype(int), sy.astype(int)
        fx, fy = (sx - ix)[..., None], (sy - iy)[..., None]
        c = (src[iy, ix] * (1 - fx) * (1 - fy) + src[iy, ix + 1] * fx * (1 - fy)
             + src[iy + 1, ix] * (1 - fx) * fy + src[iy + 1, ix + 1] * fx * fy)
        out[y0:y1 + 1, x0:x1 + 1][inside] = c[inside]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def flicker(frames, still_mask=None):
    """Mean |frame k+1 - frame k| /255 over pixels that should not move (all pixels if no mask)."""
    A = [np.asarray(f.convert("L") if isinstance(f, Image.Image) else f, np.float64) for f in frames]
    if len(A) < 2:
        return 0.0
    m = np.ones_like(A[0], bool) if still_mask is None else np.asarray(still_mask, bool)
    return float(np.mean([np.abs(b - a)[m].mean() for a, b in zip(A, A[1:])]))


def flow(a, b):
    """Dense optical flow (HxWx2, px) from a to b with OpenCV Farneback. Raises ImportError without cv2."""
    import cv2
    ga = np.asarray(a.convert("L") if isinstance(a, Image.Image) else a, np.uint8)
    gb = np.asarray(b.convert("L") if isinstance(b, Image.Image) else b, np.uint8)
    return cv2.calcOpticalFlowFarneback(ga, gb, None, 0.5, 3, 15, 3, 5, 1.2, 0)
