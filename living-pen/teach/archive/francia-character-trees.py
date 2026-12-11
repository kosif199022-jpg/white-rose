#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Francia, Progressive Lessons tending to elucidate the character of trees
(1813) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson francia-character-trees.md):
  R1  character is the distinguishing stamp that names the tree
  R2  study in three stages: leaf, branch, whole tree
  R3  copy exactly, then free copy, then draw from memory
  R4  oak: clusters of five or six leaves, horizontal thrust
  R5  elm: small close leaves, round masses, branches every way
  R6  chestnut: large long leaf, wide spread, deep shade
  R7  beech: pointed top, sweeping branches, silvery bark
  R8  willow: long pointed leaf bending down, vertical shoots
  R9  weeping willow: same leafage on circularly drooping branches
  R10 poplar: round pointed leaf shooting up, light lofty column
  R11 Scotch fir: branches almost horizontal, leaves growing up
  R12 Norway fir: branches bending down, feathered leafage
  R13 ash: long leaf, circular clusters, most playful tree
  R14 sycamore: lofty spreading, largest leaf, vine-like form
  R15 birch: playful trembling tree, light colour, small leaf
  R16 keep the outline visible; do not paint it away
  R17 greys come from indigo and Indian red
  R18 compound green from indigo, gamboge and Vandyke brown
  R19 tint strength rises and falls with the water used
  R20 scenery stays secondary and cold to give value to the tree

Run:  python3 francia-character-trees.py
Outputs (in this directory):
  francia-fig1-stages.png
  francia-fig2-three-trees.png
  francia-fig3-firs.png
  francia-fig4-willows.png
  francia-fig5-poplar-beech.png
  francia-fig6-tints.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

PAPER = "#f5efdd"
INK = "#3a3128"
GREEN_DARK = "#3d5a33"
GREEN_MID = "#5d7d43"
GREEN_LIGHT = "#8aa465"
GREEN_WARM = "#a8a05c"
BARK = "#7a5a3e"
BARK_DARK = "#5a4028"
SKY = "#dfe8e4"


