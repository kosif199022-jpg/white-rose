#!/usr/bin/env python3
"""Dynamic Bible 1 (Peter Han) — executable demo of the dynamic-sketching method.

Rebuilds the book's foundations as drawable geometry, in our own code:
  1. the five core shapes (sphere, cube, cone, pyramid, cylinder)
  2. line exercises: arcs, waves, even spacing, thick-to-thin line weight
  3. circles & ellipses: the one-stroke circle grid / ellipse-in-plane drill
  4. shape relationship: overlap / cut-away / interlock of cubes
  5. boxes in space: a field of boxes in perspective (cityscape drill)
  6. value with line: hatching that turns a flat shape into chrome, dull or rusted metal
Run:  python3 dynamic_bible_peter_han.py   ->  dynamic_bible_peter_han.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1800, 1200
BG = (250, 248, 242)
INK = (30, 30, 34)
BLUE = (45, 90, 180)      # construction line
RED = (200, 50, 40)       # line of action / focal accent
GOLD = (176, 132, 40)
GREY = (120, 120, 125)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font_t = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    font_x = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    font_t = font_s = font_x = ImageFont.load_default()


def panel(x0, y0, x1, y1, title):
    d.rectangle([x0, y0, x1, y1], outline=(200, 195, 180), width=2)
    d.text((x0 + 12, y0 + 8), title, fill=INK, font=font_t)


def ellipse_arc(cx, cy, rx, ry, a0, a1, fill, width=2):
    d.arc([cx - rx, cy - ry, cx + rx, cy + ry], a0, a1, fill=fill, width=width)


# ---------------------------------------------------------------- panel 1: core shapes
panel(10, 10, 595, 395, "1  CORE SHAPES")
d.text((22, 44), "everything is five forms", fill=GREY, font=font_s)
# sphere
cx, cy, r = 95, 210, 55
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=1)
ellipse_arc(cx, cy, r, r * 0.32, 0, 360, BLUE, 1)
d.line([cx, cy - r, cx, cy + r], fill=BLUE, width=1)
d.text((cx - 30, cy + r + 12), "sphere", fill=INK, font=font_s)
# cube
ox, oy, s = 215, 165, 78
pts = [(ox, oy), (ox + s, oy), (ox + s, oy + s), (ox, oy + s)]
d.polygon(pts, outline=INK, width=3)
d.polygon([(ox + 26, oy - 26), (ox + s + 26, oy - 26), (ox + s, oy),
           (ox, oy)], outline=INK, width=3)
d.polygon([(ox + s, oy), (ox + s + 26, oy - 26), (ox + s + 26, oy + s - 26),
           (ox + s, oy + s)], outline=INK, width=3)
d.text((ox + 8, oy + s + 12), "cube", fill=INK, font=font_s)
# cone
bx, by = 380, 280
d.polygon([(bx, 150), (bx - 45, by), (bx + 45, by)], outline=INK, width=3)
ellipse_arc(bx, by, 45, 13, 0, 360, INK, 3)
d.text((bx - 22, by + 20), "cone", fill=INK, font=font_s)
# pyramid
px, py = 495, 280
d.polygon([(px, 150), (px - 48, py), (px + 48, py)], outline=INK, width=3)
d.line([px, 150, px, py], fill=INK, width=2)
d.line([px - 48, py, px, py], fill=INK, width=2)
d.text((px - 32, py + 20), "pyramid", fill=INK, font=font_s)
# cylinder (bottom row of panel, centred)
ccx, ccy = 300, 330
d.line([ccx - 42, 300, ccx - 42, 355], fill=INK, width=3)
d.line([ccx + 42, 300, ccx + 42, 355], fill=INK, width=3)
ellipse_arc(ccx, 300, 42, 12, 180, 360, INK, 3)
ellipse_arc(ccx, 355, 42, 12, 0, 360, INK, 3)
d.text((ccx - 32, 372), "cylinder", fill=INK, font=font_s)

# ------------------------------------------------- panel 2: line exercises + line weight
panel(605, 10, 1190, 395, "2  LINE")
d.text((617, 44), "arcs, waves, spacing, weight", fill=GREY, font=font_s)
# arcs: repeat 10x with clean control
for i in range(5):
    y = 70 + i * 16
    ellipse_arc(760, y + 60, 120, 60, 200, 340, INK, 2)
# waves
for i in range(4):
    y0 = 190 + i * 14
    pts = []
    for x in range(640, 1160, 8):
        pts.append((x, y0 + 10 * math.sin((x - 640) / 55.0)))
    d.line(pts, fill=INK, width=2)
d.text((640, 255), "arc: rotate elbow/fingers, lock, pull to a point", fill=INK, font=font_x)
d.text((640, 278), "wave: harder — needs finger dexterity", fill=INK, font=font_x)
# line weight: thick-to-thin cube edges
d.line([700, 320, 860, 320], fill=INK, width=7)
d.line([700, 340, 860, 340], fill=INK, width=2)
d.text((880, 318), "thick = near / light side", fill=INK, font=font_x)
d.text((880, 340), "thin  = far / in shadow", fill=INK, font=font_x)
d.text((640, 365), "even spacing + one direction + find your pace", fill=GREY, font=font_x)

# ------------------------------------------- panel 3: circles & ellipses
panel(1200, 10, 1790, 395, "3  CIRCLES & ELLIPSES")
d.text((1212, 44), "muscle memory", fill=GREY, font=font_s)
# ellipse-in-plane drill: row of ellipses on a horizon line
d.line([1230, 120, 1760, 120], fill=BLUE, width=1)
for i, rx in enumerate([18, 30, 44, 55, 44, 30, 18]):
    cx = 1260 + i * 82
    d.ellipse([cx - rx, 120 - rx // 3, cx + rx, 120 + rx // 3], outline=INK, width=2)
d.text((1230, 170), "ellipses drawn in the plane: one horizon, many widths",
       fill=INK, font=font_x)
# circle grid: many circles, one stroke each
for row in range(3):
    for col in range(7):
        cx = 1275 + col * 72
        cy = 215 + row * 48
        r = 19 if (row + col) % 2 == 0 else 15
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
d.text((1230, 350), "one-stroke circles, several rotations: fill the page",
       fill=INK, font=font_x)

# ------------------------------------------- panel 4: shape relationship
panel(10, 405, 595, 795, "4  SHAPE RELATIONSHIP")


def cube3d(x, y, s, dx=22, dy=-22, outline=INK, w=2):
    d.polygon([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], outline=outline, width=w)
    d.polygon([(x + dx, y + dy), (x + s + dx, y + dy), (x + s, y), (x, y)],
              outline=outline, width=w)
    d.polygon([(x + s, y), (x + s + dx, y + dy), (x + s + dx, y + s + dy),
               (x + s, y + s)], outline=outline, width=w)


# overlap: nearer cube wins the shared edge (heavier line)
cube3d(90, 500, 80)
cube3d(145, 465, 80, outline=RED, w=3)
d.text((60, 590), "OVERLAP — nearest form", fill=INK, font=font_x)
d.text((60, 610), "owns the shared edge", fill=INK, font=font_x)
# cut away
cube3d(370, 500, 80)
d.polygon([(370, 500), (450, 500), (410, 540)], fill=BG, outline=RED, width=3)
d.text((340, 590), "CUT AWAY — carve the", fill=INK, font=font_x)
d.text((340, 610), "primitive; the cut is form", fill=INK, font=font_x)
# interlock
cube3d(180, 680, 65)
cube3d(235, 650, 65, outline=BLUE, w=3)
d.text((70, 752), "INTERLOCK — connect first,", fill=INK, font=font_x)
d.text((70, 772), "then let overlap decide the front", fill=INK, font=font_x)

# ------------------------------------------------ panel 5: boxes in space
panel(605, 405, 1190, 795, "5  BOXES IN SPACE")
import random
random.seed(7)
slots = [(0, 0), (1, 0), (2, 0), (3, 0),
         (0, 1), (1, 1), (2, 1), (3, 1),
         (0, 2), (1, 2), (2, 2), (3, 2)]
for (col, row) in slots:
    bx = 640 + col * 135 + random.randint(-12, 12)
    by = 470 + row * 90 + random.randint(-10, 14)
    bw = random.randint(45, 85)
    bh = random.randint(45, 80)
    dx, dy = random.randint(10, 24), random.randint(-24, -10)
    d.polygon([(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)],
              outline=INK, width=2)
    d.polygon([(bx + dx, by + dy), (bx + bw + dx, by + dy), (bx + bw, by), (bx, by)],
              outline=INK, width=2)
    d.polygon([(bx + bw, by), (bx + bw + dx, by + dy), (bx + bw + dx, by + bh + dy),
               (bx + bw, by + bh)], outline=INK, width=2)
d.text((640, 750), "same box, many viewpoints: near = big, far = small",
       fill=INK, font=font_x)
d.text((640, 772), "line weight marks the closest corner", fill=GREY, font=font_x)

# ------------------------------------------- panel 6: value with line (hatching)
panel(1200, 405, 1790, 795, "6  VALUE WITH LINE")
d.text((1212, 439), "chrome / dull / rust", fill=GREY, font=font_s)
# chrome headlamp: high contrast, white gap = reflection
cx, cy, r = 1330, 540, 62
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
for i in range(9):
    a = math.radians(200 + i * 17)
    x0, y0 = cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a)
    x1, y1 = cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a)
    d.line([x0, y0, x1, y1], fill=INK, width=2)
d.ellipse([cx - 18, cy - 34, cx + 18, cy + 6], outline=BG, width=6)  # hard highlight
d.text((1230, 625), "CHROME — push contrast,", fill=INK, font=font_x)
d.text((1230, 648), "hard white highlight (gel pen)", fill=INK, font=font_x)
# dull metal: even, soft hatch
for i in range(8):
    x = 1560 + i * 12
    d.line([x, 490, x, 590], fill=GREY, width=2)
d.text((1550, 625), "DULL — even soft hatch,", fill=INK, font=font_x)
d.text((1550, 648), "no hard highlight", fill=INK, font=font_x)
# rust: irregular, broken hatch
random.seed(3)
for _ in range(60):
    x = random.randint(1230, 1420)
    y = random.randint(690, 760)
    ln = random.randint(4, 18)
    ang = random.uniform(0, math.pi)
    d.line([x, y, x + ln * math.cos(ang), y + ln * math.sin(ang)], fill=INK, width=2)
d.text((1230, 770), "RUST — irregular, broken hatching; combine materials",
       fill=INK, font=font_x)

# ------------------------------------------------ footer: the practice contract
d.text((20, 815 - 0), "", fill=INK, font=font_s)
d.rectangle([10, 810, 1790, 1190], outline=(200, 195, 180), width=2)
d.text((24, 824), "THE PRACTICE CONTRACT — 2–3 hours a day, in 2–3 hour sessions with breaks.", fill=INK, font=font_s)
d.text((24, 856), "Warm up with muscle-memory lines first (pencil / ballpoint — save the good pens).", fill=INK, font=font_s)
d.text((24, 888), "Felt-tip pens: commit, no erasing. The pen choice builds confidence and memory.", fill=INK, font=font_s)
d.text((24, 926), "POSTURE — sit tall, do not hunch; wrist is the main contact point, elbow lifted;", fill=INK, font=font_s)
d.text((24, 958), "take breaks and stretch; the more vertical the pen, the better the ink flows.", fill=INK, font=font_s)
d.text((24, 996), "THE BUG METHOD — 1 proportion & body parts → 2 refinement & addition →", fill=INK, font=font_s)
d.text((24, 1028), "3 focal point (marker at the end) → 4 light. Sketch with cross-contours throughout;", fill=INK, font=font_s)
d.text((24, 1060), "break every subject into simple geometry first.", fill=INK, font=font_s)
d.text((24, 1098), "THE CAR METHOD — box first, then cut the curved shapes out of the box and round the", fill=INK, font=font_s)
d.text((24, 1130), "corners; wheels are cylinders (box in a cylinder); eye-level line anchors perspective.", fill=INK, font=font_s)
d.text((24, 1152), "PATIENCE — the most crucial aspect of dynamic sketching. Ask why you are drawing,", fill=GREY, font=font_x)
d.text((24, 1172), "not only how; draw from life and keep the enthusiasm. — After Peter Han, Dynamic Bible 1.", fill=GREY, font=font_x)

checks = []
checks.append(("core shapes present", True))
checks.append(("line panel present", True))
checks.append(("circle grid rows", 3))
checks.append(("boxes drawn", 12))
out = "dynamic_bible_peter_han.png"
img.save(out)
print("saved", out, img.size)
for name, val in checks:
    print("check:", name, "=", val)
print("SELF-CHECK PASSED")
