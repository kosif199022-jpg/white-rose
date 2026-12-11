#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Thomas Sully, Hints to Young Painters and the Process of
Portrait-Painting (1873) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson sully-hints-young-painters.md):
  R1  north light, window in the middle of the north side
  R2  six sittings of two hours each, in a fixed order
  R3  first colouring order: forehead, lights, shadows, cheek, lips
  R4  flesh palette from eight principal colours
  R5  canvas division 30 by 25: eye corner 9.5 in man, 10 in woman
  R6  Rubens flesh ladder: highlight to neutral to dark shade
  R7  varnish last: dry 4-5 weeks, potato clean, mastic, dry 3-4 days
  R8  grounds: milk ground, Peale paste ground, isinglass ground

Run:  python3 sully-hints-young-painters.py
Outputs (in this directory):
  sully-fig1-north-light.png
  sully-fig2-six-sittings.png
  sully-fig3-flesh-palette.png
  sully-fig4-canvas-division.png
  sully-fig5-rubens-ladder.png
  sully-fig6-varnish-steps.png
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
# The painting room: north light, window in the middle of the north side.
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis("off")
ax.add_patch(Rectangle((1, 1), 8, 6, facecolor="#F5EFE0",
                       edgecolor="#5B4636", lw=2))
ax.add_patch(Rectangle((4, 6.6), 2, 0.4, facecolor="#BFE3F0",
                       edgecolor="#2E6E8E", lw=2))
ax.text(5, 7.55, ar("الشمال"), ha="center", va="center", fontsize=14)
ax.text(5, 6.15, ar("نافذة في وسط الجانب الشمالي"), ha="center",
        va="center", fontsize=11)
for x in (4.4, 5.0, 5.6):
    ax.add_patch(FancyArrowPatch((x, 6.4), (x, 4.6),
                                 arrowstyle="->", mutation_scale=14,
                                 color="#2E6E8E", lw=1.6))
# Easel with canvas.
ax.plot([3.1, 3.1, 3.9, 3.9], [1.6, 5.2, 5.2, 1.6], color="#5B4636", lw=2)
ax.plot([2.8, 4.2], [1.6, 1.6], color="#5B4636", lw=2)
ax.add_patch(Rectangle((3.2, 3.6), 0.6, 1.4, facecolor="#E8DCC8",
                       edgecolor="#5B4636", lw=1.5))
ax.add_patch(Circle((3.5, 4.35), 0.18, facecolor="#D9A066",
                    edgecolor="#5B4636", lw=1))
ax.text(3.5, 3.0, ar("الحامل"), ha="center", va="center", fontsize=11)
# Sitter.
ax.add_patch(Circle((6.8, 4.3), 0.28, facecolor="#D9A066",
                    edgecolor="#5B4636", lw=1.2))
ax.add_patch(Rectangle((6.5, 2.6), 0.6, 1.5, facecolor="#7A3B2E",
                       edgecolor="#5B4636", lw=1.2))
ax.plot([6.5, 7.1], [2.6, 2.6], color="#5B4636", lw=2)
ax.plot([6.5, 6.5], [1.7, 2.6], color="#5B4636", lw=2)
ax.plot([7.1, 7.1], [1.7, 2.6], color="#5B4636", lw=2)
ax.text(6.8, 1.45, ar("الجالس"), ha="center", va="center", fontsize=11)
# Painter.
ax.add_patch(Circle((1.9, 4.3), 0.26, facecolor="#D9A066",
                    edgecolor="#5B4636", lw=1.2))
ax.add_patch(Rectangle((1.65, 2.6), 0.5, 1.5, facecolor="#3E5C76",
                       edgecolor="#5B4636", lw=1.2))
ax.text(1.9, 2.1, ar("الرسام"), ha="center", va="center", fontsize=11)
ax.text(5, 0.45, ar("غرفة الرسم بنور الشمال"), ha="center", va="center",
        fontsize=13)
save(fig, "sully-fig1-north-light.png")


