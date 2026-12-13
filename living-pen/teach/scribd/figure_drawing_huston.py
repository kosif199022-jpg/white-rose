#!/usr/bin/env python3
"""Figure Drawing for Artists (Steve Huston) — runnable teaching plates.

Original schematic demos built from the ideas actually read in the book
(Scribd doc 543269761, full text layer, 2026-12-02). They are teaching
diagrams, NOT copies of Huston's drawings.

Plates:
  1. three_forms.png     — sphere / tube / box, drawn with curved sides only
  2. wave_figure.png     — contrapposto: the wave through head-ribs-hips-legs
  3. two_value.png       — two-value system: form + shadow shape + halftone
  4. perspective.png     — tubes under different eye levels / tilts
  5. head_construction.png — egg head, centreline, whistle notch, keystone
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800
PAPER = (250, 244, 230)
INK = (35, 32, 28)
RED = (200, 40, 30)
TEAL = (0, 130, 130)
GREY = (120, 115, 105)
LIGHT = (225, 215, 200)
SHADOW = (90, 80, 70)
MID = (160, 150, 138)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()


def canvas(title):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((40, 24), title, fill=INK, font=FONT_B)
    d.line([(40, 66), (W - 40, 66)], fill=GREY, width=2)
    return img, d


def qbez(p0, p1, p2, n=60):
    """Quadratic bezier sample points."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def cbez(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
             + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
             + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    return pts


def curve(d, pts, fill, width=4):
    d.line(pts, fill=fill, width=width, joint="curve")


# ---------------------------------------------------------------- plate 1
def plate1():
    img, d = canvas("Plate 1 — The three basic forms (no straight lines)")
    # Sphere: circle + long-axis curve; a sphere alone shows no position.
    cx, cy, r = 220, 380, 130
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=4)
    curve(d, qbez((cx - r, cy), (cx, cy - 40), (cx + r, cy)), TEAL, 4)
    d.text((cx - 90, cy + r + 24), "SPHERE — ball", fill=INK, font=FONT)
    d.text((cx - 150, cy + r + 58), "no corners = no position", fill=GREY, font=FONT_S)

    # Tube: two curved sides + elliptical ends ("movement over the form").
    tx0, tx1, ty0, ty1 = 480, 700, 230, 560
    left = cbez((tx0, ty0), (tx0 - 40, 360), (tx0 + 30, 480), (tx0, ty1))
    right = cbez((tx1, ty0), (tx1 + 50, 360), (tx1 - 20, 480), (tx1, ty1))
    curve(d, left, INK, 4)
    curve(d, right, INK, 4)
    d.ellipse([tx0 - 12, ty0 - 26, tx1 + 12, ty0 + 26], outline=INK, width=4)
    d.ellipse([tx0 - 12, ty1 - 26, tx1 + 12, ty1 + 26], outline=INK, width=4)
    # gesture = the bulging (convex) side, drawn in red
    curve(d, cbez((tx0 + 8, ty0 + 20), (tx0 - 30, 360), (tx0 + 40, 480), (tx0 + 8, ty1 - 20)), RED, 5)
    d.text((tx0 - 40, ty1 + 40), "TUBE — build the ends on", fill=INK, font=FONT)
    d.text((tx0 - 40, ty1 + 74), "or it lies flat (red = gesture)", fill=GREY, font=FONT_S)

    # Box: four curved sides, no straight edge — lively, not mechanical.
    bx0, by0, bx1, by1 = 830, 250, 1060, 540
    top = qbez((bx0, by0), ((bx0 + bx1) / 2, by0 - 45), (bx1, by0))
    bot = qbez((bx0, by1), ((bx0 + bx1) / 2, by1 + 45), (bx1, by1))
    lft = qbez((bx0, by0), (bx0 - 45, (by0 + by1) / 2), (bx0, by1))
    rgt = qbez((bx1, by0), (bx1 + 45, (by0 + by1) / 2), (bx1, by1))
    for side in (top, bot, lft, rgt):
        curve(d, side, INK, 4)
    d.line([(bx0, by0), (bx0 + 55, by0 - 55)], fill=INK, width=3)
    d.line([(bx1, by0), (bx1 + 55, by0 - 55)], fill=INK, width=3)
    d.line([(bx0 + 55, by0 - 55), (bx1 + 55, by0 - 55)], fill=INK, width=3)
    d.text((bx0 - 30, by1 + 40), "BOX — corners = structure", fill=INK, font=FONT)
    d.text((bx0 - 30, by1 + 74), "even a box needs no straight line", fill=GREY, font=FONT_S)
    img.save(os.path.join(OUT, "huston_plate1_three_forms.png"))


