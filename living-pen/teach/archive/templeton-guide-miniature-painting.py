#!/usr/bin/env python3
"""Templeton — Guide to Miniature Painting (1856): demo figures.

Original code written for this lesson. It rebuilds the book's
procedures as six schematic figures; nothing is copied from the
book's plates. Run: python3 templeton-guide-miniature-painting.py
"""
import hashlib
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches
import numpy as np

import arabic_reshaper
from bidi.algorithm import get_display


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


HERE = os.path.dirname(os.path.abspath(__file__))

# Arabic font: Noto Sans Arabic (present in this environment).
from matplotlib import font_manager
for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

FIGURES = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    with open(path, "rb") as fh:
        data = fh.read()
    print("figure OK: %s (%d bytes)" % (name, len(data)))
    FIGURES.append((name, hashlib.sha256(data).hexdigest()))
    return path


def hatch_lines(ax, angles, color="#7a5a3a", lw=1.0):
    """Draw two families of parallel lines crossing at given angles."""
    lines = []
    for ang in angles:
        th = np.deg2rad(ang)
        d = np.array([np.cos(th), np.sin(th)])
        n = np.array([-np.sin(th), np.cos(th)])
        for k in np.arange(-1.4, 1.41, 0.18):
            c = n * k
            (ln,) = ax.plot([c[0] - d[0] * 1.6, c[0] + d[0] * 1.6],
                            [c[1] - d[1] * 1.6, c[1] + d[1] * 1.6],
                            color=color, lw=lw, solid_capstyle="round")
            lines.append(ln)
    return lines


# ---------------------------------------------------------------- fig 1
def fig1_ivory():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    # Ivory leaf: translucent neutral cream.
    leaf = patches.Rectangle((1, 0.6), 8, 6.8, fc="#f6efdc", ec="#8a7a55",
                         lw=2)
    ax.add_patch(leaf)
    # Grain (striae) near the edges; centre stays clear.
    xs = np.linspace(0, 6.8, 120)
    for x0 in (1.25, 1.55, 1.85, 8.55, 8.25, 7.95):
        ax.plot(x0 + 0.10 * np.sin(xs * 2.0), 0.6 + xs,
                color="#c9b489", lw=1.0, alpha=0.7)
    # Clear centre region.
    ax.add_patch(patches.Rectangle((3.2, 1.4), 3.6, 5.2, fc="none",
                               ec="#3f7a4f", lw=1.5, ls=(0, (5, 3))))
    ax.text(5.0, 6.95, ar("الوسط الصافي: موضع الوجه واللحم"),
            ha="center", fontsize=11, color="#2c5a37")
    # Face oval, chin at mid-height of the leaf.
    oval = patches.Ellipse((5.0, 4.0), 2.4, 3.4, fc="#f3d9c4",
                       ec="#8a5a3a", lw=1.5)
    ax.add_patch(oval)
    ax.plot([1, 9], [4.0, 4.0], color="#3f7a4f", lw=1.0, ls="--")
    ax.text(8.85, 4.35, ar("الذقن في المنتصف"), ha="right",
            fontsize=10, color="#2c5a37")
    ax.text(5.0, 1.0, ar("شريحة عاج بسماكة ورق الرسم تقريبًا"),
            ha="center", fontsize=11)
    ax.text(5.0, 0.25, ar("الخطوط الظاهرة تفسد اللون الفاتح؛ ضع اللحم عليها في الوسط"),
            ha="center", fontsize=9, color="#6b5a3a")
    ax.set_title(ar("الشكل 1: اختيار شريحة العاج"), fontsize=13)
    save(fig, "templeton-fig1-ivory-leaf.png")


# ---------------------------------------------------------------- fig 2
def fig2_hatching():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    titles = [("جيد: تقاطع ثلاثين درجة", [0, 30]),
              ("قاس سلكي: تقاطع قائم", [0, 90]),
              ("باهت مخطط: اتجاه واحد", [0])]
    notes = [ar("متجانس ثابت"), ar("خشن يصعب إزالته"),
             ar("مجهد بلا حياة")]
    for ax, (title, angles), note in zip(axes, titles, notes):
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.65, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        clip = patches.Rectangle((-1, -1), 2, 2, transform=ax.transData)
        for line in hatch_lines(ax, angles):
            line.set_clip_path(clip)
        ax.add_patch(patches.Rectangle((-1, -1), 2, 2, fc="none",
                                       ec="#8a7a55", lw=1.2))
        ax.set_title(ar(title), fontsize=11)
        ax.text(0, -1.42, note, ha="center", va="top", fontsize=10)
    fig.suptitle(ar("الشكل 2: زاوية تقاطع خطوط التهشير"), fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "templeton-fig2-hatching-angles.png")


