#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen — demo for Walter Foster, The Art of Oil Painting (W10-236).

Original code: six matplotlib figures reconstructing the book's core oil
painting lessons with code-drawn colour, value and perspective, not copies
of its artwork.
Fig 1: colour wheel — primaries, secondaries, tertiaries, complements.
Fig 2: value scale — tints, shades, tones, and a monochrome strip.
Fig 3: one-point and two-point perspective boxes with vanishing points.
Fig 4: the four basic shapes — cube, cone, cylinder, sphere, shaded.
Fig 5: stroke techniques — impasto, glaze, scumble, drybrush, scrape, stipple.
Fig 6: aerial perspective — warm foreground, cool distance, water reflection.

Run: python3 foster-art-of-oil-painting.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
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


def v_gradient(ax, x0, x1, y0, y1, c_top, c_bot):
    """Vertical colour blend standing in for a layer of oil paint."""
    n = 256
    top = np.array(matplotlib.colors.to_rgb(c_top))
    bot = np.array(matplotlib.colors.to_rgb(c_bot))
    ramp = np.linspace(0, 1, n)[:, None, None] * bot + (1 - np.linspace(0, 1, n))[:, None, None] * top
    img = np.repeat(ramp, 200, axis=1)
    return ax.imshow(img, extent=(x0, x1, y0, y1), origin="upper",
                     aspect="auto", interpolation="bilinear", zorder=1)


# ---------------------------------------------------------------- fig 1: colour wheel
fig, ax = plt.subplots(figsize=(7.2, 7.2))
fig.suptitle(ar("عجلة الألوان"), fontsize=15)
ax.set_xlim(-1.35, 1.35)
ax.set_ylim(-1.5, 1.35)
ax.set_aspect("equal")
ax.axis("off")
# 12 hues: 0 red, 30 orange, 60 yellow, 90 yellow-green, 120 green,
# 150 blue-green, 180 blue, 210 blue-purple, 240 purple, 270 red-purple,
# 300 magenta-red, 330 red-orange
hues = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]
names = ["أحمر", "برتقالي", "أصفر", "أصفر مخضر", "أخضر", "أخضر مزرق",
         "أزرق", "أزرق بنفسجي", "بنفسجي", "بنفسجي محمر", "قرمزي", "أحمر برتقالي"]
kinds = ["أساسي", "ثالثي", "أساسي", "ثالثي", "ثانوي", "ثالثي",
         "أساسي", "ثالثي", "ثانوي", "ثالثي", "ثانوي", "ثالثي"]
for i, h in enumerate(hues):
    colour = matplotlib.colors.hsv_to_rgb((h / 360.0, 0.85, 0.92))
    ax.add_patch(Wedge((0, 0), 1.0, h - 15, h + 15, width=0.42, facecolor=colour,
                       edgecolor="white", lw=1.2))
    mid = np.radians(h)
    ax.text(1.18 * np.cos(mid), 1.18 * np.sin(mid), ar(names[i]),
            ha="center", va="center", fontsize=8.5)
ax.add_patch(Circle((0, 0), 0.58, facecolor="white", edgecolor="#444444", lw=1))
ax.text(0, 0.14, ar("ثلاثة أساسية"), ha="center", fontsize=10)
ax.text(0, -0.08, ar("ثلاثة ثانوية"), ha="center", fontsize=10)
ax.text(0, -0.30, ar("ستة ثالثية"), ha="center", fontsize=10)
# complementary pairs: red-green, yellow-purple, blue-orange
for a, b in [(0, 120), (60, 240), (180, 30)]:
    p1 = (0.72 * np.cos(np.radians(a)), 0.72 * np.sin(np.radians(a)))
    p2 = (0.72 * np.cos(np.radians(b)), 0.72 * np.sin(np.radians(b)))
    ax.annotate("", xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1,
                                shrinkA=2, shrinkB=2))
ax.text(0, -1.42, ar("المكملان متقابلان ويحيد أحدهما الآخر عند المزج"),
        ha="center", fontsize=9.5)
