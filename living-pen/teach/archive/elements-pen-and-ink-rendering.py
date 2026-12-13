# -*- coding: utf-8 -*-
"""Demo figures for the Living Pen lesson on
Elements of Pen-and-Ink Rendering (International Library of Technology,
archive.org identifier elementsofpenand00inte).

Six figures, all drawn with matplotlib. Arabic labels are shaped with
arabic_reshaper + python-bidi and rendered with Noto Sans Arabic
(set through the font.family list).

Run:  python3 elements-pen-and-ink-rendering.py
Output: six PNG files next to this script, exit code 0.
"""
import os

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

plt.rcParams["font.family"] = ["Noto Sans Arabic"]
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1
# Value scale: five tones built from pen lines, darkest first.
# The half tone is the key of the whole scale.
def hatch_square(ax, x0, y0, size, n_lines, weight, cross=False):
    ys = np.linspace(y0 + 0.06, y0 + size - 0.06, n_lines)
    for y in ys:
        ax.plot([x0 + 0.03, x0 + size - 0.03], [y, y], color="black",
                lw=weight, solid_capstyle="butt")
    if cross:
        xs = np.linspace(x0 + 0.06, x0 + size - 0.06, max(3, n_lines // 2))
        for x in xs:
            ax.plot([x, x], [y0 + 0.03, y0 + size - 0.03], color="black",
                    lw=weight * 0.8, solid_capstyle="butt")


fig, ax = plt.subplots(figsize=(9, 3.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.4)
ax.axis("off")
labels = ["أسود", "رمادي داكن", "نصف درجة", "رمادي فاتح", "أبيض"]
specs = [(26, 2.2, True), (16, 1.6, False), (11, 1.4, False),
         (6, 1.2, False), (0, 0, False)]
for i, (lab, (n, w, cross)) in enumerate(zip(labels, specs)):
    x0 = 0.4 + i * 1.95
    ax.add_patch(Rectangle((x0, 0.9), 1.6, 1.6, fill=False, ec="black", lw=1))
    if n:
        hatch_square(ax, x0, 0.9, 1.6, n, w, cross)
    ax.text(x0 + 0.8, 0.55, ar(lab), ha="center", va="top", fontsize=13)
ax.text(5, 3.15, ar("سلم القيم الخمس من الأسود إلى الأبيض"),
        ha="center", fontsize=15)
ax.text(5, 0.05, ar("نصف الدرجة هي مفتاح السلم كله"),
        ha="center", fontsize=11)
save(fig, "elements-pen-and-ink-rendering_fig1_values.png")

# ---------------------------------------------------------------- fig 2
# Balance of values: a large spot near the centre balances a small
# spot far from the centre, like weights on a seesaw.
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4)
ax.axis("off")
ax.plot([0.5, 9.5], [1.6, 1.6], color="black", lw=2)
ax.plot([5, 5], [0.4, 1.6], color="black", lw=2)
ax.add_patch(Polygon([[4.7, 0.4], [5.3, 0.4], [5, 0.9]], closed=True,
                     facecolor="black"))
ax.add_patch(Ellipse((3.6, 2.35), 2.2, 1.5, facecolor="black"))
ax.add_patch(Ellipse((7.9, 2.15), 0.9, 0.65, facecolor="black"))
ax.plot([5, 5], [1.6, 3.6], color="black", lw=1, ls=(0, (4, 3)))
ax.text(3.6, 3.35, ar("بقعة كبيرة قريبة"), ha="center", fontsize=12)
ax.text(7.9, 3.05, ar("بقعة صغيرة بعيدة"), ha="center", fontsize=12)
ax.text(5, 3.75, ar("المركز"), ha="center", fontsize=12)
ax.text(5, 0.05, ar("توازن القيم كتوازن الأثقال حول نقطة الارتكاز"),
        ha="center", fontsize=13)
save(fig, "elements-pen-and-ink-rendering_fig2_balance.png")

# ---------------------------------------------------------------- fig 3
# Rhythm of values: even steps feel restful, uneven jumps do not.
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.6)
ax.axis("off")
rows = [
    ("إيقاع منتظم", [0.15, 0.45, 0.75]),
    ("قفزة كبيرة ثم صغيرة", [0.10, 0.85, 0.95]),
    ("قفزة صغيرة ثم كبيرة", [0.10, 0.25, 0.95]),
]
for r, (lab, vals) in enumerate(rows):
    y0 = 3.3 - r * 1.35
    ax.text(9.6, y0 + 0.45, ar(lab), ha="right", va="center", fontsize=12)
    for i, v in enumerate(vals):
        x0 = 0.5 + i * 2.2
        ax.add_patch(Rectangle((x0, y0), 1.8, 0.9, facecolor=str(v),
                               ec="black", lw=1))
ax.text(5, 4.35, ar("إيقاع القيم خطوات متساوية من الفاتح إلى الداكن"),
        ha="center", fontsize=14)
save(fig, "elements-pen-and-ink-rendering_fig3_rhythm.png")

# ---------------------------------------------------------------- fig 4
# Chromatic scale: yellow nearest white, blue nearest black, red midway.
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4)
ax.axis("off")
colors = ["#f7e017", "#f08a00", "#d21f26", "#7a3fa0", "#1f4fa0"]
names = ["أصفر", "برتقالي", "أحمر", "بنفسجي", "أزرق"]
grad = np.linspace(0, 1, 300).reshape(1, -1)
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list("chromatic", colors)
ax.imshow(grad, extent=(0.5, 9.5, 2.0, 2.9), aspect="auto", cmap=cmap)
for i, (c, name) in enumerate(zip(colors, names)):
    x = 0.5 + (i + 0.5) * 9.0 / 5
    ax.plot([x, x], [1.55, 1.95], color="black", lw=1)
    ax.text(x, 1.25, ar(name), ha="center", va="top", fontsize=12)
