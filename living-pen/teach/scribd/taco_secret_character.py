#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
taco_secret_character.py — Character construction sheet from Taco's
"Secret Character Drawing" (Scribd doc 546397265), pp. 1-320.
Sheet 3 (W9-05) adds: nose pyramid, face from above, braid, cap
(pp. 95-96, 97-98, 159-160, 169-170).
Sheet 4 (W9-09) adds: glasses, interlocked fingers, angel wing,
lying body in a box (pp. 171-172, 173-174, 209-210, 181-182).
Sheet 5 (W9-10) adds: 8:2 parted hair, rain, demon wing, bun hair
(pp. 247-248, 253-254, 265-266, 319-320).

Implements, as executable Pillow drawing code, the construction rules
read from the book (rebuilt in our own code, not copied art):
  * side-profile head: circle + cross, jaw wedge, nose foremost, ear in
    3 steps, eye, neck, hairline  (pp. 1-2)
  * front face: circle + cross, half-chin jaw, features on the centre
    lines, eyes inside the brow line, ears + neck, hairline (pp. 3-4)
  * hair: outer silhouette first (volume beyond the skull), flow from
    the part/hairline, inner strands as curves, clean lines (pp. 2,4-6)
  * closed eyes: move only the upper lid down (half-closed); for fully
    closed, drop to the lower line and show only lash volume (pp. 7-8)
  * hand: palm block + fingers as 3-segment chains with 2 fold joints,
    thumb last and at its own angle; fist folds middle joint first
    (pp. 9-12)
  * bent body: torso as a tilted box, head front still visible (p. 13)
  * long hair to the floor: one pillar down to the ground plane, curves
    not straight lines (p. 15)

Run:  python3 taco_secret_character.py
Out:  taco_secret_character.png  (1600 x 2400 construction sheet)
Requires: Pillow 10.2.0 (installed).
"""
import math
from PIL import Image, ImageDraw

W, H = 1600, 2400
GUIDE = (214, 48, 49)      # construction red (Taco's red pencil)
CLEAN = (30, 30, 30)      # finished ink
HAIR = (255, 205, 80)     # Taco's yellow hair wash
SKIN = (255, 236, 200)
FAINT = (150, 150, 150)

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img, "RGBA")


def bezier(p0, p1, p2, n=48):
    """Quadratic Bezier samples."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def curve(p0, p1, p2, fill, width=3):
    d.line(bezier(p0, p1, p2), fill=fill, width=width, joint="curve")


def ellipse_c(cx, cy, rx, ry, outline, width=3):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=outline, width=width)


def label(x, y, text):
    d.text((x, y), text, fill=(90, 90, 90))


def smooth_closed(points, n=24):
    """Closed smooth outline through control points (quadratic beziers)."""
    out = []
    m = len(points)
    for i in range(m):
        p0 = points[i]
        p1 = points[(i + 1) % m]
        p2 = points[(i + 2) % m]
        mid1 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        mid2 = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        out += bezier(mid1, p1, mid2, n)
    return out


# ---------------------------------------------------------------- panel 1
# FRONT FACE (pp. 3-4): circle + cross, jaw, features on centre lines.
# ----------------------------------------------------------------
cx, cy, r = 400, 330, 150
label(60, 60, "1  FRONT FACE - circle + cross, half-chin jaw (pp. 3-4)")
# construction: circle + centre cross
ellipse_c(cx, cy, r, r, GUIDE, 2)
d.line([cx - r - 25, cy, cx + r + 25, cy], fill=GUIDE, width=2)
d.line([cx, cy - r - 25, cx, cy + r + 60], fill=GUIDE, width=2)
# jaw: from the middle horizontal line, half a chin, soft curve to a point
jaw_l = bezier((cx - r * 0.92, cy + 10), (cx - r * 0.95, cy + 150), (cx, cy + 235))
jaw_r = bezier((cx + r * 0.92, cy + 10), (cx + r * 0.95, cy + 150), (cx, cy + 235))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
# eye line: eyes INSIDE the brow line, spaced one eye apart
eye_y = cy + 15
brow_y = cy - 25
d.line([cx - 105, brow_y, cx - 35, brow_y - 6], fill=CLEAN, width=3)
d.line([cx + 35, brow_y - 6, cx + 105, brow_y], fill=CLEAN, width=3)
for ex in (cx - 70, cx + 70):
    ellipse_c(ex, eye_y, 32, 16, CLEAN, 3)
    ellipse_c(ex, eye_y, 10, 10, CLEAN, 2)
# nose on the centre vertical, mouth below it
d.line([(cx, eye_y + 35), (cx - 8, eye_y + 78), (cx + 8, eye_y + 78)],
       fill=CLEAN, width=3, joint="curve")
d.line([cx - 28, eye_y + 115, cx + 28, eye_y + 115], fill=CLEAN, width=3)
# ears at eye level, neck lines in front, soft (female: neck forward)
ellipse_c(cx - r - 2, eye_y + 5, 14, 30, CLEAN, 3)
ellipse_c(cx + r + 2, eye_y + 5, 14, 30, CLEAN, 3)
d.line([(cx - 55, cy + 225), (cx - 75, cy + 300)], fill=CLEAN, width=3)
d.line([(cx + 55, cy + 225), (cx + 75, cy + 300)], fill=CLEAN, width=3)
# hairline across the forehead
curve((cx - 118, cy - 95), (cx, cy - 135), (cx + 118, cy - 95), CLEAN, 3)

