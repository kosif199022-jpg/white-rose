#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Koller, Still Life and Figure Drawing (1916) - executable demo for the
Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson koller-still-life-figure-drawing.md):
  R1  no shortcuts: eye first, hand second, copying is not drawing
  R2  limber the arm, wrist, hand and fingers before drawing
  R3  every curve is judged against a straight line
  R4  eye measurement, checked against a rule, until it is natural
  R5  guide lines hard and faint; figure lines soft and strong
  R6  accent the nearest edge; leave the farthest unaccented
  R7  near is largest, far is smallest, retreating lines converge
  R8  a foreshortened circle is an ellipse inside a foreshortened square
  R9  conventional light: from above, from the left, at 45 degrees
  R10 high light, half light, half shade, deep shade, cast shadow
  R11 the figure is eight heads high; head, trunk and legs in halves
  R12 the figure is hinged blocks; action is a disturbed centre of gravity

Run:  python3 koller-still-life-figure-drawing.py
Outputs (in this directory):
  koller-fig1-limbering.png
  koller-fig2-geometric.png
  koller-fig3-solids.png
  koller-fig4-foreshortening.png
  koller-fig5-light-shade.png
  koller-fig6-figure.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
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


def new_ax(title, xlim=(0, 10), ylim=(0, 7)):
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=15, pad=12)
    return fig, ax


def label(ax, x, y, text, size=11, color="#222222"):
    ax.text(x, y, ar(text), fontsize=size, color=color,
            ha="center", va="center")


# ---------------------------------------------------------------- figure 1
# Limbering up: big free ellipses from the shoulder, then the Plate 1
# zigzag - uniform weight (A) against pressure that swells and fades (B).
fig, ax = new_ax("تليين العضلات قبل الرسم: خطوط حرة ثم خط متعرج بضغط متغير")
t = np.linspace(0, 2 * np.pi, 200)
for cx, cy, rx, ry, lw in [(2.0, 4.6, 1.6, 1.1, 1.2),
                           (2.0, 4.6, 1.0, 0.7, 1.2),
                           (2.0, 4.6, 0.45, 0.3, 1.2)]:
    ax.plot(cx + rx * np.cos(t), cy + ry * np.sin(t), color="#555555", lw=lw)
ax.plot([0.4, 3.6], [4.6, 4.6], color="#BBBBBB", lw=0.8, ls="--")
label(ax, 2.0, 2.6, "أشكال بيضاوية من الكتف")
label(ax, 2.0, 2.15, "ثم من المرفق ثم من الرسغ")
# uniform zigzag (A)
x0, y0 = 5.0, 5.6
for i in range(9):
    ax.plot([x0 + i * 0.45, x0 + (i + 1) * 0.45],
            [y0 - (i % 2) * 0.7, y0 - ((i + 1) % 2) * 0.7],
            color="#333333", lw=1.4)
label(ax, 7.2, 4.35, "ضغط متساو: وزن واحد")
# swelling zigzag (B): line width grows to the middle, then fades
for i in range(9):
    w = 0.8 + 2.6 * (1 - abs(i - 4) / 4.5)
    ax.plot([x0 + i * 0.45, x0 + (i + 1) * 0.45],
            [y0 - 2.6 - (i % 2) * 0.7, y0 - 2.6 - ((i + 1) % 2) * 0.7],
            color="#333333", lw=w, solid_capstyle="round")
label(ax, 7.2, 1.75, "ضغط يشتد في الوسط ثم يخف")
label(ax, 5.0, 0.6, "اليد الحرة أولًا، ثم العين تقيس، ثم الخط يتبع", size=12)
save(fig, "koller-fig1-limbering.png")

