#!/usr/bin/env python3
"""Drawing the Head and Figure (Jack Hamm) — clothing-fold demos.

Rebuilds Hamm's fold rules as runnable diagrams:
  1. Folds radiate from a point of support (protrusion or tuck point).
  2. Fold alphabet: Y, X, U, V shapes; a fold passing beneath another (P).
  3. Crush fold vs tension fold vs twist; lighter cloth = thinner,
     more numerous folds.

Drawn with Pillow only. Run: python3 hamm_folds.py
Outputs: hamm_folds_radiate.png, hamm_folds_alphabet.png,
          hamm_folds_crush_tension.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
PAPER = (252, 250, 244)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    FONT = ImageFont.load_default()
    SMALL = FONT


def new_canvas(w, h, title):
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)
    d.text((16, 10), title, fill=INK, font=FONT)
    return img, d


def radiating_folds(d, cx, cy, n, r0, r1, spread_deg=300, start_deg=-60, width=2):
    """Fold lines radiating from a support point, like drape folds
    falling from a hip bone or shoulder."""
    for i in range(n):
        a = math.radians(start_deg + spread_deg * i / max(n - 1, 1))
        x0 = cx + math.cos(a) * r0
        y0 = cy + math.sin(a) * r0
        x1 = cx + math.cos(a) * r1
        y1 = cy + math.sin(a) * r1
        # slight curve: draw as two segments with a mid offset
        mx = (x0 + x1) / 2 + math.sin(a) * 8
        my = (y0 + y1) / 2 - math.cos(a) * 8
        d.line([(x0, y0), (mx, my), (x1, y1)], fill=INK, width=width)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)


# ------------------------------------------------- 1. radiate from support
W, H = 900, 640
img, d = new_canvas(W, H, "1) Folds always have a point of support — and radiate from it")
radiating_folds(d, 220, 150, 7, 20, 260, spread_deg=140, start_deg=20)
d.text((120, 440), "Protrusion: hip bone\n(skirt drape folds)", fill=INK, font=SMALL)
radiating_folds(d, 650, 150, 6, 20, 260, spread_deg=140, start_deg=20)
d.text((560, 440), "Tuck point: armpit / crotch\n(folds forced by a bend)", fill=INK, font=SMALL)
d.text((16, H - 70), "Any body protrusion can originate folds; so can\n"
                     "indentions (tuck points): joints, armpits, crotch, stitching.",
       fill=INK, font=SMALL)
img.save("hamm_folds_radiate.png")

# ------------------------------------------------- 2. fold alphabet
W, H = 1100, 560
img, d = new_canvas(W, H, "2) Fold shapes resemble letters: Y, X, U, V, P")
shapes = [
    ("Y", [(550 - 0, 180), (550, 280), (550, 420), (550, 280), (480, 180), (550, 280), (620, 180)]),
]
# draw each letter-fold in its own cell
cells = [
    ("Y", [((0, -70), (0, 0)), ((0, 0), (0, 110)), ((0, 0), (-55, -70)), ((0, 0), (55, -70))]),
    ("X", [((-55, -90), (55, 90)), ((55, -90), (-55, 90))]),
    ("U", [((-55, -90), (-55, 60)), ((-55, 60), (55, 60)), ((55, 60), (55, -90))]),
    ("V", [((-55, -90), (0, 80)), ((0, 80), (55, -90))]),
    ("P", [((-40, -90), (-40, 90)), ((-40, -90), (30, -90)), ((30, -90), (30, -10)),
           ((-40, -10), (30, -10)), ((30, -10), (-40, 90))]),
]
for i, (letter, segs) in enumerate(cells):
    ccx = 120 + i * 200
    ccy = 250
    for (a, b) in segs:
        d.line([(ccx + a[0], ccy + a[1]), (ccx + b[0], ccy + b[1])], fill=INK, width=3)
    d.text((ccx - 10, 420), letter, fill=RED, font=FONT)
d.text((16, H - 60), "P = one fold passing beneath another. Folds may be loose\n"
                     "and open or tight and compressed.", fill=INK, font=SMALL)
img.save("hamm_folds_alphabet.png")

# ------------------------------------------------- 3. crush vs tension vs twist
W, H = 1100, 600
img, d = new_canvas(W, H, "3) Nearly all folds are crush folds or tension folds")
# crush: zigzag bundle, no pull
x0 = 120
for i in range(5):
    x = x0 + i * 45
    d.line([(x, 150), (x + 18, 420)], fill=INK, width=3)
    d.line([(x + 18, 420), (x + 36, 150)], fill=INK, width=2)
d.text((x0 - 10, 460), "CRUSH — no tension\n(fabric bunched)", fill=INK, font=SMALL)
# tension: lines pulled between two points
x0 = 480
d.ellipse([x0 - 8, 140, x0 + 8, 156], fill=RED)
d.ellipse([x0 + 150, 410 - 8, x0 + 150 + 16, 410 + 8], fill=RED)
for i in range(5):
    d.line([(x0 + i * 6, 148), (x0 + 150 + i * 6, 410)], fill=INK, width=2)
d.text((x0 - 10, 460), "TENSION — pulled\nbetween two points (x to x)", fill=INK, font=SMALL)
# twist: diagonal swirl
x0 = 820
for i in range(4):
    y = 160 + i * 70
    d.arc([x0 - 60, y - 40, x0 + 60, y + 40], 200, 340, fill=INK, width=3)
    d.arc([x0 - 60, y - 10, x0 + 60, y + 70], 20, 160, fill=INK, width=2)
d.text((x0 - 60, 460), "TWIST — tension\nwith rotation", fill=INK, font=SMALL)
d.text((16, H - 40), "Lighter material: thinner folds, and several more of them.",
       fill=INK, font=SMALL)
img.save("hamm_folds_crush_tension.png")

print("wrote hamm_folds_radiate.png, hamm_folds_alphabet.png, "
      "hamm_folds_crush_tension.png")