save(fig, "foster-art-of-oil-painting-fig1-color-wheel.png")

# ---------------------------------------------------------------- fig 2: value scale
fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.4))
fig.suptitle(ar("القيمة الصبغة والظل والنغمة"), fontsize=15)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.6)
ax.axis("off")
ax.set_title(ar("الصبغة تفتح بالأبيض والظل يغمق بالأسود"), fontsize=11)
pure = np.array([0.80, 0.10, 0.15])
white = np.array([1.0, 1.0, 1.0])
black = np.array([0.05, 0.05, 0.05])
for i in range(5):
    t = i / 4.0
    c = tuple(pure * (1 - t) + white * t)
    ax.add_patch(Rectangle((i * 2, 2.2), 1.9, 1.1, facecolor=c, edgecolor="black", lw=0.7))
    ax.text(i * 2 + 0.95, 1.95, ar("نقي") if i == 0 else ar(f"فاتح {i}"), ha="center", fontsize=9)
for i in range(5):
    t = i / 4.0
    c = tuple(pure * (1 - t) + black * t)
    ax.add_patch(Rectangle((i * 2, 0.6), 1.9, 1.1, facecolor=c, edgecolor="black", lw=0.7))
    ax.text(i * 2 + 0.95, 0.35, ar("نقي") if i == 0 else ar(f"غامق {i}"), ha="center", fontsize=9)
# second row of the same panel: shades below tints via separate axis trick
ax2 = axes[1]
ax2.set_xlim(0, 10)
ax2.set_ylim(0, 3.4)
ax2.axis("off")
ax2.set_title(ar("لوحة أحادية اللون أزرق واحد بقيم مختلفة"), fontsize=11)
blue = np.array([0.10, 0.25, 0.75])
for i in range(10):
    t = i / 9.0
    c = tuple(blue * (1 - t) + white * t) if t < 0.5 else tuple(blue * (1 - (t - 0.5) * 2) + black * ((t - 0.5) * 2))
    ax2.add_patch(Rectangle((i, 1.2), 0.95, 1.7, facecolor=c, edgecolor="black", lw=0.6))
ax2.text(5, 0.75, ar("من الفاتح إلى الغامق القيمة تصنع العمق والشكل"), ha="center", fontsize=10)
ax2.text(5, 0.25, ar("الأصفر أفتح قيمة والبنفسجي أغمق قيمة"), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "foster-art-of-oil-painting-fig2-value-scale.png")

# ---------------------------------------------------------------- fig 3: perspective
fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2))
fig.suptitle(ar("المنظور نقطة واحدة ونقطتان"), fontsize=15)
# one-point
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("منظور النقطة الواحدة"), fontsize=12)
ax.plot([0, 10], [6.5, 6.5], color="#888888", lw=1.2, ls="--")
ax.text(9.7, 6.8, ar("خط الأفق"), ha="right", fontsize=9)
ax.plot([5], [6.5], "ro", ms=6)
ax.text(5, 7.1, ar("نقطة التلاشي"), ha="center", fontsize=9)
# front face of box
ax.add_patch(Rectangle((3, 2.5), 4, 3, facecolor="#cfe0f2", edgecolor="black", lw=1.6))
for (x, y) in [(3, 2.5), (7, 2.5), (3, 5.5), (7, 5.5)]:
    ax.plot([x, 5], [y, 6.5], color="#555555", lw=1.1)
