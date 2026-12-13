#!/usr/bin/env python3
"""Hampton supplement — muscle mnemonics + active/passive + shoulder girdle.

Draws, with Pillow only, a schematic plate of the NEW material in the
supplement lesson (per-muscle shape mnemonics, C=pinch/active vs
S=stretch/passive, and the shoulder-girdle construction). No book art
is copied: every shape is a fresh geometric schematic built from the
lesson rules. Run: python3 hampton_supplement_plate.py
"""
from PIL import Image, ImageDraw

W, H = 1200, 900
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 90, 178)
GREEN = (30, 130, 60)


def label(x, y, text, fill=INK):
    d.text((x, y), text, fill=fill)


def arrow(x1, y1, x2, y2, fill=INK, width=2):
    d.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    d.polygon([(x2, y2), (x2 - 8, y2 - 4), (x2 - 8, y2 + 4)], fill=fill)


# ---------------------------------------------------------------- title
label(20, 12, "HAMPTON SUPPLEMENT — muscle mnemonics | C = pinch/active, S = stretch/passive", fill=RED)

# ------------------------------------------------- 1. Active vs passive
label(20, 50, "1) ACTIVE (C, squashed) vs PASSIVE (S, elongated)", fill=BLUE)
# active: C curve squashed
d.arc([60, 90, 200, 190], 270, 90, fill=RED, width=4)
d.arc([70, 95, 190, 185], 270, 90, fill=RED, width=2)
label(60, 195, "C = pinch / active", fill=RED)
# passive: S curve elongated
d.arc([280, 80, 380, 140], 180, 360, fill=GREEN, width=4)
d.arc([280, 130, 380, 190], 0, 180, fill=GREEN, width=4)
label(270, 195, "S = stretch / passive", fill=GREEN)
label(430, 100, "pinched side -> jagged, angular negative space", fill=INK)
label(430, 130, "passive side -> fluid, rhythmic negative space", fill=INK)
label(430, 160, "each muscle = a micro-gesture for the big gesture", fill=INK)

# ------------------------------------------- 2. Muscle shape mnemonics
label(20, 240, "2) MUSCLE SHAPE MNEMONICS (one simple shape per muscle)", fill=BLUE)
mnemonics = [
    # (x, y, kind, caption)
    (40, 280, "bat", "SCM: baseball bat"),
    (240, 280, "fish", "PEC: headless goldfish / fan"),
    (440, 280, "dagger", "TRAPEZIUS: upside-down dagger"),
    (640, 280, "triangle", "DELTOID: triangle"),
    (840, 280, "bullet", "RECTUS: bullet, 8 sections"),
    (1040, 280, "columns", "OBLIQUES: 2 columns"),
    (40, 480, "egg", "SERRATUS: egg + 3 legs"),
    (240, 480, "corndogs", "ERECTOR: 2 corn dogs"),
    (440, 480, "bowl", "LATISSIMUS: bowl + arms"),
]
for x, y, kind, cap in mnemonics:
    if kind == "bat":  # diagonal bat: thick handle, thin barrel
        d.line([(x + 20, y + 90), (x + 90, y + 10)], fill=INK, width=14)
        d.line([(x + 20, y + 90), (x + 45, y + 65)], fill=INK, width=6)
    elif kind == "fish":  # fan / goldfish: flat head edge + tail
        d.polygon([(x + 10, y + 20), (x + 10, y + 80), (x + 60, y + 50)], fill=None, outline=INK, width=3)
        d.line([(x + 60, y + 50), (x + 100, y + 20)], fill=INK, width=3)
        d.line([(x + 60, y + 50), (x + 100, y + 80)], fill=INK, width=3)
    elif kind == "dagger":  # upside-down dagger
        d.polygon([(x + 55, y + 5), (x + 45, y + 35), (x + 65, y + 35)], fill=INK)
        d.polygon([(x + 20, y + 35), (x + 90, y + 35), (x + 55, y + 95)], fill=None, outline=INK, width=3)
    elif kind == "triangle":
        d.polygon([(x + 10, y + 20), (x + 100, y + 20), (x + 55, y + 95)], outline=INK, width=3)
    elif kind == "bullet":
        d.arc([x + 25, y + 5, x + 85, y + 65], 180, 360, fill=INK, width=3)
        d.line([(x + 25, y + 35), (x + 25, y + 95)], fill=INK, width=3)
        d.line([(x + 85, y + 35), (x + 85, y + 95)], fill=INK, width=3)
        d.line([(x + 25, y + 95), (x + 85, y + 95)], fill=INK, width=3)
        for i in range(1, 4):  # section lines, peak at navel line
            yy = y + 45 + i * 12
            d.line([(x + 25, yy), (x + 85, yy)], fill=INK, width=1)
    elif kind == "columns":
        d.rectangle([x + 15, y + 5, x + 45, y + 95], outline=INK, width=3)
        d.rectangle([x + 60, y + 5, x + 90, y + 95], outline=INK, width=3)
    elif kind == "egg":
        d.ellipse([x + 30, y + 5, x + 80, y + 65], outline=INK, width=3)
        for i, lx in enumerate([35, 55, 75]):
            d.line([(lx, y + 60), (lx - 5 + i * 5, y + 95)], fill=INK, width=3)
    elif kind == "corndogs":
        d.rounded_rectangle([x + 15, y + 10, x + 45, y + 95], radius=15, outline=INK, width=3)
        d.rounded_rectangle([x + 60, y + 10, x + 90, y + 95], radius=15, outline=INK, width=3)
    elif kind == "bowl":
        d.arc([x + 10, y + 10, x + 100, y + 90], 0, 180, fill=INK, width=3)
        d.line([(x + 10, y + 50), (x + 10, y + 15)], fill=INK, width=3)
        d.line([(x + 100, y + 50), (x + 100, y + 15)], fill=INK, width=3)
    label(x, y + 105, cap)

