"""Living Pen Pro brush engine: pressure-sensitive dab brushes on a float RGBA layer.

A stroke is resampled along the engine's centripetal Catmull-Rom curve (`strokes.Stroke`) and
stamped as elliptical dabs. Each brush is a small parameter set (MyPaint-style), not a bitmap:

* radius, hardness, flow, spacing, and how pressure changes size and flow;
* aspect + angle for flat nibs (the angle is fixed, or follows the stroke direction);
* jitter (position noise), grain (paper tooth: pigment only catches the high points),
  bristles (separate hairs that run dry along the stroke: dry brush, charcoal side);
* buildup: False gives one even coat for the whole stroke (marker, ink pen), True lets dabs
  accumulate (pencil, airbrush);
* mode: paint, erase, or smudge (drags the colour already on the layer).

Layers are float32 HxWx4, straight (non-premultiplied) RGBA in [0, 1].
Numpy only, deterministic for a seed. No bitmap brush tips are shipped.
"""
from __future__ import annotations

import math
import zlib

import numpy as np

from ..strokes import Stroke

DEFAULT = dict(radius=6.0, hardness=0.8, flow=1.0, opacity=1.0, spacing=0.15, size_pressure=0.5,
               flow_pressure=0.0, aspect=1.0, angle=0.0, follow=False, jitter=0.0, grain=0.0,
               bristles=0, dryness=0.0, buildup=False, taper=0.0, mode="paint", smudge=0.0)

BRUSHES = {
    "pencil_2b": dict(radius=1.6, hardness=0.55, flow=0.55, spacing=0.25, size_pressure=0.25, flow_pressure=0.8,
                      grain=0.75, buildup=True, jitter=0.12, taper=0.1),
    "pencil_6b": dict(radius=3.2, hardness=0.35, flow=0.7, spacing=0.2, size_pressure=0.4, flow_pressure=0.7,
                      grain=0.85, buildup=True, jitter=0.2, taper=0.1),
    "fineliner": dict(radius=1.3, hardness=0.95, size_pressure=0.05, spacing=0.2),
    "ink_pen": dict(radius=3.0, hardness=0.92, size_pressure=0.9, spacing=0.1, taper=0.35),
    "qalam": dict(radius=9.0, hardness=0.95, aspect=0.16, angle=45.0, size_pressure=0.2, spacing=0.06),
    "marker": dict(radius=10.0, hardness=0.85, opacity=0.6, aspect=0.45, angle=60.0, size_pressure=0.1, spacing=0.08),
    "round_brush": dict(radius=9.0, hardness=0.7, opacity=0.9, size_pressure=0.85, spacing=0.08, taper=0.5),
    "flat_brush": dict(radius=14.0, hardness=0.8, opacity=0.9, aspect=0.3, follow=True, angle=90.0, size_pressure=0.3,
                       spacing=0.06, bristles=22, dryness=0.25),
    "dry_brush": dict(radius=14.0, hardness=0.6, opacity=0.95, size_pressure=0.5, bristles=40, dryness=0.9,
                      grain=0.35, spacing=0.12),
    "charcoal": dict(radius=8.0, hardness=0.3, flow=0.5, size_pressure=0.4, flow_pressure=0.7, grain=0.9,
                     buildup=True, jitter=0.5, spacing=0.18),
    "chalk": dict(radius=7.0, hardness=0.5, flow=0.8, size_pressure=0.3, flow_pressure=0.4, grain=0.8,
                  buildup=True, jitter=0.3, spacing=0.2),
    "crayon": dict(radius=5.0, hardness=0.7, flow=0.7, size_pressure=0.2, flow_pressure=0.5, grain=0.6,
                   buildup=True, jitter=0.25, spacing=0.2),
    "airbrush": dict(radius=28.0, hardness=0.0, flow=0.06, size_pressure=0.2, flow_pressure=0.9, buildup=True,
                     spacing=0.1),
    "watercolor": dict(radius=16.0, hardness=0.35, opacity=0.38, size_pressure=0.6, spacing=0.08, grain=0.25,
                       taper=0.3),
    "eraser": dict(radius=10.0, hardness=0.8, size_pressure=0.4, spacing=0.1, mode="erase"),
    "smudge": dict(radius=12.0, hardness=0.3, size_pressure=0.3, spacing=0.12, mode="smudge", smudge=0.85),
}

