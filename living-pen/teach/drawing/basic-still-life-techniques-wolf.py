#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo: still life foundations (W10-286).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: five-step value scale, touching squares, black to white.
Fig 2: the five value zones of a round object + cast shadow.
Fig 3: the six colour families wheel with complements.
Fig 4: composition: focal point at strongest contrast + negative space.
Fig 5: the cardboard stage: light side vs shadow side.
Fig 6: glass vase and reflective pot: shapes seen, ellipse depth.

Run: python3 basic-still-life-techniques-wolf.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

INK = "#1a202c"
RED = "#a4133c"
BLUE = "#2b6cb0"
GREY = "#718096"
GOLD = "#b7791f"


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


def value_steps(n=5):
    """Five equal steps from black (0) to white (1)."""
    return [i / (n - 1) for i in range(n)]


def depth_shade(distance, near=0.9, far=0.25):
    """Near is light, far is dark: the depth rule."""
    return near + (far - near) * distance


# ---------------------------------------------------------------- fig 1
def fig_value_scale():
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ax.set_title(ar("سلم القيم: خمس درجات متلامسة"), fontsize=15, color=INK, pad=12)
    names = ["أسود", "رمادي داكن", "رمادي وسط", "رمادي فاتح", "أبيض"]
    for i, v in enumerate(value_steps()):
        g = str(v)
        ax.add_patch(Rectangle((0.5 + i * 1.9, 0.9), 1.9, 1.6, facecolor=g,
                               edgecolor=INK, linewidth=1.2))
        ax.text(1.45 + i * 1.9, 0.55, ar(names[i]), ha="center", fontsize=11, color=INK)
        ax.text(1.45 + i * 1.9, 1.7, f"{v:.2f}", ha="center", fontsize=10,
                color="white" if v < 0.5 else INK)
    ax.text(5, 3.0, ar("كل درجة تلامس التي بعدها — بلا فراغ أبيض بينهما"),
            ha="center", fontsize=10, color=GREY)
    return save(fig, "basic-still-life-techniques-wolf-fig1-value-scale.png")


