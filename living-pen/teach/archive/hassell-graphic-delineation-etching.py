#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hassell, Graphic Delineation (London, 1826) - executable demo.

Rebuilds the book's etching procedures in code; all figures are original
programmatic reconstructions, not book scans.

Figures:
  1 - the two etching-ground recipes by weight (parts)
  2 - squaring: one motif copied large and reduced, cell by cell
  3 - needle scale by distance: dotted distance, medium middle, bold foreground
  4 - biting-in in stages: outline, distance stopped out, middle, foreground deep
  5 - the plate in section: wax wall, spout, acid, rising globules
  6 - tonal reading of three plates: foliage masses, the bull, the interior

Run: python3 hassell-graphic-delineation-etching.py
Outputs (in this directory): hassell-fig1-ground.png ... hassell-fig6-plates.png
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
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)
    return path


def motif(ax, x0, y0, s, lw, color, alpha=1.0):
    """A small landscape motif: hill, tree, rider, dog. Drawn at scale s."""
    # ground line
    ax.plot([x0, x0 + 10 * s], [y0, y0], color=color, lw=lw, alpha=alpha)
    # hill
    t = np.linspace(0, np.pi, 40)
    ax.plot(x0 + 1 * s + 3 * s * (1 - np.cos(t)) / 2,
            y0 + 1.6 * s * np.sin(t), color=color, lw=lw, alpha=alpha)
    # tree: trunk + canopy
    ax.plot([x0 + 7.5 * s, x0 + 7.5 * s], [y0, y0 + 2.2 * s],
            color=color, lw=lw, alpha=alpha)
    for dx, dy, r in ((-0.5, 2.8, 0.9), (0.5, 2.9, 0.8), (0, 3.5, 0.8)):
        ax.add_patch(Circle((x0 + (7.5 + dx) * s, y0 + dy * s), r * s,
                            fill=False, ec=color, lw=lw, alpha=alpha))
    # rider: horse body + legs + rider
    ax.plot([x0 + 3.2 * s, x0 + 5.0 * s], [y0 + 1.0 * s, y0 + 1.0 * s],
            color=color, lw=lw, alpha=alpha)
    for lx in (3.5, 4.7):
        ax.plot([x0 + lx * s, x0 + lx * s], [y0, y0 + 1.0 * s],
                color=color, lw=lw * 0.8, alpha=alpha)
    ax.add_patch(Circle((x0 + 5.2 * s, y0 + 1.2 * s), 0.25 * s,
                        fill=False, ec=color, lw=lw, alpha=alpha))
    ax.plot([x0 + 4.0 * s, x0 + 4.0 * s], [y0 + 1.0 * s, y0 + 1.9 * s],
            color=color, lw=lw, alpha=alpha)
    ax.add_patch(Circle((x0 + 4.0 * s, y0 + 2.15 * s), 0.22 * s,
                        fill=False, ec=color, lw=lw, alpha=alpha))
    # dog
    ax.plot([x0 + 1.2 * s, x0 + 2.0 * s], [y0 + 0.35 * s, y0 + 0.35 * s],
            color=color, lw=lw * 0.8, alpha=alpha)
    ax.add_patch(Circle((x0 + 2.1 * s, y0 + 0.5 * s), 0.15 * s,
                        fill=False, ec=color, lw=lw * 0.8, alpha=alpha))


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_title(ar("وصفتا أرضية الحفر: أجزاء بالوزن"), fontsize=14)
    labels = [ar("أسفلت"), ar("شمع بكر"), ar("قار بورغندي"),
              ar("قار عادي"), ar("صمغ مصطكي")]
    woollett = [2, 2, 0.5, 0.5, 0]
    transparent = [1.5, 2, 0.5, 0, 1]
    y = np.arange(len(labels))
    h = 0.35
    ax.barh(y + h / 2, woollett, height=h, color="#3a3a3a",
            label=ar("أرضية ووليت الصلبة"))
    ax.barh(y - h / 2, transparent, height=h, color="#9a9a9a",
            label=ar("الأرضية الشفافة"))
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=11)
    ax.set_xlabel(ar("أجزاء بالوزن"), fontsize=11)
    ax.invert_yaxis()
    ax.legend(fontsize=10)
    for i, v in enumerate(woollett):
        if v:
            ax.text(v + 0.05, i + h / 2, str(v), va="center", fontsize=10)
    for i, v in enumerate(transparent):
        if v:
            ax.text(v + 0.05, i - h / 2, str(v), va="center", fontsize=10)
    ax.text(0.05, 3 - h / 2, ar("بحجم جوزة طيب، بلا وزن محدد"), va="center", fontsize=9)
    ax.set_xlim(0, 2.6)
    ax.spines[["top", "right"]].set_visible(False)
    return save(fig, "hassell-fig1-ground.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    for ax, title, s, n in (
            (axes[0], ar("الأصل الكبير: شبكة 8 × 6"), 1.0, 8),
            (axes[1], ar("المصغّر: الشبكة نفسها بحجم أصغر"), 0.55, 8)):
        ax.set_title(title, fontsize=12)
        ax.set_xlim(-0.6, 11.5)
        ax.set_ylim(-0.6, 7.2)
        ax.set_aspect("equal")
        ax.axis("off")
        for gx in range(n + 1):
            ax.plot([gx * 10 / n, gx * 10 / n], [0, 6], color="#888888",
                    lw=0.7)
            ax.text(gx * 10 / n, 6.35, str(gx + 1), ha="center", fontsize=8,
                    color="#555555")
        for gy in range(7):
            ax.plot([0, 10], [gy, gy], color="#888888", lw=0.7)
            ax.text(-0.35, gy, str(gy + 1), ha="right", va="center",
                    fontsize=8, color="#555555")
        motif(ax, 0.3, 0.3, s, 1.2, "black")
    fig.suptitle(ar("التربيع: انسخ كل مربع إلى مربعه المقابل"), fontsize=14)
    return save(fig, "hassell-fig2-squaring.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_title(ar("حجم الإبرة يتبع البعد: منقّط بعيد، متوسط وسط، عريض قريب"),
                 fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # distance band: fine dots
    ax.add_patch(Rectangle((0, 4.2), 10, 1.6, fc="#f2f2f2", ec="#999999"))
    ax.text(9.7, 5.5, ar("البعد: إبرة دقيقة منقّطة"), ha="right", fontsize=11)
    xs = np.linspace(0.5, 9.5, 40)
    ax.scatter(xs, 4.9 + 0.25 * np.sin(xs), s=4, c="black")
    ax.plot([1, 9], [4.5, 4.5], "k:", lw=0.8)
    # middle band: medium lines
    ax.add_patch(Rectangle((0, 2.2), 10, 1.8, fc="#e4e4e4", ec="#999999"))
    ax.text(9.7, 3.6, ar("الوسط: إبرة متوسطة بخطوط متساوية الضغط"), ha="right",
            fontsize=11)
    for x in np.linspace(1, 9, 6):
        ax.plot([x, x + 0.3], [2.5, 3.2], "k", lw=1.6)
    ax.plot([1, 9], [2.5, 2.5], "k", lw=1.6)
    # foreground band: broad bold strokes + foliage blobs
    ax.add_patch(Rectangle((0, 0), 10, 2.0, fc="#d2d2d2", ec="#999999"))
    ax.text(9.7, 1.7, ar("المقدمة: إبرة عريضة جريئة"), ha="right", fontsize=11)
    for cx, cy, r in ((2, 0.9, 0.55), (3.1, 0.7, 0.7), (7.5, 1.0, 0.6),
                      (8.4, 0.7, 0.5)):
        ax.add_patch(Circle((cx, cy), r, fc="black", ec="none", alpha=0.85))
    ax.plot([0.5, 9.5], [0.25, 0.25], "k", lw=4)
    return save(fig, "hassell-fig3-needles.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    fig, axes = plt.subplots(1, 4, figsize=(12, 4.2))
    stages = [
        (ar("1: الخط الخارجي فقط"), 1.0, 0.45, False),
        (ar("2: البعد محجوب"), 1.0, 0.45, True),
        (ar("3: الوسط معضوض"), 1.8, 0.75, True),
        (ar("4: المقدمة عميقة"), 3.0, 1.0, True),
    ]
    for ax, (title, lw, alpha, stop) in zip(axes, stages):
        ax.set_title(title, fontsize=10)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.set_aspect("equal")
        ax.axis("off")
        # distance (pale, dotted when stopped out)
        if stop:
            ax.scatter(np.linspace(1, 9, 25), [5.4] * 25, s=3, c="#bbbbbb")
        else:
            ax.plot([1, 9], [5.4, 5.4], color="black", lw=0.7, alpha=alpha)
        motif(ax, 0.5, 0.5, 0.85, lw, "black", alpha=alpha)
        ax.add_patch(Rectangle((0.2, 0.2), 9.6, 6.6, fill=False,
                               ec="#666666", lw=1))
    fig.suptitle(ar("العضّ على مراحل: احجب ما اكتفى، وعمّق ما بقي"), fontsize=13)
    return save(fig, "hassell-fig4-biting.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_title(ar("اللوح في المقطع: جدار الشمع والمزراب والحمض والفقاقيع"),
                 fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # table
    ax.plot([0, 10], [0.8, 0.8], "k", lw=2)
    ax.text(0.2, 0.4, ar("الطاولة"), fontsize=10)
    # copper plate
    ax.add_patch(Rectangle((1, 1.0), 8, 0.5, fc="#b87333", ec="black"))
    ax.text(5, 1.25, ar("لوح النحاس"), ha="center", va="center", fontsize=11)
    # wax walls
    ax.add_patch(Polygon([(1, 1.5), (1.5, 1.5), (1.7, 3.2), (0.9, 3.2)],
                         closed=True, fc="#8a6d3b", ec="black"))
    ax.add_patch(Polygon([(9, 1.5), (8.5, 1.5), (8.3, 3.2), (9.1, 3.2)],
                         closed=True, fc="#8a6d3b", ec="black"))
    ax.text(0.25, 3.5, ar("جدار الشمع"), fontsize=10)
    # spout at bottom-right corner
    ax.add_patch(Polygon([(8.3, 3.2), (9.1, 3.2), (9.6, 2.4), (8.8, 2.4)],
                         closed=True, fc="#8a6d3b", ec="black"))
    ax.text(9.7, 2.8, ar("المزراب"), fontsize=10, ha="left", va="center")
    # acid layer
    ax.add_patch(Rectangle((1.5, 1.5), 7.0, 1.4, fc="#aed6f1", ec="#2e86c1"))
    ax.text(5, 2.2, ar("الحمض"), ha="center", va="center", fontsize=11)
    # globules rising from etched lines
    rng = np.random.default_rng(7)
    for x in rng.uniform(2.0, 8.0, 9):
        y = rng.uniform(1.6, 2.8)
        ax.add_patch(Circle((x, y), 0.09, fc="white", ec="#2e86c1"))
    ax.annotate(ar("فقاقيع ترتفع من الخطوط"),
                xy=(6.5, 2.9), xytext=(6.5, 4.6),
                ha="center", fontsize=10,
                arrowprops=dict(arrowstyle="->", color="black"))
    ax.text(5, 5.3, ar("إن صعدت الفقاقيع بسرعة: ارفع الحمض وخفّفه"),
            ha="center", fontsize=11)
    return save(fig, "hassell-fig5-plate.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    # (a) Tivoli: dark foliage masses framing a pale distance
    ax = axes[0]
    ax.set_title(ar("كتل ورق داكنة تؤطر بعدًا شاحبًا"), fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    for cx, cy, r in ((1.5, 5.5, 1.6), (2.5, 3.5, 1.3), (8.5, 5.5, 1.6),
                      (8.0, 2.0, 1.5), (5, 6.3, 1.0)):
        ax.add_patch(Circle((cx, cy), r, fc="#222222", ec="none"))
    ax.add_patch(Rectangle((3.5, 2.0), 3, 3, fc="#f5f5f5", ec="#999999"))
    ax.plot([4, 6], [2.5, 2.5], "k", lw=0.8)
    ax.text(5, 0.8, ar("شلالات تيفولي"), ha="center", fontsize=10)
    # (b) Potter: one big dark bull, small pale cattle behind
    ax = axes[1]
    ax.set_title(ar("ثور داكن كبير، وماشية شاحبة صغيرة خلفه"), fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Ellipse((4.5, 3.2), 6.5, 3.0, fc="#1a1a1a", ec="none"))
    ax.add_patch(Circle((8.2, 3.6), 0.9, fc="#1a1a1a", ec="none"))
    for lx in (2.2, 3.5, 5.5, 6.8):
        ax.plot([lx, lx], [1.0, 1.9], "k", lw=5)
    ax.add_patch(Ellipse((8.6, 5.3), 1.6, 0.9, fc="none", ec="#666666"))
    ax.add_patch(Ellipse((6.8, 5.6), 1.2, 0.7, fc="none", ec="#999999"))
    ax.text(5, 0.5, ar("الثور"), ha="center", fontsize=10)
    # (c) Ostade interior: dark fireplace mass, light window, figures
    ax = axes[2]
    ax.set_title(ar("مدفأة داكنة ونافذة مضيئة وشخوص"), fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((3, 3.5), 4, 3.5, fc="#222222", ec="none"))
    ax.add_patch(Rectangle((0.5, 3.5), 1.8, 3.0, fc="#f5f5f5", ec="black"))
    for i in range(3):
        ax.plot([0.5, 2.3], [4.5 + i, 4.5 + i], "k", lw=0.8)
    for cx, cy in ((5, 2.0), (6.5, 1.8), (4, 1.5)):
        ax.add_patch(Circle((cx, cy + 0.7), 0.35, fc="#333333", ec="none"))
        ax.plot([cx - 0.3, cx + 0.3], [cy, cy], "k", lw=3)
    ax.text(5, 0.5, ar("مشهد داخلي"), ha="center", fontsize=10)
    fig.suptitle(ar("قراءة نغمية للوحات: أين الظلام وأين الشحوب"), fontsize=13)
    return save(fig, "hassell-fig6-plates.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
    print("All 6 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