_NUMERIC = {"radius": (0.2, 400), "hardness": (0, 1), "flow": (0, 1), "opacity": (0, 1), "spacing": (0.02, 4),
            "size_pressure": (0, 1), "flow_pressure": (0, 1), "aspect": (0.02, 1), "angle": (-360, 360),
            "jitter": (0, 4), "grain": (0, 1), "bristles": (0, 128), "dryness": (0, 1), "taper": (0, 1),
            "smudge": (0, 1)}


def brush(name="ink_pen", **overrides):
    """Resolved brush parameters: DEFAULT <- preset <- overrides, validated."""
    if name not in BRUSHES:
        raise ValueError(f"unknown brush {name!r}; known: {sorted(BRUSHES)}")
    b = {**DEFAULT, **BRUSHES[name], **{k: v for k, v in overrides.items() if v is not None}}
    if set(b) - set(DEFAULT):
        raise ValueError(f"unknown brush fields: {sorted(set(b) - set(DEFAULT))}")
    for k, (lo, hi) in _NUMERIC.items():
        v = b[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
            raise ValueError(f"brush {k} must be a number in [{lo}, {hi}]")
    if b["mode"] not in ("paint", "erase", "smudge"):
        raise ValueError("brush mode must be paint, erase or smudge")
    b["bristles"] = int(b["bristles"])
    b["name"] = name
    return b


def new_layer(width, height):
    return np.zeros((int(height), int(width), 4), np.float32)


def clean_points(points, pressure=None):
    """Float XY array without consecutive duplicates, and the matching pressure array (or None)."""
    p = np.asarray(points, np.float64)
    if p.ndim != 2 or p.shape[1] != 2 or len(p) < 1 or len(p) > 4096 or not np.all(np.isfinite(p)):
        raise ValueError("points must be 1..4096 finite XY pairs")
    if np.max(np.abs(p)) > 1e5:
        raise ValueError("point coordinates out of bounds")
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]
    q = None
    if pressure is not None:
        q = np.asarray(pressure, np.float64)
        if q.ndim == 0:
            q = np.full(len(p), float(q))
        if q.shape != (len(p),) or not np.all(np.isfinite(q)) or np.any((q < 0) | (q > 1)):
            raise ValueError("pressure must be one value in [0,1] per point")
        q = q[keep]
    return p[keep], q


def _resample(points, pressure, step):
    """Centres, tangents and pressure every `step` pixels along the smooth curve."""
    if len(points) == 1:
        return points.copy(), np.array([[1.0, 0.0]]), np.array([1.0 if pressure is None else pressure[0]]), 0.0
    s = Stroke(points, pressure=1.0 if pressure is None else pressure)
    n = max(2, int(math.ceil(s.length / max(step, 0.05))) + 1)
    if n > 400_000:
        raise ValueError("stroke exceeds the dab budget")
    xy, tan, _, pr, _ = s.at_distance(np.linspace(0, s.length, n))
    return xy, tan, pr, s.length


def _dab(cx, cy, rx, ry, ang, hardness, w, h):
    """(y0, y1, x0, x1, alpha) of one elliptical dab clipped to the layer, or None."""
    R = max(rx, ry) + 1.5
    x0, x1 = max(0, int(math.floor(cx - R))), min(w, int(math.ceil(cx + R)) + 1)
    y0, y1 = max(0, int(math.floor(cy - R))), min(h, int(math.ceil(cy + R)) + 1)
    if x0 >= x1 or y0 >= y1:
        return None
    dx = np.arange(x0, x1, dtype=np.float32)[None, :] - np.float32(cx)
    dy = np.arange(y0, y1, dtype=np.float32)[:, None] - np.float32(cy)
    c, s = math.cos(ang), math.sin(ang)
    u, v = dx * c + dy * s, -dx * s + dy * c
    # distance from the ellipse edge in pixels (approx.), so the rim is always anti-aliased
    d = np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
    edge = (1.0 - d) * min(rx, ry)
    soft = max(1.0, (1.0 - hardness) * min(rx, ry))
    a = np.clip(edge / soft + 0.5 / soft, 0.0, 1.0)
    if hardness < 0.999:
        a = a * a * (3.0 - 2.0 * a)
    return y0, y1, x0, x1, a


