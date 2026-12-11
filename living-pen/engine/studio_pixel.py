"""Pixel-by-pixel drawing studio for the Living Pen engine.

Re-implements the *ideas* of kosif-studio (``teach/repos/kosif-studio.md``
— owner repo, **no licence declared**, private) written from scratch, no code copied:
a deterministic pixel canvas, painter-reveal orders, palette-
quantised fill, ordered dithering, onion-skin frame diff, and a CIE76
Delta-E check for pixel-exactness. No code or pixels are copied from the
source repository; every parameter below is our own choice.

Ideas taken (lesson rules):
- rule 1: reveal orders — sweep / grow / rise / down / left / right /
  sparkle — the order a painter lays pixels down is part of the scene.
- rule 2: three stages — block-in, refine, final touches ordered by
  visible difference; the final canvas must match the target pixel for
  pixel, or the failure is declared.
- rule 3: drawing starts on a transparent canvas at the target's own
  resolution, never resampled.
- rule 4: visible difference is measured by Delta-E in CIE Lab, not by
  raw RGB sums.

Related engine modules (not duplicated): ``pixel_fx.py`` does whole-image
dither/quantise/pixelate transforms; this module is canvas-level — pixel
runs, frame-to-frame onion skin, and reveal-ordered painting.

Run:  PYTHONPATH=engine python3 engine/studio_pixel.py
Output: engine/studio_pixel_demo.png + a report line.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image

REVEAL_ORDERS = ("sweep", "grow", "rise", "down", "left", "right", "sparkle")

# 4x4 Bayer threshold matrix (our own values, standard ordered-dither
# layout), scaled to 0..1.
_BAYER_4 = np.array(
    [[0, 8, 2, 10],
     [12, 4, 14, 6],
     [3, 11, 1, 9],
     [15, 7, 13, 5]], dtype=np.float64) / 16.0


def _check_color(color):
    if (not isinstance(color, (tuple, list)) or len(color) not in (3, 4)
            or any(not isinstance(c, int) or c < 0 or c > 255 for c in color)):
        raise ValueError("color must be 3 or 4 ints in 0..255, got %r" % (color,))
    return tuple(color)


class PixelCanvas:
    """A deterministic RGBA pixel canvas at a fixed resolution."""

    def __init__(self, width, height, background=(0, 0, 0, 0)):
        if not isinstance(width, int) or not isinstance(height, int) \
                or width < 1 or height < 1:
            raise ValueError("width/height must be positive ints")
        self.width = width
        self.height = height
        self.pixels = np.zeros((height, width, 4), dtype=np.uint8)
        self.pixels[:, :] = _check_color(background)

    def set_pixel(self, x, y, color):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("pixel (%d, %d) outside %dx%d canvas"
                             % (x, y, self.width, self.height))
        self.pixels[y, x] = _check_color(color)

    def get_pixel(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("pixel (%d, %d) outside %dx%d canvas"
                             % (x, y, self.width, self.height))
        return tuple(int(c) for c in self.pixels[y, x])

    def set_run(self, x0, y, x1, color):
        """Paint one horizontal run of pixels, x0..x1 inclusive."""
        if not isinstance(y, int) or not (0 <= y < self.height):
            raise ValueError("row %r outside canvas" % (y,))
        if x0 > x1:
            x0, x1 = x1, x0
        x0 = max(0, x0)
        x1 = min(self.width - 1, x1)
        self.pixels[y, x0:x1 + 1] = _check_color(color)
        return x1 - x0 + 1

    def fill_rect(self, x0, y0, x1, y1, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.width - 1, x1), min(self.height - 1, y1)
        self.pixels[y0:y1 + 1, x0:x1 + 1] = _check_color(color)
        return (x1 - x0 + 1) * (y1 - y0 + 1)

    def to_image(self):
        return Image.fromarray(self.pixels, mode="RGBA")

    def save(self, path):
        self.to_image().save(path)
        return path

    def pixel_count(self):
        return self.width * self.height

    def opaque_count(self):
        return int(np.count_nonzero(self.pixels[:, :, 3]))


def reveal_order(width, height, order="sweep", origin=None, seed=0):
    """Order in which a painter lays pixels down (lesson rule 1).

    Returns a flat index array (row-major) sorted by the reveal key.
    ``origin`` is the (x, y) growth centre for ``grow``.
    """
    if order not in REVEAL_ORDERS:
        raise ValueError("unknown reveal order %r; use one of %s"
                         % (order, REVEAL_ORDERS))
    if width < 1 or height < 1:
        raise ValueError("width/height must be positive ints")
    rng = np.random.default_rng(seed)
    idx = np.arange(width * height, dtype=np.int64)
    y, x = idx // width, idx % width
    jitter = rng.random(idx.size)
    if order == "sparkle":
        key = jitter
    elif order == "grow":
        ox, oy = origin if origin is not None else (width / 2.0, height / 2.0)
        key = np.hypot(x - ox, y - oy) + jitter * 9.0
    elif order == "rise":
        key = -y + jitter * 7.0
    elif order == "down":
        key = y + jitter * 7.0
    elif order == "right":
        key = x + jitter * 7.0
    elif order == "left":
        key = -x + jitter * 7.0
    else:  # sweep: horizontal brush strokes, back and forth
        band_h = 7
        band = y // band_h
        xx = np.where(band % 2 == 0, x, width - 1 - x)
        key = band * (width + 64.0) + xx + jitter * 26.0
    return idx[np.argsort(key, kind="stable")]


def nearest_palette_color(rgb, palette):
    """Nearest palette entry to an RGB colour (Euclidean in RGB)."""
    arr = np.asarray(palette, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[1] != 3:
        raise ValueError("palette must be a list of (r, g, b) triples")
    target = np.asarray(rgb, dtype=np.float64)
    dist = np.sum((arr - target) ** 2, axis=1)
    return tuple(int(c) for c in palette[int(np.argmin(dist))])


def palette_quantised_fill(canvas, x0, y0, x1, y1, target_rgb, palette,
                           dither=False):
    """Fill a rect with the palette colour nearest ``target_rgb``.

    With ``dither=True`` an ordered 4x4 Bayer threshold mixes the two
    nearest palette colours so the average matches the target better.
    Returns the number of pixels painted.
    """
    if not isinstance(canvas, PixelCanvas):
        raise ValueError("canvas must be a PixelCanvas")
    if not palette or len(palette) < 1:
        raise ValueError("palette must not be empty")
    palette = [_check_color(c)[:3] for c in palette]
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(canvas.width - 1, x1), min(canvas.height - 1, y1)
    if not dither:
        color = nearest_palette_color(target_rgb, palette) + (255,)
        return canvas.fill_rect(x0, y0, x1, y1, color)
    # Dithered: per pixel choose between the two nearest palette colours.
    arr = np.asarray(palette, dtype=np.float64)
    target = np.asarray(target_rgb, dtype=np.float64)
    dist = np.sum((arr - target) ** 2, axis=1)
    order = np.argsort(dist, kind="stable")
    c_near = np.asarray(palette[order[0]], dtype=np.float64)
    c_far = np.asarray(palette[order[1]], dtype=np.float64) \
        if len(palette) > 1 else c_near
    # Fraction of the near colour that best matches the target.
    denom = float(np.sum((c_near - c_far) ** 2))
    frac = 1.0 if denom == 0 else float(
        np.clip(np.sum((target - c_far) * (c_near - c_far)) / denom, 0, 1))
    region = canvas.pixels[y0:y1 + 1, x0:x1 + 1]
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    thresh = _BAYER_4[yy % 4, xx % 4]
    use_near = thresh < frac
    region[use_near] = np.append(c_near, 255).astype(np.uint8)
    region[~use_near] = np.append(c_far, 255).astype(np.uint8)
    return int(region.shape[0] * region.shape[1])


def onion_skin_diff(prev, cur):
    """Compare two canvases of the same size (lesson: frame diff).

    Returns ``(changed_count, changed_mask, ghost_image)`` where the
    ghost is the current frame with the previous frame blended in at
    low alpha, so a painter sees where the drawing moved.
    """
    if not isinstance(prev, PixelCanvas) or not isinstance(cur, PixelCanvas):
        raise ValueError("both frames must be PixelCanvas")
    if prev.width != cur.width or prev.height != cur.height:
        raise ValueError("frames must be the same size")
    mask = np.any(prev.pixels != cur.pixels, axis=2)
    changed = int(np.count_nonzero(mask))
    ghost = cur.pixels.astype(np.float64).copy()
    ghost[..., :3] = (0.75 * cur.pixels[..., :3].astype(np.float64)
                      + 0.25 * prev.pixels[..., :3].astype(np.float64))
    ghost[..., 3] = np.maximum(cur.pixels[..., 3], prev.pixels[..., 3])
    return changed, mask, Image.fromarray(
        np.clip(ghost, 0, 255).astype(np.uint8), mode="RGBA")


def _rgb_to_lab(rgb):
    """sRGB -> CIE Lab (D65), simplified CIE76 path (lesson rule 4)."""
    r, g, b = (c / 255.0 for c in rgb)
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = lin(r), lin(g), lin(b)
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = (r * 0.2126 + g * 0.7152 + b * 0.0722) / 1.0
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883
    def f(t):
        return t ** (1.0 / 3.0) if t > 0.008856 else 7.787 * t + 16.0 / 116.0
    fx, fy, fz = f(x), f(y), f(z)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))


def delta_e(rgb_a, rgb_b):
    """CIE76 Delta-E between two RGB colours (perceptual difference)."""
    la = _rgb_to_lab(_check_color(rgb_a)[:3])
    lb = _rgb_to_lab(_check_color(rgb_b)[:3])
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(la, lb)))


def exact_match(canvas, target_image):
    """Pixel-for-pixel comparison with a target PIL image (rule 2).

    Returns ``(identical, differing_pixels, max_delta_e)``.
    """
    if not isinstance(canvas, PixelCanvas):
        raise ValueError("canvas must be a PixelCanvas")
    target = np.asarray(target_image.convert("RGBA"))
    if target.shape != canvas.pixels.shape:
        raise ValueError("target %s does not match canvas %s"
                         % (target.shape, canvas.pixels.shape))
    diff = np.any(target != canvas.pixels, axis=2)
    differing = int(np.count_nonzero(diff))
    max_de = 0.0
    if differing:
        ys, xs = np.nonzero(diff)
        for y, x in list(zip(ys, xs))[:2000]:
            de = delta_e(tuple(canvas.pixels[y, x][:3]),
                         tuple(target[y, x][:3]))
            max_de = max(max_de, de)
    return differing == 0, differing, max_de


def _demo():
    w, h = 96, 64
    canvas = PixelCanvas(w, h)
    sky = (122, 187, 218)
    sun = (252, 210, 99)
    ground = (63, 108, 55)
    canvas.fill_rect(0, 0, w - 1, 39, sky + (255,))
    canvas.fill_rect(0, 40, w - 1, h - 1, ground + (255,))
    canvas.fill_rect(60, 8, 84, 32, sun + (255,))
    # Reveal orders: every order must visit every pixel exactly once.
    for order in REVEAL_ORDERS:
        seq = reveal_order(w, h, order, seed=3)
        assert len(seq) == w * h and len(set(seq.tolist())) == w * h, order
    # Palette-quantised fill + dither on a second canvas.
    palette = [(67, 108, 149), (92, 144, 181), (252, 210, 99),
               (122, 187, 218), (63, 108, 55)]
    canvas2 = PixelCanvas(w, h)
    n = palette_quantised_fill(canvas2, 0, 0, w - 1, 39, (120, 185, 215),
                               palette, dither=True)
    assert n == w * 40
    assert canvas2.get_pixel(0, 0)[:3] in palette
    # Onion-skin diff between the two frames.
    changed, mask, ghost = onion_skin_diff(canvas, canvas2)
    assert changed > 0 and mask.shape == (h, w)
    # Delta-E: same colour is 0, sky vs ground is large.
    assert delta_e(sky, sky) == 0.0
    assert delta_e(sky, ground) > 12.0
    # Exact match: canvas matches an image built from itself.
    identical, differing, max_de = exact_match(canvas, canvas.to_image())
    assert identical and differing == 0 and max_de == 0.0
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "studio_pixel_demo.png")
    canvas.save(out)
    print("picture: %dx%d, %d pixels, opaque %d"
          % (w, h, canvas.pixel_count(), canvas.opaque_count()))
    print("reveal orders: %s OK" % "/".join(REVEAL_ORDERS))
    print("quantised fill: %d pixels, dithered, palette colour at (0,0): %s"
          % (n, canvas2.get_pixel(0, 0)[:3]))
    print("onion-skin diff: %d pixels changed between frames" % changed)
    print("delta_e sky/ground: %.2f; exact match vs self: %s" % (
        delta_e(sky, ground), identical))
    print("saved: %s" % out)
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(_demo())
