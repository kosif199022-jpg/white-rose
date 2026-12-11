#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Barnard, The Theory and Practice of Landscape Painting in Water-Colours
(1885) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson barnard-landscape-painting-water-colours.md):
  R1  white light separates into seven prismatic rays and recombines
  R2  colour lives in the light, not in the object
  R3  opaque mixtures darken; transparent glazes keep light
  R4  complementary pairs: red/green, blue/orange, yellow/violet
  R5  sunset sky gradation: warm near the sun, blue away from it
  R6  aerial perspective: distance sinks into one neutral grey
  R7  flat tint, gradated tint, dry brush, blotting, taking out
  R8  horizon at one third, point of sight off centre, one focus

Run:  python3 barnard-landscape-painting-water-colours.py
Outputs (in this directory):
  barnard-fig1-spectrum.png
  barnard-fig2-complements.png
  barnard-fig3-sunset.png
  barnard-fig4-aerial.png
  barnard-fig5-washes.png
  barnard-fig6-composition.png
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


# ---------------------------------------------------------------- figure 1
# The prismatic spectrum: seven rays, recombined they make white light.
spec = [
    ("أحمر", "#D62728"), ("برتقالي", "#F58220"), ("أصفر", "#F2C200"),
    ("أخضر", "#2E8B3A"), ("أزرق", "#1F5FBF"), ("نيلي", "#3B2E7A"),
    ("بنفسجي", "#7B4BA6"),
]
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الطيف المنشوري: الضوء الأبيض سبعة أشعة"), fontsize=16)

ax = axes[0]
ax.set_title(ar("الأشعة السبعة بالترتيب"), fontsize=12)
ax.set_xlim(0, 7); ax.set_ylim(0, 10); ax.axis("off")
for i, (name, c) in enumerate(spec):
    ax.add_patch(Rectangle((i, 2), 1, 6, facecolor=c, edgecolor="white", lw=1))
    ax.text(i + 0.5, 1.2, ar(name), ha="center", va="top", fontsize=11)
