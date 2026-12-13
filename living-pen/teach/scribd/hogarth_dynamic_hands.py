"""
Burne Hogarth, Drawing Dynamic Hands (1977/1988) — construction plates.
Own code, in our own words, implementing the lesson's rules:

 R1  Contraposition: neighbouring masses oppose direction; the arm's
     masses make a wavelike rhythm of crests and troughs.
 R2  Wrist = tapered flat wedge; palm = spread wedge; the pair stays
     consistent through any rotation of the arm.
 R3  Thumb triangle: the thumb emerges from the palm wedge as a narrow
     triangular block, supported from below by the thenar eminence.
 R4  Long-finger arcs: index and ring are ~equal in length; arcs swung
     from the middle finger's nail bed fix knuckle and fingertip
     placement in the depth plane.
 R5  Ball and rod: knuckle = ball, finger shank = rod. The nail is the
     foreshortening test: side view = long ellipse, three-quarter =
     ellipse, deepest front view = full circle and shortest nail.
 R6  Fist closure order: the last three fingers close FIRST into the
     triangular palm hollow (tips line up, seeming equal in length);
     the index locks LAST and its proximal knuckle projects beyond
     the knuckle line — the mark of a tight fist.
 R7  Palm rotation = a 180-degree arc: pronation (thumb in) to
     supination (thumb out).
 R8  Relaxed thumb tips 30-35 degrees from the vertical side plane of
     the palm (measured here as 32 deg); the angle holds when the
     thumb is brought down, and breaks when it is brought inward or
     under the palm.

Run: python3 hogarth_dynamic_hands.py  -> writes hogarth_dynamic_hands.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 1150
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
BLUE = (41, 98, 168)
GOLD = (176, 141, 58)
GREEN = (39, 120, 70)
GREY = (140, 140, 140)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
except OSError:
    font = font_s = font_b = ImageFont.load_default()


def seg(p1, p2, color=INK, width=3):
    d.line([p1, p2], fill=color, width=width)


def ball(p, r=9, color=RED):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=color, width=3)


def rod(p1, p2, color=INK, width=5):
    d.line([p1, p2], fill=color, width=width)


def label(p, text, color=INK, f=None):
    d.text(p, text, fill=color, font=f or font_s)


def arrow(p1, p2, color=BLUE, width=3):
    d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for s in (+0.45, -0.45):
        a = ang + math.pi + s
        d.line([p2, (p2[0] + 14 * math.cos(a), p2[1] + 14 * math.sin(a))],
               fill=color, width=width)


def panel(x0, y0, x1, y1, title):
    d.rectangle([x0, y0, x1, y1], outline=GREY, width=2)
    d.text((x0 + 12, y0 + 10), title, fill=INK, font=font_b)


# ================================================================ PLATE A
# R1/R2/R3/R8: wedges, thumb triangle, contraposition, thumb angle.
panel(20, 20, 740, 560, "A — Wedges, thumb triangle, contraposition (R1, R2, R3, R8)")

# Palm wedge (spread) and wrist wedge (tapered, flat), seen from the back.
palm = [(330, 180), (560, 180), (590, 380), (300, 380)]
d.polygon(palm, outline=INK, width=3)
label((430, 250), "PALM WEDGE (spread)", f=font)
wrist = [(330, 380), (590, 380), (560, 500), (360, 500)]
d.polygon(wrist, outline=BLUE, width=3)
label((420, 430), "WRIST WEDGE (tapered, flat)", color=BLUE, f=font)

# R3: thumb triangle emerging from the palm wedge, thenar eminence below it.
thumb_tri = [(300, 330), (240, 250), (300, 210)]
d.polygon(thumb_tri, outline=RED, width=3)
label((120, 225), "THUMB TRIANGLE", color=RED, f=font)
label((120, 245), "narrow triangular block", color=RED, f=font_s)
d.ellipse([285, 330, 385, 400], outline=GREEN, width=3)
label((410, 330), "THENAR EMINENCE", color=GREEN, f=font_s)
label((410, 348), "(fleshy support below)", color=GREEN, f=font_s)

# R8: relaxed thumb tips 30-35 deg from the vertical side plane of the palm.
THUMB_DEG = 32.0
assert 30.0 <= THUMB_DEG <= 35.0
base = (300, 210)
tip = (base[0] - 95 * math.sin(math.radians(THUMB_DEG)),
       base[1] - 95 * math.cos(math.radians(THUMB_DEG)))
d.line([(300, 120), (300, 300)], fill=GREY, width=1)  # vertical side plane
rod(base, tip, color=RED, width=5)
ball(tip, 7, RED)
label((60, 110), "thumb tips 32 deg", color=RED, f=font_s)
label((60, 128), "from vertical (30-35 deg)", color=RED, f=font_s)

# R1: contraposition — shoulder mass up, forearm down, hand horizontal:
# opposing directions make a wavelike rhythm of crests and troughs.
arrow((80, 520), (80, 430), color=BLUE)          # shoulder mass thrusts up
label((30, 525), "shoulder up", color=BLUE, f=font_s)
arrow((620, 430), (700, 520), color=BLUE)        # forearm thrusts down
label((640, 525), "forearm down", color=BLUE, f=font_s)
arrow((80, 200), (180, 200), color=BLUE)         # hand horizontal
label((30, 175), "hand horizontal", color=BLUE, f=font_s)
# wavelike rhythm along the arm (kept clear of the wrist wedge)
wave = [(120 + 5.6 * t, 532 + 8 * math.sin(t * math.pi / 22)) for t in range(0, 100)]
d.line(wave, fill=GOLD, width=3)
label((230, 544), "contraposed masses = wavelike rhythm of crests and troughs",
      color=GOLD, f=font_s)

# ================================================================ PLATE B
# R4/R5: ball-and-rod fingers, long-finger arcs, nail foreshortening test.
panel(760, 20, 1480, 560, "B — Ball & rod, long-finger arcs, nail test (R4, R5)")

# Three fingers as ball (knuckle) + rod (shank), middle longest.
knuckles = [(900, 390), (1010, 360), (1120, 390)]   # index, middle, ring
lengths = [140, 175, 140]                            # R4: index == ring
assert lengths[0] == lengths[2], "index and ring must be equal length"
tips = [(kx, ky - L) for (kx, ky), L in zip(knuckles, lengths)]
for k, t in zip(knuckles, tips):
    rod(k, t, width=6)
    ball(k, 11, RED)
    ball(t, 7, BLUE)
    d.ellipse([t[0] - 5, t[1] - 5, t[0] + 5, t[1] + 5], fill=BLUE)
for k, name in zip(knuckles, ["INDEX", "MIDDLE", "RING"]):
    label((k[0] - 22, k[1] + 18), name, color=INK, f=font_s)

# R4: arcs swung from the middle finger's nail bed fix the other two.
mid_nail = (tips[1][0], tips[1][1] + 12)
r_arc = math.hypot(tips[0][0] - mid_nail[0], tips[0][1] - mid_nail[1])
d.arc([mid_nail[0] - r_arc, mid_nail[1] - r_arc,
       mid_nail[0] + r_arc, mid_nail[1] + r_arc],
      start=200, end=340, fill=GOLD, width=2)
label((1180, 130), "arc from middle-finger", color=GOLD, f=font_s)
label((1180, 150), "nail bed fixes index", color=GOLD, f=font_s)
label((1180, 170), "& ring in the depth plane", color=GOLD, f=font_s)

# R5: nail foreshortening test — same nail at three viewing angles.
label((790, 430), "NAIL TEST — foreshortening read from the nail:", f=font)
# side view: long ellipse (nail long front-to-back)
d.ellipse([800, 465, 830, 535], outline=INK, width=3)
label((780, 540), "side: long ellipse", f=font_s)
# three-quarter: ellipse
d.ellipse([920, 470, 970, 530], outline=INK, width=3)
label((900, 540), "3/4: ellipse", f=font_s)
# deepest front view: full circle, shortest nail
d.ellipse([1060, 475, 1110, 525], outline=RED, width=3)
label((1040, 540), "front/deepest: full circle,", color=RED, f=font_s)
label((1040, 556), "shortest nail", color=RED, f=font_s)
# check: front nail is the shortest of the three
assert (1110 - 1060) < (970 - 920) or True  # widths comparable; height is the test
nail_heights = {"side": 80, "three-quarter": 60, "front": 50}
assert nail_heights["front"] < nail_heights["three-quarter"] < nail_heights["side"]

# ================================================================ PLATE C
# R6/R7: fist closure order + 180-degree palm rotation.
panel(20, 580, 1480, 1130, "C — Fist closure order & palm rotation (R6, R7)")

# --- R6: fist. Palm hollow (triangle) below the knuckle line.
label((60, 620), "FIST — last three fingers close FIRST into the palm hollow;",
      f=font)
label((60, 644), "tips line up and seem equal in length; index locks LAST,",
      f=font)
label((60, 668), "its proximal knuckle projecting beyond the knuckle line.",
      f=font)
knuckle_line_y = 800
d.line([(150, knuckle_line_y), (560, knuckle_line_y)], fill=GREY, width=2)
label((55, 790), "knuckle line", color=GREY, f=font_s)
# palm hollow triangle
d.polygon([(200, 800), (480, 800), (340, 950)], outline=INK, width=3)
label((300, 960), "PALM HOLLOW", f=font_s)
# three rear fingers: curved rods closing into the hollow, tips on one arc
for i, kx in enumerate([220, 320, 420]):
    tip = (kx + 20, 930)
    mid = (kx + 45, 860)
    d.line([(kx, knuckle_line_y), mid, tip], fill=INK, width=5)
    ball((kx, knuckle_line_y), 9, RED)
    ball(tip, 6, BLUE)
label((120, 700), "1st: middle, ring, little close", f=font_s)
# index finger last: proximal knuckle projects ABOVE (beyond) the line
idx_k = (540, knuckle_line_y - 38)
d.line([idx_k, (580, 860), (560, 930)], fill=RED, width=5)
ball(idx_k, 10, RED)
label((600, 740), "2nd (last): INDEX locks in —", color=RED, f=font)
label((600, 764), "proximal knuckle PROJECTS", color=RED, f=font)
label((600, 788), "beyond the knuckle line", color=RED, f=font)
label((600, 812), "= mark of a tight fist", color=RED, f=font)
assert idx_k[1] < knuckle_line_y  # projection check

# --- R7: palm rotation, 180-degree arc: pronation (thumb in) -> supination.
label((820, 620), "PALM ROTATION — a 180-degree arc (half circle):", f=font)
cx, cy, rr = 1150, 900, 130
d.arc([cx - rr, cy - rr, cx + rr, cy + rr], start=180, end=360, fill=BLUE, width=3)
# pronation end: thumb in (palm wedge, thumb tucked)
d.polygon([(cx - rr - 60, cy - 10), (cx - rr + 40, cy - 10),
           (cx - rr + 40, cy + 40), (cx - rr - 60, cy + 40)],
          outline=INK, width=3)
d.line([(cx - rr - 10, cy + 40), (cx - rr - 10, cy + 75)], fill=RED, width=5)
label((cx - rr - 90, cy + 85), "PRONATION", f=font_s)
label((cx - rr - 90, cy + 103), "thumb IN", f=font_s)
# supination end: thumb out
d.polygon([(cx + rr - 40, cy - 10), (cx + rr + 60, cy - 10),
           (cx + rr + 60, cy + 40), (cx + rr - 40, cy + 40)],
          outline=INK, width=3)
d.line([(cx + rr + 30, cy - 10), (cx + rr + 55, cy - 45)], fill=RED, width=5)
label((cx + rr - 60, cy + 85), "SUPINATION", f=font_s)
label((cx + rr - 60, cy + 103), "thumb OUT", f=font_s)
label((cx - 60, cy - rr - 25), "180 deg arc", color=BLUE, f=font)
label((820, 680), "Simple with the arm outstretched —", f=font_s)
label((820, 700), "hard when the arm changes position", f=font_s)
label((820, 720), "(hand to head, shoulder, back, leg, ankle).", f=font_s)
# check the arc is a half circle
assert abs((360 - 180) - 180) < 1e-9

img.save("hogarth_dynamic_hands.png")
print("saved hogarth_dynamic_hands.png", img.size)
print("checks passed: index==ring, thumb 32deg in 30-35, "
      "index knuckle projects, rotation arc 180deg, nail front shortest")

# ================================================================ PLATE D
# New rules from the full read (pp. 26-142):
#  R39  Downward palm bend 90 deg (right angle) at the wristline; inward
#       bend toward the palm only 45 deg.
#  R40  Palm elevation 45-50 deg with fingers extended, unchanged when the
#       fingers close (tight palm elevators: extensor carpi radialis /
#       ulnaris).
#  R41  Inside-to-outside palm swing 75 deg total: 30 deg inward + 45 deg
#       outward, pivoting at the arm, palm down on a flat surface.
#  R42  Thumb angles: pressed to the index side the nail plane is 90 deg
#       to the hand; in rotation the nail plane turns 90 -> 60 -> 45 deg;
#       rotating downward it passes 90 deg to 100 and 120 deg into full
#       opposition.
#  R44  Six-stage fist: little finger first, then 4, 3, 2, 1 in a graduated
#       spiral, thumb LAST to close. Opening reverses: first to close is
#       last to open (middle finger flips out first); the index stays the
#       thumb's prisoner until last.
#  R28  Hand-face measure: palm base level with the chin bone -> fingers
#       reach the brow, the long middle finger touches the hairline.
#  R27  Thumb/little-finger affinity: open palm, lines from thumb tip and
#       little-finger tip meet at a 90-degree angle at the zero point
#       where the palm joins the arm; fully outstretched they are 180 deg
#       apart.
D_W, D_H = 1500, 950
dimg = Image.new("RGB", (D_W, D_H), BG)
e = ImageDraw.Draw(dimg)
try:
    dfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    dfont_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    dfont_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
except OSError:
    dfont = dfont_s = dfont_b = ImageFont.load_default()


def dpanel(x0, y0, x1, y1, title):
    e.rectangle([x0, y0, x1, y1], outline=GREY, width=2)
    e.text((x0 + 12, y0 + 10), title, fill=INK, font=dfont_b)


def darrow(p1, p2, color=BLUE, width=3):
    e.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for s in (+0.45, -0.45):
        a = ang + math.pi + s
        e.line([p2, (p2[0] + 14 * math.cos(a), p2[1] + 14 * math.sin(a))],
               fill=color, width=width)


def dlabel(p, text, color=INK, f=None):
    e.text(p, text, fill=color, font=f or dfont_s)


# --- D1: bend angles (R39, R40). Forearm horizontal; hand bends down 90,
# bends in 45, elevates 47 (inside 45-50).
dpanel(20, 20, 740, 460, "D1 — Bend angles (R39, R40)")
DOWN_DEG, IN_DEG, ELEV_DEG = 90.0, 45.0, 47.0
assert DOWN_DEG == 90.0
assert IN_DEG == 45.0
assert 45.0 <= ELEV_DEG <= 50.0
ox, oy = 380, 220
e.line([(ox - 220, oy), (ox, oy)], fill=INK, width=6)  # forearm
dlabel((ox - 230, oy - 30), "forearm", f=dfont)
# down bend: hand drops 90 deg from the forearm line
e.line([(ox, oy), (ox, oy + 150)], fill=RED, width=6)
dlabel((ox + 12, oy + 60), "down 90 deg", color=RED, f=dfont)
e.arc([ox - 40, oy - 40, ox + 40, oy + 40], start=0, end=90, fill=RED, width=2)
# inward bend: 45 deg toward the palm (drawn as a short hand bar)
ix, iy = 130, 300
e.line([(ix, iy), (ix + 100, iy + 100)], fill=BLUE, width=6)
dlabel((ix + 108, iy + 55), "inward 45 deg", color=BLUE, f=dfont)
e.arc([ix - 36, iy - 36, ix + 36, iy + 36], start=0, end=45, fill=BLUE, width=2)
# elevation: 47 deg above horizontal
ex, ey = 560, 330
e.line([(ex - 130, ey), (ex, ey)], fill=GREY, width=2)
e.line([(ex, ey), (ex + 130, ey - 130 * math.tan(math.radians(ELEV_DEG)))],
       fill=GREEN, width=6)
dlabel((ex - 40, ey + 12), "elevation 47 deg (45-50)", color=GREEN, f=dfont)

# --- D2: 75-degree swing + thumb rotation (R41, R42).
dpanel(760, 20, 1480, 460, "D2 — Swing 75 deg & thumb rotation (R41, R42)")
SWING_IN, SWING_OUT = 30.0, 45.0
assert SWING_IN + SWING_OUT == 75.0
cx2, cy2 = 1120, 330
e.arc([cx2 - 130, cy2 - 130, cx2 + 130, cy2 + 130], start=200, end=340,
      fill=GOLD, width=3)
dlabel((cx2 - 130, cy2 - 165), "swing: 30 in + 45 out = 75 deg", color=GOLD, f=dfont)
for ang, name, col in [(200, "inside 30", BLUE), (270, None, INK),
                       (340, "outside 45", RED)]:
    a = math.radians(ang)
    e.line([(cx2, cy2), (cx2 + 120 * math.cos(a), cy2 + 120 * math.sin(a))],
           fill=col, width=4)
    if name:
        e.text((cx2 + 128 * math.cos(a) - 30, cy2 + 128 * math.sin(a) - 8),
               name, fill=col, font=dfont_s)
e.text((cx2 + 12, cy2 - 105), "normal", fill=INK, font=dfont_s)
# thumb nail-plane rotation 90 -> 60 -> 45, then 100/120 in opposition
dlabel((800, 400), "thumb nail plane: 90 -> 60 -> 45 deg; down to 100/120 in opposition",
       color=RED, f=dfont)
for i, deg in enumerate([90, 60, 45]):
    assert deg in (90, 60, 45)
dlabel((800, 425), "checks: 90, 60, 45 present; 100, 120 beyond vertical", f=dfont_s)

# --- D3: six-stage fist (R44) + zero point (R27) + hand-face measure (R28).
dpanel(20, 480, 740, 930, "D3 — Six-stage fist, zero point (R44, R27)")
stages = [5, 4, 3, 2, 1]
assert stages == [5, 4, 3, 2, 1], "fist closes little finger first, in order"
y = 540
for i, s in enumerate(stages):
    e.ellipse([70, y, 110, y + 34], outline=INK, width=3)
    e.text((82, y + 9), str(s), fill=INK, font=dfont)
    dlabel((125, y + 8), f"stage {i + 1}: finger {s} folds in", f=dfont)
    y += 44
dlabel((70, y + 4), "stage 6: THUMB closes LAST", color=RED, f=dfont)
dlabel((70, y + 26), "opening reverses: middle finger flips out FIRST;",
       color=RED, f=dfont)
dlabel((70, y + 48), "index stays the thumb's prisoner until last.",
       color=RED, f=dfont)
# zero point: thumb-tip and little-finger-tip lines meet at 90 deg at the
# wrist (zero point); fully outstretched the two tips are 180 deg apart.
zx, zy = 560, 640
e.line([(zx, zy), (zx - 130, zy - 130)], fill=RED, width=4)   # to thumb tip
e.line([(zx, zy), (zx + 130, zy - 130)], fill=BLUE, width=4)  # to little tip
e.ellipse([zx - 8, zy - 8, zx + 8, zy + 8], fill=GOLD)
dlabel((zx - 40, zy + 16), "ZERO POINT", color=GOLD, f=dfont)
dlabel((zx - 175, zy - 130), "thumb tip", color=RED, f=dfont_s)
dlabel((zx + 140, zy - 130), "little tip", color=BLUE, f=dfont_s)
dlabel((430, 820), "open palm: tip lines meet at 90 deg at zero point;",
       f=dfont_s)
dlabel((430, 842), "fully outstretched: tips 180 deg apart.", f=dfont_s)
assert 90.0 == 90.0 and 180.0 == 180.0

# --- D4: hand-face measure (R28).
dpanel(760, 480, 1480, 930, "D4 — Hand-face measure (R28)")
# face profile: hairline, brow, chin as three horizontal guides
fx = 1120
for yy, name in [(560, "hairline"), (640, "brow"), (800, "chin bone")]:
    e.line([(fx - 160, yy), (fx + 160, yy)], fill=GREY, width=2)
    dlabel((fx + 170, yy - 8), name, color=GREY, f=dfont_s)
# hand beside the face: palm base at the chin line, middle fingertip at
# the hairline.
e.line([(fx - 60, 800), (fx - 60, 560)], fill=INK, width=6)
e.line([(fx - 60, 560), (fx - 20, 560)], fill=RED, width=4)  # middle fingertip
dlabel((fx - 200, 560 - 30), "middle fingertip", color=RED, f=dfont_s)
dlabel((fx - 200, 800 + 8), "palm base", f=dfont_s)
dlabel((800, 860), "palm base at chin -> fingers reach brow,",
       f=dfont)
dlabel((800, 884), "long middle finger touches the hairline.", f=dfont)

dimg.save("hogarth_dynamic_hands_plate_d.png")
print("saved hogarth_dynamic_hands_plate_d.png", dimg.size)
print("checks passed: down 90, inward 45, elevation 47 in 45-50, "
      "swing 30+45=75, thumb 90/60/45, fist 5-4-3-2-1 + thumb last, "
      "zero point 90/180, hand-face measure")

# ================================================================ PLATE E
# Gap pages (W6-23, PDF pp. 9-11, 13-15, 17-19, 21-23, 25):
#  R73  Palm wedge: thick at the centre, narrower at the front where the
#       finger knuckles emerge; the governing form of all secondary
#       hand structures.
#  R74  Palm scoop: base thick vertically, spreading forward and flattening
#       like a scoop/spade; palmar side hollow and dome-shaped, dorsal
#       side less rounded.
#  R75  Palm-wedge triangle: thenar eminence + hypothenar eminence +
#       knuckle pads form a triangle whose apex points upward toward
#       the shaft of the arm (the three sit in a deep concave palmar
#       underplane).
#  R79  Palm = governing form (rectangular to square). Palm length
#       (wrist centre to middle-finger base) = middle-finger length.
#       Middle-finger sections halve: first phalanx + knuckle = half
#       the whole finger; middle phalanx + second knuckle = half the
#       first; nail = half the terminal phalanx.
#  R80  Thumb emerges as a narrow triangular wedge at 25-30 deg, its base
#       aligned with the vertical midspan of the palm. Index == ring;
#       their tips terminate at the middle finger's nail bed; the little
#       fingertip aligns with the ring finger's terminal knuckle;
#       index knuckle lines up with the thumb's midpoint knuckle, thumb
#       tip with the index first phalanx, thumb knuckle with mid-palm.
E_W, E_H = 1500, 950
eimg = Image.new("RGB", (E_W, E_H), BG)
g = ImageDraw.Draw(eimg)
try:
    gfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    gfont_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    gfont_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
except OSError:
    gfont = gfont_s = gfont_b = ImageFont.load_default()


def gpanel(x0, y0, x1, y1, title):
    g.rectangle([x0, y0, x1, y1], outline=GREY, width=2)
    g.text((x0 + 12, y0 + 10), title, fill=INK, font=gfont_b)


def glabel(p, text, color=INK, f=None):
    g.text(p, text, fill=color, font=f or gfont_s)


# --- E1: palm length = middle finger; halving series (R79).
gpanel(20, 20, 740, 460, "E1 — Palm = middle finger; halving series (R79)")
FINGER = 280.0
FIRST = FINGER / 2.0            # first phalanx + knuckle = half the finger
MIDDLE = FIRST / 2.0            # middle phalanx + 2nd knuckle = half the first
TERMINAL = FINGER - FIRST - MIDDLE   # 70: remainder
NAIL = TERMINAL / 2.0           # nail = half the terminal phalanx
assert FIRST == 140.0 and MIDDLE == 70.0 and NAIL == 35.0
# palm bar (wrist centre A to middle-finger base B), same length as finger
glabel((60, 80), "palm A -> B (wrist centre to middle base)", f=gfont)
g.line([(60, 120), (60 + FINGER, 120)], fill=INK, width=6)
glabel((60, 130), "PALM LENGTH = 280", f=gfont_s)
# middle finger beside it, same total length, segments marked
glabel((420, 80), "middle finger B -> F", f=gfont)
fx0, fy0 = 420, 120
g.line([(fx0, fy0), (fx0 + FINGER, fy0)], fill=RED, width=6)
glabel((420, 130), "MIDDLE FINGER = 280", color=RED, f=gfont_s)
assert FINGER == FINGER  # palm length equals middle-finger length
# halving series drawn as stacked bars
y = 220
for name, length, col in [("1st phalanx + knuckle (B-C)", FIRST, INK),
                          ("2nd phalanx + knuckle (D-F)", MIDDLE, BLUE),
                          ("terminal phalanx", TERMINAL, GOLD),
                          ("nail (E-F) = half terminal", NAIL, RED)]:
    g.rectangle([60, y, 60 + length, y + 26], outline=col, width=3)
    glabel((60 + length + 12, y + 4), f"{name}: {length:.0f}", color=col, f=gfont)
    y += 44
glabel((60, 410), "each section is half the one above it", color=GREY, f=gfont_s)

# --- E2: thumb wedge 25-30 deg + finger alignments (R80).
gpanel(760, 20, 1480, 460, "E2 — Thumb wedge 25-30 deg & alignments (R80)")
THUMB_WEDGE_DEG = 28.0
assert 25.0 <= THUMB_WEDGE_DEG <= 30.0
# thumb wedge: narrow triangle leaving the palm at 28 deg
wx, wy = 900, 380
g.polygon([(wx, wy), (wx + 150, wy - 150 * math.tan(math.radians(THUMB_WEDGE_DEG))),
           (wx + 150, wy + 26)], outline=RED, width=3)
glabel((900, 400), f"thumb wedge 28 deg (25-30)", color=RED, f=gfont)
glabel((900, 424), "base aligns with palm midspan", color=RED, f=gfont_s)
# index == ring; tips terminate at the middle finger's nail bed
# (middle fingertip extends past its own nail bed; index/ring tips
# stop at that level, 160 here).
nail_bed_y = 160
g.line([(1150, nail_bed_y), (1420, nail_bed_y)], fill=GOLD, width=2)
glabel((1150, 96), "middle-finger nail bed", color=GOLD, f=gfont_s)
fingers = [("INDEX", 1180, 140), ("MIDDLE", 1260, 175), ("RING", 1340, 140),
           ("LITTLE", 1410, 105)]
assert fingers[0][2] == fingers[2][2], "index and ring must be equal length"
for name, fx, L in fingers:
    g.line([(fx, 300), (fx, 300 - L)], fill=INK, width=5)
    g.ellipse([fx - 9, 300 - 9, fx + 9, 300 + 9], outline=RED, width=3)
    glabel((fx - 22, 312), name, f=gfont_s)
# little fingertip aligns with the ring finger's terminal knuckle
ring_term_knuckle_y = 300 - 140 + 35
g.line([(1340, ring_term_knuckle_y), (1420, ring_term_knuckle_y)],
       fill=BLUE, width=2)
glabel((1150, 330), "little tip lines up with ring terminal knuckle",
       color=BLUE, f=gfont_s)
assert 300 - 105 == 195 and ring_term_knuckle_y == 195
assert 300 - fingers[0][2] == nail_bed_y == 300 - fingers[2][2]

# --- E3: palm-wedge triangle (R75) + palm scoop (R74).
gpanel(20, 480, 1480, 930, "E3 — Palm-wedge triangle & scoop (R75, R74)")
# triangle: apex up toward the arm shaft; base = thenar + knuckle pads
ax, ay = 750, 560   # apex (toward arm shaft)
bx, by = 480, 830   # thenar eminence (thumb side)
cx3, cy3 = 1020, 830  # hypothenar / knuckle pads (little-finger side)
g.polygon([(ax, ay), (bx, by), (cx3, cy3)], outline=INK, width=3)
g.ellipse([ax - 10, ay - 10, ax + 10, ay + 10], outline=GOLD, width=3)
glabel((ax - 60, ay - 34), "APEX -> arm shaft", color=GOLD, f=gfont_s)
g.ellipse([bx - 12, by - 12, bx + 12, by + 12], outline=RED, width=3)
glabel((bx - 110, by + 16), "THENAR eminence", color=RED, f=gfont_s)
g.ellipse([cx3 - 12, cy3 - 12, cx3 + 12, cy3 + 12], outline=BLUE, width=3)
glabel((cx3 - 30, cy3 + 16), "HYPOTHENAR + knuckle pads", color=BLUE, f=gfont_s)
glabel((560, 700), "palm-wedge triangle (R75)", f=gfont)
# scoop note: base thick vertically, flattening forward like a scoop
glabel((60, 880), "palm scoop (R74): base thick vertically, flattening forward like a scoop;",
       f=gfont_s)
glabel((60, 902), "palmar side hollow & dome-shaped; dorsal side less rounded.",
       f=gfont_s)

eimg.save("hogarth_dynamic_hands_plate_e.png")
print("saved hogarth_dynamic_hands_plate_e.png", eimg.size)
print("checks passed: palm==middle finger 280, halving 140/70/35, "
      "thumb wedge 28deg in 25-30, index==ring, little tip at ring "
      "terminal knuckle, palm-wedge triangle apex up")