# ---------------------------------------------------------------- figure 2
# Flat figures from guide lines: square, triangle, hexagon, octagon,
# and a circle built inside its square (octagon as the stepping stone).
fig, ax = new_ax("أشكال مسطحة: المربع والمثلث والسداسي والثماني والدائرة من مربعها")
# square with centre guides
ax.add_patch(Rectangle((0.6, 3.6), 2.2, 2.2, fill=False, ec="#333333", lw=1.8))
ax.plot([1.7, 1.7], [3.6, 5.8], color="#AAAAAA", lw=0.8, ls="--")
ax.plot([0.6, 2.8], [4.7, 4.7], color="#AAAAAA", lw=0.8, ls="--")
label(ax, 1.7, 3.15, "مربع")
# isosceles triangle on its centre line
ax.add_patch(Polygon([(4.0, 3.6), (6.2, 3.6), (5.1, 5.8)],
                     closed=True, fill=False, ec="#333333", lw=1.8))
ax.plot([5.1, 5.1], [3.6, 5.8], color="#AAAAAA", lw=0.8, ls="--")
label(ax, 5.1, 3.15, "مثلث متساوي الساقين")
# hexagon
hx = [(8.5 + 1.1 * np.cos(np.pi / 6 + k * np.pi / 3),
       4.7 + 1.1 * np.sin(np.pi / 6 + k * np.pi / 3)) for k in range(6)]
ax.add_patch(Polygon(hx, closed=True, fill=False, ec="#333333", lw=1.8))
label(ax, 8.5, 3.15, "سداسي")
# octagon from two squares at 45 degrees
cx, cy, r = 1.7, 1.3, 0.95
sq1 = [(cx + r * np.cos(k * np.pi / 2 + np.pi / 4),
        cy + r * np.sin(k * np.pi / 2 + np.pi / 4)) for k in range(4)]
sq2 = [(cx + r * np.cos(k * np.pi / 2),
        cy + r * np.sin(k * np.pi / 2)) for k in range(4)]
ax.add_patch(Polygon(sq1, closed=True, fill=False, ec="#BBBBBB", lw=0.9, ls="--"))
ax.add_patch(Polygon(sq2, closed=True, fill=False, ec="#BBBBBB", lw=0.9, ls="--"))
oct_pts = []
for k in range(8):
    a = k * np.pi / 4 + np.pi / 8
    oct_pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
ax.add_patch(Polygon(oct_pts, closed=True, fill=False, ec="#333333", lw=1.8))
label(ax, 1.7, 0.05, "ثماني من مربعين")
# circle inside its square, via the octagon points
ax.add_patch(Rectangle((3.9, 0.35), 1.9, 1.9, fill=False, ec="#BBBBBB", lw=0.9, ls="--"))
ax.add_patch(Circle((4.85, 1.3), 0.95, fill=False, ec="#333333", lw=1.8))
label(ax, 4.85, 0.05, "دائرة داخل مربعها")
# ellipse inside its hexagon
ex = [(8.5 + 1.1 * np.cos(np.pi / 6 + k * np.pi / 3),
       1.3 + 0.75 * np.sin(np.pi / 6 + k * np.pi / 3)) for k in range(6)]
ax.add_patch(Polygon(ex, closed=True, fill=False, ec="#BBBBBB", lw=0.9, ls="--"))
ax.add_patch(Ellipse((8.5, 1.3), 2.2, 1.5, fill=False, ec="#333333", lw=1.8))
label(ax, 8.5, 0.05, "قطع ناقص داخل سداسيه")
save(fig, "koller-fig2-geometric.png")