def tooth(width, height, seed=0, paper_height=None):
    """Fine paper tooth in [0,1] with a flat histogram: per-pixel noise, lightly blurred, optionally
    mixed with a `paper.make_paper(...)["height"]` map so the grain follows the sheet."""
    rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, 7919])
    t = rng.random((int(height), int(width)), np.float32)
    t = (t * 4 + np.roll(t, 1, 0) + np.roll(t, -1, 0) + np.roll(t, 1, 1) + np.roll(t, -1, 1)) / 8
    if paper_height is not None:
        ph = np.asarray(paper_height, np.float32)
        t = 0.6 * (t - t.mean()) / (t.std() + 1e-6) + 0.4 * (ph - ph.mean()) / (ph.std() + 1e-6)
    rank = np.empty(t.size, np.float32)
    rank[np.argsort(t, axis=None, kind="stable")] = np.linspace(0, 1, t.size, dtype=np.float32)
    return rank.reshape(t.shape)


def _grain_factor(tex, cov, grain):
    """Paper tooth: light coverage only reaches the high points of the sheet."""
    if grain <= 0 or tex is None:
        return cov
    catch = np.clip((tex - grain * (1.0 - 0.6 * cov)) * 3.0 + 0.5, 0.0, 1.0)
    return cov * catch