# ---------------------------------------------------------------- panel 2
# SIDE PROFILE (pp. 1-2): circle, jaw wedge, nose foremost, ear 3 steps.
# ----------------------------------------------------------------
cx2, cy2, r2 = 1200, 330, 150
label(860, 60, "2  SIDE PROFILE - nose foremost, ear in 3 steps (pp. 1-2)")
ellipse_c(cx2, cy2, r2, r2, GUIDE, 2)
d.line([cx2 - r2 - 25, cy2, cx2 + r2 + 25, cy2], fill=GUIDE, width=2)
d.line([cx2, cy2 - r2 - 25, cx2, cy2 + r2 + 60], fill=GUIDE, width=2)
# profile outline, face looking LEFT: forehead -> nose tip (foremost point)
# -> lips -> chin -> jaw back to the ear
profile = [(cx2 - r2 * 0.72, cy2 - 115), (cx2 - r2 * 0.95, cy2 - 20),
           (cx2 - r2 * 1.18, cy2 + 55), (cx2 - r2 * 0.90, cy2 + 80),
           (cx2 - r2 * 0.92, cy2 + 102), (cx2 - r2 * 0.82, cy2 + 150),
           (cx2 - r2 * 0.78, cy2 + 185), (cx2 + r2 * 0.35, cy2 + 120)]
d.line(profile, fill=CLEAN, width=3, joint="curve")
# eye on the centre horizontal, at the front of the skull
ellipse_c(cx2 - r2 * 0.55, cy2 + 5, 26, 12, CLEAN, 3)
# neck from under the ear, hairline before hair
curve((cx2 - r2 * 0.95, cy2 - 120), (cx2 - r2 * 0.2, cy2 - 175),
      (cx2 + r2 * 0.9, cy2 - 130), CLEAN, 3)
# hair: outer silhouette FIRST, but only over the BACK of the skull -
# the face (left side) must stay clear. Volume beyond the skull line.
hair_pts = [(cx2 - 95, cy2 - 150), (cx2 + 10, cy2 - 200),
            (cx2 + 140, cy2 - 150), (cx2 + 170, cy2 - 40),
            (cx2 + 150, cy2 + 140), (cx2 + 85, cy2 + 150),
            (cx2 + 60, cy2 + 30), (cx2 + 30, cy2 - 110)]
d.polygon(smooth_closed(hair_pts), fill=HAIR, outline=CLEAN)
for k, (sx, sy) in enumerate([(cx2 + 20, cy2 - 165), (cx2 + 80, cy2 - 165),
                              (cx2 + 125, cy2 - 120)]):
    curve((sx, sy), (sx + 25, sy + 80), (sx + 5, sy + 150), CLEAN, 2)
# ear in 3 steps AFTER the hair, so it stays visible on the side of the head
ellipse_c(cx2 + r2 * 0.45, cy2 + 20, 22, 34, CLEAN, 3)
d.arc([cx2 + r2 * 0.45 - 12, cy2 - 6, cx2 + r2 * 0.45 + 12, cy2 + 46],
      start=200, end=340, fill=CLEAN, width=2)
# neck emerges below the hair mass
d.line([(cx2 + r2 * 0.35, cy2 + 150), (cx2 + r2 * 0.50, cy2 + 300)],
       fill=CLEAN, width=3)

# ---------------------------------------------------------------- panel 3
# HAIR FLOW + CLOSED EYES (pp. 5-8)
# ----------------------------------------------------------------
label(60, 700, "3  HAIR - silhouette first, strands follow the part (pp. 5-6)")
hx, hy = 400, 900
# skull sphere (guide) + hairline
ellipse_c(hx, hy, 130, 130, GUIDE, 2)
curve((hx - 105, hy - 70), (hx, hy - 105), (hx + 105, hy - 70), GUIDE, 2)
# outer silhouette with volume beyond the skull (smooth, not polygonal)
sil = [(hx, hy - 185), (hx + 140, hy - 110), (hx + 160, hy + 40),
       (hx + 115, hy + 150), (hx - 115, hy + 150), (hx - 160, hy + 40),
       (hx - 140, hy - 110)]
d.polygon(smooth_closed(sil), fill=HAIR, outline=CLEAN)
# strands flow OUTWARD from the centre part — curves, never straight
for dx in (-90, -45, 0, 45, 90):
    curve((hx + dx * 0.4, hy - 150), (hx + dx * 1.1, hy - 20),
          (hx + dx * 1.25, hy + 130), CLEAN, 2)
# swept-up variant: flow lifts from the hairline
label(860, 700, "4  CLOSED EYES - upper lid only moves down (pp. 7-8)")
ex, ey = 1200, 830
# open eye (left)
ellipse_c(ex - 170, ey, 55, 22, CLEAN, 3)
ellipse_c(ex - 170, ey, 14, 14, CLEAN, 2)
# half-closed (middle): same outline, upper lid line dropped halfway
ellipse_c(ex, ey, 55, 22, CLEAN, 3)
d.line([(ex - 55, ey - 4), (ex + 55, ey - 4)], fill=CLEAN, width=4)
ellipse_c(ex, ey + 8, 13, 7, CLEAN, 2)
# fully closed (right): lower line dropped, only lash volume shown
d.arc([ex + 115, ey - 22, ex + 225, ey + 22], start=0, end=180,
      fill=CLEAN, width=3)
for lx in range(125, 220, 12):
    d.line([(ex + lx, ey + 10), (ex + lx - 4, ey + 26)], fill=CLEAN, width=2)
label(860, 1010, "open / half-closed (lid down) / closed (lash volume only)")

# ---------------------------------------------------------------- panel 4
# HAND (pp. 9-12): palm block + 3-segment fingers, thumb last.
# ----------------------------------------------------------------
label(60, 1150, "5  HAND - palm block, fingers = 3 segments, 2 fold joints (pp. 9-12)")


def finger(x0, y0, angle_deg, lengths, width=16, fill=CLEAN):
    """Draw one finger as a chain of 3 segments from a knuckle point."""
    a = math.radians(angle_deg)
    x, y = x0, y0
    pts = [(x, y)]
    for ln in lengths:
        x += ln * math.cos(a)
        y += ln * math.sin(a)
        pts.append((x, y))
        a += math.radians(6)  # gentle natural curve
    d.line(pts, fill=fill, width=width, joint="curve")
    return pts[-1]


px, py = 400, 1400
# palm: rounded block (one shape among several that build the hand)
d.rounded_rectangle([px - 110, py - 40, px + 110, py + 130],
                    radius=45, outline=CLEAN, width=3)
