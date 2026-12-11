#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nicholson & Fielding (1820) - Practice of Drawing and Painting Landscape
from Nature, in Water Colours: 6 demo figures.

Rules embodied: horizon line / centre / vanishing point (R1-R6), measuring
in perspective and the square, cube, gable (R7-R10), reflections still and
moving water (R11-R12), aerial perspective and keeping (R13-R16), refraction,
incidental light and chiaroscuro, accidents (R17-R19), copying masters,
three-mass composition, low station (R20-R23), sketching from nature:
station, framing, foreground line (R24-R28), large-scale sketching,
mountains, buildings, field sketch, separate studies, principal light,
broad shadow, detail (R29-R36), licence and composition (R37-R38),
wash trial and working the whole picture together (R39-R40).
Local/broken colour, the four colouring processes, lights by removal and
mounting are Knowledge-section material in §(ب), embodied in figs 5-6.

Runs with matplotlib + arabic_reshaper + python-bidi only; writes 6 PNGs
into figures/ next to this file. Exits 0 on success.
"""
import glob
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse, Rectangle, FancyArrowPatch
from matplotlib.font_manager import FontProperties

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# ---- Arabic text -----------------------------------------------------------
_cands = sorted(glob.glob("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"))
FONT = FontProperties(fname=_cands[0]) if _cands else FontProperties()


def ar(text):
    """Shape + reorder Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=11, color="#2b2118", ha="center", va="center",
      weight="normal"):
    ax.text(x, y, ar(text), fontproperties=FONT, fontsize=size, color=color,
            ha=ha, va=va, weight=weight)


INK = "#2b2118"
SKY = "#bcd3e2"
HILL_FAR = "#9db3a8"
HILL_MID = "#6f8f6a"
HILL_NEAR = "#4a6b3f"
WARM = "#b06a3b"
GREY = "#7d7d7d"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote %s (%d bytes)" % (name, os.path.getsize(path)))


def landscape_base(ax):
    """Sky + three grounds shared by the wash-stage figure."""
    ax.add_patch(Rectangle((0, 6.2), 10, 3.8, fc="#cfe0ea", ec="none"))
    ax.add_patch(Polygon([(0, 6.2), (10, 6.2), (10, 5.2), (7, 5.9), (4, 5.4),
                          (0, 5.8)], closed=True, fc="#a8bfc4", ec="none"))
    ax.add_patch(Polygon([(0, 5.2), (10, 5.2), (10, 3.4), (6, 4.2), (2, 3.8),
                          (0, 4.4)], closed=True, fc="#8aa07e", ec="none"))
    ax.add_patch(Polygon([(0, 3.4), (10, 3.4), (10, 0), (0, 0)], closed=True,
                         fc="#7a8a5e", ec="none"))


# ---- Fig 1: linear perspective --------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.axis("off")
T(ax, 5, 6.25, "الشكل 1 - المنظور الخطي: خط الأفق ونقطة التلاشي", size=13, weight="bold")
# horizon line
ax.plot([0.3, 9.7], [3.6, 3.6], color="#a33", lw=1.6, ls="--")
T(ax, 9.55, 3.85, "خط الأفق", size=10, color="#a33")
# centre of picture C
ax.plot([5.0], [3.6], marker="o", ms=7, color="#a33")
T(ax, 5.0, 3.95, "مركز الصورة", size=10, color="#a33")
# vanishing point on horizon (right)
ax.plot([8.6], [3.6], marker="x", ms=10, color="#a33", mew=2)
T(ax, 8.6, 3.95, "نقطة التلاشي", size=10, color="#a33")
# ground line
ax.plot([0.3, 9.7], [0.7, 0.7], color=INK, lw=1.4)
T(ax, 9.55, 0.45, "خط الأرض", size=10)
# house: front face + receding side to VP, gable by diagonals
front = Polygon([(2.2, 0.7), (4.6, 0.7), (4.6, 2.6), (2.2, 2.6)], closed=True,
                fc="#e8dcc8", ec=INK, lw=1.6)
ax.add_patch(front)
ax.plot([4.6, 8.6], [2.6, 3.6], color=INK, lw=1.2, ls=":")
ax.plot([4.6, 8.6], [0.7, 3.6], color=INK, lw=1.2, ls=":")
ax.plot([2.2, 5.0], [2.6, 3.6], color=INK, lw=1.2, ls=":")
# receding side face
ax.add_patch(Polygon([(4.6, 0.7), (6.4, 1.35), (6.4, 2.75), (4.6, 2.6)],
                     closed=True, fc="#cbb894", ec=INK, lw=1.4))