# ---------------------------------------------------------------- figure 3
# The eight solids in outline: cube, pyramid, hexagonal prism, cylinder,
# cone, sphere, hemisphere on a disk, vase. Nearest edges accented.
fig, ax = new_ax("المجسمات الثمانية: المكعب والهرم والمنشور والأسطوانة والمخروط والكرة ونصفها والمزهرية")
# cube (front face + retreating top)
ax.add_patch(Rectangle((0.5, 4.3), 1.7, 1.7, fill=False, ec="#333333", lw=1.6))
ax.plot([0.5, 0.9], [6.0, 6.4], color="#333333", lw=1.0)
ax.plot([2.2, 2.6], [6.0, 6.4], color="#333333", lw=1.0)
ax.plot([0.9, 2.6], [6.4, 6.4], color="#333333", lw=1.0)
ax.plot([2.6, 2.6], [4.7, 6.4], color="#333333", lw=2.6)
ax.plot([2.2, 2.6], [4.3, 4.7], color="#333333", lw=1.0)
ax.plot([0.5, 2.2], [4.3, 4.3], color="#333333", lw=2.6)
label(ax, 1.55, 3.9, "مكعب")
# pyramid
ax.add_patch(Polygon([(3.3, 4.3), (5.0, 4.3), (4.15, 6.4)],
                     closed=True, fill=False, ec="#333333", lw=1.6))
ax.plot([4.15, 4.15], [4.3, 6.4], color="#AAAAAA", lw=0.8, ls="--")
ax.plot([3.3, 5.0], [4.3, 4.3], color="#333333", lw=2.6)
label(ax, 4.15, 3.9, "هرم")
# hexagonal prism
px = [6.4, 7.5, 7.5, 6.4, 5.9, 5.9]
py = [6.1, 5.8, 4.6, 4.3, 4.6, 5.8]
ax.add_patch(Polygon(list(zip(px, py)), closed=True, fill=False, ec="#333333", lw=1.6))
label(ax, 6.7, 3.9, "منشور سداسي")
# cylinder: two ellipses joined
ax.add_patch(Ellipse((8.9, 6.15), 1.7, 0.45, fill=False, ec="#333333", lw=1.6))
ax.add_patch(Ellipse((8.9, 4.5), 1.7, 0.45, fill=False, ec="#333333", lw=1.6))
ax.plot([8.05, 8.05], [4.5, 6.15], color="#333333", lw=1.6)
ax.plot([9.75, 9.75], [4.5, 6.15], color="#333333", lw=2.6)
label(ax, 8.9, 3.9, "أسطوانة")
# cone
ax.add_patch(Polygon([(0.7, 1.0), (2.5, 1.0), (1.6, 3.0)],
                     closed=True, fill=False, ec="#333333", lw=1.6))
ax.add_patch(Ellipse((1.6, 1.0), 1.8, 0.4, fill=False, ec="#333333", lw=1.6))
ax.plot([1.6, 2.5], [3.0, 1.0], color="#333333", lw=2.6)
label(ax, 1.6, 0.55, "مخروط")
# sphere
ax.add_patch(Circle((4.3, 2.0), 1.0, fill=False, ec="#333333", lw=1.8))
ax.plot([4.3, 4.3], [1.0, 3.0], color="#AAAAAA", lw=0.8, ls="--")
label(ax, 4.3, 0.55, "كرة")
# hemisphere on a disk
ax.add_patch(Ellipse((6.9, 1.35), 2.0, 0.5, fill=False, ec="#333333", lw=1.6))
th = np.linspace(0, np.pi, 100)
ax.plot(6.9 + 1.0 * np.cos(th), 1.35 + 1.0 * np.sin(th), color="#333333", lw=1.8)
ax.plot([5.9, 5.9], [1.35, 1.1], color="#333333", lw=1.2)
ax.plot([7.9, 7.9], [1.35, 1.1], color="#333333", lw=1.2)
label(ax, 6.9, 0.55, "نصف كرة على قرص")
# vase: sphere body + neck ellipses + reverse curves
ax.add_patch(Circle((9.0, 1.9), 0.85, fill=False, ec="#333333", lw=1.6))
ax.add_patch(Ellipse((9.0, 3.05), 0.7, 0.22, fill=False, ec="#333333", lw=1.4))
ax.plot([8.65, 8.65], [2.7, 3.05], color="#333333", lw=1.4)
ax.plot([9.35, 9.35], [2.7, 3.05], color="#333333", lw=1.4)
label(ax, 9.0, 0.55, "مزهرية")
save(fig, "koller-fig3-solids.png")

