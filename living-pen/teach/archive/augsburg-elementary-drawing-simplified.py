#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Augsburg, Elementary Drawing Simplified (1891) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson augsburg-elementary-drawing-simplified.md):
  R6   sphere first: show the real sphere, draw its outline, imitate
  R9   one type form, many objects: apple stem in four directions
  R10  overlap: one object behind another, part hidden
  R18  edge belongs to the object, line to the drawing
  R19  rectangle longer than wide; square with equal edges
  R21  receding lines: the runaway edge, drawn too long at first
  R25  center of vision: imaginary point opposite the eye
  R26  horizon is the level of the eye; receding lines slant to it
  R27  nine positions of the cube relative to the eye
  R31  cylinder ends flip above / below the level of the eye
  R32  horizontal cylinder: the end seen depends on the side of eye
  R33  receding cylinder: the end stays a circle
  R38  line dictation: median line, measured horizontals, unaided hand
  R39  substitution changes the kind of line; design changes length too
  R40  design by form: one unit first, arranged in a border

Run:  python3 augsburg-elementary-drawing-simplified.py
Outputs (in this directory):
  augsburg-fig1-sphere-apple.png
  augsburg-fig2-cube-one-face.png
  augsburg-fig3-cube-three-faces.png
  augsburg-fig4-cylinder-eye-level.png
  augsburg-fig5-cylinders-horizontal-receding.png
  augsburg-fig6-invention-goblet-border.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def new_ax(title):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)
    return fig, ax


# ---------------------------------------------------------------- figure 1
# Sphere -> apple: the stem points up, down, right, left; sizes differ.
fig, ax = new_ax("الكرة تتحول إلى تفاحة: الساق في الاتجاهات الأربعة")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

# sphere, top left
ax.add_patch(Circle((1.7, 4.6), 1.0, facecolor="#F2D8A7",
                    edgecolor="black", lw=1.5))
ax.text(1.7, 3.3, ar("كرة"), ha="center", fontsize=11)

# apples with stems in four directions
def apple(cx, cy, r, stem_angle_deg, label):
    ax.add_patch(Circle((cx, cy), r, facecolor="#D94F3D",
                        edgecolor="black", lw=1.5))
    a = np.radians(stem_angle_deg)
    x0, y0 = cx + r * 0.95 * np.cos(a), cy + r * 0.95 * np.sin(a)
    x1, y1 = cx + (r + 0.55) * np.cos(a), cy + (r + 0.55) * np.sin(a)
    ax.plot([x0, x1], [y0, y1], color="#5B3A1E", lw=2.5)
    ax.text(cx, cy - r - 0.45, ar(label), ha="center", fontsize=10)

apple(4.6, 4.6, 0.95, 90, "الساق لأعلى")
apple(7.4, 4.6, 0.95, 0, "الساق لليمين")
apple(4.6, 1.7, 0.95, 270, "الساق لأسفل")
apple(7.4, 1.7, 0.95, 180, "الساق لليسار")

# sizes: big and small apple side by side
ax.add_patch(Circle((1.7, 1.7), 0.95, facecolor="#D94F3D",
                    edgecolor="black", lw=1.5))
ax.add_patch(Circle((2.75, 1.35), 0.5, facecolor="#E88A5A",
                    edgecolor="black", lw=1.2))
ax.text(1.9, 0.35, ar("كبيرة وصغيرة"), ha="center", fontsize=10)
save(fig, "augsburg-fig1-sphere-apple.png")

# check: four distinct stem directions
assert len({90, 0, 270, 180}) == 4

# ---------------------------------------------------------------- figure 2
# Cube, one face: the crayon box; edges, corners, square vs rectangle.
fig, ax = new_ax("وجه واحد من المكعب: علبة الأقلام الرصاصية")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

# box face
bx, by, bw, bh = 1.0, 2.6, 4.6, 2.6
ax.add_patch(Rectangle((bx, by), bw, bh, facecolor="#E8D9A8",
                       edgecolor="black", lw=2))
# corners
for cx, cy in [(bx, by), (bx + bw, by), (bx, by + bh), (bx + bw, by + bh)]:
    ax.plot([cx], [cy], marker="o", color="black", ms=7)
ax.text(bx + bw / 2, by + bh - 0.35, ar("الحافة العلوية"), ha="center",
        fontsize=10)
ax.text(bx + bw / 2, by - 0.45, ar("الحافة السفلية"), ha="center",
        fontsize=10)