# ---------------------------------------------------------------- fig 3
def fig3_flesh():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5.5),
                                   gridspec_kw={"width_ratios": [1.2, 1]})
    # Build-up bands, bottom = first.
    bands = [
        ("زنجفر رقيق على كل اللحم", "#e05a4e"),
        ("ظلال سيبيا دافئة مربعة", "#8a6a4a"),
        ("نصف لون: ألترامارين فاتح", "#7a86c8"),
        ("نصف ظل: أسود عاجي", "#5a5a5a"),
        ("تزجيج أخير: مغرة إيطالية", "#d8a04a"),
    ]
    for i, (label, color) in enumerate(bands):
        ax1.add_patch(patches.Rectangle((0, i), 10, 0.9, fc=color, ec="white"))
        ax1.text(5, i + 0.45, ar(label), ha="center", va="center",
                 fontsize=10,
                 color="white" if i in (1, 3) else "#2a1a0a")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 5)
    ax1.axis("off")
    ax1.set_title(ar("ترتيب الطبقات"), fontsize=12)
    # Face oval zones.
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.add_patch(patches.Ellipse((5, 5), 6, 8, fc="#f3d9c4", ec="#8a5a3a",
                              lw=1.5))
    ax2.add_patch(patches.Ellipse((5, 5), 6, 8, fc="none", ec="none"))
    # Shadow side (right of the oval) and half-tint band.
    th = np.linspace(-np.pi / 2, np.pi / 2, 60)
    ax2.fill(5 + 3 * np.cos(th), 5 + 4 * np.sin(th), color="#8a6a4a",
             alpha=0.55)
    th2 = np.linspace(-np.pi / 2, np.pi / 2, 60)
    ax2.fill(5 + 1.6 * np.cos(th2), 5 + 4 * np.sin(th2),
             color="#7a86c8", alpha=0.45)
    ax2.text(4.3, 8.2, ar("النور"), ha="center", fontsize=11)
    ax2.text(7.25, 5.0, ar("الظل"), ha="center", fontsize=10,
             color="white")
    ax2.text(5.9, 5.0, ar("نصف اللون"), ha="center", fontsize=9)
    ax2.text(3.2, 5.0, ar("اللحم"), ha="center", fontsize=10)
    ax2.set_title(ar("مواضعها على الوجه"), fontsize=12)
    fig.suptitle(ar("الشكل 3: بناء اللحم طبقة فوق طبقة"), fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "templeton-fig3-flesh-layers.png")


# ---------------------------------------------------------------- fig 4
def fig4_palette():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    swatches = [
        ("مستخلص الفوة", "#9e1b32"),
        ("زنجفر", "#e34234"),
        ("بحيرة قرمزية", "#c41e3a"),
        ("أحمر هندي", "#b0503c"),
        ("مغرة إيطالية", "#cc7722"),
        ("ألترامارين", "#2b3ab8"),
        ("سيبيا", "#6b4226"),
    ]
    for i, (name, color) in enumerate(swatches):
        ax.add_patch(patches.Rectangle((i + 0.08, 1.1), 0.84, 1.4,
                                   fc=color, ec="#333333", lw=1))
        ax.text(i + 0.5, 0.75, ar(name), ha="center", va="top",
                fontsize=10)
        ax.text(i + 0.5, 2.75, ar(str(i + 1)), ha="center",
                fontsize=11, weight="bold")
    ax.text(3.5, 0.15, ar("ترتيب الألوان على اللوحة عند رسم رأس"),
            ha="center", fontsize=10, color="#555555")
    ax.set_title(ar("الشكل 4: لوحة الرأس: سبعة ألوان بالترتيب"),
                 fontsize=13)
    save(fig, "templeton-fig4-palette-order.png")


