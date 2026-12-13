"""Stage 4, real part: inverse painting - find brush strokes that repaint a target image.

Method: coarse-to-fine greedy stroke placement after Hertzmann 1998 ("Painterly Rendering with
Curved Brush Strokes of Multiple Sizes"), with straight strokes:

1. for each brush radius R (large to small) the target is blurred to that scale;
2. on a grid of spacing R, a cell whose mean error |canvas - blurred target| exceeds `threshold`
   gets one stroke at its worst pixel;
3. the stroke follows the isophote there (perpendicular to the image gradient), its length grows
   with the local flatness, its colour is the blurred target's colour at the start point;
4. a stroke is kept only if it lowers the error (``greedy=True``).

The result is a stroke list (replayable by the qalam / brush stages: x, y, angle, length, radius,
colour) and the painted canvas, with the error before and after.

``curved=True`` uses Hertzmann's full stroke: a polyline that walks along the isophote in steps of
the brush radius, low-pass filtered (``curvature_filter``), stopping where the canvas already matches
the target better than the stroke colour (between ``min_length`` and ``max_length`` steps).

Not done (still prose): differentiable rasterisation, gradient-based stroke optimisation. Numpy + Pillow, deterministic for a seed.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _err(a, b):
    return np.sqrt(((a.astype(np.float64) - b.astype(np.float64)) ** 2).sum(-1))


def _stroke_box(x, y, ang, length, r, w, h):
    dx, dy = math.cos(ang) * length / 2, math.sin(ang) * length / 2
    x0, x1 = sorted((x - dx, x + dx))
    y0, y1 = sorted((y - dy, y + dy))
    return (max(0, int(x0 - r - 1)), max(0, int(y0 - r - 1)), min(w, int(x1 + r + 2)), min(h, int(y1 + r + 2)))


def _draw(canvas, s):
    d = ImageDraw.Draw(canvas)
    if "points" in s:                                        # curved stroke: a polyline with round joins
        c = tuple(int(v) for v in s["color"])
        r = s["radius"]
        pts = [tuple(p) for p in s["points"]]
        if len(pts) > 1:
            d.line(pts, fill=c, width=int(2 * r))
        for px, py in pts:
            d.ellipse([px - r, py - r, px + r, py + r], fill=c)
        return
    dx, dy = math.cos(s["angle"]) * s["length"] / 2, math.sin(s["angle"]) * s["length"] / 2
    c = tuple(int(v) for v in s["color"])
    r = s["radius"]
    p0, p1 = (s["x"] - dx, s["y"] - dy), (s["x"] + dx, s["y"] + dy)
    d.line([p0, p1], fill=c, width=int(2 * r))
    for px, py in (p0, p1):                                   # round caps
        d.ellipse([px - r, py - r, px + r, py + r], fill=c)


def _curve(x0, y0, R, ref, canvas_arr, gx, gy, min_len, max_len, fc):
    """Hertzmann 1998 curved stroke: step R along the isophote (normal to the gradient), keep the turn
    direction, low-pass the direction with fc, stop when the canvas already matches the target better
    than the stroke colour would, or where the image is flat."""
    H, W = ref.shape[:2]
    color = ref[int(y0), int(x0)]
    pts = [(float(x0), float(y0))]
    x, y = float(x0), float(y0)
    pdx = pdy = 0.0
    for i in range(1, max_len):
        ix, iy = int(round(x)), int(round(y))
        if i > min_len:
            here = ref[iy, ix]
            if np.abs(here - canvas_arr[iy, ix]).sum() < np.abs(here - color).sum():
                break
        gxv, gyv = gx[iy, ix], gy[iy, ix]
        if math.hypot(gxv, gyv) < 1e-3:
            break
        dx, dy = -gyv, gxv
        if pdx * dx + pdy * dy < 0:
            dx, dy = -dx, -dy
        dx, dy = fc * dx + (1 - fc) * pdx, fc * dy + (1 - fc) * pdy
        n = math.hypot(dx, dy) or 1.0
        dx, dy = dx / n, dy / n
        x, y = x + R * dx, y + R * dy
        if not (0 <= x <= W - 1 and 0 <= y <= H - 1):
            break
        pts.append((round(x, 2), round(y, 2)))
        pdx, pdy = dx, dy
    return pts, color


def _points_box(pts, r, w, h):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (max(0, int(min(xs) - r - 1)), max(0, int(min(ys) - r - 1)), min(w, int(max(xs) + r + 2)),
            min(h, int(max(ys) + r + 2)))


def paint(target, radii=(16, 8, 4, 2), threshold=24.0, length_factor=3.0, greedy=True, seed=0,
          background=(255, 255, 255), max_strokes=20000, curved=False, min_length=2, max_length=12,
          curvature_filter=1.0):
    """Repaint `target` (PIL image or HxWx3 uint8). Returns dict(strokes, canvas, error_before, error_after,
    per_layer)."""
    tgt = target if isinstance(target, Image.Image) else Image.fromarray(np.asarray(target, np.uint8))
    tgt = tgt.convert("RGB")
    W, H = tgt.size
    canvas = Image.new("RGB", (W, H), background)
    T = np.asarray(tgt)
    rng = np.random.default_rng(seed)
    e0 = float(_err(np.asarray(canvas), T).mean())
    strokes, per_layer = [], []
    for R in radii:
        ref_img = tgt.filter(ImageFilter.GaussianBlur(R / 2))
        ref = np.asarray(ref_img).astype(np.float64)
        lum = ref @ np.array([.299, .587, .114])
        gy, gx = np.gradient(lum)
        C = np.asarray(canvas)
        E = _err(C, ref)
        cells = [(y, x) for y in range(0, H, R) for x in range(0, W, R)]
        rng.shuffle(cells)
        kept = 0
        for (cy, cx) in cells:
            if len(strokes) >= max_strokes:
                break
            blk = E[cy:cy + R, cx:cx + R]
            if blk.size == 0 or blk.mean() <= threshold:
                continue
            iy, ix = np.unravel_index(int(np.argmax(blk)), blk.shape)
            y, x = cy + iy, cx + ix
            if curved:
                pts, col = _curve(x, y, R, ref, np.asarray(canvas).astype(np.float64), gx, gy,
                                  min_length, max_length, curvature_filter)
                s = dict(points=[list(p) for p in pts], radius=R / 2, color=[int(v) for v in col])
                box = _points_box(pts, s["radius"], W, H)
            else:
                g = math.hypot(gx[y, x], gy[y, x])
                ang = math.atan2(gy[y, x], gx[y, x]) + math.pi / 2       # along the isophote
                length = R * length_factor / (1.0 + g / 8.0)
                s = dict(x=float(x), y=float(y), angle=round(ang, 4), length=round(max(length, R * .5), 2),
                         radius=R / 2, color=[int(v) for v in ref[y, x]])
                box = _stroke_box(s["x"], s["y"], s["angle"], s["length"], s["radius"], W, H)
            if greedy:
                before = canvas.crop(box)
                old = _err(np.asarray(before), T[box[1]:box[3], box[0]:box[2]]).sum()
                _draw(canvas, s)
                new = _err(np.asarray(canvas.crop(box)), T[box[1]:box[3], box[0]:box[2]]).sum()
                if new >= old:
                    canvas.paste(before, box[:2])
                    continue
            else:
                _draw(canvas, s)
            strokes.append(s)
            kept += 1
            C2 = np.asarray(canvas.crop(box))
            E[box[1]:box[3], box[0]:box[2]] = _err(C2, ref[box[1]:box[3], box[0]:box[2]])
        per_layer.append(dict(radius=R, strokes=kept))
    e1 = float(_err(np.asarray(canvas), T).mean())
    return dict(strokes=strokes, canvas=canvas, error_before=round(e0, 3), error_after=round(e1, 3),
                per_layer=per_layer, method="greedy coarse-to-fine (Hertzmann 1998, %s strokes)" % ("curved" if curved else "straight"))


def replay(strokes, size, background=(255, 255, 255), upto=None):
    """Draw the first `upto` strokes again on a fresh canvas (for a time-lapse of the painting)."""
    c = Image.new("RGB", size, background)
    for s in strokes[:upto]:
        _draw(c, s)
    return c


def paint_curved(target, radii=(16, 8, 4, 2), threshold=24.0, min_len=2, max_len=12,
                 curvature=0.7, greedy=True, seed=0, background=(255, 255, 255),
                 max_strokes=20000):
    """Pro-compatible entry point for the shared curved-stroke painter."""
    return paint(target, radii=radii, threshold=threshold, greedy=greedy, seed=seed,
                 background=background, max_strokes=max_strokes, curved=True,
                 min_length=min_len, max_length=max_len, curvature_filter=curvature)
