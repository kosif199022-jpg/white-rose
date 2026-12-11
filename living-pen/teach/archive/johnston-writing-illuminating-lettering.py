#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Johnston, Writing & Illuminating, and Lettering (1906) - executable
demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson johnston-writing-illuminating-lettering.md):
  R1  the tool makes the letter
  R4  nib angle equals shaft slant (70 degrees)
  R7  no pressure: thickness from direction, not force
  R9  always write on a slope, 45 to 60 degrees
  R17 thick-stroke proportion measured by the nib width
  R19 curves near, straights apart; word space under one o
  R22 margins 1:2:3:4, foot double the top
  R29 gilding: size, breathe, leaf, burnish
  R37 massed writing versus fine writing

Run:  python3 johnston-writing-illuminating-lettering.py
Outputs (in this directory):
  johnston-fig1-nib-strokes.png
  johnston-fig2-o-key-letter.png
  johnston-fig3-spacing.png
  johnston-fig4-margins.png
  johnston-fig5-gilding.png
  johnston-fig6-massed-fine.png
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


def clean(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)


# ---------------------------------------------------------------- figure 1
# The chisel edge: a thick vertical stroke and a thin horizontal stroke.
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
clean(ax)
ax.set_title(ar("حد النصل يصنع السميك والرفيع"), fontsize=15, pad=12)
# thick vertical stroke (full nib width)
ax.add_patch(Rectangle((2.0, 1.0), 0.9, 4.0, facecolor="#111111"))
ax.text(2.45, 0.55, ar("سميك عمودي"), ha="center", fontsize=12)
# thin horizontal stroke
ax.add_patch(Rectangle((5.0, 4.3), 3.6, 0.18, facecolor="#111111"))
ax.text(6.8, 3.85, ar("رفيع أفقي"), ha="center", fontsize=12)
# the nib edge, drawn as a slanted chisel bar
ax.add_patch(Polygon([(5.2, 1.2), (8.4, 1.2), (8.8, 1.9), (5.6, 1.9)],
                     closed=True, facecolor="#C9A227", edgecolor="#7A5C00"))
ax.text(7.0, 0.55, ar("حد النصل"), ha="center", fontsize=12)
ax.annotate("", xy=(8.6, 2.6), xytext=(8.6, 4.2),
            arrowprops=dict(arrowstyle="->", color="#7A5C00", lw=1.5))
ax.text(9.0, 3.4, ar("زاوية سبعين"), ha="center", fontsize=11, color="#7A5C00")
save(fig, "johnston-fig1-nib-strokes.png")

# ---------------------------------------------------------------- figure 2
# O is the key letter: a near circle; wide and narrow letters beside it.
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_aspect("equal")
clean(ax)
ax.set_title(ar("حرف الأو مفتاح الأبجدية"), fontsize=15, pad=12)
# O as a near circle with a thick stroke
o = Circle((2.2, 3.0), 1.5, facecolor="none", edgecolor="#111111", lw=9)
ax.add_patch(o)
ax.text(2.2, 0.85, ar("دائرة شبه كاملة"), ha="center", fontsize=12)
# wide M
ax.plot([4.4, 4.4, 5.6, 6.8, 6.8], [4.5, 1.5, 3.6, 1.5, 4.5],
        color="#111111", lw=6, solid_capstyle="round")
ax.text(5.6, 0.85, ar("عريض"), ha="center", fontsize=12)
# narrow I and B-like narrow form
ax.plot([8.2, 8.2], [4.5, 1.5], color="#111111", lw=6, solid_capstyle="round")
ax.plot([8.9, 8.9], [4.5, 1.5], color="#111111", lw=4, solid_capstyle="round")
ax.text(8.55, 0.85, ar("ضيق"), ha="center", fontsize=12)
save(fig, "johnston-fig2-o-key-letter.png")

# ---------------------------------------------------------------- figure 3
# Spacing: two curves very near, two straight stems well apart.
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
clean(ax)
ax.set_title(ar("التباعد بين الحروف"), fontsize=15, pad=12)
# two curves near each other
for cx in (1.4, 3.35):
    ax.add_patch(Circle((cx, 3.4), 0.85, facecolor="none",
                        edgecolor="#111111", lw=6))
ax.text(2.35, 1.9, ar("منحنيان قريبان"), ha="center", fontsize=12)
# two straight stems well apart
ax.plot([6.3, 6.3], [2.6, 4.4], color="#111111", lw=7, solid_capstyle="round")
ax.plot([8.6, 8.6], [2.6, 4.4], color="#111111", lw=7, solid_capstyle="round")
ax.text(7.45, 1.9, ar("مستقيمان متباعدان"), ha="center", fontsize=12)
ax.annotate("", xy=(6.3, 2.35), xytext=(8.6, 2.35),
            arrowprops=dict(arrowstyle="<->", color="#B03A2E", lw=1.5))
