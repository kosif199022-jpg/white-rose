#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Herkomer, Etching and Mezzotint Engraving: Lectures Delivered at Oxford
(1892) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson herkomer-etching-mezzotint.md):
  R1  painter-etching is a broad term: bitten work, dry-point, aquatint
  R2  the charm of etching must be felt; uncertainty is its nature
  R3  the white ground: ordinary ground + grease-paint + zinc-white
  R4  draw one width of line; let the biting give the variety
  R5  Dutch mordant bites deep, not broad; nitric acid broadens
  R6  no mechanical timing: judge the bite with a glass, in side light
  R7  dry-point burr is the beauty; do not cut it away
  R8  mezzotint: a black plate of burr, scraped back toward the light
  R9  printing is judged only in the print; retroussage pulls ink out
  R10 paper must be hand-made; small margins; hang prints to dry

Run:  python3 herkomer-etching-mezzotint.py
Outputs (in this directory):
  herkomer-fig1-white-ground.png
  herkomer-fig2-biting-widths.png
  herkomer-fig3-drypoint-burr.png
  herkomer-fig4-mezzotint-ground.png
  herkomer-fig5-printing.png
  herkomer-fig6-monotype.png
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


def line_path(ax, xs, ys, **kw):
    ax.plot(xs, ys, **kw)


# ---------------------------------------------------------------- figure 1
# The white ground: negative black ground vs positive white ground.
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
for ax in axes:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")

axes[0].set_facecolor("#111111")
axes[0].set_title(ar("الأرضية السوداء القديمة: خطوط نحاسية لامعة"), fontsize=11)
xs = np.linspace(1, 9, 200)
line_path(axes[0], xs, 6 + 1.6 * np.sin(xs * 0.9), color="#C98A3D", lw=1.4)
line_path(axes[0], xs, 4 + 1.1 * np.sin(xs * 1.3 + 1), color="#C98A3D", lw=1.1)
line_path(axes[0], xs, 2.2 + 0.7 * np.sin(xs * 1.7 + 2), color="#C98A3D", lw=0.9)
axes[0].text(5, 8.6, ar("ترى عكس النتيجة"), color="white",
             ha="center", fontsize=11)

axes[1].set_facecolor("#FDFDF6")
axes[1].set_title(ar("الأرضية البيضاء الجديدة: خطوط داكنة على أبيض"), fontsize=11)
line_path(axes[1], xs, 6 + 1.6 * np.sin(xs * 0.9), color="#2B1A12", lw=1.4)
line_path(axes[1], xs, 4 + 1.1 * np.sin(xs * 1.3 + 1), color="#2B1A12", lw=1.1)
line_path(axes[1], xs, 2.2 + 0.7 * np.sin(xs * 1.7 + 2), color="#2B1A12", lw=0.9)
axes[1].text(5, 8.6, ar("ترى النتيجة كما ستطبع"), color="#2B1A12",
             ha="center", fontsize=11)
fig.tight_layout()
save(fig, "herkomer-fig1-white-ground.png")

# ---------------------------------------------------------------- figure 2
# One drawn width, varied by the biting: Dutch mordant vs nitric acid.
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_xticks([])
ax.set_yticks([])
ax.set_title(ar("ارسم بعرض واحد، ودع العضّ يعطي التنويع"), fontsize=12)
ax.text(5, 9.4, ar("الخط كما رُسم بالإبرة: عرض واحد في كل مكان"), ha="center",
        fontsize=11)
for y in (8.4, 7.6, 6.8):
    ax.plot([1, 9], [y, y], color="#2B1A12", lw=1.6)
ax.text(5, 5.9, ar("بعد العضّ بالمحلول الهولندي: عميق لا عريض"), ha="center",
        fontsize=11)
for y, w in ((5.0, 2.0), (4.2, 3.4), (3.4, 5.2)):
    ax.add_patch(Rectangle((1, y - 0.22), 8, 0.44, facecolor="#2B1A12",
                           edgecolor="none"))
    ax.plot([1, 9], [y, y], color="white", lw=0.4)
ax.text(5, 2.5, ar("بعد العضّ بحمض النتريك: عريض، سريع حيث الخطوط متقاربة"),
        ha="center", fontsize=11)
for y, w in ((1.7, 5.0), (0.9, 8.0)):
    ax.add_patch(Rectangle((1, y - 0.22), 8, 0.44, facecolor="#5A4632",
                           edgecolor="none"))
ax.text(9.6, 5.0, ar("عمق"), ha="center", va="center", fontsize=9)
ax.text(9.6, 1.7, ar("عرض"), ha="center", va="center", fontsize=9)
fig.tight_layout()
save(fig, "herkomer-fig2-biting-widths.png")

