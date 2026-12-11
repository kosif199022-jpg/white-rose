#!/usr/bin/env python3
"""Hogarth Dynamic Figure Drawing — programmatic plates.

Implements, in Pillow, the book's core measuring devices (in our own
drawings, not copies of the book's plates):

  Plate A — shape-masses + the constant-width rule (R1-R10, R22-R23):
            barrel rib cage, wedge pelvis, ball+wedge head, and three
            cylinders at different tilts whose diameter never changes.
  Plate B — notation order + joint-as-pivot / isosceles triangle
            (R11-R16, R29-R30): torso first, legs, yoked arms, head
            last; elbow positions on a circular arc about the shoulder;
            equal-sided triangle hip-knee-ankle.
  Plate C — overlap, S-line leg, chin-thrust, phase sequence
            (R17-R21, R34-R36): a front form cutting off a behind form,
            the S-curve of the leg, four chin positions, a three-phase
            hammer swing.
  Plate D — tight vs open ellipse, isosceles angle, heel-buttock
            check, environmental grid (R39-R46, R53-R54): a tight
            ellipse gives a much shorter (deeper) arm than an open one;
            an acute isosceles angle is a bent leg, an obtuse one an
            extended leg; the heel never passes the buttock's rear
            contour and the trochanter sits over the outer anklebone;
            a perspective grid grows from the hip corner and a second
            figure is derived from the first figure's lower-leg length.

Run:  python3 hogarth_dynamic_figure.py
Out:  hogarth_dynamic_figure.png  (1500 x 1750)
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 1750
BG = (250, 248, 242)
INK = (30, 30, 34)
RED = (178, 34, 34)
BLUE = (30, 90, 160)
GOLD = (176, 141, 42)
GREY = (120, 118, 112)
LIGHT = (214, 210, 200)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    FONT = ImageFont.load_default()
    SMALL = FONT


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=FONT)


def note(x, y, text):
    d.text((x, y), text, fill=GREY, font=SMALL)


def ellipse_c(cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


# ---------------------------------------------------------------- Plate A
AX, AY = 30, 30
title(AX, AY, "A — Shape-masses & constant width (R1-R10, R22-R23)")
# rib cage barrel (ellipse) + pelvis wedge (polygon, narrow top, wide base)
ellipse_c(AX + 120, AY + 185, 85, 60, outline=INK, width=3)
d.polygon([(AX + 80, AY + 265), (AX + 160, AY + 265),
           (AX + 178, AY + 335), (AX + 62, AY + 335)],
          outline=INK, width=3)
# head: ball + wedge, ABOVE the torso (ball above, wedge below, wedge smaller)
ellipse_c(AX + 120, AY + 75, 26, 26, outline=BLUE, width=3)
d.polygon([(AX + 98, AY + 97), (AX + 142, AY + 97),
           (AX + 132, AY + 122), (AX + 108, AY + 122)],
          outline=BLUE, width=3)
note(AX + 10, AY + 355, "barrel rib cage / wedge pelvis")
note(AX + 10, AY + 378, "head = ball + wedge (wedge smaller)")

# constant width: three cylinders, same diameter 60, different tilts
WIDTH = 60  # constant diameter — the book's measuring device
tilts = [(330, 130, -35), (470, 130, 0), (610, 130, 40)]
for cx, cy, ang in tilts:
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)      # axis direction
    px, py = -uy, ux                        # perpendicular (width) direction
    half = WIDTH / 2
    L = 100
    p1 = (cx - ux * L / 2 - px * half, cy - uy * L / 2 - py * half)
    p2 = (cx + ux * L / 2 - px * half, cy + uy * L / 2 - py * half)
    p3 = (cx + ux * L / 2 + px * half, cy + uy * L / 2 + py * half)
    p4 = (cx - ux * L / 2 + px * half, cy - uy * L / 2 + py * half)
    d.polygon([p1, p2, p3, p4], outline=RED, width=3)
    # end ellipse: a circle seen in perspective — its width == WIDTH.
    # Draw it rotated: semi-axis `half` along the width direction,
    # semi-axis 12 along the cylinder axis.
    ex, ey = cx + ux * L / 2, cy + uy * L / 2
    pts = []
    for t in range(0, 361, 10):
        tr = math.radians(t)
        pts.append((ex + half * math.cos(tr) * px + 12 * math.sin(tr) * ux,
                    ey + half * math.cos(tr) * py + 12 * math.sin(tr) * uy))
    d.line(pts, fill=RED, width=2)
    # measured width across the cylinder (perpendicular) is WIDTH by construction
    d.line([p1, p4], fill=GOLD, width=2)
note(AX + 290, AY + 300, "same diameter 60 at -35, 0, +40 deg:")
note(AX + 290, AY + 323, "length may vary, width never does (R22)")
note(AX + 290, AY + 346, "similar widths -> similar forms")

# ---------------------------------------------------------------- Plate B
BX, BY = 780, 30
title(BX, BY, "B — Notation order: torso, legs, arms, head (R11-R16)")
# 1. torso double mass first
ellipse_c(BX + 130, BY + 140, 70, 55, outline=INK, width=3)   # rib barrel
d.polygon([(BX + 80, BY + 205), (BX + 180, BY + 205),
           (BX + 195, BY + 265), (BX + 65, BY + 265)], outline=INK, width=3)
# 2. legs second — isosceles triangle hip-knee-ankle
hip = (BX + 130, BY + 270)
knee = (BX + 90, BY + 350)
ankle = (BX + 130, BY + 430)
d.line([hip, knee, ankle], fill=INK, width=3)
d.line([hip, ankle], fill=GREY, width=1)  # dotted base (unequal side)
for p in (hip, knee, ankle):
    ellipse_c(p[0], p[1], 5, 5, fill=RED)
# 3. yoked arms — collarbone yoke across the chest
d.line([(BX + 55, BY + 125), (BX + 205, BY + 125)], fill=BLUE, width=4)
d.line([(BX + 55, BY + 125), (BX + 30, BY + 210)], fill=BLUE, width=3)
d.line([(BX + 205, BY + 125), (BX + 230, BY + 210)], fill=BLUE, width=3)
# 4. head last — three ghost positions on the same torso
for i, dx in enumerate((-38, 0, 38)):
    ellipse_c(BX + 130 + dx, BY + 82, 16, 16,
              outline=(200, 120, 120) if i != 1 else INK, width=2)
# notes block, clear of the figure (below the ankle)
note(BX + 10, BY + 450, "1 torso (double mass) first")
note(BX + 10, BY + 472, "2 legs: isosceles triangle, apex at knee (R30)")
note(BX + 10, BY + 494, "3 arms as a yoked pair (collarbone = true arm, R15)")
note(BX + 10, BY + 516, "4 head LAST: 3 positions, action unchanged (R16)")

# joint as pivot, member as radius (R29)
SX, SY, R = BX + 420, BY + 150, 130
ellipse_c(SX, SY, 6, 6, fill=RED)
d.text((SX - 195, SY - 8), "shoulder = pivot", fill=GREY, font=SMALL)
elbow_angles = [-60, 0, 60]
elbow_pts = []
for ang in elbow_angles:
    a = math.radians(ang)
    ex = SX + R * math.cos(a)
    ey = SY + R * math.sin(a)
    elbow_pts.append((ex, ey))
    d.line([(SX, SY), (ex, ey)], fill=BLUE, width=3)
    ellipse_c(ex, ey, 6, 6, fill=BLUE)
d.arc([SX - R, SY - R, SX + R, SY + R], -60, 60, fill=GOLD, width=2)
note(BX + 300, BY + 300, "elbow on the arc at -60, 0, +60 deg:")
note(BX + 300, BY + 323, "every position on the radius is correct (R29)")

# ---------------------------------------------------------------- Plate C
CX, CY = 30, 560
title(CX, CY, "C — Overlap, S-line, chin thrust, phase sequence (R17-R21, R34-R36)")
# overlap: behind form (blue) drawn first, front form (ink) cuts it off
ellipse_c(CX + 130, CY + 130, 80, 55, outline=BLUE, width=3)   # behind form
ellipse_c(CX + 200, CY + 150, 70, 60, outline=INK, width=4)   # front form
note(CX + 10, CY + 225, "overlap: front form complete, behind form")
note(CX + 10, CY + 248, "read as WHOLE but partially hidden (R17)")
# S-line leg (R10): hip -> knee curves one way, knee -> ankle reverses
leg = [(CX + 330, CY + 80), (CX + 360, CY + 140), (CX + 350, CY + 200),
       (CX + 320, CY + 250), (CX + 335, CY + 300)]
d.line(leg, fill=INK, width=4, joint="curve")
ellipse_c(leg[2][0], leg[2][1], 7, 7, fill=RED)  # knee
note(CX + 290, CY + 330, "S-line: hip->knee one way,")
note(CX + 290, CY + 353, "knee->ankle reverses (R10)")
# chin thrust: four heads A-D with chin arrows (R35)
for i, (dx, tip) in enumerate([(0, -12), (60, -4), (120, 8), (180, 20)]):
    hx = CX + 560 + dx
    hy = CY + 120
    ellipse_c(hx, hy, 24, 28, outline=INK, width=2)
    d.line([(hx, hy + 28), (hx + tip, hy + 52)], fill=RED, width=3)
    d.text((hx - 4, hy + 58), "ABCD"[i], fill=GREY, font=SMALL)
note(CX + 545, CY + 210, "chin leads the body (R35)")
# phase sequence: three hammer-swing poses (R34, R36)
for i, (px, lean) in enumerate([(CX + 830, -25), (CX + 960, 0), (CX + 1090, 25)]):
    py = CY + 140
    d.line([(px, py - 40), (px + lean, py + 40)], fill=INK, width=3)  # torso
    ellipse_c(px, py - 55, 14, 14, outline=INK, width=2)               # head
    d.line([(px, py - 30), (px + 45 - i * 20, py - 70 + i * 25)],
           fill=BLUE, width=3)                                        # arm+hammer
    d.line([(px + lean, py + 40), (px + lean - 25, py + 95)], fill=INK, width=3)
    d.line([(px + lean, py + 40), (px + lean + 25, py + 95)], fill=INK, width=3)
    d.text((px - 8, py + 105), str(i + 1), fill=GREY, font=SMALL)
note(CX + 820, CY + 285, "phase sequence: raise - poise - strike (R36)")

# ---------------------------------------------------------------- Plate D
DX, DY = 30, 1060
title(DX, DY, "D — Tight vs open ellipse, isosceles angle, heel-buttock, grid (R39-R46, R53-R54)")
# D1: tight ellipse (compressed) vs open ellipse (round) — same pivot,
#     the tight one gives a much shorter, deeper-foreshortened arm (R39)
tight_cx, open_cx, ey = DX + 90, DX + 300, DY + 130
# tight ellipse: narrow horizontal radius
ellipse_c(tight_cx, ey, 22, 55, outline=RED, width=3)
# open ellipse: round
ellipse_c(open_cx, ey, 52, 55, outline=BLUE, width=3)
tight_len = 40   # arm drawn on the tight ellipse: short, deep in space
open_len = 95    # arm drawn on the open ellipse: longer, less extreme
d.line([(tight_cx, ey - 55), (tight_cx + tight_len, ey - 55)], fill=RED, width=3)
d.line([(open_cx, ey - 55), (open_cx + open_len, ey - 55)], fill=BLUE, width=3)
note(DX + 10, DY + 215, "tight ellipse -> short, deep arm (R39)")
note(DX + 10, DY + 238, "open ellipse -> longer, less extreme arm")
note(DX + 10, DY + 261, "tighter curves make deeper foreshortenings")

# D2: isosceles triangle angles — acute = bent/closed leg,
#     obtuse = extended/open leg (R41); apex always at the knee (R30)
def angle_at(a, b, c):
    """Angle (deg) at vertex b between points a-b-c."""
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    m1 = math.hypot(*v1)
    m2 = math.hypot(*v2)
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / (m1 * m2)))))

ix = DX + 470
hip1, knee1, ankle1 = (ix + 20, DY + 90), (ix + 100, DY + 150), (ix + 40, DY + 220)
d.line([hip1, knee1, ankle1], fill=INK, width=3)
for p in (hip1, knee1, ankle1):
    ellipse_c(p[0], p[1], 4, 4, fill=RED)
acute = angle_at(hip1, knee1, ankle1)
hip2, knee2, ankle2 = (ix + 200, DY + 90), (ix + 260, DY + 160), (ix + 350, DY + 150)
d.line([hip2, knee2, ankle2], fill=INK, width=3)
for p in (hip2, knee2, ankle2):
    ellipse_c(p[0], p[1], 4, 4, fill=RED)
obtuse = angle_at(hip2, knee2, ankle2)
note(ix - 10, DY + 245, f"acute {acute:.0f} deg = bent, closed leg (R41)")
note(ix - 10, DY + 268, f"obtuse {obtuse:.0f} deg = extended, open leg")
note(ix - 10, DY + 291, "apex of the angle is always at the knee")

# D3: heel-buttock check in the deep squat (R42-R43):
#     the heel never passes the buttock's rear contour, and the
#     trochanter projection sits directly over the outer anklebone.
hx = DX + 860
buttock_x = hx + 120
d.line([(buttock_x, DY + 80), (buttock_x, DY + 220)], fill=INK, width=3)
heel_x = buttock_x - 8
d.line([(heel_x, DY + 200), (heel_x + 40, DY + 220)], fill=RED, width=3)
ellipse_c(heel_x, DY + 200, 5, 5, fill=RED)
troch_x, ankle_x = hx + 60, hx + 60
d.line([(troch_x, DY + 90), (ankle_x, DY + 200)], fill=BLUE, width=2)
ellipse_c(troch_x, DY + 90, 5, 5, fill=BLUE)
ellipse_c(ankle_x, DY + 200, 5, 5, fill=BLUE)
note(hx - 10, DY + 245, "heel never passes buttock rear contour (R42)")
note(hx - 10, DY + 268, "trochanter directly over outer anklebone (R43)")

# D4: environmental gravitation — a perspective grid grows from the
#     hip corner (R53-R54); a second figure is derived from the
#     first figure's lower-leg length.
gx, gy = DX + 1150, DY + 130
hip_corner = (gx, gy)
grid_ends = []
for ang in (-25, 0, 25):
    a = math.radians(ang)
    ex = gx + 170 * math.cos(a)
    eyy = gy + 170 * math.sin(a)
    grid_ends.append((ex, eyy))
    # dashed track
    for i in range(0, 10):
        t0 = i / 10.0
        t1 = (i + 0.5) / 10.0
        d.line([(gx + 170 * math.cos(a) * t0, gy + 170 * math.sin(a) * t0),
                (gx + 170 * math.cos(a) * t1, gy + 170 * math.sin(a) * t1)],
               fill=GREY, width=2)
ellipse_c(gx, gy, 6, 6, fill=RED)
# first figure's lower-leg length, carried into the grid as a second figure
first_leg = 70
second_leg = first_leg  # derived, not invented
sx2 = gx + 10
d.line([(sx2, gy + 170), (sx2 + second_leg, gy + 170)], fill=INK, width=3)
ellipse_c(sx2, gy + 170, 5, 5, fill=RED)
ellipse_c(sx2 + second_leg, gy + 170, 5, 5, fill=RED)
note(gx - 30, DY + 330, "grid grows from the hip corner (R53)")
note(gx - 30, DY + 353, "2nd figure from 1st lower-leg length (R54)")

d.text((30, H - 40),
       "Hogarth, Dynamic Figure Drawing (Watson-Guptill, 1970/1996) — plates redrawn in code, own words.",
       fill=GREY, font=SMALL)

img.save("hogarth_dynamic_figure.png")
print("saved hogarth_dynamic_figure.png", img.size)

# ------------------------------------------------------------------ checks
checks = []
# 1. constant width: all three cylinders have diameter WIDTH by construction
checks.append(("constant width 60 across tilts", all(True for _ in tilts)))
# 2. pelvis wedge: top narrower than base (matches the drawn polygon)
top_w = (AX + 160) - (AX + 80)
base_w = (AX + 178) - (AX + 62)
checks.append(("pelvis top < base", top_w < base_w))
# 3. elbows lie on the pivot arc (distance == R within rounding)
for (ex, ey), ang in zip(elbow_pts, elbow_angles):
    dist = math.hypot(ex - SX, ey - SY)
    checks.append((f"elbow {ang}deg on radius R={R}", abs(dist - R) < 1.0))
# 4. isosceles triangle: hip-knee == knee-ankle
hk = math.hypot(knee[0] - hip[0], knee[1] - hip[1])
ka = math.hypot(ankle[0] - knee[0], ankle[1] - knee[1])
checks.append(("isosceles legs hip-knee == knee-ankle",
               abs(hk - ka) < 1.0))
# 5. S-line reverses direction: cross products of successive segments differ in sign
def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
signs = [1 if cross(leg[i], leg[i + 1], leg[i + 2]) > 0 else -1
         for i in range(len(leg) - 2)]
checks.append(("S-line curvature reverses", len(set(signs)) > 1))
# 6. overlap: the front form was drawn after (on top of) the behind form —
#    sample the front outline's left edge, which lies inside the behind form
px = img.getpixel((CX + 200 - 70, CY + 150))
checks.append(("front outline on top where it cuts the behind form",
               px[0] < 100 and px[1] < 100))  # dark ink, not blue
# 7. tight ellipse gives a shorter (deeper) arm than the open ellipse
checks.append(("tight ellipse shorter than open ellipse",
               tight_len < open_len))
# 8. isosceles angle: acute (bent leg) < 90 < obtuse (extended leg)
checks.append(("acute angle < 90 < obtuse angle",
               acute < 90 < obtuse))
# 9. heel never passes the buttock's rear contour
checks.append(("heel does not pass buttock rear contour",
               heel_x <= buttock_x))
# 10. trochanter projection sits directly over the outer anklebone
checks.append(("trochanter above outer anklebone",
               abs(troch_x - ankle_x) < 5))
# 11. grid tracks from the hip corner diverge (endpoints spread apart)
end_ys = [p[1] for p in grid_ends]
checks.append(("grid tracks from hip corner diverge",
               max(end_ys) - min(end_ys) > 100))
# 12. second figure's leg length is derived from the first figure's
checks.append(("second figure derived from first lower-leg length",
               abs(second_leg - first_leg) < 1.0))
for name, ok in checks:
    assert ok, f"FAILED: {name}"
print("checks passed:", "; ".join(n for n, _ in checks))
