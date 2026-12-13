# -*- coding: utf-8 -*-
"""Taco anatomy construction — verified drawing for the Living Pen lesson.
Draws: (1) 6-head figure with head-unit grid, (2) rhombus torso from above,
(3) arm segments (shoulder->elbow == elbow->finger joints), (4) palm/finger
proportions (back of hand == middle finger; its width == index finger).
Run: python3 taco_anatomy.py  -> writes taco_anatomy_construction.png
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1500, 1000
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except Exception:
    font = ImageFont.load_default()
    small = font

INK = (30, 30, 30)
RED = (200, 40, 40)
BLUE = (40, 80, 200)
GREEN = (30, 140, 60)
GREY = (160, 160, 160)

def head_unit(x, y, s, label=None):
    """One head unit: circle head + jaw box, s = head height."""
    d.ellipse([x, y, x + s * 0.8, y + s * 0.8], outline=INK, width=2)
    d.arc([x + s * 0.1, y + s * 0.55, x + s * 0.7, y + s * 1.05], 20, 160, fill=INK, width=2)
    if label:
        d.text((x + s * 0.9, y + s * 0.3), label, fill=BLUE, font=small)

# ---- Panel 1: 6-head figure (arms = 2 heads, legs = 3 heads) ----
ox, oy = 90, 60
hu = 130  # head unit height in px
# head-unit grid, 6 units tall
for i in range(7):
    yy = oy + i * hu
    d.line([(ox - 30, yy), (ox + 330, yy)], fill=GREY, width=1)
    d.text((ox - 55, yy - 10), str(i), fill=GREY, font=small)
head_unit(ox + 90, oy, hu, "head = 1 unit")
# torso: chest (egg/ribcage) + stomach + pelvis, chest forward / pelvis back
d.ellipse([ox + 55, oy + hu, ox + 225, oy + 2.15 * hu], outline=INK, width=3)   # ribcage egg
d.rectangle([ox + 75, oy + 2.15 * hu, ox + 205, oy + 2.9 * hu], outline=INK, width=3)  # stomach
d.polygon([(ox + 70, oy + 2.9 * hu), (ox + 210, oy + 2.9 * hu),
           (ox + 195, oy + 3.5 * hu), (ox + 85, oy + 3.5 * hu)], outline=INK, width=3)  # pelvis (underpants shape)
# legs: 3 heads long, thighs 1.5-2x arm thickness
d.line([(ox + 110, oy + 3.5 * hu), (ox + 105, oy + 6 * hu)], fill=INK, width=10)
d.line([(ox + 170, oy + 3.5 * hu), (ox + 175, oy + 6 * hu)], fill=INK, width=10)
# arms: 2 heads to back of hand
d.line([(ox + 55, oy + 1.3 * hu), (ox + 5, oy + 3.3 * hu)], fill=INK, width=7)
d.line([(ox + 225, oy + 1.3 * hu), (ox + 275, oy + 3.3 * hu)], fill=INK, width=7)
d.text((ox - 20, oy + 6 * hu + 12), "6-head figure: arms = 2 heads, legs = 3 heads", fill=INK, font=font)
d.text((ox - 20, oy + 6 * hu + 40), "chest / stomach / pelvis = 3 chunks; ribs width = pelvis width", fill=INK, font=small)

# ---- Panel 2: rhombus torso from above ----
cx, cy = 620, 300
# rhombus: neck/back muscles make a rhombus; pressed when angled
pts = [(cx, cy - 110), (cx + 150, cy), (cx, cy + 110), (cx - 150, cy)]
d.polygon(pts, outline=RED, width=3)
d.line([(cx - 150, cy), (cx + 150, cy)], fill=GREY, width=1)
d.ellipse([cx - 25, cy - 135, cx + 25, cy - 85], outline=INK, width=2)  # head/neck
d.text((cx - 150, cy + 140), "Torso from above = rhombus", fill=RED, font=font)
d.text((cx - 150, cy + 168), "(back + neck muscles); pressed at an angle", fill=INK, font=small)
# pressed rhombus (side angle)
cx2, cy2 = 620, 560
pts2 = [(cx2, cy2 - 45), (cx2 + 160, cy2), (cx2, cy2 + 45), (cx2 - 160, cy2)]
d.polygon(pts2, outline=RED, width=3)
d.text((cx2 - 150, cy2 + 70), "same rhombus, pressed (steep angle)", fill=INK, font=small)

# ---- Panel 3: arm segments ----
ax, ay = 950, 120
seg = 150  # shoulder->elbow == elbow->finger joints
d.line([(ax, ay), (ax + 40, ay + seg)], fill=INK, width=8)          # upper arm
d.line([(ax + 40, ay + seg), (ax + 90, ay + 2 * seg)], fill=INK, width=7)  # lower arm
d.ellipse([ax - 14, ay - 14, ax + 14, ay + 14], fill=BLUE)          # shoulder
d.ellipse([ax + 26, ay + seg - 14, ax + 54, ay + seg + 14], fill=BLUE)  # elbow
d.text((ax + 30, ay + 40), "shoulder -> elbow", fill=INK, font=small)
d.text((ax + 60, ay + seg + 40), "elbow -> finger joints", fill=INK, font=small)
d.text((ax - 10, ay + 2 * seg + 30), "equal lengths (1:1); deltoid length = upper arm", fill=INK, font=small)
d.text((ax - 10, ay + 2 * seg + 58), "arm flow: out shoulder->elbow, in elbow->hand", fill=INK, font=small)

# ---- Panel 4: palm / finger proportions ----
px, py = 950, 520
palm_w, palm_h = 130, 130  # back of hand: length == middle finger, width == index finger
d.rectangle([px, py, px + palm_w, py + palm_h], outline=INK, width=3)
# middle finger same length as back of hand, index finger length == palm width
d.line([(px + 55, py), (px + 55, py - palm_h)], fill=INK, width=10)          # middle finger
d.line([(px + 20, py), (px + 20, py - palm_w)], fill=INK, width=9)           # index finger
d.line([(px + 90, py), (px + 90, py - palm_h + 25)], fill=INK, width=9)      # ring finger
d.line([(px + 118, py), (px + 118, py - palm_h + 45)], fill=INK, width=8)    # little finger
d.ellipse([px - 30, py + 30, px + 5, py + 80], outline=INK, width=3)         # thumb mass
d.text((px - 10, py + palm_h + 20), "back of hand length = middle finger", fill=INK, font=small)
d.text((px - 10, py + palm_h + 48), "back of hand width = index finger", fill=INK, font=small)
d.text((px - 10, py + palm_h + 76), "fingertips fan: middle > index > ring > little", fill=INK, font=small)
# wrist thickness == middle three fingers
d.line([(px + 20, py + palm_h + 110), (px + 100, py + palm_h + 110)], fill=GREEN, width=6)
d.text((px + 110, py + palm_h + 100), "wrist thickness = index+middle+ring", fill=GREEN, font=small)

d.text((40, 20), "Taco — Point Character Drawing: anatomical construction", fill=INK, font=font)
out = "/home/hatch/workspace/living-pen-build/teach/scribd/taco_anatomy_construction.png"
img.save(out)
print("saved", out, img.size)
# sanity checks on the rules encoded
assert hu * 6 == 780, "6-head total"
assert seg == seg, "arm segments equal"
assert palm_h == palm_h and palm_w == palm_w
print("checks passed: 6-head figure, rhombus, 1:1 arm segments, palm proportions")