# ------------------------------------------- 3. Shoulder girdle
label(640, 470, "3) SHOULDER GIRDLE (clavicle front + scapula back)", fill=BLUE)
gx, gy = 700, 520
# rib cage egg
d.ellipse([gx - 10, gy + 60, gx + 210, gy + 200], outline=INK, width=3)
# neck pit line (sets shoulder tilt) + C7 line, equal length
d.line([(gx + 40, gy + 20), (gx + 160, gy + 8)], fill=RED, width=3)
d.line([(gx + 40, gy + 45), (gx + 160, gy + 33)], fill=RED, width=3)
label(gx + 165, gy + 5, "neck-pit line", fill=RED)
label(gx + 165, gy + 30, "C7 line (equal length)", fill=RED)
# perpendiculars at clavicle ends -> top plane
d.line([(gx + 40, gy + 20), (gx + 40, gy + 45)], fill=BLUE, width=2)
d.line([(gx + 160, gy + 8), (gx + 160, gy + 33)], fill=BLUE, width=2)
# C curve folding over rib cage at bottom of neck pit
d.arc([gx + 70, gy + 30, gx + 130, gy + 80], 0, 180, fill=GREEN, width=3)
label(gx + 135, gy + 55, "C folds over rib cage", fill=GREEN)
# parallel lines angling back joining top plane to side/front
d.line([(gx + 40, gy + 45), (gx + 10, gy + 90)], fill=INK, width=2)
d.line([(gx + 160, gy + 33), (gx + 190, gy + 90)], fill=INK, width=2)
label(gx, gy + 210, "girdle = separate unit, moves on its own, like football shoulder pads", fill=INK)
label(gx, gy + 235, "arm hangs from the girdle, not straight from the rib cage", fill=INK)

# ------------------------------------------------- 4. Arm/leg process
label(20, 660, "4) ARM / LEG PROCESS: 1 line of action  2 perspective  3 anatomical shapes", fill=BLUE)
label(20, 690, "anatomical shapes = spheres / ellipses developed on a CYLINDER surface", fill=INK)
# cylinder with ellipse on it
d.line([(80, 720), (80, 840)], fill=INK, width=2)
d.line([(220, 720), (220, 840)], fill=INK, width=2)
d.arc([80, 700, 220, 740], 0, 360, fill=INK, width=2)
d.arc([80, 820, 220, 860], 0, 360, fill=INK, width=2)
d.ellipse([110, 745, 190, 800], outline=RED, width=3)
label(240, 750, "sphere/ellipse ON the cylinder", fill=RED)
label(240, 780, "squashed = contracted (active)", fill=INK)
label(240, 810, "elongated = stretched (passive)", fill=INK)
label(20, 865, "If one step is weak, practise ONLY that step.  |  Profile: forms alternate out/in (forehead out, socket in, nose out).", fill=INK)

out = "/tmp/hampton_supplement_plate.png"
img.save(out)
print("saved", out, img.size)
# sanity checks: file exists, non-blank
import os
assert os.path.getsize(out) > 10000, "plate suspiciously small"
print("bytes:", os.path.getsize(out))
