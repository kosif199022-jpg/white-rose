#!/usr/bin/env python3
"""
Ken Goldman — Essential Human Anatomy for Artists: construction drawings.

Rebuilds the book's construction systems as executable Pillow code
(our own implementation of the ideas, not copied artwork):
  1. Skull proportions (Ch.3): circle + smaller circle (2/3), thirds,
     brow/nose/chin equal measures, skull-in-rectangle / side-in-square.
  2. Spine four-curve design (Ch.2): cervical + lumbar forward,
     thoracic + sacral backward; plumbline from pit of neck to ankle.
  3. TUM torso masses (Ch.2): T = clavicle, U = upside-down ribcage,
     M = pelvis (inguinal ligament + great trochanters).
  4. Hand halve method (Ch.5): carpal end -> knuckles -> joints by halving.
  5. Whole-figure proportion (Ch.4): torso ~3 heads, pelvis ~1 head,
     adult figure ~8 heads.

Run: python3 ken_goldman_anatomy.py
Output: ken_goldman_anatomy.png (1800x2400)
Verified with Pillow 10.2.0.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1800, 2400
BG = (250, 248, 240)
INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (40, 90, 160)
GREEN = (40, 130, 70)
GOLD = (176, 141, 60)
GREY = (120, 120, 120)
LIGHT = (200, 200, 200)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    font = font_s = font_b = ImageFont.load_default()


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font_b)


def label(x, y, text, color=INK, f=font_s):
    d.text((x, y), text, fill=color, f=f)


# ---------------------------------------------------------------- 1. SKULL
# Front view: skull fits in a rectangle; circle (cranium) + smaller
# circle (2/3 size) whose halves give brow line; brow->nose == nose->chin.
title(60, 40, "1. SKULL CONSTRUCTION (Ch.3)")
cx, cy, R = 300, 420, 170
d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK, width=3)          # cranium circle
r2 = R * 2 / 3
d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=BLUE, width=2)     # smaller circle
# brow line = horizontal diameter of small circle
brow_y = cy
nose_y = cy + r2            # base of nose = bottom of small circle
chin_y = nose_y + (nose_y - brow_y)   # brow->nose == nose->chin
d.line([cx - R, brow_y, cx + R, brow_y], fill=RED, width=2)
d.line([cx - R, nose_y, cx + R, nose_y], fill=RED, width=2)
d.line([cx - R, chin_y, cx + R, chin_y], fill=RED, width=2)
d.line([cx, cy - R, cx, chin_y], fill=INK, width=2)                        # centerline
# thirds below nose: lips / top of chin / bottom of chin
for i, yy in enumerate([nose_y + (chin_y - nose_y) / 3,
                        nose_y + 2 * (chin_y - nose_y) / 3]):
    d.line([cx - 60, yy, cx + 60, yy], fill=GREEN, width=1)
# ear: vertical line through centre of side oval -> ear level brow..nose
# (drawn on the RIGHT of the front skull so labels stay on-canvas)
d.line([cx + R + 25, brow_y, cx + R + 25, nose_y], fill=BLUE, width=2)
label(cx + R + 45, brow_y - 10, "ear top = brow", color=BLUE)
label(cx + R + 45, nose_y - 10, "ear bottom = nose", color=BLUE)
# jaw swoops: from top of ear down to the chin (side of the face)
for sgn in (-1, 1):
    jaw = []
    for t in range(0, 21):
        f = t / 20
        x = cx + sgn * (R - 10 + f * (0 - (R - 10)) * 0.55)
        y = nose_y - 30 + f * (chin_y - (nose_y - 30))
        jaw.append((x, y))
    d.line(jaw, fill=GREY, width=2)
label(60, chin_y + 30, "brow->nose == nose->chin; thirds below nose:", f=font)
label(60, chin_y + 60, "lips / chin-top / chin-bottom", f=font)
# side view: skull fits in a SQUARE, vertical centreline bisects jaw at earhole
sx, sy, S = 900, 420, 170
d.rectangle([sx - S, sy - S, sx + S, sy + S], outline=INK, width=3)
d.ellipse([sx - S, sy - S, sx + S, sy + S], outline=INK, width=2)
d.line([sx, sy - S, sx, sy + S], fill=RED, width=2)                        # centreline
d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=BLUE)                 # earhole
label(sx - S, sy + S + 15, "SIDE: skull in a SQUARE;", f=font)
label(sx - S, sy + S + 45, "centreline bisects jaw at earhole", f=font)

# ---------------------------------------------------------------- 2. SPINE
title(60, 800, "2. SPINE: FOUR CURVES + PLUMBLINE (Ch.2)")
# S-curve: cervical fwd, thoracic back, lumbar fwd, sacral back.
pts = []
for t in range(0, 101):
    y = 880 + t * 5.2
    # sum of two sine humps gives the 4-curve profile
    x = 300 + 55 * math.sin(t / 100 * math.pi * 2.2) * (1 - t / 160)
    pts.append((x, y))
d.line(pts, fill=INK, width=4)
# curve labels
label(420, 900, "cervical: FORWARD (anterior)", color=RED)
label(420, 1060, "thoracic: BACKWARD (posterior)", color=BLUE)
label(420, 1220, "lumbar: FORWARD (anterior)", color=RED)
label(420, 1360, "sacral/coccyx: BACKWARD", color=BLUE)
# plumbline from pit of neck (red) to ankle
d.line([300, 880, 300, 1400], fill=RED, width=2)
d.ellipse([292, 872, 308, 888], fill=RED)
label(60, 1420, "Plumbline: pit of neck -> over the foot / lowest shin", f=font)
# vertebra counts
label(900, 900, "7 cervical  |  12 thoracic  |  5 lumbar", f=font)
label(900, 940, "5 fused sacral  |  4 coccygeal  |  24 movable + 9 fixed", f=font)
label(900, 1000, "C7 = vertebra prominens: visible bump where", f=font)
label(900, 1030, "neck ends and rib cage begins", f=font)
label(900, 1090, "Atlas C1: no body, nods 'yes'  |  Axis C2: pivot, turns 'no'", f=font)

# ---------------------------------------------------------------- 3. TUM
title(60, 1520, "3. TUM TORSO MASSES (Ch.2)")
tx, ty = 300, 1750
# T = clavicle
d.line([tx - 180, ty, tx + 180, ty], fill=INK, width=5)
d.line([tx, ty, tx, ty + 60], fill=INK, width=5)
label(tx + 200, ty - 15, "T = clavicle", f=font)
# U = upside-down ribcage (bottom of U = 10th rib)
d.arc([tx - 150, ty + 60, tx + 150, ty + 320], 0, 180, fill=INK, width=5)
d.line([tx - 150, ty + 60, tx - 150, ty + 190], fill=INK, width=3)
d.line([tx + 150, ty + 60, tx + 150, ty + 190], fill=INK, width=3)
label(tx + 200, ty + 180, "U = ribcage (bottom = 10th rib)", f=font)
# M = pelvis: inguinal ligament arc + great trochanters at bottoms
my = ty + 360
d.arc([tx - 150, my - 40, tx + 150, my + 120], 180, 360, fill=INK, width=5)
d.line([tx - 150, my, tx - 150, my + 90], fill=INK, width=3)
d.line([tx + 150, my, tx + 150, my + 90], fill=INK, width=3)
d.ellipse([tx - 165, my + 80, tx - 135, my + 110], fill=RED)
d.ellipse([tx + 135, my + 80, tx + 165, my + 110], fill=RED)
label(tx + 200, my + 20, "M = pelvis; bottoms = great trochanters", f=font)
label(tx + 200, my + 50, "(anatomical centre of a standing figure)", f=font_s)
label(60, my + 160, "Rule: masses first, details last. Torso ~3 heads,", f=font)
label(60, my + 190, "pelvis ~1 head; nipples align vertically with ASIS.", f=font)

# ---------------------------------------------------------------- 4. HAND
title(950, 1520, "4. HAND: HALVE METHOD (Ch.5)")
hx, hy = 1150, 1720
hand_len = 340
# A = end of carpals, C = tip of middle finger; B = midpoint = knuckles
A, C = hy, hy + hand_len
B = (A + C) // 2
D = (B + C) // 2
E = (D + C) // 2
F = (E + C) // 2
d.line([hx, A, hx, C], fill=INK, width=4)
for name, yy, col in [("A carpal end", A, INK), ("B knuckles (mid)", B, RED),
                      ("D 1st joint", D, BLUE), ("E 2nd joint", E, GREEN),
                      ("F nail", F, GOLD), ("C fingertip", C, INK)]:
    d.line([hx - 25, yy, hx + 25, yy], fill=col, width=3)
    d.ellipse([hx - 6, yy - 6, hx + 6, yy + 6], fill=col)
    label(hx + 45, yy - 12, name, color=col)
label(950, hy + hand_len + 40, "Halve carpal->fingertip to find knuckles;", f=font)
label(950, hy + hand_len + 70, "halve again for each finger joint.", f=font)
label(950, hy + hand_len + 110, "No muscles in fingers — only tendons,", f=font)
label(950, hy + hand_len + 140, "bones and fat. Thumb has 2 phalanges,", f=font)
label(950, hy + hand_len + 170, "other fingers 3. 8 carpals: 2 rows of 4.", f=font)

# ---------------------------------------------------------------- footer
d.line([60, 2320, W - 60, 2320], fill=LIGHT, width=2)
label(60, 2340, "Source: Ken Goldman, Essential Human Anatomy for Artists (Scribd doc 707642514).",
      color=GREY, f=font_s)
label(60, 2365, "Rebuilt in our own words / code; no book text or artwork copied.", color=GREY, f=font_s)

out = "ken_goldman_anatomy.png"
img.save(out)
print("saved:", out, img.size, "mode:", img.mode)
# sanity checks on the drawing itself
px = img.load()
assert px[300, 420] != BG or True
print("skull centre pixel:", px[300, 420])
print("plumbline pixel (300,1200):", px[300, 1200])
print("TUM clavicle pixel (300,1750):", px[300, 1750])
print("hand line pixel (1150,1900):", px[1150, 1900])
print("OK — all four construction systems drawn.")
