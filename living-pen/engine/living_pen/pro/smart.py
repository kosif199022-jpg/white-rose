"""Smart ink: steady a shaky hand, guess the pressure, recognise the intended shape, and
repeat a stroke by symmetry or snap it to perspective.

All functions take and return plain XY arrays / lists; nothing here draws.
"""
from __future__ import annotations

import math

import numpy as np


def _pts(points, lo=1):
    p = np.asarray(points, np.float64)
    if p.ndim != 2 or p.shape[1] != 2 or len(p) < lo or len(p) > 100_000 or not np.all(np.isfinite(p)):
        raise ValueError(f"points must be {lo}..100000 finite XY pairs")
    return p


def resample(points, n=None, step=None):
    """Points at equal arc-length spacing (n points, or every `step` pixels)."""
    p = _pts(points)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.r_[0.0, np.cumsum(seg)]
    if s[-1] <= 0:
        return p[:1].copy()
    if n is None:
        n = max(2, int(round(s[-1] / (step or 2.0))) + 1)
    t = np.linspace(0, s[-1], int(n))
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def stabilize(points, strength=0.5, mode="string"):
    """Remove hand tremor.

    mode "string": pulled-string (lazy brush) - the pen is dragged by a string of length
    strength*40 px, so wobbles shorter than the string vanish and corners stay sharp.
    mode "average": two-pass exponential smoothing (no lag at either end).
    mode "euro": One-Euro filter (Casiez et al. 2012) - smooths slow parts, keeps fast parts.
    """
    p = _pts(points)
    if not 0 <= strength <= 1:
        raise ValueError("strength must be in [0,1]")
    if len(p) < 3 or strength == 0:
        return p.copy()
    if mode == "string":
        L = strength * 40.0
        out, cur = [p[0]], p[0].copy()
        for q in p[1:]:
            d = q - cur
            dist = math.hypot(*d)
            if dist > L:
                cur = cur + d * ((dist - L) / dist)
                out.append(cur.copy())
        tail = p[-1] - cur
        if math.hypot(*tail) > 1e-6:
            out.append(p[-1])
        return np.array(out)
    if mode == "average":
        a = 1.0 - 0.92 * strength
        f = p.copy()
        for i in range(1, len(f)):
            f[i] = f[i - 1] + a * (f[i] - f[i - 1])
        for i in range(len(f) - 2, -1, -1):
            f[i] = f[i + 1] + a * (f[i] - f[i + 1])
        f[0], f[-1] = p[0], p[-1]
        return f
    if mode == "euro":
        fc_min, beta = 1.0 * (1.05 - strength), 0.02
        out, x_prev, dx_prev = [p[0]], p[0].copy(), np.zeros(2)

        def alpha(fc):
            tau = 1.0 / (2 * math.pi * fc)
            return 1.0 / (1.0 + tau * 60.0)
        for q in p[1:]:
            dx = (q - x_prev) * 60.0
            dx_prev = dx_prev + alpha(1.0) * (dx - dx_prev)
            a = alpha(fc_min + beta * float(np.linalg.norm(dx_prev)))
            x_prev = x_prev + a * (q - x_prev)
            out.append(x_prev.copy())
        out[-1] = p[-1]
        return np.array(out)
    raise ValueError("mode must be string, average or euro")


def simplify(points, tolerance=1.5):
    """Ramer-Douglas-Peucker: fewest points that stay within `tolerance` pixels of the stroke."""
    p = _pts(points)
    if len(p) < 3:
        return p.copy()
    keep = np.zeros(len(p), bool)
    keep[[0, -1]] = True
    stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        d = p[b] - p[a]
        n = math.hypot(*d)
        seg = p[a + 1:b] - p[a]
        dist = np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / n if n > 1e-12 else np.linalg.norm(seg, axis=1)
        i = int(np.argmax(dist))
        if dist[i] > tolerance:
            k = a + 1 + i
            keep[k] = True
            stack += [(a, k), (k, b)]
    return p[keep]