# ---------------------------------------------------------------- figure 3
# Dry-point burr: cross-section of the copper, burr holding ink.
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax in axes:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), 10, 4.5, facecolor="#B87333",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 4.5), 10, 0.35, facecolor="#8A5A2B",
                           edgecolor="none"))
    ax.text(5, 1.8, ar("النحاس"), ha="center", fontsize=11, color="white")

axes[0].set_title(ar("بإبرة فولاذية: حافة نحاسية تمسك الحبر"), fontsize=11)
axes[0].add_patch(Polygon([(4.2, 4.5), (5.0, 7.6), (5.8, 4.5)],
                          closed=True, facecolor="#B87333", edgecolor="none"))
axes[0].add_patch(Polygon([(5.0, 7.6), (5.8, 4.5), (6.6, 4.5)],
                          closed=True, facecolor="#8A5A2B", edgecolor="none"))
axes[0].add_patch(Circle((5.0, 6.4), 0.55, facecolor="#1A1A1A",
                         edgecolor="none"))
axes[0].text(5, 8.6, ar("الحبر محبوس في الحافة"), ha="center", fontsize=11)
axes[0].annotate("", xy=(5.0, 7.0), xytext=(8.2, 8.8),
                 arrowprops=dict(arrowstyle="->", color="#1A1A1A"))

axes[1].set_title(ar("بعد قصّ الحافة: خدش بلا جمال"), fontsize=11)
axes[1].add_patch(Rectangle((4.6, 4.5), 0.8, 0.9, facecolor="#1A1A1A",
                            edgecolor="none"))
axes[1].text(5, 8.6, ar("خط صحيح بلا نوعية"), ha="center", fontsize=11)
axes[1].text(5, 6.2, ar("خدش"), ha="center", fontsize=10, color="#1A1A1A")
fig.tight_layout()
save(fig, "herkomer-fig3-drypoint-burr.png")

# ---------------------------------------------------------------- figure 4
# Mezzotint ground: crossing ways, and the scraped tonal ladder.
fig = plt.figure(figsize=(10, 4.6))
ax1 = fig.add_axes([0.05, 0.12, 0.42, 0.76])
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 10)
ax1.set_xticks([])
ax1.set_yticks([])
ax1.set_aspect("equal")
ax1.set_title(ar("أداة التمويج تعبر اللوح في اتجاهات"), fontsize=11)
for k in range(9):
    ax1.plot([0, 10], [k * 1.1 + 0.5, k * 1.1 + 0.5], color="#333333",
             lw=0.8, alpha=0.7)
for k in range(9):
    ax1.plot([k * 1.1 + 0.5, k * 1.1 + 0.5], [0, 10], color="#333333",
             lw=0.8, alpha=0.7)
for k in range(6):
    x = np.linspace(0, 10, 100)
    ax1.plot(x, 0.6 * x + k * 1.4, color="#666666", lw=0.7, alpha=0.55)
ax1.add_patch(Circle((5, 5), 1.1, facecolor="none", edgecolor="#B03030",
                     lw=1.6))
ax1.text(5, 0.4, ar("ستون إلى ثمانين مرورًا للأرضية الكاملة"), ha="center",
         fontsize=10)

ax2 = fig.add_axes([0.55, 0.12, 0.42, 0.76])
ax2.set_xlim(0, 10)
ax2.set_ylim(0, 10)
ax2.set_xticks([])
ax2.set_yticks([])
ax2.set_title(ar("الكشط من الأسود الكامل إلى النحاس العاري"), fontsize=11)
tones = ["#0A0A0A", "#2E2E2E", "#555555", "#7A7A7A", "#A8A8A8", "#E8E0D0"]
labels = ["أسود كامل", "ظل عميق", "نصف درجة", "نصف فاتح", "فاتح", "نور"]
for i, (c, lab) in enumerate(zip(tones, labels)):
    y = 8.6 - i * 1.45
    ax2.add_patch(Rectangle((1, y), 6.5, 1.15, facecolor=c, edgecolor="white",
                            lw=0.8))
    ax2.text(8.1, y + 0.57, ar(lab), va="center", fontsize=10)
save(fig, "herkomer-fig4-mezzotint-ground.png")

# ---------------------------------------------------------------- figure 5
# Printing: visiting-card wiping vs artistic tone vs retroussage.
fig, axes = plt.subplots(1, 3, figsize=(10, 4.4), sharey=True)
titles = ["مسح بطاقة الزيارة", "الطريقة الفنية الأولى", "الرتوساج"]
notes = ["خط نحيف قاس", "درجة لطيفة على السطح", "الخط يبدو أعرض مرتين"]
for ax, title, note in zip(axes, titles, notes):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")
    ax.set_title(ar(title), fontsize=11)
    ax.text(5, 1.2, ar(note), ha="center", fontsize=10)

