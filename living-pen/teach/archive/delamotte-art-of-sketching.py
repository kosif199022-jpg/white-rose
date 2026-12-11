#!/usr/bin/env python3
"""Demo for the Delamotte 'The Art of Sketching from Nature' lesson (1888).

Six figures, each an executable restatement of a principle from the book:
  fig1 - sky gradation: deep blue at the zenith, pale neutral at the
         horizon; three light cobalt washes, never one flat blue (Ch. II)
  fig2 - aerial perspective: distance pale blue-grey, foreground warm and
         strong; tint deepens gradually toward the spectator (Ch. II)
  fig3 - composition: horizon never at the half, principal subject about
         one-third across; light against dark, dark against light (Ch. V)
  fig4 - four trees, four touches: elm rounded masses, fir long narrow
         strokes, oak sharp angular strokes, willow delicate lines (Ch. III)
  fig5 - water: still water mirrors exactly (reversed tints), ruffled
         water breaks reflections into sky streaks; angle of incidence
         equals angle of reflection (Ch. VI)
  fig6 - table of tints: sixteen useful tints in four series of four,
         from a twelve-colour sketching box (Ch. VI, Table of Tints)

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Ellipse, Rectangle, Circle
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")
rng = np.random.default_rng(1888)


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=12, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontproperties=FONTB if bold else FONT,
            fontsize=size, color=color, ha=ha, va=va)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


# ---------------------------------------------------------------- fig1: sky
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); blank(ax)
for i in range(60):
    y0 = 2.2 + i * (6 - 2.2) / 60
    t = i / 59.0
    col = (0.62 - 0.45 * t, 0.72 - 0.35 * t, 0.92 - 0.28 * t)
    ax.add_patch(Rectangle((0, y0), 10, (6 - 2.2) / 60 + 0.02, facecolor=col, edgecolor="none"))
for cx, cy, s in [(2.0, 5.0, 1.6), (5.2, 4.6, 2.2), (8.0, 5.2, 1.4)]:
    ax.add_patch(Ellipse((cx, cy), s * 2.2, s * 0.55, facecolor="#f4ede0", edgecolor="none", alpha=0.9))
ax.add_patch(Polygon([(0, 2.2), (10, 2.2), (10, 0), (0, 0)], closed=True,
                     facecolor="#b9c4a8", edgecolor="none"))
ax.add_patch(Polygon([(0, 1.1), (3, 1.6), (6, 1.0), (10, 1.4), (10, 0), (0, 0)],
                     closed=True, facecolor="#7d8f66", edgecolor="none"))
T(ax, 5, 5.7, "السماء: أزرق عميق في الأعلى، شاحب محايد عند الأفق", size=14, bold=True, color="#1f2a44")
T(ax, 1.6, 3.0, "ثلاث غسلات خفيفة", size=11, color="#33415e")
T(ax, 8.4, 3.0, "لا سطح أزرق مسطح", size=11, color="#33415e")
save(fig, "delamotte-fig1-sky.png")

# ------------------------------------------------- fig2: aerial perspective
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); blank(ax)
ax.add_patch(Rectangle((0, 3.4), 10, 2.6, facecolor="#cdd9e8", edgecolor="none"))
ax.add_patch(Polygon([(0, 3.4), (10, 3.4), (10, 2.6), (0, 2.6)], closed=True,
                     facecolor="#a9bdd4", edgecolor="none"))
for k, (y0, y1, col) in enumerate([(2.6, 3.4, "#93a9c4"), (1.8, 2.6, "#7d9a78"),
                                  (1.0, 1.8, "#5f7f4e"), (0.0, 1.0, "#4a6338")]):
    ax.add_patch(Rectangle((0, y0), 10, y1 - y0, facecolor=col, edgecolor="none"))
for x, h, c in [(1.5, 1.2, "#6b7f95"), (4.0, 1.0, "#5d6f88"), (7.5, 1.3, "#54687f")]:
    ax.add_patch(Polygon([(x, 3.4), (x + 0.5, 3.4 + h), (x + 1.0, 3.4)], closed=True,
                         facecolor=c, edgecolor="none"))
for x in (2.2, 5.5, 8.6):
    ax.add_patch(Circle((x, 0.9), 0.55, facecolor="#3c5230", edgecolor="none"))
    ax.add_patch(Rectangle((x - 0.06, 0.1), 0.12, 0.7, facecolor="#4a3524", edgecolor="none"))
T(ax, 5, 5.6, "المنظور الجوي: البعيد شاحب أزرق، والقريب دافئ قوي", size=14, bold=True, color="#1f2a44")
T(ax, 2.0, 5.15, "البعيد يتراجع", size=11, color="#33415e")
T(ax, 8.0, 5.15, "الهواء يزرق البعيد", size=11, color="#33415e")
T(ax, 5, 0.45, "اللون يتعمق تدريجيا نحو المشاهد", size=11, color="#f4ede0")
save(fig, "delamotte-fig2-aerial.png")

# ------------------------------------------------------- fig3: composition
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); blank(ax)
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#f2ead8", edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 2.0, facecolor="#c9b489", edgecolor="none"))
ax.add_patch(Rectangle((0, 2.0), 10, 4.0, facecolor="#bcd0e8", edgecolor="none"))
ax.plot([0, 10], [3.0, 3.0], color="#c0392b", lw=1.2, ls=(0, (4, 3)))
ax.plot([10 / 3, 10 / 3], [0, 5.3], color="#c0392b", lw=1.2, ls=(0, (4, 3)))
ax.plot([20 / 3, 20 / 3], [0, 5.3], color="#c0392b", lw=1.2, ls=(0, (4, 3)))
ax.plot([0, 10], [2.0, 2.0], color="#c0392b", lw=1.2, ls=(0, (4, 3)))
# principal subject: dark tower at one-third, against light sky
ax.add_patch(Rectangle((2.9, 2.0), 0.9, 2.6, facecolor="#3a2f28", edgecolor="none"))
ax.add_patch(Polygon([(2.9, 4.6), (3.35, 5.2), (3.8, 4.6)], closed=True, facecolor="#3a2f28", edgecolor="none"))
# echo: smaller lighter tower at two-fifths on the other side
ax.add_patch(Rectangle((7.4, 2.0), 0.55, 1.5, facecolor="#7a6a58", edgecolor="none"))
ax.add_patch(Polygon([(7.4, 3.5), (7.68, 3.9), (7.95, 3.5)], closed=True, facecolor="#7a6a58", edgecolor="none"))
ax.add_patch(Circle((1.2, 1.0), 0.45, facecolor="#4a6338", edgecolor="none"))
ax.add_patch(Circle((8.8, 0.8), 0.6, facecolor="#4a6338", edgecolor="none"))
T(ax, 5, 5.65, "التكوين: الأفق ليس في المنتصف، والموضوع الرئيسي عند الثلث", size=13, bold=True, color="#1f2a44")
T(ax, 3.35, 1.55, "الموضوع الرئيسي", size=10, color="#3a2f28")
T(ax, 7.68, 1.55, "صدى أخف", size=10, color="#5d4f42")
T(ax, 1.2, 0.25, "فاتح على غامق", size=10, color="#2b2118")
T(ax, 8.8, 0.25, "غامق على فاتح", size=10, color="#2b2118")
save(fig, "delamotte-fig3-composition.png")

# ------------------------------------------------------------ fig4: trees
fig, axes = plt.subplots(1, 4, figsize=(9, 4.5))
fig.patch.set_facecolor("white")
labels = ["الدردار: كتل مستديرة", "الصنوبر: ضربات طويلة ضيقة",
          "البلوط: ضربات حادة زاويّة", "الصفصاف: خطوط رقيقة متدلية"]
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
# elm: rounded blobs
ax = axes[0]
for (x, y, r) in [(5, 7.5, 2.6), (3.2, 6.0, 1.9), (6.9, 6.0, 1.9), (5, 5.2, 2.2)]:
    ax.add_patch(Circle((x, y), r, facecolor="#5d7a45", edgecolor="none", alpha=0.85))
ax.plot([5, 5], [1, 5.5], color="#4a3524", lw=5)
ax.plot([5, 3.4], [4, 6.2], color="#4a3524", lw=2.5)
ax.plot([5, 6.6], [4, 6.2], color="#4a3524", lw=2.5)
# fir: long narrow strokes
ax = axes[1]
ax.plot([5, 5], [0.5, 9.5], color="#4a3524", lw=4)
for k, y in enumerate(np.linspace(8.6, 2.2, 9)):
    w = 0.6 + (8.6 - y) * 0.42
    ax.plot([5 - w, 5 + w], [y, y], color="#2f5233", lw=3.2, solid_capstyle="round")
    ax.plot([5 - w * 0.7, 5 + w * 0.7], [y - 0.25, y - 0.25], color="#3f6b3e", lw=2.2, solid_capstyle="round")
# oak: sharp angular masses
ax = axes[2]
ax.add_patch(Polygon([(5, 9.2), (2.2, 7.0), (3.4, 5.2), (2.0, 4.4), (4.2, 3.6),
                      (5.6, 4.6), (8.0, 4.2), (7.2, 6.4), (8.2, 7.4)],
                     closed=True, facecolor="#4e6b35", edgecolor="none"))
ax.plot([5, 5], [1, 4.2], color="#3d2c1e", lw=5)
ax.plot([5, 3.0], [3.5, 5.6], color="#3d2c1e", lw=2.5)
ax.plot([5, 7.2], [3.5, 5.4], color="#3d2c1e", lw=2.5)
ax.plot([3.0, 2.4], [5.6, 6.4], color="#3d2c1e", lw=1.8)
# willow: delicate drooping lines
ax = axes[3]
ax.plot([5, 5], [1, 5.0], color="#4a3524", lw=4)
for x0 in np.linspace(2.2, 7.8, 13):
    xs = np.linspace(x0, x0 + (5 - x0) * 0.25, 20)
    ax.plot(xs, 8.6 - np.linspace(0, 1, 20) ** 1.5 * 5.6, color="#6d8a4e", lw=1.1)
ax.add_patch(Ellipse((5, 8.2), 6.4, 1.6, facecolor="#7d9a5e", edgecolor="none", alpha=0.8))
for ax, lab in zip(axes, labels):
    T(ax, 5, 0.4, lab, size=10.5, bold=True)
fig.suptitle(ar("أربع شجرات، أربع لمسات مختلفة"), fontproperties=FONTB, fontsize=14, color="#1f2a44", y=0.98)
fig.tight_layout(rect=[0, 0.02, 1, 0.94])
save(fig, "delamotte-fig4-trees.png")

# ------------------------------------------------------------ fig5: water
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.5))
fig.patch.set_facecolor("white")
for ax in (ax1, ax2):
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); blank(ax)
# still water (left)
ax1.add_patch(Rectangle((0, 3.0), 10, 3.0, facecolor="#c8d8ea", edgecolor="none"))
ax1.add_patch(Rectangle((0, 0), 10, 3.0, facecolor="#a9c0d8", edgecolor="none"))
ax1.plot([0, 10], [3.0, 3.0], color="#5d6f88", lw=1.5)
ax1.add_patch(Polygon([(4.2, 3.0), (4.6, 5.3), (5.4, 5.3), (5.8, 3.0)], closed=True,
                      facecolor="#3a2f28", edgecolor="none"))
ax1.add_patch(Polygon([(4.2, 3.0), (4.6, 0.4), (5.4, 0.4), (5.8, 3.0)], closed=True,
                      facecolor="#3a2f28", edgecolor="none", alpha=0.55))
ax1.add_patch(Circle((2.0, 4.6), 0.8, facecolor="#4e6b35", edgecolor="none"))
ax1.add_patch(Ellipse((2.0, 1.4), 1.8, 0.5, facecolor="#4e6b35", edgecolor="none", alpha=0.55))
T(ax1, 5, 5.7, "ماء ساكن: مرآة معكوسة", size=12, bold=True, color="#1f2a44")
T(ax1, 5, 0.15, "الانعكاس بنفس العمق", size=10, color="#33415e")
# ruffled water (right)
ax2.add_patch(Rectangle((0, 3.0), 10, 3.0, facecolor="#c8d8ea", edgecolor="none"))
ax2.add_patch(Rectangle((0, 0), 10, 3.0, facecolor="#9fb6cf", edgecolor="none"))
ax2.plot([0, 10], [3.0, 3.0], color="#5d6f88", lw=1.5)
ax2.add_patch(Polygon([(4.2, 3.0), (4.6, 5.3), (5.4, 5.3), (5.8, 3.0)], closed=True,
                      facecolor="#3a2f28", edgecolor="none"))
for k, y in enumerate(np.linspace(2.6, 0.7, 7)):
    w = 0.8 + k * 0.35
    ax2.plot([5 - w, 5 + w], [y, y], color="#3a2f28", lw=2.2, alpha=0.6, solid_capstyle="round")
    ax2.plot([5 - w * 1.6, 5 + w * 1.6], [y - 0.18, y - 0.18], color="#dfe9f4", lw=2.0, alpha=0.9, solid_capstyle="round")
T(ax2, 5, 5.7, "ماء متموج: انعكاس مكسور", size=12, bold=True, color="#1f2a44")
T(ax2, 5, 0.15, "شرائط سماء بين الانعكاسات", size=10, color="#33415e")
fig.suptitle(ar("الماء: زاوية السقوط تساوي زاوية الانعكاس"), fontproperties=FONTB, fontsize=14, color="#1f2a44", y=1.0)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "delamotte-fig5-water.png")

# ------------------------------------------------------- fig6: table of tints
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
series = [
    ("سماوات", ["#8fa8c8", "#7d9cc0", "#93a3b8", "#6f8fb0"]),
    ("أوراق شجر", ["#7d9a6a", "#6b8f5e", "#8a9a4a", "#5f7f4e"]),
    ("مبانٍ", ["#b0785a", "#8a6a52", "#a8895a", "#7a6a72"]),
    ("مقدمة", ["#8a7a4a", "#9a7a42", "#7d6a3e", "#8a5f3e"]),
]
for r, (name, cols) in enumerate(series):
    y = 5.0 - r * 1.1
    T(ax, 9.4, y + 0.35, name, size=12, bold=True, ha="right")
    for c, col in enumerate(cols):
        x = 0.4 + c * 1.8
        ax.add_patch(Rectangle((x, y), 1.6, 0.7, facecolor=col, edgecolor="#555555", lw=0.6))
        T(ax, x + 0.8, y + 0.35, str(c + 1), size=11, color="white", bold=True)
T(ax, 5, 6.3, "جدول الدرجات: ست عشرة درجة في أربع سلاسل", size=14, bold=True, color="#1f2a44")
T(ax, 5, 0.45, "اللون الأول في كل خلطة هو الغالب، ثم يليه الثاني", size=11, color="#33415e")
save(fig, "delamotte-fig6-tints.png")

print("OK: 6 figures written")