# ---------------------------------------------------------------- figure 4
# Foreshortening of the cube: seen from above (square top), lowered
# toward eye level (flattened diamond), at eye level (a line). Retreating
# edges converge on the eye-level line.
fig, ax = new_ax("تقصير المنظور: المكعب من الأعلى إلى مستوى العين")
ax.plot([0.3, 9.7], [6.3, 6.3], color="#AA3333", lw=1.2, ls="--")
label(ax, 9.0, 6.6, "خط مستوى العين", size=11, color="#AA3333")
# (a) from directly above: square top
ax.add_patch(Rectangle((0.7, 4.4), 1.8, 1.8, fill=False, ec="#333333", lw=1.8))
label(ax, 1.6, 4.0, "من الأعلى: مربع")
# (b) lowered: flattened diamond, rear edge shorter
ax.add_patch(Polygon([(3.6, 4.6), (4.9, 5.5), (6.2, 4.6), (4.9, 3.9)],
                     closed=True, fill=False, ec="#333333", lw=1.8))
ax.plot([4.9, 4.9], [3.9, 5.5], color="#AAAAAA", lw=0.8, ls="--")
label(ax, 4.9, 3.45, "أخفض: معيّن مسطح")
# (c) at eye level: top is a line
ax.plot([7.0, 8.8], [4.9, 4.9], color="#333333", lw=2.2)
ax.add_patch(Rectangle((7.0, 3.1), 1.8, 1.8, fill=False, ec="#333333", lw=1.8))
label(ax, 7.9, 2.65, "عند مستوى العين: خط")
# convergence sketch: retreating edges meet on the eye level
ax.add_patch(Rectangle((1.0, 0.6), 1.6, 1.2, fill=False, ec="#333333", lw=1.4))
ax.plot([1.0, 0.2], [1.8, 2.3], color="#555555", lw=1.0, ls="--")
ax.plot([2.6, 3.4], [1.8, 2.3], color="#555555", lw=1.0, ls="--")
ax.plot([0.2, 3.4], [2.3, 2.3], color="#AA3333", lw=1.0, ls="--")
label(ax, 1.8, 0.15, "الخطوط المتراجعة تلتقي عند مستوى العين")
# 45-degree cube: two vanishing points left and right
ax.add_patch(Polygon([(6.2, 0.7), (7.3, 1.5), (7.3, 2.4), (6.2, 1.6)],
                     closed=True, fill=False, ec="#333333", lw=1.4))
ax.add_patch(Polygon([(7.3, 1.5), (8.4, 0.7), (8.4, 1.6), (7.3, 2.4)],
                     closed=True, fill=False, ec="#333333", lw=1.4))
ax.plot([6.2, 5.4], [2.4, 2.3], color="#555555", lw=1.0, ls="--")
ax.plot([8.4, 9.2], [2.4, 2.3], color="#555555", lw=1.0, ls="--")
label(ax, 7.3, 0.15, "مكعب بزاوية: نقطتا تلاشٍ")
save(fig, "koller-fig4-foreshortening.png")

# ---------------------------------------------------------------- figure 5
# Conventional light and the value scale: high light, half light,
# half shade, deep shade, and a 45-degree cast shadow.
fig, ax = new_ax("النور والظل: الإضاءة الاصطلاحية وسلّم القيم والظل المسقَط")
# value scale
vals = [("#FFFFFF", "نور عال"), ("#D9D9D9", "نصف نور"),
        ("#A6A6A6", "نصف ظل"), ("#595959", "ظل عميق"),
        ("#1A1A1A", "ظل مسقط")]
for i, (c, name) in enumerate(vals):
    ax.add_patch(Rectangle((0.5 + i * 1.85, 5.3), 1.7, 1.1, facecolor=c,
                           edgecolor="#333333", lw=1.0))
    label(ax, 1.35 + i * 1.85, 5.0, name, size=10)
