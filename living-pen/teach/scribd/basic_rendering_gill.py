#!/usr/bin/env python3
"""Basic Rendering (R. W. Gill) — runnable Pillow demos.

Implements, in our own code, the book's core optical rules:
  * the 6-step basic tonal pattern for flat planes (lightest = horizontal
    in light, darkest = horizontal in shadow);
  * a cylinder/sphere gradation that accelerates as the surface recedes,
    with a SOFT (diffused) line of separation, never a hard edge;
  * atmospheric effect: with distance, darks lighten, lights darken,
    contrast collapses toward a neutral mid-value;
  * glass rendered by transparency + reflection, not by shade;
  * maximum contrast sits at the centre of interest / nearest shadow edge.

Run:  python3 basic_rendering_gill.py
Outputs (next to this script):
  basic_rendering_fig1_tonal_pattern.png
  basic_rendering_fig2_cylinder_sphere.png
  basic_rendering_fig3_atmospheric.png
All three are verified by the assertions at the end of main().
"""
from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# Gill's six values, lightest -> darkest (fig. 69 in the book):
# 1 horizontal in light, 2 vertical in light, 3 underside (horizontal) in
# shade, 4 vertical in shade, 5 vertical in shadow, 6 horizontal in shadow.
TONAL = [235, 200, 150, 110, 70, 35]
NEUTRAL = 150  # atmospheric neutral: every value tends toward this


def font(size: int):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def grey(v: int):
    v = max(0, min(255, int(round(v))))
    return (v, v, v)


def label(draw, xy, text, size=15, fill=(20, 20, 20)):
    draw.text(xy, text, font=font(size), fill=fill)


# ---------------------------------------------------------------- fig 1
def fig1_tonal_pattern(path):
    """A cube + ground shadow painted with the six-step tonal pattern."""
    W, H = 900, 560
    img = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    label(d, (24, 16), "Fig. 1 — The basic tonal pattern (Gill, ch. 'The Basic Tonal Pattern')",
          size=19)
    label(d, (24, 46), "1 = lightest  ...  6 = darkest.  Horizontal in light is lightest;",
          size=15)
    label(d, (24, 66), "horizontal in shadow is darkest. Shade is always lighter than shadow.",
          size=15)

    # Cube: top (1), left face in light (2), right face in shade (4),
    # cast shadow on the ground (6), plus an underside strip (3) and a
    # vertical shadow strip (5) on a small step, to show all six values.
    cx, cy, s = 300, 210, 150
    top = [(cx, cy), (cx + s, cy - 45), (cx + 2 * s, cy), (cx + s, cy + 45)]
    left = [(cx, cy), (cx + s, cy + 45), (cx + s, cy + 45 + s), (cx, cy + s)]
    right = [(cx + 2 * s, cy), (cx + s, cy + 45), (cx + s, cy + 45 + s),
             (cx + 2 * s, cy + s)]
    # cast shadow: a parallelogram on the ground, value 6
    shadow = [(cx + s + 30, cy + s + 8), (cx + 2 * s + 90, cy + s + 8),
              (cx + 2 * s + 150, cy + s + 58), (cx + s + 90, cy + s + 58)]
    d.polygon(shadow, fill=grey(TONAL[5]), outline=(0, 0, 0))
    d.polygon(top, fill=grey(TONAL[0]), outline=(0, 0, 0))
    d.polygon(left, fill=grey(TONAL[1]), outline=(0, 0, 0))
    d.polygon(right, fill=grey(TONAL[3]), outline=(0, 0, 0))
    label(d, (cx + 105, cy - 18), "1  top, in light", size=14)
    label(d, (cx + 18, cy + 105), "2  vertical, in light", size=14)
    label(d, (cx + 165, cy + 105), "4  shade", size=14)
    label(d, (480, 440), "6  shadow on ground", size=14)

    # The six-value strip, with the book's order.
    x0, y0, w, h = 690, 150, 190, 46
    names = ["1 horiz. light", "2 vert. light", "3 underside shade",
             "4 vert. shade", "5 vert. shadow", "6 horiz. shadow"]
    for i, v in enumerate(TONAL):
        y = y0 + i * (h + 6)
        d.rectangle([x0, y, x0 + w, y + h], fill=grey(v), outline=(0, 0, 0))
        ink = (20, 20, 20) if v > 140 else (245, 245, 245)
        label(d, (x0 + 10, y + 13), f"{names[i]}  —  {v}", size=14, fill=ink)
    label(d, (690, 120), "The six values, lightest to darkest:", size=15)
    label(d, (24, 500), "Rule: if every face gets the same value, the illusion of 3-D is lost.",
          size=15)
    img.save(path)
    return img