# roof
ax.add_patch(Polygon([(2.2, 2.6), (4.6, 2.6), (6.4, 2.75), (4.0, 3.6),
                      (2.2, 3.35)], closed=True, fc="#9a6a4a", ec=INK, lw=1.4))
# gable point by diagonals of the end face
ax.plot([2.2, 4.6], [0.7, 2.6], color="#888", lw=0.8, ls=":")
ax.plot([4.6, 2.2], [0.7, 2.6], color="#888", lw=0.8, ls=":")
ax.plot([3.4], [1.65], marker="o", ms=4, color="#888")
T(ax, 3.4, 1.0, "مركز الواجهة", size=9, color="#666")
# windows diminishing
for x0, w in [(2.5, 0.45), (3.35, 0.4), (4.05, 0.32)]:
    ax.add_patch(Rectangle((x0, 1.3), w, 0.7, fc="#5a7a9a", ec=INK, lw=1))
# distance point note
ax.annotate("", xy=(8.6, 3.6), xytext=(5.0, 3.6),
            arrowprops=dict(arrowstyle="<->", color="#a33", lw=1))
T(ax, 6.8, 3.3, "مسافة العين لا تقل عن طول الصورة", size=9, color="#a33")
T(ax, 5, 0.05, "الخطوط المتوازية تلتقي في نقطة التلاشي على خط الأفق", size=10)
save(fig, "fig1_linear_perspective.png")

# ---- Fig 2: aerial perspective --------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.axis("off")
T(ax, 5, 6.25, "الشكل 2 - المنظور الهوائي: البعد يخفّف اللون والتفاصيل", size=13, weight="bold")
ax.add_patch(Rectangle((0, 0), 10, 6, fc="#dfe9ee", ec="none"))
# far hill: pale, blue-grey, no detail
ax.add_patch(Polygon([(0, 3.2), (3, 4.6), (6, 3.9), (10, 4.4), (10, 0), (0, 0)],
                     closed=True, fc="#b9c9cd", ec="none"))
T(ax, 5, 4.7, "بعيد: شاحب أزرق، بلا تفاصيل", size=10, color="#5a6a72")
# middle hill: greener, some detail
ax.add_patch(Polygon([(0, 2.2), (2.5, 3.3), (5.5, 2.7), (8, 3.1), (10, 2.6),
                      (10, 0), (0, 0)], closed=True, fc="#8aa88f", ec="none"))
ax.plot([1.2, 1.2], [2.2, 3.0], color="#5d7a5e", lw=2)
ax.plot([7.6, 7.6], [2.6, 3.05], color="#5d7a5e", lw=2)
T(ax, 5, 3.35, "وسط: أخضر أبهت، تفاصيل قليلة", size=10, color="#3f5a44")
# near ground: strong warm colour, full detail
ax.add_patch(Polygon([(0, 1.2), (3, 1.7), (6, 1.3), (10, 1.6), (10, 1.0), (0, 1.0)],
                     closed=True, fc="#5d7a3f", ec="none"))
rng = np.random.default_rng(3)
for x in rng.uniform(0.5, 9.5, 26):
    y = 0.4 + 0.9 * rng.random()
    ax.plot([x, x], [y, y + 0.35], color="#3d5228", lw=2)
ax.plot([0.8, 0.8], [0, 1.5], color="#4a3220", lw=4)
ax.add_patch(Circle((0.8, 1.9), 0.55, fc="#4a6b2f", ec=INK, lw=1))
ax.text(5, 1.22, ar("قريب: لون محلي قوي دافئ، تفاصيل كاملة"), fontproperties=FONT,
        fontsize=10, color="#eef3e6", ha="center", va="center",
        bbox=dict(facecolor="#5d7a3f", edgecolor="none", alpha=0.9, pad=2))
T(ax, 5, 0.45, "العين تحكم على البعد بقوة اللون ووضوح الأجزاء لا بالحجم وحده", size=10)
save(fig, "fig2_aerial_perspective.png")

# ---- Fig 3: light and shadow breadths --------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 5.5))
for a in axes:
    a.set_xlim(0, 10); a.set_ylim(0, 7); a.axis("off")