def stamp_stroke(layer, points, color=(20, 20, 20), brush_spec=None, pressure=None, size=None, opacity=None,
                 seed=0, texture=None):
    """Paint one stroke on `layer` in place. Returns dict(dabs, length, bbox).

    `points`: XY list. `pressure`: None (taper only), one number, or one value per point.
    `size`: overrides the brush radius. `texture`: HxW paper height in [0,1] for grain.
    """
    b = brush(**brush_spec) if isinstance(brush_spec, dict) else brush(brush_spec or "ink_pen")
    if size is not None:
        b = brush(b["name"], **{**{k: b[k] for k in DEFAULT}, "radius": size})
    if opacity is not None:
        if not 0 <= opacity <= 1:
            raise ValueError("opacity must be in [0,1]")
        b["opacity"] = float(opacity)
    h, w = layer.shape[:2]
    pts, pr = clean_points(points, pressure)
    rgb = np.asarray(color, np.float32) / 255.0
    if rgb.shape != (3,) or np.any((rgb < 0) | (rgb > 1)):
        raise ValueError("color must be three integers in [0,255]")
    rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, zlib.crc32(pts.tobytes())])
    R = b["radius"]
    minor = R * b["aspect"]
    hair = max(0.6, R / math.sqrt(b["bristles"]) * 0.9) if b["bristles"] else 0.0
    step = max(0.35, hair * 0.6 if b["bristles"] else b["spacing"] * max(minor, 0.6))
    xy, tan, pr, length = _resample(pts, pr, step)
    n = len(xy)
    q = np.linspace(0, 1, n) if n > 1 else np.array([0.5])
    if b["taper"] > 0 and n > 2:
        ends = np.minimum(q, 1 - q) * 2
        pr = pr * (1 - b["taper"] + b["taper"] * np.sin(np.clip(ends * 2.2, 0, 1) * math.pi / 2))
    scale = 1.0 - b["size_pressure"] * (1.0 - pr)
    flow = b["flow"] * (1.0 - b["flow_pressure"] * (1.0 - pr))
    base_ang = math.radians(b["angle"])
    angs = np.arctan2(tan[:, 1], tan[:, 0]) + base_ang if b["follow"] else np.full(n, base_ang)
    if b["jitter"] > 0:
        xy = xy + rng.normal(0, b["jitter"] * R * 0.35, xy.shape) * scale[:, None]

    # Dab list: (cx, cy, rx, ry, angle, alpha)
    dabs = []
    if b["bristles"]:
        k = b["bristles"]
        offs = (rng.random(k) * 2 - 1)
        load = 1.0 - b["dryness"] * rng.random(k) * 0.8            # how much paint each hair holds
        phase = rng.random(k) * 50
        normal = np.stack([-tan[:, 1], tan[:, 0]], 1)
        if not b["follow"] and b["aspect"] < 1:                    # fixed flat nib: hairs along the nib axis
            normal = np.broadcast_to([math.cos(base_ang), math.sin(base_ang)], (n, 2))
        travel = q * length
        for i in range(k):
            # each hair skips where it has run dry: smooth noise along the stroke, drier towards the end
            wet = load[i] - b["dryness"] * (0.55 * q + 0.45 * (0.5 + 0.5 * np.sin(travel * 0.06 + phase[i])
                                                                 * np.sin(travel * 0.017 + phase[i] * 1.7)))
            a = np.clip((wet - 0.25) * 4.0, 0, 1) * flow
            c = xy + normal * (offs[i] * R * scale)[:, None]
            for j in np.nonzero(a > 0.02)[0]:
                dabs.append((c[j, 0], c[j, 1], hair, hair, 0.0, float(a[j])))
    else:
        for j in range(n):
            rx = max(0.3, R * scale[j])
            dabs.append((xy[j, 0], xy[j, 1], rx, max(0.3, rx * b["aspect"]), float(angs[j]), float(flow[j])))

    bbox = None
    if b["mode"] == "smudge":
        carried = None
        for cx, cy, rx, ry, ang, a in dabs:
            d = _dab(cx, cy, rx, ry, ang, b["hardness"], w, h)
            if d is None:
                continue
            y0, y1, x0, x1, m = d
            region = layer[y0:y1, x0:x1]
            wsum = float((m * region[..., 3]).sum())
            under = np.zeros(4, np.float32)
            if wsum > 1e-6:
                under[:3] = (region[..., :3] * (m * region[..., 3])[..., None]).sum((0, 1)) / wsum
                under[3] = wsum / max(float(m.sum()), 1e-6)
            carried = under if carried is None else carried * b["smudge"] + under * (1 - b["smudge"])
            k = (m * a * b["opacity"])[..., None]
            if carried[3] > 1e-4:
                tgt_a = carried[3]
                new_a = region[..., 3:4] * (1 - k) + tgt_a * k
                premul = region[..., :3] * region[..., 3:4] * (1 - k) + carried[:3] * tgt_a * k
                region[..., :3] = np.where(new_a > 1e-6, premul / np.maximum(new_a, 1e-6), region[..., :3])
                region[..., 3:4] = new_a
            else:
                region[..., 3:4] *= (1 - k)
            bbox = _grow(bbox, x0, y0, x1, y1)
        return dict(dabs=len(dabs), length=round(float(length), 2), bbox=bbox, brush=b["name"])

    cov = np.zeros((h, w), np.float32)
    for cx, cy, rx, ry, ang, a in dabs:
        d = _dab(cx, cy, rx, ry, ang, b["hardness"], w, h)
        if d is None:
            continue
        y0, y1, x0, x1, m = d
        r = cov[y0:y1, x0:x1]
        if b["buildup"]:
            r += (1.0 - r) * (m * a)
        else:
            np.maximum(r, m * a, out=r)
        bbox = _grow(bbox, x0, y0, x1, y1)
    if bbox is None:
        return dict(dabs=len(dabs), length=round(float(length), 2), bbox=None, brush=b["name"])
    x0, y0, x1, y1 = bbox
    c = cov[y0:y1, x0:x1]
    c = _grain_factor(None if texture is None else texture[y0:y1, x0:x1], c, b["grain"]) * b["opacity"]
    composite(layer[y0:y1, x0:x1], rgb, c, erase=b["mode"] == "erase")
    return dict(dabs=len(dabs), length=round(float(length), 2), bbox=[int(v) for v in bbox], brush=b["name"])


def _grow(bbox, x0, y0, x1, y1):
    return (x0, y0, x1, y1) if bbox is None else (min(bbox[0], x0), min(bbox[1], y0), max(bbox[2], x1), max(bbox[3], y1))


def composite(region, rgb, cov, erase=False):
    """Source-over of a flat colour with coverage `cov` onto a straight-alpha RGBA region, in place."""
    cov = cov[..., None]
    if erase:
        region[..., 3:4] *= (1.0 - cov)
        return
    a0 = region[..., 3:4]
    a1 = cov + a0 * (1.0 - cov)
    region[..., :3] = np.where(a1 > 1e-6, (rgb * cov + region[..., :3] * a0 * (1.0 - cov)) / np.maximum(a1, 1e-6),
                               region[..., :3])
    region[..., 3:4] = a1