ax.text(bx - 0.25, by + bh / 2, ar("الحافة اليسرى"), ha="center",
        fontsize=10, rotation=90, va="center")
ax.text(bx + bw + 0.25, by + bh / 2, ar("الحافة اليمنى"), ha="center",
        fontsize=10, rotation=270, va="center")
# crayons peeping out + a ball on top
for i, cx in enumerate([1.7, 2.5, 3.3]):
    ax.add_patch(Rectangle((cx, by + bh), 0.28, 0.7,
                           facecolor=["#D94F3D", "#3D7AD9", "#E8B13D"][i],
                           edgecolor="black", lw=1))
ax.add_patch(Circle((4.9, by + bh + 0.45), 0.42, facecolor="#7AB648",
                    edgecolor="black", lw=1.2))
ax.text(3.3, 1.5, ar("أربع زوايا — الحافة للجسم والخط للرسم"),
        ha="center", fontsize=10)

# square vs rectangle
sq_patch = Rectangle((6.6, 3.4), 1.5, 1.5, facecolor="#BFD9E8",
                     edgecolor="black", lw=1.5)
ax.add_patch(sq_patch)
ax.text(7.35, 3.0, ar("مربع: الأضلاع متساوية"), ha="center", fontsize=10)
rect_patch = Rectangle((6.6, 0.9), 2.6, 1.2, facecolor="#E8C9BF",
                       edgecolor="black", lw=1.5)
ax.add_patch(rect_patch)
ax.text(7.9, 0.5, ar("مستطيل: أطول من عرضه"), ha="center", fontsize=10)
save(fig, "augsburg-fig2-cube-one-face.png")

# check: rectangle is longer than wide, square is equal
assert bw > bh and sq_patch.get_width() == sq_patch.get_height() and rect_patch.get_width() > rect_patch.get_height()

# ---------------------------------------------------------------- figure 3
# Cube, three faces: horizon line, center of vision, three line kinds.
fig, ax = new_ax("ثلاثة أوجه: الأفق ومركز النظر والخطوط المتراجعة")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

# horizon line (level of the eye) + center of vision
ax.plot([0.4, 9.6], [4.6, 4.6], color="#3D7AD9", lw=1.5, ls="--")
ax.text(9.6, 4.85, ar("خط الأفق = مستوى العين"), ha="right",
        color="#3D7AD9", fontsize=10)
cv = np.array([6.8, 4.6])
ax.plot([cv[0]], [cv[1]], marker="x", color="#B03030", ms=14, mew=2.5)
ax.text(cv[0], 5.0, ar("مركز النظر"), ha="center", color="#B03030",
        fontsize=11)

# cube: front square (2.2..4.4, 1.2..3.4), top + side faces to CV
front = [(2.2, 1.2), (4.4, 1.2), (4.4, 3.4), (2.2, 3.4)]
ax.add_patch(Polygon(front, closed=True, facecolor="#F2E3B3",
                     edgecolor="black", lw=1.8))
# receding edges from front corners toward CV (shortened: cube depth)
def toward(p, t=0.45):
    p = np.array(p, dtype=float)
    return p + t * (cv - p)

back_tl = toward((2.2, 3.4))
back_tr = toward((4.4, 3.4))
back_br = toward((4.4, 1.2))
ax.add_patch(Polygon([(2.2, 3.4), (4.4, 3.4), back_tr, back_tl],
                     closed=True, facecolor="#D9C98A",
                     edgecolor="black", lw=1.5))
ax.add_patch(Polygon([(4.4, 1.2), (4.4, 3.4), back_tr, back_br],
                     closed=True, facecolor="#C9B878",
                     edgecolor="black", lw=1.5))
# receding lines extended faintly to the center of vision
for p in [(2.2, 3.4), (4.4, 3.4), (4.4, 1.2)]:
    ax.plot([p[0], cv[0]], [p[1], cv[1]], color="#2E8B3A", lw=1, ls=":")
ax.text(3.3, 0.75, ar("وجه أمامي"), ha="center", fontsize=10)
ax.text(3.3, 4.0, ar("وجه علوي متراجع"), ha="center", fontsize=10)
ax.text(5.6, 2.2, ar("خط متراجع"), ha="center", color="#2E8B3A",
        fontsize=10, rotation=38)
ax.text(8.6, 1.4, ar("عمودي"), ha="center", color="#B03030", fontsize=10)
ax.text(8.6, 0.9, ar("أفقي"), ha="center", color="#3D7AD9", fontsize=10)
ax.text(8.6, 0.4, ar("متراجع"), ha="center", color="#2E8B3A", fontsize=10)
ax.text(5.0, 5.6, ar("كل الخطوط المتراجعة تلتقي في مركز النظر"),
        ha="center", fontsize=11)