ax.text(5, 3.6, ar("السلم اللوني من الأصفر إلى الأزرق"),
        ha="center", fontsize=15)
ax.text(5, 0.45, ar("الأصفر أقرب إلى الأبيض والأزرق أقرب إلى الأسود"),
        ha="center", fontsize=12)
ax.text(5, 0.02, ar("والأحمر في المنتصف بينهما"), ha="center", fontsize=11)
save(fig, "elements-pen-and-ink-rendering_fig4_chromatic.png")

# ---------------------------------------------------------------- fig 5
# Figure proportion: the head is the unit; the standard figure is
# eight heads high.
fig, ax = plt.subplots(figsize=(6.5, 8))
ax.set_xlim(0, 7)
ax.set_ylim(-0.7, 9.4)
ax.axis("off")
# simple standing figure, exactly eight head-units tall (y 0 to 8)
ax.add_patch(Ellipse((3.5, 7.5), 0.9, 1.0, fill=False, ec="black", lw=1.6))
ax.plot([3.5, 3.5], [7.0, 4.5], color="black", lw=1.6)          # torso
ax.plot([3.5, 2.3], [6.7, 5.4], color="black", lw=1.4)          # left arm
ax.plot([3.5, 4.7], [6.7, 5.4], color="black", lw=1.4)          # right arm
ax.plot([3.5, 3.0], [4.5, 2.2], color="black", lw=1.6)          # left leg
ax.plot([3.5, 4.0], [4.5, 2.2], color="black", lw=1.6)          # right leg
ax.plot([3.0, 2.9], [2.2, 0.0], color="black", lw=1.6)
ax.plot([4.0, 4.1], [2.2, 0.0], color="black", lw=1.6)
# head-unit divisions on the left
for k in range(9):
    y = float(k)
    ax.plot([1.3, 1.9], [y, y], color="black", lw=1)
    if k < 8:
        ax.text(1.1, y + 0.5, str(k + 1), ha="center", va="center",
                fontsize=11)
ax.text(3.5, 9.15, ar("الرأس وحدة القياس"), ha="center", fontsize=14)
ax.text(5.9, 4.0, ar("ثمانية رؤوس"), ha="center", fontsize=12, rotation=90,
        va="center")
ax.text(3.5, -0.5, ar("الجسم القياسي ثمانية رؤوس والمرأة سبعة ونصف"),
        ha="center", fontsize=11)
save(fig, "elements-pen-and-ink-rendering_fig5_proportion.png")

# ---------------------------------------------------------------- fig 6
# The cast cube: three tones on three faces, plus a cast shadow.
# Light face, half tone face, shade face; the cast shadow is darker
# than the shaded side.
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.4)
ax.axis("off")
# ground line and cast shadow
ax.plot([0.5, 9.5], [0.45, 0.45], color="black", lw=1.2)
ax.add_patch(Ellipse((6.3, 0.62), 4.2, 0.45, facecolor="0.25"))
# cube vertices: top (5, 5.3), left (3, 4.2), right (7, 4.2), centre (5, 3.1)
# left face: (3, 4.2), (5, 3.1), (5, 0.9), (3, 2.0)  -- half tone
# right face: (5, 3.1), (7, 4.2), (7, 2.0), (5, 0.9) -- shade
# top face: (3, 4.2), (5, 5.3), (7, 4.2), (5, 3.1)   -- light
ax.add_patch(Polygon([[3.0, 4.2], [5.0, 3.1], [5.0, 0.9], [3.0, 2.0]],
                     closed=True, facecolor="0.55", ec="black", lw=1.5))
ax.add_patch(Polygon([[5.0, 3.1], [7.0, 4.2], [7.0, 2.0], [5.0, 0.9]],
                     closed=True, facecolor="0.18", ec="black", lw=1.5))
ax.add_patch(Polygon([[3.0, 4.2], [5.0, 5.3], [7.0, 4.2], [5.0, 3.1]],
                     closed=True, facecolor="0.92", ec="black", lw=1.5))
ax.text(5.0, 5.75, ar("نور"), ha="center", fontsize=13)
ax.text(4.0, 2.5, ar("نصف درجة"), ha="center", fontsize=11)
ax.text(6.4, 2.5, ar("ظل"), ha="center", fontsize=12, color="white")
ax.text(9.15, 0.62, ar("ظل ساقط"), ha="center", fontsize=11)
ax.text(5, 6.25, ar("المكعب ثلاث قيم والظل الساقط أغمق من الجانب المظلل"),
        ha="center", fontsize=13)
save(fig, "elements-pen-and-ink-rendering_fig6_cube.png")

print("OK: 6 figures")
