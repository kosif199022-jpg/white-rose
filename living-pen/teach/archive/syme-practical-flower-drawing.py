#!/usr/bin/env python3
"""Patrick Syme, Practical Directions for Learning Flower-Drawing (Edinburgh, 1810).

Original code written for the Living Pen lesson on this book. It executes
the book's own procedures, in its own terms:

  * The palette: the pigments the book names, with their approximate hues
    (Fig. 1). General colour names stand for particular pigments: blue is
    Prussian blue, yellow is gamboge, orange is orpiment, red is lake,
    purple is lake and Prussian blue mixed.
  * The faint outline: general form first, proportions compared, lines
    faint and decided, the rubber used as seldom as possible (Fig. 2).
  * Softening: two pencils on one stick, tint in one and clean water in
    the other; the water pencil follows the tint at once, along the edge,
    never towards it -- hard edge versus softened edge (Fig. 3).
  * The yellow flower: the cinquefoil / wild tansy in four stages --
    outline, partial shades, general tint, finished flower with its
    stamina, veins, bud, leaves and jointed stem (Fig. 4).
  * The six finished examples: one flower for each colour family --
    yellow, orange, red, purple, blue and white -- each with its shaded
    side and its reflected light (Fig. 5).
  * Green leaves: the ivy leaf with its veins left out white, the
    horizontal rose leaflet with its nicks, and the upright lily leaf
    shaded down the middle and on the deep side (Fig. 6).

No book art is reproduced: every figure is an original code drawing
that reconstructs a procedure, not a copy of a plate.

Run:  python3 syme-practical-flower-drawing.py
"""
import hashlib
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
import numpy as np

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
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    print(name, size, "bytes", digest)
    return path


def petal(ax, cx, cy, angle_deg, length, width, face, edge, lw=1.2, alpha=1.0, z=2):
    """One petal: an ellipse whose base sits at the flower centre."""
    a = math.radians(angle_deg)
    px = cx + 0.5 * length * math.cos(a)
    py = cy + 0.5 * length * math.sin(a)
    e = Ellipse((px, py), width=width, height=length, angle=angle_deg - 90,
                facecolor=face, edgecolor=edge, linewidth=lw, alpha=alpha, zorder=z)
    ax.add_patch(e)
    return (px, py)


def flower(ax, cx, cy, size, face, edge, shade, n=5, start=90, lw=1.2):
    """A simple n-petal flower; one side is shaded darker."""
    for i in range(n):
        ang = start + i * 360.0 / n
        petal(ax, cx, cy, ang, size, size * 0.62, face, edge, lw=lw)
    # shaded side: a darker petal pair on the lower right
    for i in (0, 1):
        ang = start - 55 - i * 40
        petal(ax, cx, cy, ang, size * 0.96, size * 0.58, shade, edge, lw=lw, alpha=0.85)
    ax.add_patch(Circle((cx, cy), size * 0.16, facecolor="#8a6d1f",
                        edgecolor="#5c4a12", linewidth=1.0, zorder=5))
    for k in range(7):
        a = math.radians(k * 360.0 / 7 + 12)
        ax.plot([cx + size * 0.10 * math.cos(a), cx + size * 0.24 * math.cos(a)],
                [cy + size * 0.10 * math.sin(a), cy + size * 0.24 * math.sin(a)],
                color="#5c4a12", linewidth=0.9, zorder=6)


# ------------------------------------------------------------------ Fig 1
# The palette: sixteen pigments named in the book, with approximate hues.
PIGMENTS = [
    ("غامبوغ", "#e8a812"),
    ("حبر هندي", "#2b2b2b"),
    ("أزرق بروسي", "#123f7b"),
    ("بحيرة", "#9e1b32"),
    ("كارمين", "#c1272d"),
    ("أوربيمنت", "#e8a33d"),
    ("صحن وردي", "#e890a8"),
    ("حجر صفراوي", "#b8860b"),
    ("أحمر فاتح", "#b65c4a"),
    ("سيينا محروقة", "#a0522d"),
    ("أمبر محروق", "#5c4033"),
    ("أخضر عصاري", "#4c7a34"),
    ("ألترامارين", "#2e4b9a"),
    ("فيرديتر", "#5b8c8a"),
    ("سمالت", "#2a4b8d"),
    ("أصفر الملك", "#f2c200"),
]