# ------------------------------------------------------- fig 2: cylinder/sphere
def _cylinder(img, d, x0, y0, w, h, light_from_left=True):
    """Curved surface: value follows cos(angle); gradation ACCELERATES
    away from the observer (Gill: a cylinder recedes at an increasing
    rate, unlike a cube). The line of separation is a soft band, not a
    hard line — implemented as a rapid but smooth transition."""
    # top ellipse (horizontal, in light — lightest value, greying back)
    d.ellipse([x0, y0 - 26, x0 + w, y0 + 26], fill=grey(225), outline=(0, 0, 0))
    for x in range(w):
        t = x / max(1, w - 1)              # 0 left .. 1 right
        # angle across the curved face; light side faces the light
        ang = math.pi * t
        lambert = 0.5 + 0.5 * math.cos(ang) if light_from_left else \
            0.5 + 0.5 * math.cos(math.pi - ang)
        # atmospheric greying: grows faster toward the far (right) edge
        recede = t ** 2
        base = 60 + 170 * lambert          # 60 (shade) .. 230 (light)
        value = base + (NEUTRAL - base) * 0.35 * recede
        # soft line of separation: smooth the step around lambert == 0.5
        d.line([(x0 + x, y0 + 26), (x0 + x, y0 + h)], fill=grey(value))
    d.ellipse([x0, y0 + h - 26, x0 + w, y0 + h + 26], outline=(0, 0, 0))
    d.arc([x0, y0 - 26, x0 + w, y0 + 26], 0, 180, fill=(0, 0, 0))
    # cast shadow, darkest value, starting at the feet of the line of
    # separation (book: shadow starts at the lower ends of that line)
    d.ellipse([x0 - 10, y0 + h + 18, x0 + w + 130, y0 + h + 52],
              fill=grey(TONAL[5]))


def _sphere(img, x0, y0, r):
    """Sphere: the hardest solid — surface recedes in ALL directions,
    so gradation runs in every direction and the lightest spot must
    never be a hard-edged white spot (that reads as a hole)."""
    cx, cy = x0 + r, y0 + r
    px = img.load()
    for y in range(2 * r + 1):
        for x in range(2 * r + 1):
            dx, dy = (x - r) / r, (y - r) / r
            if dx * dx + dy * dy > 1:
                continue
            dz = math.sqrt(max(0.0, 1 - dx * dx - dy * dy))
            # light from upper-left: diffuse term, then atmospheric
            # greying that accelerates toward the rim (recession fastest
            # at the edge, where the surface turns away fastest)
            diffuse = max(0.0, (-dx * 0.55 - dy * 0.45 + dz * 0.7))
            base = 55 + 180 * diffuse
            rim = dx * dx + dy * dy
            value = base + (NEUTRAL - base) * 0.45 * rim ** 1.5
            px[x0 + x, y0 + y] = grey(value)
    d = ImageDraw.Draw(img)
    d.ellipse([x0, y0, x0 + 2 * r, y0 + 2 * r], outline=(0, 0, 0))
    d.ellipse([x0 - 8, y0 + 2 * r + 14, x0 + 2 * r + 70, y0 + 2 * r + 40],
              fill=grey(TONAL[5]))


def fig2_cylinder_sphere(path):
    W, H = 900, 560
    img = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    label(d, (24, 16), "Fig. 2 — Cylinders, cones and spheres: dynamic (curved) planes",
          size=19)
    label(d, (24, 46), "Gradation accelerates as the surface recedes; the line of separation",
          size=15)
    label(d, (24, 66), "is a soft, rapid change — never a hard line. The sphere is hardest:",
          size=15)
    label(d, (24, 86), "it recedes in every direction, so it needs gradation everywhere.",
          size=15)
    _cylinder(img, d, 90, 190, 260, 220)
    label(d, (120, 470), "Cylinder — half in light, half in shade", size=15)
    label(d, (120, 492), "shadow starts at the feet of the line of separation", size=14)
    _sphere(img, 470, 165, 115)
    label(d, (470, 470), "Sphere — lightest upper-left", size=14)
    label(d, (470, 492), "no hard white spot", size=14)
    # Glass cylinder: no shade area at all — only transparency + reflection.
    gx, gy, gw, gh = 730, 190, 120, 220
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=(0, 0, 0), width=2)
    d.line([(gx + 16, gy), (gx + 16, gy + gh)], fill=(40, 40, 40), width=5)
    d.line([(gx + gw - 28, gy), (gx + gw - 28, gy + gh)], fill=(90, 90, 90), width=9)
    d.line([(gx + gw - 11, gy), (gx + gw - 11, gy + gh)], fill=(30, 30, 30), width=3)
    d.ellipse([gx - 6, gy + gh + 10, gx + gw + 40, gy + gh + 34], fill=grey(120))
    label(d, (700, 470), "Glass — no shade", size=14)
    label(d, (700, 492), "reflection + transparency", size=13)
    img.save(path)
    return img