save(fig, "johnston-fig3-spacing.png")

# ---------------------------------------------------------------- figure 4
# Page margins 1:2:3:4 - inner, top, side, foot.
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
clean(ax)
ax.set_title(ar("هوامش الصفحة واحد إلى اثنين إلى ثلاثة إلى أربعة"),
             fontsize=14, pad=12)
# page outline
ax.add_patch(Rectangle((1.0, 0.5), 8.0, 5.0, facecolor="#F5EFE0",
                       edgecolor="#111111", lw=1.5))
# text block: inner 1 unit, top 2, side 3, foot 4 (units of 0.35)
u = 0.35
ax.add_patch(Rectangle((1.0 + u, 0.5 + 4 * u), 8.0 - u - 3 * u,
                       5.0 - 2 * u - 4 * u, facecolor="#2E4057",
                       edgecolor="none", alpha=0.85))
ax.text(5.0, 3.0, ar("متن النص"), ha="center", va="center",
        fontsize=13, color="white")
ax.text(1.0 + u / 2, 3.0, "1", ha="center", va="center", fontsize=13)
ax.text(5.0, 0.5 + 2 * u, ar("سفلي ضعف العلوي"), ha="center",
        va="center", fontsize=10)
ax.text(4.2, 5.5 - u, ar("علوي"), ha="center", va="center", fontsize=10)
ax.text(9.0 - 1.5 * u, 3.0, "3", ha="center", va="center", fontsize=13)
ax.text(5.8, 5.5 - u, "2", ha="center", va="center", fontsize=13)
ax.text(6.3, 0.5 + 2 * u, "4", ha="center", va="center", fontsize=13)
save(fig, "johnston-fig4-margins.png")

# ---------------------------------------------------------------- figure 5
# Gilding steps: size, breathe, leaf, burnish.
fig, ax = plt.subplots(figsize=(9, 5))
ax.set_xlim(0, 12)
ax.set_ylim(0, 6)
clean(ax)
ax.set_title(ar("خطوات التذهيب الأربع"), fontsize=15, pad=12)
steps = [
    ("الأرضية الرافعة", "#8B6F47", "طبقات رقيقة"),
    ("النفخ لترطيبها", "#5D8AA8", "نفس خفيف"),
    ("وضع ورق الذهب", "#C9A227", "ورقة كاملة"),
    ("الصقل بالعقيق", "#B03A2E", "دائري ثم مستقيم"),
]
for i, (label, color, note) in enumerate(steps):
    x = 0.7 + i * 2.9
    ax.add_patch(Rectangle((x, 2.2), 2.3, 2.3, facecolor=color,
                           edgecolor="none"))
    ax.text(x + 1.15, 3.35, str(i + 1), ha="center", va="center",
            fontsize=20, color="white", weight="bold")
    ax.text(x + 1.15, 1.75, ar(label), ha="center", fontsize=12)
    ax.text(x + 1.15, 1.25, ar(note), ha="center", fontsize=10, color="#555555")
    if i < 3:
        ax.annotate("", xy=(x + 2.75, 3.35), xytext=(x + 2.35, 3.35),
                    arrowprops=dict(arrowstyle="->", color="#111111", lw=1.5))
save(fig, "johnston-fig5-gilding.png")

# ---------------------------------------------------------------- figure 6
# Massed writing (close lines) versus fine writing (wide lines).
fig, axes = plt.subplots(1, 2, figsize=(9, 5))
fig.suptitle(ar("الكتابة المكثفة والكتابة الفاخرة"), fontsize=15)
rng = np.random.default_rng(7)
for ax, title, gap in ((axes[0], "مكثفة متقاربة", 0.55),
                       (axes[1], "فاخرة متباعدة", 1.05)):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    clean(ax)
    ax.set_title(ar(title), fontsize=13, pad=8)
    y = 9.0
    while y > 1.0:
        length = rng.uniform(6.5, 9.0)
        x = 0.5
        while x < length:
            w = rng.uniform(0.7, 1.6)
            ax.add_patch(Rectangle((x, y - 0.28), w, 0.28,
                                   facecolor="#2E4057", edgecolor="none"))
            x += w + 0.35
        y -= gap
save(fig, "johnston-fig6-massed-fine.png")

print("done")
