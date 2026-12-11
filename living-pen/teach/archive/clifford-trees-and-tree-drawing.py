#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on Edward C. Clifford,
"Trees and Tree Drawing" (6th edition), London: George Rowney & Co., 1909.

Original code: draws six tree-construction figures from the book's
rules, using only matplotlib + numpy + arabic_reshaper + python-bidi.
No image from the book is copied; every figure is a code reconstruction
of a procedure the book teaches.
Run:  python3 clifford-trees-and-tree-drawing.py
Exit 0 and writes 6 valid PNGs next to this script.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import numpy as np

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager


def ar(text):
    """Return `text` shaped for matplotlib (presentation forms + RTL order)."""
    return get_display(arabic_reshaper.reshape(text))


_AR_FONT = ("Noto Sans Arabic" if any(
    f.name == "Noto Sans Arabic"
    for f in font_manager.fontManager.ttflist) else "DejaVu Sans")
plt.rcParams["font.family"] = (
    [_AR_FONT, "DejaVu Sans"] if _AR_FONT != "DejaVu Sans" else "DejaVu Sans")

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    print("saved:", name, os.path.getsize(path), "bytes")


BROWN = "#7a4a2b"
DBROWN = "#4a2e1c"
GREEN = "#3d6b35"
LGREEN = "#7da05c"
DGREEN = "#2c4a26"
GREY = "#8a8a7a"
SKY = "#bcd6e8"


def ground(ax, y=0.8):
    ax.plot([0, 10], [y, y], color="#8a7a5a", lw=2.5)