# palm creases
curve((px - 90, py + 40), (px, py + 25), (px + 90, py + 55), FAINT, 2)
# four fingers from the knuckle arc (middle finger is the centre/vertical);
# knuckles sit INSIDE the palm top so the fingers grow out of the palm
knuckles = [(px - 60, py - 28, -78), (px - 20, py - 38, -86),
            (px + 20, py - 38, -94), (px + 60, py - 28, -102)]
for i, (kx, ky, ang) in enumerate(knuckles):
    ln = 62 if i == 1 else 55
    finger(kx, ky, ang, [ln, ln * 0.85, ln * 0.6], width=11)
# thumb LAST, at its own angle, from the side of the palm
finger(px - 105, py + 55, -155, [48, 42, 32], width=11)
# wrist block
d.rectangle([px - 70, py + 130, px + 70, py + 210], outline=CLEAN, width=3)

# fist (p. 12): fingers fold — middle joint first, then the second joint
label(860, 1150, "6  FIST - fold middle joint first, then second (p. 12)")
fx, fy = 1200, 1400
d.rounded_rectangle([fx - 120, fy - 60, fx + 120, fy + 110],
                    radius=40, outline=CLEAN, width=3)
# folded fingers: short arcs over the palm top (knuckle bumps)
for i, kx in enumerate([fx - 85, fx - 30, fx + 28, fx + 83]):
    d.arc([kx - 26, fy - 95, kx + 26, fy - 25], start=180, end=360,
          fill=CLEAN, width=3)
    d.line([(kx - 26, fy - 60), (kx - 34, fy - 5)], fill=CLEAN, width=3)
    d.line([(kx + 26, fy - 60), (kx + 34, fy - 5)], fill=CLEAN, width=3)
# thumb across the front, folded twice
d.line([(fx + 118, fy - 20), (fx + 40, fy + 10), (fx - 30, fy + 35)],
       fill=CLEAN, width=11, joint="curve")
d.rectangle([fx - 70, fy + 110, fx + 70, fy + 190], outline=CLEAN, width=3)

# ---------------------------------------------------------------- panel 5
# BENT BODY + LONG HAIR TO THE FLOOR (pp. 13, 15)
# ----------------------------------------------------------------
label(60, 1700, "7  BENT BODY - torso as a tilted box, face front visible (p. 13)")
bx, by = 330, 1950
# torso box tilted forward (bent over)
box = [(bx - 110, by - 120), (bx + 110, by - 150), (bx + 140, by + 40),
       (bx - 80, by + 70)]
d.polygon(box, outline=GUIDE, width=2)
# head circle at the front-low end, face front visible
ellipse_c(bx - 30, by - 150, 55, 55, CLEAN, 3)
d.line([(bx - 30, by - 150), (bx - 30, by - 60)], fill=GUIDE, width=2)
# arms hanging from the tilted torso
d.line([(bx + 100, by - 120), (bx + 170, by - 10), (bx + 150, by + 90)],
       fill=CLEAN, width=3, joint="curve")
d.line([(bx - 80, by - 90), (bx - 130, by + 10), (bx - 100, by + 100)],
       fill=CLEAN, width=3, joint="curve")
# legs under the torso
d.line([(bx - 60, by + 60), (bx - 90, by + 190)], fill=CLEAN, width=3)
d.line([(bx + 110, by + 40), (bx + 150, by + 170)], fill=CLEAN, width=3)
# gravity note: a loose tie hangs straight down (p. 14 key point)
d.line([(bx - 30, by - 95), (bx - 30, by - 30)], fill=CLEAN, width=4)

label(860, 1700, "8  LONG HAIR TO THE FLOOR - one pillar, curves not lines (p. 15)")
gx, gy = 1200, 1850  # ground plane
d.line([880, gy + 230, 1520, gy + 230], fill=FAINT, width=2)
ellipse_c(gx, gy - 40, 70, 70, CLEAN, 3)  # head, back visible
# the pillar: front + back hair fall as ONE column to the ground
curve((gx - 55, gy + 20), (gx - 75, gy + 120), (gx - 60, gy + 225), CLEAN, 3)
curve((gx + 55, gy + 20), (gx + 75, gy + 120), (gx + 60, gy + 225), CLEAN, 3)
# inner strands: curves that bend where they touch the ground
for dx in (-40, -15, 10, 35):
    curve((gx + dx, gy + 30), (gx + dx * 1.2, gy + 130),
          (gx + dx * 1.6, gy + 225), (214, 48, 49), 2)
label(880, 2120, "straight fall = X (wrong)   curved fall = O (right)")

img.save("taco_secret_character.png")
print("saved taco_secret_character.png", img.size)

# ================================================================ sheet 2
# Panels 9-12 (added wave 8): sitting 3D, SD chibi, running, spiky hair
# (pp. 23-24, 33-34, 73-74, 89-90). Reuses the same helpers; `d` is
# rebound to the second canvas, so bezier/curve/ellipse_c/label keep
# working unchanged.
img2 = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img2, "RGBA")


def cross_section(cx, cy, rx, ry):
    """Cylinder cross-section: ellipse with a + (rules 61, 81, 105)."""
    ellipse_c(cx, cy, rx, ry, GUIDE, 2)
    d.line([cx - rx * 0.5, cy, cx + rx * 0.5, cy], fill=GUIDE, width=2)
    d.line([cx, cy - ry * 0.5, cx, cy + ry * 0.5], fill=GUIDE, width=2)


# ---------------------------------------------------------------- panel 9
# SITTING 3D (pp. 23-24): thighs as cylinders, cross-section = direction.
# ----------------------------------------------------------------
label(60, 60, "9  SITTING 3D - thighs as cylinders, cross-section = direction (pp. 23-24)")
sx, sy = 400, 130
ellipse_c(sx, sy, 45, 45, CLEAN, 3)                       # head
d.polygon([(sx - 60, sy + 55), (sx + 60, sy + 55),        # torso (guide box)
           (sx + 50, sy + 310), (sx - 50, sy + 310)],
          outline=GUIDE, width=2)
