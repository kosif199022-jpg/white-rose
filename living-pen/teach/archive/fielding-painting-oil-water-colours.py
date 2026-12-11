#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T. H. Fielding (1839) - On Painting in Oil and Water Colours, for
Landscape and Portraits: 6 demo figures.

Rules embodied: pencilling bold vs smooth and suited to the subject
(R1-R3); oil landscape method, dead colouring, drying between paintings,
solid painting over glazing (R4-R9); sky gradation order (R10); warm
grounds vs cold grey grounds (R11-R12); portrait first painting, the
nine flesh tints, warm first and cool last (R13-R18); backgrounds,
chiaroscuro masses and repose, expression (R19-R23); varnishes,
vehicles and oils, drying oil, tests (R24-R28); encaustic and grounds
(R29-R31); watercolour practice, the double sky process, softening
wash, taking out lights (R32-R35); colours, permanence and mixed
tints (R36-R38); picture cleaning and brushes (R39-R40).

Runs with matplotlib + arabic_reshaper + python-bidi only; writes 6 PNGs
into figures/ next to this file. Exits 0 on success.
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, Ellipse
from matplotlib.font_manager import FontProperties

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

import glob
_cands = sorted(glob.glob("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"))
FONT = FontProperties(fname=_cands[0]) if _cands else FontProperties()


