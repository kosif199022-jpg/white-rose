# -*- coding: utf-8 -*-
"""Figures from Life — Patrick J. Jones: executable drawing rules.

Draws 5 panels that encode Jones's method as runnable geometry:
  1. Gesture / chasing rhythms — long, light, loose figure-of-eight sweeps.
  2. Big to small — envelope -> rib cage + hip masses -> limbs (house analogy).
  3. Contrapposto — shoulders and hips tilt opposite; weight leg straight,
     relaxed leg bent; sacrum-dimple line reads the hip tilt.
  4. Foreshortening — overlapping forms create the illusion of depth;
     a short shape reads as long when overlaps stack on it.
  5. Sanguine on toned paper — toned paper is the mid-tone; sanguine darks
     and white highlights never touch; shadow masses are merged (massing).

Run: python3 figures_from_life_jones.py -> writes figures_from_life_jones.png
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1600, 1100
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except Exception:
    font = ImageFont.load_default(); small = font; tiny = font

INK = (30, 30, 30)
RED = (190, 40, 40)      # gesture / rhythm lines
BLUE = (40, 80, 200)     # structure
GREEN = (30, 140, 60)    # landmarks
GREY = (170, 170, 170)
SANG = (178, 74, 52)     # sanguine
TONED = (214, 196, 160)  # toned paper mid-tone
WHITE = (255, 252, 245)

def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font)

def note(x, y, text):
    d.text((x, y), text, fill=(90, 90, 90), font=small)

# ================= Panel 1: gesture / chasing rhythms =================
px, py = 40, 40
title(px, py, "1. GESTURE — chase rhythms")
note(px, py + 34, "Figure-of-eight sweeps, side to side, from the shoulder.")
cx, cy = px + 130, py + 220
# elongated figure-of-eight: two lobes, drawn as one continuous sweep
pts = []
for t in range(0, 361):
    a = math.radians(t)
    x = cx + 110 * math.sin(a)
    y = cy + 70 * math.sin(2 * a)
    pts.append((x, y))
d.line(pts, fill=RED, width=3)
# second rhythm: S-curve down the body, to the right of the eight
pts2 = []
for t in range(0, 181):
    a = math.radians(t)
    x = px + 330 + 45 * math.sin(a * 2)
    y = py + 110 + t * 1.1
    pts2.append((x, y))
d.line(pts2, fill=RED, width=3)
note(px, py + 330, "Rhythm first. Detail hand (writing grip) stays away")
note(px, py + 352, "until the gesture is found — else 'the Hairy Hand'.")

# ================= Panel 2: big to small =================
px, py = 560, 40
title(px, py, "2. BIG TO SMALL — envelope first")
note(px, py + 34, "House analogy: foundation first, gloss last.")
# envelope (light abstract outline of whole figure)
env = [(px + 120, py + 90), (px + 200, py + 90), (px + 230, py + 260),
       (px + 250, py + 380), (px + 90, py + 380), (px + 70, py + 260)]
d.line(env + [env[0]], fill=GREY, width=2)
# rib cage mass (egg) and hip mass (bowl)
d.ellipse([px + 120, py + 100, px + 200, py + 200], outline=BLUE, width=3)
d.ellipse([px + 110, py + 210, px + 210, py + 270], outline=BLUE, width=3)
# head ovoid, limbs as tubes
d.ellipse([px + 140, py + 55, px + 180, py + 95], outline=BLUE, width=2)
d.line([(px + 160, py + 270), (px + 140, py + 380)], fill=BLUE, width=3)
d.line([(px + 160, py + 270), (px + 200, py + 380)], fill=BLUE, width=3)
d.line([(px + 130, py + 130), (px + 90, py + 230)], fill=BLUE, width=3)
d.line([(px + 190, py + 130), (px + 230, py + 230)], fill=BLUE, width=3)
note(px, py + 400, "1 envelope  2 rib cage + hips  3 limbs  4 details last")

# ================= Panel 3: contrapposto =================
px, py = 1080, 40
title(px, py, "3. CONTRAPPOSTO — counterpoise")
note(px, py + 34, "Weight leg straight, relaxed leg bent; hips and")
note(px, py + 56, "shoulders tilt in opposite directions.")
# ground line
d.line([(px, py + 380), (px + 420, py + 380)], fill=GREY, width=2)
# hip line tilted up on weight side (left), shoulder line tilted opposite
d.line([(px + 150, py + 230), (px + 270, py + 205)], fill=GREEN, width=3)  # hips
d.line([(px + 150, py + 130), (px + 270, py + 155)], fill=GREEN, width=3)  # shoulders
d.text((px + 285, py + 195), "hips tilt", fill=GREEN, font=tiny)
d.text((px + 285, py + 125), "shoulders tilt", fill=GREEN, font=tiny)
# torso, weight leg (straight), relaxed leg (bent)
d.line([(px + 210, py + 105), (px + 210, py + 215)], fill=INK, width=4)
d.line([(px + 195, py + 215), (px + 185, py + 380)], fill=INK, width=4)  # weight leg
d.line([(px + 225, py + 215), (px + 265, py + 300), (px + 250, py + 380)], fill=INK, width=4)  # relaxed
d.ellipse([px + 190, py + 70, px + 230, py + 110], outline=INK, width=3)  # head
# sacrum dimples line (reads hip tilt)
d.line([(px + 195, py + 200), (px + 225, py + 200)], fill=RED, width=2)
d.text((px + 120, py + 190), "sacrum", fill=RED, font=tiny)
note(px, py + 400, "Kritios Boy, c. 480 BCE: first relaxed, natural pose.")

# ================= Panel 4: foreshortening =================
px, py = 40, 560
title(px, py, "4. FORESHORTENING — overlap makes depth")
note(px, py + 34, "A short shape reads as LONG when overlapping forms")
note(px, py + 56, "stack on it. Without overlaps the leg just looks short.")
# short leg shape (same outline) drawn twice: plain vs overlapped
# plain short leg
d.ellipse([px + 60, py + 120, px + 160, py + 190], outline=GREY, width=3)
d.text((px + 60, py + 200), "no overlap:\nlooks short", fill=(120, 120, 120), font=small)
# overlapped leg coming toward viewer: concentric overlapping ellipses
cx2, cy2 = px + 330, py + 150
for i, r in enumerate([95, 70, 48, 30]):
    d.ellipse([cx2 - r, cy2 - r * 0.55, cx2 + r, cy2 + r * 0.55],
              outline=INK if i % 2 == 0 else RED, width=3)
d.text((px + 240, py + 250), "overlaps: thigh -> knee -> shin -> foot", fill=INK, font=small)
d.text((px + 240, py + 275), "the mind reads it coming at us", fill=INK, font=small)
note(px, py + 330, "Rule: when a form looks too short, add an overlap —")
note(px, py + 352, "do not lengthen the shape.")

# ================= Panel 5: sanguine on toned paper =================
px, py = 560, 560
title(px, py, "5. SANGUINE ON TONED PAPER + MASSING")
note(px, py + 34, "Paper = mid-tone. Sanguine = darks. White = lights.")
note(px, py + 56, "They must never touch (else muddy pink).")
# toned paper patch
d.rectangle([px, py + 90, px + 380, py + 340], fill=TONED, outline=INK, width=2)
# figure silhouette in sanguine (simple torso: rib cage + hip masses)
d.ellipse([px + 140, py + 110, px + 240, py + 220], fill=SANG)
d.ellipse([px + 130, py + 220, px + 250, py + 300], fill=SANG)
# merged shadow mass (massing: two shadows become one) — right half only
d.polygon([(px + 195, py + 130), (px + 240, py + 130), (px + 250, py + 300),
           (px + 195, py + 300)], fill=(120, 45, 30))
# white highlight, kept clear of the sanguine
d.ellipse([px + 155, py + 130, px + 185, py + 165], fill=WHITE, outline=WHITE)
d.ellipse([px + 150, py + 235, px + 180, py + 270], fill=WHITE, outline=WHITE)
d.text((px + 265, py + 130), "white\nhighlight", fill=INK, font=small)
d.text((px + 265, py + 235), "massed\nshadow", fill=INK, font=small)
note(px, py + 360, "Squint: near shadows merge into one mass = massing.")

# ================= Panel 6: the three hells / checks =================
px, py = 1080, 560
title(px, py, "6. THE THREE HELLS — self-check")
note(px, py + 34, "Gesture Hell / Structural Hell / Render Hell.")
checks = [
    ("GESTURE HELL", "lines stiff, no rhythm", RED),
    ("STRUCTURE HELL", "correct but lifeless", BLUE),
    ("RENDER HELL", "polished gloss on a", (120, 60, 140)),
    ("", "weak foundation", (120, 60, 140)),
    ("CURE", "return to gestural grip;", GREEN),
    ("", "long, light, loose; big to small", GREEN),
]
y = py + 90
for label, text, col in checks:
    if label:
        d.text((px, y), label, fill=col, font=small)
    d.text((px + 170, y), text, fill=INK, font=small)
    y += 30
note(px, py + 300, "Fresh-eyes test: flip the drawing upside down")
note(px, py + 322, "or look in a mirror — errors jump out.")

# footer: time budget — slow is fast
d.text((40, 1020), "JONES TIME RULE: 10 min pose = 5 min structure + 2 min ghost-back + 2 min gesture dance + 1 min joy. "
                    "Slow is fast: fixing errors costs more than building right.", fill=(90, 90, 90), font=small)
d.text((40, 1050), "Source: Patrick J. Jones, Figures from Life (Korero Press, 2017) — rebuilt in our own words; no verbatim copying.",
       fill=(120, 120, 120), font=tiny)

out = "figures_from_life_jones.png"
img.save(out)
print("saved", out, img.size)