def simulate_pressure(points, times=None, low=0.25, high=1.0):
    """Pressure for mouse / agent strokes that have none: slow parts press harder, fast parts
    lighter, and both ends taper (entry and lift)."""
    p = _pts(points)
    n = len(p)
    if n < 2:
        return np.full(n, high)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    if times is not None:
        t = np.asarray(times, np.float64)
        if t.shape != (n,) or np.any(np.diff(t) < 0):
            raise ValueError("times must be one nondecreasing value per point")
        speed = seg / np.maximum(np.diff(t), 1e-4)
    else:                                   # no clock: sharp turns are where a hand slows down
        d = np.diff(p, axis=0)
        ang = np.arctan2(d[:, 1], d[:, 0])
        turn = np.abs((np.diff(ang) + math.pi) % (2 * math.pi) - math.pi)
        speed = 1.0 / (1.0 + 3.0 * np.r_[turn[:1], turn] if len(turn) else np.ones(len(seg)))
    speed = np.r_[speed[:1], speed]
    k = max(1, n // 12)
    speed = np.convolve(np.pad(speed, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    lo, hi = float(speed.min()), float(speed.max())
    press = np.full(n, 0.5 * (low + high)) if hi - lo < 1e-9 else high - (high - low) * (speed - lo) / (hi - lo)
    q = np.linspace(0, 1, n)
    press *= 0.35 + 0.65 * np.sin(np.clip(np.minimum(q, 1 - q) * 8, 0, 1) * math.pi / 2)
    return np.clip(press, 0, 1)


# ---------------------------------------------------------------- shape recognition

def _fit_circle(p):
    A = np.c_[2 * p, np.ones(len(p))]
    sol, *_ = np.linalg.lstsq(A, (p ** 2).sum(1), rcond=None)
    c = sol[:2]
    r = math.sqrt(max(sol[2] + c @ c, 1e-12))
    return c, r, float(np.sqrt(np.mean((np.linalg.norm(p - c, axis=1) - r) ** 2)))


def _circle_points(c, rx, ry=None, rot=0.0, n=96):
    t = np.linspace(0, 2 * math.pi, n + 1)
    x, y = rx * np.cos(t), (rx if ry is None else ry) * np.sin(t)
    return np.c_[c[0] + x * math.cos(rot) - y * math.sin(rot), c[1] + x * math.sin(rot) + y * math.cos(rot)]


def _poly_error(p, corners):
    """RMS distance from stroke points to a closed/open polyline."""
    a, b = corners[:-1], corners[1:]
    d = b - a
    L2 = np.maximum((d ** 2).sum(1), 1e-12)
    t = np.clip(((p[:, None, :] - a[None]) * d[None]).sum(-1) / L2[None], 0, 1)
    proj = a[None] + t[..., None] * d[None]
    return float(np.sqrt(np.mean(np.min(((p[:, None, :] - proj) ** 2).sum(-1), axis=1))))


def _corner_polygon(loop):
    """Corners from peaks of the turning angle on a closed loop (no repeated end point).

    Returns (vertices as a closed polyline, concentration) or (None, 0). Each side is refit by
    least squares and neighbouring sides are intersected, so hand wobble does not move corners.
    `concentration` is the share of the total turning that happens at the corners: near 1 for
    polygons, low for circles and ellipses, whose turning is spread evenly.
    """
    n = len(loop)
    if n < 24:
        return None, 0.0
    w = max(3, n // 24)
    raw = loop
    loop = sum(np.roll(raw, o, 0) for o in range(-2, 3)) / 5.0     # calm hand jitter first
    a = np.roll(loop, w, 0); b = np.roll(loop, -w, 0)
    d1, d2 = loop - a, b - loop
    turn = np.abs(np.arctan2(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0], (d1 * d2).sum(1)))
    total = float(turn.sum()) or 1e-9
    thr = max(float(np.median(turn)) * 2.5, 0.3)
    peaks = []
    for i in np.argsort(-turn):
        if turn[i] < thr:
            break
        if all(min(abs(i - j), n - abs(i - j)) > 2 * w for j in peaks):
            peaks.append(int(i))
    if not 3 <= len(peaks) <= 12:
        return None, 0.0
    peaks.sort()

    def fit_sides(pk):
        out = []
        for s0, s1 in zip(pk, pk[1:] + [pk[0] + n]):
            idx = [(s0 + w + o) % n for o in range(max(1, s1 - s0 - 2 * w))]
            seg = raw[idx] if len(idx) >= 2 else raw[[s0 % n, s1 % n]]
            m = seg.mean(0)
            _, _, vt = np.linalg.svd(seg - m)
            out.append((m, vt[0]))
        return out

    lines = fit_sides(peaks)
    while len(peaks) > 3:                       # a "corner" between two parallel sides is a wobble
        bends = [abs(float(lines[i - 1][1] @ lines[i][1])) for i in range(len(peaks))]
        i = int(np.argmax(bends))
        if bends[i] < math.cos(math.radians(22)):
            break
        peaks.pop(i)
        lines = fit_sides(peaks)
    k = len(peaks)
    if not 3 <= k <= 8:
        return None, 0.0
    conc = sum(float(turn[[(j + o) % n for o in range(-w, w + 1)]].sum()) for j in peaks) / total
    verts = []
    for (m1, u1), (m2, u2) in zip([lines[-1]] + lines[:-1], lines):
        A = np.c_[u1, -u2]
        if abs(np.linalg.det(A)) < 1e-6:
            return None, 0.0
        t = np.linalg.solve(A, m2 - m1)
        verts.append(m1 + u1 * t[0])
    verts = np.array(verts)
    return np.r_[verts, verts[:1]], conc


def recognize(points, tolerance=0.06):
    """Guess the shape the hand meant. Returns dict(kind, score, points, params).

    kind: "line", "circle", "ellipse", "rectangle", "triangle", "polygon" or "freehand".
    `points` is the clean ideal shape as a polyline (closed shapes repeat the first point);
    for "freehand" it is the input unchanged. `score` is 1 - error/size (higher is better).
    `tolerance` is the largest RMS error accepted, as a fraction of the stroke's size.
    """
    raw = _pts(points, 2)
    p = resample(raw, n=128)
    lo, hi = p.min(0), p.max(0)
    size = float(np.hypot(*(hi - lo)))
    free = dict(kind="freehand", score=0.0, points=raw.tolist(), params={})
    if size < 4 or len(p) < 2:
        return free
    path = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
    chord = float(np.linalg.norm(p[-1] - p[0]))
    # straight line: the path is barely longer than its chord
    if chord > 0.85 * path:
        d = (p[-1] - p[0]) / chord
        dev = np.abs((p - p[0]) @ np.array([-d[1], d[0]]))
        err = float(np.sqrt(np.mean(dev ** 2))) / chord
        if err < tolerance * 0.6:
            return dict(kind="line", score=round(1 - err, 4), points=[p[0].tolist(), p[-1].tolist()],
                        params=dict(angle=round(math.degrees(math.atan2(d[1], d[0])), 2), length=round(chord, 2)))
        return free
    if chord > 0.25 * size:                                         # open and not straight
        return free
    p = np.r_[p, p[:1]]                                             # close it
    cands = []
    c, r, e = _fit_circle(p)
    centred = p - p.mean(0)
    evals, evecs = np.linalg.eigh(np.cov(centred.T))
    ratio = math.sqrt(max(evals[0], 1e-12) / max(evals[1], 1e-12))
    cands.append((e / size, "circle", _circle_points(c, r), dict(center=c.round(2).tolist(), radius=round(r, 2))))
    # ellipse: for a uniformly traced ellipse the variance along each axis is (semi-axis^2)/2
    ax = np.sqrt(2 * np.maximum(evals, 1e-12))
    rot = math.atan2(evecs[1, 1], evecs[0, 1])
    ell = _circle_points(p.mean(0), ax[1], ax[0], rot)
    cands.append((_poly_error(p, ell) / size, "ellipse", ell,
                  dict(center=p.mean(0).round(2).tolist(), rx=round(float(ax[1]), 2), ry=round(float(ax[0]), 2),
                       rotation=round(math.degrees(rot), 2))))
    # polygon: corners from RDP on the closed loop, started at the point farthest from the centroid
    start = int(np.argmax(np.linalg.norm(p[:-1] - p[:-1].mean(0), axis=1)))
    loop = np.r_[p[:-1][start:], p[:-1][:start], p[:-1][start:start + 1]]
    corners = simplify(loop, tolerance=size * 0.07)
    k = len(corners) - 1
    turned, conc = _corner_polygon(p[:-1])
    corner_sets = [(corners, 0.0)]
    if turned is not None and conc > 0.55:                          # turning gathers at corners
        corner_sets.append((turned, conc))
    for corners, conc in corner_sets:
        k = len(corners) - 1
        if 3 <= k <= 8:
            kind, shape, params = ("triangle" if k == 3 else "polygon"), corners, dict(corners=k)
            if k == 4:
                v = corners[:-1]
                e1 = [v[(i + 1) % 4] - v[i] for i in range(4)]
                angs = [abs(math.degrees(math.acos(np.clip(-(e1[i] @ e1[i - 1]) / (np.linalg.norm(e1[i]) * np.linalg.norm(e1[i - 1])), -1, 1)))) for i in range(4)]
                if all(abs(a - 90) < 20 for a in angs):                 # snap to a true rectangle
                    u = e1[0] / np.linalg.norm(e1[0])
                    if abs(u[0]) > 0.97 or abs(u[1]) > 0.97:             # nearly axis-aligned: make it exact
                        u = np.array([1.0, 0.0]) if abs(u[0]) > abs(u[1]) else np.array([0.0, 1.0])
                    n_ = np.array([-u[1], u[0]])
                    a_, b_ = (v - v.mean(0)) @ u, (v - v.mean(0)) @ n_
                    hw, hh = float(np.abs(a_).mean()), float(np.abs(b_).mean())
                    m = v.mean(0)
                    shape = np.array([m - u * hw - n_ * hh, m + u * hw - n_ * hh, m + u * hw + n_ * hh,
                                      m - u * hw + n_ * hh, m - u * hw - n_ * hh])
                    kind = "rectangle"
                    params = dict(center=m.round(2).tolist(), width=round(2 * hw, 2), height=round(2 * hh, 2),
                                  rotation=round(math.degrees(math.atan2(u[1], u[0])), 2))
            # many-cornered polygons also fit round shapes, so they must win clearly; each extra corner costs a little
            cands.append((_poly_error(p, shape) / size * (0.85 if (k <= 4 or conc > 0.55) else 1.35) * (1 + 0.015 * (k - 3)), kind, shape, params))
    if ratio > 0.9:
        cands = [x for x in cands if x[1] != "ellipse"] or cands
    err, kind, shape, params = min(cands, key=lambda x: x[0])
    if err > tolerance:
        return free
    return dict(kind=kind, score=round(1 - err, 4), points=np.asarray(shape).round(3).tolist(), params=params)


# ---------------------------------------------------------------- symmetry and perspective

def symmetry(points, mode="mirror_x", center=(0.0, 0.0), count=6):
    """Copies of a stroke: "mirror_x" (left/right), "mirror_y" (top/bottom), "mirror_xy" (four),
    "radial" (count rotations), "mandala" (count rotations, each mirrored). Returns a list of
    XY arrays, the original first."""
    p = _pts(points)
    c = np.asarray(center, np.float64)
    if c.shape != (2,) or not np.all(np.isfinite(c)):
        raise ValueError("center must be an XY pair")
    q = p - c
    fx, fy = np.array([-1.0, 1.0]), np.array([1.0, -1.0])
    if mode == "mirror_x":
        out = [q, q * fx]
    elif mode == "mirror_y":
        out = [q, q * fy]
    elif mode == "mirror_xy":
        out = [q, q * fx, q * fy, -q]
    elif mode in ("radial", "mandala"):
        if type(count) is not int or not 2 <= count <= 64:
            raise ValueError("count must be an integer in 2..64")
        out = []
        for i in range(count):
            a = 2 * math.pi * i / count
            R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
            out.append(q @ R)
            if mode == "mandala":
                out.append((q * fx) @ R)
    else:
        raise ValueError("mode must be mirror_x, mirror_y, mirror_xy, radial or mandala")
    return [o + c for o in out]


def perspective_snap(points, vanishing_points, horizon_vertical=True, max_angle=12.0):
    """Snap a roughly straight stroke to the nearest perspective direction: towards one of the
    vanishing points, or vertical. Returns dict(points, snapped_to) - unchanged if nothing is
    within `max_angle` degrees."""
    p = _pts(points, 2)
    a, b = p[0], p[-1]
    mid = (a + b) / 2
    length = float(np.linalg.norm(b - a))
    if length < 1e-6:
        return dict(points=p.tolist(), snapped_to=None)
    d = (b - a) / length
    best = (max_angle, None, None)
    dirs = [("vp%d" % i, np.asarray(v, np.float64) - mid) for i, v in enumerate(vanishing_points)]
    if horizon_vertical:
        dirs.append(("vertical", np.array([0.0, 1.0])))
    for name, v in dirs:
        n = float(np.linalg.norm(v))
        if n < 1e-9:
            continue
        v = v / n
        ang = math.degrees(math.acos(min(1.0, abs(float(d @ v)))))
        if ang < best[0]:
            best = (ang, name, v if d @ v >= 0 else -v)
    if best[1] is None:
        return dict(points=p.tolist(), snapped_to=None)
    v = best[2]
    return dict(points=[(mid - v * length / 2).round(3).tolist(), (mid + v * length / 2).round(3).tolist()],
                snapped_to=best[1], angle_off=round(best[0], 2))