ax.text(5, 1.6, ar("وجه الصندوق مواز لمستوى الصورة"), ha="center", fontsize=9.5)
ax.text(5, 0.9, ar("كل الخطوط الجانبية تذهب إلى نقطة واحدة"), ha="center", fontsize=9.5)
# two-point
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("منظور النقطتين"), fontsize=12)
ax.plot([0, 10], [6.5, 6.5], color="#888888", lw=1.2, ls="--")
ax.text(9.7, 6.8, ar("خط الأفق"), ha="right", fontsize=9)
ax.plot([1.2], [6.5], "ro", ms=6)
ax.plot([8.8], [6.5], "ro", ms=6)
ax.text(1.2, 7.1, ar("نقطة"), ha="center", fontsize=9)
ax.text(8.8, 7.1, ar("نقطة"), ha="center", fontsize=9)
# box corner nearest viewer
ax.plot([5, 5], [2.5, 6.2], color="black", lw=1.8)
# dashed construction lines from the back corners out to the vanishing points
ax.plot([2.8, 1.2], [6.0, 6.5], color="#999999", lw=1.0, ls="--")
ax.plot([7.2, 8.8], [6.0, 6.5], color="#999999", lw=1.0, ls="--")
ax.plot([2.8, 1.2], [4.0, 6.5], color="#999999", lw=1.0, ls="--")
ax.plot([7.2, 8.8], [4.0, 6.5], color="#999999", lw=1.0, ls="--")
# back vertical edges
ax.plot([2.8, 2.8], [4.0, 6.0], color="black", lw=1.4)
ax.plot([7.2, 7.2], [4.0, 6.0], color="black", lw=1.4)
# top and bottom receding edges
ax.plot([2.8, 5], [6.0, 6.2], color="black", lw=1.4)
ax.plot([7.2, 5], [6.0, 6.2], color="black", lw=1.4)
ax.plot([2.8, 5], [4.0, 2.5], color="black", lw=1.4)
ax.plot([7.2, 5], [4.0, 2.5], color="black", lw=1.4)
ax.text(5, 1.6, ar("زاوية الصندوق أقرب شيء إلى الناظر"), ha="center", fontsize=9.5)
ax.text(5, 0.9, ar("الخطوط العمودية تبقى عمودية"), ha="center", fontsize=9.5)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "foster-art-of-oil-painting-fig3-perspective.png")

# ---------------------------------------------------------------- fig 4: basic shapes
fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.6))
fig.suptitle(ar("الأشكال الأربعة الأساسية"), fontsize=15)
# cube
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("المكعب"), fontsize=12)
ax.add_patch(Polygon([(2, 2), (7, 2), (7, 7), (2, 7)], closed=True,
                     facecolor="#8fa8c8", edgecolor="black", lw=1.4))
ax.add_patch(Polygon([(2, 7), (7, 7), (8.5, 8.5), (3.5, 8.5)], closed=True,
                     facecolor="#cfe0f2", edgecolor="black", lw=1.4))
ax.add_patch(Polygon([(7, 2), (7, 7), (8.5, 8.5), (8.5, 3.5)], closed=True,
                     facecolor="#4a6785", edgecolor="black", lw=1.4))
ax.text(5, 0.8, ar("ثلاثة أوجه بقيم مختلفة"), ha="center", fontsize=9.5)
# cone
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("المخروط"), fontsize=12)
tri = Polygon([(5, 9), (2, 2), (8, 2)], closed=True,
              facecolor="none", edgecolor="black", lw=1.4)
ax.add_patch(tri)
im = v_gradient(ax, 2, 8, 2, 9, "#e8b04b", "#8a5a12")
im.set_clip_path(tri)
ax.add_patch(Ellipse((5, 2), 6, 1.4, facecolor="#8a5a12", edgecolor="black", lw=1.4))
ax.text(5, 0.8, ar("قاعدة بيضوية وقمة"), ha="center", fontsize=9.5)
# cylinder
ax = axes[2]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الأسطوانة"), fontsize=12)
v_gradient(ax, 2.5, 7.5, 2, 8.5, "#7fb069", "#2e5339")
ax.add_patch(Rectangle((2.5, 2), 5, 6.5, facecolor="none", edgecolor="black", lw=1.4))
ax.add_patch(Ellipse((5, 8.5), 5, 1.2, facecolor="#7fb069", edgecolor="black", lw=1.4))
ax.add_patch(Ellipse((5, 2), 5, 1.2, facecolor="#2e5339", edgecolor="black", lw=1.4))
ax.text(5, 0.8, ar("القطع الناقص دائرة مائلة"), ha="center", fontsize=9.5)
# sphere
ax = axes[3]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الكرة"), fontsize=12)
n = 200
yy, xx = np.mgrid[0:n, 0:n]
cx, cy, r = 100, 100, 95
dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
light = np.clip(1.0 - dist, 0, 1) ** 0.7
base = np.array([0.75, 0.25, 0.25])
img = np.zeros((n, n, 3))
for k in range(3):
    img[:, :, k] = base[k] * (0.25 + 0.75 * light)
