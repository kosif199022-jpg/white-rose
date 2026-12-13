#!/usr/bin/env python3
"""Pose-construction demos rebuilt from the rules of
Ken Goldman & Stephanie Goldman, "The Complete Book of Poses for Artists"
(Walter Foster, 2017) -- taught in our own words in
complete-book-of-poses-goldman.md.

Six panels, all drawn with Pillow (no copied artwork):
  1. Gesture line + plumb line + balance check (standing pose).
  2. Head-unit proportion ruler: adult 7.5 heads; children 4/5/6/7/7.75 heads.
  3. Dynamic pose: S-curve line of action (ballerina / jogger) + cylinders.
  4. Foreshortening: reclining figure only 2 heads tall; foot == head length.
  5. Form & value: cylinder / sphere / cone / cube with highlight,
     core shadow, reflected light, cast shadow.
  6. Expressive pose: mood by line quality + chiaroscuro value contrast.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1800, 2400
BG = (250, 248, 242)
INK = (40, 40, 40)
RED = (200, 40, 40)
BLUE = (40, 80, 200)
GOLD = (176, 141, 60)
GREY = (120, 120, 120)
LIGHT = (235, 235, 235)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
except OSError:
    font = font_s = font_b = ImageFont.load_default()

def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font_b)

def note(x, y, text, fill=GREY):
    d.text((x, y), text, fill=fill, font=font_s)

def stick_figure(cx, top, head_r, segments, color=INK, width=6):
    """segments: list of (x1,y1,x2,y2) in figure-local coords (head units)."""
    pts = []
    for (x1, y1, x2, y2) in segments:
        d.line([(cx + x1, top + y1), (cx + x2, top + y2)], fill=color, width=width)
    d.ellipse([cx - head_r, top, cx + head_r, top + 2 * head_r],
              outline=color, width=width)

# ---------------------------------------------------------------- panel 1
# Gesture + plumb line: standing pose, weight on left leg.
x0, y0 = 60, 90
title(x0, y0, "1. Gesture + plumb line")
note(x0, y0 + 45, "Plumb line from pit of neck must fall over the")
note(x0, y0 + 75, "weight-bearing ankle, or the figure leans.")
cx, top = 330, 260
hr = 26
# gesture: gentle S-curve spine (red), drawn as polyline
spine = [(cx, top + 2 * hr), (cx + 8, top + 3 * hr), (cx - 6, top + 4.2 * hr),
         (cx + 2, top + 5.2 * hr)]
d.line(spine, fill=RED, width=5)
# body: head, torso, arms, legs (units in px; 1 head = 52)
u = 52
segs = [
    (0, 2 * hr, 0, 2 * hr + 2.6 * u),          # torso
    (-22, 2 * hr + 0.3 * u, 22, 2 * hr + 0.1 * u),  # shoulders
    (-22, 2 * hr + 0.3 * u, -40, 2 * hr + 2.0 * u),  # left arm (hand on hip)
    (-40, 2 * hr + 2.0 * u, -8, 2 * hr + 2.5 * u),
    (22, 2 * hr + 0.1 * u, 46, 2 * hr + 1.9 * u),   # right arm
    (0, 2 * hr + 2.6 * u, -14, 2 * hr + 5.4 * u),   # left leg (weight-bearing)
    (0, 2 * hr + 2.6 * u, 30, 2 * hr + 5.2 * u),    # right leg
]
stick_figure(cx, top, hr, segs)
# plumb line from pit of neck (cx, top+2hr) down through left ankle
ankle_x = cx - 14
d.line([(cx, top + 2 * hr), (ankle_x, top + 2 * hr + 5.4 * u)],
       fill=RED, width=3)
for yy in range(int(top + 2 * hr), int(top + 2 * hr + 5.4 * u), 18):
    d.line([(ankle_x - 4, yy), (ankle_x + 4, yy)], fill=RED, width=3)
d.ellipse([ankle_x - 8, top + 2 * hr + 5.4 * u - 8, ankle_x + 8,
           top + 2 * hr + 5.4 * u + 8], fill=RED)
note(x0, y0 + 620, "RED = line of action + plumb line.", fill=RED)

# ---------------------------------------------------------------- panel 2
x0, y0 = 620, 90
title(x0, y0, "2. Head-unit ruler")
note(x0, y0 + 45, "Adult 7.5 heads. Children: 1 yr = 4, 3 yr = 5,")
note(x0, y0 + 75, "5 yr = 6, 10 yr = 7, 15 yr = 7.75 heads.")
ages = [("adult", 7.5), ("15 yr", 7.75), ("10 yr", 7), ("5 yr", 6),
        ("3 yr", 5), ("1 yr", 4)]
xx = x0
for label, heads in ages:
    hr2 = 15
    total = int(heads * 2 * hr2)
    top2 = 260
    # ruler ticks: one head each
    for i in range(int(heads) + 1):
        yy = top2 + i * 2 * hr2
        d.line([(xx - 8, yy), (xx + 8, yy)], fill=GOLD, width=3)
    d.line([(xx, top2), (xx, top2 + total)], fill=GOLD, width=3)
    d.ellipse([xx - hr2, top2, xx + hr2, top2 + 2 * hr2], outline=INK, width=3)
    d.line([(xx, top2 + 2 * hr2), (xx, top2 + total)], fill=INK, width=3)
    d.text((xx - 22, top2 + total + 12), label, fill=INK, font=font_s)
    d.text((xx - 14, top2 + total + 42), f"{heads} h", fill=GREY, font=font_s)
    xx += 92
note(x0, y0 + 620, "Head = the measuring unit; measure the model,")
note(x0, y0 + 650, "never assume. Pelvis ~1 head; torso ~3 heads.")

# ---------------------------------------------------------------- panel 3
x0, y0 = 60, 830
title(x0, y0, "3. Dynamic pose")
note(x0, y0 + 45, "Draw the spine's S-curve first; build cylinders")
note(x0, y0 + 75, "around it. Equal weight either side of the")
note(x0, y0 + 105, "centerline of balance, or the figure falls.")
cx, top = 330, 1060
hr = 26
# big S-curve line of action (ballerina arabesque-ish)
pts = []
for t in range(0, 101):
    s = t / 100.0
    px = cx + 90 * math.sin(s * math.pi * 1.1) - 40 * s
    py = top + s * 330
    pts.append((px, py))
d.line(pts, fill=RED, width=5)
# cylinders as thick short lines along the curve
for (px, py) in [pts[10], pts[35], pts[60], pts[85]]:
    d.line([(px - 26, py), (px + 26, py)], fill=INK, width=16)
d.ellipse([cx - hr + 40, top - 10, cx + hr + 40, top - 10 + 2 * hr],
          outline=INK, width=5)
# centerline of balance (dashed blue) from pit of neck to ground
d.line([(cx + 40, top + 2 * hr), (cx + 40, top + 380)], fill=BLUE, width=3)
for yy in range(top + 2 * hr, top + 380, 16):
    d.line([(cx + 34, yy), (cx + 46, yy)], fill=BLUE, width=3)
note(x0, y0 + 620, "RED = line of action. BLUE = balance.")
note(x0, y0 + 650, "Build: gesture -> cylinders -> anatomy.")

# ---------------------------------------------------------------- panel 4
x0, y0 = 620, 830
title(x0, y0, "4. Foreshortening")
note(x0, y0 + 45, "Extreme foreshortening lies: measure near vs far.")
note(x0, y0 + 75, "Reclining figure = only 2 heads tall; heel-to-ball")
note(x0, y0 + 105, "of the foot = chin-to-top of head.")
cx, top = 900, 1080
hr = 30
# reclining figure: horizontal, 2 heads total height
d.ellipse([cx - 160, top, cx - 160 + 2 * hr, top + 2 * hr], outline=INK, width=5)
d.line([(cx - 160 + 2 * hr, top + hr), (cx + 120, top + hr)], fill=INK, width=6)
d.line([(cx + 120, top + hr), (cx + 190, top + hr - 14)], fill=INK, width=6)  # near leg up
d.line([(cx + 120, top + hr), (cx + 200, top + hr + 10)], fill=INK, width=6)
# near foot (large, foreshortened) vs head (same size)
d.ellipse([cx + 190, top + hr - 30, cx + 190 + 2 * hr, top + hr + 30],
          outline=RED, width=4)
d.line([(cx - 160, top - 14), (cx - 160 + 2 * hr, top - 14)], fill=RED, width=3)
d.line([(cx + 190, top - 14), (cx + 190 + 2 * hr, top - 14)], fill=RED, width=3)
note(x0, y0 + 300, "RED brackets: head and near foot are the SAME", fill=RED)
note(x0, y0 + 330, "size on the page -- foreshortening.", fill=RED)
note(x0, y0 + 620, "Depth also comes from OVERLAP, not size.")
note(x0, y0 + 650, "Distant foot: leave vague; focus head + hands.")

# ---------------------------------------------------------------- panel 5
x0, y0 = 60, 1560
title(x0, y0, "5. Form & value: shape -> form")
note(x0, y0 + 45, "Highlight / core shadow (darkest, opposite light) /")
note(x0, y0 + 75, "reflected light / cast shadow. Value makes form.")
shapes_y = 1760
# cylinder
d.rectangle([x0, shapes_y, x0 + 130, shapes_y + 150], fill=(200, 200, 200))
d.rectangle([x0 + 95, shapes_y, x0 + 130, shapes_y + 150], fill=(60, 60, 60))
d.rectangle([x0 + 70, shapes_y, x0 + 95, shapes_y + 150], fill=(150, 150, 150))
d.ellipse([x0, shapes_y - 18, x0 + 130, shapes_y + 18], fill=(235, 235, 235),
          outline=INK)
d.ellipse([x0 + 160, shapes_y + 150, x0 + 300, shapes_y + 165], fill=(180, 180, 180))
note(x0, shapes_y + 185, "cylinder: rect + ellipses")
# sphere
sx = 420
d.ellipse([sx, shapes_y, sx + 150, shapes_y + 150], fill=(190, 190, 190))
d.ellipse([sx + 18, shapes_y + 12, sx + 55, shapes_y + 48], fill=(245, 245, 245))
d.ellipse([sx + 105, shapes_y + 55, sx + 140, shapes_y + 130], fill=(70, 70, 70))
d.ellipse([sx + 55, shapes_y + 100, sx + 105, shapes_y + 140], fill=(140, 140, 140))
d.ellipse([sx + 10, shapes_y + 150, sx + 170, shapes_y + 165], fill=(180, 180, 180))
note(sx, shapes_y + 185, "sphere: highlight, core, reflected")
# value scale 5 steps
vx = 60
for i, v in enumerate([255, 200, 150, 100, 40]):
    d.rectangle([vx + i * 90, 2080, vx + i * 90 + 80, 2150], fill=(v, v, v),
                outline=INK)
note(vx, 2165, "value scale: white -> black (use 4 values + accents)")
# cast shadow rule
note(vx, 2205, "Cast shadow lightens and softens as it leaves its source.")

# ---------------------------------------------------------------- panel 6
x0, y0 = 980, 1560
title(x0, y0, "6. Expressive pose: mood by value")
note(x0, y0 + 45, "Chiaroscuro: light focused on the face, body in")
note(x0, y0 + 75, "shadow. Despair: hands shield face, toes inward,")
note(x0, y0 + 105, "monotone values, jagged lines.")
# dark background block
d.rectangle([x0, 1760, x0 + 700, 2180], fill=(45, 45, 45))
# lit face (bright oval) vs shadowed body
d.ellipse([x0 + 280, 1800, x0 + 420, 1800 + 140], fill=(245, 245, 245),
          outline=(200, 200, 200))
d.ellipse([x0 + 320, 1855, x0 + 340, 1875], fill=INK)  # eye
d.ellipse([x0 + 360, 1855, x0 + 380, 1875], fill=INK)  # eye
d.line([(x0 + 330, 1960), (x0 + 370, 1960)], fill=INK, width=4)  # mouth
# body in shadow: mid-grey, jagged lines for despair
d.line([(x0 + 250, 1950), (x0 + 450, 1950), (x0 + 480, 2100), (x0 + 220, 2100)],
       fill=(120, 120, 120), width=6)
for i in range(6):
    yy = 2000 + i * 16
    d.line([(x0 + 240 + (i % 2) * 20, yy), (x0 + 460 - (i % 2) * 20, yy)],
           fill=(150, 150, 150), width=3)
note(x0, 2205, "Joy: loose diagonal lines, open gesture, bright values.")

d.text((60, 2310), "Rebuilt from Goldman & Goldman, The Complete Book of Poses for Artists (2017) -- own words, no copied art.",
       fill=GREY, font=font_s)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "complete_book_of_poses_goldman.png")
img.save(out)
print("saved", out, img.size, img.mode, os.path.getsize(out), "bytes")
