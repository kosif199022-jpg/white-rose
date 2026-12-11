#!/usr/bin/env python3
"""Sketching from the Imagination: Characters (3dtotal, 2017) — teaching demo.

Encodes the book's sketching methods as six Pillow panels:
  1. Shape-first (Agazzoum): abstract blobs -> a character emerges, story follows.
  2. No-plan sketching (Agirre): loose H-pencil scribble -> HB detail, story built as you go.
  3. Gesture-first: sketch to get the gesture right (line of action), then ink wash.
  4. Character exploration sheet: one character, many head studies + full figure.
  5. Visual library: sketchbook thumbnails kept for reuse; old ideas rediscovered.
  6. Discipline loop: list weaknesses -> daily practice -> critique -> improve.
Run: python3 sketching_from_the_imagination.py  ->  sketching_from_the_imagination.png
Pillow 10.2.0. Verified 2026-12-02.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1800, 1200
BG = (250, 248, 242)
INK = (40, 40, 48)
BLUE = (70, 110, 180)      # construction / loose H-pencil line
DARK = (30, 30, 36)        # HB detail line
WASH = (120, 120, 130)     # ink wash
ACCENT = (60, 110, 140)    # 3dtotal blue-grey
RED = (180, 70, 60)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    TINY = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    FONT = SMALL = TINY = ImageFont.load_default()


def panel(x, y, w, h, title):
    d.rectangle([x, y, x + w, y + h], outline=(200, 200, 195), width=2)
    d.text((x + 12, y + 8), title, fill=ACCENT, font=FONT)


def head(cx, cy, r, style="front"):
    """A simple head study: circle + jaw + eyes, varied per style."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=DARK, width=3)
    d.polygon([(cx - r * 0.7, cy + r * 0.4), (cx + r * 0.7, cy + r * 0.4),
               (cx, cy + r * 1.35)], outline=DARK, width=3)
    if style == "front":
        for ex in (-0.35, 0.35):
            d.ellipse([cx + ex * r - 6, cy - 8, cx + ex * r + 6, cy + 8],
                      outline=DARK, width=2)
        d.arc([cx - r * 0.4, cy + r * 0.3, cx + r * 0.4, cy + r * 0.8],
              20, 160, fill=DARK, width=2)
    elif style == "profile":
        d.ellipse([cx + 0.1 * r, cy - 8, cx + 0.1 * r + 12, cy + 8],
                  outline=DARK, width=2)
        d.line([cx + 0.8 * r, cy - 0.2 * r, cx + 1.15 * r, cy + 0.3 * r,
                cx + 0.8 * r, cy + 0.5 * r], fill=DARK, width=2)
    elif style == "three-quarter":
        for ex in (-0.3, 0.4):
            d.ellipse([cx + ex * r - 6, cy - 8, cx + ex * r + 6, cy + 8],
                      outline=DARK, width=2)
        d.arc([cx - r * 0.3, cy + r * 0.3, cx + r * 0.5, cy + r * 0.8],
              20, 160, fill=DARK, width=2)
    elif style == "angry":
        for ex in (-0.35, 0.35):
            d.ellipse([cx + ex * r - 6, cy - 8, cx + ex * r + 6, cy + 8],
                      outline=DARK, width=2)
            d.line([cx + ex * r - 12, cy - 22, cx + ex * r + 12, cy - 12],
                   fill=RED, width=3)
        d.line([cx - 12, cy + r * 0.6, cx + 12, cy + r * 0.6], fill=DARK, width=3)


def figure(cx, top, scale, colour, gesture_curve=True):
    """Loose full figure from a line of action (red C-curve) + simple forms."""
    pts = []
    for t in range(0, 101):
        f = t / 100.0
        x = cx + 40 * scale * math.sin(f * 1.2) * (1 - f * 0.3)
        y = top + f * 300 * scale
        pts.append((x, y))
    if gesture_curve:
        d.line(pts, fill=RED, width=3)
    # head, torso, limbs as simple shapes along the curve
    hx, hy = pts[2]
    d.ellipse([hx - 26 * scale, hy - 26 * scale, hx + 26 * scale, hy + 26 * scale],
              outline=colour, width=3)
    sx, sy = pts[25]
    d.line([pts[15], pts[45]], fill=colour, width=max(3, int(10 * scale)))
    d.line([pts[45], pts[70]], fill=colour, width=max(3, int(8 * scale)))
    d.line([pts[70], pts[100]], fill=colour, width=max(3, int(6 * scale)))
    d.line([pts[25], (sx - 70 * scale, sy + 40 * scale)], fill=colour, width=3)
    d.line([pts[25], (sx + 70 * scale, sy - 20 * scale)], fill=colour, width=3)


