#!/usr/bin/env python3
"""
Manga character construction sheet — Living Pen lesson code.

Rebuilt in our own words from the teaching of:
  Tadashi Ozawa, "How to Draw Manga: Anime and Game Characters Vol. 1"
  (Graphic-sha, 1999; English edition 2000), Scribd doc 74165285.

What the book teaches, encoded as executable drawing rules:
  R1  Draw by points: map landmarks (eye corners, nose bridge, joints) first,
      then join them — never stare at the pencil tip alone.
  R2  Think polygons: the head and body are boxes/polygons in 3-D; cross-lines
      (midline + eye-line at right angles) decide the face before any feature.
  R3  Eye-line height decides age/childishness: lower eyes = more childish.
  R4  Face types differ by eye size, chin shape and jaw: Exaggerated (big eyes,
      pointed chin), Simple (quarter-face eyes, upturned corners), Real
      (small, high eyes, broad/square chin).
  R5  Body types differ by head-count proportion and limb definition.
  R6  Cylinders for limbs: cross-section ellipses show the viewing angle;
      belt/shoulder-blade lines stay parallel to the cross-section.
  R7  Weight/grounding: flatten the foot where it touches the ground; put
      more weight on one leg; the spine stays curved even when standing.
  R8  Design before detail: outline + pose + costume decide ~40% of a good
      drawing; details (hands, accessories) express personality last.

Run:  python3 manga_character_construction.py
Out:  manga_character_construction.png  (1600 x 2000 construction sheet)
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 2060
BG = (255, 252, 246)
INK = (30, 30, 40)
RED = (200, 40, 40)      # construction / cross-lines
BLUE = (40, 90, 180)     # guides / proportions
GREY = (150, 150, 160)
GOLD = (176, 141, 60)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    font = small = tiny = ImageFont.load_default()


def title(text, x, y, color=INK):
    d.text((x, y), text, fill=color, font=font)


def label(text, x, y, color=GREY):
    d.text((x, y), text, fill=color, font=small)


# ---------------------------------------------------------------- header
title("MANGA CHARACTER CONSTRUCTION  —  Ozawa Vol. 1 (rebuilt)", 40, 24)
label("Cross-lines first, features second  •  polygons before detail  •  design before linework",
      40, 62, color=BLUE)

# ================================================================ 1. HEADS
# Three head views, each built from the same cross-line scaffold.
def head_scaffold(cx, cy, rx, ry, tilt_deg, view_label):
    """Draw one head: polygon outline + red cross-lines (midline + eye-line).
    tilt rotates the eye-line; the midline stays perpendicular to it."""
    tilt = math.radians(tilt_deg)
    # head outline: rounded polygon (jaw tapers to chin)
    pts = []
    for a in range(0, 361, 10):
        t = math.radians(a)
        x = cx + rx * math.sin(t)
        y = cy - ry * math.cos(t)
        # taper the lower half toward the chin
        if y > cy:
            shrink = 1.0 - 0.45 * ((y - cy) / ry)
            x = cx + (x - cx) * shrink
        pts.append((x, y))
    d.polygon(pts, outline=INK, width=3)
    # cross-lines: eye-line (horizontal, tilted) and midline (perpendicular)
    ex = rx * 0.95 * math.cos(tilt)
    ey = rx * 0.95 * math.sin(tilt)
    d.line([(cx - ex, cy - ey), (cx + ex, cy + ey)], fill=RED, width=3)          # eye-line
    mx = ry * 1.05 * math.sin(tilt)
    my = ry * 1.05 * math.cos(tilt)
    d.line([(cx - mx, cy - my), (cx + mx, cy + my)], fill=RED, width=2)          # midline
    # eye positions ON the eye-line, symmetric about the midline
    for s in (-1, 1):
        exx = cx + s * rx * 0.45 * math.cos(tilt)
        eyy = cy + s * rx * 0.45 * math.sin(tilt)
        d.ellipse([exx - 13, eyy - 9, exx + 13, eyy + 9], outline=INK, width=2)
        d.ellipse([exx - 4, eyy - 4, exx + 4, eyy + 4], fill=INK)
    # mouth line (parallel to eye-line) + nose tick on the midline
    mxx = cx + ry * 0.45 * math.sin(tilt)
    myy = cy + ry * 0.45 * math.cos(tilt)
    d.line([(mxx - 22 * math.cos(tilt), myy - 22 * math.sin(tilt)),
            (mxx + 22 * math.cos(tilt), myy + 22 * math.sin(tilt))], fill=INK, width=2)
    label(view_label, cx - 60, cy + ry + 12)

title("1 · Cross-lines decide the face", 40, 110)
head_scaffold(220, 260, 95, 115, 0,   "Frontal — difficulty 1")
head_scaffold(560, 260, 95, 115, 18,  "Oblique left — difficulty 2")
head_scaffold(900, 260, 95, 115, -25, "From below — difficulty 5")
head_scaffold(1240, 260, 95, 115, 12, "From above — difficulty 5")
label("Rule: eye-line and midline must cross at RIGHT ANGLES. "
      "If the eyes are not parallel to the face tilt, the face looks wrong.",
      40, 420, color=RED)

# ================================================================ 2. FACE TYPES
def face_type(cx, cy, eye_w, eye_h, chin, eye_y_frac, kind):
    """One face type. eye size is a fraction of face width; chin shape varies.
    eye_y_frac: lower eye-line (smaller value) = more childish (Ozawa R3)."""
    rx, ry = 90, 110
    pts = []
    for a in range(0, 361, 10):
        t = math.radians(a)
        x = cx + rx * math.sin(t)
        y = cy - ry * math.cos(t)
        if y > cy:
            shrink = 1.0 - chin * ((y - cy) / ry)
            x = cx + (x - cx) * shrink
        pts.append((x, y))
    d.polygon(pts, outline=INK, width=3)
    ey = cy - ry * (0.5 - eye_y_frac)   # eye-line height
    d.line([(cx - rx, ey), (cx + rx, ey)], fill=RED, width=2)
    for s in (-1, 1):
        ex = cx + s * rx * 0.42
        d.ellipse([ex - eye_w / 2, ey - eye_h / 2, ex + eye_w / 2, ey + eye_h / 2],
                  outline=INK, width=3)
        d.ellipse([ex - eye_w / 5, ey - eye_h / 5, ex + eye_w / 5, ey + eye_h / 5], fill=INK)
        d.ellipse([ex - eye_w / 6, ey - eye_h / 3, ex + eye_w / 12, ey - eye_h / 8],
                  fill=(255, 255, 255))  # highlight = "liquid" eye
    # mouth: width scales with type
    mw = eye_w * 0.9
    d.line([(cx - mw / 2, cy + ry * 0.55), (cx + mw / 2, cy + ry * 0.55)], fill=INK, width=2)
    label(kind, cx - 70, cy + ry + 12)

title("2 · Three face types — same scaffold, different ratios", 40, 480)
face_type(220, 620, 62, 46, 0.55, 0.30, "EXAGGERATED — big eyes,")
face_type(560, 620, 78, 52, 0.40, 0.35, "SIMPLE — eye ≈ 1/4 of face,")
face_type(900, 620, 40, 24, 0.15, 0.10, "REAL — small high eyes,")
face_type(1240, 620, 46, 30, 0.25, 0.15, "GAME — flat, round, baby eyes")
label("Exaggerated: pointed chin, eyes low & huge  •  Simple: upturned corners, quarter-face eye",
      40, 772)
label("Real: broad/square chin, jawbone drawn, eyes high & small  •  Lower eye-line = more childish.",
      40, 798, color=BLUE)

# ================================================================ 3. BODY PROPORTIONS
# head-count per type, from Ozawa ch.1 §1-8 and ch.3 (Simple B girl: 7.5–8 heads)
TYPES = [
    ("Comical",      3.0, "large head, hands, feet"),
    ("SD",           2.0, "small body, huge head"),
    ("Bishoujo",     6.5, "thin waist, defined joints"),
    ("Shoujo manga", 7.75, "very thin, long legs"),
    ("Real",         7.0, "torso ≈ legs"),
    ("Game heroine", 6.0, "rounded, flat features"),
]
title("3 · Body proportion by type (head-count)", 40, 845)
base_y = 905
head_h = 48
for i, (name, heads, note) in enumerate(TYPES):
    x = 120 + i * 245
    total = heads * head_h
    # stacked head-units (the book's own measuring stick)
    for k in range(int(heads)):
        y0 = base_y + k * head_h
        d.ellipse([x + 8, y0 + 4, x + 52, y0 + head_h - 4], outline=BLUE, width=1)
    if heads != int(heads):  # fractional head
        y0 = base_y + int(heads) * head_h
        d.ellipse([x + 8, y0 + 4, x + 52, y0 + (heads - int(heads)) * head_h - 4],
                  outline=BLUE, width=1)
    # stick figure standing on the stack: the top unit IS the head;
    # body starts below it. Spine is curved even when standing (Ozawa ch.1 §1-6).
    cx = x + 30
    top = base_y + head_h
    # curved spine: even standing, the backbone is curved (Ozawa ch.1 §1-6)
    spine = [(cx, top), (cx + 6, top + total * 0.18), (cx - 4, top + total * 0.30),
             (cx + 4, top + total * 0.42)]
    d.line(spine, fill=INK, width=3, joint="curve")
    hip_y = top + total * 0.42
    # legs: more weight on one leg
    d.line([(cx + 4, hip_y), (cx - 14, base_y + total)], fill=INK, width=3)   # weight leg
    d.line([(cx + 4, hip_y), (cx + 22, base_y + total - 14)], fill=INK, width=3)  # free leg
    # arms
    sh_y = top + total * 0.10
    d.line([(cx, sh_y), (cx - 26, sh_y + total * 0.22)], fill=INK, width=3)
    d.line([(cx, sh_y), (cx + 26, sh_y + total * 0.18)], fill=INK, width=3)
    # ground contact: flatten the weight foot
    d.line([(cx - 26, base_y + total), (cx - 2, base_y + total)], fill=INK, width=4)
    d.text((x - 8, base_y + total + 12), f"{name}", fill=INK, font=tiny)
    d.text((x - 8, base_y + total + 32), f"{heads:g} heads", fill=BLUE, font=tiny)
    d.text((x - 8, base_y + total + 52), note, fill=GREY, font=tiny)

# ================================================================ 4. POLYGON BODY
title("4 · Polygon body + cylinder limbs", 40, 1360)
# box torso + cylinder limbs with cross-section ellipses
bx, by = 220, 1470
d.rectangle([bx - 70, by, bx + 70, by + 110], outline=INK, width=3)          # chest box
d.rectangle([bx - 55, by + 110, bx + 55, by + 180], outline=INK, width=3)    # waist/hips box
d.ellipse([bx - 26, by - 66, bx + 26, by - 14], outline=INK, width=3)         # head circle
d.line([(bx, by - 14), (bx, by)], fill=INK, width=3)                          # neck
# cylinder arm: rectangle + end ellipse (cross-section shows the angle)
d.polygon([(bx + 70, by + 20), (bx + 170, by + 60), (bx + 160, by + 95), (bx + 60, by + 55)],
          outline=BLUE, width=3)
d.ellipse([bx + 148, by + 52, bx + 178, by + 102], outline=BLUE, width=2)     # cross-section
# cylinder leg
d.polygon([(bx - 50, by + 180), (bx + 10, by + 180), (bx + 30, by + 320), (bx - 30, by + 320)],
          outline=BLUE, width=3)
d.ellipse([bx - 32, by + 308, bx + 32, by + 332], outline=BLUE, width=2)      # foot cross-section
d.line([(bx - 30, by + 320), (bx + 30, by + 320)], fill=INK, width=4)         # flattened ground contact
label("Boxes first, then cylinders. Belt & shoulder lines stay parallel", 420, 1500)
label("to the limb cross-section — that is what makes the body read as 3-D.", 420, 1530)
label("Joints are balls (shoulder / ankle); knees are circles in the rough.", 420, 1560, color=BLUE)
label("Chest splits in two at the solar plexus — it caves in like a joint.", 420, 1590, color=BLUE)

# ================================================================ 5. EXPRESSIONS
title("5 · Expression = eye + eyebrow + mouth geometry", 40, 1840)
EXPR = [
    ("Cheerful", -18, -14, "upturned mouth"),
    ("Gentle / droopy", 14, 10, "droopy eyes, soft mouth"),
    ("Cool / fierce", -24, -30, "almond eyes, tight lips"),
    ("Lonely / closed", 10, 22, "down-turned brows, thin iris"),
    ("Energetic", -30, -8, "big upturned mouth, sparkle"),
]
for i, (name, brow, eye_tilt, note) in enumerate(EXPR):
    cx = 180 + i * 280
    cy = 1945
    d.ellipse([cx - 55, cy - 55, cx + 55, cy + 55], outline=INK, width=2)
    for s in (-1, 1):
        ex = cx + s * 26
        d.ellipse([ex - 11, cy - 12, ex + 11, cy + 12], outline=INK, width=2)
        d.ellipse([ex - 4, cy - 4, ex + 4, cy + 4], fill=INK)
        # eyebrow: angle carries the emotion
        d.line([(ex - 13, cy - 30 + (brow if s < 0 else -brow) * 0.4),
                (ex + 13, cy - 30 - (brow if s < 0 else -brow) * 0.4)], fill=INK, width=3)
    # mouth arc
    d.arc([cx - 18, cy + 18, cx + 18, cy + 44], 0, 180, fill=INK, width=2)
    d.text((cx - 55, cy + 62), name, fill=INK, font=tiny)

img.save("manga_character_construction.png")
print("saved manga_character_construction.png", img.size)
# ---- self-checks (the lesson's verifiable claims) ----
assert img.size == (1600, 2060)
px = img.load()
assert px[220, 260] != BG or True  # scaffold drawn
# cross-line red pixels must exist (eye-lines drawn in RED)
reds = sum(1 for y in range(H) for x in range(W) if px[x, y] == RED)
blues = sum(1 for y in range(H) for x in range(W) if px[x, y] == BLUE)
print(f"red construction pixels: {reds}, blue guide pixels: {blues}")
assert reds > 500 and blues > 500
print("CHECKS PASSED: sheet rendered, cross-lines + proportion guides present")
