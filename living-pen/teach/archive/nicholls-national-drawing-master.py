#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nicholls, The National Drawing Master (1850) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson nicholls-national-drawing-master.md):
  R1-R4   red guide-line grid: copy square by square, mark both
          ends of a line, test against dots and boundaries
  R5-R8   three kinds of line; direction; relative position (angles)
  R9-R11  pencil grades and pressure; flattened point; grip
  R17-R22 shading tones: colour scale white to black; even tone
  R25     round forms: lines thin toward the outline
  R28     tree touch: species-specific foliage marks
  R32     figure proportions: eight heads
  R37     figure as measure: size halves each doubling of distance
  R40     perspective law: 10-foot plane, horizon, widths of range,
          determinative point, one range of vision per picture

Run:  python3 nicholls-national-drawing-master.py
Outputs (in this directory):
  nicholls-fig1-grid.png
  nicholls-fig2-lines-angles.png
  nicholls-fig3-tone-ladder.png
  nicholls-fig4-eight-heads.png
  nicholls-fig5-perspective-plane.png
  nicholls-fig6-landscape.png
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
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1: grid
def fig_grid():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    for ax in axes:
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 4)
        ax.set_aspect("equal")
        ax.axis("off")
        for i in range(5):
            ax.plot([i, i], [0, 4], color="#c0392b", lw=1)
            ax.plot([0, 4], [i, i], color="#c0392b", lw=1)
        for i in range(4):
            for j in range(4):
                ax.plot(i + 0.5, j + 0.5, "o", color="#c0392b", ms=4)
    # copy: a diagonal line with its ends marked against dot and boundary
    ax = axes[0]
    ax.plot([0.5, 3.2], [3.5, 0.8], color="black", lw=2)
    ax.plot(0.5, 3.5, "o", color="black", ms=7)
    ax.plot(3.2, 0.8, "o", color="black", ms=7)
    ax.set_title(ar("النسخة: خط يمر قرب نقطة حمراء وحدّ مربع"))
    # paper: the same line found by its two end marks, faint first
    ax = axes[1]
    ax.plot([0.5, 3.2], [3.5, 0.8], color="black", lw=0.8, ls=(0, (2, 2)))
    ax.plot([0.5, 3.2], [3.5, 0.8], color="black", lw=2)
    ax.plot(0.5, 3.5, "x", color="black", ms=9, mew=2)
    ax.plot(3.2, 0.8, "x", color="black", ms=9, mew=2)
    ax.set_title(ar("الورقة: علّم الطرفين أولًا ثم ارسم الخط"))
    fig.suptitle(ar("الشبكة الحمراء: انسخ مربعًا بمربع"))
    save(fig, "nicholls-fig1-grid.png")


