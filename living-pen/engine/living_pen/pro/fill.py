"""Bucket fill that respects line art (with gap closing), and gradients.

`flood_mask` works on any HxWx3/4 image: the region is every pixel connected to the seed whose
colour is within `tolerance` of the seed's colour. `gap` closes small breaks in the line art
(the region is shrunk by `gap` pixels before the flood, then grown back), and `grow` pushes the
fill a little under the lines so no light halo is left.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _morph(mask, r, grow):
    if r <= 0:
        return mask
    img = Image.fromarray(mask.astype(np.uint8) * 255)
    f = ImageFilter.MaxFilter if grow else ImageFilter.MinFilter
    return np.asarray(img.filter(f(2 * int(r) + 1))) > 127


def flood_mask(image, seed, tolerance=24.0, gap=0, grow=1):
    """Boolean HxW mask of the region to fill. `image`: HxWx3 or HxWx4 array (uint8 or float 0..1).
    `seed`: (x, y). `tolerance`: colour distance in 0..255 units (RGBA Euclidean)."""
    a = np.asarray(image)
    if a.ndim != 3 or a.shape[2] not in (3, 4):
        raise ValueError("image must be HxWx3 or HxWx4")
    a = a.astype(np.float32) * (255.0 if a.dtype != np.uint8 else 1.0)
    h, w = a.shape[:2]
    x, y = int(round(seed[0])), int(round(seed[1]))
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError("seed outside the image")
    if not (0 <= gap <= 32 and 0 <= grow <= 32 and 0 <= tolerance <= 442):
        raise ValueError("gap/grow must be in 0..32 and tolerance in 0..442")
    similar = np.sqrt(((a - a[y, x]) ** 2).sum(-1)) <= tolerance
    walk = _morph(similar, gap, grow=False)
    if not walk[y, x]:                       # the seed sits in a channel narrower than the gap
        walk = similar
        gap = 0
    img = Image.fromarray(walk.astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(img, (x, y), 128)
    region = np.asarray(img) == 128
    if gap:
        region = _morph(region, gap, grow=True) & similar
    if grow:
        region = _morph(region, grow, grow=True)
    return region


def gradient(width, height, start, end, colors, kind="linear"):
    """HxWx4 float RGBA gradient. `colors`: 2..8 RGB or RGBA stops, evenly spaced from start to end.
    kind "linear" (along start->end) or "radial" (centre start, radius |end-start|)."""
    stops = np.asarray(colors, np.float32)
    if stops.ndim != 2 or not 2 <= len(stops) <= 8 or stops.shape[1] not in (3, 4):
        raise ValueError("colors must be 2..8 RGB or RGBA stops")
    if stops.shape[1] == 3:
        stops = np.c_[stops, np.full(len(stops), 255, np.float32)]
    stops = stops / 255.0
    x0, y0, x1, y1 = map(float, (*start, *end))
    yy, xx = np.mgrid[0:int(height), 0:int(width)].astype(np.float32)
    d2 = (x1 - x0) ** 2 + (y1 - y0) ** 2
    if d2 < 1e-9:
        raise ValueError("gradient start and end must differ")
    if kind == "linear":
        t = ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / d2
    elif kind == "radial":
        t = np.sqrt(((xx - x0) ** 2 + (yy - y0) ** 2) / d2)
    else:
        raise ValueError("kind must be linear or radial")
    t = np.clip(t, 0, 1) * (len(stops) - 1)
    i = np.minimum(t.astype(int), len(stops) - 2)
    f = (t - i)[..., None]
    return stops[i] * (1 - f) + stops[i + 1] * f
