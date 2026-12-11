#!/usr/bin/env python3
"""Pose-construction demo for Hart, Figure It Out! Drawing Essential Poses.

Rebuilds the book's core mechanics in code (own implementation):
 1. Line of Action — a curved spine line, never a straight stick.
 2. Contract / stretch — one side of the torso shortens, the other lengthens.
 3. Opposing forces / equilibrium — torso leans one way, hips+legs the other.
 4. Counterpoise — arms mirror each other (one up, one down / one bent, one straight).
 5. Leg mechanics — one leg under the body frees the other; walk crosses at the feet.

Output: hart_figure_poses.png (4 panels, 1600x900).
Verified with Pillow 10.2.0.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
BG = (250, 248, 242)
INK = (35, 35, 40)
RED = (200, 40, 40)      # line of action / force lines
BLUE = (40, 90, 200)     # construction / centre line
GREY = (150, 150, 155)
GOLD = (180, 140, 40)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except OSError:
    font = ImageFont.load_default()
    small = font


def curve(points, color, width=4):
    """Draw a smooth polyline through sampled points."""
    d.line(points, fill=color, width=width, joint="curve")


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


def head(cx, cy, r=22):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)


def limb(a, b, color=INK, width=5):
    d.line([a, b], fill=color, width=width)


def torso_segment(top, bottom, half_w, color=INK, width=4):
    """Torso as two curved sides between shoulder and hip centres."""
    d.line([top, bottom], fill=color, width=width)
    d.line([(top[0] - half_w, top[1]), (bottom[0] - half_w * 0.8, bottom[1])],
           fill=color, width=3)
    d.line([(top[0] + half_w, top[1]), (bottom[0] + half_w * 0.8, bottom[1])],
           fill=color, width=3)


def panel_title(x, y, text):
    d.text((x, y), text, fill=INK, font=font)


def figure_stiff(ox, oy, s=1.0):
    """Panel 1a: straight stick spine — the stiff pose Hart warns about."""
    head(ox, oy, int(22 * s))
    d.line([(ox, oy + 22), (ox, oy + 150)], fill=GREY, width=5)          # straight spine
    d.line([(ox - 55, oy + 55), (ox + 55, oy + 55)], fill=GREY, width=4)  # level shoulders
    d.line([(ox - 45, oy + 150), (ox + 45, oy + 150)], fill=GREY, width=4)
    limb((ox - 55, oy + 55), (ox - 55, oy + 150), GREY)
    limb((ox + 55, oy + 55), (ox + 55, oy + 150), GREY)
    limb((ox - 45, oy + 150), (ox - 45, oy + 260), GREY)
    limb((ox + 45, oy + 150), (ox + 45, oy + 260), GREY)


def figure_natural(ox, oy):
    """Panel 1b: same pose, spine curved — torso out, legs in (counterpoise)."""
    spine = bezier((ox + 6, oy + 22), (ox + 26, oy + 70), (ox - 14, oy + 110), (ox - 6, oy + 150))
    curve(spine, RED, 4)  # line of action
    head(ox + 8, oy)
    shoulder_l, shoulder_r = (ox - 48, oy + 52), (ox + 58, oy + 48)
    hip_l, hip_r = (ox - 30, oy + 150), (ox + 22, oy + 152)
    d.line([shoulder_l, shoulder_r], fill=INK, width=4)
    d.line([hip_l, hip_r], fill=INK, width=4)
    limb(shoulder_l, (ox - 62, oy + 148), INK)
    limb(shoulder_r, (ox + 70, oy + 142), INK)
    limb(hip_l, (ox - 52, oy + 258), INK)
    limb(hip_r, (ox + 8, oy + 260), INK)
    # feet: one under body, one free
    d.line([(ox - 52, oy + 258), (ox - 40, oy + 262)], fill=INK, width=4)
    d.line([(ox + 8, oy + 260), (ox + 22, oy + 264)], fill=INK, width=4)


def figure_contract_stretch(ox, oy):
    """Panel 2: bend at the waist — left side contracts, right side stretches."""
    head(ox, oy)
    # torso sides: left side short (contracted), right side long (stretched)
    left_side = bezier((ox - 50, oy + 50), (ox - 58, oy + 95), (ox - 30, oy + 130), (ox - 28, oy + 148))
    right_side = bezier((ox + 50, oy + 50), (ox + 62, oy + 100), (ox + 40, oy + 140), (ox + 30, oy + 152))
    curve(left_side, RED, 4)    # contracted side (short, pinched)
    curve(right_side, BLUE, 4)   # stretched side (long)
    d.line([(ox - 50, oy + 50), (ox + 50, oy + 50)], fill=INK, width=4)
    d.line([(ox - 28, oy + 148), (ox + 30, oy + 152)], fill=INK, width=4)
    d.text((ox - 180, oy + 95), "contract", fill=RED, font=small)
    d.text((ox + 110, oy + 105), "stretch", fill=BLUE, font=small)
    limb((ox - 50, oy + 50), (ox - 70, oy + 140), INK)
    limb((ox + 50, oy + 50), (ox + 78, oy + 135), INK)
    limb((ox - 28, oy + 148), (ox - 44, oy + 258), INK)
    limb((ox + 30, oy + 152), (ox + 46, oy + 258), INK)


def figure_counterpoise(ox, oy):
    """Panel 3: arms mirror — one bent up, one straight down; shoulders diagonal."""
    head(ox, oy)
    d.line([(ox - 52, oy + 62), (ox + 52, oy + 42)], fill=INK, width=4)  # diagonal shoulders
    d.line([(ox - 40, oy + 150), (ox + 40, oy + 150)], fill=INK, width=4)
    spine = bezier((ox, oy + 22), (ox + 10, oy + 80), (ox - 8, oy + 120), (ox, oy + 150))
    curve(spine, BLUE, 3)
    # left arm: bent, hand on hip (elbow out)
    limb((ox - 52, oy + 62), (ox - 78, oy + 110), INK)
    limb((ox - 78, oy + 110), (ox - 42, oy + 148), INK)
    # right arm: straight down, slightly away from body
    limb((ox + 52, oy + 42), (ox + 74, oy + 150), INK)
    limb((ox - 40, oy + 150), (ox - 48, oy + 258), INK)
    limb((ox + 40, oy + 150), (ox + 52, oy + 258), INK)
    d.text((ox + 110, oy + 175), "mirror arms", fill=GOLD, font=small)


def figure_walk(ox, oy):
    """Panel 4: the walk — legs cross at the feet/ankles, back foot overlapped."""
    head(ox + 4, oy)
    spine = bezier((ox + 4, oy + 22), (ox + 14, oy + 80), (ox - 4, oy + 120), (ox, oy + 150))
    curve(spine, RED, 4)
    d.line([(ox - 48, oy + 52), (ox + 56, oy + 50)], fill=INK, width=4)
    d.line([(ox - 38, oy + 150), (ox + 38, oy + 150)], fill=INK, width=4)
    limb((ox - 48, oy + 52), (ox - 66, oy + 140), INK)
    limb((ox + 56, oy + 50), (ox + 40, oy + 138), INK)  # arm behind hip (runway style)
    # front leg crosses over back leg at the ankle
    limb((ox - 38, oy + 150), (ox + 6, oy + 205), INK)
    limb((ox + 6, oy + 205), (ox + 18, oy + 258), INK)
    limb((ox + 38, oy + 150), (ox + 2, oy + 208), GREY)
    limb((ox + 2, oy + 208), (ox - 14, oy + 258), GREY)
    d.text((ox - 90, oy + 270), "legs cross at feet", fill=INK, font=small)


# ---- layout: 4 panels ----
panel_title(40, 30, "1. Stiff vs Natural")
figure_stiff(180, 120)
figure_natural(330, 120)
d.text((120, 400), "straight = stiff", fill=GREY, font=small)
d.text((270, 400), "curved = alive", fill=RED, font=small)

panel_title(820, 30, "2. Contract one side, stretch the other")
figure_contract_stretch(1010, 120)
d.text((860, 400), "bend at the waist: short side pinches, long side stretches", fill=INK, font=small)

panel_title(40, 480, "3. Counterpoise: arms mirror each other")
figure_counterpoise(220, 560)

panel_title(820, 480, "4. The walk: legs cross at the feet/ankles")
figure_walk(1010, 560)

d.line([(800, 20), (800, 880)], fill=GREY, width=2)
d.line([(20, 450), (1580, 450)], fill=GREY, width=2)

out = "/home/hatch/workspace/living-pen-build/teach/scribd/hart_figure_poses.png"
img.save(out)
print("saved", out, img.size)
# sanity checks: image non-blank, red line-of-action pixels present
px = img.load()
reds = sum(1 for x in range(0, W, 4) for y in range(0, H, 4)
           if px[x, y][0] > 150 and px[x, y][1] < 90 and px[x, y][2] < 90)
print("red line-of-action sample pixels:", reds)
assert reds > 50, "line of action not drawn!"
print("OK: 4 pose-construction panels rendered")