# left: beginner - light scattered everywhere
a = axes[0]
T(a, 5, 6.6, "مبتدئ: ضوء مبعثر في كل موضع", size=11, weight="bold")
a.add_patch(Rectangle((0, 0), 10, 6.2, fc="#f2ead8", ec="none"))
for (x, y, w, h) in [(0.7, 3.4, 2.2, 2.4), (3.6, 3.0, 2.4, 2.8), (6.6, 3.6, 2.6, 2.2)]:
    a.add_patch(Rectangle((x, y), w, h, fc="#e8dcc0", ec=INK, lw=1.2))
    a.add_patch(Rectangle((x + w * 0.55, y), w * 0.45, h, fc="#8a7a5e", ec="none"))
a.add_patch(Polygon([(0, 3.0), (10, 3.0), (10, 0), (0, 0)], closed=True,
                    fc="#cbb98f", ec="none"))
for x in [1.5, 4.5, 7.5]:
    a.add_patch(Circle((x, 1.2), 0.55, fc="#f7efdc", ec=INK, lw=1))
T(a, 5, 0.35, "كل شيء له ضوؤه وظله وحده - بلا أثر عام", size=10)
# right: correct - one principal light, broad shadow
a = axes[1]
T(a, 5, 6.6, "صحيح: ضوء رئيس واحد وظل عريض", size=11, weight="bold")
a.add_patch(Rectangle((0, 0), 10, 6.2, fc="#d8cbb2", ec="none"))
a.add_patch(Polygon([(0, 6.2), (4.2, 6.2), (5.6, 3.4), (3.4, 0), (0, 0)],
                    closed=True, fc="#8a7a5e", ec="none"))
a.add_patch(Polygon([(0, 3.4), (3.6, 3.0), (3.6, 5.8), (0.7, 5.8)],
                    closed=True, fc="#f7efdc", ec=INK, lw=1.2))
T(a, 2.1, 4.4, "الضوء الرئيس", size=10)
a.add_patch(Rectangle((6.4, 3.2), 2.6, 2.6, fc="#6a5a44", ec=INK, lw=1.2))
a.add_patch(Rectangle((6.4, 3.2), 0.7, 2.6, fc="#f7efdc", ec="none"))
T(a, 7.7, 4.5, "ضوء ثانوي", size=9, color="#f7efdc")
a.add_patch(Polygon([(0, 2.6), (10, 2.6), (10, 0), (0, 0)], closed=True,
                    fc="#7a6a4e", ec="none"))
a.add_patch(Ellipse((2.2, 1.1), 3.4, 1.0, fc="#f2e6cc", ec="none"))
T(a, 5, 0.35, "الظل عريض غير مقطّع، والضوء الثانوي أصغر وأخفت", size=10)
fig.tight_layout()
save(fig, "fig3_light_and_shadow.png")

# ---- Fig 4: reflections -----------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 5.5))
for a in axes:
    a.set_xlim(0, 10); a.set_ylim(0, 7); a.axis("off")
# left: still water
a = axes[0]
T(a, 5, 6.6, "ماء ساكن: انعكاس مقلوب مساوٍ", size=11, weight="bold")
a.add_patch(Rectangle((0, 3.5), 10, 2.7, fc="#cfe0ea", ec="none"))
a.add_patch(Rectangle((0, 0), 10, 3.5, fc="#8fb0c4", ec="none"))
a.plot([0, 10], [3.5, 3.5], color=INK, lw=1.6)
a.add_patch(Rectangle((4.2, 3.5), 1.6, 2.2, fc="#e8dcc8", ec=INK, lw=1.4))
a.add_patch(Polygon([(4.0, 5.7), (5.0, 6.4), (6.0, 5.7)], closed=True,
                    fc="#9a6a4a", ec=INK, lw=1.2))
a.add_patch(Rectangle((4.2, 1.3), 1.6, 2.2, fc="#c9bda6", ec=INK, lw=1,
                      alpha=0.75))
a.add_patch(Polygon([(4.0, 1.3), (5.0, 0.6), (6.0, 1.3)], closed=True,
                    fc="#8a6a52", ec=INK, lw=1, alpha=0.75))
a.annotate("", xy=(5.0, 3.5), xytext=(5.0, 5.7),
           arrowprops=dict(arrowstyle="<->", color=INK, lw=1))