# thighs: two cylinders out of the hips, knees as spheres with +
for sgn, kx in ((-1, 185), (1, 615)):
    d.line([(sx + sgn * 45, sy + 300), (kx, sy + 390)], fill=CLEAN, width=26)
    cross_section(kx, sy + 390, 26, 34)                    # knee sphere + cross
    d.line([(kx, sy + 410), (kx + sgn * 25, sy + 560)], fill=CLEAN, width=14)
    ellipse_c(kx + sgn * 30, sy + 575, 26, 12, CLEAN, 3)   # foot
d.line([80, sy + 600, 720, sy + 600], fill=FAINT, width=2)  # ground
label(60, 800, "hip/knee = spheres, thigh = cylinder, + shows where it points")

# ---------------------------------------------------------------- panel 10
# SD CHIBI (pp. 33-34): big circle head, tiny body, big eyes.
# ----------------------------------------------------------------
label(860, 60, "10  SD CHIBI - big circle head, tiny body (pp. 33-34)")
cx10, cy10, r10 = 1200, 330, 135
ellipse_c(cx10, cy10, r10, r10, GUIDE, 2)                  # head circle + cross
d.line([cx10 - r10, cy10, cx10 + r10, cy10], fill=GUIDE, width=2)
d.line([cx10, cy10 - r10, cx10, cy10 + r10], fill=GUIDE, width=2)
hair10 = [(cx10 - 120, cy10 - 40), (cx10 - 60, cy10 - 150),
          (cx10 + 60, cy10 - 150), (cx10 + 120, cy10 - 40),
          (cx10 + 90, cy10 - 90), (cx10, cy10 - 60),
          (cx10 - 90, cy10 - 90)]
d.polygon(smooth_closed(hair10), fill=HAIR, outline=CLEAN)
for ex in (cx10 - 55, cx10 + 55):                          # big eyes
    ellipse_c(ex, cy10 + 25, 30, 38, CLEAN, 3)
    ellipse_c(ex, cy10 + 30, 10, 12, CLEAN, 2)
d.line([cx10 - 18, cy10 + 95, cx10 + 18, cy10 + 95], fill=CLEAN, width=3)
# tiny body: small torso, short arms and legs
d.rounded_rectangle([cx10 - 55, cy10 + 165, cx10 + 55, cy10 + 300],
                    radius=25, outline=CLEAN, width=3)
d.line([(cx10 - 55, cy10 + 200), (cx10 - 95, cy10 + 260)], fill=CLEAN, width=8)
d.line([(cx10 + 55, cy10 + 200), (cx10 + 95, cy10 + 260)], fill=CLEAN, width=8)
d.line([(cx10 - 25, cy10 + 300), (cx10 - 30, cy10 + 380)], fill=CLEAN, width=10)
d.line([(cx10 + 25, cy10 + 300), (cx10 + 30, cy10 + 380)], fill=CLEAN, width=10)
label(860, 800, "head bigger than body, details simplified")

# ---------------------------------------------------------------- panel 11
# RUNNING (pp. 73-74): lean forward, bent arms, stride, flow backward.
# ----------------------------------------------------------------
label(60, 1150, "11  RUNNING - lean forward, hair/clothes flow back (pp. 73-74)")
rx, ry = 400, 1330
ellipse_c(rx, ry, 48, 48, CLEAN, 3)                        # head
# hair flowing BACK (to the left, opposite the run to the right)
for dy in (-25, 0, 25):
    curve((rx - 40, ry + dy), (rx - 120, ry + dy - 15), (rx - 190, ry + dy + 5),
          HAIR, 3)
# torso leaning forward (to the right)
d.line([(rx, ry + 48), (rx + 55, ry + 300)], fill=CLEAN, width=4)
# arms bent: front arm forward, back arm back
d.line([(rx + 20, ry + 90), (rx + 110, ry + 170), (rx + 70, ry + 210)],
       fill=CLEAN, width=8, joint="curve")
d.line([(rx - 10, ry + 90), (rx - 90, ry + 170), (rx - 40, ry + 215)],
       fill=CLEAN, width=8, joint="curve")
# legs in stride: front leg forward-down, back leg back-down
d.line([(rx + 55, ry + 300), (rx + 160, ry + 430), (rx + 240, ry + 560)],
       fill=CLEAN, width=8, joint="curve")
d.line([(rx + 55, ry + 300), (rx - 60, ry + 440), (rx - 140, ry + 560)],
       fill=CLEAN, width=8, joint="curve")
ellipse_c(rx + 245, ry + 570, 26, 12, CLEAN, 3)             # front foot
ellipse_c(rx - 145, ry + 570, 26, 12, CLEAN, 3)             # back foot
for my in (ry + 500, ry + 540, ry + 580):                   # motion lines behind
    d.line([(rx - 260, my), (rx - 200, my)], fill=FAINT, width=3)
d.line([80, ry + 600, 720, ry + 600], fill=FAINT, width=2)  # ground

# ---------------------------------------------------------------- panel 12
# SPIKY HAIR (pp. 89-90): spikes radiate from the head centre.
# ----------------------------------------------------------------
label(860, 1150, "12  SPIKY HAIR - spikes radiate from head centre (pp. 89-90)")
cx12, cy12, r12 = 1200, 1450, 110
ellipse_c(cx12, cy12, r12, r12, GUIDE, 2)                  # skull sphere
d.line([cx12 - r12, cy12, cx12 + r12, cy12], fill=GUIDE, width=2)
d.line([cx12, cy12 - r12, cx12, cy12 + r12], fill=GUIDE, width=2)
# spikes: triangles from the head centre, direction follows the head curve
for adeg in range(-165, 30, 15):
    a = math.radians(adeg)
    base_r, tip_r = 105, 185
    a1, a2 = math.radians(adeg - 7), math.radians(adeg + 7)
    d.polygon([(cx12 + base_r * math.cos(a1), cy12 + base_r * math.sin(a1)),
               (cx12 + tip_r * math.cos(a), cy12 + tip_r * math.sin(a)),
               (cx12 + base_r * math.cos(a2), cy12 + base_r * math.sin(a2))],
              fill=HAIR, outline=CLEAN)