ax.text(3.5, 9.2, ar("الأصفر والأخضر أشد إضاءة من الأزرق والبنفسجي"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("الأشعة مجتمعة تعود ضوءا أبيض"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Polygon([(1, 8), (1, 2), (4, 5)], closed=True,
                     facecolor="#DDDDDD", edgecolor="black", lw=1.5))
ax.text(1.6, 5, ar("منشور"), ha="left", va="center", fontsize=11)
for i, (name, c) in enumerate(spec):
    y = 8 - i * 1.0
    ax.plot([4, 7], [5, y], color=c, lw=3)
ax.add_patch(Rectangle((7, 1.4), 0.8, 7.2, facecolor="white",
                       edgecolor="black", lw=1.2))
ax.text(8.4, 5, ar("ضوء أبيض"), ha="left", va="center", fontsize=11)
ax.text(5, 9.2, ar("كل شعاع ثابت لا يتغير لونه"),
        ha="center", fontsize=10)
save(fig, "barnard-fig1-spectrum.png")

# ---------------------------------------------------------------- figure 2
# Complementary circle: primaries, secondaries, opposite pairs.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الألوان المكمّلة: كل لون نقيضه عبر الدائرة"), fontsize=16)

ax = axes[0]
ax.set_title(ar("الدائرة: الأوليات والثانويات"), fontsize=12)
ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35)
ax.set_aspect("equal"); ax.axis("off")
wheel = [
    ("أحمر", "#D62728", 90), ("برتقالي", "#F58220", 30),
    ("أصفر", "#F2C200", -30), ("أخضر", "#2E8B3A", -90),
    ("أزرق", "#1F5FBF", -150), ("بنفسجي", "#7B4BA6", 150),
]
for name, c, ang in wheel:
    a = np.deg2rad(ang)
    x, y = 0.85 * np.cos(a), 0.85 * np.sin(a)
    ax.add_patch(Circle((x, y), 0.34, facecolor=c, edgecolor="black", lw=1.2))
    ax.text(x, y, ar(name), ha="center", va="center", color="white",
            fontsize=10, weight="bold")
ax.add_patch(Circle((0, 0), 0.30, facecolor="#EEEEEE", edgecolor="black", lw=1))
ax.text(0, 0, ar("أبيض"), ha="center", va="center", fontsize=11)

ax = axes[1]
ax.set_title(ar("أزواج مكمّلة تصنع الأبيض معا"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
pairs = [
    ("أحمر", "#D62728", "أخضر", "#2E8B3A"),
    ("أزرق", "#1F5FBF", "برتقالي", "#F58220"),
    ("أصفر", "#F2C200", "بنفسجي", "#7B4BA6"),
]
for i, (n1, c1, n2, c2) in enumerate(pairs):
    y = 8 - i * 2.6
    ax.add_patch(Circle((2.2, y), 0.9, facecolor=c1, edgecolor="black", lw=1.2))
    ax.text(2.2, y, ar(n1), ha="center", va="center", color="white",
            fontsize=10, weight="bold")
    ax.annotate("", xy=(6.2, y), xytext=(3.6, y),
                arrowprops=dict(arrowstyle="<->", color="black", lw=1.5))
    ax.text(4.9, y + 0.5, ar("يكمل"), ha="center", fontsize=9)
    ax.add_patch(Circle((7.3, y), 0.9, facecolor=c2, edgecolor="black", lw=1.2))
    ax.text(7.3, y, ar(n2), ha="center", va="center", color="white",
            fontsize=10, weight="bold")
    ax.text(9.2, y, ar("أبيض"), ha="center", va="center", fontsize=10)
ax.text(5, 0.6, ar("انظر إلى الأحمر طويلا ثم إلى ورقة بيضاء تر الأخضر المزرق"),
        ha="center", fontsize=10)
save(fig, "barnard-fig2-complements.png")

# ---------------------------------------------------------------- figure 3
# Sunset sky gradation: warm near the sun, cobalt away from it.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("سماء الغروب: دافئ قرب الشمس وبارد بعيدا عنها"), fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ny = 220
grad = np.zeros((ny, 400, 3))
warm = np.array([0.98, 0.80, 0.25])
rose = np.array([0.85, 0.35, 0.35])
blue = np.array([0.25, 0.45, 0.75])
for j in range(400):
    x = j / 399.0
    top = warm * (1 - x) + blue * x
    bot = rose * (1 - x) + blue * x
    for i in range(ny):
        t = i / (ny - 1.0)
        grad[i, j] = bot * (1 - t) + top * t
ax.imshow(grad, extent=(0, 10, 2.0, 10), origin="lower", aspect="auto")
sun = plt.matplotlib.patches.Ellipse((2.0, 5.4), 0.65, 1.15,
                                     facecolor="#FFF3C4", edgecolor="#F2C200", lw=2)
ax.add_patch(sun)
ax.text(2.0, 5.4, ar("الشمس"), ha="center", va="center", fontsize=10)
# clouds: light side firm, shadow side melting into blue
for (cx, cy, w) in [(6.5, 7.6, 2.2), (4.2, 8.4, 1.6), (8.2, 6.4, 1.5)]:
    ax.add_patch(Circle((cx, cy), w * 0.45, facecolor="#FDEBD0",
                        edgecolor="none", alpha=0.95))
    ax.add_patch(Circle((cx + w * 0.3, cy - 0.25), w * 0.35,
                        facecolor="#E8C8C0", edgecolor="none", alpha=0.9))
# land silhouette
xs = np.linspace(0, 10, 200)
land = 3.2 - 0.5 * np.exp(-((xs - 7.0) ** 2) / 1.2) - 0.25 * np.sin(xs * 1.3)
ax.fill_between(xs, 0, land, color="#4A3B2E")
ax.plot(xs, land, color="#2E2418", lw=1.5)
ax.text(5, 2.2, ar("أرض أغمق من السماء دائما"), ha="center",
        color="white", fontsize=11)
ax.text(5, 1.2, ar("الغيم يترك بلا غسلات باردة ثم يظلل جانبه البعيد عن الشمس"),
        ha="center", color="white", fontsize=10)
ax.annotate(ar("كادميوم قرب الشمس"), xy=(1.2, 9.2), fontsize=10,
            xytext=(0.2, 9.7), ha="left")
ax.annotate(ar("كوبالت بعيدا"), xy=(9.0, 9.2), fontsize=10,
            xytext=(7.6, 9.7), ha="left")
save(fig, "barnard-fig3-sunset.png")

# ---------------------------------------------------------------- figure 4
# Aerial perspective: ridges sink into one neutral grey with distance.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("المنظور الهوائي: البعد يذيب اللون في رمادي واحد"), fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((0, 7.0), 10, 3.0, facecolor="#BFD4E6", edgecolor="none"))
ax.text(5, 8.6, ar("السماء أفتح من كل ما على الأرض"), ha="center", fontsize=11)
ridges = [
    (7.0, "#8A99A8", "بعيد", "رمادي بارد موحد"),
    (5.4, "#7A7268", "أبعد قليلا", "أدفأ قليلا"),
    (3.8, "#5D5648", "وسط", "أخضر داكن مكسور"),
    (2.2, "#3E4A2E", "قريب", "أخضر غني دافئ"),
]
for base, color, lab, note in ridges:
    xs = np.linspace(0, 10, 300)
    peak = base + 0.9 * np.exp(-((xs - 3.0) ** 2) / 4.0) \
        + 0.6 * np.exp(-((xs - 7.5) ** 2) / 2.5) \
        + 0.25 * np.sin(xs * 2.1 + base)
    ax.fill_between(xs, 0, peak, color=color)
    ax.plot(xs, peak, color="black", lw=0.8, alpha=0.5)
    ax.text(5, base - 0.15, ar(lab), ha="center", fontsize=10, color="white",
            weight="bold")
    ax.text(5, base - 0.65, ar(note), ha="center", fontsize=9, color="white")
ax.text(5, 0.5, ar("كلما بعد الشيء قل تباين نوره وظله ولونه"), ha="center",
        color="white", fontsize=11)
save(fig, "barnard-fig4-aerial.png")

# ---------------------------------------------------------------- figure 5
# Five wash techniques on one sheet.
fig, axes = plt.subplots(1, 5, figsize=(12, 7.2))
fig.suptitle(ar("خمس طرق للغسلة: مسطحة ومتدرجة وجافة وملطخة ومرفوعة"), fontsize=16)
titles = ["مسطحة", "متدرجة", "فرشاة جافة", "تلطيخ", "رفع اللون"]
for k, ax in enumerate(axes):
    ax.set_title(ar(titles[k]), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="white",
                           edgecolor="black", lw=1))
    if k == 0:
        ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#C9A227",
                               edgecolor="none", alpha=0.85))
        ax.text(5, 0.9, ar("لون واحد متساو"), ha="center", fontsize=9)
    elif k == 1:
        n = 100
        grad = np.zeros((n, n, 3))
        base = np.array([0.79, 0.64, 0.15])
        for i in range(n):
            grad[i, :, :] = base * (0.25 + 0.75 * i / (n - 1.0))
        ax.imshow(grad, extent=(1.5, 8.5, 1.5, 8.5), origin="lower",
                  aspect="auto", zorder=3)
        ax.text(5, 0.9, ar("فاتح إلى غامق"), ha="center", fontsize=9)
    elif k == 2:
        rng = np.random.default_rng(7)
        for i in range(26):
            y = 1.8 + i * 0.26
            x0 = 1.6 + rng.uniform(0, 0.8)
            ax.plot([x0, 8.4 - rng.uniform(0, 0.8)], [y, y],
                    color="#6B5B3E", lw=2.2, solid_capstyle="butt")
        ax.text(5, 0.9, ar("سحب جانبي خشن"), ha="center", fontsize=9)
    elif k == 3:
        ax.add_patch(Circle((4.2, 6.5), 2.2, facecolor="#2E8B3A",
                            edgecolor="none", alpha=0.75))
        ax.add_patch(Circle((6.2, 4.6), 2.0, facecolor="#F2C200",
                            edgecolor="none", alpha=0.7))
        ax.add_patch(Circle((5.2, 5.6), 1.6, facecolor="#3E6B2E",
                            edgecolor="none", alpha=0.6))
        ax.text(5, 0.9, ar("ألوان تسبح بعضها في بعض"), ha="center", fontsize=9)
    else:
        ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#5B4A8A",
                               edgecolor="none", alpha=0.85))
        ax.add_patch(Circle((5, 6.0), 1.5, facecolor="white",
                            edgecolor="none"))
        ax.add_patch(Circle((6.6, 3.6), 0.9, facecolor="white",
                            edgecolor="none"))
        ax.text(5, 0.9, ar("مسح بالماء يكشف الورق"), ha="center", fontsize=9)
