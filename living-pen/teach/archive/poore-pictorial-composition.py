#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Poore, Pictorial Composition and the Critical Judgment of Pictures
(1903) - executable demo for the Living Pen lesson (archive track).

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson poore-pictorial-composition.md):
  R4  balance test: vertical + horizontal through the centre
  R5  steelyard: small far weight balances a large near weight
  R11 thirds: strong points at 1/3 and 2/3, centre is weak
  R27 S-curve (line of beauty) balances itself
  R23 circular observation: the eye travels a circuit, corners suppressed
  R21 entrance zigzag from shaded foreground to focus
  R22 one guarded exit, never straight out through the centre
  R25 pyramid: framework of figure and landscape
  R28 rectangle (L) needs an isolated reacting measure
  R33 Reynolds scheme: 1/4 light, 1/4 dark, 1/2 middle tint
  R34 gradation: three forms, ungraded shadow is mud

Run:  python3 poore-pictorial-composition.py
Outputs (in this directory):
  poore-fig1-steelyard.png
  poore-fig2-thirds.png
  poore-fig3-scurve.png
  poore-fig4-entrance.png
  poore-fig5-chiaroscuro.png
  poore-fig6-forms.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle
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
    fig.savefig(path, dpi=150, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print("wrote", name)
    return path


def frame(ax, title):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(8, 6))
    frame(ax, "ميزان الصورة: ثقل صغير بعيد يوازن كتلة كبيرة قريبة")
    # canvas
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fill=False,
                           edgecolor="black", lw=2))
    # centre lines
    ax.plot([5, 5], [0.5, 7.0], color="gray", lw=1, ls="--")
    ax.plot([0.5, 9.5], [3.75, 3.75], color="gray", lw=1, ls="--")
    # fulcrum
    ax.add_patch(Polygon([[5, 0.5], [4.6, 1.3], [5.4, 1.3]],
                         closed=True, color="black"))
    # big mass near centre (left)
    ax.add_patch(Rectangle((3.4, 3.0), 1.3, 2.2, color="#222222"))
    ax.text(4.05, 2.6, ar("كتلة كبيرة"), ha="center", fontsize=10)
    ax.text(4.05, 2.2, ar("قرب المركز"), ha="center", fontsize=10)
    # small accent far right
    ax.add_patch(Circle((8.7, 4.6), 0.35, color="#c0392b"))
    ax.text(8.7, 5.3, ar("نقطة صغيرة"), ha="center", fontsize=10)
    ax.text(8.7, 3.9, ar("بعيدة"), ha="center", fontsize=10)
    # beam
    ax.plot([3.4, 8.7], [5.4, 5.4], color="black", lw=1.5)
    ax.text(5, 6.6, ar("خط المركز العمودي هو نقطة الارتكاز"),
            ha="center", fontsize=11)
    ax.text(5, 0.9, ar("كل عنصر له قوة جذب تتناسب مع حجمه وبعده وعزلته"),
            ha="center", fontsize=10)
    return save(fig, "poore-fig1-steelyard.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(8, 6))
    frame(ax, "النقاط القوية: قسّم الصورة أثلاثًا وتجنّب المركز")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fill=False,
                           edgecolor="black", lw=2))
    for x in (3.5, 6.5):
        ax.plot([x, x], [0.5, 7.0], color="#888888", lw=1, ls="--")
    for y in (2.67, 4.83):
        ax.plot([0.5, 9.5], [y, y], color="#888888", lw=1, ls="--")
    # weak centre
    ax.plot([5], [3.75], marker="x", color="#c0392b", ms=16, mew=2)
    ax.text(5, 3.35, ar("المركز نقطة ضعيفة"), ha="center",
            fontsize=10, color="#c0392b")
    # strong points
    for (x, y) in [(3.5, 4.83), (6.5, 4.83), (3.5, 2.67), (6.5, 2.67)]:
        ax.add_patch(Circle((x, y), 0.28, color="#1a5276"))
    ax.add_patch(Circle((6.5, 4.83), 0.55, fill=False,
                        edgecolor="#1a5276", lw=2))
    ax.text(6.5, 5.6, ar("موضوع رئيسي هنا"), ha="center", fontsize=10)
    ax.text(5, 0.9, ar("النسبة واحد إلى اثنين أو اثنان إلى ثلاثة"),
            ha="center", fontsize=10)
    return save(fig, "poore-fig2-thirds.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(8, 6))
    frame(ax, "خط الجمال والملاحظة الدائرية")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fill=False,
                           edgecolor="black", lw=2))
    # S curve
    t = np.linspace(0, 1, 200)
    x = 5 + 2.2 * np.sin(t * np.pi * 1.0) * (1 - t * 0.4)
    y = 1.0 + 5.5 * t
    ax.plot(x, y, color="#1a5276", lw=3)
    ax.text(7.6, 6.3, ar("حرف السين"), ha="center", fontsize=10)
    ax.text(7.6, 5.9, ar("خط الجمال"), ha="center", fontsize=10)
    # ellipse circuit
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(5 + 3.6 * np.cos(th), 3.75 + 2.5 * np.sin(th),
            color="#c0392b", lw=1.5, ls="--")
    ax.add_patch(FancyArrowPatch((8.4, 4.6), (8.0, 5.6),
                                 arrowstyle="-|>", mutation_scale=14,
                                 color="#c0392b", lw=1.5))
    ax.text(5, 6.6, ar("العين تدور في حلقة وترجع إلى البؤرة"),
            ha="center", fontsize=11)
    ax.text(2.0, 1.3, ar("الزوايا مكبوتة"), ha="center", fontsize=10)
    ax.add_patch(Circle((5, 3.75), 0.3, color="#c0392b"))
    ax.text(5, 3.0, ar("البؤرة"), ha="center", fontsize=10)
    return save(fig, "poore-fig3-scurve.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(8, 6))
    frame(ax, "الدخول بزجزاج والخروج من مخرج واحد محروس")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fill=False,
                           edgecolor="black", lw=2))
    # shaded foreground
    ax.add_patch(Rectangle((0.5, 0.5), 9, 1.2, color="#dddddd"))
    ax.text(5, 1.1, ar("مقدمة مظللة بلا تفاصيل: دعوة للدخول"),
            ha="center", fontsize=10)
    # zigzag entrance
    pts = [(1.2, 1.7), (3.0, 3.2), (4.6, 2.6), (6.2, 4.6), (6.8, 5.6)]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#1a5276", lw=2.5, marker="o", ms=5)
    ax.add_patch(FancyArrowPatch((6.8, 5.6), (8.6, 6.4),
                                 arrowstyle="-|>", mutation_scale=16,
                                 color="#c0392b", lw=2))
    ax.text(8.3, 6.7, ar("المخرج"), ha="center", fontsize=10,
            color="#c0392b")
    # focus
    ax.add_patch(Circle((6.8, 5.6), 0.45, color="#c0392b"))
    ax.text(6.8, 4.9, ar("البؤرة"), ha="center", fontsize=10)
    ax.text(1.2, 2.1, ar("ابدأ هنا"), ha="center", fontsize=10)
    # blocked straight exit (crossed out)
    ax.plot([6.8, 6.8], [5.6, 7.0], color="#c0392b", lw=1.5, ls=":")
    ax.text(5, 0.75, "", ha="center")
    return save(fig, "poore-fig4-entrance.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, ax = plt.subplots(figsize=(8, 6))
    frame(ax, "مخطط النور والظل: ربع نور وربع ظلام ونصف نغمة وسطى")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fill=False,
                           edgecolor="black", lw=2))
    # Reynolds scheme bands
    ax.add_patch(Rectangle((0.5, 5.5), 9, 1.5, color="#f5f5f5",
                           ec="black"))
    ax.text(5, 6.25, ar("ربع الصورة للنور"), ha="center", fontsize=11)
    ax.add_patch(Rectangle((0.5, 2.5), 9, 3.0, color="#999999",
                           ec="black"))
    ax.text(5, 4.0, ar("نصف الصورة للنغمة الوسطى"), ha="center",
            fontsize=11, color="white")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 2.0, color="#222222",
                           ec="black"))
    ax.text(5, 1.5, ar("ربع الصورة للظلام"), ha="center", fontsize=11,
            color="white")
    # gradation strip
    grad = np.linspace(0, 1, 256).reshape(1, -1)
    ax.imshow(grad, extent=(0.5, 9.5, 0.55, 0.85), aspect="auto",
              cmap="gray", vmin=0, vmax=1)
    ax.text(5, 0.62, "", ha="center")
    return save(fig, "poore-fig5-chiaroscuro.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, ax = plt.subplots(figsize=(10, 6))
    frame(ax, "الهرم والمستطيل: شكلان من الأشكال الأساسية الستة")
    # pyramid (left)
    ax.add_patch(Rectangle((0.3, 0.5), 4.4, 6.5, fill=False,
                           edgecolor="black", lw=2))
    ax.add_patch(Polygon([[0.6, 0.8], [4.4, 0.8], [2.5, 6.2]],
                         closed=True, fill=False, edgecolor="#1a5276",
                         lw=2.5))
    ax.add_patch(Circle((2.5, 6.2), 0.22, color="#c0392b"))
    ax.text(2.5, 1.3, ar("القاعدة"), ha="center", fontsize=10)
    ax.text(2.5, 6.55, ar("القمة"), ha="center", fontsize=10)
    ax.text(2.5, 0.15, "", ha="center")
    # L rectangle (right)
    ax.add_patch(Rectangle((5.3, 0.5), 4.4, 6.5, fill=False,
                           edgecolor="black", lw=2))
    ax.add_patch(Rectangle((5.6, 0.8), 1.2, 5.9, color="#1a5276"))
    ax.add_patch(Rectangle((5.6, 0.8), 3.8, 1.2, color="#1a5276"))
    ax.add_patch(Circle((8.9, 5.9), 0.35, color="#c0392b"))
    ax.text(8.9, 5.2, ar("مقياس معزول"), ha="center", fontsize=10)
    ax.text(8.9, 4.8, ar("يرد على المستطيل"), ha="center", fontsize=10)
    ax.text(7.5, 6.55, ar("حرف اللام"), ha="center", fontsize=10)
    return save(fig, "poore-fig6-forms.png")


def main():
    made = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for path in made:
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
    print("OK: 6 figures, all non-empty")


if __name__ == "__main__":
    main()