# ---------------------------------------------------------------- plate 2
def plate2():
    img, d = canvas("Plate 2 — Gesture composes: the wave (contrapposto)")
    # Wave line running head -> ribs -> hips -> legs (G1..G5, alternating sides)
    wave = cbez((600, 130), (520, 260), (700, 420), (560, 560))
    wave += cbez((560, 560), (500, 640), (660, 700), (620, 760))[1:]
    curve(d, wave, RED, 5)
    # Head: egg on the wave
    d.ellipse([555, 105, 645, 195], outline=INK, width=4)
    d.text((660, 130), "head — egg", fill=INK, font=FONT_S)
    # Rib cage: bulging box, tilted one way
    d.polygon([(520, 250), (665, 235), (680, 380), (540, 395)], outline=INK, width=4)
    d.text((700, 290), "ribs tilt \\", fill=INK, font=FONT_S)
    # Waist: two simple lines
    d.line([(560, 395), (545, 450)], fill=INK, width=4)
    d.line([(660, 385), (675, 445)], fill=INK, width=4)
    # Hips: egg tilted the other way (contrapposto)
    d.polygon([(530, 450), (690, 440), (665, 545), (555, 555)], outline=INK, width=4)
    d.text((700, 490), "hips tilt /", fill=INK, font=FONT_S)
    # Legs: full thigh, thin shin — S-curve
    curve(d, cbez((575, 555), (540, 620), (620, 660), (585, 745)), INK, 4)
    curve(d, cbez((640, 550), (680, 620), (640, 670), (660, 745)), INK, 4)
    d.text((330, 700), "legs: B / S curve", fill=INK, font=FONT_S)
    # Zigzag variant (compressed wave = action)
    zx, zy = 880, 150
    zig = [(zx, zy), (zx + 90, zy + 70), (zx - 10, zy + 140), (zx + 90, zy + 210),
           (zx, zy + 280), (zx + 80, zy + 350), (zx + 10, zy + 420)]
    d.line(zig, fill=TEAL, width=4, joint="curve")
    d.text((850, zy + 445), "compressed wave = zigzag", fill=INK, font=FONT)
    d.text((850, zy + 488), "wave = calm · zigzag = action", fill=GREY, font=FONT_S)
    d.text((850, zy + 545), "shoulders tilt against hips:", fill=INK, font=FONT_S)
    d.text((850, zy + 578), "one side stretches,", fill=INK, font=FONT_S)
    d.text((850, zy + 611), "the other pinches.", fill=INK, font=FONT_S)
    img.save(os.path.join(OUT, "huston_plate2_wave_contrapposto.png"))


