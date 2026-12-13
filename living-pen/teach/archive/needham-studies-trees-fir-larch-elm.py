#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on J. Needham,
Studies of Trees, First Series: Foliage Contrasts, Oak, Ash,
Beech (with Fir and Larch lessons inside), London: Blackie & Son.

Original code: draws six tree-construction figures from the book's
rules, using only matplotlib + numpy + arabic_reshaper + python-bidi.
No image from the book is copied; every figure is a code reconstruction
of a procedure the book teaches.
Run:  python3 needham-studies-trees-fir-larch-elm.py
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
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append((name, os.path.getsize(path)))
    print(name, os.path.getsize(path))


def title(fig, text):
    fig.suptitle(ar(text), fontsize=15, fontweight="bold", y=0.98)


def label(ax, x, y, text, size=11, color="#222222"):
    ax.text(x, y, ar(text), ha="center", va="center",
            fontsize=size, color=color)


def zigzag(ax, x0, y0, n, step, amp, color, lw=1.6, direction=1):
    """A zigzag touch: alternating short strokes, like the book's drills."""
    xs, ys = [x0], [y0]
    for i in range(n):
        xs.append(x0 + (i + 1) * step)
        ys.append(y0 + direction * amp * (1 if i % 2 == 0 else -1))
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round")


def fan(ax, cx, cy, r, n, color, lw=1.4):
    """Fan-shaped feather touch: curved strokes spreading from one point."""
    for i in range(n):
        ang = np.linspace(-70, 70, n)[i]
        t = np.linspace(0, 1, 12)
        x = cx + t * r * np.sin(np.radians(ang)) * 0.9
        y = cy + t * r * np.cos(np.radians(ang)) * 0.9
        ax.plot(x, y, color=color, lw=lw, solid_capstyle="round")


def oval_mass(ax, cx, cy, rx, ry, color, alpha=0.55):
    ax.add_patch(Ellipse((cx, cy), rx, ry, facecolor=color,
                         edgecolor="#3d5a2e", lw=1.2, alpha=alpha))


# ---------------------------------------------------------------- fig 1
# Six touches, one per tree: the touch IS the species.
fig, axes = plt.subplots(2, 3, figsize=(11, 7))
fig.subplots_adjust(hspace=0.55, wspace=0.3)
title(fig, "لمسة كل شجرة هويتها")
specs = [
    ("البلوط", "لمسة متعرجة خشنة", "oak"),
    ("الرماد", "لمسة ريشية مروحية", "ash"),
    ("الدردار", "كتل بيضاوية مستديرة", "elm"),
    ("الزان", "لمسات أفقية قصيرة", "beech"),
    ("الصنوبر", "خطوط قصيرة شبه عمودية", "fir"),
    ("اللاركس", "لمسات هابطة ملتوية", "larch"),
]
for ax, (name, desc, kind) in zip(axes.flat, specs):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    rng = np.random.default_rng(7)
    if kind == "oak":
        for j in range(3):
            zigzag(ax, 1, 7 - j * 2, 6, 1.2, 0.9, "#5a4632", lw=2.2)
    elif kind == "ash":
        fan(ax, 5, 1.5, 7, 9, "#6d7f3a", lw=1.6)
        fan(ax, 5, 1.5, 5, 7, "#8a9a4b", lw=1.3)
    elif kind == "elm":
        for (cx, cy, rx, ry) in [(4, 7, 5, 3), (6, 5, 5.5, 3.2), (4.5, 3, 4.5, 2.6)]:
            oval_mass(ax, cx, cy, rx, ry, "#7d9b57")
    elif kind == "beech":
        for j in range(5):
            y = 8 - j * 1.4
            ax.plot([1.5, 8.5], [y, y - 0.35], color="#6b8e4e", lw=2.0,
                    solid_capstyle="round")
            zigzag(ax, 1.5, y - 0.5, 5, 1.4, 0.35, "#55703c", lw=1.2)
    elif kind == "fir":
        for j in range(6):
            x = 1.5 + j * 1.4
            zigzag(ax, x, 1.5, 5, 0.0, 0.0, "#2f4d2a", lw=1.0)
            ys = np.linspace(1.5, 8.5, 8)
            xs = x + 0.5 * np.sin(np.linspace(0, 3, 8)) * (1 if j % 2 else -1)
            ax.plot(xs, ys, color="#2f4d2a", lw=2.0, solid_capstyle="round")
    else:
        for j in range(5):
            x = 1.5 + j * 1.7
            t = np.linspace(0, 1, 10)
            ax.plot(x + 0.8 * np.sin(t * 2.5), 8.5 - t * 7,
                    color="#4a6b35", lw=2.0, solid_capstyle="round")
    label(ax, 5, 0.2, name, size=13)
    label(ax, 5, 9.7, desc, size=10, color="#555555")
save(fig, "needham-fig1-touches.png")