# sphere with graded bands: horizontal value gradient clipped to the disc
cy, cx, r = 2.6, 2.0, 1.25
grad = np.tile(np.linspace(1.0, 0.25, 256), (256, 1))
sphere = Circle((cx, cy), r, fill=False, ec="#333333", lw=1.6)
ax.add_patch(sphere)
img = ax.imshow(grad, extent=(cx - r, cx + r, cy - r, cy + r), cmap="gray",
                vmin=0, vmax=1, aspect="auto", zorder=1)
img.set_clip_path(sphere)
# reflected light band at the far edge
th = np.linspace(-1.1, 1.1, 40)
ax.plot(cx + r * np.cos(th) * 0.97, cy + r * np.sin(th) * 0.97,
        color="#E8E8E8", lw=3, zorder=2)
label(ax, 2.0, 1.05, "كرة: النور العالي يسارًا والظل يمينًا")
label(ax, 2.0, 0.6, "وشريط نور منعكس عند الحافة البعيدة")
# cube with 45-degree cast shadow
ax.add_patch(Rectangle((5.2, 1.9), 1.7, 1.7, fill=False, ec="#333333", lw=1.6))
ax.add_patch(Polygon([(5.2, 3.6), (5.6, 4.0), (7.3, 4.0), (6.9, 3.6)],
                     closed=True, fill=False, ec="#333333", lw=1.2))
ax.add_patch(Polygon([(6.9, 1.9), (8.6, 1.9), (9.3, 1.2), (7.6, 1.2)],
                     closed=True, facecolor="#333333", edgecolor="#333333",
                     alpha=0.85))
ax.annotate("", xy=(8.3, 1.55), xytext=(6.6, 3.2),
            arrowprops=dict(arrowstyle="->", color="#AA3333", lw=1.4))
label(ax, 6.05, 1.45, "مكعب")
label(ax, 8.45, 0.75, "ظل مسقط بزاوية 45 درجة")
label(ax, 8.3, 3.3, "أشعة متوازية", size=10, color="#AA3333")
# light direction arrow, top left
ax.annotate("", xy=(5.0, 5.6), xytext=(3.4, 6.6),
            arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2.2))
label(ax, 3.6, 6.75, "الضوء من الأعلى واليسار", size=10, color="#8A6400")
save(fig, "koller-fig5-light-shade.png")

# ---------------------------------------------------------------- figure 6
# The figure: eight heads high, halves at trunk and knees, thirds for
# shoulders and waist; hinged-block framework; action as a disturbed
# centre of gravity (walking: trunk ahead of the line of balance).
fig, ax = new_ax("الجسم البشري: ثمانية رؤوس، وكتل مفصلية، والحركة إخلال بالتوازن")
# left: eight-head figure, front view, simple block figure
hx, top = 2.6, 6.4
head_h = 0.62
# head (oval), trunk, legs as simple shapes
ax.add_patch(Ellipse((hx, top - head_h / 2), 0.55, head_h, fill=False, ec="#333333", lw=1.6))
ax.plot([hx, hx], [top - head_h, top - 4 * head_h], color="#333333", lw=1.2)
ax.add_patch(Polygon([(hx - 0.55, top - head_h), (hx + 0.55, top - head_h),
                      (hx + 0.42, top - 4 * head_h), (hx - 0.42, top - 4 * head_h)],
                     closed=True, fill=False, ec="#333333", lw=1.6))
