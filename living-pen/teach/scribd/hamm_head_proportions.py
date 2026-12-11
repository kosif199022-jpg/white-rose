#!/usr/bin/env python3
"""Drawing the Head and Figure (Jack Hamm) — head-proportion demos.

Rebuilds Hamm's head-construction rules as runnable diagrams:
  1. The egg-shaped head, 5 eyes wide, divided in halves/quarters/fifths.
  2. The equilateral-triangle check over the features.
  3. The head in six freehand steps (Hamm's opening sequence).
  4. The double-circle construction (mechanical learning device).

Drawn with Pillow only. Run: python3 hamm_head_proportions.py
Outputs: hamm_head_egg.png, hamm_head_triangle.png, hamm_head_six_steps.png,
          hamm_head_double_circle.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GREEN = (30, 120, 60)
LIGHT = (235, 235, 230)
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


def egg_head(d, cx, cy, w, h):
    """Egg-shaped head outline: wider at top, narrower chin at bottom."""
    # Approximate an egg with a polygon of points: top is a wide arc,
    # bottom tapers to a rounded chin.
    pts = []
    for deg in range(0, 360):
        a = math.radians(deg)
        x = math.cos(a)
        y = math.sin(a)
        # taper the lower half toward the chin
        if y > 0:
            x *= (1.0 - 0.28 * y)
        pts.append((cx + x * w / 2, cy + y * h / 2))
    d.polygon(pts, outline=INK, width=3)
    return pts


# ---------------------------------------------------------------- 1. egg + eye units
W, H = 700, 780
img, d = new_canvas(W, H, "1) The egg head: 5 eyes wide, halves / quarters / fifths")
cx, cy, hw, hh = 350, 400, 340, 440
egg_head(d, cx, cy, hw, hh)
eye = hw / 5.0  # one eye unit
top, bot = cy - hh / 2, cy + hh / 2
# horizontal centre line (eye line) + vertical centre line
d.line([(cx - hw / 2, cy), (cx + hw / 2, cy)], fill=RED, width=2)
d.line([(cx, top), (cx, bot)], fill=RED, width=2)
# five eye divisions across the eye line
for i in range(6):
    x = cx - hw / 2 + i * eye
    d.line([(x, cy - 12), (x, cy + 12)], fill=BLUE, width=2)
    d.text((x - 6, cy + 18), str(i + 1), fill=BLUE, font=SMALL)
# eyes sit over units 2 and 4
for unit in (2, 4):
    x0 = cx - hw / 2 + (unit - 1) * eye
    d.ellipse([x0 + 4, cy - 10, x0 + eye - 4, cy + 10], outline=INK, width=2)
    d.ellipse([x0 + eye / 2 - 4, cy - 4, x0 + eye / 2 + 4, cy + 4], fill=INK)
# nose tip: 1.5 eye units below the eye line; mouth: a further half eye
nose_y = cy + 1.5 * eye
mouth_y = nose_y + 0.5 * eye
d.line([(cx - 14, nose_y - 26), (cx, nose_y), (cx + 14, nose_y - 26)], fill=INK, width=2)
d.line([(cx - eye * 0.75, mouth_y), (cx + eye * 0.75, mouth_y)], fill=INK, width=2)
# ears: as long as eye-to-nose distance, bottoms even with the nose
d.line([(cx - hw / 2 - 2, cy - 6), (cx - hw / 2 - 2, nose_y)], fill=INK, width=2)
d.line([(cx + hw / 2 + 2, cy - 6), (cx + hw / 2 + 2, nose_y)], fill=INK, width=2)
d.text((16, H - 90), "Head = 5 eyes wide. Eyes over units 2 and 4.\n"
                     "Nose tip 1.5 eye units below eye line;\n"
                     "mouth a further half eye down. Ears = eye-to-nose long.",
       fill=INK, font=SMALL)
img.save("hamm_head_egg.png")

# ------------------------------------------------- 2. equilateral-triangle check
W, H = 700, 720
img, d = new_canvas(W, H, "2) The equilateral-triangle check (straight mouth)")
cx, cy, hw, hh = 350, 380, 340, 440
egg_head(d, cx, cy, hw, hh)
eye = hw / 5.0
d.line([(cx - hw / 2, cy), (cx + hw / 2, cy)], fill=LIGHT, width=1)
# triangle vertices: outside corners of the eyes, base of lower lip
eye_y = cy
nose_y = cy + 1.5 * eye
mouth_y = nose_y + 0.5 * eye
lip_base = mouth_y + 0.5 * eye
left_eye = (cx - hw / 2 + eye, eye_y)          # outside corner of left eye
right_eye = (cx + hw / 2 - eye, eye_y)         # outside corner of right eye
chin_pt = (cx, lip_base)
for p in (left_eye, right_eye, chin_pt):
    d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=RED)
d.line([left_eye, right_eye, chin_pt, left_eye], fill=RED, width=3)
d.ellipse([cx - eye / 2, eye_y - 10, cx + eye / 2, eye_y + 10], outline=INK, width=2)
d.line([(cx - eye * 0.75, mouth_y), (cx + eye * 0.75, mouth_y)], fill=INK, width=2)
d.text((16, H - 110), "A, B and C are equal: outside eye corner to outside\n"
                      "eye corner = each side down to the base of the lower lip.\n"
                      "Hamm: this triangle holds for the straight mouth AND\n"
                      "the laughing mouth — check it before finishing a face.",
       fill=INK, font=SMALL)
img.save("hamm_head_triangle.png")

# ------------------------------------------------- 3. six freehand steps
W, H = 1200, 560
img, d = new_canvas(W, H, "3) The head in six freehand steps (Hamm, p. 4)")
step_w = 190
labels = [
    "1. Sketch the\negg shape.",
    "2. Divide it equally\nboth ways.",
    "3. Place eyeballs\nabove the two top dots.",
    "4. Sketch upper lid,\nbrows, nose bridge.",
    "5. Crevice for top lid;\nlower lid; lashes.",
    "6. Values for lips\nand hair. Draw a dozen!",
]
for i in range(6):
    x0 = 20 + i * step_w
    ccx, ccy = x0 + step_w // 2, 250
    w, h = 130, 170
    egg_head(d, ccx, ccy, w, h)
    d.line([(ccx - w / 2, ccy), (ccx + w / 2, ccy)], fill=RED, width=1)
    d.line([(ccx, ccy - h / 2), (ccx, ccy + h / 2)], fill=RED, width=1)
    if i >= 2:
        e = w / 5.0
        for unit in (2, 4):
            ex = ccx - w / 2 + (unit - 1) * e
            d.ellipse([ex + 2, ccy - 7, ex + e - 2, ccy + 7], outline=INK, width=2)
    if i >= 3:
        d.line([(ccx - 8, ccy + 30), (ccx, ccy + 52), (ccx + 8, ccy + 30)], fill=INK, width=2)
        d.line([(ccx - 30, ccy + 62), (ccx + 30, ccy + 62)], fill=INK, width=2)
    if i >= 4:
        d.line([(ccx - 26, ccy - 26), (ccx + 26, ccy - 26)], fill=INK, width=2)
    if i >= 5:
        d.arc([ccx - 45, ccy - 95, ccx + 45, ccy - 20], 180, 360, fill=INK, width=3)
    d.text((x0 + 8, 440), labels[i], fill=INK, font=SMALL)
img.save("hamm_head_six_steps.png")

# ------------------------------------------------- 4. double circle
W, H = 700, 780
img, d = new_canvas(W, H, "4) Head construction — the double circle (learning device only)")
cx, cy = 350, 380
r = 150
# two overlapping circles: the mechanical construction
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=2)
d.ellipse([cx - r, cy - r + 110, cx + r, cy + r + 110], outline=GREEN, width=2)
# five-eye starting line
eye = (2 * r) / 5.0
y0 = cy - r + 40
for i in range(6):
    x = cx - r + i * eye
    d.line([(x, y0 - 10), (x, y0 + 10)], fill=RED, width=2)
    d.text((x - 5, y0 + 14), str(i + 1), fill=RED, font=SMALL)
d.text((16, H - 110), "A mechanical way to learn ideal female-head proportions:\n"
                      "mark a line in fifths (five eyes wide), build two circles,\n"
                      "then join them into cheek lines. Use sparingly —\n"
                      "then sketch freehand! (Hamm's own warning.)",
       fill=INK, font=SMALL)
img.save("hamm_head_double_circle.png")

print("wrote hamm_head_egg.png, hamm_head_triangle.png, "
      "hamm_head_six_steps.png, hamm_head_double_circle.png")