# ---------------------------------------------------------------- fig 2
# Fir vs Larch: same green family, opposite touch direction.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 6))
fig.subplots_adjust(wspace=0.25)
title(fig, "الصنوبر ضد اللاركس لمسة صاعدة ولمسة هابطة")
for ax in (ax1, ax2):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
# Fir: trunk + branches, spiny needles turning rapidly upward.
ax1.plot([5, 5], [0, 11], color="#6b4a2f", lw=5, solid_capstyle="round")
for j, y in enumerate([9.5, 7.5, 5.5, 3.5]):
    w = 3.6 - j * 0.5
    ax1.plot([5, 5 - w], [y, y - 1.2], color="#6b4a2f", lw=2.5)
    ax1.plot([5, 5 + w], [y, y - 1.2], color="#6b4a2f", lw=2.5)
    for k in range(7):
        x = 5 - w + k * (2 * w / 6)
        ax1.plot([x, x + 0.25], [y - 1.0, y - 0.1], color="#2f4d2a", lw=1.8)
        ax1.plot([x, x - 0.25], [y - 1.0, y - 0.1], color="#3d6136", lw=1.4)
label(ax1, 5, 11.6, "الصنوبر", size=13)
label(ax1, 5, -0.7, "إبر شوكية تنعطف سريعا إلى أعلى", size=10, color="#555555")
# Larch: pyramid, boughs curl up at the ends, touches fall downward.
ax2.plot([5, 5], [0, 11], color="#7a5a38", lw=4, solid_capstyle="round")
for j, y in enumerate([10, 8, 6, 4, 2]):
    w = 1.2 + j * 0.55
    t = np.linspace(0, 1, 12)
    ax2.plot(5 - t * w, y - t * 0.9 + 0.5 * t ** 2, color="#7a5a38", lw=2.2)
    ax2.plot(5 + t * w, y - t * 0.9 + 0.5 * t ** 2, color="#7a5a38", lw=2.2)
    for k in range(6):
        xx = 5 - w + k * (2 * w / 5)
        ax2.plot([xx, xx - 0.2], [y - 0.6, y - 1.6], color="#4a6b35", lw=1.8)
label(ax2, 5, 11.6, "اللاركس", size=13)
label(ax2, 5, -0.7, "أغصان تتدلى ثم تلتف إلى أعلى", size=10, color="#555555")
save(fig, "needham-fig2-fir-larch.png")

# ---------------------------------------------------------------- fig 3
# Trunk roundness: deepest shade in the middle of the shade side,
# light edge kept at the outline; branch angles by height.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 6))
fig.subplots_adjust(wspace=0.3)
title(fig, "استدارة الجذع واتجاه الفروع")
ax1.set_xlim(0, 10)
ax1.set_ylim(-1.2, 12)
ax1.set_aspect("equal")
ax1.axis("off")
# Trunk as a vertical band: light left, shade deepest mid-right, pale rim.
for i, x in enumerate(np.linspace(3, 7, 60)):
    frac = (x - 3) / 4
    dark = np.exp(-((frac - 0.62) ** 2) / 0.06)
    light = (0.78, 0.68, 0.52)
    deep = (0.22, 0.16, 0.11)
    color = tuple(light[c] + (deep[c] - light[c]) * dark for c in range(3))
    ax1.plot([x, x], [1, 11], color=color,
             lw=2.2, solid_capstyle="butt")
label(ax1, 5, 11.6, "الجذع", size=13)
label(ax1, 5, -0.7, "أعمق الظل وسط الجانب المظلل", size=10, color="#555555")
label(ax1, 1.2, 6, "ضوء", size=11)
label(ax1, 8.8, 6, "حافة فاتحة", size=11)
ax2.set_xlim(0, 10)
ax2.set_ylim(-1.2, 12)
ax2.set_aspect("equal")
ax2.axis("off")
ax2.plot([5, 5], [0.5, 11], color="#6b4a2f", lw=5, solid_capstyle="round")
ax2.plot([5, 1.5], [2.5, 0.8], color="#6b4a2f", lw=2.5)
ax2.plot([5, 8.5], [2.5, 0.8], color="#6b4a2f", lw=2.5)
ax2.plot([5, 1.2], [6, 6], color="#6b4a2f", lw=2.5)
ax2.plot([5, 8.8], [6, 6], color="#6b4a2f", lw=2.5)
ax2.plot([5, 2.2], [9, 10.8], color="#6b4a2f", lw=2.5)
ax2.plot([5, 7.8], [9, 10.8], color="#6b4a2f", lw=2.5)
label(ax2, 5, 11.6, "الفروع", size=13)
label(ax2, 5, -0.7, "سفلية متدلية وسطى أفقية علوية صاعدة", size=10, color="#555555")
save(fig, "needham-fig3-trunk-branches.png")

# ---------------------------------------------------------------- fig 4
# Oak vs Ash foliage: angular star clusters vs feathery pinnate sprays.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 6))
fig.subplots_adjust(wspace=0.25)
title(fig, "البلوط ضد الرماد خشونة زاويّة وريش ناعم")
for ax in (ax1, ax2):
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.2, 12)
    ax.set_aspect("equal")
    ax.axis("off")
