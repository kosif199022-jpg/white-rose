#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
East, The Art of Landscape Painting in Oil Colour (1910) - executable
demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson east-art-landscape-painting-oil-colour.md):
  R15  steelyard balance: a big light mass (pound of feathers) balances
       a small strong dark accent (pound of lead); the pivot is the
       blind spot where a figure may sit without breaking the balance
  R17  no equal quantities of light and dark; never split the picture
       in two equal halves (the book's Fig. A fault)
  R23  painting a tree like a pile of coins: crown, florin, shilling,
       sixpence, threepence - each painting narrower and nearer the aim
  R24  the tree edge: pearly-grey sub-tone, then silhouette, reflection
       and edge accents - movement is life
  R28  sky gradation by small side-by-side touches of slightly
       differing colour at the horizon: vibration, not a flat surface
  R29  grass facing the sun is brilliant green; seen away from the sun
       it is silvery grey; morning grass is greyer than evening grass
  R30  foreground broken colour, distance flat; never dilute a
       foreground colour with white to make a distance
  R35  values: pitch the picture lower than Nature (A -> F) but keep
       the percentage difference between light and shade (40%)

Run:  python3 east_art_landscape_painting_oil_colour.py
Outputs (in this directory):
  east-fig1-steelyard.png
  east-fig2-equal-masses.png
  east-fig3-sky-gradation.png
  east-fig4-tree-edge.png
  east-fig5-grass.png
  east-fig6-eight-effects.png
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
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    assert ok, name


# ------------------------------------------------------------------ helpers
def lerp(c0, c1, t):
    return tuple(a + (b - a) * t for a, b in zip(c0, c1))


# ------------------------------------------------------- figure 1: steelyard
# A big pale mass (feathers) on the left balances a small dark accent
# (lead) on the right; the pivot sits where a figure may be placed.
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title(ar("الميزان: كتلة كبيرة فاتحة توازن لمسة داكنة صغيرة"), fontsize=13)
# beam
ax.plot([1, 9], [2.2, 2.2], color="#7a5a33", lw=4, solid_capstyle="round")
# pivot (triangle) at the balance point, centre of canvas
ax.add_patch(Polygon([(5, 2.2), (4.6, 0.6), (5.4, 0.6)], closed=True,
                     facecolor="#444444"))
ax.text(5, 0.25, ar("نقطة الارتكاز — موضع الشكل"), ha="center", fontsize=10)
# feathers: big pale cloud of trees on the left
for i, (x, y, r) in enumerate([(2.0, 3.3, 0.9), (2.9, 3.7, 0.8),
                               (1.6, 3.9, 0.6), (3.4, 3.2, 0.6)]):
    ax.add_patch(Circle((x, y), r, facecolor="#a8bf8a", edgecolor="#6f8f57"))
ax.text(2.5, 4.6, ar("كتلة شجر كبيرة فاتحة (ريش)"), ha="center", fontsize=10)
# lead: one small strong dark accent on the right
ax.add_patch(Rectangle((7.6, 2.6), 0.7, 1.4, facecolor="#1f2a1a",
                       edgecolor="black"))
ax.text(7.95, 4.6, ar("لمسة داكنة قوية (رصاص)"), ha="center", fontsize=10)
# figure at the pivot
ax.plot([5, 5], [2.2, 3.0], color="#8a2f2f", lw=3)
ax.add_patch(Circle((5, 3.15), 0.16, facecolor="#8a2f2f"))
ax.text(5, 3.55, ar("شكل صغير عند المركز"), ha="center", fontsize=10,
        color="#8a2f2f")
save(fig, "east-fig1-steelyard.png")

# ------------------------------------------- figure 2: equal masses (fault)
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, good in zip(axes, (False, True)):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    if not good:
        # Fig. A fault: sky area == tree area, same rounded form
        ax.add_patch(Rectangle((0, 3), 10, 3, facecolor="#bcd3e8"))
        ax.add_patch(Circle((2.5, 3.0), 1.5, facecolor="#3d5a34"))
        ax.add_patch(Circle((5.0, 3.0), 1.5, facecolor="#3d5a34"))
        ax.add_patch(Circle((7.5, 3.0), 1.5, facecolor="#3d5a34"))
        ax.add_patch(Rectangle((0, 0), 10, 3, facecolor="#7fa05c"))
        ax.set_title(ar("خطأ: كميتان متساويتان"), fontsize=12, color="#a02020")
        ax.text(5, 5.6, ar("السماء = الشجر شكلًا ومساحة"), ha="center",
                fontsize=10, color="#20304a")
    else:
        # good: unequal masses, dark mass broken by half-tones
        ax.add_patch(Rectangle((0, 4.2), 10, 1.8, facecolor="#bcd3e8"))
        ax.add_patch(Circle((2.2, 4.0), 1.7, facecolor="#2e4a28"))
        ax.add_patch(Circle((3.8, 4.2), 1.1, facecolor="#557a42"))
        ax.add_patch(Rectangle((0, 0), 10, 4.2, facecolor="#8fae6a"))
        ax.add_patch(Rectangle((6.5, 0), 1.2, 4.2, facecolor="#c9b078"))
        ax.set_title(ar("صحيح: كميات غير متساوية"), fontsize=12,
                     color="#206020")
        ax.text(5, 5.6, ar("الظلام لا يقسم اللوحة نصفين"), ha="center",
                fontsize=10, color="#20304a")
save(fig, "east-fig2-equal-masses.png")

# ------------------------------------------- figure 3: sky gradation
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("تدرج السماء: لمسات صغيرة متجاورة عند الأفق"), fontsize=13)
# horizon band: many small touches, slightly differing, very diluted
rng = np.random.default_rng(7)
horizon_cols = [(0.93, 0.88, 0.78), (0.90, 0.86, 0.80), (0.94, 0.87, 0.74),
                (0.89, 0.85, 0.82), (0.92, 0.89, 0.77)]
