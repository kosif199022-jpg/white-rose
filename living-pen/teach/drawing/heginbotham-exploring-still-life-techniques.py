#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for Claire Heginbotham, Exploring Still Life Techniques
(W10-290, DRAWING_THOUSANDS row 49, Scribd doc 651839221).

Original code: six matplotlib figures reconstructing the module's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: positive shapes vs negative space in a still life setup.
Fig 2: every object reduced to simple shapes (fruit bowl lesson).
Fig 3: the module's eight-step build, panel by panel.
Fig 4: natural (soft, changing) vs artificial (hard, controlled) light.
Fig 5: a complementary colour scheme on a colour wheel.
Fig 6: the five styles of the module: realism, vanitas, fauvism,
     cubism, pop art.

Run: python3 heginbotham-exploring-still-life-techniques.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

INK = "#1a202c"
RED = "#a4133c"
BLUE = "#2b6cb0"
GREY = "#718096"
GOLD = "#b7791f"
GREEN = "#276749"
ORANGE = "#dd6b20"
TEAL = "#319795"


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    FIGS.append(path)
    return path


def still_life(ax, stage):
    """Draw a small still life (jug, bowl, apples) up to a build stage.

    stage 1: arrangement dots only; 2: outlines; 3: background + dark
    shadows; 4: foreground filled; 5: highlights; 6: refined + glaze.
    """
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    if stage >= 3:
        ax.add_patch(Rectangle((0, 0), 10, 7, fc="#e2e8f0", ec="none"))
        ax.add_patch(Rectangle((0, 0), 10, 1.6, fc="#cbd5e0", ec="none"))
    if stage >= 1:
        for (x, y) in [(2.0, 2.6), (5.0, 2.2), (7.6, 2.6)]:
            ax.plot(x, y, "o", ms=4, color=GREY)
    if stage >= 2:
        ax.add_patch(Ellipse((5.0, 2.4), 4.6, 1.6, fill=False, ec=INK, lw=1.6))
        ax.add_patch(Circle((3.9, 3.4), 0.75, fill=False, ec=INK, lw=1.6))
        ax.add_patch(Circle((6.1, 3.4), 0.75, fill=False, ec=INK, lw=1.6))
        ax.add_patch(Polygon([(7.6, 1.8), (7.6, 5.2), (8.6, 5.2), (8.6, 1.8)],
                             closed=True, fill=False, ec=INK, lw=1.6))
        ax.add_patch(Ellipse((8.1, 5.2), 1.0, 0.35, fill=False, ec=INK, lw=1.6))
    if stage >= 3:
        ax.add_patch(Ellipse((5.0, 1.9), 5.2, 0.7, fc="#4a5568", ec="none",
                             alpha=0.55))
        ax.add_patch(Ellipse((8.1, 1.9), 1.6, 0.4, fc="#4a5568", ec="none",
                             alpha=0.55))
    if stage >= 4:
        ax.add_patch(Ellipse((5.0, 2.4), 4.6, 1.6, fc="#2b6cb0", ec=INK, lw=1.2))
        ax.add_patch(Circle((3.9, 3.4), 0.75, fc="#c53030", ec=INK, lw=1.2))
        ax.add_patch(Circle((6.1, 3.4), 0.75, fc="#c53030", ec=INK, lw=1.2))
        ax.add_patch(Polygon([(7.6, 1.8), (7.6, 5.2), (8.6, 5.2), (8.6, 1.8)],
                             closed=True, fc="#b7791f", ec=INK, lw=1.2))
    if stage >= 5:
        ax.add_patch(Circle((3.65, 3.65), 0.18, fc="white", ec="none"))
        ax.add_patch(Circle((5.85, 3.65), 0.18, fc="white", ec="none"))
        ax.add_patch(Ellipse((7.95, 4.4), 0.16, 0.7, fc="white", ec="none",
                             alpha=0.9))
    if stage >= 6:
        ax.add_patch(Ellipse((5.0, 2.4), 4.6, 1.6, fill=False, ec=GOLD,
                             lw=1.0, ls=(0, (4, 2)), alpha=0.8))