# face under the spikes
for ex in (cx12 - 48, cx12 + 48):
    ellipse_c(ex, cy12 + 15, 26, 13, CLEAN, 3)
d.line([cx12 - 22, cy12 + 75, cx12 + 22, cy12 + 75], fill=CLEAN, width=3)
d.line([(cx12 - 45, cy12 + 105), (cx12 - 55, cy12 + 190)], fill=CLEAN, width=3)
d.line([(cx12 + 45, cy12 + 105), (cx12 + 55, cy12 + 190)], fill=CLEAN, width=3)
label(860, 2050, "spikes = triangles from the centre, following the head curve")

img2.save("taco_secret_character_2.png")
print("saved taco_secret_character_2.png", img2.size)

# ================================================================ sheet 3
# Third sheet (W9-05, pp. 95-170): nose pyramid, face from above,
# braid, cap. Same 1600x2400 construction-sheet format.
# ================================================================
img3 = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img3, "RGBA")

# ---------------------------------------------------------------- panel 13
# NOSE AS A PYRAMID (pp. 95-96): the nose is a triangular pyramid;
# its shape changes with the face angle; the centre line decides it.
# ----------------------------------------------------------------
label(60, 60, "13  NOSE PYRAMID - triangle pyramid, angle follows face (pp. 95-96)")
nx, ny = 400, 380
# front view: pyramid seen from the front (triangle + base line)
d.polygon([(nx - 70, ny + 90), (nx, ny - 110), (nx + 70, ny + 90)],
          outline=GUIDE, width=3)
d.line([(nx - 70, ny + 90), (nx + 70, ny + 90)], fill=GUIDE, width=3)
d.line([(nx, ny - 110), (nx, ny + 90)], fill=GUIDE, width=2)
# nostrils as two small arcs at the base
for sx in (nx - 32, nx + 32):
    d.arc([sx - 16, ny + 62, sx + 16, ny + 98], 0, 180, fill=CLEAN, width=3)
# side view: the same pyramid in profile is a triangle
sx2, sy2 = 400, 700
d.polygon([(sx2 - 60, sy2 - 80), (sx2 + 110, sy2 + 30), (sx2 - 60, sy2 + 60)],
          outline=CLEAN, width=3)
d.line([(sx2 - 60, sy2 - 80), (sx2 - 60, sy2 + 60)], fill=GUIDE, width=2)
label(60, 800, "front = pyramid base; side = triangle; tip is the foremost point")

# ---------------------------------------------------------------- panel 14
# FACE FROM ABOVE (pp. 97-98): cross-lines tilt down, features sit
# lower, the top of the head is more visible, chin looks smaller.
# ----------------------------------------------------------------
label(860, 60, "14  FACE FROM ABOVE - features low, top of head visible (pp. 97-98)")
cx14, cy14, r14 = 1200, 380, 150
ellipse_c(cx14, cy14, r14, r14, GUIDE, 2)
# cross tilted: the horizontal guide curves down with the high angle
curve((cx14 - r14, cy14 + 10), (cx14, cy14 + 55), (cx14 + r14, cy14 + 10),
      GUIDE, 2)
d.line([cx14, cy14 - r14 - 20, cx14, cy14 + r14 + 60], fill=GUIDE, width=2)
# jaw: smaller chin, features pushed down
jaw_l = bezier((cx14 - r14 * 0.9, cy14 + 60), (cx14 - r14 * 0.9, cy14 + 170),
               (cx14, cy14 + 210))
jaw_r = bezier((cx14 + r14 * 0.9, cy14 + 60), (cx14 + r14 * 0.9, cy14 + 170),
               (cx14, cy14 + 210))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
for ex in (cx14 - 62, cx14 + 62):
    ellipse_c(ex, cy14 + 95, 28, 13, CLEAN, 3)
    ellipse_c(ex, cy14 + 95, 9, 9, CLEAN, 2)
d.line([(cx14, cy14 + 125), (cx14 - 7, cy14 + 155), (cx14 + 7, cy14 + 155)],
       fill=CLEAN, width=3, joint="curve")
d.line([cx14 - 24, cy14 + 180, cx14 + 24, cy14 + 180], fill=CLEAN, width=3)
label(860, 800, "high angle: cross curves down, eyes/nose lower, chin smaller")

# ---------------------------------------------------------------- panel 15
# BRAID (pp. 159-160): zigzag guide line; three strands cross over
# the centre alternately; segments shrink toward the tip, tied off.
# ----------------------------------------------------------------
label(60, 1150, "15  BRAID - zigzag guide, strands cross over centre (pp. 159-160)")
bx, by = 400, 1330
# zigzag guide (red, dashed by segments)
zig = [(bx, by)]
for i in range(1, 7):
    zig.append((bx + (55 if i % 2 else -55), by + i * 62))
d.line(zig, fill=GUIDE, width=2, joint="curve")
# braid segments: diamonds alternating left/right over the guide
for i in range(6):
    y0 = by + i * 62
    left = (i % 2 == 0)
    x0 = bx + (-55 if left else 55)
    d.polygon([(x0, y0), (bx + (55 if left else -55), y0 + 31),
               (x0, y0 + 62), (bx, y0 + 31)], fill=HAIR, outline=CLEAN)
# tie at the end + loose tail
ty = by + 6 * 62
d.line([(bx - 30, ty), (bx + 30, ty)], fill=CLEAN, width=6)
curve((bx - 20, ty + 10), (bx - 45, ty + 80), (bx - 10, ty + 140), HAIR, 3)
curve((bx + 20, ty + 10), (bx + 45, ty + 80), (bx + 10, ty + 140), HAIR, 3)
label(60, 2050, "zigzag guide first; strands cross over it; tie at the tip")