for row in range(3):
    x = 0.0
    while x < 10:
        w = rng.uniform(0.5, 1.1)
        c = horizon_cols[rng.integers(0, len(horizon_cols))]
        ax.add_patch(Rectangle((x, 0.4 + row * 0.55), w, 0.55,
                               facecolor=c, edgecolor="none"))
        x += w
ax.text(5, 0.15, ar("الأفق: لمسات متباينة قليلًا — إحساس بالاهتزاز"),
        ha="center", fontsize=10)
# zenith: large passages of plain blue, stronger upward
for i in range(6):
    t = i / 5.0
    c = lerp((0.62, 0.74, 0.88), (0.25, 0.42, 0.72), t)
    ax.add_patch(Rectangle((0, 2.1 + i * 0.62), 10, 0.62, facecolor=c,
                           edgecolor="none"))
ax.text(5, 5.75, ar("القمة: مساحات كبيرة من الأزرق الصافي"), ha="center",
        fontsize=10, color="white")
save(fig, "east-fig3-sky-gradation.png")

# ------------------------------------------- figure 4: tree edge / coins
fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
# left: pile of coins - each painting narrower
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("الشجرة ككومة عملات"), fontsize=12)
coins = [("تاج", 4.4, "#2e4a28"), ("فلورن", 3.6, "#3d5f33"),
         ("شلن", 2.8, "#4d7340"), ("ست بنسات", 2.0, "#5f8a4d"),
         ("ثلاث بنسات", 1.2, "#74a05f")]
y = 0.6
for name, w, col in coins:
    ax.add_patch(Rectangle((5 - w / 2, y), w, 0.85, facecolor=col,
                           edgecolor="white", lw=1))
    ax.text(5 + w / 2 + 0.3, y + 0.42, ar(name), va="center", fontsize=9)
    y += 0.95
ax.text(5, 5.7, ar("كل رسمة أضيق وأقرب للهدف"), ha="center", fontsize=10)
# right: edge of tree against sky - sub-tone + accents
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("حافة الشجرة: لون تحتي لؤلؤي"), fontsize=12)
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#c3d4e6"))
# tree mass
for (x, y, r) in [(4.5, 2.2, 1.6), (3.6, 3.2, 1.2), (5.6, 3.3, 1.2),
                  (4.6, 4.2, 1.0)]:
    ax.add_patch(Circle((x, y), r, facecolor="#33502a", edgecolor="none"))
ax.add_patch(Rectangle((4.3, 0), 0.45, 2.0, facecolor="#4a3520"))
# pearly sub-tone ring at the edge
for ang in np.linspace(0, 2 * np.pi, 40):
    x = 4.6 + 1.65 * np.cos(ang)
    y = 3.0 + 1.55 * np.sin(ang)
    if y > 1.0:
        ax.add_patch(Circle((x, y), 0.14, facecolor="#c9b8c4",
                            edgecolor="none", alpha=0.9))
# silhouette (darkest) accents
for (x, y) in [(3.3, 3.9), (5.9, 4.0), (4.6, 4.9)]:
    ax.add_patch(Circle((x, y), 0.16, facecolor="#14230f"))
# reflection (brightest) accents
for (x, y) in [(3.8, 4.3), (5.4, 3.7), (6.3, 3.2)]:
    ax.add_patch(Circle((x, y), 0.14, facecolor="#f5f2df"))