def ar(text):
    """Shape + reorder Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=11, color="#2b2118", ha="center", va="center",
      weight="normal"):
    ax.text(x, y, ar(text), fontproperties=FONT, fontsize=size, color=color,
            ha=ha, va=va, weight=weight)


INK = "#2b2118"
SKY = "#bcd3e2"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path))


def landscape(ax, stage):
    """One simple landscape drawn at three levels of finish."""
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 4.2), 10, 2.8, color="#cfe0ea"))
    ax.add_patch(Polygon([(0, 4.2), (4, 5.6), (10, 4.2)], color="#8fa98f"))
    ax.add_patch(Rectangle((0, 0), 10, 4.2, color="#7d9b5e"))
    ax.add_patch(Rectangle((6.6, 2.2), 1.8, 1.6, color="#a9805a"))
    ax.add_patch(Polygon([(6.4, 3.8), (7.5, 4.7), (8.6, 3.8)], color="#7a4a34"))
    ax.add_patch(Rectangle((2.2, 2.6), 0.35, 2.4, color="#5d4126"))
    ax.add_patch(Circle((2.4, 5.4), 1.15, color="#4a6b3f"))
    if stage >= 2:
        ax.add_patch(Circle((8.2, 6.0), 0.55, color="#f2e3b3"))
        ax.add_patch(Rectangle((0, 0), 10, 1.4, color="#5d7d43"))
        ax.add_patch(Rectangle((7.0, 2.6), 0.5, 0.8, color="#3d2c1c"))
    if stage >= 3:
        ax.add_patch(Circle((2.4, 5.4), 0.5, color="#7fae62"))
        ax.add_patch(Rectangle((6.6, 2.2), 1.8, 0.25, color="#e8d9b0"))
        ax.add_patch(Polygon([(0, 1.4), (10, 1.4), (10, 0), (0, 0)],
                             color="#47632f"))
        for gx in (1.0, 1.6, 2.2, 8.6, 9.2):
            ax.plot([gx, gx], [0.5, 0.9], color="#2f4a22", lw=2)
        ax.add_patch(Circle((8.2, 6.0), 0.28, color="#f7ecd0"))


# ---- Fig 1: the three paintings -------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
titles = ["التلوين الميت", "التلوين الثاني", "اللمسات الأخيرة"]
for ax, stage, title in zip(axes, (1, 2, 3), titles):
    landscape(ax, stage)
    T(ax, 5, 6.6, title, size=13, weight="bold")
fig.suptitle(ar("مراحل اللوحة الزيتية الثلاث"), fontproperties=FONT,
             fontsize=15, color=INK)
save(fig, "fielding_oil_water_fig1_three_paintings.png")

# ---- Fig 2: sky gradation order -------------------------------------------
order = ["أزرق", "بنفسجي فاتح", "أبيض", "أصفر", "برتقالي", "وردي", "بنفسجي وردي"]
colors = ["#3f6fb5", "#9a8fc0", "#f4f2ea", "#f2d06b", "#e08a3c", "#d97b8f", "#8f5a7d"]
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis("off")
for i, (name, col) in enumerate(zip(order, colors)):
    y = 7 - i
    ax.add_patch(Rectangle((1.5, y - 0.45), 5.0, 0.9, color=col,
                           ec="#5a4a3a", lw=0.6))
    T(ax, 8.2, y, name, size=13, ha="center")
T(ax, 4, 7.7, "تدرج السماء من الأعلى إلى الأفق", size=14, weight="bold")
ax.annotate("", xy=(0.7, 0.6), xytext=(0.7, 6.9),
            arrowprops=dict(arrowstyle="->", color=INK, lw=1.6))
T(ax, 0.7, 7.35, "الأعلى", size=11)
T(ax, 0.7, 0.25, "الأفق", size=11)
save(fig, "fielding_oil_water_fig2_sky_gradation.png")

# ---- Fig 3: chiaroscuro masses --------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 7.6)
ax.axis("off")
ax.add_patch(Rectangle((0.5, 1.0), 2.25, 5.0, color="#f2ead8", ec=INK, lw=1))
ax.add_patch(Rectangle((2.75, 1.0), 4.5, 5.0, color="#b9a98c", ec=INK, lw=1))
ax.add_patch(Rectangle((7.25, 1.0), 2.25, 5.0, color="#3a3128", ec=INK, lw=1))
T(ax, 1.6, 5.5, "النور", size=12, color=INK)
T(ax, 5.0, 5.5, "اللون الوسط", size=12, color=INK)
T(ax, 8.4, 5.5, "الظل", size=12, color="#f2ead8")
T(ax, 1.6, 0.55, "ربع", size=12)
T(ax, 5.0, 0.55, "نصف", size=12)
T(ax, 8.4, 0.55, "ربع", size=12)
T(ax, 5.0, 6.9, "قسمة النور والظل", size=13, weight="bold")
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.8), 9.0, 5.4, color="#8a7a66", ec=INK, lw=1))
ax.add_patch(Circle((5.0, 3.8), 1.7, color="#f7efdc", ec=INK, lw=1))
ax.add_patch(Circle((2.2, 2.6), 0.8, color="#efe3c2", ec=INK, lw=1))
ax.add_patch(Circle((7.8, 2.6), 0.8, color="#efe3c2", ec=INK, lw=1))
ax.add_patch(Circle((2.2, 5.2), 0.35, color="#e8d9ae", ec=INK, lw=0.8))
ax.add_patch(Circle((7.8, 5.2), 0.35, color="#e8d9ae", ec=INK, lw=0.8))
T(ax, 5.0, 3.8, "النور الرئيس", size=12)
T(ax, 2.2, 1.5, "نور ثانوي", size=11)
T(ax, 7.8, 1.5, "نور ثانوي", size=11)
T(ax, 5.0, 6.9, "وحدة النور والراحة", size=13, weight="bold")
save(fig, "fielding_oil_water_fig3_chiaroscuro.png")

# ---- Fig 4: grounds ---------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
grounds = [("أرض بيضاء", "#f6f2e8", "#7d9b5e", "#c96a3b", "دافئ نقي"),
           ("أرض بلون الجلد", "#d9b380", "#6f8f4e", "#a8542e", "دافئ شفاف"),
           ("أرض رمادية باردة", "#9aa0a3", "#5d6b66", "#7a5a52", "بارد ميت")]
for ax, (title, gcol, gree, warm, note) in zip(axes, grounds):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 10, 7, color=gcol))
    ax.add_patch(Rectangle((0, 4.4), 10, 2.6, color="#bcd3e2", alpha=0.75))
    ax.add_patch(Polygon([(0, 4.4), (5, 5.6), (10, 4.4)], color=gree))
    ax.add_patch(Rectangle((0, 0), 10, 4.4, color=gree, alpha=0.85))
    ax.add_patch(Circle((5, 2.2), 1.3, color=warm))
    ax.add_patch(Rectangle((4.4, 0.6), 1.2, 1.0, color="#3d2c1c"))
    T(ax, 5, 6.5, title, size=13, weight="bold")
    T(ax, 5, 0.35, note, size=12)
fig.suptitle(ar("لون الأرض يصنع حرارة اللوحة أو برودتها"),
             fontproperties=FONT, fontsize=15, color=INK)
save(fig, "fielding_oil_water_fig4_grounds.png")

# ---- Fig 5: the nine portrait tints ---------------------------------------
tints = [("أحمر فاتح مع أبيض", "#e8b09a"),
         ("قرمزي مع أبيض", "#e07a6a"),
         ("قرمزي وردي مع أبيض", "#e89aa0"),
         ("ظل أحمر عميق", "#8f3a30"),
         ("ظل عام", "#6b4a3f"),
         ("وردي رقيق", "#f0c4c0"),
         ("أصفر نابولي", "#e8cf8f"),
         ("رمادي بارد", "#a8a8a0"),
         ("أزرق مع أبيض", "#9ab0c8")]
fig, axes = plt.subplots(3, 3, figsize=(9, 7))
for ax, (name, col) in zip(axes.flat, tints):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.add_patch(Rectangle((1, 1.2), 8, 4.6, color=col, ec=INK, lw=1))
    T(ax, 5, 0.6, name, size=12)
fig.suptitle(ar("الأصباغ التسع للبورتريه"), fontproperties=FONT,
             fontsize=15, color=INK)
save(fig, "fielding_oil_water_fig5_portrait_tints.png")

# ---- Fig 6: watercolour sky, double process -------------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
grad = np.linspace(0, 1, 100).reshape(-1, 1)
ax.imshow(grad, extent=(1, 9, 1, 6), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "sky1", ["#f2d06b", "#f4f2ea", "#3f6fb5"]))
ax.annotate("", xy=(9.4, 5.6), xytext=(9.4, 1.4),
            arrowprops=dict(arrowstyle="->", color=INK, lw=1.6))
T(ax, 5, 6.5, "من الأفق إلى الأعلى", size=12, weight="bold")
T(ax, 5, 0.5, "ماء نظيف أولا", size=11)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
ax.imshow(grad, extent=(1, 9, 1, 6), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "sky2", ["#3f6fb5", "#f4f2ea", "#f2d06b"]))
ax.annotate("", xy=(9.4, 1.4), xytext=(9.4, 5.6),
            arrowprops=dict(arrowstyle="->", color=INK, lw=1.6))
T(ax, 5, 6.5, "من الأعلى إلى الأفق", size=12, weight="bold")
T(ax, 5, 0.5, "ماء نظيف أولا", size=11)
ax = axes[2]
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
ax.imshow(grad, extent=(1, 9, 1, 6), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "sky3", ["#e8a03c", "#f4f2ea", "#5a7fb5"]))
ax.add_patch(Rectangle((1, 1), 8, 5, fill=False, ec=INK, lw=1.5))
T(ax, 5, 6.5, "التليين بالفرشاة العريضة", size=12, weight="bold")
T(ax, 5, 0.5, "بلل الورقة كلها بالتساوي", size=11)
fig.suptitle(ar("سماء الألوان المائية بعملية مزدوجة"),
             fontproperties=FONT, fontsize=15, color=INK)
save(fig, "fielding_oil_water_fig6_watercolour_sky.png")

print("OK")