ax.plot([hx - 0.42, hx - 0.30], [top - 4 * head_h, top - 8 * head_h], color="#333333", lw=1.6)
ax.plot([hx + 0.42, hx + 0.30], [top - 4 * head_h, top - 8 * head_h], color="#333333", lw=1.6)
ax.plot([hx - 0.55, hx - 0.95], [top - 1.4 * head_h, top - 3.2 * head_h], color="#333333", lw=1.4)
ax.plot([hx + 0.55, hx + 0.95], [top - 1.4 * head_h, top - 3.2 * head_h], color="#333333", lw=1.4)
# head divisions
for k in range(9):
    y = top - k * head_h
    ax.plot([hx - 0.75, hx + 0.75], [y, y], color="#BBBBBB", lw=0.7, ls="--")
    label(ax, hx - 1.15, y, str(k), size=9)
label(ax, 2.6, 0.35, "ثمانية رؤوس: الرأس والجذع والساقان")
label(ax, 2.6, -0.05, "النصف عند أسفل الجذع، والركبتان عند نصف الساقين", size=10)
# middle: hinged framework (head ellipse + pipe lines)
fx = 5.4
ax.add_patch(Ellipse((fx, 5.9), 0.55, 0.7, fill=False, ec="#333333", lw=1.6))
ax.plot([fx, fx], [5.55, 4.1], color="#333333", lw=2.2)
ax.plot([fx - 0.7, fx + 0.7], [5.3, 5.3], color="#333333", lw=2.2)
ax.plot([fx - 0.7, fx - 1.0], [5.3, 4.2], color="#333333", lw=1.8)
ax.plot([fx + 0.7, fx + 1.0], [5.3, 4.2], color="#333333", lw=1.8)
ax.plot([fx, fx - 0.5], [4.1, 2.6], color="#333333", lw=2.2)
ax.plot([fx, fx + 0.5], [4.1, 2.6], color="#333333", lw=2.2)
ax.plot([fx - 0.5, fx - 0.5], [2.6, 1.2], color="#333333", lw=2.2)
ax.plot([fx + 0.5, fx + 0.5], [2.6, 1.2], color="#333333", lw=2.2)
for (jx, jy) in [(fx, 5.3), (fx, 4.1), (fx - 0.5, 2.6), (fx + 0.5, 2.6)]:
    ax.add_patch(Circle((jx, jy), 0.09, facecolor="#333333", edgecolor="#333333"))
label(ax, 5.4, 0.7, "هيكل مفصلي: الرأس بيضة")
label(ax, 5.4, 0.3, "والجذع والأطراف أنابيب بمفاصل", size=10)
# right: walking - centre of gravity ahead of the line of balance
wx = 8.6
ax.plot([wx, wx], [6.2, 0.9], color="#AA3333", lw=1.2, ls="--")
label(ax, wx, 6.55, "خط التوازن", size=10, color="#AA3333")
ax.add_patch(Ellipse((wx + 0.45, 5.9), 0.5, 0.62, fill=False, ec="#333333", lw=1.6))
ax.plot([wx + 0.35, wx + 0.75], [5.6, 4.2], color="#333333", lw=2.2)
ax.plot([wx + 0.35, wx - 0.1], [5.45, 4.6], color="#333333", lw=1.8)
ax.plot([wx + 0.75, wx + 1.15], [5.45, 4.9], color="#333333", lw=1.8)
ax.plot([wx + 0.75, wx + 1.25], [4.2, 2.7], color="#333333", lw=2.2)
ax.plot([wx + 1.25, wx + 0.9], [2.7, 1.2], color="#333333", lw=2.2)
ax.plot([wx + 0.75, wx + 0.15], [4.2, 2.9], color="#333333", lw=2.2)
ax.plot([wx + 0.15, wx + 0.45], [2.9, 1.2], color="#333333", lw=2.2)
ax.annotate("", xy=(wx + 0.45, 1.2), xytext=(wx + 0.45, 4.9),
            arrowprops=dict(arrowstyle="->", color="#AA3333", lw=1.2))
label(ax, 8.6, 0.7, "المشي: سقوط أمامي")
label(ax, 8.6, 0.3, "تداركه ساق مندفعة إلى الأمام", size=10)
save(fig, "koller-fig6-figure.png")

print("done: 6 figures")
