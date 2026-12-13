#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kettelle, Composition in Fine Art (1900)
- executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson kettelle-composition-fine-art.md):
  R1-R11  purpose of fine art, beauty, order, unity, creative mind
  R12-R16 frame lines: magnetic, tangency, broken frame, vignettes
  R17-R25 contrasts, transitions, supporters, neutralizers, unity
  R26-R31 centre of interest: place, emotion, methods, distribution
  R32-R34 notan: values without respect to truth to nature
  R35-R37 harmony of colour: key colour, subordinate hues, fixing
  R38-R40 picture study: one important thing, leave out the rest

Run:  python3 kettelle-composition-fine-art.py
Outputs (in this directory):
  kettelle-fig1-frame.png
  kettelle-fig2-attraction.png
  kettelle-fig3-transitions.png
  kettelle-fig4-centre.png
  kettelle-fig5-notan.png
  kettelle-fig6-colour.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge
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


def frame_ax(ax, title):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False,
                           edgecolor="black", lw=2))
    ax.set_title(ar(title), fontsize=11, pad=6)


# ---------------------------------------------------------------- figure 1
# Frame lines: area too near the frame, tangency, broken frame - and fixes.
fig, axes = plt.subplots(2, 3, figsize=(12, 8))
fig.suptitle(ar("خطوط الإطار: ثلاثة أخطاء وتصحيحاتها"), fontsize=15)
(ax1, ax2, ax3), (ax4, ax5, ax6) = axes
frame_ax(ax1, "مساحة قريبة جدًا من الإطار")
ax1.add_patch(Rectangle((3.5, 8.2), 3, 1.1, facecolor="#333333"))
ax1.text(5, 5, ar("الانتباه يُسحب\nإلى الحافة"), ha="center",
         va="center", fontsize=11)
frame_ax(ax2, "التصحيح: أبعدها عن الإطار")
ax2.add_patch(Rectangle((3.5, 6.0), 3, 1.1, facecolor="#333333"))
ax2.text(5, 3.2, ar("راحة داخل الإطار"), ha="center",
         va="center", fontsize=11)
frame_ax(ax3, "مساحة مماسة للإطار")
ax3.add_patch(Circle((5, 8.6), 1.35, facecolor="#666666"))
ax3.text(5, 4.5, ar("التماس يُقلق العين"), ha="center",
         va="center", fontsize=11)
frame_ax(ax4, "التصحيح: اترك فراغًا")
ax4.add_patch(Circle((5, 6.5), 1.35, facecolor="#666666"))
ax4.text(5, 3.0, ar("فراغ بين الشكل والإطار"), ha="center",
         va="center", fontsize=11)
ax5.set_xlim(0, 10)
ax5.set_ylim(0, 10)
ax5.set_aspect("equal")
ax5.axis("off")
ax5.plot([0.5, 4.2, 4.2, 0.5], [9.5, 9.5, 0.5, 0.5], color="black", lw=2)
ax5.plot([5.8, 9.5, 9.5, 5.8], [9.5, 9.5, 0.5, 0.5], color="black", lw=2)
ax5.plot([0.5, 9.5], [0.5, 0.5], color="black", lw=2)
ax5.annotate("", xy=(5, 9.4), xytext=(5, 7.2),
             arrowprops=dict(arrowstyle="->", color="#B00000", lw=2))