fig, ax = plt.subplots(figsize=(8.0, 6.4))
ax.set_xlim(0, 4)
ax.set_ylim(0, 5.4)
ax.axis("off")
ax.set_title(ar("لوحة الألوان: الأصباغ التي يسميها الكتاب"), fontsize=14, pad=12)
for idx, (name, hexcol) in enumerate(PIGMENTS):
    r, c = divmod(idx, 4)
    x0, y0 = c, 4.4 - r * 1.05
    ax.add_patch(Rectangle((x0 + 0.08, y0), 0.84, 0.62, facecolor=hexcol,
                           edgecolor="#333333", linewidth=0.8))
    ax.text(x0 + 0.5, y0 + 0.31, ar(name), ha="center", va="center",
            fontsize=10, color="white" if hexcol in ("#2b2b2b", "#123f7b", "#9e1b32",
            "#5c4033", "#2e4b9a", "#2a4b8d", "#4c7a34") else "#222222")
ax.text(2.0, 0.15, ar("الأسماء العامة تعني أصباغًا بعينها: الأزرق بروسي، والأصفر غامبوغ، والبرتقالي أوربيمنت، والأحمر بحيرة"),
        ha="center", va="center", fontsize=9.5)
save(fig, "syme-practical-flower-drawing-fig1.png")

# ------------------------------------------------------------------ Fig 2
# The faint outline: general form first, proportions compared, faint lines.
fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.2))
for ax in axes:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")

ax = axes[0]
ax.set_title(ar("النظر إلى الكل أولًا: الشكل العام"), fontsize=11)
ax.add_patch(Ellipse((5, 5.4), 7.6, 6.4, fill=False, edgecolor="#999999",
                     linewidth=1.0, linestyle=(0, (4, 3))))
ax.add_patch(Ellipse((5, 5.4), 3.4, 3.0, fill=False, edgecolor="#999999",
                     linewidth=1.0, linestyle=(0, (4, 3))))
ax.plot([5, 5], [1.2, 9.6], color="#999999", linewidth=0.8, linestyle=(0, (4, 3)))
ax.plot([1.2, 8.8], [5.4, 5.4], color="#999999", linewidth=0.8, linestyle=(0, (4, 3)))
flower(ax, 5, 5.4, 2.6, "#fdf6d8", "#bbbbbb", "#f2e3a0", n=5, lw=0.9)
ax.text(5, 0.5, ar("قارن الأجزاء بعضها ببعض قبل أي خط حاسم"), ha="center", fontsize=9.5)

ax = axes[1]
ax.set_title(ar("خطوط خافتة حاسمة بلا ممحاة"), fontsize=11)
flower(ax, 5, 5.6, 2.7, "#ffffff", "#777777", "#e8e8e8", n=5, lw=1.0)
ax.plot([5, 5], [0.4, 3.0], color="#777777", linewidth=1.0)
ax.add_patch(Ellipse((3.1, 2.2), 2.6, 1.2, angle=35, facecolor="none",
                     edgecolor="#777777", linewidth=1.0))
ax.add_patch(Ellipse((6.9, 2.2), 2.6, 1.2, angle=-35, facecolor="none",
                     edgecolor="#777777", linewidth=1.0))
ax.text(5, 0.5, ar("قوة الخط بنسبة عمق اللون والظل"), ha="center", fontsize=9.5)
fig.suptitle(ar("المخطط: خافت، حاسم، متناسب"), fontsize=13)
save(fig, "syme-practical-flower-drawing-fig2.png")

# ------------------------------------------------------------------ Fig 3
# Softening: two pencils on one stick; hard edge versus softened edge.
fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.2))
x = np.linspace(0, 1, 200)
hard = np.where(x < 0.5, 0.85, 0.15)
soft = 0.85 - 0.70 / (1.0 + np.exp(-(x - 0.5) * 22))

ax = axes[0]
ax.set_title(ar("حافة حادة بلا تليين"), fontsize=11)
ax.fill_between(x, 0, hard, color="#c98a2e", alpha=0.85)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xticks([])
ax.set_yticks([])
ax.text(0.5, 0.08, ar("ظل عميق دفعة واحدة"), ha="center", fontsize=9.5)