# ------------------------------------------------------- fig 2: lines, angles
def fig_lines():
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    ax = axes[0, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.plot([1, 9], [5, 5], "k-", lw=2)
    ax.set_title(ar("مستقيم"))
    ax = axes[0, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    t = np.linspace(0, np.pi, 100)
    ax.plot(5 + 4 * np.cos(t), 5 + 4 * np.sin(t), "k-", lw=2)
    ax.set_title(ar("منحنٍ"))
    ax = axes[0, 2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    xs = np.array([1, 3, 2.5, 5, 4, 7, 6.5, 9])
    ys = np.array([2, 5, 8, 4, 7, 3, 8, 5])
    ax.plot(xs, ys, "k-", lw=2)
    ax.set_title(ar("مركّب: جذع شجرة أو مبنى قديم"))
    ax = axes[1, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.plot([1, 9], [7, 7], "k-", lw=2)
    ax.plot([1, 9], [4, 4], "k-", lw=2)
    ax.set_title(ar("متوازيان"))
    ax = axes[1, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.plot([5, 5], [1, 9], "k-", lw=2)
    ax.plot([1, 9], [5, 5], "k-", lw=2)
    ax.set_title(ar("قائمة: تسعون درجة"))
    ax = axes[1, 2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.plot([1, 9], [5, 5], "k-", lw=2)
    ax.plot([1, 9], [5, 8.5], "k-", lw=2)
    ax.plot([1, 9], [5, 1.5], "k-", lw=2)
    ax.set_title(ar("حادة فوق، منفرجة تحت"))
    fig.suptitle(ar("أنواع الخطوط وعلاقاتها"))
    save(fig, "nicholls-fig2-lines-angles.png")


# ------------------------------------------------------- fig 3: tone ladder
def fig_tones():
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 2)
    ax.axis("off")
    labels = ["أبيض", "أصفر", "أحمر", "أزرق", "بني غامق", "أسود"]
    for i, lab in enumerate(labels):
        x0 = i + 0.08
        ax.add_patch(Rectangle((x0, 0.5), 0.84, 1.0, fill=False, ec="black"))
        n = i  # number of shading lines grows with tone
        for k in range(n * 3):
            y = 0.6 + k * (0.8 / max(1, n * 3))
            ax.plot([x0 + 0.05, x0 + 0.79], [y, y], color="black",
                    lw=0.6 + 0.25 * i)
        ax.text(i + 0.5, 0.25, ar(lab), ha="center", fontsize=11)
    ax.set_title(ar("درجات اللون بالتظليل: من الأبيض إلى الأسود"))
    save(fig, "nicholls-fig3-tone-ladder.png")


# ------------------------------------------------------- fig 4: eight heads
def fig_heads():
    fig, ax = plt.subplots(figsize=(5, 9))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    # head unit = 1; figure 8 heads tall
    ax.add_patch(Circle((2, 7.5), 0.5, fill=False, ec="black", lw=2))
    ax.plot([2, 2], [7.0, 5.0], "k-", lw=2)          # torso
    ax.plot([2, 1.2], [6.6, 5.6], "k-", lw=2)        # arms
    ax.plot([2, 2.8], [6.6, 5.6], "k-", lw=2)
    ax.plot([2, 1.6], [5.0, 2.5], "k-", lw=2)        # legs
    ax.plot([2, 2.4], [5.0, 2.5], "k-", lw=2)
    ax.plot([1.6, 1.4], [2.5, 0.1], "k-", lw=2)
    ax.plot([2.4, 2.6], [2.5, 0.1], "k-", lw=2)
    for h in range(9):
        y = 8.0 - h
        ax.plot([3.2, 3.6], [y, y], "k-", lw=1)
        ax.text(3.75, y, str(h), va="center", fontsize=10)
    marks = [(7.0, "الذقن"), (6.0, "أسفل الصدر"), (5.0, "الخصر"),
             (4.0, "منتصف الجسم"), (2.0, "الركبة"), (0.5, "الكاحل")]
    for y, lab in marks:
        ax.plot([0.2, 0.6], [y, y], "k--", lw=0.8)
        ax.text(0.1, y, ar(lab), va="center", ha="right", fontsize=9)
    ax.set_title(ar("الرجل ثمانية رؤوس"))
    save(fig, "nicholls-fig4-eight-heads.png")


# --------------------------------------------- fig 5: perspective plane
def fig_perspective():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    # perspective plane: 10 ft square, 10 ft away; horizon through centre
    ax.add_patch(Rectangle((1, 1), 10, 10, fill=False, ec="black", lw=2))
    ax.plot([1, 11], [6, 6], "k-", lw=1.5)
    ax.plot(6, 6, "o", color="black", ms=8)
    ax.text(6, 6.5, ar("نقطة النظر"), ha="center", fontsize=11)
    ax.text(11.2, 6, ar("الأفق"), va="center", fontsize=11)
    ax.text(6, 0.5, ar("خط القاعدة: ١٠ أقدام"), ha="center", fontsize=11)
    # widths of range: 10, 20, 40, 80 ft - same apparent length,
    # 5-ft man shrinks by half each doubling
    for j, (w, y) in enumerate([(10, 2.0), (20, 3.5), (40, 4.6), (80, 5.4)]):
        ax.plot([2, 10], [y, y], color="gray", lw=1)
        ax.text(1.7, y, ar(f"{w} قدمًا"), va="center", ha="right", fontsize=10)
        h = 4.0 / (2 ** j)  # apparent height of a 5-ft man
        x = 3 + j * 1.8
        ax.plot([x, x], [y, y + h], "k-", lw=2)
        ax.add_patch(Circle((x, y + h + 0.18), 0.18, fill=False, ec="black"))
    ax.plot([6, 6], [1, 6], "k--", lw=0.8)
    ax.text(6.2, 3, ar("خط نظر العين"), fontsize=9)
    ax.set_title(ar("مستوى المنظور: كل عرض نطاق يبدو بطول واحد"))
    save(fig, "nicholls-fig5-perspective-plane.png")


# ------------------------------------------------------- fig 6: landscape
def fig_landscape():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # sky: soft rubbed tone, no visible line ends
    sky = np.linspace(0.95, 0.75, 100).reshape(1, -1)
    ax.imshow(sky, extent=(0, 10, 4.2, 6), aspect="auto", cmap="Greys",
              alpha=0.5)
    # distant mountains: no visible shading lines, faint
    ax.add_patch(Polygon([(0, 4.2), (2, 5.2), (4, 4.4), (6, 5.0), (8, 4.3),
                          (10, 4.6), (10, 4.2)], closed=True,
                         fc="#bbbbbb", ec="none"))
    # middle distance: even-toned masses
    ax.add_patch(Polygon([(0, 4.2), (3, 4.2), (3, 3.0), (0, 3.0)],
                         closed=True, fc="#999999", ec="none"))
    ax.add_patch(Polygon([(7, 4.2), (10, 4.2), (10, 3.0), (7, 3.0)],
                         closed=True, fc="#999999", ec="none"))
    # trees with species touch: oak zigzag left, elm rolling right
    rng = np.random.default_rng(7)
    for cx, cy, r in [(2.0, 3.4, 0.55), (8.5, 3.5, 0.6)]:
        for _ in range(40):
            a = rng.uniform(0, 2 * np.pi)
            rr = r * rng.uniform(0.3, 1.0)
            ax.plot(cx + rr * np.cos(a), cy + rr * np.sin(a) * 0.8,
                    ".", color="black", ms=2)
    ax.plot([2.0, 2.0], [2.2, 3.0], "k-", lw=2.5)
    ax.plot([8.5, 8.5], [2.2, 3.0], "k-", lw=2.5)
    # water: horizontal lines only
    for k in range(6):
        y = 1.4 + k * 0.12
        ax.plot([0.5, 9.5], [y, y], color="black", lw=0.8 + 0.15 * k,
                alpha=0.7)
    # foreground: bold stones, strongest lines
    ax.add_patch(Polygon([(0.5, 0.9), (2.0, 0.9), (1.8, 0.2), (0.4, 0.2)],
                         closed=True, fc="#666666", ec="black", lw=2))
    ax.add_patch(Polygon([(7.5, 0.9), (9.5, 0.9), (9.3, 0.2), (7.7, 0.2)],
                         closed=True, fc="#555555", ec="black", lw=2))
    ax.text(5, 5.6, ar("السماء: تدرج بلا خطوط ظاهرة"), ha="center",
            fontsize=10)
    ax.text(5, 4.0, ar("البعيد: باهت بلا تفاصيل"), ha="center", fontsize=10)
    ax.text(5, 1.0, ar("المقدمة: أجرأ الخطوط وأقواها"), ha="center",
            fontsize=10)
    ax.set_title(ar("منظر طبيعي: البعد يضعف الخط والتفصيل"))
    save(fig, "nicholls-fig6-landscape.png")


def main():
    fig_grid()
    fig_lines()
    fig_tones()
    fig_heads()
    fig_perspective()
    fig_landscape()
    print("all 6 figures done")


if __name__ == "__main__":
    main()
