#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blanc (trans. Doggett), The Grammar of Painting and Engraving (1889)
- executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson blanc-grammar-painting-engraving.md):
  R15 unity of arrangement, one dominant line
  R19 one point of sight, one point of distance
  R30 values before colours; unity of chiaro 'scuro
  R31 three primaries, three secondaries, complementary pairs
  R32 complements heighten by juxtaposition, destroy by mixture
  R33 shadow tinted with the complement of the colour
  R34 optical mixture and vibration of colours
  R35 touch is the painter's handwriting
  R37 engraving is translation, not copying
  R38 burin hatching; R39 free etching strokes; R40 wood/mezzotint/litho

Run:  python3 blanc-grammar-painting-engraving.py
Outputs (in this directory):
  blanc-fig1-rose.png
  blanc-fig2-contrast.png
  blanc-fig3-chiaroscuro.png
  blanc-fig4-perspective.png
  blanc-fig5-touch.png
  blanc-fig6-engraving.png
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
# The chromatic rose: 3 primaries, 3 secondaries, 6 intermediate shades.
# Complements sit opposite each other across the rose.
rose = [
    ("أصفر", "#F2C200"), ("زعفراني", "#E8A020"), ("برتقالي", "#F58220"),
    ("ناستورتيوم", "#E85A20"), ("أحمر", "#D62728"), ("عقيقي", "#A02040"),
    ("بنفسجي", "#7B4BA6"), ("جرسية", "#5B4BA6"), ("أزرق", "#1F5FBF"),
    ("فيروزي", "#2E8BA6"), ("أخضر", "#2E8B3A"), ("كبريتي", "#A8C020"),
]
fig, ax = plt.subplots(figsize=(10, 8.5))
fig.suptitle(ar("الوردة اللونية: ثلاث أوليات وثلاث ثانويات وست درجات وسيطة"),
             fontsize=15)
ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6)
ax.set_aspect("equal"); ax.axis("off")
n = len(rose)
for i, (name, c) in enumerate(rose):
    a0 = 90 - i * 30
    ax.add_patch(plt.matplotlib.patches.Wedge(
        (0, 0), 1.0, a0 - 30, a0, width=0.42, facecolor=c,
        edgecolor="white", lw=1.5))
    a = np.deg2rad(a0 - 15)
    x, y = 1.22 * np.cos(a), 1.22 * np.sin(a)
    ax.text(x, y, ar(name), ha="center", va="center", fontsize=10)
# complement chords: opposite pairs across the rose
for i in range(6):
    a = np.deg2rad(90 - i * 30 - 15)
    b = np.deg2rad(90 - (i + 6) * 30 - 15)
    ax.plot([0.55 * np.cos(a), 0.55 * np.cos(b)],
            [0.55 * np.sin(a), 0.55 * np.sin(b)],
            color="black", lw=0.8, ls=":", alpha=0.6)
ax.add_patch(Circle((0, 0), 0.30, facecolor="white", edgecolor="black", lw=1.2))
ax.text(0, 0, ar("أبيض"), ha="center", va="center", fontsize=11)
ax.text(0, -1.5, ar("كل لون يقابله مكمّله عبر الدائرة: يجاوره فيعلو، ويمزج به فيفنى"),
        ha="center", fontsize=11)
save(fig, "blanc-fig1-rose.png")

# ---------------------------------------------------------------- figure 2
# Simultaneous contrast: the same grey looks tinted by the complement
# of its ground; complementary neighbours heighten each other.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("التباين المتزامن: الجار يلوّن جاره بمكمّله"), fontsize=15)

