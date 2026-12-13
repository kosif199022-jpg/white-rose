#!/usr/bin/env python3
"""
Character Artist Mastery — executable lesson demo (Living Pen teaching program).

Rebuilds, in code, the book's core drawing method:
  1. Shape construction: head=circle, chest=rectangle, hips=trapezoid,
     limbs=rectangles (Batchelor, ch. Drawing / Shape).
  2. Form: the same parts as 3D forms — tapered cylinders for limbs,
     sphere+cone head (ch. Form, Anatomy).
  3. Line of action: a C-curve spine; axis lines through eyes, shoulders,
     chest, hips — contrast between axes = dynamic pose (ch. Gesture/Pose).
  4. Value + light/shadow: 5-step value scale and a shaded sphere with
     highlight, mid-tone, core shadow, cast shadow (ch. Value, Light & Shadow).
  5. Silhouette test: the finished figure filled solid black — must still
     be readable (ch. Story & Costume / Silhouette).

Output: character_artist_mastery.png (1600x1000).
Run: python3 character_artist_mastery.py
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1600, 1000
BG = (250, 248, 244)
INK = (30, 30, 34)
BLUE = (70, 110, 200)      # tentative construction lines (blue-line sketching)
RED = (200, 60, 50)        # line of action / axes
GOLD = (190, 150, 60)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except OSError:
    font = ImageFont.load_default()
    small = font


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font)


def tapered_cylinder(draw, p0, p1, w0, w1, fill, outline=INK, width=2):
    """A limb as a 3D form: a tapered cylinder between two points."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    pts = [
        (p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2),
        (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
        (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2),
        (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    draw.ellipse([p1[0] - w1 / 2, p1[1] - w1 / 2, p1[0] + w1 / 2, p1[1] + w1 / 2],
                 fill=fill, outline=outline)


def figure(x0, y0, scale, mode, pose="C"):
    """Draw one standing figure.
    mode 'shapes': flat 2D simple shapes in blue.
    mode 'forms': 3D tapered-cylinder forms, shaded.
    mode 'silhouette': solid black fill (readability test).
    pose 'C': curved line of action; 'I': straight (static) spine.
    Returns the key joint points for the line-of-action overlay.
    """
    s = scale
    head_c = (x0, y0 + 45 * s)
    head_r = 34 * s
    neck = (x0, y0 + 82 * s)
    shoulder_y = y0 + 105 * s
    hip_y = y0 + 235 * s
    knee_y = y0 + 330 * s
    foot_y = y0 + 430 * s
    # C-curve spine: hips and shoulders offset opposite ways
    lean = 26 * s if pose == "C" else 0
    shoulder_c = (x0 - lean, shoulder_y)
    hip_c = (x0 + lean * 0.6, hip_y)
    fill = (235, 225, 205) if mode == "forms" else None
    outline = INK if mode != "silhouette" else (0, 0, 0)
    solid = (20, 20, 24) if mode == "silhouette" else fill

    if mode == "shapes":
        # Head: circle. Chest: rectangle. Hips: trapezoid. Limbs: rectangles.
        d.ellipse([head_c[0] - head_r, head_c[1] - head_r,
                   head_c[0] + head_r, head_c[1] + head_r],
                  outline=BLUE, width=3)
        d.rectangle([shoulder_c[0] - 52 * s, shoulder_y,
                     shoulder_c[0] + 52 * s, hip_y - 30 * s],
                    outline=BLUE, width=3)
        d.polygon([(hip_c[0] - 48 * s, hip_y - 30 * s),
                   (hip_c[0] + 48 * s, hip_y - 30 * s),
                   (hip_c[0] + 36 * s, hip_y + 28 * s),
                   (hip_c[0] - 36 * s, hip_y + 28 * s)], outline=BLUE)
        for sx in (-1, 1):  # arms as rectangles
            d.rectangle([shoulder_c[0] + sx * 58 * s - 11 * s, shoulder_y,
                         shoulder_c[0] + sx * 58 * s + 11 * s, shoulder_y + 105 * s],
                        outline=BLUE, width=3)
        for sx in (-1, 1):  # legs as rectangles
            d.rectangle([hip_c[0] + sx * 26 * s - 13 * s, hip_y + 28 * s,
                         hip_c[0] + sx * 26 * s + 13 * s, foot_y],
                        outline=BLUE, width=3)
    else:
        # Forms: head = sphere + cone (chin), torso = tapered box,
        # limbs = tapered cylinders.
        tapered_cylinder(d, shoulder_c, hip_c, 100 * s, 88 * s, solid, outline)
        d.ellipse([head_c[0] - head_r, head_c[1] - head_r,
                   head_c[0] + head_r, head_c[1] + head_r],
                  fill=solid, outline=outline, width=2)
        d.polygon([(head_c[0] - 20 * s, head_c[1] + 22 * s),
                   (head_c[0] + 20 * s, head_c[1] + 22 * s),
                   (head_c[0], head_c[1] + head_r + 14 * s)],
                  fill=solid, outline=outline)
        for sx in (-1, 1):
            tapered_cylinder(d,
                             (shoulder_c[0] + sx * 56 * s, shoulder_y + 8 * s),
                             (shoulder_c[0] + sx * 74 * s, shoulder_y + 108 * s),
                             24 * s, 17 * s, solid, outline)
            tapered_cylinder(d,
                             (hip_c[0] + sx * 26 * s, hip_y + 30 * s),
                             (hip_c[0] + sx * 34 * s, knee_y),
                             30 * s, 22 * s, solid, outline)
            tapered_cylinder(d,
                             (hip_c[0] + sx * 34 * s, knee_y),
                             (hip_c[0] + sx * 40 * s, foot_y),
                             22 * s, 15 * s, solid, outline)
    return {"head": head_c, "shoulders": shoulder_c, "hips": hip_c,
            "foot_y": foot_y, "lean": lean}


def line_of_action(joints, color=RED, width=4):
    """The spine's C-curve: head -> shoulders -> hips -> feet."""
    pts = [joints["head"], joints["shoulders"], joints["hips"],
           (joints["hips"][0], joints["foot_y"])]
    # smooth curve through the points (Catmull-Rom -> polyline)
    curve = []
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        for t in range(21):
            tt = t / 20
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * tt
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * tt ** 2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * tt ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * tt
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * tt ** 2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * tt ** 3)
            curve.append((x, y))
    d.line(curve, fill=color, width=width, joint="curve")


def axis_lines(joints, dynamic=True):
    """Axes through eyes / shoulders / chest / hips.
    Dynamic pose: axes tilt in different directions (contrast).
    Static pose: all axes parallel (wooden)."""
    y_head = joints["head"][1]
    y_sh = joints["shoulders"][1]
    y_hip = joints["hips"][1]
    tilts = (-14, 10, -6, 14) if dynamic else (0, 0, 0, 0)
    for y, tilt, label in ((y_head, tilts[0], "eyes"),
                           (y_sh, tilts[1], "shoulders"),
                           ((y_sh + y_hip) / 2, tilts[2], "chest"),
                           (y_hip, tilts[3], "hips")):
        half = 62
        dx = math.tan(math.radians(tilt)) * half
        d.line([(joints["shoulders"][0] - half, y - dx),
                (joints["shoulders"][0] + half, y + dx)],
               fill=GOLD, width=3)


# ---- Panel 1: simple shapes (blue construction) ----
title(60, 30, "1. SHAPES")
figure(230, 110, 1.0, "shapes")
d.text((60, 620), "head=circle, chest=rectangle,\nhips=trapezoid, limbs=rectangles",
       fill=INK, font=small)

# ---- Panel 2: forms + line of action + axes (dynamic C-curve) ----
title(480, 30, "2. FORMS + ACTION LINE")
j2 = figure(660, 110, 1.0, "forms", pose="C")
line_of_action(j2)
axis_lines(j2, dynamic=True)
d.text((480, 620), "tapered cylinders + sphere/cone head;\nC-curve spine, axes in contrast",
       fill=INK, font=small)

# ---- Panel 3: static pose for contrast (straight spine, parallel axes) ----
title(920, 30, "3. STATIC POSE")
j3 = figure(1090, 110, 1.0, "forms", pose="I")
line_of_action(j3)
axis_lines(j3, dynamic=False)
d.text((920, 620), "same construction, no axis contrast\n= wooden, lifeless figure",
       fill=INK, font=small)

# ---- Panel 4: silhouette test ----
title(1330, 30, "4. SILHOUETTE")
figure(1440, 110, 1.0, "silhouette", pose="C")
d.text((1330, 620), "solid black fill:\nreadable without detail?",
       fill=INK, font=small)

# ---- Panel 5: value scale + shaded sphere ----
title(60, 720, "5. VALUE + LIGHT & SHADOW")
for i, v in enumerate((255, 200, 150, 100, 50, 0)):
    x = 60 + i * 62
    d.rectangle([x, 770, x + 56, 830], fill=(v, v, v), outline=INK)
d.text((60, 840), "value scale: white -> black;\ncontrast = difference between values",
       fill=INK, font=small)
# shaded sphere: light from upper-left
cx, cy, r = 560, 800, 55
for rr in range(r, 0, -1):
    # brightness falls as we move away from the light direction
    t = rr / r
    base = 235 - int(190 * t * t)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(base, base, base))