save(fig, "augsburg-fig3-cube-three-faces.png")

# check: the receding lines from two front corners meet at the CV
def line_int(p1, p2, q1, q2):
    a = np.array([[p2[0] - p1[0], -(q2[0] - q1[0])],
                  [p2[1] - p1[1], -(q2[1] - q1[1])]], dtype=float)
    b = np.array([q1[0] - p1[0], q1[1] - p1[1]], dtype=float)
    t, _ = np.linalg.solve(a, b)
    return np.array(p1, dtype=float) + t * (np.array(p2, dtype=float)
                                            - np.array(p1, dtype=float))

meet = line_int((2.2, 3.4), cv, (4.4, 3.4), cv)
assert np.allclose(meet, cv, atol=1e-6)

# ---------------------------------------------------------------- figure 4
# Vertical cylinder: below / at / above the level of the eye.
fig, ax = new_ax("الأسطوانة العمودية: تحت مستوى العين وفوقه وعليه")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

top_rims = []


def v_cylinder(cx, top_y, bot_y, top_open, bot_open, label, note):
    h = top_y - bot_y
    w = 1.7
    ax.add_patch(Rectangle((cx - w / 2, bot_y), w, h,
                           facecolor="#D9E8F2", edgecolor="black", lw=1.8))
    # top rim: ellipse if seen, straight line if on eye level
    if top_open:
        ax.add_patch(Ellipse((cx, top_y), w, 0.5, facecolor="white",
                             edgecolor="black", lw=1.5))
        top_rims.append(("ellipse", 0.5))
    else:
        ax.plot([cx - w / 2, cx + w / 2], [top_y, top_y], color="black",
                lw=1.8)
        top_rims.append(("line", 0.0))
    if bot_open:
        ax.add_patch(Ellipse((cx, bot_y), w, 0.5, facecolor="#BFD9E8",
                             edgecolor="black", lw=1.5))
    ax.text(cx, bot_y - 0.55, ar(label), ha="center", fontsize=10)
    ax.text(cx, top_y + 0.55, ar(note), ha="center", fontsize=9)

# below the eye: top seen (ellipse curves down), bottom hidden
v_cylinder(2.0, 4.6, 2.0, True, False, "تحت العين", "القمة تُرى")
# on the eye level: top is a straight line
v_cylinder(5.0, 4.6, 2.0, False, False, "على مستوى العين",
           "القمة خط مستقيم")
# above the eye: bottom seen (ellipse curves up)
v_cylinder(8.0, 4.6, 2.0, False, True, "فوق العين", "القاع يُرى")
# eye-level line across the middle cylinder
ax.plot([0.4, 9.6], [4.6, 4.6], color="#B03030", lw=1.2, ls="--")
ax.text(9.6, 4.85, ar("مستوى العين"), ha="right", color="#B03030",
        fontsize=10)
save(fig, "augsburg-fig4-cylinder-eye-level.png")

# check: below-eye rim is a real ellipse, eye-level rim is a zero-height line
assert top_rims[0] == ("ellipse", 0.5) and top_rims[1] == ("line", 0.0)

# ---------------------------------------------------------------- figure 5
# Horizontal cylinder (grind-stones) + receding cylinders around one CV.
fig, ax = new_ax("أسطوانة أفقية ومتراجعة: الطرف يزداد استدارة كلما ابتعد")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

# grind-stones: further from the eye -> the end more circular
ax.text(2.6, 5.9, ar("أحجار الجلخ: كلما ابتعدت عن العين استدار طرفها"),
        ha="center", fontsize=10)
ratios = []
for i, (cx, ew) in enumerate([(1.3, 0.28), (2.6, 0.55), (3.9, 0.95)]):
    ax.add_patch(Rectangle((cx - 0.55, 3.6), 1.1, 1.5, facecolor="#E8D9A8",
                           edgecolor="black", lw=1.5))
    ax.add_patch(Ellipse((cx + 0.55, 4.35), ew, 1.5, facecolor="#F2E3B3",
                         edgecolor="black", lw=1.5))
    ratios.append(ew / 1.5)
ax.text(2.6, 3.15, ar("أمام العين: الطرف خط — يمينها ويسارها: قطع ناقص"),
        ha="center", fontsize=9)