axes[0].set_facecolor("white")
for y in (8.2, 6.4, 4.6):
    axes[0].plot([1.5, 8.5], [y, y], color="#1A1A1A", lw=1.0)

axes[1].set_facecolor("#EDE6DA")
for y in (8.2, 6.4, 4.6):
    axes[1].plot([1.5, 8.5], [y, y], color="#1A1A1A", lw=2.2)

axes[2].set_facecolor("#E4D8C4")
for y in (8.2, 6.4, 4.6):
    axes[2].add_patch(Rectangle((1.5, y - 0.28), 7, 0.56, facecolor="#1A1A1A",
                                edgecolor="none"))
    axes[2].add_patch(Rectangle((1.5, y - 0.55), 7, 1.10,
                                facecolor="#1A1A1A", alpha=0.18,
                                edgecolor="none"))
fig.tight_layout()
save(fig, "herkomer-fig5-printing.png")

# ---------------------------------------------------------------- figure 6
# Monotype and spongotype: four steps each.
fig, axes = plt.subplots(2, 4, figsize=(10, 5.0))
steps_top = ["غطّ اللوح بالحبر", "امسح الأشكال", "مرّر في المطبع", "نسخة واحدة"]
steps_bot = ["اخلط الغرافيت", "ذرّ المسحوق", "جفف ثلاثة أيام", "صُبّ النحاس"]
for row, steps in enumerate((steps_top, steps_bot)):
    for col, step in enumerate(steps):
        ax = axes[row][col]
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_title(ar(step), fontsize=10)
        ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#F2EDE2",
                               edgecolor="#8A7A5A", lw=1.2))
        if row == 0 and col == 0:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#1A1A1A",
                                   edgecolor="none"))
        if row == 0 and col == 1:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#1A1A1A",
                                   edgecolor="none"))
            ax.add_patch(Circle((5, 5.2), 1.9, facecolor="#F2EDE2",
                                edgecolor="none"))
            ax.add_patch(Circle((5, 5.2), 1.1, facecolor="#F2EDE2",
                                edgecolor="#1A1A1A", lw=1.0))
        if row == 0 and col == 2:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#1A1A1A",
                                   edgecolor="none"))
            ax.add_patch(Circle((5, 5.2), 1.9, facecolor="white",
                                edgecolor="none"))
            ax.annotate("", xy=(8.5, 9.0), xytext=(1.5, 9.0),
                        arrowprops=dict(arrowstyle="->", color="#B03030",
                                        lw=1.6))
        if row == 0 and col == 3:
            ax.add_patch(Circle((5, 5.2), 1.9, facecolor="white",
                                edgecolor="#1A1A1A", lw=1.2))
            ax.add_patch(Circle((5, 5.2), 1.1, facecolor="none",
                                edgecolor="#1A1A1A", lw=1.0))
        if row == 1 and col == 0:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#3A3A3A",
                                   edgecolor="none"))
            ax.text(5, 5.2, ar("غرافيت + أسود"), ha="center", fontsize=9,
                    color="white")
        if row == 1 and col == 1:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#C9B896",
                                   edgecolor="none"))
            for px, py in [(3, 4), (5, 6), (7, 4.5), (4, 6.5), (6.5, 6.8)]:
                ax.add_patch(Circle((px, py), 0.28, facecolor="#8A7A5A",
                                    edgecolor="none"))
        if row == 1 and col == 2:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#D8CDB2",
                                   edgecolor="none"))
            ax.text(5, 5.2, ar("٣ أيام"), ha="center", fontsize=12)
        if row == 1 and col == 3:
            ax.add_patch(Rectangle((1, 2.5), 8, 5.5, facecolor="#B87333",
                                   edgecolor="none"))
            ax.add_patch(Circle((5, 5.2), 1.9, facecolor="#E8E0D0",
                                edgecolor="none"))
            ax.add_patch(Circle((5, 5.2), 1.1, facecolor="#B87333",
                                edgecolor="none"))
axes[0][0].text(-1.0, 5.2, ar("النوع الأحادي:"), fontsize=11, rotation=90,
                va="center")
axes[1][0].text(-1.0, 5.2, ar("الإسفنجي:"), fontsize=11, rotation=90,
                va="center")
fig.tight_layout()
save(fig, "herkomer-fig6-monotype.png")

print("OK: 6 figures")