# ---------------------------------------------------------------- fig 2
def fig_sphere():
    fig, ax = plt.subplots(figsize=(7, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title(ar("الكرة: خمس مناطق قيمية"), fontsize=15, color=INK, pad=12)
    ax.add_patch(Ellipse((5, 1.15), 6.4, 0.55, facecolor="#9a9a9a", edgecolor="none"))
    ax.text(5, 0.45, ar("الظل المسقط"), ha="center", fontsize=11, color=INK)
    # sphere: bands drawn largest-first, centres drifting down-right,
    # so the light stays upper-left and the dark gathers lower-right
    bands = [(0.92, 3.0), (0.75, 2.55), (0.55, 2.05), (0.35, 1.5), (0.18, 1.0)]
    cx, cy = 5.0, 4.1
    for k, (v, r) in enumerate(bands):
        ax.add_patch(Circle((cx + 0.28 * k, cy - 0.20 * k), r,
                            facecolor=str(v), edgecolor="none"))
    ax.add_patch(Ellipse((4.1, 5.3), 1.5, 0.9, angle=35, facecolor="white",
                         edgecolor="none", alpha=0.95))
    labels = [(2.0, 6.3, "لمعة"), (7.6, 5.9, "ضوء"), (8.3, 4.2, "نصف ظل"),
              (7.9, 2.6, "ظل"), (9.1, 0.7, "ظل مسقط")]
    for x, y, t in labels:
        ax.text(x, y, ar(t), ha="center", fontsize=11, color=INK)
    ax.annotate("", xy=(3.2, 5.6), xytext=(0.6, 6.6),
                arrowprops=dict(arrowstyle="->", color=GOLD, lw=2))
    ax.text(0.6, 6.85, ar("الضوء"), ha="left", fontsize=11, color=GOLD)
    return save(fig, "basic-still-life-techniques-wolf-fig2-sphere-values.png")


# ---------------------------------------------------------------- fig 3
def fig_wheel():
    fig, ax = plt.subplots(figsize=(7, 6.4))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.5, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("العائلات الست: أولية وثانوية ومكمّلات"), fontsize=15, color=INK, pad=12)
    hues = ["#f2c200", "#e8590c", "#c2255c", "#7048e8", "#1971c2", "#2f9e44"]
    names = ["أصفر", "برتقالي", "أحمر", "بنفسجي", "أزرق", "أخضر"]
    kinds = ["أولي", "ثانوي", "أولي", "ثانوي", "أولي", "ثانوي"]
    for i in range(6):
        a0 = 90 - i * 60
        ax.add_patch(matplotlib.patches.Wedge((0, 0), 1.0, a0 - 60, a0,
                                              width=0.42, facecolor=hues[i],
                                              edgecolor="white", linewidth=2))
        mid = np.radians(a0 - 30)
        ax.text(0.79 * np.cos(mid), 0.79 * np.sin(mid), ar(names[i]),
                ha="center", va="center", fontsize=12, color="white",
                fontweight="bold")
        ax.text(1.18 * np.cos(mid), 1.18 * np.sin(mid), ar(kinds[i]),
                ha="center", va="center", fontsize=9, color=GREY)
    for i in range(3):
        a = np.radians(90 - i * 60 - 30)
        b = np.radians(90 - (i + 3) * 60 - 30)
        ax.plot([0.45 * np.cos(a), 0.45 * np.cos(b)],
                [0.45 * np.sin(a), 0.45 * np.sin(b)],
                color=GREY, lw=1, ls="--")
    ax.text(0, -1.28, ar("كل لون يقابل مكمّله على الطرف الآخر"),
            ha="center", fontsize=11, color=INK)
    return save(fig, "basic-still-life-techniques-wolf-fig3-colour-wheel.png")


# ---------------------------------------------------------------- fig 4
def fig_composition():
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("التكوين: مركز الاهتمام والفراغ السلبي"), fontsize=15, color=INK, pad=12)
    # canvas frame
    ax.add_patch(Rectangle((0.6, 0.7), 8.8, 4.6, facecolor="#f7f3ea",
                           edgecolor=INK, linewidth=1.5))
    # dark background mass (left third) and light table
    ax.add_patch(Rectangle((0.6, 0.7), 3.0, 4.6, facecolor="#3a3f4a", edgecolor="none"))
    ax.add_patch(Rectangle((0.6, 0.7), 8.8, 1.1, facecolor="#d9c9a3", edgecolor="none"))
    # objects: tall jug (dark, left), bowl (light, centre = focal), fruit
    ax.add_patch(Ellipse((2.1, 3.1), 1.5, 2.6, facecolor="#20242e", edgecolor="none"))
    ax.add_patch(Rectangle((1.9, 4.35), 0.4, 0.5, facecolor="#20242e", edgecolor="none"))
    ax.add_patch(Ellipse((5.2, 2.3), 2.6, 1.3, facecolor="#e8590c", edgecolor=INK, linewidth=1))
    ax.add_patch(Ellipse((5.2, 2.55), 2.2, 0.9, facecolor="#f76707", edgecolor="none"))
    for dx, dy, c in [(-0.6, 0.15, "#c2255c"), (0.0, 0.3, "#a61e4d"),
                      (0.6, 0.15, "#e64980"), (0.3, -0.1, "#d6336c")]:
        ax.add_patch(Circle((5.2 + dx, 2.9 + dy), 0.28, facecolor=c, edgecolor="none"))
    ax.add_patch(Circle((7.9, 2.1), 0.55, facecolor="#2f9e44", edgecolor=INK, linewidth=1))
    ax.add_patch(Circle((8.7, 2.0), 0.42, facecolor="#74c69d", edgecolor=INK, linewidth=1))
    # focal marker: strongest contrast at bowl on light table
    ax.add_patch(Circle((5.2, 2.3), 1.85, facecolor="none", edgecolor=GOLD,
                        linewidth=2.5, linestyle=(0, (4, 3))))
    ax.text(5.2, 5.0, ar("مركز الاهتمام: أقوى تباين"), ha="center", fontsize=11,
            color=GOLD, fontweight="bold")
    ax.text(8.3, 4.9, ar("فراغ سلبي"), ha="center", fontsize=11, color=INK)
    ax.text(8.3, 4.55, ar("يعمل لا يموت"), ha="center", fontsize=10, color=GREY)
    ax.text(2.1, 1.0, ar("كتلة داكنة"), ha="center", fontsize=10, color="white")
    ax.text(5, 0.25, ar("التباين الأقوى في نحو ثلث اللوحة، والباقي يقود العين إليه"),
            ha="center", fontsize=10, color=GREY)
    return save(fig, "basic-still-life-techniques-wolf-fig4-composition.png")