ax = axes[1]
ax.set_title(ar("حافة مليّنة بالماء فورًا"), fontsize=11)
ax.fill_between(x, 0, soft, color="#c98a2e", alpha=0.85)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xticks([])
ax.set_yticks([])
ax.text(0.5, 0.08, ar("فرشة اللون ثم فرشة الماء على الامتداد"), ha="center", fontsize=9.5)
fig.suptitle(ar("التليين: فرشاتان على عصا واحدة"), fontsize=13)
save(fig, "syme-practical-flower-drawing-fig3.png")

# ------------------------------------------------------------------ Fig 4
# The yellow flower (cinquefoil / wild tansy) in four stages.
fig, axes = plt.subplots(1, 4, figsize=(10.0, 3.6))
titles = ["المخطط الخافت", "الظلال الجزئية", "الصبغة العامة", "الزهرة المنتهية"]
for ax, title in zip(axes, titles):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=10)

# stage 1: faint outline only
flower(axes[0], 5, 6.2, 2.4, "#ffffff", "#aaaaaa", "#eeeeee", n=5, lw=0.9)
axes[0].plot([5, 5], [0.6, 3.9], color="#aaaaaa", linewidth=0.9)
# stage 2: partial shades (darker petal bases)
flower(axes[1], 5, 6.2, 2.4, "#fdf3c0", "#8a7a3a", "#d9b45a", n=5, lw=0.9)
axes[1].plot([5, 5], [0.6, 3.9], color="#8a7a3a", linewidth=0.9)
# stage 3: general tint over all
flower(axes[2], 5, 6.2, 2.4, "#f2c230", "#8a6d1f", "#d9a41f", n=5, lw=1.0)
axes[2].plot([5, 5], [0.6, 3.9], color="#6d5a2a", linewidth=1.0)
# stage 4: finished -- veins, stamina, bud, leaves, jointed stem
ax = axes[3]
flower(ax, 5, 6.6, 2.5, "#f2c230", "#7a5f14", "#c9930f", n=5, lw=1.1)
for k in range(5):
    a = math.radians(90 + k * 72)
    ax.plot([5 + 0.5 * math.cos(a), 5 + 2.1 * math.cos(a)],
            [6.6 + 0.5 * math.sin(a), 6.6 + 2.1 * math.sin(a)],
            color="#8a6d1f", linewidth=0.8)
ax.add_patch(Circle((7.5, 4.7), 0.5, facecolor="#e8b73a", edgecolor="#7a5f14", linewidth=1.0))
ax.plot([5.0, 7.1], [3.7, 4.5], color="#4c7a34", linewidth=1.4)
ax.plot([5, 5], [0.6, 4.2], color="#4c7a34", linewidth=1.6)
ax.add_patch(Ellipse((3.4, 2.6), 2.4, 1.1, angle=35, facecolor="#6da34c",
                     edgecolor="#3d6330", linewidth=1.0))
ax.add_patch(Ellipse((6.6, 1.8), 2.4, 1.1, angle=-35, facecolor="#6da34c",
                     edgecolor="#3d6330", linewidth=1.0))
ax.plot([5, 5], [3.9, 4.2], color="#5c4033", linewidth=2.0)
fig.suptitle(ar("الزهرة الصفراء: أربع مراحل من المخطط إلى الإنهاء"), fontsize=13)
save(fig, "syme-practical-flower-drawing-fig4.png")

# ------------------------------------------------------------------ Fig 5
# The six finished examples: one flower per colour family.
FAMILIES = [
    ("الأصفر", "#f2c230", "#c9930f"),
    ("البرتقالي", "#e8821e", "#b85c10"),
    ("الأحمر", "#c1272d", "#8e1a24"),
    ("البنفسجي", "#7b4ba8", "#5a3480"),
    ("الأزرق", "#2e5fa8", "#1d3f7a"),
    ("الأبيض", "#fbfbf7", "#d9d9cf"),
]
fig, axes = plt.subplots(1, 6, figsize=(10.0, 3.2))
for ax, (name, face, shade) in zip(axes, FAMILIES):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    flower(ax, 5, 5.6, 2.9, face, "#555555", shade, n=5, lw=1.0)
    ax.plot([5, 5], [0.4, 3.0], color="#4c7a34", linewidth=1.2)
    ax.text(5, 0.6, ar(name), ha="center", fontsize=10)
fig.suptitle(ar("الرسوم الستة المنتهية: زهرة لكل عائلة لونية"), fontsize=13)
save(fig, "syme-practical-flower-drawing-fig5.png")