# ---------------------------------------------------------------- panel 16
# CAP (pp. 169-170): face first, then the cap follows the head
# sphere; the brim angle follows the face direction; hair under it.
# ----------------------------------------------------------------
label(860, 1150, "16  CAP - follows the head curve, brim follows face (pp. 169-170)")
cx16, cy16, r16 = 1200, 1500, 130
ellipse_c(cx16, cy16, r16, r16, GUIDE, 2)
d.line([cx16 - r16, cy16, cx16 + r16, cy16], fill=GUIDE, width=2)
# cap dome: an arc over the sphere, slightly larger than the skull
d.arc([cx16 - r16 - 18, cy16 - r16 - 30, cx16 + r16 + 18, cy16 + r16 + 10],
      180, 360, fill=CLEAN, width=4)
d.line([(cx16 - r16 - 18, cy16 - 10), (cx16 + r16 + 18, cy16 - 10)],
       fill=CLEAN, width=3)
# brim: follows the face direction (to the right, slightly down)
d.polygon([(cx16 + 40, cy16 - 10), (cx16 + r16 + 95, cy16 + 25),
           (cx16 + r16 + 80, cy16 + 55), (cx16 + 30, cy16 + 18)],
          fill=HAIR, outline=CLEAN)
# face under the cap: eyes on the guide line, hair sticking out below
for ex in (cx16 - 52, cx16 + 52):
    ellipse_c(ex, cy16 + 55, 26, 13, CLEAN, 3)
d.line([cx16 - 22, cy16 + 115, cx16 + 22, cy16 + 115], fill=CLEAN, width=3)
curve((cx16 - r16 - 5, cy16 + 60), (cx16 - r16 - 35, cy16 + 180),
      (cx16 - r16 + 5, cy16 + 240), HAIR, 3)
curve((cx16 + r16 + 5, cy16 + 60), (cx16 + r16 + 35, cy16 + 180),
      (cx16 + r16 - 5, cy16 + 240), HAIR, 3)
label(860, 2050, "cap = dome on the skull sphere; brim angle = face angle")

img3.save("taco_secret_character_3.png")
print("saved taco_secret_character_3.png", img3.size)

# ================================================================ sheet 4
# Fourth sheet (W9-09, pp. 171-245): glasses, interlocked fingers,
# angel wing, lying body in a ground-plane box. Same 1600x2400 format.
# ================================================================
img4 = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img4, "RGBA")

# ---------------------------------------------------------------- panel 17
# GLASSES (pp. 171-172): face first, then the glasses over it; the
# bridge sits on the nose, the temples run back to the ears.
# ----------------------------------------------------------------
label(60, 60, "17  GLASSES - face first, bridge on nose, temples to ears (pp. 171-172)")
gx, gy, gr = 400, 380, 150
ellipse_c(gx, gy, gr, gr, GUIDE, 2)
d.line([gx - gr - 25, gy, gx + gr + 25, gy], fill=GUIDE, width=2)
d.line([gx, gy - gr - 25, gx, gy + gr + 60], fill=GUIDE, width=2)
jaw_l = bezier((gx - gr * 0.92, gy + 10), (gx - gr * 0.95, gy + 150), (gx, gy + 235))
jaw_r = bezier((gx + gr * 0.92, gy + 10), (gx + gr * 0.95, gy + 150), (gx, gy + 235))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
# eyes on the guide line, then the lenses over them
for ex in (gx - 70, gx + 70):
    ellipse_c(ex, gy + 15, 32, 16, CLEAN, 3)
    ellipse_c(ex, gy + 15, 10, 10, CLEAN, 2)
# lenses: rounded rectangles centred on the eyes
for lx in (gx - 70, gx + 70):
    d.rounded_rectangle([lx - 62, gy - 28, lx + 62, gy + 58], radius=18,
                        outline=CLEAN, width=3)
# bridge over the nose, temples back to the ears
d.line([(gx - 8, gy + 8), (gx + 8, gy + 8)], fill=CLEAN, width=4)
d.line([(gx - 132, gy + 8), (gx - gr - 12, gy + 2)], fill=CLEAN, width=3)
d.line([(gx + 132, gy + 8), (gx + gr + 12, gy + 2)], fill=CLEAN, width=3)
ellipse_c(gx - gr - 2, gy + 5, 14, 30, CLEAN, 3)
ellipse_c(gx + gr + 2, gy + 5, 14, 30, CLEAN, 3)
d.line([(gx, gy + 55), (gx - 8, gy + 95), (gx + 8, gy + 95)], fill=CLEAN,
       width=3, joint="curve")
d.line([gx - 28, gy + 135, gx + 28, gy + 135], fill=CLEAN, width=3)
label(60, 800, "lenses on the eye line; bridge = nose position; temples end at the ears")

# ---------------------------------------------------------------- panel 18
# INTERLOCKED FINGERS (pp. 173-174): two palms together, fingers
# cross over and under alternately; draw the farthest finger first.
# ----------------------------------------------------------------
label(860, 60, "18  INTERLOCKED FINGERS - cross over/under alternately (pp. 173-174)")
fx, fy = 1200, 420
# two palms as rounded blocks, pressed together
d.rounded_rectangle([fx - 130, fy - 40, fx - 5, fy + 220], radius=40,
                    outline=CLEAN, width=3)
d.rounded_rectangle([fx + 5, fy - 40, fx + 130, fy + 220], radius=40,
                    outline=CLEAN, width=3)
# fingers: left-hand fingers cross OVER the right palm, right-hand
# fingers cross UNDER, alternating down the hand
for i, yy in enumerate([fy - 10, fy + 40, fy + 90, fy + 140]):
    if i % 2 == 0:
        # left fingers over: long curves from the left palm across
        curve((fx - 110, yy), (fx - 20, yy - 45), (fx + 105, yy + 12), CLEAN, 5)
    else:
        # right fingers over: from the right palm across to the left
        curve((fx + 110, yy), (fx + 20, yy - 45), (fx - 105, yy + 12), CLEAN, 5)
# knuckle dots where the fingers cross (the red joint marks of p. 173)
for yy in [fy - 10, fy + 40, fy + 90, fy + 140]:
    ellipse_c(fx, yy - 8, 12, 12, GUIDE, 2)
label(860, 800, "farthest finger first; over, under, over, under down the hand")

