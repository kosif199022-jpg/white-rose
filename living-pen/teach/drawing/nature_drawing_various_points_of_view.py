#!/usr/bin/env python3
"""Living Pen demo: Nature Drawing from Various Points of View (W10-267).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: six viewpoints for studying one plant.
Fig 2: leaf shapes and leaf margins (classification by outline).
Fig 3: foreshortening of leaf and flower via circle, square, triangle.
Fig 4: composition - three centres, dominant mass, balance of forces.
Fig 5: seeds - milkweed pod, maple wing, dandelion plume.
Fig 6: decorative arrangement - trap frame and graduated areas.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

GREEN = "#2f7a3d"
LGREEN = "#7fb069"
STEM = "#4a7c2f"
DARK = "#1a202c"
GOLD = "#d9a441"
RED = "#b23a2e"
BLUE = "#3d6b8e"


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    ok = size > 1000 and im.std() > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


def leaf_shape(ax, cx, cy, length, width, kind="lance"):
    """Draw one simple leaf outline centred at (cx, cy), pointing up."""
    t = np.linspace(0, 2 * np.pi, 200)
    if kind == "linear":
        x = 0.18 * width * np.sin(t)
        y = 0.5 * length * np.cos(t)
    elif kind == "heart":
        x = width * np.sin(t) ** 3
        y = length * (0.9 * np.cos(t) - 0.35 * np.cos(2 * t)
                      - 0.15 * np.cos(3 * t) - 0.05 * np.cos(4 * t)) / 1.6
        y = -y
    elif kind == "round":
        x = 0.5 * width * np.sin(t)
        y = 0.5 * length * np.cos(t)
    else:  # lanceolate
        x = 0.5 * width * np.sin(t) * (1 - 0.25 * np.cos(t))
        y = 0.5 * length * np.cos(t)
    ax.plot(cx + x, cy + y, color=GREEN, lw=2)
    ax.plot([cx, cx], [cy - 0.5 * length, cy + 0.5 * length],
            color=STEM, lw=1.2)


def spray(ax, x0, y0, scale=1.0, color=GREEN):
    """Draw a clear stylised spray: one curved stem, three angled leaves, berries."""
    t = np.linspace(0, 1, 100)
    xs = x0 + (0.9 * scale) * np.sin(1.8 * t) + (0.5 * scale) * t
    ys = y0 + (7.0 * scale) * t
    ax.plot(xs, ys, color=STEM, lw=2.2)
    for frac, ang in ((0.30, -45), (0.55, 35), (0.78, -40)):
        i = int(frac * 99)
        ax.add_patch(Ellipse((xs[i], ys[i]), 1.1 * scale, 2.6 * scale,
                             angle=ang, facecolor="none", edgecolor=color, lw=2))
        dx = -np.sin(np.radians(ang))
        dy = np.cos(np.radians(ang))
        ax.plot([xs[i] - 1.1 * scale * dx, xs[i] + 1.1 * scale * dx],
                [ys[i] - 1.1 * scale * dy, ys[i] + 1.1 * scale * dy],
                color=STEM, lw=1.0)
    for dx, dy in ((0.1, 0.3), (0.6, -0.2), (0.9, 0.2)):
        ax.add_patch(Circle((xs[-1] + dx * scale, ys[-1] + dy * scale),
                            0.28 * scale, facecolor=RED, edgecolor="none"))


# ---------------- Fig 1: six viewpoints ----------------
def fig1():
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    fig.suptitle(ar("ست وجهات نظر لدراسة النبتة الواحدة"), fontsize=14)
    titles = ["خط النمو واللون", "الكتل والأحجام", "الصورة الظلية",
              "التقصير في الخط", "المفصل والتشريح", "عناصر الجمال"]
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # 1 growth line + colour
    ax = axes[0, 0]
    t = np.linspace(0, 1, 100)
    ax.plot(5 + 2.5 * np.sin(2.5 * t), 1 + 8 * t, color=STEM, lw=2.5)
    ax.add_patch(Circle((5 + 2.5 * np.sin(2.5), 9.3), 0.8, facecolor=GOLD, edgecolor="none"))
    for i, c in enumerate((GREEN, GOLD, RED, BLUE)):
        ax.add_patch(Rectangle((1.6 + i * 1.9, 0.7), 1.5, 0.9,
                               facecolor=c, edgecolor="white", lw=1.5))
    # 2 masses
    ax = axes[0, 1]
    ax.add_patch(Ellipse((3.2, 6.5), 3.4, 5.0, facecolor=LGREEN, alpha=0.7, edgecolor="none"))
    ax.add_patch(Ellipse((6.8, 4.0), 3.0, 4.2, facecolor=GREEN, alpha=0.7, edgecolor="none"))
    ax.add_patch(Circle((7.0, 8.0), 1.1, facecolor=GOLD, alpha=0.85, edgecolor="none"))
    ax.plot([5, 5], [0.8, 9.2], color=DARK, lw=1, ls="--")
    # 3 silhouette
    ax = axes[0, 2]
    leaf_shape(ax, 5, 5, 7.5, 4.2)
    ax.add_patch(Polygon([[5, 1.2], [3.2, 5], [5, 8.8], [6.8, 5]],
                         closed=True, facecolor=DARK, alpha=0.85, edgecolor="none"))
    # 4 foreshortening in line
    ax = axes[1, 0]
    ax.add_patch(Ellipse((5, 5), 7.5, 2.2, fill=False, edgecolor=GREEN, lw=2))
    ax.plot([5, 5], [2.5, 7.5], color=STEM, lw=1.5)
    leaf_shape(ax, 5, 5, 6.5, 1.4)
    # 5 joint / anatomy
    ax = axes[1, 1]
    ax.plot([5, 5], [1, 9], color=STEM, lw=2.5)
    ax.plot([5, 8.2], [5.5, 7.2], color=STEM, lw=2)
    ax.plot([5, 1.8], [7.0, 8.6], color=STEM, lw=2)
    ax.add_patch(Circle((5, 5.5), 0.45, facecolor=GOLD, edgecolor=DARK, lw=1.5))
    ax.add_patch(Circle((5, 7.0), 0.45, facecolor=GOLD, edgecolor=DARK, lw=1.5))
    ax.annotate("", xy=(7.6, 6.9), xytext=(5.4, 5.7),
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))
    ax.text(8.6, 6.2, ar("زاوية"), fontsize=10, color=RED)
    # 6 beauty: whole spray
    ax = axes[1, 2]
    spray(ax, 3.0, 0.6, scale=1.0)
    ax.add_patch(Circle((8.2, 8.2), 0.9, facecolor=GOLD, alpha=0.35, edgecolor="none"))
    for ax, title in zip(axes.flat, titles):
        ax.set_title(ar(title), fontsize=11, pad=6)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "nature-drawing-various-points-of-view-fig1-six-viewpoints.png")


# ---------------- Fig 2: leaf shapes and margins ----------------
def fig2():
    fig, axes = plt.subplots(2, 4, figsize=(11, 6))
    fig.suptitle(ar("تصنيف الأوراق: الشكل العام ثم حافة الورقة"), fontsize=14)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    shapes = [("linear", "خطية"), ("lance", "رمحية"),
              ("heart", "قلبية"), ("round", "مستديرة")]
    for ax, (kind, label) in zip(axes[0], shapes):
        leaf_shape(ax, 5, 5, 7.5, 4.0, kind=kind)
        ax.set_title(ar(label), fontsize=11)
    # margins: entire / serrate / lobed / cleft
    ax = axes[1, 0]
    leaf_shape(ax, 5, 5, 7.5, 4.0, kind="lance")
    ax.set_title(ar("كاملة الحافة"), fontsize=11)
    ax = axes[1, 1]
    t = np.linspace(0, 2 * np.pi, 400)
    x = 2.0 * np.sin(t) * (1 + 0.18 * np.sign(np.sin(24 * t)))
    y = 3.8 * np.cos(t)
    ax.plot(5 + x, 5 + y, color=GREEN, lw=2)
    ax.plot([5, 5], [1.2, 8.8], color=STEM, lw=1.2)
    ax.set_title(ar("مسننة الحافة"), fontsize=11)
    ax = axes[1, 2]
    t = np.linspace(0, 2 * np.pi, 500)
    lobes = 1 + 0.22 * np.cos(5 * t)
    x = 2.2 * np.sin(t) * lobes
    y = 3.8 * np.cos(t)
    ax.fill(5 + x, 5 + y, facecolor=LGREEN, alpha=0.55, edgecolor=GREEN, lw=2)
    ax.plot([5, 5], [1.0, 9.0], color=STEM, lw=1.2)
    ax.set_title(ar("مفصصة"), fontsize=11)
    ax = axes[1, 3]
    for dx, dy in ((-2.2, 2.0), (2.2, 2.0), (0, -2.6)):
        leaf_shape(ax, 5 + dx, 5 + dy, 3.4, 1.8)
    ax.plot([5, 5], [1.0, 9.0], color=STEM, lw=1.2)
    ax.set_title(ar("مجزأة الأجزاء"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "nature-drawing-various-points-of-view-fig2-leaf-shapes-margins.png")


# ---------------- Fig 3: foreshortening ----------------
def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2))
    fig.suptitle(ar("التقصير المنظوري: الدائرة والمربع والمثلث"), fontsize=14)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # circle -> ellipse daisy
    ax = axes[0]
    ax.add_patch(Circle((5, 5), 3.6, fill=False, edgecolor=BLUE, lw=1.5, ls="--"))
    for k in range(8):
        ang = np.radians(k * 45)
        ax.plot([5 + 1.2 * np.cos(ang), 5 + 3.0 * np.cos(ang)],
                [5 + 1.2 * np.sin(ang), 5 + 3.0 * np.sin(ang)],
                color=GOLD, lw=2.5)
    ax.add_patch(Circle((5, 5), 1.0, facecolor=GOLD, edgecolor="none"))
    ax.set_title(ar("دائرة: زهرة من فوق"), fontsize=11)
    ax = axes[1]
    ax.add_patch(Ellipse((5, 5), 7.2, 2.6, fill=False, edgecolor=BLUE, lw=1.5, ls="--"))
    for k in range(8):
        ang = np.radians(k * 45)
        ax.plot([5 + 1.2 * np.cos(ang), 5 + 3.0 * np.cos(ang)],
                [5 + 0.45 * np.sin(ang), 5 + 1.1 * np.sin(ang)],
                color=GOLD, lw=2.5)
    ax.add_patch(Ellipse((5, 5), 2.0, 0.8, facecolor=GOLD, edgecolor="none"))
    ax.set_title(ar("الدائرة تصبح قطعًا ناقصًا"), fontsize=11)
    ax = axes[2]
    ax.add_patch(Polygon([[1.5, 2.5], [8.5, 2.5], [6.8, 7.5], [3.2, 7.5]],
                         closed=True, fill=False, edgecolor=BLUE, lw=1.5, ls="--"))
    ax.add_patch(Polygon([[2.6, 3.6], [7.4, 3.6], [6.2, 6.6], [3.8, 6.6]],
                         closed=True, facecolor=LGREEN, alpha=0.6, edgecolor=GREEN, lw=2))
    ax.plot([5, 5], [3.6, 6.6], color=STEM, lw=1.2)
    ax.set_title(ar("المربع يقصّر: زهرة بأربع بتلات"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "nature-drawing-various-points-of-view-fig3-foreshortening.png")


# ---------------- Fig 4: composition ----------------
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    fig.suptitle(ar("التكوين: مركز هندسي ومركز اهتمام ومركز جاذبية"), fontsize=14)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # bad: equal masses, centre at geometric centre
    ax = axes[0]
    ax.add_patch(Rectangle((0.6, 0.6), 8.8, 8.8, fill=False, edgecolor=DARK, lw=2))
    ax.add_patch(Circle((3.0, 5.0), 1.6, facecolor=DARK, alpha=0.75, edgecolor="none"))
    ax.add_patch(Circle((7.0, 5.0), 1.6, facecolor=DARK, alpha=0.75, edgecolor="none"))
    ax.plot([5, 5], [0.6, 9.4], color=RED, lw=1, ls=":")
    ax.plot([0.6, 9.4], [5, 5], color=RED, lw=1, ls=":")
    ax.plot(5, 5, marker="x", color=RED, ms=12, mew=2)
    ax.set_title(ar("سيئ: كتلتان متساويتان في المنتصف"), fontsize=11)
    # good: dominant mass above centre, diminishing series
    ax = axes[1]
    ax.add_patch(Rectangle((0.6, 0.6), 8.8, 8.8, fill=False, edgecolor=DARK, lw=2))
    ax.add_patch(Circle((5.0, 6.6), 1.9, facecolor=GREEN, alpha=0.85, edgecolor="none"))
    ax.add_patch(Circle((2.6, 3.2), 1.1, facecolor=LGREEN, alpha=0.85, edgecolor="none"))
    ax.add_patch(Circle((7.6, 2.8), 0.65, facecolor=GOLD, alpha=0.9, edgecolor="none"))
    ax.plot([5, 5], [0.6, 9.4], color=BLUE, lw=1, ls=":")
    ax.plot([0.6, 9.4], [5, 5], color=RED, lw=1, ls=":")
    ax.plot(5, 5, marker="x", color=RED, ms=12, mew=2)
    ax.plot(5, 6.6, marker="*", color=GOLD, ms=16, mec=DARK, mew=1)
    ax.text(5, 9.7, ar("النجمة: مركز الاهتمام فوق المنتصف"), ha="center", fontsize=10)
    ax.set_title(ar("جيد: كتلة سائدة وسلسلة متناقصة"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "nature-drawing-various-points-of-view-fig4-composition-centres.png")


# ---------------- Fig 5: seeds ----------------
def fig5():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    fig.suptitle(ar("البذور: جراب وقرن مجنح وريشة طائرة"), fontsize=14)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # milkweed pod: symmetric pointed pod, slit at the top, plumes escaping
    ax = axes[0]
    y = np.linspace(1.6, 8.6, 100)
    w = 1.7 * np.sin(np.pi * (y - 1.6) / 7.0) ** 0.8
    ax.plot(5 - w, y, color=GREEN, lw=2)
    ax.plot(5 + w, y, color=GREEN, lw=2)
    ax.plot([5, 5], [0.8, 1.6], color=STEM, lw=2.5)
    for dx in (-0.9, -0.3, 0.4, 1.0):
        ax.plot([5 + dx * 0.4, 5 + dx * 1.5], [8.4, 9.7], color=GOLD, lw=1.2)
        ax.add_patch(Circle((5 + dx * 1.5, 9.75), 0.24, facecolor=GOLD,
                            alpha=0.7, edgecolor="none"))
    for dy in (4.0, 5.4, 6.8):
        ax.add_patch(Circle((5, dy), 0.22, facecolor=RED, alpha=0.7, edgecolor="none"))
    ax.set_title(ar("جراب ينفتح والبذور أولًا"), fontsize=11)
    # maple seed
    ax = axes[1]
    ax.add_patch(Polygon([[4.6, 2.2], [5.4, 2.2], [7.6, 8.0], [6.4, 8.4]],
                         closed=True, facecolor=LGREEN, alpha=0.7, edgecolor=GREEN, lw=2))
    ax.plot([5, 7.0], [2.2, 8.2], color=STEM, lw=1.5)
    ax.add_patch(Circle((5.0, 2.0), 0.55, facecolor=RED, alpha=0.8, edgecolor="none"))
    ax.plot([5.0, 3.2], [2.0, 8.0], color=STEM, lw=1.2, ls="--")
    ax.annotate("", xy=(3.4, 8.6), xytext=(4.6, 6.0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))
    ax.text(2.6, 9.2, ar("يدور في الهواء"), fontsize=10, color=BLUE)
    ax.set_title(ar("بذرة القيقب المجنحة"), fontsize=11)
    # dandelion plume
    ax = axes[2]
    for k in range(14):
        ang = np.radians(k * 360 / 14)
        ax.plot([5 + 0.4 * np.cos(ang), 5 + 3.4 * np.cos(ang)],
                [5 + 0.4 * np.sin(ang), 5 + 3.4 * np.sin(ang)],
                color=BLUE, lw=1.2)
        ax.add_patch(Circle((5 + 3.5 * np.cos(ang), 5 + 3.5 * np.sin(ang)),
                            0.16, facecolor=BLUE, alpha=0.6, edgecolor="none"))
    ax.add_patch(Circle((5, 5), 0.7, facecolor=DARK, edgecolor="none"))
    ax.plot([5, 5], [1.0, 4.3], color=STEM, lw=2)
    ax.set_title(ar("ريشة الهندباء: بذرة وشراع"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "nature-drawing-various-points-of-view-fig5-seeds.png")


# ---------------- Fig 6: decorative arrangement ----------------
def fig6():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    fig.suptitle(ar("الترتيب الزخرفي: إطار متحرك ومساحات متدرجة"), fontsize=14)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # trap frame hunting an arrangement
    ax = axes[0]
    spray(ax, 2.4, 0.8, scale=1.0)
    ax.plot([1.2, 1.2], [1.2, 8.8], color=RED, lw=3)
    ax.plot([1.2, 8.8], [8.8, 8.8], color=RED, lw=3)
    ax.plot([8.8, 8.8], [8.8, 4.0], color=RED, lw=3)
    ax.plot([8.8, 4.6], [4.0, 4.0], color=RED, lw=3)
    ax.text(5, 9.5, ar("زاويتان على شكل حرف تجدان الترتيب"), ha="center", fontsize=10, color=RED)
    ax.set_title(ar("الصيد بإطار قابل للضبط"), fontsize=11)
    # graduated areas
    ax = axes[1]
    rects = [(1.0, 6.5, 4.6, 2.6, GREEN), (6.0, 6.5, 3.0, 2.6, LGREEN),
             (1.0, 3.6, 2.2, 2.2, GOLD), (3.8, 3.6, 5.2, 2.2, GREEN),
             (1.0, 1.0, 1.4, 1.9, BLUE), (2.9, 1.0, 6.1, 1.9, LGREEN)]
    for x, y, w, h, c in rects:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=c, alpha=0.75, edgecolor="white", lw=2))
    ax.plot([5, 5], [0.6, 9.4], color=DARK, lw=1, ls=":")
    ax.text(5, 9.6, ar("مساحات متدرجة من الأكبر إلى الأصغر"), ha="center", fontsize=10)
    ax.set_title(ar("لا مساحات متساوية ولا منتصفة"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "nature-drawing-various-points-of-view-fig6-decorative-arrangement.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    ok = True
    for p in paths:
        ok = check(p) and ok
    print("FIGURES:", len(paths))
    print("ALL OK" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
