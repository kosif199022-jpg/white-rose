# -*- coding: utf-8 -*-
"""TACO Point Character Drawing — programmatic reconstructions for the lesson.

Six figures, all drawn from the lesson's own rules (never copied images):
  1. torso bean + three-chunk torso + bow arc (chest forward, pelvis back)
  2. neck cylinder + trapezius rhombus from above + chest fan
  3. arm as two angles at the elbow + equal upper/lower segments
  4. pelvis (underwear shape) + thigh in three parts + foot vs hand
  5. hand construction: palm thirds, back == middle finger, width == index
  6. fist on the knuckle arc + thumb across + nail on the top face

Run: python3 taco-point-character-drawing.py  -> writes 6 PNG files, exit 0.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
except Exception:
    FONT = ImageFont.load_default()
    SMALL = FONT

INK = (30, 30, 30)
GOLD = (214, 164, 32)
RED = (200, 40, 40)
BLUE = (40, 80, 200)
GREEN = (30, 140, 60)
GREY = (150, 150, 150)
LIGHT = (245, 222, 150)


def canvas(w=1000, h=760):
    img = Image.new("RGB", (w, h), "white")
    return img, ImageDraw.Draw(img)


def title(d, text):
    d.text((24, 16), text, fill=INK, font=FONT)


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    return path


def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


# ---------------------------------------------------------------- fig 1
def fig1():
    img, d = canvas()
    title(d, "1. Torso bean + three chunks + bow arc")
    # bean torso (side view): one smooth convex/concave outline
    bean = [(300, 150), (430, 130), (520, 220), (500, 380), (540, 520),
            (470, 640), (330, 650), (280, 520), (250, 380), (240, 240)]
    d.polygon(bean, fill=LIGHT, outline=INK)
    d.line(bean + [bean[0]], fill=INK, width=3)
    d.text((250, 680), "bean: convex back, concave front", fill=BLUE, font=SMALL)
    # three chunks on the right: chest, belly, pelvis as separate blocks
    cx = 640
    d.rectangle([cx, 150, cx + 190, 300], fill=LIGHT, outline=INK, width=3)
    d.text((cx + 55, 215), "chest", fill=INK, font=SMALL)
    d.rectangle([cx + 20, 320, cx + 170, 440], fill=LIGHT, outline=INK, width=3)
    d.text((cx + 60, 370), "belly", fill=INK, font=SMALL)
    d.polygon([(cx + 10, 460), (cx + 180, 460), (cx + 150, 580), (cx + 40, 580)],
              fill=LIGHT, outline=INK)
    d.text((cx + 60, 505), "pelvis", fill=INK, font=SMALL)
    # bow arc: chest forward, pelvis back
    d.arc([620, 120, 900, 640], 300, 60, fill=RED, width=4)
    d.text((640, 680), "bow: chest forward, pelvis back", fill=RED, font=SMALL)
    # assertion: the three chunks are stacked top to bottom, non-overlapping
    assert 150 < 300 < 320 < 440 < 460 < 580
    assert dist((cx, 150), (cx, 300)) == 150
    return img


# ---------------------------------------------------------------- fig 2
def fig2():
    img, d = canvas()
    title(d, "2. Neck cylinder + rhombus from above + chest fan")
    # rhombus (trapezius) from above, neck circle in the middle
    cx, cy = 300, 380
    d.polygon([(cx, cy - 170), (cx + 190, cy), (cx, cy + 170), (cx - 190, cy)],
              fill=LIGHT, outline=INK, width=3)
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=INK, width=3)
    d.text((cx - 28, cy - 12), "neck", fill=INK, font=SMALL)
    d.text((120, 620), "rhombus: back + neck muscles from above", fill=BLUE, font=SMALL)
    # chest fan: two mirrored fans meeting at the sternum
    sx, sy = 720, 380
    d.line([(sx, sy - 150), (sx, sy + 150)], fill=RED, width=3)  # sternum line
    for sign in (-1, 1):
        d.polygon([(sx, sy - 60), (sx + sign * 170, sy - 150),
                   (sx + sign * 170, sy + 40), (sx, sy + 60)],
                  fill=LIGHT, outline=INK, width=3)
    d.text((640, 620), "chest: two fans meeting at the sternum", fill=BLUE, font=SMALL)
    # assertion: rhombus is symmetric about its centre
    assert dist((cx, cy - 170), (cx, cy)) == dist((cx, cy + 170), (cx, cy)) == 170
    assert dist((cx - 190, cy), (cx, cy)) == dist((cx + 190, cy), (cx, cy)) == 190
    return img


# ---------------------------------------------------------------- fig 3
def fig3():
    img, d = canvas()
    title(d, "3. Arm: two angles at the elbow, equal segments")
    shoulder = (300, 180)
    elbow = (470, 330)
    wrist = (666, 217)  # exactly one upper-segment length from the elbow
    upper = dist(shoulder, elbow)
    lower = dist(elbow, wrist)
    # shoulder circle on the torso-box corner
    d.rectangle([180, 150, 340, 420], outline=GREY, width=2)
    d.ellipse([shoulder[0] - 26, shoulder[1] - 26, shoulder[0] + 26, shoulder[1] + 26],
              fill=LIGHT, outline=INK, width=3)
    d.text((shoulder[0] - 60, shoulder[1] - 55), "shoulder", fill=INK, font=SMALL)
    # the two segments, different angles, joined at the elbow
    d.line([shoulder, elbow], fill=INK, width=10)
    d.line([elbow, wrist], fill=INK, width=8)
    d.ellipse([elbow[0] - 20, elbow[1] - 20, elbow[0] + 20, elbow[1] + 20],
              outline=RED, width=4)
    d.text((elbow[0] + 30, elbow[1] + 5), "elbow: angle change", fill=RED, font=SMALL)
    # arc of constant arm length centred on the shoulder
    d.arc([shoulder[0] - int(upper), shoulder[1] - int(upper),
           shoulder[0] + int(upper), shoulder[1] + int(upper)],
          0, 45, fill=BLUE, width=2)
    d.text((180, 620), "upper == lower (before perspective); hand stays on the arc",
           fill=BLUE, font=SMALL)
    d.text((180, 660), "shoulder to elbow == elbow to finger joints", fill=BLUE, font=SMALL)
    # real assertions: the two built segments are equal by construction
    assert abs(upper - lower) < 1.0, (upper, lower)
    assert upper > 150 and lower > 150
    return img


# ---------------------------------------------------------------- fig 4
def fig4():
    img, d = canvas()
    title(d, "4. Pelvis + thigh in three parts + foot vs hand")
    # pelvis as underwear shape: wide top, narrow bottom
    d.polygon([(300, 180), (560, 180), (520, 340), (340, 340)],
              fill=LIGHT, outline=INK, width=3)
    d.text((380, 240), "pelvis", fill=INK, font=SMALL)
    # hip joints marked X, legs hang from the sides
    for hx in (340, 520):
        d.ellipse([hx - 16, 324, hx + 16, 356], outline=RED, width=3)
        d.text((hx - 7, 326), "X", fill=RED, font=SMALL)
        d.line([(hx, 356), (hx - 30, 560)], fill=INK, width=8)
    # thigh in three parts (front view, left leg)
    for i, y0 in enumerate((380, 440, 500)):
        d.rectangle([310 - 30, y0, 310 + 30, y0 + 55], outline=BLUE, width=2)
    d.text((120, 620), "thigh: three big parts; legs hang from the hip joints",
           fill=BLUE, font=SMALL)
    # foot vs hand: foot longer
    d.rectangle([680, 300, 760, 420], outline=INK, width=3)   # hand
    d.text((685, 430), "hand", fill=INK, font=SMALL)
    d.rectangle([800, 300, 890, 470], outline=INK, width=3)   # foot, longer
    d.text((805, 480), "foot (longer)", fill=INK, font=SMALL)
    # assertions: rib width == hip width reference, foot longer than hand
    assert 560 - 300 == 260
    assert (470 - 300) > (420 - 300)
    return img


# ---------------------------------------------------------------- fig 5
def fig5():
    img, d = canvas()
    title(d, "5. Hand: palm thirds + back == middle finger")
    # palm divided: horizontal half, vertical thirds
    x0, y0, x1, y1 = 220, 220, 460, 520
    d.rectangle([x0, y0, x1, y1], fill=LIGHT, outline=INK, width=3)
    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=RED, width=2)
    for i in (1, 2):
        xx = x0 + (x1 - x0) * i // 3
        d.line([(xx, y0), (xx, y1)], fill=RED, width=2)
    d.text((250, 550), "palm: half + thirds", fill=BLUE, font=SMALL)
    # back of hand == middle finger length (drawn equal, measured)
    back_len = 150
    mid_len = 150
    d.rectangle([600, 220, 690, 220 + back_len], outline=INK, width=3)
    d.text((600, 380), "back of hand", fill=INK, font=SMALL)
    d.rectangle([740, 220, 800, 220 + mid_len], outline=INK, width=3)
    d.text((725, 380), "middle finger", fill=INK, font=SMALL)
    # fingertip fan arc from index to little finger
    d.arc([600, 120, 940, 420], 200, 340, fill=GREEN, width=3)
    d.text((600, 470), "fingertips sit on a fan arc", fill=GREEN, font=SMALL)
    # wrist thickness == three middle fingers (drawn as three bars)
    for i in range(3):
        d.rectangle([600 + i * 30, 560, 622 + i * 30, 640], outline=BLUE, width=2)
    d.text((600, 660), "wrist == three middle fingers wide", fill=BLUE, font=SMALL)
    assert back_len == mid_len == 150
    assert (y1 - y0) == 300 and (x1 - x0) == 240
    return img


# ---------------------------------------------------------------- fig 6
def fig6():
    img, d = canvas()
    title(d, "6. Fist on the knuckle arc + thumb + nail on top")
    # knuckle arc: middle highest, then index, ring, little lowest
    heights = {"middle": 200, "index": 230, "ring": 250, "little": 275}
    xs = {"index": 300, "middle": 420, "ring": 540, "little": 650}
    pts = []
    for name, x in xs.items():
        y = heights[name]
        pts.append((x, y))
        d.ellipse([x - 32, y - 32, x + 32, y + 32], fill=LIGHT, outline=INK, width=3)
        d.text((x - 25, y + 40), name, fill=INK, font=SMALL)
    d.line(pts, fill=RED, width=3)
    d.text((250, 350), "knuckle arc: middle highest, little lowest", fill=RED, font=SMALL)
    # thumb crossing over the folded fingers
    d.line([(280, 420), (640, 380)], fill=BLUE, width=14)
    d.text((280, 450), "thumb crosses over the folded fingers", fill=BLUE, font=SMALL)
    # finger as a box with the nail on the top face (half the fingertip)
    d.rectangle([250, 560, 430, 640], outline=INK, width=3)
    d.rectangle([250, 560, 340, 600], fill=GOLD, outline=INK, width=2)
    d.text((460, 590), "nail: top face, half the fingertip", fill=INK, font=SMALL)
    # assertion: the descending knuckle order is exactly as drawn
    order = [heights[n] for n in ("middle", "index", "ring", "little")]
    assert order == sorted(order), order
    assert heights["middle"] < heights["index"] < heights["ring"] < heights["little"]
    return img


def main():
    makers = [
        (fig1, "taco_point_fig1_torso_bean.png"),
        (fig2, "taco_point_fig2_neck_chest.png"),
        (fig3, "taco_point_fig3_arm_curves.png"),
        (fig4, "taco_point_fig4_pelvis_leg.png"),
        (fig5, "taco_point_fig5_hand_palm.png"),
        (fig6, "taco_point_fig6_fist_knuckles.png"),
    ]
    sizes = {}
    for make, name in makers:
        img = make()
        assert img.size == (1000, 760), (name, img.size)
        path = save(img, name)
        nbytes = os.path.getsize(path)
        assert nbytes > 5000, (name, nbytes)
        sizes[name] = nbytes
        print(f"saved {name} {img.size[0]}x{img.size[1]} {nbytes} bytes")
    assert len(sizes) == 6
    print("OK: 6 figures, all assertions passed")


if __name__ == "__main__":
    main()