T(a, 5.0, 5.0, "", size=9)
T(a, 8.2, 5.2, "الارتفاع", size=9)
T(a, 8.2, 2.2, "الانعكاس نفسه", size=9)
T(a, 5, 0.35, "زاوية السقوط تساوي زاوية الانعكاس", size=10)
# right: moving water - reflection stretched toward viewer
a = axes[1]
T(a, 5, 6.6, "ماء متحرك: الانعكاس ممتد نحو الناظر", size=11, weight="bold")
a.add_patch(Rectangle((0, 3.5), 10, 2.7, fc="#cfe0ea", ec="none"))
a.add_patch(Rectangle((0, 0), 10, 3.5, fc="#8fb0c4", ec="none"))
a.plot([0, 10], [3.5, 3.5], color=INK, lw=1.6)
a.add_patch(Rectangle((4.2, 3.5), 1.6, 2.2, fc="#e8dcc8", ec=INK, lw=1.4))
a.add_patch(Polygon([(4.0, 5.7), (5.0, 6.4), (6.0, 5.7)], closed=True,
                    fc="#9a6a4a", ec=INK, lw=1.2))
rng = np.random.default_rng(5)
y = 3.3
while y > 0.15:
    w = 1.6 + (3.3 - y) * 0.9
    a.add_patch(Rectangle((5.0 - w / 2, y - 0.14), w, 0.26,
                          fc="#e8dcc8", ec="none", alpha=0.75))
    y -= 0.42
T(a, 5, 0.35, "كل موجة محدّبة تعكس من نقطة - فيمتد الانعكاس", size=10)
fig.tight_layout()
save(fig, "fig4_reflections.png")

# ---- Fig 5: colour triangle + neutral tint ----------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.axis("off")
T(ax, 5, 6.25, "الشكل 5 - مثلث الألوان الأولية واللون المحايد", size=13, weight="bold")
# triangle vertices: red top, blue bottom-left, yellow bottom-right
verts = {"red": (5.0, 4.9), "blue": (2.4, 1.6), "yellow": (7.6, 1.6)}
ax.add_patch(Polygon([verts["red"], verts["blue"], verts["yellow"]],
                     closed=True, fc="none", ec=INK, lw=1.6))
for name, (x, y), col, lab in [
        ("red", verts["red"], "#c0392b", "أحمر"),
        ("blue", verts["blue"], "#2e6da4", "أزرق"),
        ("yellow", verts["yellow"], "#d4a017", "أصفر")]:
    ax.add_patch(Circle((x, y), 0.55, fc=col, ec=INK, lw=1.4))
    T(ax, x, y, lab, size=10, color="white", weight="bold")
# compounds at midpoints
mids = {"purple": ((5.0 + 2.4) / 2, (4.9 + 1.6) / 2, "#7d3c98", "بنفسجي"),
        "orange": ((5.0 + 7.6) / 2, (4.9 + 1.6) / 2, "#e67e22", "برتقالي"),
        "green": ((2.4 + 7.6) / 2, 1.6, "#4a7a3a", "أخضر")}
for name, (x, y, col, lab) in mids.items():
    ax.add_patch(Circle((x, y), 0.45, fc=col, ec=INK, lw=1.2))
    T(ax, x, y, lab, size=9, color="white", weight="bold")
# centre: broken colour
ax.add_patch(Circle((5.0, 3.05), 0.5, fc="#8a7d6b", ec=INK, lw=1.4))
T(ax, 5.0, 2.35, "مكسور: رمادي أو بنّي", size=9)
T(ax, 5.0, 0.95, "أوليان معًا يتناغمان؛ الأولي مع المركّب المقابل يتكسّر", size=10)
T(ax, 5.0, 0.5, "اللون المحايد: نيلي وأحمر هندي، وهو الأفضل، بلا لَكّ سريع الزوال", size=10)
T(ax, 5.0, 0.05, "الألوان الدافئة في الأضواء تسود؛ والباردة بين الضوء والظل", size=10)
save(fig, "fig5_colour_triangle.png")

# ---- Fig 6: four colouring stages -------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
titles = ["المرحلة 1 - غسلة رمادية عامة",
          "المرحلة 2 - تكرار الغسلة وتقوية الظلال",
          "المرحلة 3 - التلوين بالألوان المحلية",
          "المرحلة 4 - اللمسات الأخيرة والمقدمة"]