# ---------------------------------------------------------------- fig 5
def fig_stage():
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("المسرح الكرتوني: فاتح ضد داكن"), fontsize=15, color=INK, pad=12)
    # stage: floor + two walls (one lit, one in shadow)
    ax.add_patch(Polygon([(1.0, 1.0), (9.0, 1.0), (9.0, 1.9), (1.0, 1.9)],
                         closed=True, facecolor="#e8dcc3", edgecolor=INK, linewidth=1))
    ax.add_patch(Polygon([(1.0, 1.9), (5.0, 1.9), (5.0, 5.0), (1.0, 5.0)],
                         closed=True, facecolor="#f4ecd8", edgecolor=INK, linewidth=1))
    ax.add_patch(Polygon([(5.0, 1.9), (9.0, 1.9), (9.0, 5.0), (5.0, 5.0)],
                         closed=True, facecolor="#4a4f5c", edgecolor=INK, linewidth=1))
    ax.text(3.35, 4.75, ar("جدار مضيء"), ha="center", fontsize=11, color=INK)
    ax.text(7.0, 4.6, ar("جدار مظلم"), ha="center", fontsize=11, color="white")
    # sun arrow
    ax.add_patch(FancyArrowPatch((0.4, 5.4), (2.3, 4.35),
                                 arrowstyle="->", mutation_scale=18, color=GOLD, lw=2.5))
    ax.text(0.4, 5.6, ar("الضوء"), ha="left", fontsize=11, color=GOLD)
    # jug: sunny side against dark wall, shadow side against light wall
    ax.add_patch(Ellipse((6.4, 3.0), 1.7, 2.2, facecolor="#e9ecef", edgecolor=INK, linewidth=1))
    ax.add_patch(Ellipse((5.75, 3.0), 0.55, 2.2, facecolor="#868e96", edgecolor="none"))
    ax.add_patch(Rectangle((6.2, 4.05), 0.4, 0.4, facecolor="#e9ecef", edgecolor=INK))
    # small dark bowl on lit side
    ax.add_patch(Ellipse((3.2, 2.35), 1.6, 0.9, facecolor="#343a40", edgecolor="none"))
    ax.text(6.4, 1.45, ar("جانب مضيء أمام خلفية داكنة"), ha="center", fontsize=10, color=INK)
    ax.text(3.2, 1.45, ar("جانب مظلم أمام خلفية فاتحة"), ha="center", fontsize=10, color=INK)
    ax.text(5, 0.35, ar("القاعدة: الفاتح ضد الداكن، والداكن ضد الفاتح"),
            ha="center", fontsize=11, color=GREY)
    return save(fig, "basic-still-life-techniques-wolf-fig5-stage.png")


# ---------------------------------------------------------------- fig 6
def fig_glass():
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("الزجاج والمعدن: ارسم الأشكال التي تراها"), fontsize=15, color=INK, pad=12)
    # glass vase (left): transparent body, stems as shapes, ellipse mouth
    ax.add_patch(Ellipse((3.0, 4.55), 1.5, 0.35, facecolor="#b8d8e8",
                         edgecolor=BLUE, linewidth=1.5))
    body = Polygon([(2.25, 4.5), (2.0, 2.4), (2.5, 1.3), (3.5, 1.3),
                    (4.0, 2.4), (3.75, 4.5)], closed=True,
                   facecolor="#cfe8f5", edgecolor=BLUE, linewidth=1.5, alpha=0.75)
    ax.add_patch(body)
    for x0, x1 in [(2.7, 3.1), (3.0, 2.8), (3.3, 3.4)]:
        ax.plot([x0, x1], [4.4, 1.7], color="#2f9e44", lw=3, solid_capstyle="round")
    ax.add_patch(Circle((3.1, 4.9), 0.22, facecolor="#e64980", edgecolor="none"))
    ax.add_patch(Circle((2.8, 5.15), 0.2, facecolor="#f2c200", edgecolor="none"))
    ax.add_patch(Polygon([(2.35, 3.6), (2.9, 3.3), (2.6, 2.2), (2.25, 2.6)],
                         closed=True, facecolor="white", edgecolor="none", alpha=0.8))
    ax.text(3.0, 0.85, ar("مزهرية زجاجية: بقع لا «زجاج»"), ha="center", fontsize=11, color=INK)
    # reflective pot (right): vertical bands = surroundings
    ax.add_patch(Ellipse((7.3, 4.3), 1.9, 0.5, facecolor="#adb5bd", edgecolor=INK, linewidth=1.2))
    ax.add_patch(Rectangle((6.35, 1.7), 1.9, 2.6, facecolor="#ced4da",
                           edgecolor=INK, linewidth=1.2))
    for x, c in [(6.55, "#495057"), (6.95, "#f8f9fa"), (7.35, "#868e96"),
                 (7.75, "#e9ecef"), (8.05, "#343a40")]:
        ax.add_patch(Rectangle((x, 1.7), 0.3, 2.6, facecolor=c, edgecolor="none"))
    ax.add_patch(Ellipse((7.3, 1.7), 1.9, 0.45, facecolor="#868e96", edgecolor=INK, linewidth=1))
    ax.text(7.3, 0.85, ar("إبريق عاكس: انعكاسات المحيط"), ha="center", fontsize=11, color=INK)
    ax.text(5, 5.6, ar("القطع الناقص يعمق كلما ابتعد عن مستوى العين"),
            ha="center", fontsize=10, color=GREY)
    ax.text(5, 0.3, ar("ضيّق عينيك حتى تبقى أهم النغمات فقط"),
            ha="center", fontsize=10, color=GREY)
    return save(fig, "basic-still-life-techniques-wolf-fig6-glass-metal.png")


def main():
    paths = [
        fig_value_scale(),
        fig_sphere(),
        fig_wheel(),
        fig_composition(),
        fig_stage(),
        fig_glass(),
    ]
    print("value steps:", [f"{v:.2f}" for v in value_steps()])
    print("depth shade near/far:", f"{depth_shade(0.0):.2f} / {depth_shade(1.0):.2f}")
    ok = all(check(p) for p in paths)
    print(f"figures: {len(paths)} -> {'checks passed' if ok else 'CHECKS FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