img[dist > 1] = 1.0
ax.imshow(img, extent=(1, 9, 1, 9), origin="lower", interpolation="bilinear")
ax.add_patch(Circle((5, 5), 4, facecolor="none", edgecolor="black", lw=1.4))
ax.text(5, 0.8, ar("التظليل يصنع الاستدارة"), ha="center", fontsize=9.5)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "foster-art-of-oil-painting-fig4-basic-shapes.png")

# ---------------------------------------------------------------- fig 5: stroke techniques
fig, axes = plt.subplots(2, 3, figsize=(11.5, 7.0))
fig.suptitle(ar("تقنيات الضربات"), fontsize=15)
rng = np.random.default_rng(7)
panels = [
    ("الإمباستو", "impasto"),
    ("التزجيج", "glaze"),
    ("السكامبلينغ", "scumble"),
    ("الفرشاة الجافة", "drybrush"),
    ("الكشط بالسكين", "scrape"),
    ("التنقيط", "stipple"),
]
for ax, (label, kind) in zip(axes.flat, panels):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(label), fontsize=12)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#f3ead8", edgecolor="black", lw=1))
    if kind == "impasto":
        for _ in range(26):
            x, y = rng.uniform(1.2, 7.6, 2)
            w, h = rng.uniform(1.0, 2.0), rng.uniform(0.5, 1.0)
            ang = rng.uniform(0, 180)
            c = rng.choice(["#b3402e", "#d98e32", "#3f6fb0", "#5a7d4a"])
            ax.add_patch(Rectangle((x, y), w, h, angle=ang, facecolor=c,
                                   edgecolor="#5a2d12", lw=0.8, alpha=0.95))
        ax.text(5, 0.7, ar("طبقات سميكة بضربات ظاهرة"), ha="center", fontsize=9)
    elif kind == "glaze":
        v_gradient(ax, 0.5, 9.5, 0.5, 9.5, "#d94f30", "#f2b705")
        ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#2e6fb0", alpha=0.28,
                               edgecolor="none"))
        ax.text(5, 0.7, ar("طبقة رقيقة شفافة فوق طبقة جافة"), ha="center", fontsize=9)
    elif kind == "scumble":
        v_gradient(ax, 0.5, 9.5, 0.5, 9.5, "#4a7a5a", "#7fb069")
        for _ in range(60):
            x, y = rng.uniform(0.5, 9.5, 2)
            ax.plot(x, y, "o", ms=rng.uniform(4, 11), color="#e8e4d8",
                    alpha=0.45, mec="none")
        ax.text(5, 0.7, ar("لون نصف شفاف فوق لون جاف للضباب"), ha="center", fontsize=9)
    elif kind == "drybrush":
        for yy in np.linspace(1.5, 8.5, 9):
            xs = np.linspace(1, 9, 40)
            ys = yy + rng.normal(0, 0.12, 40)
            ax.plot(xs, ys, color="#7a4a21", lw=2.2, alpha=0.75, solid_capstyle="round")
            ax.plot(xs, ys + 0.25, color="#c98d4b", lw=1.4, alpha=0.6)
        ax.text(5, 0.7, ar("فرشاة جافة تسحب خطوطا متكسرة"), ha="center", fontsize=9)
    elif kind == "scrape":
        v_gradient(ax, 0.5, 9.5, 0.5, 9.5, "#5b4636", "#8a6a4a")
        for _ in range(14):
            x = rng.uniform(1, 9)
            ax.plot([x, x + rng.uniform(-0.6, 0.6)], [9, 1.2],
                    color="#f3ead8", lw=rng.uniform(1.5, 3.5), alpha=0.9)
        ax.text(5, 0.7, ar("طرف السكين يكشف اللون التحتي"), ha="center", fontsize=9)
    else:
        for _ in range(240):
            x, y = rng.uniform(0.7, 9.3, 2)
            ax.plot(x, y, "o", ms=rng.uniform(2, 6),
                    color=rng.choice(["#2e4a6b", "#b3402e", "#d98e32"]), alpha=0.85)
        ax.text(5, 0.7, ar("نقاط صغيرة للانعكاس والملمس"), ha="center", fontsize=9)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "foster-art-of-oil-painting-fig5-stroke-techniques.png")