ax5.set_title(ar("إطار مكسور: الانتباه يهرب"), fontsize=11, pad=6)
frame_ax(ax6, "التصحيح: أغلق الإطار")
ax6.text(5, 5, ar("إطار مغلق\nيحبس الانتباه داخله"), ha="center",
         va="center", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig1-frame.png")

# ---------------------------------------------------------------- figure 2
# Attractive value: size, nearness, grouping, isolation and radiation.
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
fig.suptitle(ar("القيمة الجاذبة: ما الذي يجذب العين؟"), fontsize=15)
(ax1, ax2), (ax3, ax4) = axes
for ax in axes.flat:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
ax1.add_patch(Rectangle((1, 3), 2, 2, facecolor="#888888"))
ax1.add_patch(Rectangle((5.5, 1.5), 4, 4, facecolor="#222222"))
ax1.set_title(ar("الأكبر يجذب أكثر من الأصغر"), fontsize=11, pad=6)
ax2.add_patch(Rectangle((1.5, 4), 1.6, 1.6, facecolor="#444444"))
ax2.add_patch(Rectangle((3.6, 4), 1.6, 1.6, facecolor="#444444"))
ax2.add_patch(Rectangle((7.5, 4), 1.6, 1.6, facecolor="#444444"))
ax2.set_title(ar("القريبان معًا أقوى من البعيد وحده"), fontsize=11, pad=6)
for i in range(3):
    for j in range(3):
        ax3.add_patch(Rectangle((1 + i * 1.1, 6.5 - j * 1.1), 0.9, 0.9,
                                facecolor="#222222"))
ax3.add_patch(Polygon([(6.2, 3.5), (9.8, 3.5), (9.0, 6.5), (5.4, 6.5)],
                      closed=True, facecolor="#BBBBBB",
                      edgecolor="black"))
ax3.set_title(ar("تجمع الصغار يغلب مساحة الواحد"), fontsize=11, pad=6)
for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
    ax4.plot([5 + 1.6 * np.cos(ang), 5 + 3.6 * np.cos(ang)],
             [5 + 1.6 * np.sin(ang), 5 + 3.6 * np.sin(ang)],
             color="#999999", lw=1.5)
ax4.add_patch(Circle((5, 5), 1.1, facecolor="#B00000"))
ax4.set_title(ar("العزلة والإشعاع يجذبان"), fontsize=11, pad=6)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig2-attraction.png")

# ---------------------------------------------------------------- figure 3
# Transitions of line, proportion, form and value.
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
fig.suptitle(ar("الانتقالات: العين تُحمل ولا تتوقف"), fontsize=15)
(ax1, ax2), (ax3, ax4) = axes
for ax in axes.flat:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
xs = np.linspace(1, 9, 100)
for k in range(5):
    curve = 2.2 + k * 1.2 + 0.9 * np.sin(xs / 9 * np.pi) * (k / 4.0)
    ax1.plot(xs, curve, color="#333333", lw=1.5)
ax1.set_title(ar("انتقال الخط: من المستقيم إلى المنحني"), fontsize=11, pad=6)
for k in range(5):
    w = 0.7 + k * 0.45
    ax2.add_patch(Rectangle((1 + k * 1.7, 5 - w / 2), 1.2, w,
                            facecolor="#555555"))
ax2.set_title(ar("انتقال النسبة: مستطيلات تكبر تدريجًا"), fontsize=11, pad=6)
for k in range(5):
    cx = 1.6 + k * 1.7
    r = 0.75
    n = 4 + k * 14
    off = np.pi / 4 if n == 4 else 0.0
    th = np.linspace(0, 2 * np.pi, n, endpoint=False) + off
    ax3.add_patch(Polygon(np.c_[cx + r * np.cos(th), 5 + r * np.sin(th)],
                          closed=True, facecolor="#777777",
                          edgecolor="black"))
ax3.set_title(ar("انتقال الشكل: من المربع إلى الدائرة"), fontsize=11, pad=6)
for k in range(7):
    g = 0.92 - k * 0.13
    ax4.add_patch(Rectangle((0.7 + k * 1.3, 3), 1.2, 4,
                            facecolor=str(g), edgecolor="black", lw=0.5))
ax4.set_title(ar("انتقال القيمة: من الأبيض إلى الأسود"), fontsize=11, pad=6)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig3-transitions.png")

# ---------------------------------------------------------------- figure 4
# Centre of interest: contrast of form, radiation, moving line, value.
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
fig.suptitle(ar("مركز الاهتمام: أربع طرق للتمركز"), fontsize=15)
(ax1, ax2), (ax3, ax4) = axes
for ax in axes.flat:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")


def star(ax, x, y):
    ax.plot([x], [y], marker="*", markersize=26, color="#B00000",
            markeredgecolor="black", markeredgewidth=0.6)


for i in range(3):
    for j in range(3):
        if (i, j) != (1, 1):
            ax1.add_patch(Rectangle((1.2 + i * 2.7, 1.2 + j * 2.7), 2.0, 2.0,
                                    facecolor="#AAAAAA", edgecolor="black"))
ax1.add_patch(Circle((5, 5), 1.0, facecolor="#222222"))
star(ax1, 5, 5)
ax1.set_title(ar("بتضاد الشكل: الدائرة بين المربعات"), fontsize=11, pad=6)
for ang in np.linspace(0, 2 * np.pi, 16, endpoint=False):
    ax2.plot([5 + 1.3 * np.cos(ang), 5 + 4.2 * np.cos(ang)],
             [5 + 1.3 * np.sin(ang), 5 + 4.2 * np.sin(ang)],
             color="#777777", lw=1.4)
ax2.add_patch(Circle((5, 5), 0.9, facecolor="#222222"))
star(ax2, 5, 5)
ax2.set_title(ar("بإشعاع الخط: الخطوط تلتقي في المركز"), fontsize=11, pad=6)
t = np.linspace(0, 1, 100)
ax3.plot(1 + 8 * t, 8.5 - 6.5 * t + 1.5 * np.sin(t * np.pi), color="#333333",
         lw=2.5)
ax3.plot(1 + 8 * t, 2.0 + 1.0 * t, color="#999999", lw=1.2)
star(ax3, 9, 2.0)
ax3.set_title(ar("بخط متحرك: الاهتمام عند الطرف"), fontsize=11, pad=6)
ax4.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#EEEEEE"))
ax4.add_patch(Circle((5, 5), 1.6, facecolor="#111111"))
ax4.add_patch(Circle((2, 8), 0.7, facecolor="#999999"))
ax4.add_patch(Circle((8, 2), 0.7, facecolor="#999999"))
star(ax4, 5, 5)
ax4.set_title(ar("بتضاد القيمة: البقعة الداكنة وسط الفاتح"), fontsize=11, pad=6)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig4-centre.png")

# ---------------------------------------------------------------- figure 5
# Notan: scale of values, good distribution, bad distribution, interlacing.
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
fig.suptitle(ar("النوتان: توزيع القيم"), fontsize=15)
(ax1, ax2), (ax3, ax4) = axes
for ax in axes.flat:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
for k in range(7):
    g = 0.95 - k * 0.15
    ax1.add_patch(Rectangle((0.7 + k * 1.3, 3.5), 1.2, 3.5,
                            facecolor=str(g), edgecolor="black", lw=0.5))
ax1.set_title(ar("مقياس القيم: من الأبيض إلى الأسود"), fontsize=11, pad=6)
ax2.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#EEEEEE"))
ax2.add_patch(Rectangle((1, 5.5), 4.5, 3.5, facecolor="#111111"))
ax2.add_patch(Rectangle((6, 1.5), 2.5, 2.5, facecolor="#111111"))
ax2.add_patch(Rectangle((6.5, 6.5), 1.4, 1.4, facecolor="#111111"))
ax2.add_patch(Rectangle((1.5, 1.5), 2.2, 1.6, facecolor="#888888"))
ax2.add_patch(Rectangle((7.5, 4.5), 1.2, 1.2, facecolor="#888888"))
ax2.set_title(ar("توزيع جيد: كتل كبيرة ومتوسطة وصغيرة"), fontsize=11, pad=6)
ax3.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#FFFFFF"))
ax3.add_patch(Rectangle((1, 1), 8, 7.5, facecolor="#111111"))
ax3.add_patch(Rectangle((2, 8.8), 0.5, 0.5, facecolor="#FFFFFF"))
ax3.set_title(ar("توزيع سيئ: كتلة سوداء طاغية وبقايا بيضاء"), fontsize=11, pad=6)
ax4.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#DDDDDD"))
for i in range(4):
    for j in range(4):
        c = "#111111" if (i + j) % 2 == 0 else "#FFFFFF"
        ax4.add_patch(Rectangle((1 + i * 2.0, 1 + j * 2.0), 2.0, 2.0,
                                facecolor=c, edgecolor="#888888", lw=0.5))
ax4.add_patch(Rectangle((3.5, 3.5), 3, 3, facecolor="#888888",
                        edgecolor="black"))
ax4.set_title(ar("تشابك القيم الثلاث: أسود وأبيض ورمادي"), fontsize=11, pad=6)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig5-notan.png")

# ---------------------------------------------------------------- figure 6
# Harmony of colour: monochrome, vibration, key colour, fixing a spot.
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
fig.suptitle(ar("تناغم اللون: القيمة والصبغة والسطوع"), fontsize=15)
(ax1, ax2), (ax3, ax4) = axes
for ax in axes.flat:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
for k in range(6):
    g = 0.92 - k * 0.16
    ax1.add_patch(Rectangle((0.7 + k * 1.5, 3.5), 1.4, 3.5,
                            facecolor=str(g), edgecolor="black", lw=0.5))
ax1.set_title(ar("أحادي اللون: تغير القيمة وحده"), fontsize=11, pad=6)
warm = ["#C0392B", "#E67E22", "#D4A017"]
cold = ["#2471A3", "#1ABC9C", "#5D6D7E"]
for k, c in enumerate(warm + cold):
    ax2.add_patch(Rectangle((0.7 + k * 1.5, 3.5), 1.4, 3.5,
                            facecolor=c, edgecolor="black", lw=0.5))
ax2.set_title(ar("اهتزاز اللون: دافئ وبارد بقيمة واحدة"), fontsize=11, pad=6)
bars = [("بنفسجي مزرق", "#5B4BA6", 4.0), ("بنفسجي محمر", "#8E44AD", 3.0),
        ("برتقالي محمر", "#E65C2E", 2.0), ("أخضر باهت", "#7A9A6A", 5.0)]
y = 8.0
for name, c, w in bars:
    ax3.add_patch(Rectangle((1, y - 1.2), w, 1.2, facecolor=c,
                            edgecolor="black", lw=0.5))
    ax3.text(1 + w + 0.3, y - 0.6, ar(name), va="center", fontsize=10)
    y -= 1.7
ax3.set_title(ar("اللون المفتاح أحمر: مساحات متناسبة"), fontsize=11, pad=6)
ax4.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#C0392B"))
ax4.add_patch(Circle((5, 5), 3.0, facecolor="#E67E22"))
ax4.add_patch(Circle((5, 5), 2.0, facecolor="#8E44AD"))
ax4.add_patch(Circle((5, 5), 1.1, facecolor="#2E8B3A"))
ax4.set_title(ar("بقعة خضراء تحيط بها انتقالات فتنسجم"), fontsize=11, pad=6)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kettelle-fig6-colour.png")

print("OK: 6 figures")
