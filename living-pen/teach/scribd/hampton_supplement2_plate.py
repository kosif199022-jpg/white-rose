"""Hampton supplement 2 plate — forearm/hand, leg, foot, drapery, light.
Rebuilds Hampton's diagrams in our own schematic form (Pillow only).
Verified: run this file; it prints size + byte count and saves the PNG.
Rules illustrated: 36 (radius/ulna triangles), 42 (hand 1/3+2/3, finger 3:2),
44 (palm roof peak), 49-50 (leg ellipses tumbling), 51-53 (foot arches,
wrench-grabs-ball), 57 (seven drapery folds), 58 (sphere/cylinder/box light).
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except OSError:
    font = ImageFont.load_default()
    small = font

RED = (178, 34, 34)
GREEN = (30, 130, 60)
BLUE = (30, 80, 180)
DARK = (30, 30, 30)
GREY = (120, 120, 120)

def title(x, y, text):
    d.text((x, y), text, fill=DARK, font=font)

def label(x, y, text, color=DARK):
    d.text((x, y), text, fill=color, font=small)

# --- Panel A: forearm radius / ulna (Rule 36) ---
title(30, 20, "A. Forearm: ulna fat-top / radius fat-bottom")
# ulna: wide top, narrow bottom (pinky side, left); radius opposite (thumb side)
d.polygon([(70, 60), (130, 60), (110, 200), (90, 200)], outline=RED, width=3)
d.polygon([(150, 60), (170, 60), (210, 200), (150, 200)], outline=BLUE, width=3)
label(55, 205, "ulna: wide top, pinky side", RED)
label(140, 205, "radius: wide bottom, thumb side", BLUE)
label(30, 230, "pronation: radius crosses ulna; supination: parallel")

# --- Panel B: hand proportion (Rules 42, 44) ---
title(330, 20, "B. Hand: oval, half = knuckles")
d.ellipse([380, 55, 520, 235], outline=DARK, width=3)
d.line([(380, 145), (520, 145)], fill=RED, width=3)          # knuckle line = half
d.line([(380, 85), (520, 85)], fill=GREEN, width=2)          # carpus/metacarpal split
label(360, 240, "upper half: 1/3 carpus + 2/3 metacarpals", DARK)
label(360, 258, "lower half: fingers only; palm roof peaks", DARK)
label(360, 276, "at middle-finger knuckle", DARK)
# finger 3:2 — proximal 3 units, middle 2, distal ~1.33 (2/3 of middle)
x0, y0 = 560, 60
segs = [(90, RED, "proximal 3"), (60, GREEN, "middle 2"), (40, BLUE, "distal 4/3")]
y = y0
for length, color, name in segs:
    d.ellipse([x0 - 12, y, x0 + 12, y + 16], outline=color, width=2)  # knuckle sphere
    d.line([(x0, y + 8), (x0, y + length)], fill=color, width=5)
    label(x0 + 20, y + 4, name, color)
    y += length
label(540, 240, "finger: straight + sphere + cylinder;", DARK)
label(540, 258, "each bone = 2/3 of the one before", DARK)

# --- Panel C: leg ellipses tumbling + calf (Rules 49-50) ---
title(30, 320, "C. Leg: ellipses tumble down the cylinder")
for i, (cx, cy, rx, ry) in enumerate([(120, 360, 55, 30), (150, 420, 50, 28),
                                      (120, 480, 48, 26), (150, 540, 42, 24)]):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=BLUE, width=3)
    d.line([(cx - rx, cy), (cx + rx, cy)], fill=GREY, width=1)
label(30, 580, "hip abductors -> quadriceps -> calf", DARK)
label(30, 598, "calf: big ellipse -> square Achilles (lollipop)", DARK)
# calf lollipop
d.ellipse([300, 360, 380, 440], outline=GREEN, width=3)
d.rectangle([325, 440, 355, 510], outline=GREEN, width=3)
label(290, 515, "calf ellipse +", GREEN)
label(290, 533, "square tendon", GREEN)

# --- Panel D: foot arches + wrench grabs ball (Rules 51-53) ---
title(480, 320, "D. Foot: two arches; wrench grabs a ball")
# longitudinal arch (front-back) and transverse arch (side-side)
d.arc([500, 380, 700, 470], 180, 360, fill=RED, width=4)
label(500, 475, "longitudinal arch (front-back)", RED)
d.arc([740, 380, 900, 470], 180, 360, fill=BLUE, width=4)
label(730, 475, "transverse arch (side-side)", BLUE)
# wrench (box expanded) grabbing sphere, on heel cube
d.rectangle([520, 520, 600, 545], outline=DARK, width=3)   # wrench jaw/box
d.ellipse([590, 505, 650, 565], outline=RED, width=3)      # tarsus sphere
d.line([(620, 505), (620, 565)], fill=RED, width=2)         # pin: front-back spin only
d.rectangle([540, 565, 640, 610], outline=BLUE, width=3)   # calcaneus cube
label(480, 615, "wrench + pin -> ball on heel cube;", DARK)
label(480, 633, "deck-of-cards bridge -> S-slide metatarsus", DARK)
# big toe up, small toes down (Rule 54)
d.line([(760, 560), (760, 520)], fill=GREEN, width=5)
label(745, 500, "big toe: up, 2 joints, box-like", GREEN)
for i, tx in enumerate([800, 825, 850, 875]):
    d.line([(tx, 560), (tx, 595)], fill=GREY, width=4)
label(790, 600, "small toes: down, wider, one summary shape", GREY)

# --- Panel E: drapery folds (Rule 57) ---
title(30, 670, "E. Drapery: 7 folds, tension points = landmarks")
folds = [
    ("1 end", [(60, 720), (90, 700), (120, 720)]),
    ("2 cylinder", [(150, 700), (150, 740), (175, 700), (175, 740), (200, 700), (200, 740)]),
    ("3 U", [(230, 700), (230, 730), (270, 730), (270, 700)]),
    ("4 pinch", [(300, 700), (315, 740), (330, 700)]),
    ("5 S/spiral", [(360, 700), (390, 720), (360, 740)]),
    ("6 Z", [(420, 700), (450, 720), (420, 740)]),
    ("7 cape", [(480, 700), (510, 715), (540, 700)]),
]
for name, pts in folds:
    d.line(pts, fill=BLUE, width=3, joint="curve")
    label(pts[0][0] - 5, 745, name, BLUE)
label(30, 770, "folds mix; gravity pulls down unless wind/movement; figure first", DARK)

# --- Panel F: light — sphere slow, cylinder quicker, box abrupt (Rule 58) ---
title(620, 670, "F. Light: value change = surface change")
# sphere: slow gradient via concentric ellipses
for i in range(6):
    shade = 255 - i * 18
    d.ellipse([640 + i * 3, 700 + i * 3, 720 - i * 3, 780 - i * 3],
              fill=(shade, shade, shade), outline=GREY)
label(630, 785, "sphere: slow", DARK)
# cylinder: medium gradient via vertical bands
for i in range(6):
    shade = 255 - i * 28
    d.rectangle([760 + i * 10, 700, 770 + i * 10, 780], fill=(shade, shade, shade))
d.rectangle([760, 700, 820, 780], outline=GREY)
label(750, 785, "cylinder: quicker", DARK)
# box: abrupt — two flat tones only
d.polygon([(860, 700), (920, 700), (920, 780), (860, 780)], fill=(235, 235, 235))
d.polygon([(920, 700), (950, 715), (950, 780), (920, 780)], fill=(120, 120, 120))
d.polygon([(860, 700), (890, 685), (950, 685), (920, 700)], fill=(200, 200, 200))
d.line([(920, 700), (920, 780)], fill=DARK, width=2)
label(860, 785, "box: abrupt", DARK)
label(620, 815, "core shadow first; soften timing to describe the surface organically", DARK)
label(30, 840, "Hampton, Figure Drawing: Design and Invention — supplement 2 plate (schematic rebuild, own words/diagrams)", GREY)

out = "/home/hatch/workspace/living-pen-build/teach/scribd/hampton_supplement2_plate.png"
img.save(out)
import os
print("ok", img.size, os.path.getsize(out), "bytes ->", out)