def ar(text):
    """Shape and reorder Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def leaf_shape(ax, cx, cy, size, angle_deg, color, edge=INK):
    """One simple lobed leaf: an ellipse with a wavy edge."""
    t = np.linspace(0, 2 * np.pi, 60)
    r = 1.0 + 0.12 * np.sin(5 * t)
    xs = r * np.cos(t) * size
    ys = r * np.sin(t) * size * 0.45
    ang = np.deg2rad(angle_deg)
    xr = xs * np.cos(ang) - ys * np.sin(ang) + cx
    yr = xs * np.sin(ang) + ys * np.cos(ang) + cy
    ax.fill(xr, yr, color=color, edgecolor=edge, lw=0.8, zorder=3)
    ax.plot([cx, cx + 0.8 * size * np.cos(ang)],
            [cy, cy + 0.8 * size * np.sin(ang)],
            color=edge, lw=0.7, zorder=4)

def pointed_leaf(ax, cx, cy, length, tilt_deg, color):
    """Long pointed leaf drooping downward: two quadratic curves meeting at a tip."""
    tilt = np.deg2rad(tilt_deg)
    tx = cx + length * np.sin(tilt)
    ty = cy - length * np.cos(tilt)
    w = length * 0.16
    t = np.linspace(0, 1, 25)
    lx = (1 - t) ** 2 * (cx - w) + 2 * (1 - t) * t * (cx - w * 0.9) + t ** 2 * tx
    ly = (1 - t) ** 2 * cy + 2 * (1 - t) * t * (cy - length * 0.55) + t ** 2 * ty
    rx = (1 - t) ** 2 * tx + 2 * (1 - t) * t * (cx + w * 0.9) + t ** 2 * (cx + w)
    ry = (1 - t) ** 2 * ty + 2 * (1 - t) * t * (cy - length * 0.55) + t ** 2 * cy
    ax.fill(np.concatenate([lx, rx]), np.concatenate([ly, ry]),
            color=color, edgecolor=INK, lw=0.7, zorder=3)
    ax.plot([cx, tx], [cy, ty], color=INK, lw=0.6, zorder=4)



def branch(ax, x, y, angle_deg, length, width, depth, color=BARK_DARK):
    """Recursive branch; returns end points for foliage placement."""
    if depth == 0 or length < 0.05:
        return [(x, y)]
    ang = np.deg2rad(angle_deg)
    x2 = x + length * np.cos(ang)
    y2 = y + length * np.sin(ang)
    ax.plot([x, x2], [y, y2], color=color, lw=width,
            solid_capstyle="round", zorder=2)
    ends = []
    for delta, frac in ((-28, 0.62), (24, 0.58), (-6, 0.45)):
        ends += branch(ax, x2, y2, angle_deg + delta, length * frac,
                       max(width * 0.6, 0.6), depth - 1, color)
    return ends


def foliage(ax, points, rx, ry, color, alpha=0.85, n=3):
    """Cloud of overlapping ellipses around branch ends."""
    rng = np.random.default_rng(7)
    for (x, y) in points:
        for _ in range(n):
            dx = rng.normal(0, rx * 0.45)
            dy = rng.normal(0, ry * 0.45)
            e = Ellipse((x + dx, y + dy), rx * 2, ry * 2,
                        angle=rng.uniform(-25, 25),
                        facecolor=color, edgecolor="none",
                        alpha=alpha, zorder=3)
            ax.add_patch(e)


def ground(ax, y=0.0):
    ax.add_patch(Rectangle((-1.2, -0.25), 2.4, 0.25 + y,
                           facecolor="#b9b98a", edgecolor="none", zorder=0))


def new_fig(title):
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    fig.suptitle(ar(title), fontsize=15, color=INK, y=0.96)
    return fig, ax


def save(fig, name):
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, facecolor=PAPER)
    plt.close(fig)
    print("wrote", name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1
# Plate I method: leaf, then branch, then whole tree.
fig, ax = new_fig("الطريقة التدريجية ورقة ثم غصن ثم شجرة كاملة")
ax.set_xlim(0, 3)
ax.set_ylim(0, 2.1)
ax.axis("off")

ax.text(0.5, 1.95, ar("الورقة"), ha="center", fontsize=13, color=INK)
leaf_shape(ax, 0.5, 1.45, 0.34, 35, GREEN_MID)
leaf_shape(ax, 0.5, 1.05, 0.26, -25, GREEN_LIGHT)
ax.text(0.5, 0.45, ar("شكل الورقة وحافتها"), ha="center",
        fontsize=10, color=INK)

ax.text(1.5, 1.95, ar("الغصن"), ha="center", fontsize=13, color=INK)
ax.plot([1.5, 1.5], [0.75, 1.75], color=BARK_DARK, lw=2.5, zorder=2)
for ang, ln in ((55, 0.45), (-50, 0.42), (70, 0.35), (-65, 0.33)):
    a = np.deg2rad(ang)
    ax.plot([1.5, 1.5 + ln * np.cos(a)], [1.45, 1.45 + ln * np.sin(a)],
            color=BARK_DARK, lw=1.4, zorder=2)
leaf_shape(ax, 1.78, 1.72, 0.13, 30, GREEN_MID)
leaf_shape(ax, 1.24, 1.70, 0.13, -30, GREEN_MID)
leaf_shape(ax, 1.80, 1.55, 0.12, 55, GREEN_LIGHT)
leaf_shape(ax, 1.22, 1.52, 0.12, -55, GREEN_LIGHT)
leaf_shape(ax, 1.50, 1.80, 0.12, 90, GREEN_MID)
ax.text(1.5, 0.45, ar("اتصال الورق وترتيبه"), ha="center",
        fontsize=10, color=INK)

ax.text(2.5, 1.95, ar("الشجرة"), ha="center", fontsize=13, color=INK)
ends = branch(ax, 2.5, 0.55, 90, 0.55, 4.0, 3)
foliage(ax, ends, 0.16, 0.11, GREEN_MID, n=2)
foliage(ax, [(2.5, 1.55)], 0.20, 0.13, GREEN_DARK, n=2)
ax.text(2.5, 0.45, ar("الهيئة العامة للشجرة"), ha="center",
        fontsize=10, color=INK)
save(fig, "francia-fig1-stages.png")

# ---------------------------------------------------------------- fig 2
# Three characters side by side: oak, elm, ash.
fig, ax = new_fig("ثلاث شخصيات بلوط ودردار ومران")
ax.set_xlim(0, 3)
ax.set_ylim(0, 2.2)
ax.axis("off")

# Oak: thick trunk, abrupt horizontal branches, clustered masses.
ax.text(0.5, 2.05, ar("البلوط"), ha="center", fontsize=13, color=INK)
ax.plot([0.5, 0.5], [0.15, 1.0], color=BARK, lw=9,
        solid_capstyle="round", zorder=2)
ax.plot([0.5, 0.18], [0.95, 1.25], color=BARK_DARK, lw=4, zorder=2)
ax.plot([0.5, 0.92], [0.9, 1.2], color=BARK_DARK, lw=4, zorder=2)
ax.plot([0.5, 0.5], [1.0, 1.45], color=BARK_DARK, lw=3, zorder=2)
for cx, cy in [(0.22, 1.35), (0.95, 1.3), (0.5, 1.6), (0.32, 1.25),
               (0.7, 1.25)]:
    ax.add_patch(Ellipse((cx, cy), 0.42, 0.28, facecolor=GREEN_DARK,
                         edgecolor="none", alpha=0.9, zorder=3))
ax.text(0.5, 0.02, ar("فروع أفقية قوية"), ha="center",
        fontsize=10, color=INK)

# Elm: round mass, branches up at top, horizontal middle, down below.
ax.text(1.5, 2.05, ar("الدردار"), ha="center", fontsize=13, color=INK)
ax.plot([1.5, 1.5], [0.15, 0.85], color=BARK, lw=6,
        solid_capstyle="round", zorder=2)
ax.plot([1.5, 1.25], [0.8, 1.35], color=BARK_DARK, lw=2, zorder=2)
ax.plot([1.5, 1.75], [0.8, 1.35], color=BARK_DARK, lw=2, zorder=2)
ax.plot([1.5, 1.5], [0.85, 1.5], color=BARK_DARK, lw=2, zorder=2)
for cx, cy, rx in [(1.5, 1.35, 0.55), (1.5, 1.05, 0.5), (1.5, 1.65, 0.42)]:
    ax.add_patch(Ellipse((cx, cy), rx, 0.34, facecolor=GREEN_MID,
                         edgecolor="none", alpha=0.9, zorder=3))
ax.text(1.5, 0.02, ar("كتل مستديرة متدلية"), ha="center",
        fontsize=10, color=INK)

# Ash: light airy, long drooping branches, circular clusters.
ax.text(2.5, 2.05, ar("المران"), ha="center", fontsize=13, color=INK)
ax.plot([2.5, 2.5], [0.15, 1.0], color=BARK, lw=4.5,
        solid_capstyle="round", zorder=2)
for dx, dy in [(-0.35, 0.55), (0.35, 0.5), (-0.2, 0.85), (0.2, 0.8)]:
    ax.plot([2.5, 2.5 + dx], [1.0, 1.0 + dy], color=BARK_DARK,
            lw=1.6, zorder=2)
    ax.add_patch(Ellipse((2.5 + dx, 1.0 + dy), 0.34, 0.2,
                         facecolor=GREEN_LIGHT, edgecolor="none",
                         alpha=0.9, zorder=3))
ax.add_patch(Ellipse((2.5, 1.55), 0.4, 0.22, facecolor=GREEN_LIGHT,
                     edgecolor="none", alpha=0.9, zorder=3))
ax.text(2.5, 0.02, ar("أكثر الأشجار مرحا"), ha="center",
        fontsize=10, color=INK)
save(fig, "francia-fig2-three-trees.png")

# ---------------------------------------------------------------- fig 3
# Firs: Scotch fir horizontal branches, Norway fir downward feathers.
fig, ax = new_fig("التنوب فرع أفقي وريش متدل")
ax.set_xlim(0, 2)
ax.set_ylim(0, 2.2)
ax.axis("off")

ax.text(0.5, 2.05, ar("التنوب الأسكتلندي"), ha="center",
        fontsize=12, color=INK)
ax.plot([0.5, 0.5], [0.15, 1.75], color=BARK_DARK, lw=3, zorder=2)
for y, ln in [(1.6, 0.32), (1.35, 0.38), (1.05, 0.42), (0.7, 0.4)]:
    ax.plot([0.5, 0.5 - ln], [y, y + 0.06], color=BARK_DARK, lw=1.8,
            zorder=2)
    ax.plot([0.5, 0.5 + ln], [y, y + 0.06], color=BARK_DARK, lw=1.8,
            zorder=2)
    for sx in (-1, 1):
        for k in range(3):
            xx = 0.5 + sx * ln * (0.35 + 0.3 * k)
            ax.add_patch(Ellipse((xx, y + 0.1), 0.16, 0.07,
                                 facecolor=GREEN_DARK, edgecolor="none",
                                 alpha=0.9, zorder=3))
ax.text(0.5, 0.02, ar("الفروع أفقية والورق صاعد"), ha="center",
        fontsize=10, color=INK)

ax.text(1.5, 2.05, ar("التنوب النرويجي"), ha="center",
        fontsize=12, color=INK)
ax.plot([1.5, 1.5], [0.15, 1.8], color=BARK_DARK, lw=3, zorder=2)
for y, ln in [(1.65, 0.3), (1.4, 0.36), (1.1, 0.4), (0.75, 0.38)]:
    ax.plot([1.5, 1.5 - ln], [y, y - 0.22], color=BARK_DARK, lw=1.8,
            zorder=2)
    ax.plot([1.5, 1.5 + ln], [y, y - 0.22], color=BARK_DARK, lw=1.8,
            zorder=2)
    for sx in (-1, 1):
        for k in range(4):
            xx = 1.5 + sx * ln * (0.3 + 0.22 * k)
            yy = y - 0.22 * (0.3 + 0.22 * k) - 0.05
            ax.add_patch(Ellipse((xx, yy), 0.13, 0.05, angle=-25 * sx,
                                 facecolor=GREEN_MID, edgecolor="none",
                                 alpha=0.9, zorder=3))
ax.text(1.5, 0.02, ar("الفروع منحنية والورق ريش"), ha="center",
        fontsize=10, color=INK)
save(fig, "francia-fig3-firs.png")

# ---------------------------------------------------------------- fig 4
# Willows: common willow vertical shoots, weeping willow circular droop.
fig, ax = new_fig("الصفصاف براعم قائمة وأغصان متدلية دائرية")
ax.set_xlim(0, 2)
ax.set_ylim(0, 2.2)
ax.axis("off")

ax.text(0.5, 2.05, ar("الصفصاف العادي"), ha="center",
        fontsize=12, color=INK)
ax.plot([0.5, 0.5], [0.15, 1.0], color=BARK_DARK, lw=7,
        solid_capstyle="round", zorder=2)
for dx in (-0.18, -0.06, 0.08, 0.2):
    ax.plot([0.5, 0.5 + dx], [1.0, 1.75], color=BARK_DARK, lw=1.6,
            zorder=2)
    for k in range(3):
        yy = 1.25 + 0.18 * k
        xx = 0.5 + dx * (0.3 + 0.35 * k)
        pointed_leaf(ax, xx, yy, 0.22, dx * 60, GREEN_MID)
ax.text(0.5, 0.02, ar("البراعم قائمة مستقيمة"), ha="center",
        fontsize=10, color=INK)

ax.text(1.5, 2.05, ar("الصفصاف الباكي"), ha="center",
        fontsize=12, color=INK)
ax.plot([1.5, 1.62], [0.15, 1.15], color=BARK_DARK, lw=6,
        solid_capstyle="round", zorder=2)
ax.plot([1.62, 1.1], [1.15, 1.55], color=BARK_DARK, lw=2.5, zorder=2)
ax.plot([1.62, 1.95], [1.15, 1.5], color=BARK_DARK, lw=2.5, zorder=2)
rng = np.random.default_rng(3)
for cx in np.linspace(1.08, 1.88, 14):
    top = 1.55 - 0.35 * abs(cx - 1.52)
    for k in range(4):
        yy = top - 0.22 * k
        xx = cx + rng.normal(0, 0.03)
        pointed_leaf(ax, xx, yy, 0.20, rng.uniform(-18, 18), GREEN_MID)
ax.text(1.5, 0.02, ar("الأغصان تنحني دائريا للأسفل"), ha="center",
        fontsize=10, color=INK)
save(fig, "francia-fig4-willows.png")

# ---------------------------------------------------------------- fig 5
# Poplar column with a small thorn breaking uniformity; beech trunk.
fig, ax = new_fig("الحور عمود خفيف والزان جذع فضي")
ax.set_xlim(0, 2)
ax.set_ylim(0, 2.2)
ax.axis("off")

ax.text(0.5, 2.05, ar("الحور اللومباردي"), ha="center",
        fontsize=12, color=INK)
ax.plot([0.5, 0.5], [0.15, 0.55], color=BARK_DARK, lw=3, zorder=2)
rng = np.random.default_rng(11)
for k in range(46):
    yy = 0.55 + rng.uniform(0, 1.25)
    xx = 0.5 + rng.normal(0, 0.09 * max(0.25, 1.9 - yy))
    ax.add_patch(Ellipse((xx, yy), 0.16, 0.09, angle=rng.uniform(-20, 20),
                         facecolor=GREEN_DARK, edgecolor="none",
                         alpha=0.9, zorder=3))
ax.plot([0.5, 0.5], [0.55, 1.85], color=BARK_DARK, lw=1.2, zorder=4)
# Small thorn breaking the vertical.
ax.plot([0.78, 0.78], [0.15, 0.5], color=BARK_DARK, lw=2.5, zorder=2)
ax.add_patch(Ellipse((0.78, 0.62), 0.3, 0.18, facecolor=GREEN_WARM,
                     edgecolor="none", alpha=0.95, zorder=3))
ax.text(0.5, 0.02, ar("عمود ضيق وشوكة تكسر الرتابة"), ha="center",
        fontsize=10, color=INK)

ax.text(1.5, 2.05, ar("الزان"), ha="center", fontsize=12, color=INK)
ax.plot([1.5, 1.5], [0.15, 1.1], color="#c9c2b2", lw=10,
        solid_capstyle="round", zorder=2)
for y in (0.35, 0.55, 0.75, 0.95):
    ax.plot([1.42, 1.58], [y, y + 0.02], color="#8f887a", lw=1.4,
            zorder=3)
ax.plot([1.5, 1.2], [1.1, 1.6], color=BARK_DARK, lw=2, zorder=2)
ax.plot([1.5, 1.8], [1.1, 1.65], color=BARK_DARK, lw=2, zorder=2)
ax.plot([1.5, 1.5], [1.1, 1.85], color=BARK_DARK, lw=2, zorder=2)
for cx, cy in [(1.2, 1.7), (1.8, 1.75), (1.35, 1.55),
               (1.65, 1.55)]:
    ax.add_patch(Ellipse((cx, cy), 0.34, 0.2, facecolor=GREEN_DARK,
                         edgecolor="none", alpha=0.9, zorder=3))
ax.add_patch(Polygon([(1.33, 1.76), (1.67, 1.76), (1.5, 1.95)], closed=True,
                     facecolor=GREEN_DARK, edgecolor="none", alpha=0.9, zorder=3))
ax.text(1.5, 0.02, ar("قمة مدببة وجذع مخطط أفقيا"), ha="center",
        fontsize=10, color=INK)
save(fig, "francia-fig5-poplar-beech.png")

# ---------------------------------------------------------------- fig 6
# Table of tints: base pigments and their compounds.
fig, ax = new_fig("جدول الأصباغ ومركباتها")
ax.set_xlim(0, 4)
ax.set_ylim(-0.15, 3)
ax.axis("off")

swatches = [
    ("غامبوج", "#d8a723", 0.5, 2.55),
    ("نيلي", "#1f3a5f", 1.5, 2.55),
    ("لاك", "#a03a4e", 2.5, 2.55),
    ("مغرة صفراء", "#c9973f", 3.5, 2.55),
    ("أحمر هندي", "#8a3b2a", 0.5, 1.75),
    ("بني فان دايك", "#5a3a26", 1.5, 1.75),
    ("سيينا محروقة", "#9a5a30", 2.5, 1.75),
    ("أحمر فاتح", "#b0563a", 3.5, 1.75),
]
for name, color, x, y in swatches:
    ax.add_patch(Rectangle((x - 0.42, y - 0.22), 0.84, 0.44,
                           facecolor=color, edgecolor=INK, lw=0.8,
                           zorder=3))
    ax.text(x, y - 0.38, ar(name), ha="center", fontsize=10, color=INK)
ax.text(2.0, 1.12, ar("مركبات من الجدول"), ha="center",
        fontsize=13, color=INK)
compounds = [
    ("رمادي", "#8a8d90", "نيلي وأحمر هندي"),
    ("رمادي دافئ", "#8d7f74", "نيلي وأحمر هندي ولاك"),
    ("أخضر مركب", "#4d6b35", "غامبوج ونيلي وبني فان دايك"),
    ("أخضر فاتح", "#7d9a4e", "غامبوج ونيلي أقل"),
]
for i, (name, color, mix) in enumerate(compounds):
    x = 0.5 + i
    ax.add_patch(Rectangle((x - 0.42, 0.30), 0.84, 0.4,
                           facecolor=color, edgecolor=INK, lw=0.8,
                           zorder=3))
    ax.text(x, 0.14, ar(name), ha="center", fontsize=10, color=INK)
    ax.text(x, -0.06, ar(mix), ha="center", fontsize=8, color=INK)
save(fig, "francia-fig6-tints.png")

print("all six figures done")