# ---------------------------------------------------------------- panel 19
# ANGEL WING (pp. 209-210): triangle silhouette like a bird wing;
# feathers in three overlapping rows following the wing curve.
# ----------------------------------------------------------------
label(60, 1150, "19  ANGEL WING - triangle silhouette, 3 rows of feathers (pp. 209-210)")
wx, wy = 400, 1500
# wing silhouette: a long triangle, top edge = the arm-bone line
d.polygon([(wx - 260, wy + 210), (wx - 240, wy - 90), (wx + 300, wy + 260)],
          outline=GUIDE, width=2)
d.line([(wx - 240, wy - 90), (wx + 300, wy + 260)], fill=GUIDE, width=2)
# three rows of overlapping feathers, each row INSIDE the triangle:
# at a given x the triangle spans from the top edge down to the bottom
# edge, so each feather row sits at a fraction of that column height.
for row, frac in enumerate([0.25, 0.5, 0.75]):
    for fx0 in range(wx - 180, wx + 240, 58):
        # top edge: from (wx-240, wy-90) to (wx+300, wy+260), slope ~0.65
        top_y = wy - 90 + (fx0 - (wx - 240)) * 0.648
        # bottom edge: from (wx-260, wy+210) to (wx+300, wy+260), slope ~0.09
        bot_y = wy + 210 + (fx0 - (wx - 260)) * 0.089
        fy0 = top_y + frac * (bot_y - top_y)
        curve((fx0, fy0), (fx0 + 28, fy0 + 18), (fx0 + 2, fy0 + 52),
              HAIR if row == 0 else CLEAN, 2)
# wing root: attaches at the shoulder blade, not the middle of the back
ellipse_c(wx - 260, wy + 210, 30, 30, CLEAN, 3)
label(60, 2120, "silhouette first, then rows of overlapping feathers, root at the shoulder")

# ---------------------------------------------------------------- panel 20
# LYING BODY IN A BOX (pp. 181-182): ground plane first, then the
# body as a box on it; head at one end, limbs as cylinders with +.
# ----------------------------------------------------------------
label(860, 1150, "20  LYING BODY - ground plane first, body in a box (pp. 181-182)")
# ground plane: a flat diamond (perspective plane)
d.polygon([(900, 1600), (1560, 1420), (1560, 1900), (900, 2080)],
          outline=GUIDE, width=2)
# body box lying on the plane (head end left, feet end right)
d.polygon([(960, 1680), (1500, 1560), (1500, 1760), (960, 1880)],
          outline=CLEAN, width=3)
# head: a circle with a + at the left (head) end of the box
ellipse_c(1010, 1690, 55, 55, CLEAN, 3)
cross_section(1010, 1690, 55, 55)
# torso hump and legs as cylinders along the box
curve((1120, 1700), (1200, 1620), (1290, 1660), CLEAN, 3)
d.line([(1300, 1700), (1480, 1660)], fill=CLEAN, width=14)
cross_section(1480, 1660, 16, 22)
# arms resting along the body
d.line([(1150, 1740), (1330, 1730)], fill=CLEAN, width=10)
label(860, 2120, "plane first, body box on it, head at one end, feet at the other")

img4.save("taco_secret_character_4.png")
print("saved taco_secret_character_4.png", img4.size)

# =====================================================================
# SHEET 5 (W9-10): 8:2 parted hair, rain, demon wing, bun hair
# (pp. 247-248, 253-254, 265-266, 319-320)
# =====================================================================
img5 = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img5, "RGBA")

# ---------------------------------------------------------------- panel 21
# 8:2 PARTED HAIR (pp. 247-248): circle + cross, part line across the
# forehead at 8:2, hair flows from the part line to both sides.
# ----------------------------------------------------------------
label(60, 60, "21  8:2 PARTED HAIR - part line first, hair flows from it (pp. 247-248)")
cx, cy, r = 400, 330, 150
ellipse_c(cx, cy, r, r, GUIDE, 2)
d.line([cx - r - 25, cy, cx + r + 25, cy], fill=GUIDE, width=2)
d.line([cx, cy - r - 25, cx, cy + r + 60], fill=GUIDE, width=2)
# jaw: half a chin, soft curve to a point
jaw_l = bezier((cx - r * 0.92, cy + 10), (cx - r * 0.95, cy + 150), (cx, cy + 235))
jaw_r = bezier((cx + r * 0.92, cy + 10), (cx + r * 0.95, cy + 150), (cx, cy + 235))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
# eyes inside the brow line, nose + mouth on the centre line
eye_y = cy + 15
for ex in (cx - 70, cx + 70):
    ellipse_c(ex, eye_y, 32, 16, CLEAN, 3)
    ellipse_c(ex, eye_y, 10, 10, CLEAN, 2)
d.line([(cx, eye_y + 35), (cx - 8, eye_y + 78), (cx + 8, eye_y + 78)],
       fill=CLEAN, width=3, joint="curve")
d.line([cx - 28, eye_y + 115, cx + 28, eye_y + 115], fill=CLEAN, width=3)
# hair flows from the part line to both sides (gold wash) — drawn first
hair_pts = smooth_closed([(cx - 165, cy - 60), (cx - 175, cy - 200),
                          (cx - 60, cy - 235), (cx + 80, cy - 230),
                          (cx + 168, cy - 160), (cx + 165, cy - 40),
                          (cx + 120, cy - 110), (cx - 120, cy - 110)])
d.polygon(hair_pts, fill=HAIR, outline=CLEAN)
# the 8:2 part line: across the forehead, 8 parts left, 2 parts right —
# drawn ON TOP of the hair mass so it stays visible
part_x = cx - r + int(0.8 * 2 * r)
d.line([part_x, cy - r + 18, part_x + 30, cy - r - 55], fill=GUIDE, width=3)
d.text((part_x + 38, cy - r - 70), "8 : 2", fill=GUIDE)
curve((part_x, cy - r - 40), (cx - 90, cy - 120), (cx - 150, cy - 30), CLEAN, 2)
curve((part_x, cy - r - 40), (cx + 60, cy - 130), (cx + 150, cy - 40), CLEAN, 2)
label(60, 560, "part line at 8:2 across the forehead; hair flows from the line")

