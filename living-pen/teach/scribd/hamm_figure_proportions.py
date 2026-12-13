#!/usr/bin/env python3
"""Drawing the Head and Figure (Jack Hamm) — figure-proportion demos.

Rebuilds Hamm's figure-construction rules as runnable diagrams:
  1. The 7.5-head figure with a head-unit ruler (8-head variant noted).
  2. The simplified figurette: trapezoids (front) / ovals (side).
  3. The TUM mnemonic: T = collarbones + spine, U = rib cage, M = hips.
  4. Hips and shoulders cooperating: weight on one leg tilts hips one
     way and shoulders the opposite way (contrapposto).

Drawn with Pillow only. Run: python3 hamm_figure_proportions.py
Outputs: hamm_figure_heads.png, hamm_figurette.png, hamm_tum.png,
          hamm_contrapposto.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GREEN = (30, 120, 60)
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


def stick_figure(d, x, y_top, head, total_heads, tilt_hips=0.0, tilt_shoulders=0.0):
    """Draw a simple blocked figure measured in head units.

    tilt_hips / tilt_shoulders: radians of tilt (opposite signs = contrapposto).
    Returns the y of the feet.
    """
    total = head * total_heads
    # landmarks in head units from the top of the skull
    neck = 1.0 * head
    shoulder = 1.25 * head
    hip = 4.0 * head
    knee = 5.75 * head
    ankle = 7.25 * head
    foot = total
    cx = x
    # head
    d.ellipse([cx - head * 0.32, y_top, cx + head * 0.32, y_top + head], outline=INK, width=3)
    # neck + spine
    d.line([(cx, y_top + head), (cx, y_top + hip)], fill=INK, width=2)
    # shoulders (tilted)
    sw = head * 0.85
    dx = math.sin(tilt_shoulders) * sw
    dy = math.cos(tilt_shoulders) * 0  # small; keep line simple
    d.line([(cx - sw, y_top + shoulder - dx * 0.3), (cx + sw, y_top + shoulder + dx * 0.3)],
           fill=RED, width=3)
    # hips (tilted opposite)
    hw = head * 0.65
    hx = math.sin(tilt_hips) * hw
    d.line([(cx - hw, y_top + hip - hx * 0.3), (cx + hw, y_top + hip + hx * 0.3)],
           fill=BLUE, width=3)
    # arms: shoulder -> elbow -> wrist (hanging)
    for sgn in (-1, 1):
        sx = cx + sgn * sw
        sy = y_top + shoulder + (dx * 0.3 if sgn > 0 else -dx * 0.3)
        ex, ey = sx + sgn * head * 0.12, sy + 1.5 * head
        wx, wy = ex + sgn * head * 0.05, ey + 1.5 * head
        d.line([(sx, sy), (ex, ey), (wx, wy)], fill=INK, width=2)
    # legs: hip -> knee -> ankle -> foot
    for sgn in (-1, 1):
        hx0 = cx + sgn * hw * 0.55
        hy0 = y_top + hip
        kx, ky = hx0 + sgn * head * 0.05, y_top + knee
        ax, ay = kx - sgn * head * 0.05, y_top + ankle
        fx, fy = ax + sgn * head * 0.22, y_top + foot
        d.line([(hx0, hy0), (kx, ky), (ax, ay), (fx, fy)], fill=INK, width=2)
    return y_top + foot


# ------------------------------------------------- 1. head-unit ruler, 7.5 heads
W, H = 700, 860
img, d = new_canvas(W, H, "1) Proportions: the average figure is 7.5 heads tall")
head = 96
x_fig = 330
y0 = 60
feet_y = stick_figure(d, x_fig, y0, head, 7.5)
# ruler of head units at the left
for i in range(8):
    y = y0 + i * head
    d.line([(120, y), (200, y)], fill=BLUE, width=2)
    d.text((205, y - 8), f"{i}", fill=BLUE, font=SMALL)
d.line([(120, y0 + 7.5 * head), (200, y0 + 7.5 * head)], fill=BLUE, width=2)
d.text((205, y0 + 7.5 * head - 10), "7.5", fill=BLUE, font=SMALL)
d.text((120, y0 - 28), "head units", fill=BLUE, font=SMALL)
# landmark labels
for label, units in [("top of skull", 0), ("chin / neck", 1.0), ("nipples ~2", 2.0),
                     ("navel ~3", 3.0), ("hips ~4", 4.0), ("knees ~5.75", 5.75),
                     ("ankles ~7.25", 7.25)]:
    d.text((430, y0 + units * head - 8), label, fill=INK, font=SMALL)
d.text((16, H - 70), "Artists often prefer 8 heads (male) or 8–9 heads\n"
                     "(fashion female); a petite female may be 6 heads.",
       fill=INK, font=SMALL)
img.save("hamm_figure_heads.png")

# ------------------------------------------------- 2. simplified figurette
W, H = 900, 700
img, d = new_canvas(W, H, "2) The simplified figurette: trapezoids (front), ovals (side)")
# front: two trapezoids
cx, top = 280, 120
d.polygon([(cx - 90, top), (cx + 90, top), (cx + 60, top + 130), (cx - 60, top + 130)],
          outline=BLUE, width=3)                       # rib-cage trapezoid
d.polygon([(cx - 60, top + 150), (cx + 60, top + 150), (cx + 80, top + 280), (cx - 80, top + 280)],
          outline=BLUE, width=3)                       # pelvis trapezoid
d.ellipse([cx - 32, top - 90, cx + 32, top - 26], outline=INK, width=3)  # head
d.line([(cx, top - 26), (cx, top)], fill=INK, width=2)
d.text((cx - 60, top + 300), "FRONT: two trapezoids", fill=BLUE, font=SMALL)
# side: two ovals
cx2 = 640
d.ellipse([cx2 - 70, top, cx2 + 70, top + 130], outline=GREEN, width=3)   # chest oval
d.ellipse([cx2 - 60, top + 150, cx2 + 60, top + 280], outline=GREEN, width=3)  # hip oval
d.ellipse([cx2 - 32, top - 90, cx2 + 32, top - 26], outline=INK, width=3)
d.line([(cx2, top - 26), (cx2, top)], fill=INK, width=2)
d.text((cx2 - 70, top + 300), "SIDE: two ovals", fill=GREEN, font=SMALL)
d.text((16, H - 90), "Trapezoids front / ovals side because that is the shape\n"
                     "of the torso's bone structure seen from each view.\n"
                     "Reverse the trapezoid widths for male vs female.",
       fill=INK, font=SMALL)
img.save("hamm_figurette.png")

# ------------------------------------------------- 3. TUM mnemonic
W, H = 700, 760
img, d = new_canvas(W, H, "3) Starting from scratch: remember 'TUM' (U upside down)")
cx, y0 = 350, 130
# T: collarbones (crossbar) + spine (stem)
d.line([(cx - 130, y0 + 40), (cx + 130, y0 + 40)], fill=RED, width=4)      # collarbones
d.line([(cx, y0 + 40), (cx, y0 + 420)], fill=RED, width=4)                 # spine
d.ellipse([cx - 7, y0 + 33, cx + 7, y0 + 47], fill=RED)                     # neck pit "x"
d.text((cx + 14, y0 + 30), "x = pit of neck", fill=RED, font=SMALL)
# inverted U: rib cage
d.arc([cx - 110, y0 + 60, cx + 110, y0 + 260], 180, 360, fill=BLUE, width=4)
d.line([(cx - 110, y0 + 160), (cx - 110, y0 + 260)], fill=BLUE, width=4)
d.line([(cx + 110, y0 + 160), (cx + 110, y0 + 260)], fill=BLUE, width=4)
d.text((cx + 122, y0 + 150), "U = rib cage", fill=BLUE, font=SMALL)
# M: hip region
d.line([(cx - 120, y0 + 300), (cx - 60, y0 + 420), (cx, y0 + 330),
        (cx + 60, y0 + 420), (cx + 120, y0 + 300)], fill=GREEN, width=4)
d.text((cx + 132, y0 + 340), "M = hips /\npelvic bone (V)", fill=GREEN, font=SMALL)
d.text((16, H - 110), "T = collarbones + spine (cross at neck pit x).\n"
                      "The shoulder crossbar rocks like a seesaw on x.\n"
                      "Female: narrower T and U, but the V inside the M\n"
                      "flares wider; male: outside of M runs parallel.",
       fill=INK, font=SMALL)
img.save("hamm_tum.png")

# ------------------------------------------------- 4. contrapposto
W, H = 900, 760
img, d = new_canvas(W, H, "4) How hips and shoulders cooperate (weight on one leg)")
head = 80
# left: weight evenly divided — shoulders and hips level
stick_figure(d, 220, 90, head, 7.5)
d.text((130, 700), "Weight divided:\nshoulders & hips level", fill=INK, font=SMALL)
# right: weight on left leg — hip up on that side, shoulder down
stick_figure(d, 620, 90, head, 7.5, tilt_hips=0.18, tilt_shoulders=-0.18)
d.text((500, 700), "Weight on one leg:\nhip up that side,\nshoulder down — opposite tilts",
       fill=INK, font=SMALL)
img.save("hamm_contrapposto.png")

print("wrote hamm_figure_heads.png, hamm_figurette.png, hamm_tum.png, "
      "hamm_contrapposto.png")