# ---------------------------------------------------------------- plate 3
def plate3():
    img, d = canvas("Plate 3 — Two-value system: form, shadow shape, halftone")
    # Ball with shadow shape (soft core edge) + halftone gradation
    cx, cy, r = 250, 400, 140
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=4)
    # shadow shape: right-hand crescent
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=-55, end=55, fill=SHADOW)
    # halftone: a mid band between light and shadow
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=-95, end=-55, fill=MID)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=4)
    # highlight: small corner of light, kept away from the shadow edge
    d.ellipse([cx - 95, cy - 95, cx - 35, cy - 35], fill=(255, 252, 245), outline=INK, width=2)
    d.text((cx - 110, cy + r + 24), "BALL — 3 steps + halftone", fill=INK, font=FONT)
    d.text((cx - 130, cy + r + 58), "1 form · 2 shadow shape · 3 darker value", fill=GREY, font=FONT_S)
    d.text((cx - 130, cy + r + 88), "4 halftone gradation (rounds the corner)", fill=GREY, font=FONT_S)

    # Tube with shadow
    tx0, tx1, ty0, ty1 = 520, 700, 250, 560
    d.polygon([(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)], fill=LIGHT, outline=INK)
    d.polygon([(tx0 + 90, ty0), (tx1, ty0), (tx1, ty1), (tx0 + 90, ty1)], fill=SHADOW)
    d.polygon([(tx0 + 55, ty0), (tx1 - 0, ty0), (tx1, ty1), (tx0 + 55, ty1)], fill=MID)
    d.polygon([(tx0 + 90, ty0), (tx1, ty0), (tx1, ty1), (tx0 + 90, ty1)], fill=SHADOW)
    d.ellipse([tx0 - 8, ty0 - 22, tx1 + 8, ty0 + 22], outline=INK, width=4)
    d.ellipse([tx0 - 8, ty1 - 22, tx1 + 8, ty1 + 22], outline=INK, width=4)
    d.text((tx0 - 30, ty1 + 40), "TUBE — box logic", fill=INK, font=FONT)
    d.text((tx0 - 30, ty1 + 74), "shadow edge = the corner", fill=GREY, font=FONT_S)

    # Squint test: grouped darks vs lights
    d.text((830, 220), "SQUINT TEST", fill=INK, font=FONT_B)
    for i, (x0, v) in enumerate([(830, SHADOW), (950, SHADOW), (1070, LIGHT)]):
        d.rectangle([x0, 280, x0 + 90, 400], fill=v, outline=INK, width=3)
    d.text((830, 420), "darks stay dark,", fill=INK, font=FONT_S)
    d.text((830, 450), "lights stay light —", fill=INK, font=FONT_S)
    d.text((830, 480), "the two must not compete.", fill=INK, font=FONT_S)
    d.text((830, 540), "Rule 1: different value", fill=RED, font=FONT)
    d.text((830, 574), "= different plane.", fill=RED, font=FONT)
    d.text((830, 630), "Rule 2: everything that", fill=TEAL, font=FONT)
    d.text((830, 664), "receives light is a", fill=TEAL, font=FONT)
    d.text((830, 698), "source of light.", fill=TEAL, font=FONT)
    img.save(os.path.join(OUT, "huston_plate3_two_value.png"))


# ---------------------------------------------------------------- plate 4
def plate4():
    img, d = canvas("Plate 4 — Perspective = position: lean, tilt, face (eye level)")
    # Eye level line
    d.line([(60, 400), (W - 60, 400)], fill=TEAL, width=3)
    d.text((W - 260, 372), "EYE LEVEL", fill=TEAL, font=FONT)

    def tube(cx, top, bot, tilt_deg, label, note):
        """A tube drawn with elliptical ends whose curvature depends on tilt
        and on which side of the eye level it sits."""
        w = 90
        tilt = math.radians(tilt_deg)
        dx = int(math.sin(tilt) * 40)
        x0, x1 = cx - w, cx + w
        # sides lean with the tilt
        d.line([(x0, top), (x0 + dx, bot)], fill=INK, width=4)
        d.line([(x1, top), (x1 + dx, bot)], fill=INK, width=4)
        # end curvature: deep when far from eye level, flat near it
        depth = max(6, int(abs((top + bot) / 2 - 400) / 6))
        d.ellipse([x0, top - depth, x1, top + depth], outline=INK, width=4)
        d.ellipse([x0 + dx, bot - depth, x1 + dx, bot + depth], outline=INK, width=4)
        d.text((cx - 90, bot + 30), label, fill=INK, font=FONT)
        d.text((cx - 110, bot + 64), note, fill=GREY, font=FONT_S)

    tube(220, 180, 330, 0, "D1 — aligned", "eye level below: deep ends")
    tube(560, 180, 330, 12, "D2 — tilting away", "tilt doubles the depth")
    tube(900, 180, 330, -12, "D3 — tilting toward", "tilt cancels the depth")
    # Below eye level: ends bow the other way
    tube(220, 470, 620, 0, "below eye level", "ends bow down")
    tube(560, 470, 620, -10, "tilting toward us", "deep curving ends")
    tube(900, 470, 620, 10, "tilting away", "nearly flat ends")
    d.text((60, 700), "Pencil test: close one eye, lean the pencil to match the lean,",
           fill=INK, font=FONT_S)
    d.text((60, 730), "tilt it to match the tilt — and err on the side of more dynamic.",
           fill=INK, font=FONT_S)
    img.save(os.path.join(OUT, "huston_plate4_perspective.png"))