save(fig, "barnard-fig5-washes.png")

# ---------------------------------------------------------------- figure 6
# Composition: horizon at one third, oval focus, point of sight off centre.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("التكوين: الأفق في الثلث ونقطة الاهتمام خارج الوسط"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.5), 11, 8, facecolor="#EAF2F8",
                       edgecolor="black", lw=2))
# sky and land
ax.add_patch(Rectangle((0.5, 3.5), 11, 5.0, facecolor="#BFD4E6", edgecolor="none"))
ax.add_patch(Rectangle((0.5, 0.5), 11, 3.0, facecolor="#7A9A5B", edgecolor="none"))
# horizon line at one third from the base
ax.plot([0.5, 11.5], [3.5, 3.5], color="#B03030", lw=2, ls="--")
ax.text(11.3, 3.75, ar("خط الأفق"), ha="right", color="#B03030", fontsize=11)
ax.text(0.7, 3.75, ar("ثلث الارتفاع"), ha="left", color="#B03030", fontsize=10)
ax.text(0.7, 7.6, ar("ثلثان سماء"), ha="left", fontsize=10)
# oval holding the principal objects
oval = plt.matplotlib.patches.Ellipse((6.0, 4.4), 8.0, 5.6, fill=False,
                                      edgecolor="#B03030", lw=1.5, ls=":")