# ---- Panel 1: shape-first (top-left) ----
panel(20, 20, 560, 360, "1  SHAPE-FIRST")
d.text((40, 60), "abstract shapes...", fill=BLUE, font=SMALL)
d.ellipse([60, 100, 180, 200], outline=BLUE, width=3)
d.polygon([(200, 90), (300, 140), (240, 220)], outline=BLUE, width=3)
d.rectangle([320, 110, 420, 210], outline=BLUE, width=3)
d.text((40, 240), "...a story develops, shapes come to life", fill=DARK, font=SMALL)
head(430, 300, 42, "front")
d.line([(400, 340), (380, 372)], fill=DARK, width=3)
d.line([(460, 340), (480, 372)], fill=DARK, width=3)

# ---- Panel 2: loose -> tight (top-middle) ----
panel(620, 20, 560, 360, "2  LOOSE -> TIGHT")
d.text((640, 60), "H pencil: loose scribble", fill=BLUE, font=SMALL)
for i in range(6):
    d.arc([680 + i * 4, 100, 900 + i * 4, 260], 200, 340, fill=BLUE, width=2)
    d.line([(700 + i * 8, 100), (880 - i * 6, 260)], fill=BLUE, width=1)
d.text((640, 280), "HB / mechanical: detail on top", fill=DARK, font=SMALL)
head(1030, 290, 45, "three-quarter")
d.text((880, 352), "or ink direct: no underdrawing", fill=DARK, font=TINY)

# ---- Panel 3: gesture-first + wash (top-right) ----
panel(1220, 20, 560, 360, "3  GESTURE FIRST")
d.text((1240, 60), "sketch to get the gesture right", fill=RED, font=SMALL)
d.ellipse([1300, 120, 1520, 300], fill=WASH + (70,))
figure(1400, 130, 0.55, DARK)
d.text((1240, 330), "then ink wash for tone", fill=DARK, font=SMALL)

# ---- Panel 4: exploration sheet (bottom-left) ----
panel(20, 420, 560, 360, "4  EXPLORATION SHEET")
d.text((40, 460), "one character, many head studies", fill=DARK, font=SMALL)
head(140, 580, 38, "front")
head(280, 580, 38, "profile")
head(420, 580, 38, "three-quarter")
head(140, 700, 38, "angry")
d.text((220, 660), "+ full figure with sword", fill=DARK, font=SMALL)
d.line([(330, 700), (520, 760)], fill=DARK, width=4)
d.line([(330, 760), (520, 700)], fill=DARK, width=2)

# ---- Panel 5: visual library (bottom-middle) ----
panel(620, 420, 560, 360, "5  VISUAL LIBRARY")
d.text((640, 460), "sketches kept, revisited, reused", fill=DARK, font=SMALL)
for i, (cx, cy) in enumerate([(700, 560), (830, 560), (960, 560),
                              (700, 680), (830, 680), (960, 680)]):
    d.rectangle([cx - 50, cy - 45, cx + 50, cy + 45], outline=DARK, width=2)
    head(cx, cy, 22, ["front", "profile", "three-quarter", "angry", "front", "profile"][i])
d.rectangle([910, 635, 1010, 725], outline=RED, width=3)
d.text((640, 740), "old sketchbook -> forgotten idea -> new artwork",
       fill=RED, font=SMALL)

# ---- Panel 6: discipline loop (bottom-right) ----
panel(1220, 420, 560, 360, "6  DISCIPLINE LOOP")
steps = ["1  list what to improve", "2  practise every day",
         "3  study the masters", "4  ask for critique", "5  never give up"]
y = 470
for s in steps:
    d.ellipse([1245, y, 1275, y + 30], outline=ACCENT, width=3)
    d.text((1290, y + 2), s, fill=DARK, font=SMALL)
    if y < 670:
        d.line([(1260, y + 32), (1260, y + 52)], fill=ACCENT, width=2)
    y += 52
d.text((1240, 740), "good things take time — ~3 years to a good level",
       fill=RED, font=SMALL)

img.save("/home/hatch/workspace/living-pen-build/teach/scribd/sketching_from_the_imagination.png")

# ---- self-checks ----
assert img.size == (1800, 1200), img.size
px = img.load()
# panel 1 blue construction shape present
assert any(px[x, y][:3] == BLUE for x in range(60, 180) for y in range(100, 200))
# panel 3 red line of action present
assert any(px[x, y][:3] == RED for x in range(1220, 1780) for y in range(20, 380))
# panel 5 red reuse box present
assert any(px[x, y][:3] == RED for x in range(880, 1010) for y in range(635, 725))
print("OK sketching_from_the_imagination.png", img.size)