# ---------------------------------------------------------------- fig 6: aerial perspective
fig, ax = plt.subplots(figsize=(10.5, 6.2))
fig.suptitle(ar("العمق الجوي الدافئ يتقدم والبارد يتراجع"), fontsize=15)
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
# sky
v_gradient(ax, 0, 10, 4.6, 7, "#7fb2e0", "#dceef7")
# distant mountain, cool and pale
ax.add_patch(Polygon([(0, 4.6), (2.5, 6.0), (5, 4.6), (7.5, 5.7), (10, 4.6)],
                     closed=True, facecolor="#9db8d2", edgecolor="none"))
# middle hill, mid green-blue
ax.add_patch(Polygon([(0, 4.6), (3, 5.0), (6.5, 4.7), (10, 4.9), (10, 3.2), (0, 3.2)],
                     closed=True, facecolor="#6a9a7a", edgecolor="none"))
# water with reflection, horizontal strokes
v_gradient(ax, 0, 10, 1.6, 3.2, "#4a7a9a", "#8fb8cc")
for yy in np.linspace(1.9, 3.0, 8):
    ax.plot([0.4, 9.6], [yy, yy], color="white", lw=1.4, alpha=0.5)
# warm foreground, saturated
ax.add_patch(Polygon([(0, 1.6), (10, 1.6), (10, 0), (0, 0)],
                     closed=True, facecolor="#b06a2e", edgecolor="none"))
rng2 = np.random.default_rng(3)
for _ in range(40):
    x, y = rng2.uniform(0.3, 9.7), rng2.uniform(0.2, 1.4)
    ax.plot(x, y, "o", ms=rng2.uniform(4, 10),
            color=rng2.choice(["#d98e32", "#b3402e", "#e8c84a", "#5a7d4a"]))
# a foreground tree, dark and sharp
ax.plot([1.6, 1.6], [1.2, 3.4], color="#4a2e16", lw=5, solid_capstyle="round")
ax.add_patch(Circle((1.6, 3.9), 0.9, facecolor="#2e5339", edgecolor="none"))
ax.add_patch(Circle((1.0, 3.4), 0.6, facecolor="#3a6a44", edgecolor="none"))
ax.add_patch(Circle((2.2, 3.4), 0.6, facecolor="#3a6a44", edgecolor="none"))
ax.text(5, 6.55, ar("البعيد أفتح وأبرد وأقل تفصيلا"), ha="center", fontsize=10.5, color="#1d3557")
ax.text(8.6, 2.4, ar("الانعكاس أغمق وأضبابي"), ha="center", fontsize=9.5, color="white")
ax.text(5, 0.35, ar("المقدمة أدفأ وأغمق وأوضح"), ha="center", fontsize=10.5, color="white")
save(fig, "foster-art-of-oil-painting-fig6-aerial-perspective.png")

# ---------------------------------------------------------------- verify
print("FIGURES:", len(FIGS))
ok = True
for p in FIGS:
    ok = check(p) and ok
print("ALL OK" if ok and len(FIGS) == 6 else "FAILED")