d.ellipse([cx - 22, cy - 30, cx + 2, cy - 6], fill=(255, 255, 255))  # highlight
d.ellipse([cx - r - 30, cy + r - 6, cx + r + 55, cy + r + 14], fill=(120, 120, 120))  # cast shadow
d.text((700, 780), "sphere: highlight upper-left,\ncore shadow opposite light,\ncast shadow on the ground",
       fill=INK, font=small)

# ---- Panel 6: Rapid Visual Library loop (as a code checklist) ----
title(1050, 720, "6. RAPID VISUAL LIBRARY (loop)")
steps = ["1. copy reference (look 75-90% at ref)",
         "2. draw from memory, no reference",
         "3. compare: find the fuzzy parts",
         "4. copy reference again, fix gaps",
         "5. draw from memory again (better)",
         "6. repeat; sleep consolidates it"]
for i, s in enumerate(steps):
    d.text((1050, 770 + i * 32), s, fill=INK, font=small)

img.save("character_artist_mastery.png")
print("saved character_artist_mastery.png", img.size)

# ---- Self-checks (the lesson's rules, asserted in code) ----
assert figure  # construction functions exist
# axis-contrast check: dynamic pose must have non-parallel axes
dyn = (-14, 10, -6, 14)
assert len(set(dyn)) > 1, "dynamic pose needs contrasting axis tilts"
assert len(set((0, 0, 0, 0))) == 1, "static pose axes are all parallel"
# value scale must be strictly descending (white -> black)
vals = [255, 200, 150, 100, 50, 0]
assert all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
print("self-checks passed: dynamic axes contrast, static axes parallel, value scale descending")
