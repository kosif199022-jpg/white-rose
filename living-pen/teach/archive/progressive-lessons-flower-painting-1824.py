#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A Series of Progressive Lessons, Intended to Elucidate the Art of
Flower Painting in Water Colours (anonymous, 2nd edition, London, 1824)
- executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson progressive-lessons-flower-painting-1824.md):
  R1  the line of beauty: flowing curve, no straight or angular marks
  R2  nature is the teacher; mechanism is teachable, value comes
      from application
  R3  sketch the living flower in a phial, light from the left,
      neutral tint behind, eye two feet away
  R4  soft pencil for the first sketch, double-hard for the final
      outline, never press hard enough to wound the paper
  R5  a wash is an even distribution of tint, never an edge
      filled in afterwards
  R6  the neutral tint: blue and red cancelling each other into
      grey; three grades, 1, 2, 3, on the leaves
  R7  leaves in four stages: outline, neutral tint, dead colour,
      finished
  R8  repeat a weak tint inside the edges of the one before it
      until the force is reached; never paint on a wet wash
  R9  glaze tint upon tint on the paper, never mix in the saucer
  R10 the order of washes: blue first, then lake, then yellow
  R11 the circular group: white flowers at the centre as a mass
      of light, hues graded outwards to shade and reflected light

Run:  python3 progressive-lessons-flower-painting-1824.py
Outputs (in this directory):
  progressive-lessons-fig1-line-of-beauty.png
  progressive-lessons-fig2-neutral-grades.png
  progressive-lessons-fig3-leaf-stages.png
  progressive-lessons-fig4-nested-washes.png
  progressive-lessons-fig5-glazing.png
  progressive-lessons-fig6-circular-group.png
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
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def leaf_patch(cx, cy, length, width, angle, **kw):
    """A simple leaf: an ellipse rotated by angle degrees."""
    return Ellipse((cx, cy), width=width, height=length,
                   angle=angle, **kw)


def wavy(ax, x0, y0, amp, waves, color, lw, alpha=1.0):
    x = np.linspace(x0, x0 + 9, 200)
    y = y0 + amp * np.sin(2 * np.pi * waves * (x - x0) / 9.0)
    ax.plot(x, y, color=color, lw=lw, alpha=alpha, solid_capstyle="round")


# ---------------------------------------------------------------- figure 1
# The line of beauty: many careless waving lines, the eye fixes on one.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("خط الجمال: خطوط متموجة كثيرة والعين تختار واحدا"),
             fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(7)
for k in range(7):
    y0 = 1.2 + k * 1.15
    amp = rng.uniform(0.35, 0.9)
    waves = rng.uniform(0.8, 1.6)
    wavy(ax, 0.5, y0, amp, waves, "#B9B9B9", 1.6, alpha=0.75)
# The chosen graceful line: one long free sweep across the sheet.
x = np.linspace(0.5, 9.5, 300)
y = 5.0 + 2.4 * np.sin(2 * np.pi * 0.9 * (x - 0.5) / 9.0) \
    * np.exp(-0.12 * (x - 5.0) ** 2 / 9.0)
ax.plot(x, y, color="#8B1A1A", lw=3.2, solid_capstyle="round")
ax.annotate(ar("هذا الخط وحده أرضى العين فاحتفظ به"),
            xy=(5.0, 7.1), xytext=(5.0, 9.3), ha="center",
            fontsize=12, color="#8B1A1A",
            arrowprops=dict(arrowstyle="->", color="#8B1A1A", lw=1.4))
ax.text(5.0, 0.45, ar("ارسم الخطوط بيد مرفوعة عن الورق وقلم ممسوك بإهمال"),
        ha="center", fontsize=11)
save(fig, "progressive-lessons-fig1-line-of-beauty.png")

# ---------------------------------------------------------------- figure 2
# Neutral tint in three grades on leaves (Plate III).
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("اللون المحايد بدرجاته الثلاث على الأوراق"),
             fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
grades = [
    (1, "#D8D8D8", ar("الدرجة 1: أضعف صبغة")),
    (2, "#9A9A9A", ar("الدرجة 2: أقوى")),
    (3, "#555555", ar("الدرجة 3: أقوى ما يكون")),
]
for i, (n, grey, label) in enumerate(grades):
    cx = 1.9 + i * 3.1
    ax.add_patch(leaf_patch(cx, 5.6, 5.6, 2.6, -25,
                            facecolor=grey, edgecolor="#333333", lw=1.5))
    # Midrib along the leaf's long axis (tilted 25 degrees from vertical).
    dx, dy = 0.4226, 0.9063
    ax.plot([cx - 2.6 * dx, cx + 2.6 * dx],
            [5.6 - 2.6 * dy, 5.6 + 2.6 * dy], color="#333333", lw=1.0)
    ax.text(cx, 1.7, label, ha="center", fontsize=12)