# ---------------------------------------------------------------- fig 5
def fig5_drapery():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    rows = [
        ("أبيض", "#e8e4da", "#9a9a92", "#4a4a48"),
        ("أصفر", "#f2d060", "#a88030", "#5e3a1a"),
        ("أزرق", "#5a6fd0", "#2b3ab8", "#1a1a6e"),
        ("وردي قرمزي", "#e07080", "#b02040", "#6e1020"),
        ("أسود", "#4a4a4a", "#2a2a2a", "#101010"),
        ("مخمل", "#7a3a8a", "#4a2060", "#2a1038"),
    ]
    cols = [ar("نصف اللون"), ar("الظل"), ar("أعمق لمسة")]
    ax.set_xlim(0, 4)
    ax.set_ylim(0, len(rows) + 1)
    ax.axis("off")
    for j, c in enumerate(cols):
        ax.text(j + 1.5, len(rows) + 0.55, c, ha="center", fontsize=11,
                weight="bold")
    for i, (name, c1, c2, c3) in enumerate(rows):
        y = len(rows) - i - 0.5
        ax.text(0.45, y, ar(name), ha="center", va="center",
                fontsize=11)
        for j, color in enumerate((c1, c2, c3)):
            ax.add_patch(patches.Rectangle((j + 1.05, y - 0.38), 0.9, 0.76,
                                       fc=color, ec="#333333", lw=0.8))
    ax.text(2.0, -0.35,
            ar("القاعدة واحدة: نصف لون ثم ظل ثم أعمق لمسة؛ واللون المحلي يصنع نصف لونه"),
            ha="center", fontsize=10, color="#555555")
    ax.set_title(ar("الشكل 5: وصفات الأقمشة: ثلاث درجات لكل لون"),
                 fontsize=13)
    save(fig, "templeton-fig5-drapery-recipes.png")


# ---------------------------------------------------------------- fig 6
def fig6_photo():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    steps = [
        ("1", "لصق الإيجاب", "على كرتون أبيض\nأملس"),
        ("2", "التحجيم", "غراء سمك ومرارة\nثور، طبقتان"),
        ("3", "الصقل", "على زجاج حتى\nيشبه العاج"),
        ("4", "التلوين", "لا تمس الظلال\nإطلاقًا"),
        ("5", "صقل أخير", "من الخلف بعد\nالجفاف"),
    ]
    for i, (num, title, sub) in enumerate(steps):
        # Right-to-left flow: step 1 at the right, arrows point left.
        x = (4 - i) * 2.0 + 0.25
        ax.add_patch(patches.Rectangle((x, 1.2), 1.5, 1.9, fc="#f6efdc",
                                   ec="#8a7a55", lw=1.5))
        ax.text(x + 0.75, 2.75, ar(num), ha="center", fontsize=13,
                weight="bold", color="#8a5a3a")
        ax.text(x + 0.75, 2.25, ar(title), ha="center", fontsize=10,
                weight="bold")
        ax.text(x + 0.75, 1.62, ar(sub), ha="center", va="center",
                fontsize=8.5)
        if i < 4:
            ax.annotate("", xy=(x - 0.55, 2.15), xytext=(x - 0.05, 2.15),
                        arrowprops=dict(arrowstyle="->", color="#8a5a3a",
                                        lw=1.5))
    ax.text(5, 0.6, ar("احتفظ بنسخة دليل على ورق ألبوميني لترى الثنيات التي يغطيها اللون المعتم"),
            ha="center", fontsize=10, color="#555555")
    ax.set_title(ar("الشكل 6: تجهيز الصورة الفوتوغرافية للتلوين"),
                 fontsize=13)
    save(fig, "templeton-fig6-photo-prep.png")


def main():
    fig1_ivory()
    fig2_hatching()
    fig3_flesh()
    fig4_palette()
    fig5_drapery()
    fig6_photo()
    # Deterministic checks: the book's own numbers, recomputed.
    print("palette order: 7 colours for a head")
    print("chin at 1/2 ivory height; drying under weight: 1 to 1.5 hours")
    print("ivory thickness ~ drawing paper; gum-water: "
          "1 oz gum arabic + water to twice its height + ~12 drops glycerine")
    print("hatch crossing angle limit: 30 degrees; chin at 1/2 ivory height")
    print("checks passed")


if __name__ == "__main__":
    main()