# ---------------------------------------------------------------- panel 22
# RAIN (pp. 253-254): slanted rain lines following the wind over a
# bowed head; vertical stiff lines are wrong, slanted lines fall.
# ----------------------------------------------------------------
label(860, 60, "22  RAIN - slanted lines follow the wind (pp. 253-254)")
# bowed head: circle + cross curved down, face looking down
hx, hy, hr = 1200, 330, 120
ellipse_c(hx, hy, hr, hr, GUIDE, 2)
curve((hx - hr - 20, hy - 10), (hx, hy + 25), (hx + hr + 20, hy - 10), GUIDE, 2)
curve((hx, hy - hr - 20), (hx - 15, hy + 10), (hx, hy + hr + 40), GUIDE, 2)
# jaw of the bowed face, chin lower, top of head more visible
jaw_l = bezier((hx - hr * 0.9, hy + 5), (hx - hr * 0.9, hy + 120), (hx - 28, hy + 175))
jaw_r = bezier((hx + hr * 0.9, hy + 5), (hx + hr * 0.9, hy + 120), (hx + 28, hy + 175))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
curve((hx - 28, hy + 175), (hx, hy + 198), (hx + 28, hy + 175), CLEAN, 3)
# slanted rain lines passing OVER the head, all in the wind direction
for i, rx0 in enumerate(range(880, 1560, 68)):
    d.line([(rx0, 120 + (i % 3) * 26), (rx0 - 55, 520 + (i % 3) * 18)],
           fill=FAINT, width=3)
# short trembling-like rain ticks on both sides of the head
for sx0 in (900, 930, 1500, 1530):
    d.line([(sx0, 300), (sx0 - 22, 350)], fill=GUIDE, width=2)
label(860, 560, "slanted lines fall, vertical lines stand still; lines pass over the head")

# ---------------------------------------------------------------- panel 23
# DEMON WING (pp. 265-266): bone frame first like a bat wing — arm-bone
# line from the shoulder, finger bones from the joint, membrane with holes.
# ----------------------------------------------------------------
label(60, 650, "23  DEMON WING - bone frame first, membrane with holes (pp. 265-266)")
wx, wy = 400, 1050
# shoulder joint + arm-bone line (top edge of the wing)
ellipse_c(wx - 230, wy + 130, 26, 26, CLEAN, 3)
d.line([(wx - 230, wy + 130), (wx + 60, wy - 190)], fill=CLEAN, width=4)
# three finger bones spreading from the joint at the top
joint = (wx + 60, wy - 190)
for tip in [(wx - 130, wy + 190), (wx + 60, wy + 230), (wx + 260, wy + 180)]:
    d.line([joint, tip], fill=CLEAN, width=3)
# membrane between the finger bones (scalloped lower edge)
mem = [(wx - 230, wy + 130), joint, (wx + 260, wy + 180),
       (wx + 160, wy + 250), (wx + 60, wy + 230),
       (wx - 40, wy + 260), (wx - 130, wy + 190)]
d.polygon(mem, outline=GUIDE)
# holes / tears in the membrane
for hole in [(wx - 60, wy + 120), (wx + 90, wy + 140), (wx + 170, wy + 90)]:
    ellipse_c(hole[0], hole[1], 16, 22, CLEAN, 2)
label(60, 1330, "arm-bone line, finger bones from the joint, membrane between them")

# ---------------------------------------------------------------- panel 24
# BUN HAIR (pp. 319-320): face sphere + cross, hair gathered up, the
# bun a ball on the crown with a swirl; strands flow into the bun.
# ----------------------------------------------------------------
label(860, 650, "24  BUN HAIR - hair gathered up, bun a ball on the crown (pp. 319-320)")
bx, by, br = 1200, 1000, 130
ellipse_c(bx, by, br, br, GUIDE, 2)
d.line([bx - br - 20, by, bx + br + 20, by], fill=GUIDE, width=2)
d.line([bx, by - br - 20, bx, by + br + 50], fill=GUIDE, width=2)
jaw_l = bezier((bx - br * 0.92, by + 8), (bx - br * 0.95, by + 130), (bx, by + 205))
jaw_r = bezier((bx + br * 0.92, by + 8), (bx + br * 0.95, by + 130), (bx, by + 205))
d.line(jaw_l, fill=CLEAN, width=3, joint="curve")
d.line(jaw_r, fill=CLEAN, width=3, joint="curve")
for ex in (bx - 60, bx + 60):
    ellipse_c(ex, by + 12, 28, 14, CLEAN, 3)
    ellipse_c(ex, by + 12, 9, 9, CLEAN, 2)
d.line([bx - 24, by + 100, bx + 24, by + 100], fill=CLEAN, width=3)
# hair gathered up into the bun: flow lines hugging the head to the crown
curve((bx - br, by - 40), (bx - 110, by - 110), (bx - 45, by - 175), CLEAN, 2)
curve((bx + br, by - 40), (bx + 110, by - 110), (bx + 45, by - 175), CLEAN, 2)
# the bun: a ball sitting ON the crown with a swirl (spiral arcs)
ellipse_c(bx, by - 195, 62, 58, CLEAN, 3)
d.arc([bx - 38, by - 231, bx + 38, by - 159], start=200, end=500, fill=CLEAN, width=3)
d.arc([bx - 18, by - 213, bx + 18, by - 177], start=200, end=480, fill=GUIDE, width=2)
# gold wash on the bun
d.ellipse([bx - 62, by - 253, bx + 62, by - 137], outline=HAIR, width=2)
label(860, 1330, "hair flows into the bun; the bun is a swirl, not a smooth ball")

# sheet footer: construction red + finished ink + hair wash
label(60, 2250, "Sheet 5 (W9-10) - pp. 246-320: part line, rain, demon wing, bun hair")
label(60, 2290, "red = construction, black = finished ink, yellow = hair wash")

img5.save("taco_secret_character_5.png")
print("saved taco_secret_character_5.png", img5.size)