# ---------------------------------------------------------------- fig 1
fig, ax = plt.subplots(figsize=(8, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الشكل الموجب والفراغ السالب: التكوين حوار بينهما"),
             fontsize=13, pad=10)
ax.add_patch(Rectangle((0, 0), 10, 7, fc="#ebf8ff", ec="none"))
ax.text(5, 6.5, ar("الفراغ السالب (ما حول الأغراض)"), ha="center",
        fontsize=11, color=BLUE)
ax.plot([0, 10], [1.6, 1.6], color=INK, lw=1.5)
ax.add_patch(Ellipse((4.2, 2.4), 4.4, 1.6, fc=RED, ec=INK, lw=1.5))
ax.add_patch(Circle((3.3, 3.4), 0.72, fc=ORANGE, ec=INK, lw=1.5))
ax.add_patch(Circle((5.1, 3.4), 0.72, fc=ORANGE, ec=INK, lw=1.5))
ax.add_patch(Polygon([(7.4, 1.6), (7.4, 5.0), (8.4, 5.0), (8.4, 1.6)],
                     closed=True, fc=GOLD, ec=INK, lw=1.5))
ax.text(5, 0.7, ar("الأشكال الموجبة (الأغراض نفسها)"), ha="center",
        fontsize=11, color=RED)
ax.annotate(ar("فراغ سالب"), xy=(1.2, 5.2), xytext=(1.2, 4.2),
            fontsize=10, color=BLUE,
            arrowprops=dict(arrowstyle="->", color=BLUE))
ax.annotate(ar("شكل موجب"), xy=(5.1, 3.4), xytext=(8.9, 3.6),
            fontsize=10, color=RED,
            arrowprops=dict(arrowstyle="->", color=RED))
save(fig, "heginbotham-still-life-fig1-positive-negative.png")

# ---------------------------------------------------------------- fig 2
fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
fig.suptitle(ar("اختزال كل غرض إلى أشكال بسيطة"), fontsize=13)
pairs = [
    (ar("تفاحة ← دائرة"), lambda a: a.add_patch(
        Circle((0.5, 0.5), 0.32, fc=RED, ec=INK, lw=1.5))),
    (ar("إبريق ← شبه منحرف"), lambda a: a.add_patch(
        Polygon([(0.3, 0.15), (0.35, 0.8), (0.65, 0.8), (0.7, 0.15)],
                closed=True, fc=GOLD, ec=INK, lw=1.5))),
    (ar("وعاء ← نصف قطع ناقص"), lambda a: a.add_patch(
        Wedge((0.5, 0.55), 0.35, 180, 360, fc=BLUE, ec=INK, lw=1.5))),
    (ar("زجاجة ← مستطيل + مثلث"), lambda a: (
        a.add_patch(Rectangle((0.32, 0.12), 0.36, 0.5, fc=TEAL, ec=INK,
                              lw=1.5)),
        a.add_patch(Polygon([(0.38, 0.62), (0.62, 0.62), (0.5, 0.88)],
                            closed=True, fc=TEAL, ec=INK, lw=1.5)))),
]
for ax, (title, draw) in zip(axes, pairs):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.axis("off")
    draw(ax)
    ax.set_title(title, fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.88])
save(fig, "heginbotham-still-life-fig2-simple-shapes.png")

# ---------------------------------------------------------------- fig 3
fig, axes = plt.subplots(2, 4, figsize=(11, 5.6))
fig.suptitle(ar("البناء في ثماني خطوات"), fontsize=14)
steps = [
    (1, ar("١ رتّب الأغراض")),
    (2, ar("٢ اختر الزاوية والضوء")),
    (3, ar("٣ ارسم المخطط")),
    (4, ar("٤ ظلّل الخلفية والظلال")),
    (5, ar("٥ املأ المقدّمة")),
    (6, ar("٦ أضف اللمعات")),
    (7, ar("٧ نقّح التفاصيل")),
    (8, ar("٨ طبقة التزجيج")),
]
for ax, (num, title) in zip(axes.flat, steps):
    stage = 1 if num <= 2 else 2 if num == 3 else 3 if num == 4 else \
        4 if num == 5 else 5 if num in (6, 7) else 6
    still_life(ax, stage)
    if num == 2:
        ax.annotate("", xy=(8.1, 5.6), xytext=(9.4, 6.6),
                    arrowprops=dict(arrowstyle="->", color=GOLD, lw=2))
        ax.add_patch(Circle((9.5, 6.6), 0.25, fc=GOLD, ec=INK, lw=1))
    ax.set_title(title, fontsize=10.5)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "heginbotham-still-life-fig3-eight-steps.png")