def newfig(w=10, h=5.6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # True stem: one continuous straight trunk, whorls of branches.
    ax = axes[0]
    ax.plot([5, 5], [1, 9], color=DBROWN, lw=6, solid_capstyle="round")
    for frac in (0.25, 0.45, 0.62, 0.78):
        y = 1 + 8 * frac
        half = 3.2 * (1 - frac * 0.55)
        ax.plot([5, 5 - half], [y, y + 0.9], color=BROWN, lw=2.5)
        ax.plot([5, 5 + half], [y, y + 0.9], color=BROWN, lw=2.5)
        ax.add_patch(Circle((5 - half, y + 0.9), 0.28, color=GREEN, alpha=0.9))
        ax.add_patch(Circle((5 + half, y + 0.9), 0.28, color=GREEN, alpha=0.9))
    ax.add_patch(Ellipse((5, 9.4), 1.4, 0.8, color=GREEN, alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("ساق حقيقية: قطعة واحدة"), fontsize=13, pad=8)
    ax.text(5, 0.25, ar("مستقيمة مستمرة"), ha="center", fontsize=11)
    # False stem: zigzag succession of branches strung end to end.
    ax = axes[1]
    pts = [(5, 1), (5.5, 3), (4.6, 5), (5.4, 7), (5, 8.4)]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=DBROWN, lw=6, solid_capstyle="round",
            solid_joinstyle="round")
    for (x, y), side in zip(pts[1:], (1, -1, 1, -1)):
        ax.plot([x, x + side * 2.6], [y, y + 1.1], color=BROWN, lw=2.5)
        ax.add_patch(Circle((x + side * 2.6, y + 1.1), 0.28, color=LGREEN,
                            alpha=0.9))
    ax.add_patch(Ellipse((5, 8.9), 1.4, 0.8, color=LGREEN, alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("ساق كاذبة: فروع متتابعة"), fontsize=13, pad=8)
    ax.text(5, 0.25, ar("تردد طفيف عند كل عقدة"), ha="center", fontsize=11)
    fig.suptitle(ar("الساق الحقيقية والساق الكاذبة"), fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig1_true_false_stem.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, axes = plt.subplots(1, 4, figsize=(11, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    rng = np.random.default_rng(7)
    # Birch: white peeling bark, horizontal lenticels, dark base patches.
    ax = axes[0]
    ax.add_patch(Rectangle((3, 1), 4, 8, facecolor="#f2efe8",
                           edgecolor="#9a938a", lw=1))
    for y in (2.2, 3.6, 5.0, 6.4, 7.6):
        ax.plot([3.4, 6.6], [y, y], color="#3a3a3a", lw=2)
    ax.add_patch(Rectangle((3, 1), 4, 1.2, facecolor="#4a4038", lw=0))
    ax.add_patch(Rectangle((3, 8.2), 1.2, 0.8, facecolor="#4a4038", lw=0))
    ground(ax, 1)
    ax.set_title(ar("بتولا: أبيض متقشر"), fontsize=12, pad=8)
    # Oak: thick rough bark, deep vertical fissures.
    ax = axes[1]
    ax.add_patch(Rectangle((3, 1), 4, 8, facecolor="#6b4a2f",
                           edgecolor="#4a2e1c", lw=1))
    for x in (3.8, 4.8, 5.8, 6.6):
        ax.plot([x, x + rng.uniform(-0.3, 0.3)], [1.2, 8.8],
                color="#2e1c10", lw=2.5)
    ground(ax, 1)
    ax.set_title(ar("بلوط: شقوق عمودية"), fontsize=12, pad=8)
    # Plane: bark flaking off in patches, lighter bark beneath.
    ax = axes[2]
    ax.add_patch(Rectangle((3, 1), 4, 8, facecolor="#c9b896",
                           edgecolor="#8a7a5a", lw=1))
    for (x, y, w, h) in [(3.4, 6.5, 1.6, 1.2), (5.2, 4.6, 1.8, 1.4),
                         (3.6, 2.4, 1.5, 1.3), (5.4, 7.2, 1.3, 0.9)]:
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#8a7a5a",
                               edgecolor="#6b5a3a", lw=0.8))
    ground(ax, 1)
    ax.set_title(ar("دلب: بقع متقشرة"), fontsize=12, pad=8)
    # Sweet chestnut: deep fissures twisting round the stem like a screw.
    ax = axes[3]
    ax.add_patch(Rectangle((3, 1), 4, 8, facecolor="#7a5a38",
                           edgecolor="#4a2e1c", lw=1))
    for y0 in (1.6, 3.2, 4.8, 6.4, 8.0):
        xs = np.linspace(3, 7, 20)
        ys = y0 + 0.9 * np.sin((xs - 3) / 4 * np.pi)
        ax.plot(xs, ys, color="#2e1c10", lw=2.5)
    ground(ax, 1)
    ax.set_title(ar("كستناء: شقوق حلزونية"), fontsize=12, pad=8)
    fig.suptitle(ar("لحاء أربعة أنواع: اقرأ الشقوق لا اللون وحده"),
                 fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig2_bark_types.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, axes = plt.subplots(1, 5, figsize=(12, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # Simple oval leaf.
    ax = axes[0]
    ax.add_patch(Ellipse((5, 5.5), 4.5, 7, color=LGREEN, alpha=0.9, lw=0))
    ax.plot([5, 5], [1.5, 9], color=DGREEN, lw=2)
    ax.plot([5, 5], [0.6, 1.5], color=BROWN, lw=2.5)
    ax.set_title(ar("بسيطة بيضاوية"), fontsize=12, pad=8)
    # Lobed oak leaf.
    ax = axes[1]
    pts = [(5, 9.2), (6.8, 8.2), (6.0, 7.0), (7.6, 6.2), (6.2, 5.0),
           (7.4, 3.8), (5.8, 3.0), (6.2, 1.6), (5, 2.2), (3.8, 1.6),
           (4.2, 3.0), (2.6, 3.8), (3.8, 5.0), (2.4, 6.2), (4.0, 7.0),
           (3.2, 8.2)]
    ax.add_patch(Polygon(pts, closed=True, color=GREEN, alpha=0.9, lw=0))
    ax.plot([5, 5], [1.0, 9.2], color=DGREEN, lw=2)
    ax.set_title(ar("مفصصة كالبلوط"), fontsize=12, pad=8)
    # Compound ash leaf: stalk with opposite leaflet pairs + terminal.
    ax = axes[2]
    ax.plot([5, 5], [1.5, 9], color=DGREEN, lw=2)
    for y in (3.2, 5.0, 6.8):
        ax.add_patch(Ellipse((3.6, y), 2.4, 1.1, angle=35, color=GREEN,
                             alpha=0.9, lw=0))
        ax.add_patch(Ellipse((6.4, y), 2.4, 1.1, angle=-35, color=GREEN,
                             alpha=0.9, lw=0))
    ax.add_patch(Ellipse((5, 8.9), 2.2, 1.2, color=GREEN, alpha=0.9, lw=0))
    ax.set_title(ar("مركبة كالرماد"), fontsize=12, pad=8)
    # Horse chestnut: leaflets radiating from the stalk end.
    ax = axes[3]
    cx, cy = 5, 2.6
    for ang in (-70, -38, -12, 14, 40, 68):
        rad = np.radians(ang + 90)
        ex, ey = cx + 4.6 * np.cos(rad), cy + 5.6 * np.sin(rad)
        ax.plot([cx, ex], [cy, ey], color=DGREEN, lw=1.5)
        ax.add_patch(Ellipse(((cx + ex) / 2, (cy + ey) / 2), 1.7, 4.2,
                             angle=ang, color=LGREEN, alpha=0.9, lw=0))
    ax.plot([5, 5], [0.6, 2.6], color=BROWN, lw=2.5)
    ax.set_title(ar("مشعة كالكستناء"), fontsize=12, pad=8)
    # Pine needles in bundles of two.
    ax = axes[4]
    for bx in (3.4, 5.0, 6.6):
        for dx in (-0.9, -0.3, 0.3, 0.9):
            ax.plot([bx, bx + dx], [2.0, 8.6], color=DGREEN, lw=2)
        ax.add_patch(Circle((bx, 1.8), 0.35, color=BROWN, lw=0))
    ax.set_title(ar("إبر الصنوبر"), fontsize=12, pad=8)
    fig.suptitle(ar("شكل الورقة مفتاح ملمس الورق"), fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig3_leaf_shapes.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, axes = plt.subplots(1, 4, figsize=(12, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # Panel 1: spray life-size — twig with three leaves, fine detail.
    ax = axes[0]
    ax.plot([2, 8], [1.5, 8.5], color=BROWN, lw=3)
    for (x, y, ang) in [(3.6, 3.4, 40), (5.2, 5.4, -30), (6.6, 7.2, 25)]:
        ax.add_patch(Ellipse((x, y), 2.6, 4.0, angle=ang, color=LGREEN,
                             alpha=0.95, lw=0))
        ax.plot([x, x], [y - 1.8, y + 1.8], color=DGREEN, lw=1.5)
    ax.set_title(ar("غصين بالحجم الطبيعي"), fontsize=12, pad=8)
    # Panel 2: one branch, less detail.
    ax = axes[1]
    ax.plot([1.5, 8.5], [1.5, 7.5], color=BROWN, lw=4)
    for frac in (0.25, 0.5, 0.75):
        x = 1.5 + 7 * frac
        y = 1.5 + 6 * frac
        ax.plot([x, x - 2], [y, y + 2], color=BROWN, lw=2)
        ax.add_patch(Ellipse((x - 1.2, y + 2.6), 2.6, 1.6, color=LGREEN,
                             alpha=0.9, lw=0))
        ax.add_patch(Ellipse((x + 1.4, y + 1.2), 2.4, 1.5, color=GREEN,
                             alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("فرع واحد"), fontsize=12, pad=8)
    # Panel 3: group of branches.
    ax = axes[2]
    ax.plot([5, 5], [1, 4.5], color=DBROWN, lw=5)
    for (dx, dy) in [(-3.2, 3.4), (-1.4, 4.6), (1.4, 4.6), (3.2, 3.4)]:
        ax.plot([5, 5 + dx], [4.5, 4.5 + dy], color=BROWN, lw=3)
        ax.add_patch(Ellipse((5 + dx, 5.4 + dy), 3.0, 2.0, color=GREEN,
                             alpha=0.85, lw=0))
    ax.add_patch(Ellipse((5, 9.0), 3.4, 1.8, color=LGREEN, alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("مجموعة فروع"), fontsize=12, pad=8)
    # Panel 4: whole tree, small scale, masses only.
    ax = axes[3]
    ax.plot([5, 5], [1, 5], color=DBROWN, lw=5)
    ax.add_patch(Ellipse((5, 7.6), 7.0, 4.6, color=DGREEN, alpha=0.9, lw=0))
    ax.add_patch(Ellipse((3.2, 6.2), 3.2, 2.2, color=GREEN, alpha=0.9, lw=0))
    ax.add_patch(Ellipse((7.0, 6.4), 3.0, 2.0, color=LGREEN, alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("الشجرة كلها"), fontsize=12, pad=8)
    fig.suptitle(ar("التدرج: غصين ثم فرع ثم مجموعة ثم شجرة"),
                 fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig4_progressive_study.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # Birch: light-demanding — pale trunk, sparse light crown, small shadow.
    ax = axes[0]
    ax.add_patch(Rectangle((4.6, 1), 0.9, 7.5, facecolor="#f2efe8",
                           edgecolor="#9a938a", lw=1))
    ax.plot([5, 5], [1, 8.5], color="#9a938a", lw=1)
    for (cx, cy, rx, ry) in [(5, 8.6, 2.6, 1.4), (3.4, 7.4, 1.8, 1.1),
                             (6.6, 7.4, 1.8, 1.1)]:
        ax.add_patch(Ellipse((cx, cy), rx * 2, ry * 2, color=LGREEN,
                             alpha=0.55, lw=0))
    ax.add_patch(Ellipse((5, 1.0), 3.0, 0.5, color="#d8d2c2", lw=0))
    ground(ax, 1)
    ax.set_title(ar("بتولا: تطلب الضوء"), fontsize=13, pad=8)
    ax.text(5, 0.25, ar("ظل خفيف وقليل"), ha="center", fontsize=11)
    # Beech: shade-enduring — dense dark crown, smooth grey trunk, deep shadow.
    ax = axes[1]
    ax.add_patch(Rectangle((4.6, 1), 1.0, 6.0, facecolor="#8a8a80",
                           edgecolor="#6a6a60", lw=1))
    ax.add_patch(Ellipse((5, 8.0), 7.6, 4.4, color=DGREEN, alpha=0.95, lw=0))
    ax.add_patch(Ellipse((3.0, 6.6), 3.4, 2.2, color=GREEN, alpha=0.95, lw=0))
    ax.add_patch(Ellipse((7.0, 6.6), 3.4, 2.2, color=GREEN, alpha=0.95, lw=0))
    ax.add_patch(Ellipse((5, 1.0), 7.0, 0.9, color="#3a3a32", lw=0))
    ground(ax, 1)
    ax.set_title(ar("زان: يتحمل الظل"), fontsize=13, pad=8)
    ax.text(5, 0.25, ar("ظل كثيف لا ينمو تحته شيء"), ha="center",
            fontsize=11)
    fig.suptitle(ar("محبة الضوء ضد تحمل الظل"), fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig5_light_vs_shade.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, axes = plt.subplots(1, 4, figsize=(12, 5.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # Oak: mighty limbs at right angles, horizontal.
    ax = axes[0]
    ax.plot([5, 5], [1, 4.5], color=DBROWN, lw=6, solid_capstyle="round")
    for (dx, dy) in [(-3.6, 0.6), (3.6, 0.6), (-3.0, 2.2), (3.0, 2.2)]:
        ax.plot([5, 5 + dx], [4.5, 4.5 + dy], color=BROWN, lw=3.5)
        ax.add_patch(Ellipse((5 + dx, 5.4 + dy), 2.6, 1.6, color=GREEN,
                             alpha=0.9, lw=0))
    ax.add_patch(Ellipse((5, 8.6), 5.4, 2.2, color=DGREEN, alpha=0.9, lw=0))
    ground(ax, 1)
    ax.set_title(ar("بلوط: أفقي"), fontsize=12, pad=8)
    # Lombardy poplar: branches parallel to the stem, most vertical.
    ax = axes[1]
    ax.plot([5, 5], [1, 9], color=DBROWN, lw=5, solid_capstyle="round")
    for dx in (-1.6, -0.8, 0.8, 1.6):
        ax.plot([5, 5 + dx * 0.4], [3.5, 8.6], color=BROWN, lw=2.5)
    ax.add_patch(Ellipse((5, 7.6), 3.6, 4.6, color=LGREEN, alpha=0.85, lw=0))
    ground(ax, 1)
    ax.set_title(ar("حور لومباردي: عمودي"), fontsize=12, pad=8)
    # Weeping willow: branches rise then droop, spray hangs down.
    ax = axes[2]
    ax.plot([5, 5], [1, 6.5], color=DBROWN, lw=5, solid_capstyle="round")
    for dx in (-3.4, -1.8, 1.8, 3.4):
        xs = np.linspace(5, 5 + dx, 20)
        ys = 6.5 + 1.6 * np.sin(np.linspace(0, np.pi / 2, 20)) - \
            4.6 * (np.linspace(0, 1, 20) ** 2)
        ax.plot(xs, ys, color=BROWN, lw=2.5)
    ax.add_patch(Ellipse((5, 6.8), 7.6, 2.6, color=LGREEN, alpha=0.85, lw=0))
    ax.add_patch(Ellipse((5, 4.4), 6.4, 2.4, color=GREEN, alpha=0.7, lw=0))
    ground(ax, 1)
    ax.set_title(ar("صفصاف باكٍ: متدلٍ"), fontsize=12, pad=8)
    # Larch: branches leave at an obtuse angle, droop, then rise at tips.
    ax = axes[3]
    ax.plot([5, 5], [1, 9], color=DBROWN, lw=5, solid_capstyle="round")
    for frac in (0.3, 0.5, 0.68, 0.84):
        y = 1 + 8 * frac
        for side in (-1, 1):
            xs = np.array([5, 5 + side * 1.8, 5 + side * 3.0])
            ys = np.array([y, y - 1.0, y - 0.2])
            ax.plot(xs, ys, color=BROWN, lw=2.5)
            ax.add_patch(Circle((5 + side * 3.0, y - 0.2), 0.22,
                                color="#b0612e", lw=0))
    ax.add_patch(Polygon([(5, 9.6), (3.2, 6.0), (6.8, 6.0)], closed=True,
                         color="#5a8a3c", alpha=0.85, lw=0))
    ground(ax, 1)
    ax.set_title(ar("لاركس: هابط ثم صاعد"), fontsize=12, pad=8)
    fig.suptitle(ar("زاوية الفرع توقيع النوع"), fontsize=15, y=1.02)
    save(fig, "clifford-trees-and-tree-drawing_fig6_branch_angles.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    missing = [p for p in FIGS if not (os.path.exists(p)
                                       and os.path.getsize(p) > 0)]
    assert len(FIGS) == 6, f"expected 6 figures, got {len(FIGS)}"
    assert not missing, f"missing or empty figures: {missing}"
    print("CHECKS passed: 6 figures, exit 0")