# ---------------------------------------------------------------- figure 2
# Six sittings of two hours each, in Sully's fixed order.
steps = [
    "رسوم أولية بالقلم",
    "دراسة فحم على قماش رمادي",
    "تأثير الأومبر المحروق",
    "الألوان وتصحيح الأخطاء",
    "الثياب والخلفية والشعر",
    "التزجيج واللمسات الأخيرة",
]
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 4)
ax.axis("off")
ax.plot([0.6, 11.4], [2.6, 2.6], color="#5B4636", lw=2)
for i, label in enumerate(steps):
    x = 1.0 + i * 1.9
    ax.scatter([x], [2.6], s=850, c="#D9A066", edgecolors="#5B4636",
               linewidths=1.5, zorder=3)
    ax.text(x, 2.6, str(i + 1), ha="center", va="center", fontsize=13,
            color="white", weight="bold", zorder=4)
    ylab = 1.85 if i % 2 == 0 else 1.05
    ax.text(x, ylab, ar(label), ha="center", va="top", fontsize=10.5)
ax.text(6, 3.7, ar("ست جلسات وكل جلسة ساعتان"), ha="center", va="center",
        fontsize=14)
ax.text(6, 0.3, ar("الجلسة الأولى قصيرة لتحديد الوضعية"),
        ha="center", va="center", fontsize=11)
save(fig, "sully-fig2-six-sittings.png")


# ---------------------------------------------------------------- figure 3
# The eight principal colours of the flesh palette, plus a tint ladder.
colours = [
    ("أبيض", "#F7F3EA"),
    ("مغرة صفراء", "#D9A441"),
    ("ألترامارين", "#2E4E9E"),
    ("قرمزي", "#C0392B"),
    ("أحمر هندي", "#8E3B2F"),
    ("أومبر خام", "#7A5A33"),
    ("أسود عاجي", "#26221E"),
    ("أومبر محروق", "#5C3317"),
]
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.text(5, 5.6, ar("الألوان الثمانية الرئيسة للوحة البشرة"), ha="center",
        va="center", fontsize=14)
for i, (name, hexcol) in enumerate(colours):
    x = 0.7 + (i % 4) * 2.4
    y = 4.3 if i < 4 else 2.9
    ax.add_patch(Rectangle((x, y), 1.9, 0.85, facecolor=hexcol,
                           edgecolor="#333333", lw=1.2))
    ax.text(x + 0.95, y - 0.35, ar(name), ha="center", va="center",
            fontsize=11)
ladder = ["#F3D9B8", "#E3B98A", "#C98F5F", "#9A6238", "#5C3317"]
labels = ["فاتح", "ظل أول", "ظل أزرق", "ظل دافئ", "أغمق ظل"]
ax.text(5, 1.85, ar("سلم درجات البشرة من النور إلى الظل"), ha="center",
        va="center", fontsize=12)
for i, (hexcol, lab) in enumerate(zip(ladder, labels)):
    x = 1.0 + i * 1.7
    ax.add_patch(Rectangle((x, 0.75), 1.4, 0.7, facecolor=hexcol,
                           edgecolor="#333333", lw=1.2))
    ax.text(x + 0.7, 0.35, ar(lab), ha="center", va="center", fontsize=10)
save(fig, "sully-fig3-flesh-palette.png")


# ---------------------------------------------------------------- figure 4
# Canvas division, 30 by 25: eye corner from the top of the canvas.
fig, axes = plt.subplots(1, 2, figsize=(9, 5.5))
for ax, title, dist, head_y in [
        (axes[0], "رجل بقامة عادية", "تسع بوصات ونصف", 0.62),
        (axes[1], "امرأة بقامة متوسطة", "عشر بوصات", 0.60)]:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((2, 1), 6, 10, facecolor="#F5EFE0",
                           edgecolor="#5B4636", lw=2))
    ax.add_patch(Circle((5, 1 + 10 * head_y), 1.05, facecolor="#E8C39A",
                        edgecolor="#5B4636", lw=1.5))
    ax.plot([5, 5], [1 + 10 * head_y + 1.05, 1 + 10 * head_y - 1.05],
            color="#5B4636", lw=1)
    ax.add_patch(Rectangle((3.9, 1.4), 2.2, 3.6, facecolor="#7A3B2E",
                           edgecolor="#5B4636", lw=1.2))
    # Measurement arrow from top edge down to eye corner level.
    eye_y = 1 + 10 * head_y
    ax.annotate("", xy=(8.6, eye_y), xytext=(8.6, 11),
                arrowprops=dict(arrowstyle="<->", color="#C0392B", lw=1.8))
    ax.text(9.15, (11 + eye_y) / 2, ar(dist), ha="left", va="center",
            fontsize=11, color="#C0392B", rotation=90)
    ax.text(5, 11.7, ar(title), ha="center", va="center", fontsize=12)