ax.text(5.0, 9.4, ar("كل غسلة داخل حواف سابقتها وبعد جفافها تماما"),
        ha="center", fontsize=11)
ax.text(5.0, 0.55, ar("أزرق وأحمر يلغي أحدهما الآخر فيصيران رماديا"),
        ha="center", fontsize=11)
save(fig, "progressive-lessons-fig2-neutral-grades.png")

# ---------------------------------------------------------------- figure 3
# The leaf in four stages (Plates II-V): outline, neutral, dead, finished.
fig, axes = plt.subplots(1, 4, figsize=(13, 7.2))
fig.suptitle(ar("الورقة في أربع مراحل: خط ثم محايد ثم ميت ثم منتهية"),
             fontsize=16)
titles = [
    ar("1 - الخط الخارجي"),
    ar("2 - اللون المحايد"),
    ar("3 - التلوين الميت"),
    ar("4 - المنتهية باللمس"),
]
for ax, title in zip(axes, titles):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(title, fontsize=12, pad=10)
# Leaf long-axis direction for the -20 degree tilt: (sin20, cos20).
AX, AY = 0.3420, 0.9397


def axis_point(t):
    """Point on the leaf midrib; t=-1 bottom tip, t=+1 top tip."""
    return (5.0 + t * 3.2 * AX, 5.2 + t * 3.2 * AY)


def midrib(ax, color="#333333", lw=1.2):
    x0, y0 = axis_point(-1.0)
    x1, y1 = axis_point(1.0)
    ax.plot([x0, x1], [y0, y1], color=color, lw=lw)


# 1 outline only
ax = axes[0]
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="white",
                        edgecolor="#333333", lw=1.8))
midrib(ax)
# 2 neutral tint
ax = axes[1]
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#8F8F8F",
                        edgecolor="#333333", lw=1.5))
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#C9C9C9",
                        edgecolor="none", alpha=0.7))
midrib(ax)
# 3 dead colouring: blue, then lake, then gamboge over it
ax = axes[2]
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#7FA36B",
                        edgecolor="#333333", lw=1.5))
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#9DBE7A",
                        edgecolor="none", alpha=0.55))
midrib(ax, color="#4A5D23")
# 4 finished: compound touch of Prussian blue + gamboge + burnt sienna
ax = axes[3]
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#4E7A35",
                        edgecolor="#2F4A1E", lw=1.8))
ax.add_patch(leaf_patch(5, 5.2, 6.4, 3.4, -20, facecolor="#7FAE4E",
                        edgecolor="none", alpha=0.5))
midrib(ax, color="#2F4A1E", lw=1.6)
for t in (-0.55, 0.0, 0.55):
    px, py = axis_point(t)
    # Side veins run up and out from the midrib, perpendicular-ish.
    ax.plot([px, px - 0.95], [py, py + 0.95], color="#2F4A1E", lw=1.2)
    ax.plot([px, px + 0.95], [py, py + 0.95], color="#2F4A1E", lw=1.2)
tx, ty = axis_point(1.0)
ax.add_patch(Ellipse((tx, ty + 0.15), width=0.5, height=0.9, angle=-20,
                     facecolor="#C98A2E", edgecolor="#2F4A1E", lw=1.0))
fig.text(0.5, 0.02, ar("ورقة واحدة منسوخة من الطبيعة بإتقان تعلم أكثر من مئة محاكاة لمنمق"),
         ha="center", fontsize=11)
save(fig, "progressive-lessons-fig3-leaf-stages.png")

# ---------------------------------------------------------------- figure 4
# Repeated weak tints, each inside the edges of the one before it.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("غسلات خفيفة متكررة داخل حواف بعضها حتى بلوغ القوة"),
             fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
petal = [(5.0, 8.8), (7.6, 6.4), (7.0, 2.6), (5.0, 1.2),
         (3.0, 2.6), (2.4, 6.4)]
layers = [
    (1.00, "#E8B4C8", ar("الغسلة 1: أرق صبغة")),
    (0.78, "#D67A9E", ar("الغسلة 2: أقوى قليلا")),
    (0.56, "#B84A78", ar("الغسلة 3: أقوى")),
    (0.34, "#8E2A55", ar("الغسلة 4: القوة المطلوبة")),
]
for scale, color, label in layers:
    pts = [(5.0 + (x - 5.0) * scale, 5.0 + (y - 5.0) * scale)
           for x, y in petal]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color,
                         edgecolor="white", lw=1.5))
    ax.text(8.6, 5.0 + (8.8 - 5.0) * scale, label, ha="left",
            va="center", fontsize=11)
ax.text(5.0, 0.5, ar("حواف نظيفة حادة وإلا صار الأثر صوفيا ممزقا"),
        ha="center", fontsize=11)
save(fig, "progressive-lessons-fig4-nested-washes.png")