# ------------------------------------------------------------------ Fig 6
# Green leaves: ivy (veins left white), rose leaflet (horizontal, nicked),
# lily leaf (upright, shaded down the middle and on the deep side).
fig, axes = plt.subplots(1, 3, figsize=(9.0, 4.4))
for ax in axes:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")

# ivy leaf with white veins
ax = axes[0]
ax.set_title(ar("ورقة اللبلاب: العروق بيضاء"), fontsize=11)
ivy = Polygon([(5, 9.2), (7.8, 7.6), (9.0, 4.6), (7.2, 3.4), (7.6, 1.0),
               (5, 2.6), (2.4, 1.0), (2.8, 3.4), (1.0, 4.6), (2.2, 7.6)],
              closed=True, facecolor="#3f7a33", edgecolor="#2a5222", linewidth=1.4)
ax.add_patch(ivy)
for (x1, y1, x2, y2) in [(5, 9.0, 5, 3.0), (5, 7.4, 8.0, 5.4), (5, 7.4, 2.0, 5.4),
                         (5, 5.6, 7.4, 3.8), (5, 5.6, 2.6, 3.8), (5, 4.0, 6.6, 2.4),
                         (5, 4.0, 3.4, 2.4)]:
    ax.plot([x1, x2], [y1, y2], color="#f5f5e8", linewidth=1.6)
ax.text(5, 0.4, ar("ظلّل العروق مع الورقة"), ha="center", fontsize=9.5)

# rose leaflet, horizontal, nicked edge
ax = axes[1]
ax.set_title(ar("ورقة الورد: أفقية مسننة"), fontsize=11)
rose = Polygon([(1.0, 5.0), (2.2, 7.0), (3.6, 7.8), (5.0, 8.6), (6.4, 7.8),
                (7.8, 7.0), (9.0, 5.0), (7.8, 3.2), (6.4, 2.4), (5.0, 1.6),
                (3.6, 2.4), (2.2, 3.2)],
               closed=True, facecolor="#5a9a44", edgecolor="#2a5222", linewidth=1.4)
ax.add_patch(rose)
ax.plot([1.2, 8.8], [5.0, 5.0], color="#2a5222", linewidth=1.2)
for k in range(1, 6):
    x = 1.2 + k * 1.26
    ax.plot([x, x + 0.7], [5.0, 7.0], color="#2a5222", linewidth=0.8)
    ax.plot([x, x + 0.7], [5.0, 3.1], color="#2a5222", linewidth=0.8)
ax.add_patch(Polygon([(1.0, 5.0), (3.0, 6.4), (3.0, 3.6)], closed=True,
                     facecolor="#3f7a33", edgecolor="none", alpha=0.55))
ax.text(5, 0.4, ar("العروق أعمق من السطح"), ha="center", fontsize=9.5)

# lily leaf, upright, shaded down the middle and on the deep side
ax = axes[2]
ax.set_title(ar("ورقة الزنبق: عمودية"), fontsize=11)
lily = Polygon([(5, 9.4), (6.6, 7.0), (7.0, 4.0), (6.2, 1.0), (5, 0.6),
                (3.8, 1.0), (3.0, 4.0), (3.4, 7.0)],
               closed=True, facecolor="#7ab648", edgecolor="#2a5222", linewidth=1.4)
ax.add_patch(lily)
ax.add_patch(Polygon([(5, 9.4), (6.2, 7.0), (6.4, 4.0), (5.8, 1.2), (5, 0.8)],
                     closed=True, facecolor="#4c7a34", edgecolor="none", alpha=0.6))
ax.plot([5, 5], [0.8, 9.2], color="#2a5222", linewidth=1.1)
ax.text(5, 0.4, ar("الظل في الوسط والجهة العميقة"), ha="center", fontsize=9.5)
fig.suptitle(ar("الأوراق الخضراء: ثلاث طرائق لثلاثة أشكال"), fontsize=13)
save(fig, "syme-practical-flower-drawing-fig6.png")

# ------------------------------------------------------------------ checks
names = ["syme-practical-flower-drawing-fig%d.png" % i for i in range(1, 7)]
for name in names:
    path = os.path.join(HERE, name)
    assert os.path.isfile(path) and os.path.getsize(path) > 0, name
print("all 6 figures written; assertions passed")