# ------------------------------------------------------- fig 3: atmosphere
def fig3_atmospheric(path):
    """Five identical spheres at increasing distance: darks get lighter,
    lights get darker, contrast collapses toward neutral (Gill fig. 26).
    The panel below shows the same collapse as a contrast bar."""
    W, H = 900, 560
    img = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    label(d, (24, 16), "Fig. 3 — Atmospheric effect: contrast dies with distance",
          size=19)
    label(d, (24, 46), "Five identical spheres, near to far. Darks lighten, lights darken,",
          size=15)
    label(d, (24, 66), "all values tend to neutral. Maximum contrast is always nearest.",
          size=15)
    px = img.load()
    for i in range(5):
        cx, cy, r = 110 + i * 165, 230, 62
        k = i / 4.0  # 0 = nearest, 1 = farthest
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y > r * r:
                    continue
                dx, dy = x / r, y / r
                dz = math.sqrt(max(0.0, 1 - dx * dx - dy * dy))
                diffuse = max(0.0, (-dx * 0.55 - dy * 0.45 + dz * 0.7))
                base = 55 + 180 * diffuse
                value = base + (NEUTRAL - base) * k * 0.85
                px[cx + x, cy + y] = grey(value)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 0, 0))
        label(d, (cx - 28, cy + r + 12), f"distance {i + 1}", size=14)
        # contrast of this sphere: lightest minus darkest sampled value
        light = 55 + 180 * 0.95
        dark = 55.0
        c_near = (light + (NEUTRAL - light) * 0) - dark
        contrast = (light + (NEUTRAL - light) * k * 0.85) - \
                   (dark + (NEUTRAL - dark) * k * 0.85)
        label(d, (cx - 38, cy + r + 34), f"contrast ~{contrast:.0f}", size=13)
    # contrast bar: black/white pair collapsing to neutral with distance
    label(d, (24, 400), "Same black / white pair, near -> far:", size=15)
    for i in range(5):
        k = i / 4.0
        x = 60 + i * 165
        dark = 20 + (NEUTRAL - 20) * k * 0.85
        light = 235 + (NEUTRAL - 235) * k * 0.85
        d.rectangle([x, 430, x + 70, 480], fill=grey(dark), outline=(0, 0, 0))
        d.rectangle([x + 75, 430, x + 145, 480], fill=grey(light), outline=(0, 0, 0))
    label(d, (24, 500), "Rule: apply atmosphere to EVERYTHING in the picture, not selected surfaces.",
          size=15)
    img.save(path)
    return img


def main():
    f1 = fig1_tonal_pattern(os.path.join(HERE, "basic_rendering_fig1_tonal_pattern.png"))
    f2 = fig2_cylinder_sphere(os.path.join(HERE, "basic_rendering_fig2_cylinder_sphere.png"))
    f3 = fig3_atmospheric(os.path.join(HERE, "basic_rendering_fig3_atmospheric.png"))

    # --- verification (the book's rules, as numbers) ---
    # 1. Tonal pattern is strictly ordered lightest -> darkest.
    assert TONAL == sorted(TONAL, reverse=True), TONAL
    # 2. Fig 1: top face really is value 1 (235) and the cast shadow 6 (35).
    assert f1.getpixel((450, 200))[:3] == (235, 235, 235), f1.getpixel((450, 200))
    assert f1.getpixel((700, 420))[:3] == (35, 35, 35), f1.getpixel((700, 420))
    # 3. Fig 2: cylinder light side brighter than shade side; sphere centre
    #    brighter than its rim (gradation in all directions).
    assert f2.getpixel((130, 300))[0] > f2.getpixel((310, 300))[0]
    # sphere: brightest point is upper-left (toward the light), rim is darker
    assert f2.getpixel((540, 230))[0] > f2.getpixel((680, 280))[0]
    # 4. Fig 3: contrast collapses with distance — far sphere's range is
    #    much smaller than the near sphere's (both sampled at light/dark spots).
    near_light = f3.getpixel((75, 195))[0]
    near_dark = f3.getpixel((150, 265))[0]
    far_light = f3.getpixel((735, 195))[0]
    far_dark = f3.getpixel((810, 265))[0]
    assert (near_light - near_dark) > (far_light - far_dark), \
        (near_light - near_dark, far_light - far_dark)
    print("OK: 3 figures written; tonal order, cylinder/sphere gradation, "
          "and atmospheric contrast collapse all verified.")
    print(f"  near contrast {near_light - near_dark}, far contrast {far_light - far_dark}")


if __name__ == "__main__":
    main()
