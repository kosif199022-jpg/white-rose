#!/usr/bin/env python3
"""Hulme, Flower Painting in Water Colours (1880), second edition.

Original code written for the Living Pen lesson
archive/hulme-flower-painting-water-colours.md. It executes the book's
procedures as computable models (no book text is reproduced):

* the working palette: moist colours preferred, pans over tubes,
  sable over camel hair, wide mixing space
* light wash first, darks worked over it; white paper left for lights
* crocus: purple ground (crimson lake + cobalt), yellow centre left
  white first, streaks in a stronger tint of the same colour
* poppy: transparent red (gamboge + crimson lake) instead of opaque
  vermilion; angular crumpled petals; pale green centre left white
* rose: every petal its own study in foreshortening; ground of rose
  madder, deeper crimson lake, carmine at the heart
* serrated leaf: bounding line first, serrations cut out after,
  mid-rib drawn first; leaves foreshortened at many angles

Stdlib + matplotlib only. Six figures, deterministic.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Wedge, Circle
import arabic_reshaper
from bidi.algorithm import get_display

matplotlib.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def petal(ax, cx, cy, length, width, angle_deg, color, alpha=0.9, zorder=2):
    """One pointed petal as a rotated ellipse."""
    e = Ellipse((cx, cy), width, length, angle=angle_deg,
                facecolor=color, edgecolor="#5a2a3a", linewidth=0.7,
                alpha=alpha, zorder=zorder)
    ax.add_patch(e)


# ---------------------------------------------------------- fig 1: palette
# Book's pigments, grouped as the text groups them: reds, yellows, blues,
# greens (mixed), greys/browns, whites/blacks.
PALETTE = [
    ("قرمزي", "#a0122e"), ("كوبالت", "#2f5fb0"), ("كادميوم", "#f2c200"),
    ("جامبوج", "#e0a800"), ("رمادي", "#6a6f7a"), ("أزرق بروسي", "#123a6e"),
    ("سيبيا", "#5a4632"), ("زنجفر", "#d9381e"), ("أصفر هندي", "#e8b820"),
    ("سيينا محروقة", "#8a4a22"), ("وردي", "#c25a7a"), ("قرمزي فاتح", "#c2183f"),
    ("أزرق فرنسي", "#1f3fa0"), ("أسود مصباح", "#1a1a1a"), ("أبيض صيني", "#f5f2e8"),
    ("بني", "#6b3a1e"), ("أخضر غامق", "#2a5a2a"), ("أخضر فاتح", "#5a8a3a"),
]


def fig1_palette():
    fig, ax = plt.subplots(figsize=(8, 6.2))
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 4.0)
    ax.axis("off")
    ax.set_title(ar("لوحة ألوان هولم: ألوان رطبة في علب، لا أنابيب"), fontsize=13)
    for i, (name, hexcol) in enumerate(PALETTE):
        r, c = divmod(i, 6)
        x, y = c, 3.1 - r * 1.0
        ax.add_patch(plt.Rectangle((x + 0.08, y - 0.28), 0.84, 0.56,
                                   facecolor=hexcol, edgecolor="#333333",
                                   linewidth=0.8))
        ax.text(x + 0.5, y - 0.48, ar(name), ha="center", va="top", fontsize=9)
    ax.text(3, 0.08, ar("الرطب أفضل من الجاف، والعلب أفضل من الأنابيب"),
            ha="center", fontsize=10)
    return save(fig, "hulme-flower-painting-water-colours-fig1.png")


# ------------------------------------------------- fig 2: wash ladder
def fig2_wash_ladder():
    fig, axes = plt.subplots(1, 5, figsize=(9, 3.2))
    fig.suptitle(ar("الغسلة بالطبقات: من الفاتح إلى العميق"), fontsize=13)
    stages = [
        ("ورق أبيض", (1, 1, 1)),
        ("غسلة أولى", (0.93, 0.80, 0.82)),
        ("غسلة ثانية", (0.85, 0.58, 0.64)),
        ("ظلال", (0.68, 0.28, 0.38)),
        ("أعمق ظل", (0.45, 0.10, 0.20)),
    ]
    for ax, (label, col) in zip(axes, stages):
        ax.add_patch(plt.Rectangle((0.05, 0.1), 0.9, 0.8, facecolor=col,
                                   edgecolor="#333333"))
        ax.set_title(ar(label), fontsize=10)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
    fig.text(0.5, 0.02, ar("الفاتح أولا دائما، ثم الداكن فوقه"), ha="center",
             fontsize=10)
    return save(fig, "hulme-flower-painting-water-colours-fig2.png")


# ------------------------------------------------------- fig 3: crocus
def fig3_crocus():
    fig, ax = plt.subplots(figsize=(5, 6))
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3.2, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الزعفران: أرضية بنفسجية وقلب أصفر يترك أبيض أولا"),
                 fontsize=12)
    # Six purple petals: crimson lake + cobalt, crimson predominating.
    purple = "#7a2a6e"
    deep = "#5a1a52"
    for k in range(6):
        ang = math.radians(k * 60 + 15)
        dx, dy = 1.15 * math.cos(ang), 1.15 * math.sin(ang)
        petal(ax, dx, dy, 3.4, 1.5, math.degrees(ang) + 90, purple)
        # streakings in a stronger tint of the same colour
        ax.plot([0.35 * math.cos(ang), 1.9 * math.cos(ang)],
                [0.35 * math.sin(ang), 1.9 * math.sin(ang)],
                color=deep, linewidth=1.4)
    # Yellow centre: left white first, then cadmium yellow.
    ax.add_patch(Circle((0, 0), 0.62, facecolor="#f2c200",
                        edgecolor="#8a6a00", linewidth=0.8, zorder=3))
    for k in range(5):
        ang = math.radians(k * 72)
        ax.plot([0, 0.5 * math.cos(ang)], [0, 0.5 * math.sin(ang)],
                color="#8a6a00", linewidth=1.0, zorder=4)
    # Stem and narrow leaves.
    ax.plot([0, 0], [-3.1, -1.6], color="#2a5a2a", linewidth=3)
    ax.plot([-0.5, -1.4], [-2.6, -1.2], color="#3a6a2a", linewidth=2)
    ax.plot([0.5, 1.4], [-2.6, -1.2], color="#3a6a2a", linewidth=2)
    return save(fig, "hulme-flower-painting-water-colours-fig3.png")


# -------------------------------------------------------- fig 4: poppy
def fig4_poppy():
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.set_xlim(-3, 3)
    ax.set_ylim(-2.5, 2.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الخشخاش: أحمر شفاف لا زنجفر معتم، وتجعّد زاوي"),
                 fontsize=12)
    # Four crumpled petals, transparent red (gamboge + crimson lake).
    red = "#c22222"
    for (cx, cy, w, l, ang) in [(-1.1, 0.9, 2.6, 2.2, 35),
                                (1.1, 0.9, 2.6, 2.2, -35),
                                (-1.0, -0.7, 2.4, 2.0, -25),
                                (1.0, -0.7, 2.4, 2.0, 25)]:
        petal(ax, cx, cy, l, w, ang, red, alpha=0.85)
    # Abrupt angular folds: darker creases.
    for (x0, y0, x1, y1) in [(-1.6, 1.6, -0.4, 0.6), (1.6, 1.6, 0.4, 0.6),
                             (-1.5, -1.2, -0.3, -0.2), (1.5, -1.2, 0.3, -0.2)]:
        ax.plot([x0, x1], [y0, y1], color="#7a1010", linewidth=1.6)
    # Pale green centre, left white first in the book's order.
    ax.add_patch(Circle((0, 0.1), 0.55, facecolor="#a8c686",
                        edgecolor="#3a5a2a", linewidth=1.0, zorder=3))
    for k in range(9):
        ang = math.radians(k * 40)
        ax.plot([0.55 * math.cos(ang), 0.8 * math.cos(ang)],
                [0.1 + 0.55 * math.sin(ang), 0.1 + 0.8 * math.sin(ang)],
                color="#1a1a1a", linewidth=1.4, zorder=4)
    ax.plot([0, 0], [-2.4, -1.6], color="#2a5a2a", linewidth=3)
    return save(fig, "hulme-flower-painting-water-colours-fig4.png")


# ---------------------------------------------------------- fig 5: rose
def fig5_rose():
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الوردة: كل بتلة دراسة مستقلة في التقصير"), fontsize=12)
    # Concentric petal arcs: outer rose madder, deeper crimson lake,
    # carmine at the heart.
    rings = [("#c25a7a", 2.7, 0.55), ("#a02848", 2.0, 0.5),
             ("#7a1630", 1.3, 0.45), ("#c2183f", 0.6, 0.4)]
    for color, r, w in rings:
        for k in range(5):
            a0 = k * 72 + 10
            ax.add_patch(Wedge((0, 0), r, a0, a0 + 62, width=w,
                               facecolor=color, edgecolor="#5a1020",
                               linewidth=0.7, alpha=0.9))
    ax.add_patch(Circle((0, 0), 0.35, facecolor="#e02850",
                        edgecolor="#5a1020", linewidth=0.8, zorder=5))
    # Foliage: rich translucent green where light passes through.
    for (x, y, ang) in [(-2.2, -2.0, -30), (2.2, -2.0, 30), (0, -2.6, 90)]:
        e = Ellipse((x, y), 1.6, 0.8, angle=ang, facecolor="#3a7a2a",
                    edgecolor="#1a4a1a", linewidth=0.8)
        ax.add_patch(e)
    ax.plot([0, 0], [-2.4, -1.4], color="#2a5a2a", linewidth=3)
    return save(fig, "hulme-flower-painting-water-colours-fig5.png")


# --------------------------------------- fig 6: serrated leaf + foreshorten
def fig6_leaf():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    fig.suptitle(ar("الورقة المسننة والتقصير المنظوري"), fontsize=13)
    ax = axes[0]
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("خط محيطي أولا ثم قص الأسنان"), fontsize=11)
    # Bounding line (dashed) then serrated outline cut from it.
    t = [i * 0.2 for i in range(26)]
    ax.plot([1.3 * math.sin(v) for v in t],
            [-2.2 + 0.18 * i for i, v in enumerate(t)],
            color="#999999", linestyle="--", linewidth=1.0)
    xs, ys = [], []
    for i in range(21):
        y = -2.0 + i * 0.2
        w = 1.2 * math.sin(math.pi * (i / 20.0)) + 0.05
        xs.append(w if i % 2 == 0 else w * 0.72)
        ys.append(y)
    for i in range(20, -1, -1):
        y = -2.0 + i * 0.2
        w = 1.2 * math.sin(math.pi * (i / 20.0)) + 0.05
        xs.append(-(w if i % 2 == 0 else w * 0.72))
        ys.append(y)
    ax.add_patch(Polygon(list(zip(xs, ys)), closed=True,
                         facecolor="#7ab648", edgecolor="#1a4a1a",
                         linewidth=1.2))
    ax.plot([0, 0], [-2.0, 2.0], color="#1a4a1a", linewidth=1.4)
    ax = axes[1]
    ax.set_xlim(-3, 3)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("أوراق بزوايا مختلفة لا مواجهة كلها"), fontsize=11)
    # Leaves leaving the stem in various directions, some facing us,
    # others receding at angles.
    ax.plot([0, 0], [-2.3, 2.3], color="#2a5a2a", linewidth=2.5)
    for (x, y, ang, w, l) in [(-1.3, 1.2, 60, 1.5, 0.9), (1.4, 0.9, -55, 1.4, 0.8),
                              (-1.2, -0.2, 25, 1.1, 0.6), (1.3, -0.5, -20, 1.0, 0.55),
                              (-0.9, -1.5, 75, 1.3, 0.8), (0.9, -1.7, -75, 1.3, 0.8)]:
        e = Ellipse((x, y), w, l, angle=ang, facecolor="#4a8a2a",
                    edgecolor="#1a4a1a", linewidth=0.9)
        ax.add_patch(e)
    return save(fig, "hulme-flower-painting-water-colours-fig6.png")


def main():
    paths = [
        fig1_palette(),
        fig2_wash_ladder(),
        fig3_crocus(),
        fig4_poppy(),
        fig5_rose(),
        fig6_leaf(),
    ]
    for p in paths:
        print(p, os.path.getsize(p))
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