ax = axes[0]
ax.set_title(ar("رمادي واحد على أربع أرضيات"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(-1.4, 10); ax.axis("off")
grounds = [("#D62728", "أحمر"), ("#F2C200", "أصفر"),
            ("#2E8B3A", "أخضر"), ("#1F5FBF", "أزرق")]
for i, (c, name) in enumerate(grounds):
    x0, y0 = (i % 2) * 5, 5 - (i // 2) * 5
    ax.add_patch(Rectangle((x0, y0), 5, 5, facecolor=c, edgecolor="white", lw=2))
    ax.add_patch(Rectangle((x0 + 1.5, y0 + 1.5), 2, 2, facecolor="#9A9A9A",
                           edgecolor="black", lw=1))
    ax.text(x0 + 2.5, y0 + 4.4, ar(name), ha="center", color="white",
            fontsize=10, weight="bold")
ax.text(5, -0.8, ar("الرمادي نفسه يبدو مائلا إلى مكمّل أرضيته"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("المكمّلان جنبا إلى جنب يعلو كل منهما"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
pairs = [
    ("أحمر", "#D62728", "أخضر", "#2E8B3A"),
    ("أزرق", "#1F5FBF", "برتقالي", "#F58220"),
    ("أصفر", "#F2C200", "بنفسجي", "#7B4BA6"),
]
for i, (n1, c1, n2, c2) in enumerate(pairs):
    y = 8 - i * 2.6
    ax.add_patch(Rectangle((0.5, y - 0.9), 3.6, 1.8, facecolor=c1,
                           edgecolor="black", lw=1))
    ax.text(2.3, y, ar(n1), ha="center", va="center", color="white",
            fontsize=11, weight="bold")
    ax.add_patch(Rectangle((5.9, y - 0.9), 3.6, 1.8, facecolor=c2,
                           edgecolor="black", lw=1))
    ax.text(7.7, y, ar(n2), ha="center", va="center", color="white",
            fontsize=11, weight="bold")
    ax.text(5, y, ar("+"), ha="center", va="center", fontsize=16)
ax.text(5, 0.6, ar("والمزج المتساوي بينهما يفنيهما في رمادي بلا لون"),
        ha="center", fontsize=10)
save(fig, "blanc-fig2-contrast.png")

# ---------------------------------------------------------------- figure 3
# Chiaro 'scuro shares: Venetian quarter/quarter/half, Rembrandt's
# eighth of light, Rubens' third of light; the bunch-of-grapes image.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الكياروسكورو: قسمة النور والظل والأنصاف"), fontsize=15)

ax = axes[0]
ax.set_title(ar("ثلاث قسمات مشهورة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
shares = [
    ("فينيسية", 0.25, 0.25, 0.50),
    ("رامبرانت", 0.125, 0.375, 0.50),
    ("روبنز", 0.33, 0.17, 0.50),
]
for i, (name, light, dark, half) in enumerate(shares):
    y = 8 - i * 2.8
    ax.text(0.3, y + 0.45, ar(name), ha="left", va="center", fontsize=11)
    x = 2.6
    for frac, c, lab in [(light, "#F7E9B0", "نور"),
                         (half, "#9A9A9A", "أنصاف"),
                         (dark, "#2B2B2B", "ظل")]:
        w = frac * 6.4
        ax.add_patch(Rectangle((x, y), w, 0.9, facecolor=c, edgecolor="black",
                               lw=0.8))
        if w > 0.9:
            ax.text(x + w / 2, y + 0.45, ar(lab), ha="center", va="center",
                    fontsize=9, color="black" if c != "#2B2B2B" else "white")
        x += w
ax.text(5, 0.6, ar("الأنصاف نصف الصورة دائما؛ والنور والظل يتقاسمان النصف الآخر"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("عنقود العنب: كتلة نور وكتلة ظل"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(11)
# bunch of grapes: one broad mass of light above, one broad mass of shade below
for row in range(5):
    for col in range(5 - row):
        cx = 5 + (col - (4 - row) / 2.0) * 1.15
        cy = 8.2 - row * 1.15
        light = 0.85 - row * 0.14 + rng.uniform(-0.03, 0.03)
        shade = str(max(0.15, min(0.9, light)))
        ax.add_patch(Circle((cx, cy), 0.52, facecolor=shade,
                            edgecolor="black", lw=0.7))
ax.plot([5, 5], [8.8, 9.6], color="#5B3A1E", lw=3)
ax.text(5, 1.2, ar("كل حبة نورها وظلها وانعكاسها؛ والعنقود كله كتلة واحدة"),
        ha="center", fontsize=10)
save(fig, "blanc-fig3-chiaroscuro.png")

# ---------------------------------------------------------------- figure 4
# Linear perspective: ground line, horizon line, vertical, point of
# sight, point of distance; the window-pane that draws itself.
fig, ax = plt.subplots(figsize=(12, 8))
fig.suptitle(ar("المنظور الخطي: ثلاث خطوط ونقطتا نظر وبعد"), fontsize=15)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
# window frame = picture plane
ax.add_patch(Rectangle((0.6, 0.6), 10.8, 7.4, facecolor="#EAF2F8",
                       edgecolor="black", lw=2.5))
# ground line
ax.plot([0.6, 11.4], [1.2, 1.2], color="black", lw=2)
ax.text(11.2, 0.85, ar("خط القاعدة"), ha="right", fontsize=10)
# horizon line at eye level
ax.plot([0.6, 11.4], [4.6, 4.6], color="#B03030", lw=2, ls="--")
ax.text(0.8, 4.85, ar("خط الأفق: مستوى العين"), ha="left", color="#B03030",
        fontsize=10)
# vertical through the point of sight
ax.plot([6.0, 6.0], [0.6, 8.0], color="#1F5FBF", lw=1.5, ls=":")
ax.text(6.2, 7.7, ar("عمودي يقسم الصورة"), ha="left", color="#1F5FBF",
        fontsize=10)
# point of sight and point of distance on the horizon
ax.plot([6.0], [4.6], marker="o", color="#B03030", ms=10)
ax.text(6.0, 4.15, ar("نقطة النظر"), ha="center", color="#B03030",
        fontsize=10, weight="bold",
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.95, pad=1.5))
ax.plot([10.2], [4.6], marker="s", color="#1F5FBF", ms=9)
ax.text(10.2, 4.15, ar("نقطة البعد"), ha="center", color="#1F5FBF",
        fontsize=10, weight="bold")
# converging lines: perpendiculars to the picture meet at the point of sight
for gx in [1.5, 3.0, 4.5, 7.5, 9.0, 10.5]:
    ax.plot([gx, 6.0], [1.2, 4.6], color="black", lw=1, alpha=0.7)
# a tiled floor receding
for k in range(1, 5):
    y = 1.2 + k * 0.85
    ax.plot([0.6 + k * 0.55, 11.4 - k * 0.55], [y, y], color="#7A7A7A",
            lw=0.9, alpha=0.7)
# a standing figure on the ground line, seen from eye level
ax.plot([3.0, 3.0], [1.2, 3.3], color="black", lw=2.5)
ax.add_patch(Circle((3.0, 3.55), 0.22, facecolor="black", edgecolor="none"))
ax.text(3.0, 0.85, ar("شكل واقف"), ha="center", fontsize=9)
ax.text(6.0, 0.25, ar("انظر من مسافة تساوي ثلاثة أضعاف أكبر بعد في الصورة"),
        ha="center", fontsize=11)
save(fig, "blanc-fig4-perspective.png")

# ---------------------------------------------------------------- figure 5
# Touch: the stroke changes with the substance it renders, and with
# the size of the work - broad in large works, delicate in small.
fig, axes = plt.subplots(1, 4, figsize=(12, 7.2))
fig.suptitle(ar("اللمسة: خط اليد يتغير بتغير المادة وحجم العمل"), fontsize=15)
panels = ["لحم بنقاط", "ستارة بخطوط", "ماء بخطوط أفقية", "غيم يذوب"]
for k, ax in enumerate(axes):
    ax.set_title(ar(panels[k]), fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="white",
                           edgecolor="black", lw=1))
    if k == 0:
        # flesh: round points, denser in shadow, sparser near light
        for row in range(9):
            for col in range(9):
                x = 1.6 + col * 0.85
                y = 1.6 + row * 0.85
                r = 0.30 - row * 0.018
                ax.add_patch(Circle((x, y), max(0.10, r), facecolor="#8A4A3A",
                                    edgecolor="none", alpha=0.85))
        ax.text(5, 0.9, ar("نقاط مستديرة منتظمة"), ha="center", fontsize=9)
    elif k == 1:
        # drapery: strokes follow the great folds, turn with the cloth
        for i in range(7):
            x0 = 1.4 + i * 1.15
            xs = np.linspace(x0, x0 + 0.7, 60)
            ys = 2.0 + 6.5 * (xs - x0) / 0.7 + 0.9 * np.sin((xs - x0) * 6)
            ax.plot(xs, ys, color="#3A3A6B", lw=2.2)
            ax.plot(xs + 0.35, ys - 0.4, color="#7A7AB0", lw=1.2, alpha=0.8)
        ax.text(5, 0.9, ar("الخط يدور مع الثنية"), ha="center", fontsize=9)
    elif k == 2:
        # calm water: horizontals parallel to the horizon, broken by sheen
        for i in range(10):
            y = 1.8 + i * 0.72
            x0 = 1.5 + (0.4 if i % 2 else 0.0)
            ax.plot([x0, 8.5 - (0.4 if i % 2 else 0.0)], [y, y],
                    color="#1F5FBF", lw=2.0 if i % 3 == 0 else 1.2)
        ax.text(5, 0.9, ar("أفقي متواز مع الأفق"), ha="center", fontsize=9)
    else:
        # clouds: strokes die out at the edge, never a hard contour
        for i in range(8):
            y = 2.2 + i * 0.85
            w = 6.5 - abs(i - 3.5) * 0.9
            x0 = 5 - w / 2
            ax.plot([x0, x0 + w], [y, y], color="#8A99A8",
                    lw=3.2, solid_capstyle="round", alpha=0.55 + i * 0.02)
        ax.text(5, 0.9, ar("الخط يموت عند الحافة"), ha="center", fontsize=9)
fig.text(0.5, 0.02, ar("عريضة في الكبير، رقيقة في الصغير؛ وطبيعية دائما لا مستعارة"),
         ha="center", fontsize=11)
save(fig, "blanc-fig5-touch.png")

# ---------------------------------------------------------------- figure 6
# Four engraving manners: burin, etching, mezzotint, wood.
fig, axes = plt.subplots(1, 4, figsize=(12, 7.2))
fig.suptitle(ar("أربع طرق في الحفر: لكل طريقة طبعها"), fontsize=15)
panels = ["نحاس بالبورين", "حفر مائي حر", "ميزوتنت", "خشب"]
for k, ax in enumerate(axes):
    ax.set_title(ar(panels[k]), fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="white",
                           edgecolor="black", lw=1))
    if k == 0:
        # burin: regular parallel hatchings crossed by second lines,
        # lozenges kept luminous in the shadow
        for i in range(9):
            x = 1.4 + i * 0.85
            ax.plot([x, x + 1.6], [1.6, 8.4], color="black", lw=1.4)
        for i in range(6):
            y = 2.2 + i * 1.1
            ax.plot([1.6, 8.4], [y, y + 1.2], color="black", lw=0.9,
                    alpha=0.8)
        ax.text(5, 0.9, ar("خطوط منتظمة متقاطعة"), ha="center", fontsize=9)
    elif k == 1:
        # etching: free strokes rarely crossed, much paper left white
        rng = np.random.default_rng(5)
        for i in range(14):
            x0 = 1.6 + rng.uniform(0, 5.5)
            y0 = 1.8 + rng.uniform(0, 5.5)
            ln = rng.uniform(1.0, 2.6)
            ang = rng.uniform(-0.5, 0.5)
            ax.plot([x0, x0 + ln * np.cos(ang)], [y0, y0 + ln * np.sin(ang)],
                    color="black", lw=1.6)
        ax.text(5, 0.9, ar("خطوط حرة والورق يعمل"), ha="center", fontsize=9)
    elif k == 2:
        # mezzotint: black ground, lights scraped back with a firm hand
        ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#1A1A1A",
                               edgecolor="none"))
        ax.add_patch(Ellipse((5, 6.4), 3.4, 2.6, facecolor="#E8E8E8",
                             edgecolor="none"))
        ax.add_patch(Ellipse((5, 4.0), 2.0, 1.3, facecolor="#9A9A9A",
                             edgecolor="none"))
        ax.text(5, 0.9, ar("نور يكشط من سواد"), ha="center", fontsize=9)
    else:
        # wood: bold black masses, white lines saved, terse expression
        ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="black",
                               edgecolor="none"))
        ax.add_patch(Polygon([(5, 7.8), (3.2, 3.4), (6.8, 3.4)], closed=True,
                             facecolor="white", edgecolor="none"))
        ax.add_patch(Rectangle((4.6, 1.9), 0.8, 1.5, facecolor="white",
                               edgecolor="none"))
        ax.plot([2.2, 7.8], [6.6, 6.6], color="white", lw=2.5)
        ax.plot([2.2, 7.8], [2.6, 2.6], color="white", lw=1.5)
        ax.text(5, 0.9, ar("كتل سوداء وخطوط بيضاء"), ha="center", fontsize=9)
fig.text(0.5, 0.02, ar("الحفر ترجمة: القيم لا الألوان تنتقل من اللوحة إلى النحاس"),
         ha="center", fontsize=11)
save(fig, "blanc-fig6-engraving.png")

print("done: 6 figures")