ax.add_patch(oval)
ax.text(6.0, 7.6, ar("بيضاوي يجمع الأهم"), ha="center", color="#B03030",
        fontsize=10)
# point of sight off centre
ax.plot([7.8], [3.5], marker="x", color="#B03030", ms=12, mew=2)
ax.text(7.8, 3.1, ar("نقطة النظر"), ha="center", color="#B03030", fontsize=10)
# principal group: cottage + tree
ax.add_patch(Rectangle((6.9, 3.5), 1.8, 1.2, facecolor="#C9A227",
                       edgecolor="black", lw=1.2))
ax.add_patch(Polygon([(6.7, 4.7), (7.8, 5.6), (8.9, 4.7)], closed=True,
                     facecolor="#8A4A2E", edgecolor="black", lw=1.2))
ax.add_patch(plt.matplotlib.patches.Ellipse((9.9, 5.6), 1.35, 1.8,
                     facecolor="#2E8B3A", edgecolor="black", lw=1))
ax.plot([9.9, 9.9], [3.5, 4.8], color="#5B3A1E", lw=3)
# wedge of shadow leading the eye to the cottage
ax.add_patch(Polygon([(0.5, 0.5), (6.9, 3.5), (6.9, 4.2), (0.5, 2.2)],
                     closed=True, facecolor="#4A5A6B", alpha=0.45,
                     edgecolor="none"))
ax.text(2.6, 1.5, ar("إسفين ظل يقود العين"), ha="center", fontsize=10)
# small figure as scale and focus echo
ax.plot([7.4, 7.4], [3.5, 4.15], color="#B03030", lw=2.5)
ax.add_patch(Circle((7.4, 4.3), 0.14, facecolor="#B03030", edgecolor="none"))
ax.text(7.4, 2.75, ar("شكل صغير يحدد المقياس"), ha="center", fontsize=9)
ax.text(6.0, 0.15, ar("لا تقسم الصورة نصفين ولا تضع نقطتي اهتمام متساويتين"),
        ha="center", fontsize=10)
save(fig, "barnard-fig6-composition.png")

print("done: 6 figures")