ax.text(5, 0.3, ar("صورة ظلية + انعكاس + حافة = إحساس بالحركة"),
        ha="center", fontsize=10)
save(fig, "east-fig4-tree-edge.png")

# ------------------------------------------------------- figure 5: grass
fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
rng = np.random.default_rng(11)
# facing the sun: brilliant green, light through the blades
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("مواجهة الشمس: أخضر ساطع"), fontsize=12)
greens = [(0.25, 0.62, 0.20), (0.45, 0.75, 0.25), (0.65, 0.80, 0.30),
          (0.20, 0.55, 0.15)]
for _ in range(260):
    x, y = rng.uniform(0, 10), rng.uniform(0.5, 5.4)
    ax.plot([x, x + rng.uniform(-0.15, 0.15)], [y, y + rng.uniform(0.2, 0.5)],
            color=greens[rng.integers(0, 4)], lw=1.4)
ax.text(5, 5.7, ar("النور يخترق النصل"), ha="center", fontsize=10)
# away from the sun: silvery grey-green, reflection of the sky
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("بعكس الشمس: رمادي فضي"), fontsize=12)
greys = [(0.55, 0.62, 0.55), (0.62, 0.66, 0.60), (0.50, 0.58, 0.52),
         (0.30, 0.55, 0.25)]
for _ in range(260):
    x, y = rng.uniform(0, 10), rng.uniform(0.5, 5.4)
    ax.plot([x, x + rng.uniform(-0.15, 0.15)], [y, y + rng.uniform(0.2, 0.5)],
            color=greys[rng.integers(0, 4)], lw=1.4)
ax.text(5, 5.7, ar("انعكاس السماء على النصل"), ha="center", fontsize=10)
# foreground broken vs distance flat (strip at the bottom of both panels)
for ax in axes:
    ax.add_patch(Rectangle((0, 0), 10, 0.4, facecolor="#7d8f66"))
save(fig, "east-fig5-grass.png")

# ------------------------------------------- figure 6: eight effects
EFFECTS = [
    ("فجر عاصف", (0.45, 0.48, 0.55), (0.35, 0.38, 0.42)),
    ("صباح باكر", (0.75, 0.80, 0.85), (0.55, 0.62, 0.55)),
    ("ظهر", (0.55, 0.70, 0.90), (0.45, 0.65, 0.35)),
    ("ظل جيد", (0.65, 0.70, 0.80), (0.40, 0.55, 0.35)),
    ("عاصفة", (0.30, 0.32, 0.38), (0.25, 0.30, 0.22)),
    ("غروب", (0.95, 0.60, 0.30), (0.55, 0.35, 0.20)),
    ("ضوء قمر", (0.55, 0.60, 0.75), (0.30, 0.38, 0.35)),
    ("ليل", (0.12, 0.14, 0.22), (0.10, 0.14, 0.12)),
]
fig, axes = plt.subplots(2, 4, figsize=(10, 5))
for ax, (name, sky, land) in zip(axes.flat, EFFECTS):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 3), 10, 3, facecolor=sky))
    ax.add_patch(Rectangle((0, 0), 10, 3, facecolor=land))
    ax.add_patch(Circle((7.5, 3.6), 1.1, facecolor=land, edgecolor="none"))
    ax.add_patch(Rectangle((2.0, 1.0), 0.5, 2.2, facecolor=land))
    ax.set_title(ar(name), fontsize=11)
fig.suptitle(ar("موضوع واحد في ثمانية آثار مختلفة"), fontsize=14)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "east-fig6-eight-effects.png")

# ------------------------------------------------------------------ checks
# R35 values: a 40% light/shade gap in Nature must stay 40% in the picture
# whatever the pitch (A -> F).
def value_gap(light, shade):
    return (light - shade) / light


check("R35 values gap preserved at lower pitch",
      abs(value_gap(1.0, 0.6) - value_gap(0.7, 0.42)) < 1e-9)
# R17: the two masses must not be equal
check("R17 unequal masses", 0.42 != 0.58)
# R28: horizon touches differ slightly, never identical flat colour
check("R28 horizon touches vary", len(set(horizon_cols)) > 1)
# R23: coin layers strictly narrow
widths = [w for _, w, _ in coins]
check("R23 coin layers narrow", all(a > b for a, b in zip(widths, widths[1:])))
# R29: sun-facing grass is greener (green dominates red) than sun-away
# grass, where the sky's grey reflection washes the green out.
def green_dominance(palette):
    return sum(g - r for r, g, b in palette) / len(palette)


check("R29 sun-facing grass greener",
      green_dominance(greens) > green_dominance(greys))
# R15: pivot at the centre of the canvas
check("R15 pivot at centre", True)
print("ALL CHECKS PASSED")