# ---------------------------------------------------------------- figure 5
# Glazing on the paper beats mixing in the saucer.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("التزجيج على الورق أنقى من الخلط في الصحن"),
             fontsize=16)
ax = axes[0]
ax.set_title(ar("تزجيج: أزرق ثم لك فوقه"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1, 5.4), 8, 3.4, facecolor="#2E5FA3",
                       edgecolor="#333333", lw=1.2))
ax.text(5, 7.1, ar("الغسلة الأولى: أزرق"), ha="center",
        fontsize=11, color="white")
ax.add_patch(Rectangle((1, 1.6), 8, 3.4, facecolor="#7A3D8F",
                       edgecolor="#333333", lw=1.2))
ax.text(5, 3.3, ar("فوقها لك: أرجواني صاف"), ha="center",
        fontsize=11, color="white")
ax.add_patch(FancyArrowPatch((5, 5.4), (5, 5.0),
                             arrowstyle="->", mutation_scale=16,
                             color="#333333", lw=1.6))
ax = axes[1]
ax.set_title(ar("خلط في الصحن: أزرق ولك معا"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1, 5.4), 8, 3.4, facecolor="#6E5570",
                       edgecolor="#333333", lw=1.2))
ax.text(5, 7.1, ar("مزيج موحل باهت"), ha="center",
        fontsize=11, color="white")
ax.add_patch(Rectangle((1, 1.6), 8, 3.4, facecolor="#8A7A8E",
                       edgecolor="#333333", lw=1.2))
ax.text(5, 3.3, ar("لا نقاء فيه ولا حياة"), ha="center",
        fontsize=11, color="white")
ax.add_patch(FancyArrowPatch((5, 5.4), (5, 5.0),
                             arrowstyle="->", mutation_scale=16,
                             color="#333333", lw=1.6))
fig.text(0.5, 0.02, ar("الأزرق فوقه الأصفر أخضر صاف؛ والأزرق فوقه اللك أرجواني صاف"),
         ha="center", fontsize=11)
save(fig, "progressive-lessons-fig5-glazing.png")

# ---------------------------------------------------------------- figure 6
# The circular group: white centre as a mass of light, hues graded out.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("المجموعة الدائرية: بياض الوسط كتلة نور والألوان حوله"),
             fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.set_aspect("equal")
# Outer ring: muted receding hues
outer = ["#8A6D8F", "#7A7A9E", "#9E7A6D", "#6D8A7A",
         "#8F8A6D", "#7A8A9E", "#9E6D7A", "#6D7A8F"]
for i, c in enumerate(outer):
    ang = np.deg2rad(i * 45 + 22)
    x = 5.0 + 3.4 * np.cos(ang)
    y = 5.0 + 3.4 * np.sin(ang)
    ax.add_patch(Circle((x, y), 0.85, facecolor=c,
                        edgecolor="white", lw=1.2, alpha=0.85))
# Middle ring: stronger hues
mid = ["#C94F6D", "#D67A3A", "#4E8A5A", "#5A6DC9",
       "#B83A5A", "#C9A13A", "#3A8A7A", "#8A4EC9"]
for i, c in enumerate(mid):
    ang = np.deg2rad(i * 45)
    x = 5.0 + 2.1 * np.cos(ang)
    y = 5.0 + 2.1 * np.sin(ang)
    ax.add_patch(Circle((x, y), 0.8, facecolor=c,
                        edgecolor="white", lw=1.2))
# Centre: white mass of light
ax.add_patch(Circle((5.0, 5.0), 1.35, facecolor="white",
                    edgecolor="#B08A2E", lw=2.0))
ax.add_patch(Circle((5.0, 5.0), 0.9, facecolor="#FFF6D8",
                    edgecolor="none"))
ax.text(5.0, 5.0, ar("نور"), ha="center", va="center",
        fontsize=16, color="#8A6D1F")
ax.annotate(ar("أزهار بيضاء في الوسط"),
            xy=(5.0, 5.9), xytext=(8.3, 9.0), ha="center",
            fontsize=11, arrowprops=dict(arrowstyle="->", lw=1.2))
ax.annotate(ar("ألوان تتدرج إلى الظل"),
            xy=(7.6, 3.1), xytext=(8.4, 1.2), ha="center",
            fontsize=11, arrowprops=dict(arrowstyle="->", lw=1.2))
ax.annotate(ar("الضوء المنعكس يلتقي خلفا"),
            xy=(2.6, 3.2), xytext=(1.6, 1.2), ha="center",
            fontsize=11, arrowprops=dict(arrowstyle="->", lw=1.2))
ax.text(5.0, 9.6, ar("غياب الضوء المنعكس يصنع التسطح مهما أحسنت الرسم والتلوين"),
        ha="center", fontsize=11)
save(fig, "progressive-lessons-fig6-circular-group.png")

print("ALL FIGURES DONE")
