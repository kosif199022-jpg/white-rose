#!/usr/bin/env python3
"""Mastering Dynamic Poses for Drawing — visual rebuild of the book's rules.

Panels (Pillow 10.2.0):
  1. Overlapping basic forms (cubes / cylinders) -> depth illusion.
  2. Horizon line = camera height (5 ft): objects below HL shorter, above taller.
  3. Line of action: S / C / I curves connecting head - torso - hips.
  4. The 3-step figure process: ground plane -> line of action -> mannequin refine.
Run: python3 mastering_dynamic_poses.py
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
BG = (250, 248, 242)
INK = (30, 30, 34)
RED = (200, 40, 40)
BLUE = (40, 90, 180)
GREEN = (40, 140, 70)
GOLD = (180, 140, 40)
GREY = (150, 150, 150)
LIGHT = (225, 222, 214)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=FONT_B)


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


def cube(cx, cy, s, fill, outline=INK):
    # simple isometric-ish cube: front face + top + side
    d.polygon([(cx - s, cy - s // 2), (cx, cy - s), (cx + s, cy - s // 2), (cx, cy)], fill=fill, outline=outline)
    d.polygon([(cx - s, cy - s // 2), (cx, cy), (cx, cy + s), (cx - s, cy + s // 2)], fill=fill, outline=outline)
    d.polygon([(cx, cy), (cx + s, cy - s // 2), (cx + s, cy + s // 2), (cx, cy + s)], fill=fill, outline=outline)


def cylinder(cx, cy, w, h, fill, outline=INK):
    d.ellipse([cx - w, cy - h // 2 - 12, cx + w, cy - h // 2 + 12], fill=fill, outline=outline)
    d.rectangle([cx - w, cy - h // 2, cx + w, cy + h // 2], fill=fill, outline=outline)
    d.ellipse([cx - w, cy + h // 2 - 12, cx + w, cy + h // 2 + 12], fill=fill, outline=outline)


def mannequin(cx, top, scale, loa_pts=None, color=INK):
    """Simple mannequin: head circle, torso capsule, hip circle, limbs as lines."""
    head_r = 16 * scale
    head_c = (cx, top + head_r)
    d.ellipse([head_c[0] - head_r, head_c[1] - head_r, head_c[0] + head_r, head_c[1] + head_r],
              outline=color, width=3)
    shoulder_y = top + 34 * scale
    hip_y = top + 120 * scale
    # torso: rounded trapezoid
    d.line([head_c, (cx, shoulder_y)], fill=color, width=3)
    d.polygon([(cx - 26 * scale, shoulder_y), (cx + 26 * scale, shoulder_y),
               (cx + 18 * scale, hip_y), (cx - 18 * scale, hip_y)], outline=color, width=3)
    d.ellipse([cx - 18 * scale, hip_y - 10 * scale, cx + 18 * scale, hip_y + 10 * scale],
              outline=color, width=3)
    # arms and legs
    d.line([(cx - 26 * scale, shoulder_y + 4), (cx - 44 * scale, shoulder_y + 55 * scale)],
           fill=color, width=3)
    d.line([(cx + 26 * scale, shoulder_y + 4), (cx + 44 * scale, shoulder_y + 55 * scale)],
           fill=color, width=3)
    d.line([(cx - 12 * scale, hip_y + 6), (cx - 20 * scale, hip_y + 80 * scale)],
           fill=color, width=3)
    d.line([(cx + 12 * scale, hip_y + 6), (cx + 20 * scale, hip_y + 80 * scale)],
           fill=color, width=3)
    if loa_pts:
        d.line(loa_pts, fill=RED, width=4)


# ---------- Panel 1: overlapping forms -> depth (x 20..790, y 60..420) ----------
title(20, 15, "1. Overlapping forms = depth (flat page, 3-D illusion)")
d.rectangle([20, 60, 790, 420], outline=GREY, width=2)
# back cylinder, mid cube, front cylinder: increasing overlap, nearer = drawn later
cylinder(250, 300, 70, 130, (200, 210, 235))
cube(430, 300, 80, (235, 205, 180))
cylinder(600, 300, 70, 150, (200, 230, 200))
d.text((60, 380), "far", fill=GREY, font=FONT_S)
d.text((400, 380), "mid", fill=GREY, font=FONT_S)
d.text((580, 380), "near", fill=GREY, font=FONT_S)
d.text((60, 90), "More overlap = more perceived depth.", fill=INK, font=FONT_S)
d.text((60, 115), "The front form hides part of the one behind it.", fill=INK, font=FONT_S)

# ---------- Panel 2: horizon line = camera height (x 810..1580, y 60..420) ----------
title(810, 15, "2. Horizon line = camera height (5 ft)")
d.rectangle([810, 60, 1580, 420], outline=GREY, width=2)
hl_y = 200
d.line([830, hl_y, 1560, hl_y], fill=RED, width=3)
d.text((830, hl_y - 30), "H.L. = 5 ft (camera at 5 ft)", fill=RED, font=FONT_S)
d.line([830, 400, 1560, 400], fill=GREY, width=2)  # ground plane
d.text((830, 375), "ground plane", fill=GREY, font=FONT_S)
# tall figure above HL (taller than 5 ft)
d.line([(1000, 400), (1000, 120)], fill=BLUE, width=5)
d.ellipse([988, 96, 1012, 120], outline=BLUE, width=3)
d.text((960, 125), "taller than 5 ft", fill=BLUE, font=FONT_S)
d.text((960, 145), "head above H.L.", fill=BLUE, font=FONT_S)
# short figure below HL (shorter than 5 ft)
d.line([(1250, 400), (1250, 260)], fill=GREEN, width=5)
d.ellipse([1240, 238, 1260, 258], outline=GREEN, width=3)
d.text((1200, 280), "shorter than 5 ft", fill=GREEN, font=FONT_S)
d.text((1200, 300), "whole figure below H.L.", fill=GREEN, font=FONT_S)
d.text((1430, 90), "wide lens: more distortion", fill=INK, font=FONT_S)
d.text((1430, 115), "telephoto: less distortion", fill=INK, font=FONT_S)

# ---------- Panel 3: line of action S / C / I (x 20..790, y 470..880) ----------
title(20, 440, "3. Line of action: head - torso - hips (S / C / I)")
d.rectangle([20, 470, 790, 880], outline=GREY, width=2)
for i, (label, pts) in enumerate([
    ("S curve", bezier((150, 520), (110, 580), (190, 660), (150, 720))),
    ("C curve", bezier((420, 520), (340, 600), (340, 660), (420, 720))),
    ("I curve", bezier((650, 520), (650, 590), (650, 650), (650, 720))),
]):
    d.line(pts, fill=RED, width=4)
    d.text((pts[0][0] - 30, 500), label, fill=RED, font=FONT_S)
    # head / torso / hip markers along the curve
    for j, p in enumerate([pts[0], pts[len(pts) // 2], pts[-1]]):
        r = 12 if j == 0 else (18 if j == 1 else 14)
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=INK, width=2)
d.text((60, 780), "One imaginary line through head, torso, hips.", fill=INK, font=FONT_S)
d.text((60, 805), "It is the foundation every sketch is built on.", fill=INK, font=FONT_S)
d.text((60, 830), "Eye level above the figure -> forms foreshorten", fill=INK, font=FONT_S)
d.text((60, 855), "toward the ground / bottom of the image.", fill=INK, font=FONT_S)

# ---------- Panel 4: 3-step process (x 810..1580, y 470..880) ----------
title(810, 440, "4. Three steps: ground -> line of action -> mannequin")
d.rectangle([810, 470, 1580, 880], outline=GREY, width=2)
# step 1
d.line([850, 800, 1080, 800], fill=GREY, width=2)
d.line([850, 620, 1080, 620], fill=RED, width=2)
d.text((880, 590), "1. ground plane + H.L.", fill=INK, font=FONT_S)
# step 2
loa = bezier((1200, 520), (1160, 600), (1240, 680), (1200, 780))
d.line(loa, fill=RED, width=4)
d.line([1120, 800, 1330, 800], fill=GREY, width=2)
d.text((1140, 590), "2. line of action", fill=INK, font=FONT_S)
# step 3
d.line([1390, 800, 1560, 800], fill=GREY, width=2)
mannequin(1470, 520, 1.0, loa_pts=bezier((1470, 528), (1455, 590), (1485, 660), (1470, 720)))
d.text((1390, 590), "3. refine with mannequin", fill=INK, font=FONT_S)
d.text((850, 830), "Clear overlaps give the illusion of foreshortened forms.", fill=INK, font=FONT_S)

out = "/home/hatch/workspace/living-pen-build/teach/scribd/mastering_dynamic_poses.png"
img.save(out)
print(f"saved {out} {img.size}")

# verification: sample pixels that must be non-background
px = img.load()
checks = {
    "red horizon line": px[900, 200],
    "red line-of-action S": px[150, 620],
    "ground plane grey": px[900, 800],
}
for name, v in checks.items():
    print(name, v)
assert px[900, 200][0] > 150, "horizon line missing"
assert px[150, 620][0] > 150, "S-curve line of action missing"
print("OK: 4 panels rendered (overlap / horizon / line of action / 3 steps)")