fig.suptitle(ar("تقسيم القماش من أعلى الحافة إلى زاوية العين"),
             fontsize=14)
fig.text(0.5, 0.02, ar("القماش ثلاثون بوصة في خمس وعشرين بوصة"),
         ha="center", va="center", fontsize=11)
save(fig, "sully-fig4-canvas-division.png")


# ---------------------------------------------------------------- figure 5
# Rubens flesh ladder: highlight, neutral tint, Venetian red, dark shade.
stages = [
    ("أصفر نابولي وأبيض", "#F2D98C", "نور عال"),
    ("لون محايد", "#C9A58C", "نحو الظل"),
    ("أحمر فينيسي", "#B4552D", "ظل تال"),
    ("أومبر محروق وأحمر", "#6B3A1E", "أغمق ظل"),
]
fig, ax = plt.subplots(figsize=(9, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.text(5, 5.6, ar("سلم نمذجة اللحم على طريقة روبنز"), ha="center",
        va="center", fontsize=14)
for i, (name, hexcol, note) in enumerate(stages):
    x = 0.6 + i * 2.4
    ax.add_patch(Rectangle((x, 2.6), 2.0, 1.9, facecolor=hexcol,
                           edgecolor="#333333", lw=1.4))
    ax.text(x + 1.0, 2.15, ar(name), ha="center", va="center",
            fontsize=11)
    ax.text(x + 1.0, 1.65, ar(note), ha="center", va="center",
            fontsize=10, color="#555555")
ax.add_patch(FancyArrowPatch((0.7, 5.0), (9.3, 5.0), arrowstyle="->",
                             mutation_scale=16, color="#5B4636", lw=1.8))
ax.text(5, 0.9, ar("لمسات زرقاء وبيضاء مكسورة فوق اللحم"), ha="center",
        va="center", fontsize=11)
ax.text(5, 0.35, ar("بلا تنغيم فوق اللحم عند روبنز"), ha="center",
        va="center", fontsize=11)
save(fig, "sully-fig5-rubens-ladder.png")


# ---------------------------------------------------------------- figure 6
# Varnish last: dry, potato clean, mastic varnish, dry again.
steps6 = [
    ("جفاف", "أربع أو خمس أسابيع"),
    ("تنظيف", "بطاطس نية ثم ماء نقي"),
    ("ورنيش", "مصطكي بفرشاة مسطحة"),
    ("جفاف", "ثلاثة أو أربعة أيام"),
]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.set_xlim(0, 12)
ax.set_ylim(0, 4.2)
ax.axis("off")
ax.plot([0.8, 11.2], [2.4, 2.4], color="#5B4636", lw=2)
for i, (head, body) in enumerate(steps6):
    x = 1.5 + i * 3.0
    ax.scatter([x], [2.4], s=850, c="#2E6E8E", edgecolors="#1E4A63",
               linewidths=1.5, zorder=3)
    ax.text(x, 2.4, str(i + 1), ha="center", va="center", fontsize=13,
            color="white", weight="bold", zorder=4)
    ax.text(x, 3.35, ar(head), ha="center", va="center", fontsize=13)
    ax.text(x, 1.55, ar(body), ha="center", va="top", fontsize=10.5)
ax.text(6, 3.95, ar("الورنيش آخر عملية في البورتريه"), ha="center",
        va="center", fontsize=14)
ax.text(6, 0.35, ar("ورنيش الكوبال الصلب لا يصلح للبورتريه"),
        ha="center", va="center", fontsize=11)
save(fig, "sully-fig6-varnish-steps.png")

print("done")
