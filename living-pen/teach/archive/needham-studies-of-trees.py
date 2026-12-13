#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on J. Needham,
"Studies of Trees" (Second Series: Fir, Larch, Elm, Chestnut,
Birch, Lime, Poplar, Willow), London: Blackie & Son, 1884.

Original code: draws six tree-construction figures from the book's
rules, using only matplotlib + numpy + arabic_reshaper + python-bidi.
No image from the book is copied; every figure is a code reconstruction
of a procedure the book teaches.
Run:  python3 needham-studies-of-trees.py
Exit 0 and writes 6 valid PNGs next to this script.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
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
DBROWN = "#4a2e1c"
GREEN = "#3d6b35"
LGREEN = "#7da05c"
DGREEN = "#2c4a26"
SKY = "#bcd6e8"
GREY = "#8a8a7a"
CINNAMON = "#b0612e"
ASH = "#9a938a"


def ground(ax, y=0.8):
    ax.plot([0, 10], [y, y], color="#8a7a5a", lw=2.5)


def fir_silhouette(ax, cx, base, h, w, color=GREEN, seed=3):
    """Scotch fir: massive trunk, irregular whorled branches, broad crown."""
    rng = np.random.default_rng(seed)
    ax.plot([cx, cx], [base, base + h * 0.55], color=DBROWN, lw=5,
            solid_capstyle="round")
    for i, frac in enumerate([0.15, 0.32, 0.5, 0.68, 0.85]):
        y = base + h * frac
        half = w * (1.0 - frac * 0.75) * rng.uniform(0.85, 1.1)
        ax.add_patch(Polygon([(cx, y + h * 0.10),
                              (cx - half, y - h * 0.06),
                              (cx + half, y - h * 0.06)],
                             closed=True, color=color, alpha=0.85, lw=0))
    ax.add_patch(Ellipse((cx, base + h * 0.92), w * 0.5, h * 0.16,
                         color=color, alpha=0.9, lw=0))


def larch_silhouette(ax, cx, base, h, w, color="#5a8a3c", seed=4):
    """Larch: erect pyramid, slender branches, drooping spray, pointed top."""
    rng = np.random.default_rng(seed)
    ax.plot([cx, cx], [base, base + h], color=DBROWN, lw=3.5,
            solid_capstyle="round")
    for frac in np.linspace(0.08, 0.92, 9):
        y = base + h * frac
        half = w * (1.0 - frac) * 0.95
        ax.plot([cx, cx - half], [y, y - h * 0.07], color=color, lw=2.2)
        ax.plot([cx, cx + half], [y, y - h * 0.07], color=color, lw=2.2)
        ax.plot([cx - half, cx - half * 0.85], [y - h * 0.07, y - h * 0.02],
                color=color, lw=1.4)
        ax.plot([cx + half, cx + half * 0.85], [y - h * 0.07, y - h * 0.02],
                color=color, lw=1.4)
    ax.add_patch(Polygon([(cx, base + h), (cx - w * 0.12, base + h * 0.86),
                          (cx + w * 0.12, base + h * 0.86)],
                         closed=True, color=color, alpha=0.9, lw=0))


def poplar_silhouette(ax, cx, base, h, w, color=DGREEN, seed=5):
    """Lombardy poplar: tall narrow column, branches hugging the stem."""
    ax.plot([cx, cx], [base, base + h * 0.9], color=DBROWN, lw=3.5,
            solid_capstyle="round")
    ax.add_patch(Ellipse((cx, base + h * 0.55), w, h * 0.85,
                         color=color, alpha=0.9, lw=0))
    ax.add_patch(Ellipse((cx, base + h * 0.88), w * 0.45, h * 0.2,
                         color=color, alpha=0.9, lw=0))
    for frac in [0.3, 0.5, 0.7]:
        y = base + h * frac
        ax.plot([cx, cx - w * 0.42], [y, y + h * 0.10], color=LGREEN, lw=1.6)
        ax.plot([cx, cx + w * 0.42], [y, y + h * 0.10], color=LGREEN, lw=1.6)


def willow_silhouette(ax, cx, base, h, w, color="#6a9a4a", seed=6):
    """Weeping willow: short trunk, dome crown, pendent curtain of spray."""
    rng = np.random.default_rng(seed)
    ax.plot([cx, cx], [base, base + h * 0.35], color=DBROWN, lw=5,
            solid_capstyle="round")
    ax.add_patch(Ellipse((cx, base + h * 0.62), w, h * 0.45,
                         color=color, alpha=0.9, lw=0))
    for x in np.linspace(cx - w * 0.48, cx + w * 0.48, 14):
        drop = h * rng.uniform(0.35, 0.55)
        ax.plot([x, x + rng.uniform(-0.1, 0.1)],
                [base + h * 0.55, base + h * 0.55 - drop],
                color=color, lw=1.8)