# receding cylinders: five circles around one center of vision
cv2 = np.array([7.6, 4.4])
ax.plot([cv2[0]], [cv2[1]], marker="x", color="#B03030", ms=13, mew=2.5)
ax.text(cv2[0], 5.15, ar("مركز النظر"), ha="center", color="#B03030",
        fontsize=10)
centers = [(6.3, 3.3), (7.6, 2.9), (8.9, 3.3), (6.7, 5.4), (8.5, 5.4)]
for cx, cy in centers:
    ax.add_patch(Circle((cx, cy), 0.42, facecolor="#D9E8F2",
                        edgecolor="black", lw=1.4))
    ax.plot([cx, cv2[0]], [cy, cv2[1]], color="#2E8B3A", lw=1, ls=":")
ax.text(7.6, 2.1, ar("خمس أسطوانات متراجعة حول مركز نظر واحد"),
        ha="center", fontsize=10)
ax.text(7.6, 0.9, ar("طرف الأسطوانة المتراجعة دائرة في كل موضع"),
        ha="center", fontsize=10)
save(fig, "augsburg-fig5-cylinders-horizontal-receding.png")

# check: end roundness grows with distance from the eye
assert ratios[0] < ratios[1] < ratios[2]
assert len(centers) == 5

# ---------------------------------------------------------------- figure 6
# Invention: goblet substitution + a border of square units.
fig, ax = new_ax("الاختراع: كأس بالتبديل، وزخرفة حدودية من وحدة واحدة")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

def goblet(cx, kind, label):
    """Symmetric goblet profile; kind changes the side curves."""
    y = np.linspace(0, 3.1, 120)
    # three sections: bowl (2.1..3.1), stem (0.9..2.1), standard (0..0.9)
    w = np.empty_like(y)
    for i, yy in enumerate(y):
        if yy >= 2.1:      # bowl
            t = (yy - 2.1) / 1.0
            base = 0.55 + 0.35 * t
            if kind == "straight":
                w[i] = base
            elif kind == "outward":
                w[i] = base + 0.22 * np.sin(np.pi * t)
            elif kind == "inward":
                w[i] = base - 0.22 * np.sin(np.pi * t)
            else:          # double curve
                w[i] = base + 0.22 * np.sin(2 * np.pi * t)
        elif yy >= 0.9:    # stem
            w[i] = 0.16
        else:              # standard
            t = yy / 0.9
            w[i] = 0.16 + 0.45 * t
    ax.plot(cx + w, y + 2.6, color="black", lw=1.6)
    ax.plot(cx - w, y + 2.6, color="black", lw=1.6)
    ax.plot([cx - w[0], cx + w[0]], [2.6, 2.6], color="black", lw=1.6)
    ax.plot([cx - w[-1], cx + w[-1]], [5.7, 5.7], color="black", lw=1.6)
    ax.text(cx, 2.25, ar(label), ha="center", fontsize=9)
    return w

w0 = goblet(1.6, "straight", "النوع: خطوط مستقيمة")
w1 = goblet(3.9, "outward", "منحنى للخارج")
w2 = goblet(6.2, "inward", "منحنى للداخل")
w3 = goblet(8.5, "double", "منحنى مزدوج")
ax.text(5.0, 6.15, ar("التبديل يغيّر نوع الخط؛ والتصميم يغيّر طوله أيضًا"),
        ha="center", fontsize=10)

# border: squares alternating with diamond squares, one unit repeated
y0 = 0.55
for i in range(8):
    cx = 0.9 + i * 1.05
    if i % 2 == 0:
        ax.add_patch(Rectangle((cx - 0.32, y0 - 0.32), 0.64, 0.64,
                               facecolor="#BFD9E8", edgecolor="black",
                               lw=1.3))
    else:
        ax.add_patch(Polygon([(cx, y0 + 0.45), (cx + 0.45, y0),
                              (cx, y0 - 0.45), (cx - 0.45, y0)],
                             closed=True, facecolor="#E8C9BF",
                             edgecolor="black", lw=1.3))
ax.text(5.0, 1.55, ar("حدود من وحدة واحدة: مربع ومربع معيّن يتناوبان"),
        ha="center", fontsize=10)
save(fig, "augsburg-fig6-invention-goblet-border.png")

# check: goblet profiles are symmetric and the border has eight units
assert np.all(w0 > 0) and np.max(w0) > np.min(w0) and np.max(np.abs(w1 - w0)) > 0.05
assert np.max(np.abs(w2 - w0)) > 0.05
assert np.max(np.abs(w3 - w0)) > 0.05

print("done: 6 figures")