# ---------------------------------------------------------------- plate 5
def plate5():
    img, d = canvas("Plate 5 — The head: egg, centreline, whistle notch, keystone")
    # Front view: egg head + centreline + T of brow line
    cx, cy = 300, 400
    d.ellipse([cx - 130, cy - 170, cx + 130, cy + 170], outline=INK, width=4)
    d.line([(cx, cy - 170), (cx, cy + 170)], fill=RED, width=4)  # G1 centreline
    d.line([(cx - 130, cy - 40), (cx + 130, cy - 40)], fill=TEAL, width=3)  # brow line
    # keystone between the brows
    d.polygon([(cx - 22, cy - 60), (cx + 22, cy - 60), (cx + 12, cy + 10), (cx - 12, cy + 10)],
              outline=INK, width=3)
    # whistle notches (eye sockets) left and right
    d.arc([cx - 110, cy - 75, cx - 30, cy + 5], start=200, end=340, fill=INK, width=4)
    d.arc([cx + 30, cy - 75, cx + 110, cy + 5], start=200, end=340, fill=INK, width=4)
    d.text((cx - 150, cy + 200), "FRONT — egg + T (centreline × brow line)", fill=INK, font=FONT)
    d.text((cx - 150, cy + 234), "keystone separates the eyes", fill=GREY, font=FONT_S)
    d.text((cx - 150, cy + 264), "whistle notch = eye-socket corner", fill=GREY, font=FONT_S)

    # Profile: triangular sail skull, high in back; chin line low
    px, py = 700, 400
    d.polygon([(px - 110, py + 150), (px - 130, py - 120), (px + 60, py - 170),
               (px + 140, py - 60), (px + 120, py + 40), (px + 40, py + 150)],
              outline=INK, width=4)
    # gesture line along the simplified contour
    curve(d, qbez((px - 120, py - 100), (px + 20, py - 190), (px + 130, py - 40)), RED, 4)
    # ear angles back from the gesture line
    d.ellipse([px + 10, py - 60, px + 70, py + 10], outline=INK, width=3)
    d.text((px - 150, py + 200), "PROFILE — skull high in back", fill=INK, font=FONT)
    d.text((px - 150, py + 234), "back of skull level with the eyeball", fill=GREY, font=FONT_S)
    d.text((px - 150, py + 264), "ear angles back; chin draws into neck", fill=GREY, font=FONT_S)
    img.save(os.path.join(OUT, "huston_plate5_head.png"))


if __name__ == "__main__":
    plate1(); plate2(); plate3(); plate4(); plate5()
    for f in sorted(os.listdir(OUT)):
        if f.startswith("huston_plate"):
            p = os.path.join(OUT, f)
            im = Image.open(p)
            print(f, im.size, os.path.getsize(p), "bytes")
    print("OK — 5 plates written")