for i, a in enumerate(axes.flat):
    a.set_xlim(0, 10); a.set_ylim(0, 10); a.axis("off")
    T(a, 5, 9.6, titles[i], size=11, weight="bold")
    # sky
    a.add_patch(Rectangle((0, 6.2), 10, 3.2, fc="#e8eef2", ec="none"))
    a.add_patch(Polygon([(0, 6.2), (10, 6.2), (10, 5.2), (7, 5.9), (4, 5.4),
                         (0, 5.8)], closed=True, fc="#c9d4d8", ec="none"))
    a.add_patch(Polygon([(0, 5.2), (10, 5.2), (10, 3.4), (6, 4.2), (2, 3.8),
                         (0, 4.4)], closed=True, fc="#b7c2b4", ec="none"))
    a.add_patch(Polygon([(0, 3.4), (10, 3.4), (10, 0), (0, 0)], closed=True,
                        fc="#b0b09a", ec="none"))
    # house + tree silhouettes
    a.add_patch(Rectangle((6.4, 3.6), 2.2, 1.6, fc="#c9c2b2", ec=INK, lw=1))
    a.add_patch(Polygon([(6.2, 5.2), (7.5, 6.1), (8.8, 5.2)], closed=True,
                        fc="#a89a88", ec=INK, lw=1))
    a.plot([1.6, 1.6], [2.6, 5.6], color="#8a7a68", lw=3)
    a.add_patch(Circle((1.6, 6.0), 1.1, fc="#a8b39a", ec=INK, lw=1))
    if i >= 1:
        # second grey wash: shadows deepened
        a.add_patch(Polygon([(0, 5.2), (10, 5.2), (10, 3.4), (6, 4.2), (2, 3.8),
                             (0, 4.4)], closed=True, fc="#93a08c", ec="none",
                            alpha=0.8))
        a.add_patch(Polygon([(0, 3.4), (10, 3.4), (10, 0), (0, 0)], closed=True,
                            fc="#8f8a70", ec="none", alpha=0.8))
        a.add_patch(Rectangle((6.4, 3.6), 2.2, 1.6, fc="#9a9382", ec=INK, lw=1))
    if i >= 2:
        # local colours
        a.add_patch(Rectangle((0, 6.2), 10, 3.2, fc="#bcd3e2", ec="none"))
        a.add_patch(Polygon([(0, 5.2), (10, 5.2), (10, 3.4), (6, 4.2), (2, 3.8),
                             (0, 4.4)], closed=True, fc="#7d9a6a", ec="none"))
        a.add_patch(Polygon([(0, 3.4), (10, 3.4), (10, 0), (0, 0)], closed=True,
                            fc="#8a7a4a", ec="none"))
        a.add_patch(Circle((1.6, 6.0), 1.1, fc="#4a7a3a", ec=INK, lw=1))
        a.add_patch(Rectangle((6.4, 3.6), 2.2, 1.6, fc="#d8c8a8", ec=INK, lw=1))
        a.add_patch(Polygon([(6.2, 5.2), (7.5, 6.1), (8.8, 5.2)], closed=True,
                            fc="#8a5a3a", ec=INK, lw=1))
    if i >= 3:
        # finishing touches: warm foreground, sharp lights
        rng = np.random.default_rng(11)
        for x in rng.uniform(0.4, 9.6, 30):
            y = 0.3 + 2.4 * rng.random()
            a.plot([x, x], [y, y + 0.3], color="#3d5228", lw=2)
        a.add_patch(Ellipse((4.5, 1.45), 3.6, 0.9, fc="#e8d9a8", ec="none"))
        a.add_patch(Circle((2.7, 6.6), 0.28, fc="#f7efdc", ec=INK, lw=0.8))
        a.add_patch(Circle((0.9, 5.4), 0.22, fc="#f7efdc", ec=INK, lw=0.8))
        a.text(5, 0.7, ar("تقدّم العمل كله معًا - لا جزء يُنهى قبل غيره"), fontproperties=FONT, fontsize=9, color="#2b2118", ha="center", va="center", bbox=dict(facecolor="white", alpha=0.9, edgecolor="none", boxstyle="round,pad=0.25"))
fig.tight_layout()
save(fig, "fig6_colouring_stages.png")

print("ALL FIGURES DONE")