# ---------------------------------------------------------------- fig 1
# Four species silhouettes: fir broad and irregular, larch pyramid,
# poplar narrow column, willow weeping dome.
fig, axes = plt.subplots(1, 4, figsize=(12, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
axes[0].set_title(ar("صنوبر اسكتلندي"), fontsize=12)
fir_silhouette(axes[0], 5, 1.0, 7.5, 3.6)
ground(axes[0])
axes[1].set_title(ar("لاركس"), fontsize=12)
larch_silhouette(axes[1], 5, 1.0, 7.5, 2.6)
ground(axes[1])
axes[2].set_title(ar("حور لومباردي"), fontsize=12)
poplar_silhouette(axes[2], 5, 1.0, 8.2, 2.0)
ground(axes[2])
axes[3].set_title(ar("صفصاف باك"), fontsize=12)
willow_silhouette(axes[3], 5, 1.0, 7.0, 3.8)
ground(axes[3])
fig.suptitle(ar("أربع صور ظلية تفرق بين الأنواع من بعيد"), fontsize=13)
save(fig, "needham-studies-of-trees_fig1_silhouettes.png")


# ---------------------------------------------------------------- fig 2
# Scotch fir trunk: warm cinnamon upper limbs against cold ashy lower
# trunk, cold green foliage; the book's central colour contrast.
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
ax = axes[0]
ax.set_title(ar("جذع الصنوبر دافئ أعلاه بارد أسفله"), fontsize=12)
ax.add_patch(Rectangle((3.6, 1.0), 2.8, 4.2, color=ASH, alpha=0.9, lw=0))
ax.add_patch(Rectangle((3.6, 5.2), 2.8, 3.6, color=CINNAMON, alpha=0.95, lw=0))
for y in [2.0, 3.0, 4.0]:
    ax.plot([3.8, 6.2], [y, y + 0.25], color="#6a5a4a", lw=1.6)
for y in [6.0, 7.0, 8.0]:
    ax.plot([3.8, 6.2], [y, y - 0.25], color="#7a3a18", lw=1.8)
ax.add_patch(Ellipse((5, 9.2), 7.5, 1.6, color=GREEN, alpha=0.9, lw=0))
ground(ax)
ax.text(5, 0.25, ar("رمادي بارد في الأسفل"), ha="center", fontsize=10)
ax = axes[1]
ax.set_title(ar("الأخضر البارد ضد القرفة الدافئة"), fontsize=12)
ax.add_patch(Rectangle((0.5, 1.0), 4.2, 8.0, color=GREEN, alpha=0.85, lw=0))
ax.add_patch(Rectangle((5.3, 1.0), 4.2, 8.0, color=CINNAMON, alpha=0.9, lw=0))
ax.text(2.6, 5.0, ar("أخضر بارد"), ha="center", fontsize=11, color="white")
ax.text(7.4, 5.0, ar("قرفة دافئة"), ha="center", fontsize=11, color="white")
ax.text(5.0, 0.25, ar("التباين هو جمال الشجرة"), ha="center", fontsize=10)
save(fig, "needham-studies-of-trees_fig2_fir_contrast.png")


# ---------------------------------------------------------------- fig 3
# Touch direction per species: fir strokes rise, larch strokes fall,
# poplar strokes run vertical, willow strokes hang in pendent curves.
fig, axes = plt.subplots(1, 4, figsize=(12, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
rng = np.random.default_rng(11)
ax = axes[0]
ax.set_title(ar("الصنوبر لمسة صاعدة"), fontsize=12)
for x in np.linspace(1.5, 8.5, 8):
    ax.annotate("", xy=(x + 0.7, 8.5), xytext=(x, 2.0),
                arrowprops=dict(arrowstyle="->", color=DGREEN, lw=2))
ax = axes[1]
ax.set_title(ar("اللاركس لمسة هابطة"), fontsize=12)
for x in np.linspace(1.5, 8.5, 8):
    ax.annotate("", xy=(x - 0.7, 2.0), xytext=(x, 8.5),
                arrowprops=dict(arrowstyle="->", color="#5a8a3c", lw=2))
ax = axes[2]
ax.set_title(ar("الحور خطوط عمودية"), fontsize=12)
for x in np.linspace(1.5, 8.5, 8):
    xs = x + 0.5 * np.sin(np.linspace(0, 6, 30))
    ys = np.linspace(2.0, 8.5, 30)
    ax.plot(xs, ys, color=DGREEN, lw=2)
ax = axes[3]
ax.set_title(ar("الصفصاف منحنيات متدلية"), fontsize=12)
for x in np.linspace(1.2, 8.8, 8):
    xs = np.linspace(x, x + 1.2, 30)
    ys = 8.5 - 6.5 * ((xs - x) / 1.2) ** 1.4
    ax.plot(xs, ys, color="#6a9a4a", lw=2)
    ax.annotate("", xy=(xs[-1], ys[-1]), xytext=(xs[-2], ys[-2]),
                arrowprops=dict(arrowstyle="->", color="#6a9a4a", lw=1.5))
fig.suptitle(ar("اتجاه اللمسة هو هوية كل نوع"), fontsize=13)
save(fig, "needham-studies-of-trees_fig3_touch_directions.png")


# ---------------------------------------------------------------- fig 4
# Elm vs lime: in the elm the branch anatomy shows through the foliage
# in horizontal zigzag touches; in the lime the mass is soft, blended,
# luminous, and the branches hide.
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
ax = axes[0]
ax.set_title(ar("الدردار الفروع ظاهرة بين الورق"), fontsize=12)
rng = np.random.default_rng(21)
for _ in range(26):
    x = rng.uniform(1.5, 8.5); y = rng.uniform(3.0, 9.0)
    ax.add_patch(Circle((x, y), rng.uniform(0.5, 0.9), color=GREEN,
                        alpha=0.55, lw=0))
ax.plot([5, 5], [1.0, 3.2], color=DBROWN, lw=5, solid_capstyle="round")
for (x0, y0, x1, y1, n) in [(5, 3.2, 2.2, 7.5, 6), (5, 3.6, 7.8, 7.0, 6),
                            (5, 4.2, 3.0, 8.8, 5), (5, 4.6, 7.2, 8.6, 5)]:
    xs = np.linspace(x0, x1, n)
    ys = np.linspace(y0, y1, n) + 0.22 * np.sin(np.linspace(0, 3.1, n))
    ax.plot(xs, ys, color=DBROWN, lw=1.6)
ground(ax)
ax.text(5, 0.25, ar("لمسة أفقية متعرجة"), ha="center", fontsize=10)
ax = axes[1]
ax.set_title(ar("الزيزفون كتلة ناعمة متحدة"), fontsize=12)
rng = np.random.default_rng(22)
for _ in range(30):
    x = rng.uniform(1.5, 8.5); y = rng.uniform(3.0, 9.0)
    ax.add_patch(Circle((x, y), rng.uniform(0.6, 1.1), color=LGREEN,
                        alpha=0.45, lw=0))
ax.add_patch(Ellipse((5, 6.0), 8.0, 6.0, color="#a8c078", alpha=0.35, lw=0))
ax.plot([5, 5], [1.0, 3.0], color=DBROWN, lw=4, solid_capstyle="round")
ground(ax)
ax.text(5, 0.25, ar("ظلال قليلة وضوء كثير"), ha="center", fontsize=10)
save(fig, "needham-studies-of-trees_fig4_elm_vs_lime.png")


# ---------------------------------------------------------------- fig 5
# Chestnut vs birch: chestnut bold angular tufts and a serrated leaf;
# birch silvery trunk with horizontal dark marks and minute drooping spray.
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
ax = axes[0]
ax.set_title(ar("الكستناء خصال جريئة زاويّة"), fontsize=12)
rng = np.random.default_rng(31)
for _ in range(9):
    x = rng.uniform(2.2, 7.8); y = rng.uniform(4.8, 8.4)
    ax.add_patch(Circle((x, y), 0.55, color=DGREEN, alpha=0.85, lw=0))
    for k in range(7):
        a = np.deg2rad(rng.uniform(0, 360))
        ax.plot([x + 0.5 * np.cos(a), x + 1.05 * np.cos(a)],
                [y + 0.5 * np.sin(a), y + 1.05 * np.sin(a)],
                color=DGREEN, lw=2.2)
ax.plot([5, 5], [1.0, 4.5], color=DBROWN, lw=5, solid_capstyle="round")
ground(ax)
leaf_cx, leaf_cy = 8.3, 2.0
serr = []
for t in np.linspace(0, 1, 9):
    serr.append((leaf_cx - 0.7 + 1.4 * t, leaf_cy + 0.55 * np.sin(t * 3.14)
                 + (0.12 if t % 0.25 < 0.12 else -0.05)))
for t in np.linspace(1, 0, 9):
    serr.append((leaf_cx - 0.7 + 1.4 * t, leaf_cy - 0.55 * np.sin(t * 3.14)
                 + (0.12 if t % 0.25 < 0.12 else -0.05)))
ax.add_patch(Polygon(serr, closed=True, color=GREEN, alpha=0.85, lw=0))
ax.plot([leaf_cx - 0.8, leaf_cx + 0.8], [leaf_cy, leaf_cy], color="#1e2e18",
        lw=1.2)
ax.text(5, 0.25, ar("ورقة كبيرة مسننة لامعة"), ha="center", fontsize=10)
ax = axes[1]
ax.set_title(ar("البتولا جذع فضي ورذاذ دقيق"), fontsize=12)
ax.add_patch(Rectangle((4.3, 1.0), 1.4, 7.6, color="#e8e4da", lw=0))
for y in np.linspace(2.0, 8.2, 9):
    ax.plot([4.4, 5.6], [y, y + 0.12], color="#3a2a1a", lw=2.0)
ax.add_patch(Rectangle((4.3, 1.0), 1.4, 1.2, color="#5a3a22", lw=0))
rng = np.random.default_rng(32)
ax.add_patch(Ellipse((5, 8.6), 7.2, 2.8, color=LGREEN, alpha=0.55, lw=0))
for x in np.linspace(1.6, 8.4, 16):
    drop = rng.uniform(0.8, 2.1)
    xs = np.linspace(x, x + 0.25, 20)
    ys = 8.2 - drop * ((xs - x) / 0.25) ** 1.3
    ax.plot(xs, ys, color=LGREEN, lw=1.3)
ground(ax)
ax.text(5, 0.25, ar("علامات أفقية داكنة على بياض"), ha="center", fontsize=10)
save(fig, "needham-studies-of-trees_fig5_chestnut_vs_birch.png")


# ---------------------------------------------------------------- fig 6
# Wash order for the fir plate: faint underwash, sky and distance,
# light foliage, then shadow and final dark touches.
fig, axes = plt.subplots(1, 4, figsize=(12, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
stages = [ar("الأولى"), ar("الثانية"), ar("الثالثة"), ar("الرابعة")]
labels = [ar("غسلة أولى باهتة"), ar("سماء وبعيد"), ar("ورق مضيء"),
          ar("ظل ولمسات أخيرة")]
for i, ax in enumerate(axes):
    ax.set_title(stages[i], fontsize=12)
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, color="#fdf6e3",
                           alpha=0.9, lw=0))
    if i >= 1:
        ax.add_patch(Rectangle((0.3, 6.5), 9.4, 3.2, color=SKY, alpha=0.8,
                               lw=0))
        ax.add_patch(Polygon([(0.3, 6.5), (9.7, 6.5), (9.7, 5.2),
                              (0.3, 5.8)], closed=True, color="#9ab08a",
                             alpha=0.8, lw=0))
    if i >= 2:
        fir_silhouette(ax, 5, 1.2, 5.6, 3.0, color=LGREEN, seed=3)
    if i >= 3:
        fir_silhouette(ax, 5, 1.2, 5.6, 3.0, color=DGREEN, seed=3)
        ax.plot([5, 5], [1.2, 4.0], color="#1e2e18", lw=6,
                solid_capstyle="round")
        ax.plot([3.6, 6.4], [1.2, 1.2], color="#6a5a3a", lw=2.5)
        for x0 in [4.4, 4.8, 5.2, 5.6]:
            ax.plot([x0, x0 + (0.25 if x0 < 5 else -0.25)],
                    [1.2, 1.75], color=DBROWN, lw=1.8)
    ax.plot([0.3, 9.7], [1.05, 1.05], color="#8a7a5a", lw=2.0)
    ax.text(5, 0.35, labels[i], ha="center", fontsize=10)
fig.suptitle(ar("ترتيب الغسلات في لوحة الصنوبر"), fontsize=13)
save(fig, "needham-studies-of-trees_fig6_wash_order.png")


print("figures:", len(FIGS))
for p in FIGS:
    print(" ", os.path.basename(p), os.path.getsize(p), "bytes")
