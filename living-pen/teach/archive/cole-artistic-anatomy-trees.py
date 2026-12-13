#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on Rex Vicat Cole,
"The Artistic Anatomy of Trees" (1920).

Original code: draws six tree-construction figures from the book's
rules, using only matplotlib + numpy. No image from the book is copied.
Run:  python3 cole-artistic-anatomy-trees.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon
import numpy as np

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager


def ar(text):
    """Return `text` shaped for matplotlib (presentation forms + RTL order)."""
    return get_display(arabic_reshaper.reshape(text))


_AR_FONT = ("Noto Sans Arabic" if any(
    f.name == "Noto Sans Arabic"
    for f in font_manager.fontManager.ttflist) else "DejaVu Sans")
plt.rcParams["font.family"] = (
    [_AR_FONT, "DejaVu Sans"] if _AR_FONT != "DejaVu Sans" else "DejaVu Sans")

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    print("saved:", name, os.path.getsize(path), "bytes")


BROWN = "#7a4a2b"
GREEN = "#3d6b35"
LGREEN = "#7da05c"
SKY = "#bcd6e8"
DARK = "#2e2e2e"


def tree_crown(ax, cx, cy, rx, ry, color=GREEN, alpha=0.85, n=9, seed=3):
    """A foliage mass drawn as overlapping circles (own construction)."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = cx + rng.uniform(-rx * 0.55, rx * 0.55)
        y = cy + rng.uniform(-ry * 0.45, ry * 0.45)
        r = rng.uniform(0.35, 0.6)
        ax.add_patch(Circle((x, y), r, color=color, alpha=alpha, lw=0))
    ax.add_patch(Ellipse((cx, cy), 2 * rx, 2 * ry, color=color,
                         alpha=0.35, lw=0))


def trunk(ax, x0, y0, x1, y1, lw=3.0, color=BROWN):
    ax.plot([x0, x1], [y0, y1], color=color, lw=lw, solid_capstyle="round")


# ---------------------------------------------------------------- fig 1
# Balance of a leaning tree: foliage mass over the base, roots grip bank
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")

ax = axes[0]
ax.set_title(ar("شجرة مائلة متوازنة"), fontsize=12)
ax.plot([0, 10], [1.2, 1.2], color="#8a7a5a", lw=3)
tree_crown(ax, 6.2, 7.2, 2.4, 1.9, seed=5)
trunk(ax, 5.0, 1.2, 6.2, 5.6, lw=4.5)
ax.plot([5.0, 5.0], [1.2, 9.6], color="#b03a2e", lw=1.2, ls="--")
ax.plot(5.0, 1.2, "o", ms=7, color="#b03a2e")
ax.text(5.0, 0.35, ar("الخط العمودي يمر بالقاعدة"), ha="center", fontsize=9,
        color="#b03a2e")
ax.text(8.6, 8.6, ar("الكتلة فوق القاعدة"), ha="center", fontsize=9)

ax = axes[1]
ax.set_title(ar("جذور تمسك الضفة"), fontsize=12)
ax.plot([0, 10], [6.0, 2.0], color="#8a7a5a", lw=3)
ax.fill_between([0, 10], [6.0, 2.0], [0, 0], color="#d8c9a3", alpha=0.6)
tree_crown(ax, 3.2, 8.0, 2.2, 1.7, seed=7)
trunk(ax, 4.6, 4.16, 3.2, 7.4, lw=4.5)
for (ex, ey) in [(5.8, 3.3), (3.6, 3.4), (5.1, 2.9), (4.0, 3.1)]:
    ax.plot([4.6, ex], [4.16, ey], color=BROWN, lw=2.2,
            solid_capstyle="round")
ax.text(5.0, 0.5, ar("الجذور البارزة تثبت الشجرة المائلة"), ha="center",
        fontsize=9, color=BROWN)
save(fig, "cole-artistic-anatomy-trees_fig1_balance.png")

# ---------------------------------------------------------------- fig 2
# Balance of dark and light spaces: diagonal division + small counterweights
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("توازن المساحات الداكنة مع الفاتحة"), fontsize=12)
ax.add_patch(Polygon([(0, 0), (10, 0), (10, 6), (0, 6)], closed=True,
                       facecolor="#f2ead8", edgecolor=DARK, lw=1.2))
ax.add_patch(Polygon([(0, 0), (6.5, 0), (10, 6), (3.5, 6)], closed=True,
                       facecolor="#3d4a2e", alpha=0.9, lw=0))
ax.add_patch(Circle((8.2, 1.4), 0.55, color="#3d4a2e", alpha=0.9, lw=0))
ax.add_patch(Circle((3.4, 4.5), 0.4, color="#f2ead8", alpha=0.95, lw=0))
ax.text(5.0, 5.45, ar("قطر مائل يقسم اللوحة"), ha="center", fontsize=9,
        color="white")
ax.text(8.2, 0.35, ar("ظلمة صغيرة في النور"), ha="center", fontsize=9)
ax.text(3.4, 3.75, ar("نور صغير في الظلمة"), ha="center", fontsize=9,
        color="white")
ax.text(5.0, 2.6, ar("لا تساوي تام ولا غياب للتوازن"), ha="center",
        fontsize=9, color="white")
save(fig, "cole-artistic-anatomy-trees_fig2_dark_light.png")

# ---------------------------------------------------------------- fig 3
# Sky apertures: round lights with diffused rims inside the foliage mass
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("فتحات السماء داخل أوراق الشجرة"), fontsize=12)
ax.add_patch(Polygon([(0, 0), (10, 0), (10, 6), (0, 6)], closed=True,
                       facecolor=SKY, edgecolor=DARK, lw=1.2))
tree_crown(ax, 5.0, 3.4, 3.6, 2.2, color=GREEN, seed=11)
trunk(ax, 5.0, 0.0, 5.0, 2.0, lw=4.0)
rng = np.random.default_rng(2)
for (x, y, r) in [(3.2, 4.2, 0.55), (5.4, 4.6, 0.42), (6.8, 3.4, 0.65),
                  (4.2, 2.6, 0.38), (6.0, 2.4, 0.30), (3.6, 3.2, 0.30)]:
    ax.add_patch(Circle((x, y), r * 1.35, color="#eaf3f8", alpha=0.55, lw=0))
    ax.add_patch(Circle((x, y), r, color="#ffffff", alpha=0.95, lw=0))
ax.text(5.0, 0.35, ar("الفتحات الصغيرة تبدو كرات ضوئية بحواف منتشرة"),
        ha="center", fontsize=9)
ax.text(8.6, 5.4, ar("اللون أقوى في وسط الكتلة"), ha="center", fontsize=9)
save(fig, "cole-artistic-anatomy-trees_fig3_sky_apertures.png")

# ---------------------------------------------------------------- fig 4
# Outline lines: straight, gently curved and full round lines on one tree
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("أنواع الخطوط في محيط الشجرة"), fontsize=12)
# straight-edged elm-like crown (left)
ax.add_patch(Polygon([(0.8, 4.6), (2.6, 5.2), (4.2, 4.4), (3.6, 2.6),
                      (1.4, 2.6)], closed=True, facecolor=LGREEN,
                       edgecolor=DARK, lw=1.2))
trunk(ax, 2.5, 0.6, 2.5, 2.6, lw=3.5)
ax.text(2.5, 1.35, ar("خطوط مستقيمة"), ha="center", fontsize=9)
ax.text(2.5, 5.55, ar("الدردار"), ha="center", fontsize=9)
# gently curved birch-like crown (middle): a wide soft dome, not a circle
th = np.linspace(0, 2 * np.pi, 60)
ax.fill(5.5 + 1.5 * np.cos(th), 4.0 + 0.95 * np.sin(th),
        color=LGREEN, alpha=0.9)
ax.plot(5.5 + 1.5 * np.cos(th), 4.0 + 0.95 * np.sin(th), color=DARK,
        lw=1.2)
trunk(ax, 5.5, 0.6, 5.5, 3.05, lw=3.0)
ax.text(5.5, 1.35, ar("منحنيات رقيقة"), ha="center", fontsize=9)
ax.text(5.5, 5.55, ar("البتولا"), ha="center", fontsize=9)
# full round oak-like crown (right)
ax.add_patch(Circle((8.3, 3.9), 1.25, facecolor=GREEN, alpha=0.9,
                    edgecolor=DARK, lw=1.2))
trunk(ax, 8.3, 0.6, 8.3, 2.7, lw=3.5)
ax.text(8.3, 1.35, ar("دائرة ممتلئة"), ha="center", fontsize=9)
ax.text(8.3, 5.55, ar("البلوط"), ha="center", fontsize=9)
ax.text(5.0, 0.15, ar("المستقيم وقار والمنحني رشاقة والدائري ثقل"),
        ha="center", fontsize=9, color=BROWN)
save(fig, "cole-artistic-anatomy-trees_fig4_outline_lines.png")

# ---------------------------------------------------------------- fig 5
# Bud arrangements: opposite pairs, two rows, spiral rows, clustered
fig, axes = plt.subplots(1, 4, figsize=(11, 4.2))
titles = [ar("أزواج متقابلة"), ar("صفان متناوبان"), ar("صفوف حلزونية"),
          ar("عناقيد متجمعة")]
for ax, title in zip(axes, titles):
    ax.set_xlim(0, 4); ax.set_ylim(0, 6); ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10)

ax = axes[0]
ax.plot([2, 2], [0.5, 5.5], color=BROWN, lw=3)
for y in [1.6, 2.7, 3.8, 4.9]:
    ax.plot([2, 2], [y, y], "o", ms=1)
    ax.add_patch(Circle((1.55, y), 0.22, color=GREEN, lw=0))
    ax.add_patch(Circle((2.45, y), 0.22, color=GREEN, lw=0))
ax.text(2, 0.15, ar("المران"), ha="center", fontsize=9)

ax = axes[1]
ax.plot([2, 2], [0.5, 5.5], color=BROWN, lw=3)
for i, y in enumerate([1.6, 2.3, 3.0, 3.7, 4.4, 5.1]):
    x = 1.55 if i % 2 == 0 else 2.45
    ax.add_patch(Circle((x, y), 0.22, color=GREEN, lw=0))
ax.text(2, 0.15, ar("الزان"), ha="center", fontsize=9)

ax = axes[2]
ax.plot([2, 2], [0.5, 5.5], color=BROWN, lw=3)
angles = [0, 72, 144, 216, 288, 0, 72, 144]
for i, y in enumerate(np.linspace(1.5, 5.2, 8)):
    a = np.deg2rad(angles[i])
    x = 2 + 0.45 * np.cos(a)
    ax.add_patch(Circle((x, y), 0.20, color=GREEN, lw=0))
ax.text(2, 0.15, ar("البلوط"), ha="center", fontsize=9)

ax = axes[3]
ax.plot([2, 2], [0.5, 5.5], color=BROWN, lw=3)
for y in [1.8, 3.4, 5.0]:
    for dx in [-0.45, 0.0, 0.45]:
        ax.add_patch(Circle((2 + dx, y), 0.20, color=GREEN, lw=0))
ax.text(2, 0.15, ar("التنوب"), ha="center", fontsize=9)
fig.suptitle(ar("ترتيب البراعم على الغصن يحكم شكل الشجرة"), fontsize=12)
save(fig, "cole-artistic-anatomy-trees_fig5_bud_arrangements.png")

# ---------------------------------------------------------------- fig 6
# Leader growth: telescope, fork, alternating curves + girth gradation
fig, axes = plt.subplots(1, 3, figsize=(11, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")

ax = axes[0]
ax.set_title(ar("القائد من القمة"), fontsize=11)
for i, (w, y0, y1) in enumerate([(5.0, 0.5, 3.2), (4.0, 3.2, 5.8),
                                 (3.0, 5.8, 8.2), (2.0, 8.2, 9.6)]):
    ax.plot([5, 5], [y0, y1], color=BROWN, lw=w, solid_capstyle="round")
ax.text(5, 0.15, ar("تلسكوب"), ha="center", fontsize=9)

ax = axes[1]
ax.set_title(ar("القائد من جانبين"), fontsize=11)
ax.plot([5, 5], [0.5, 4.0], color=BROWN, lw=5.0, solid_capstyle="round")
ax.plot([5, 3.2], [4.0, 7.0], color=BROWN, lw=3.5, solid_capstyle="round")
ax.plot([5, 6.8], [4.0, 7.0], color=BROWN, lw=3.5, solid_capstyle="round")
ax.plot([3.2, 2.2], [7.0, 9.4], color=BROWN, lw=2.2, solid_capstyle="round")
ax.plot([3.2, 4.4], [7.0, 9.4], color=BROWN, lw=2.2, solid_capstyle="round")
ax.plot([6.8, 7.8], [7.0, 9.4], color=BROWN, lw=2.2, solid_capstyle="round")
ax.plot([6.8, 5.6], [7.0, 9.4], color=BROWN, lw=2.2, solid_capstyle="round")
ax.text(5, 0.15, ar("تفرع"), ha="center", fontsize=9)

ax = axes[2]
ax.set_title(ar("القائد يتناوب اليمين واليسار"), fontsize=11)
xs = [5, 5.6, 4.4, 5.4, 4.7, 5.2]
ys = [0.5, 2.6, 4.6, 6.6, 8.4, 9.6]
ax.plot(xs, ys, color=BROWN, lw=4.0, solid_capstyle="round")
ax.text(5, 0.15, ar("منحنيات متناوبة"), ha="center", fontsize=9)
fig.suptitle(ar("كيف يستمر الجذع في النمو سنة بعد سنة"), fontsize=12)
save(fig, "cole-artistic-anatomy-trees_fig6_leader_growth.png")

print("figures:", len(FIGS))
for p in FIGS:
    print(" ", os.path.basename(p), os.path.getsize(p))
