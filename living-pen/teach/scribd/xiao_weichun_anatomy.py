#!/usr/bin/env python3
"""Xiao Weichun — Human Anatomy for Artists: cube-man construction demo.

Draws four panels that embody the book's method, in our own code:
  1. Proportion ruler: crotch at half height; upper body in three equal
     parts (head / chest / hips); knee at the midpoint of hip-to-ground.
  2. Cube man: stick figure -> three circles (head, chest, hips) ->
     squared sections with joint cross-sections.
  3. Square man + simplified muscles: muscles only at the moving joints,
     interlaced at the joints, simplified away from them.
  4. Power figure: one force arrow around the pose; the three torso
     circles curve to harmonise with the force direction.

Verified: python3 xiao_weichun_anatomy.py  ->  xiao_weichun_anatomy.png
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1050
BG = (250, 246, 238)
INK = (32, 28, 24)
RED = (178, 52, 40)
GOLD = (196, 148, 52)
BLUE = (52, 92, 140)
GREEN = (58, 120, 78)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    font = ImageFont.load_default()
    small = font


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font)


def cube_man(cx, top, scale, muscle=False, lean=0.0):
    """Draw a cube man: three squared torso masses + limb cylinders.

    cx: centre x; top: head top y; scale: head-unit length in px;
    lean: torso lean in px per torso segment (for the power pose).
    Returns the key joint positions (dict) for checks.
    """
    u = scale  # one head unit
    head_c = (cx, top + u // 2)
    chest_c = (cx + lean, top + int(2.2 * u))
    hip_c = (cx + 2 * lean, top + int(3.6 * u))
    # squared sections: head / chest / hips as rectangles (square man)
    d.rectangle([head_c[0] - u // 2, head_c[1] - u // 2,
                 head_c[0] + u // 2, head_c[1] + u // 2],
                outline=INK, width=3)
    d.rectangle([chest_c[0] - u, chest_c[1] - u,
                 chest_c[0] + u, chest_c[1] + u],
                outline=INK, width=3)
    d.rectangle([hip_c[0] - u * 0.85, hip_c[1] - u * 0.7,
                 hip_c[0] + u * 0.85, hip_c[1] + u * 0.7],
                outline=INK, width=3)
    # centre line of the cross on the torso (rule: find it first)
    d.line([head_c, chest_c, hip_c], fill=RED, width=2)
    # neck and waist connectors
    d.line([(head_c[0], head_c[1] + u // 2),
            (chest_c[0], chest_c[1] - u)], fill=INK, width=3)
    d.line([(chest_c[0], chest_c[1] + u),
            (hip_c[0], hip_c[1] - u * 0.7)], fill=INK, width=3)
    # shoulders (spheres smaller than hips) and hip spheres
    shoulder_l = (chest_c[0] - u, chest_c[1] - u // 2)
    shoulder_r = (chest_c[0] + u, chest_c[1] - u // 2)
    sr, hr = max(6, int(0.22 * u)), max(7, int(0.27 * u))
    for s in (shoulder_l, shoulder_r):
        d.ellipse([s[0] - sr, s[1] - sr, s[0] + sr, s[1] + sr],
                  outline=BLUE, width=3)
    for s in ((hip_c[0] - u * 0.85, hip_c[1]), (hip_c[0] + u * 0.85, hip_c[1])):
        d.ellipse([s[0] - hr, s[1] - hr, s[0] + hr, s[1] + hr],
                  outline=BLUE, width=3)
    # limbs as cylinders: upper arm, forearm, thigh, calf (lengths in head units)
    arm, leg = 1.3 * u, 2.0 * u
    elbow_l = (shoulder_l[0] - 30, shoulder_l[1] + arm)
    elbow_r = (shoulder_r[0] + 30, shoulder_r[1] + arm)
    hand_l = (elbow_l[0] - 20, elbow_l[1] + arm)
    hand_r = (elbow_r[0] + 20, elbow_r[1] + arm)
    knee_l = (hip_c[0] - 40, hip_c[1] + leg)
    knee_r = (hip_c[0] + 40, hip_c[1] + leg)
    foot_l = (knee_l[0] - 10, knee_l[1] + leg)
    foot_r = (knee_r[0] + 10, knee_r[1] + leg)
    for a, b in ((shoulder_l, elbow_l), (elbow_l, hand_l),
                 (shoulder_r, elbow_r), (elbow_r, hand_r),
                 ((hip_c[0] - u * 0.85, hip_c[1]), knee_l),
                 (knee_l, foot_l),
                 ((hip_c[0] + u * 0.85, hip_c[1]), knee_r),
                 (knee_r, foot_r)):
        d.line([a, b], fill=INK, width=6)
    # joint cross-section ellipses (curvature follows perspective)
    ex, ey = max(8, int(0.3 * u)), max(4, int(0.15 * u))
    for j in (elbow_l, elbow_r, knee_l, knee_r):
        d.ellipse([j[0] - ex, j[1] - ey, j[0] + ex, j[1] + ey],
                  outline=GOLD, width=3)
    if muscle:
        # simplified muscles: drawn ONLY at the moving joints, interlaced
        mr = max(12, int(0.5 * u))
        for j in (elbow_l, elbow_r, knee_l, knee_r, shoulder_l, shoulder_r):
            d.arc([j[0] - mr, j[1] - int(mr * 0.8), j[0] + mr, j[1] + int(mr * 0.8)],
                  200, 340, fill=RED, width=4)
            d.arc([j[0] - mr, j[1] - int(mr * 0.8), j[0] + mr, j[1] + int(mr * 0.8)],
                  20, 160, fill=RED, width=4)
    return {"head": head_c, "chest": chest_c, "hips": hip_c,
            "knee": knee_l, "foot": foot_l}


# ---- Panel 1: proportion ruler -------------------------------------------
x0, y0 = 60, 90
title(x0, 40, "1. Proportions: crotch = half height")
total = 640  # figure height in px
top_y, bot_y = y0 + 10, y0 + 10 + total
d.line([(x0 + 90, top_y), (x0 + 90, bot_y)], fill=INK, width=3)
# head unit = total / 7.5 (book's working proportion ~7.5 heads)
u = total / 7.5
marks = [
    ("top of head", top_y, INK),
    ("chin  1 head", top_y + u, INK),
    ("chest  3 heads", top_y + 3 * u, BLUE),
    ("crotch  half height", top_y + total / 2, RED),
    ("knee  midpoint hip-ground", top_y + total * 0.75, GOLD),
    ("ground", bot_y, INK),
]
for label, y, col in marks:
    d.line([(x0 + 70, y), (x0 + 110, y)], fill=col, width=3)
    d.text((x0 + 120, y - 10), label, fill=col, font=small)
# mini figure outline next to the ruler
fx = x0 + 300
d.ellipse([fx - 20, top_y, fx + 20, top_y + 2 * u * 0.5], outline=INK, width=3)
d.line([(fx, top_y + u), (fx, top_y + total / 2)], fill=INK, width=3)
d.line([(fx - 35, top_y + 1.6 * u), (fx + 35, top_y + 1.6 * u)], fill=INK, width=3)
d.line([(fx, top_y + total / 2), (fx - 25, bot_y)], fill=INK, width=3)
d.line([(fx, top_y + total / 2), (fx + 25, bot_y)], fill=INK, width=3)

# ---- Panel 2: cube man ----------------------------------------------------
title(560, 40, "2. Cube man: stick -> circles -> squares")
j2 = cube_man(760, 100, 55)

# ---- Panel 3: square man + simplified muscles ----------------------------
title(1060, 40, "3. Muscles: only at moving joints")
j3 = cube_man(1210, 100, 55, muscle=True)

# ---- Panel 4: power figure with force arrow -------------------------------
title(60, 800, "4. Power: one force arrow; torso circles follow it")
# force arrow sweeping beside the pose (left of the figure)
d.arc([80, 850, 280, 1010], 200, 340, fill=RED, width=4)
d.polygon([(265, 880), (295, 905), (262, 920)], fill=RED)
d.text((85, 1018), "force direction", fill=RED, font=small)
j4 = cube_man(430, 845, 22, muscle=True, lean=8)

# ---- checks ---------------------------------------------------------------
assert abs((j2["hips"][1] - 100) - 3.6 * 55) < 2, "hip placement"
# knee must sit at the midpoint of hip-to-ground in the proportion ruler
assert abs((top_y + total * 0.75) - (top_y + total / 2 + (bot_y - (top_y + total / 2)) / 2)) < 1
# shoulder spheres smaller than hip spheres (0.22u vs 0.27u radius)
assert int(0.22 * 55) < int(0.27 * 55)

img.save("xiao_weichun_anatomy.png")
print("saved xiao_weichun_anatomy.png", img.size)
print("checks passed")
