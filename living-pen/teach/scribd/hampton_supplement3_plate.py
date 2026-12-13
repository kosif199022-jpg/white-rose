"""Hampton supplement 3 plate: tire mnemonic, 3-minute pen drill, pinch+spiral.

Renders a 1200x900 plate with three panels for rules 59-61 of
hampton-figure-drawing-supplement-3.md. Run: python3 hampton_supplement3_plate.py
"""
from PIL import Image, ImageDraw

W, H = 1200, 900
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

RED = (178, 34, 34)
GREEN = (30, 130, 60)
BLUE = (30, 80, 180)
DARK = (30, 30, 30)


def panel(x0, y0, x1, y1, title):
    d.rectangle([x0, y0, x1, y1], outline=DARK, width=3)
    d.text((x0 + 15, y0 + 10), title, fill=DARK)


# --- Panel 1: rule 59 — hip abductors as a tire (hip -> femur) ---
panel(30, 30, 570, 430, "Rule 59: hip abductors as a tire (hip -> femur)")
d.ellipse([150, 110, 330, 290], outline=RED, width=8)          # tire
d.ellipse([205, 165, 275, 235], outline=RED, width=5)          # tire hole
d.line([(240, 290), (240, 380)], fill=RED, width=5)            # down to femur
d.polygon([(225, 360), (255, 360), (240, 385)], fill=RED)      # arrowhead
d.text((120, 395), "tire = direction, not muscle shape", fill=DARK)

# --- Panel 2: rule 60 — 3-minute pen drill ---
panel(630, 30, 1170, 430, "Rule 60: 3-minute pen sketches (arm process)")
d.ellipse([760, 110, 920, 270], outline=BLUE, width=5)         # clock face
d.line([(840, 190), (840, 130)], fill=BLUE, width=5)           # 12 o'clock hand
d.line([(840, 190), (890, 210)], fill=BLUE, width=5)
d.text((800, 285), "3 min", fill=BLUE)
d.text((990, 120), "1 gesture + straight", fill=DARK)
d.text((990, 160), "2 cylinders", fill=DARK)
d.text((990, 200), "3 asymmetric anatomy", fill=DARK)
d.text((990, 240), "pen: no erasing", fill=RED)
d.text((660, 395), "one step at a time, timer on", fill=DARK)

# --- Panel 3: rule 61 — bend + twist = pinch + spiral together ---
panel(30, 470, 1170, 870, "Rule 61: bend + twist = pinch + spiral in one place")
d.rectangle([180, 560, 420, 760], outline=DARK, width=4)       # arm cylinder
d.arc([180, 540, 300, 660], 270, 90, fill=GREEN, width=6)      # C pinch at bend
d.arc([300, 600, 420, 720], 180, 360, fill=BLUE, width=6)      # S spiral top
d.arc([300, 660, 420, 780], 0, 180, fill=BLUE, width=6)        # S spiral bottom
d.text((120, 800), "C pinch at the joint + S spiral wrapping the cylinder", fill=DARK)
d.text((700, 600), "merge into ONE", fill=RED)
d.text((700, 640), "gesture reading:", fill=DARK)
d.text((700, 680), "C turns into S", fill=DARK)
d.text((700, 720), "do not split into", fill=DARK)
d.text((700, 760), "two competing folds", fill=DARK)

out = "/home/hatch/workspace/living-pen-build/teach/scribd/hampton_supplement3_plate.png"
img.save(out)
import os
print("ok", img.size, os.path.getsize(out), "bytes ->", out)