rng = np.random.default_rng(3)
for _ in range(9):
    cx, cy = rng.uniform(2, 8), rng.uniform(3, 10)
    pts = []
    for k in range(5):
        ang = k * 2 * np.pi / 5 + rng.uniform(0, 0.6)
        r = rng.uniform(1.0, 1.7)
        pts.append((cx + r * np.cos(ang), cy + r * np.sin(ang)))
    ax1.add_patch(Polygon(pts, closed=True, facecolor="#5d7a35",
                          edgecolor="#3d5222", lw=1.2, alpha=0.8))
ax1.plot([5, 5], [0, 3], color="#6b4a2f", lw=5, solid_capstyle="round")
label(ax1, 5, 11.6, "البلوط", size=13)
label(ax1, 5, -0.7, "كتل زاويّة وعناقيد نجمية", size=10, color="#555555")
for j in range(5):
    x = 2 + j * 1.5
    fan(ax2, x, 2.5, 8, 9, "#7d9b57", lw=1.5)
    ax2.plot([x, x], [2.5, 1.0], color="#6b4a2f", lw=1.6)
ax2.plot([5, 5], [0, 2.5], color="#6b4a2f", lw=5, solid_capstyle="round")
label(ax2, 5, 11.6, "الرماد", size=13)
label(ax2, 5, -0.7, "وريقات ريشية متدلية خفيفة", size=10, color="#555555")
save(fig, "needham-fig4-oak-ash.png")

# ---------------------------------------------------------------- fig 5
# Elm vs Beech: rounded oval masses vs horizontal layered touches.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 6))
fig.subplots_adjust(wspace=0.25)
title(fig, "الدردار ضد الزان كتل مستديرة وطبقات أفقية")
for ax in (ax1, ax2):
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.2, 12)
    ax.set_aspect("equal")
    ax.axis("off")
for (cx, cy, rx, ry) in [(5, 9, 6.5, 3.4), (4, 6.5, 6, 3.2), (6, 4.2, 5.5, 3.0)]:
    oval_mass(ax1, cx, cy, rx, ry, "#7d9b57")
ax1.plot([5, 5], [0, 3], color="#6b4a2f", lw=5, solid_capstyle="round")
label(ax1, 5, 11.6, "الدردار", size=13)
label(ax1, 5, -0.7, "كتل بيضاوية تغلب عليها الاستدارة", size=10, color="#555555")
for j, y in enumerate(np.linspace(10, 3, 8)):
    w = 3.4 - abs(j - 3.5) * 0.35
    ax2.plot([5 - w, 5 + w], [y, y - 0.3], color="#6b8e4e", lw=2.4,
             solid_capstyle="round")
    ax2.plot([5 - w + 0.4, 5 + w - 0.4], [y - 0.6, y - 0.9],
             color="#55703c", lw=1.4, solid_capstyle="round")
ax2.plot([5, 5], [0, 2.5], color="#8a8a8a", lw=6, solid_capstyle="round")
ax2.plot([5, 5], [0, 2.5], color="#9aa08e", lw=3, solid_capstyle="round")
label(ax2, 5, 11.6, "الزان", size=13)
label(ax2, 5, -0.7, "لمسات أفقية وجذع أملس فضي", size=10, color="#555555")
save(fig, "needham-fig5-elm-beech.png")

# ---------------------------------------------------------------- fig 6
# Wash order: six panels, light to dark, as the book orders the work.
fig, axes = plt.subplots(2, 3, figsize=(11, 7))
fig.subplots_adjust(hspace=0.6, wspace=0.3)
title(fig, "ترتيب الغسلات من الفاتح إلى الداكن")
steps = [
    ("غسلة المغرة", "#e8d9a0", "ورقة كاملة باهتة"),
    ("السماء والبعيد", "#b9c8d8", "غسلات متكررة خفيفة"),
    ("الأغصان المضيئة", "#a9bf6a", "أخضر دافئ فاتح"),
    ("الظلال الباردة", "#6d8a52", "أخضر مزرق أعمق"),
    ("الجذع واللحاء", "#8a6a45", "بني فان دايك"),
    ("اللمسات الأخيرة", "#2f4d2a", "أدكن اللمسات قليلة"),
]
for ax, (name, color, desc) in zip(axes.flat, steps):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((1, 2), 8, 6.5, facecolor=color,
                           edgecolor="#444444", lw=1.2))
    ax.plot([5, 5], [2, 6], color="#5a4632", lw=3, solid_capstyle="round")
    ax.add_patch(Circle((5, 6.8), 1.7, facecolor=color,
                        edgecolor="#444444", lw=1.0, alpha=0.9))
    label(ax, 5, 9.2, name, size=12)
    label(ax, 5, 0.8, desc, size=10, color="#555555")
save(fig, "needham-fig6-wash-order.png")

print("done", len(FIGS), "figures")
for name, size in FIGS:
    print(name, size)