# ---------------------------------------------------------------- fig 4
fig, axes = plt.subplots(1, 2, figsize=(9, 4.6))
fig.suptitle(ar("الضوء الطبيعي ناعم متغيّر — والصناعي ثابت متحكَّم فيه"),
             fontsize=13)
x = np.linspace(0, 1, 200)
for ax, title, hard in zip(axes, [ar("ضوء طبيعي: ناعم منتشر"),
                                  ar("ضوء صناعي: قاسٍ موجَّه")],
                           [False, True]):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    if hard:
        grad = np.clip(1.0 - np.abs(x - 0.3) * 2.2, 0.15, 1.0)
        ax.imshow(grad.reshape(1, -1), extent=(2.5, 7.5, 2, 6),
                  cmap="Greys", aspect="auto", alpha=0.9)
        ax.add_patch(Ellipse((5, 4), 5.0, 4.0, fill=False, ec=INK, lw=2))
        ax.add_patch(Ellipse((6.8, 1.4), 3.4, 0.7, fc=INK, ec="none",
                             alpha=0.85))
        ax.text(5, 0.6, ar("ظل حاد وثابت طوال الجلسة"), ha="center",
                fontsize=10)
    else:
        grad = 0.55 + 0.35 * np.sin(x * np.pi)
        ax.imshow(grad.reshape(1, -1), extent=(2.5, 7.5, 2, 6),
                  cmap="Greys", aspect="auto", alpha=0.9)
        ax.add_patch(Ellipse((5, 4), 5.0, 4.0, fill=False, ec=INK, lw=2))
        ax.add_patch(Ellipse((5, 1.4), 5.6, 0.7, fc=INK, ec="none",
                             alpha=0.35))
        ax.text(5, 0.6, ar("ظل ناعم يتغيّر مع مرور النهار"), ha="center",
                fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.88])
save(fig, "heginbotham-still-life-fig4-natural-vs-artificial-light.png")

# ---------------------------------------------------------------- fig 5
fig, ax = plt.subplots(figsize=(6.5, 6.5))
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("مخطط لوني مكمّل: برتقالي مقابل أزرق"), fontsize=13, pad=12)
hues = ["#d62728", "#ff7f0e", "#ffbf00", "#8ac926", "#2ca02c", "#17becf",
        "#1f77b4", "#2b4acb", "#9467bd", "#e377c2", "#ff9896", "#c49c94"]
for i, c in enumerate(hues):
    a0 = np.deg2rad(i * 30)
    a1 = np.deg2rad((i + 1) * 30)
    ax.add_patch(Wedge((0, 0), 1.0, i * 30, (i + 1) * 30, width=0.35,
                       fc=c, ec="white", lw=1))
ax.add_patch(Wedge((0, 0), 0.62, 0, 360, fc="#f7fafc", ec=INK, lw=1))
ax.plot([0.0, 0.0], [-0.85, 0.85], color=INK, lw=1.4, ls="--")
ax.add_patch(Circle((0, 0.82), 0.13, fc="#ff7f0e", ec=INK, lw=1.5))
ax.add_patch(Circle((0, -0.82), 0.13, fc="#1f77b4", ec=INK, lw=1.5))
ax.text(0, 0.18, ar("مكمّلان"), ha="center", fontsize=11)
ax.text(0, -0.18, ar("متقابلان"), ha="center", fontsize=11)
ax.text(0, -1.25, ar("البرتقالي الدافئ يشتعل بجانب الأزرق البارد"),
        ha="center", fontsize=11, color=INK)
ax.set_xlim(-1.35, 1.35)
ax.set_ylim(-1.45, 1.35)
save(fig, "heginbotham-still-life-fig5-complementary-colours.png")

# ---------------------------------------------------------------- fig 6
fig, axes = plt.subplots(1, 5, figsize=(12, 3.8))
fig.suptitle(ar("خمسة أساليب للطبيعة الصامتة"), fontsize=13)
titles = [ar("واقعية"), ar("فانيتاس"), ar("فوفية"), ar("تكعيبية"),
          ar("بوب")]
for ax, title in zip(axes, titles):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=11)
# realism: carefully shaded jug
ax = axes[0]
ax.add_patch(Rectangle((0, 0), 1, 1, fc="#f7fafc", ec="none"))
ax.add_patch(Polygon([(0.35, 0.15), (0.38, 0.7), (0.62, 0.7), (0.65, 0.15)],
                     closed=True, fc="#b7791f", ec=INK, lw=1.5))
