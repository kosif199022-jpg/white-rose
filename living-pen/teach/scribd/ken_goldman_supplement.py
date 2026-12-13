#!/usr/bin/env python3
"""
Ken Goldman — Essential Human Anatomy for Artists: SUPPLEMENT
(lines 4777-7200: rest of Foot, Anatomy in Practice: The Limbs,
Ch.6 Movement, Ch.7 Lighting & Background Strategies, conclusion).

Rebuilds the supplement's construction systems as executable Pillow
code (our own implementation of the ideas, not copied artwork):
  1. Foot dorsal thirds + double arch (Ch.5 foot).
  2. Foot movements: 6 movements with their prime movers.
  3. Contrapposto: opposing shoulder/hip angles, agonist (red) vs
     antagonist (blue), plumbline falling between the two feet.
  4. Gesture pipeline: silhouette -> line of action -> centreline
     (pit of neck -> symphysis pubis) -> overlapping contour.
  5. Arm development in 3 stages: cylinders -> planes -> muscles.
  6. Value: 4-value scale + simultaneous-contrast strip, light-against-
     dark / dark-against-light, never 50/50.

Run: python3 ken_goldman_supplement.py
Output: ken_goldman_supplement.png (1800x2400)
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


# ---------------------------------------------------------------- 1. FOOT
title(60, 40, "1. FOOT: DORSAL THIRDS + DOUBLE ARCH (Ch.5)")
# Foot outline (dorsal view, heel at top, toes at bottom), length 600
fx, fy, flen = 300, 120, 600
# heel (calcaneus) -> midfoot -> forefoot -> toes, as a tapering outline
outline = [(fx - 70, fy), (fx + 70, fy), (fx + 85, fy + 180),
           (fx + 110, fy + 380), (fx + 95, fy + flen),
           (fx - 95, fy + flen), (fx - 110, fy + 380), (fx - 85, fy + 180)]
d.line(outline + [outline[0]], fill=INK, width=3)
third = flen // 3
for i, (yy, name, col) in enumerate([
        (fy, "D heel", INK),
        (fy + third, "E talus = 1st third", RED),
        (fy + 2 * third, "F cuboid->5th metatarsal = 2nd third", BLUE),
        (fy + flen, "G big toe = last third", GREEN)]):
    d.line([fx - 130, yy, fx + 130, yy], fill=col, width=2)
    label(fx + 150, yy - 12, name, color=col)
# double arch: longitudinal arch (side curve) + transverse arch (front arc)
ax, ay = 750, 300
d.arc([ax, ay, ax + 300, ay + 220], 180, 360, fill=INK, width=4)
label(ax, ay + 230, "longitudinal arch (side)", f=font)
d.arc([ax, ay + 300, ax + 300, ay + 420], 180, 360, fill=BLUE, width=4)
label(ax, ay + 430, "transverse arch (front):", f=font)
label(ax, ay + 460, "cuneiforms wedged like a stone arch", f=font_s)
label(750, 120, "7 tarsals, 2 rows: Tiger Cubs Need MILC", f=font)
label(750, 155, "Talus / Calcaneus / Navicular |", f=font_s)
label(750, 185, "Medial-Intermediate-Lateral cuneiform / Cuboid", f=font_s)
label(750, 230, "Hand: small->large (dexterity).", f=font)
label(750, 260, "Foot: large->small (stability).", f=font)

# ---------------------------------------------------------------- 2. MOVEMENTS
title(60, 820, "2. FOOT MOVEMENTS: 6 DIRECTIONS (Ch.5)")
moves = [
    ("Plantar flexion (point down)", "gastrocnemius, soleus, Achilles, peronei", RED),
    ("Dorsiflexion (point up)", "tibialis anterior", BLUE),
    ("Adduction (toward midline)", "tibialis anterior, peroneus brevis", GREEN),
    ("Abduction (away from midline)", "extensor digitorum longus, peronei", GOLD),
    ("Inversion (sole toward midline)", "tibialis anterior", RED),
    ("Eversion (sole away from midline)", "extensor digitorum longus", BLUE),
]
y = 880
for name, musc, col in moves:
    d.ellipse([80, y, 100, y + 20], fill=col)
    label(120, y - 4, name, color=col, f=font)
    label(120, y + 26, musc, f=font_s)
    y += 62
label(60, y + 10, "Retinaculum bands hold the tendons in place;", f=font)
label(60, y + 40, "extensor (top, Y-shaped band) + flexor (inside).", f=font)
label(60, y + 80, "Palpable: 5th-metatarsal tuberosity, ball of foot,", f=font)
label(60, y + 110, "navicular, heel — fat pads hide the rest.", f=font)

# ---------------------------------------------------------------- 3. CONTRAPPOSTO
title(950, 820, "3. CONTRAPPOSTO + BALANCE (Ch.6)")
# shoulders tilt one way, hips the other; plumbline between feet
cx = 1250
# shoulder line (tilted down to the right) and hip line (tilted down left)
d.line([cx - 140, 950, cx + 140, 990], fill=INK, width=4)      # shoulders
d.line([cx - 140, 1150, cx + 140, 1110], fill=INK, width=4)    # hips
label(cx + 160, 955, "shoulders", f=font_s)
label(cx + 160, 1115, "hips (opposite tilt)", f=font_s)
# centreline pit of neck -> symphysis pubis, then plumbline to ground
d.line([cx, 930, cx, 1230], fill=RED, width=3)
d.line([cx, 930, cx, 1450], fill=RED, width=2)
label(cx + 20, 1300, "plumbline: pit of neck", color=RED, f=font_s)
label(cx + 20, 1330, "must fall BETWEEN the feet", color=RED, f=font_s)
# feet
d.line([cx - 110, 1450, cx - 40, 1450], fill=INK, width=5)
d.line([cx + 40, 1450, cx + 110, 1450], fill=INK, width=5)
# agonist red (pinched side, heavy line) vs antagonist blue (stretched, thin)
d.line([cx - 140, 950, cx - 140, 1150], fill=RED, width=6)
d.line([cx + 140, 990, cx + 140, 1110], fill=BLUE, width=2)
label(950, 1500, "Agonist = RED, contracted, heavy dark line", color=RED, f=font)
label(950, 1530, "Antagonist = BLUE, stretched, light thin line", color=BLUE, f=font)
label(950, 1560, "Static balance: stand still. Dynamic: stable", f=font)
label(950, 1590, "while moving. Weight on one leg -> hip rises,", f=font)
label(950, 1620, "external oblique pulls rib cage down to it.", f=font)

# ---------------------------------------------------------------- 4. GESTURE
title(60, 1700, "4. GESTURE PIPELINE (Ch.6)")
# silhouette blob -> line of action -> centreline figure
gx, gy = 180, 1800
d.ellipse([gx, gy, gx + 160, gy + 260], fill=LIGHT, outline=INK, width=2)
label(gx - 20, gy + 280, "1 silhouette", f=font_s)
# line of action: long S-curve
pts = [(gx + 280 + 40 * math.sin(t / 20), gy + t * 13) for t in range(21)]
d.line(pts, fill=RED, width=4)
label(gx + 240, gy + 280, "2 longest line of action", f=font_s)
# centreline figure: head circle + torso line + limbs as overlaps
hx, hy = 700, 1800
d.ellipse([hx - 30, hy, hx + 30, hy + 60], outline=INK, width=2)
d.line([hx, hy + 60, hx, hy + 200], fill=RED, width=3)   # centreline
d.line([hx - 70, hy + 90, hx + 70, hy + 110], fill=INK, width=3)  # shoulders
d.line([hx, hy + 200, hx - 60, hy + 320], fill=INK, width=3)
d.line([hx, hy + 200, hx + 60, hy + 320], fill=INK, width=3)
label(hx - 90, hy + 340, "3 centreline: pit of neck", f=font_s)
label(hx - 90, hy + 370, "-> symphysis pubis = volume", f=font_s)

# ---------------------------------------------------------------- 5+6. ARM STAGES + VALUE
title(1050, 1700, "5. ARM: 3 STAGES / 6. VALUE")
# stage 1 cylinder, stage 2 planes, stage 3 muscle (deltoid/biceps/triceps labels)
for i, (sx, name) in enumerate([(1080, "1 cylinders"), (1300, "2 planes"), (1520, "3 muscles")]):
    d.rectangle([sx, 1800, sx + 90, 2060], outline=INK, width=3)
    if i == 1:
        d.line([sx, 1930, sx + 90, 1930], fill=BLUE, width=2)
        d.line([sx + 45, 1800, sx + 45, 2060], fill=BLUE, width=2)
    if i == 2:
        d.ellipse([sx + 5, 1810, sx + 85, 1890], outline=RED, width=2)
        label(sx - 10, 2080, "deltoid / biceps /", color=RED, f=font_s)
        label(sx - 10, 2110, "brachialis / triceps", color=RED, f=font_s)
    label(sx - 5, 2160, name, f=font_s)
# 4-value scale + simultaneous contrast strip
vy = 2230
for i, v in enumerate([(240, 240, 240), (170, 170, 170), (100, 100, 100), (20, 20, 20)]):
    d.rectangle([1050 + i * 90, vy, 1050 + (i + 1) * 90, vy + 60], fill=v, outline=INK)
label(1050, vy + 70, "4 values only; white & black = accents.", f=font_s)
d.rectangle([1420, vy, 1700, vy + 60], fill=(150, 150, 150), outline=INK)
label(1420, vy + 70, "same grey looks darker / lighter", f=font_s)
label(1420, vy + 100, "by neighbours = simultaneous contrast", f=font_s)

# ---------------------------------------------------------------- footer
d.line([60, 2320, W - 60, 2320], fill=LIGHT, width=2)
label(60, 2340, "Source: Ken Goldman, Essential Human Anatomy for Artists (Scribd doc 707642514), lines 4777-7200.",
      color=GREY, f=font_s)
label(60, 2365, "Rebuilt in our own words / code; no book text or artwork copied.", color=GREY, f=font_s)

out = "ken_goldman_supplement.png"
img.save(out)
print("saved:", out, img.size, "mode:", img.mode)
px = img.load()
print("foot outline pixel (300,120):", px[300, 120])
print("contrapposto plumbline pixel (1250,1400):", px[1250, 1400])
print("gesture line-of-action pixel:", px[460, 1930])
print("value scale pixel (1095,2260):", px[1095, 2260])
print("OK — supplement systems drawn.")
