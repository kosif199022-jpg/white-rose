#!/usr/bin/env python3
"""Lemo-Opuscar ink-wash demo — original code written for the Living Pen lesson.

Applies the Chinese Ink Wash style ideas (as reworded in
``teach/repos/lemo-opuscar.md``) to a code-drawn landscape, using only
Pillow + NumPy: warm rice paper, five ink tones, a dry-brush stroke with
flying white, mist bands, and one vermilion seal.

No code or pixels are copied from the source repository; every number
below is our own choice, implementing the *ideas* of the style prompt.

Run:  python3 lemo_opuscar_demo.py
Output: lemo_opuscar_demo.png (960x540) next to this file.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lemo_opuscar_demo.png")

W, H = 960, 540
PAPER = (242, 236, 222)          # warm rice paper
VERMILION = (176, 46, 34)        # the one red: seal only
# Five ink tones, as opacities over paper (our own values, same idea):
TONES = {"qing": 0.16, "dan": 0.34, "zhong": 0.60, "nong": 0.82, "jiao": 0.96}
INK = (19, 17, 16)               # warm near-black


def rice_paper(rng):
    """Procedural paper: warm base + cloud mottling + fibres + grain."""
    base = np.zeros((H, W, 3), dtype=np.float64)
    base[:] = PAPER
    # cloud mottling: a few large soft blobs
    mott = np.zeros((H, W), dtype=np.float64)
    for _ in range(24):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(60, 220)
        yy, xx = np.mgrid[0:H, 0:W]
        d2 = ((xx - cx) / r) ** 2 + ((yy - cy) / r) ** 2
        mott += np.exp(-d2) * rng.uniform(-0.07, 0.07)
    # fibres: short light streaks
    fib = np.zeros((H, W), dtype=np.float64)
    for _ in range(900):
        x, y = rng.uniform(0, W - 20), rng.uniform(0, H)
        ln = rng.uniform(4, 18)
        ang = rng.uniform(0, math.pi)
        x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang)
        steps = max(2, int(ln))
        for i in range(steps):
            xi = int(x + (x2 - x) * i / steps)
            yi = int(y + (y2 - y) * i / steps)
            if 0 <= xi < W and 0 <= yi < H:
                fib[yi, xi] += rng.uniform(0.01, 0.03)
    grain = rng.normal(0, 0.012, (H, W))
    paper = base + (mott + fib + grain)[..., None] * 255.0
    # light vignette
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1.0 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    paper *= vig[..., None]
    return np.clip(paper, 0, 255).astype(np.uint8)


def multiply_ink(img_arr, mask, tone):
    """Paint ink onto the paper array: ink colour multiplied by opacity."""
    a = (mask * TONES[tone])[..., None]
    ink = np.array(INK, dtype=np.float64)
    return img_arr * (1 - a) + ink * a


def soft_polygon_mask(points, blur=6):
    """A jittered soft mass: polygon on black, blurred — never a flat fill."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.polygon(points, fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float64) / 255.0


def brush_stroke(draw, pts, width, tone, rng, dry=0.0):
    """One loaded brush stroke along pts: width follows pressure, bristle
    breaks (flying white) appear when dry > 0. Drawn as overlapping discs
    so the stroke has a real body, not a polyline."""
    n = len(pts)
    for i in range(n - 1):
        t = i / max(1, n - 1)
        # pressure: thick middle, tapered ends
        w = width * (0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.15)))
        # flying white: long-scale noise breaks the stroke
        if dry > 0 and rng.random() < dry * 0.55:
            continue
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        col = tuple(int(INK[c] * (1 - TONES[tone]) + PAPER[c] * TONES[tone])
                    for c in range(3))
        # draw segment as a thick line with round caps via discs
        draw.line([x0, y0, x1, y1], fill=col, width=max(1, int(w)))
        r = max(1, int(w / 2))
        draw.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=col)


def main():
    rng = np.random.default_rng(20261204)
    img = rice_paper(rng)
    draw_img = Image.fromarray(img)
    d = ImageDraw.Draw(draw_img, "RGBA")

    # --- far mountains: clear tone, dissolving downward into mist ---
    far = [(0, 300), (140, 190), (260, 260), (420, 170), (560, 270),
           (700, 200), (860, 280), (960, 230), (960, 540), (0, 540)]
    img = multiply_ink(np.asarray(draw_img), soft_polygon_mask(far, 10), "qing")
    draw_img = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(draw_img, "RGBA")

    # --- mist band: blank paper left between ranges ---
    mist = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mist)
    md.rectangle([0, 300, W, 350], fill=200)
    mist = np.asarray(mist.filter(ImageFilter.GaussianBlur(14)), dtype=np.float64) / 255.0
    img = np.asarray(draw_img)
    img = img * (1 - mist[..., None] * 0.85) + np.array(PAPER) * (mist[..., None] * 0.85)
    draw_img = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(draw_img, "RGBA")

    # --- near mountains: light + heavy tones, one loaded ridge stroke ---
    near = [(0, 420), (180, 300), (330, 380), (520, 290), (700, 390),
            (880, 320), (960, 380), (960, 540), (0, 540)]
    img = multiply_ink(np.asarray(draw_img), soft_polygon_mask(near, 8), "dan")
    draw_img = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(draw_img, "RGBA")
    ridge = [(x, 300 + 55 * math.sin(x / 130.0) + 20 * math.sin(x / 47.0))
             for x in range(0, 961, 12)]
    brush_stroke(d, ridge, 9, "nong", rng, dry=0.15)

    # --- the decisive stroke: one dry flying-white cut across the water ---
    cut = [(x, 470 - 60 * math.sin(x / 300.0)) for x in range(60, 900, 10)]
    brush_stroke(d, cut, 16, "jiao", rng, dry=0.65)

    # --- a tiny xieyi figure: one pale mass + two strokes, in the blank ---
    d.ellipse([430, 400, 470, 430], fill=(19, 17, 16, int(255 * TONES["dan"])))
    brush_stroke(d, [(450, 400), (448, 372), (452, 350)], 5, "nong", rng)
    brush_stroke(d, [(438, 408), (420, 424), (404, 430)], 4, "zhong", rng)

    # --- moss dots on the near range ---
    for _ in range(60):
        x = rng.uniform(40, 920)
        y = 330 + rng.uniform(0, 90) * (1 - abs(x - 480) / 700)
        r = rng.uniform(1.5, 3.5)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(19, 17, 16, int(255 * TONES["jiao"])))

    # --- the vermilion seal: the only red in the frame ---
    d.rectangle([880, 60, 920, 100], fill=VERMILION + (255,))
    d.rectangle([888, 68, 912, 92], outline=(242, 236, 222, 255), width=2)

    draw_img.save(OUT)
    print("wrote", OUT, draw_img.size, draw_img.mode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