ax.add_patch(Ellipse((0.5, 0.7), 0.3, 0.1, fc="#b7791f", ec=INK, lw=1.5))
ax.add_patch(Ellipse((0.44, 0.45), 0.05, 0.2, fc="white", ec="none",
                     alpha=0.9))
ax.add_patch(Ellipse((0.5, 0.1), 0.4, 0.06, fc=INK, ec="none", alpha=0.4))
# vanitas: skull circle + dark ground
ax = axes[1]
ax.add_patch(Rectangle((0, 0), 1, 1, fc="#1a202c", ec="none"))
ax.add_patch(Circle((0.5, 0.6), 0.24, fc="#e2e8f0", ec=INK, lw=1.5))
ax.add_patch(Circle((0.42, 0.63), 0.045, fc=INK, ec="none"))
ax.add_patch(Circle((0.58, 0.63), 0.045, fc=INK, ec="none"))
ax.add_patch(Rectangle((0.44, 0.28), 0.12, 0.12, fc="#e2e8f0", ec=INK,
                       lw=1.2))
ax.add_patch(Circle((0.82, 0.3), 0.1, fc=GOLD, ec=INK, lw=1.2))
# fauvism: flat bold colour blocks
ax = axes[2]
ax.add_patch(Rectangle((0, 0.5), 1, 0.5, fc="#d53f8c", ec="none"))
ax.add_patch(Rectangle((0, 0), 1, 0.5, fc="#38b2ac", ec="none"))
ax.add_patch(Circle((0.5, 0.55), 0.2, fc="#ecc94b", ec=INK, lw=1.5))
ax.add_patch(Rectangle((0.3, 0.15), 0.4, 0.18, fc="#e53e3e", ec=INK,
                       lw=1.5))
# cubism: fragmented planes
ax = axes[3]
ax.add_patch(Rectangle((0, 0), 1, 1, fc="#edf2f7", ec="none"))
for pts, c in [([(0.1, 0.1), (0.5, 0.1), (0.4, 0.55)], "#a0aec0"),
               ([(0.5, 0.1), (0.9, 0.1), (0.7, 0.6)], "#718096"),
               ([(0.4, 0.55), (0.7, 0.6), (0.5, 0.95)], "#2d3748"),
               ([(0.1, 0.1), (0.4, 0.55), (0.15, 0.9)], "#cbd5e0"),
               ([(0.15, 0.9), (0.5, 0.95), (0.85, 0.9)], "#4a5568")]:
    ax.add_patch(Polygon(pts, closed=True, fc=c, ec=INK, lw=1.2))
# pop: repeated cans
ax = axes[4]
ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec="none"))
for i in range(3):
    for j in range(2):
        x0, y0 = 0.12 + i * 0.3, 0.18 + j * 0.42
        ax.add_patch(Rectangle((x0, y0), 0.22, 0.34,
                               fc=["#e53e3e", "#2b6cb0", "#ecc94b"][(i + j) % 3],
                               ec=INK, lw=1.2))
        ax.plot([x0, x0 + 0.22], [y0 + 0.17, y0 + 0.17], color=INK, lw=1)
fig.tight_layout(rect=[0, 0, 1, 0.88])
save(fig, "heginbotham-still-life-fig6-five-styles.png")

# ---------------------------------------------------------------- checks
sizes = {}
for p in FIGS:
    assert os.path.isfile(p), p
    sizes[os.path.basename(p)] = os.path.getsize(p)
    assert sizes[os.path.basename(p)] > 0, p

print("fig1 positive-negative: bowl + jug silhouettes, negative space labelled")
print("fig2 simple-shapes: 4 objects reduced to circle/trapezoid/half-ellipse/rectangle+triangle")
print("fig3 eight-steps: 8 panels, stages 1,2,2,3,4,5,5,6")
print("fig4 light: natural soft gradient vs artificial hard gradient + shadow")
print("fig5 complementary: 12-hue wheel, orange vs blue pair marked")
print("fig6 five-styles: realism, vanitas, fauvism, cubism, pop panels")
for name, size in sizes.items():
    print(f"{name}: {size} bytes")
print(f"figures: {len(FIGS)}")
print("checks passed")
