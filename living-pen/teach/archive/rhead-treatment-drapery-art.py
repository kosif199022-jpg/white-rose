#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rhead, drapery book (1904) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson rhead-treatment-drapery-art.md):
  R4  two-point suspension: fan radiation and festoons
  R6  five tones of light and shade
  R10 four materials: soft silk, hard silk, felt, muslin
  R13 primary and secondary points of support
  R20 seated figures: knees as supports, festoon between
  R23 sleeve folds radiate from the elbow bend
  R37 wind: diagonal undulations, horizontal at speed
  R38 sections: grooves matter as much as ridges
  R39 pattern is broken and enriched by the folds

Run:  python3 rhead-treatment-drapery-art.py
Outputs (in this directory):
  rhead-fig1-two-points.png
  rhead-fig2-five-tones.png
  rhead-fig3-materials.png
  rhead-fig4-supports.png
  rhead-fig5-sleeve-wind.png
  rhead-fig6-sections-pattern.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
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


INK = "#222222"
MID = "#6b6b6b"
LIGHT = "#d9d9d9"

# ---------------------------------------------------------------- figure 1
# Drapery suspended from two points: folds radiate fan-like, festoons form.
fig, ax = plt.subplots(figsize=(10, 7))
fig.suptitle(ar("التعليق من نقطتين: إشعاع مروحي وفستونات"), fontsize=15)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.plot([1.5, 8.5], [9, 9], color=INK, lw=3)
for x in (1.5, 8.5):
    ax.add_patch(Circle((x, 9), 0.28, facecolor="black", edgecolor="black"))
ax.text(1.5, 9.6, ar("نقطة دعم"), ha="center", fontsize=11)
ax.text(8.5, 9.6, ar("نقطة دعم"), ha="center", fontsize=11)
# radiating fold lines from both supports
for t in np.linspace(0.12, 0.88, 9):
    x0 = 1.5 + t * 7.0
    ax.plot([1.5, x0], [9, 6.4 - 1.1 * np.sin(np.pi * t)], color=MID, lw=1.2)
    ax.plot([8.5, x0], [9, 6.4 - 1.1 * np.sin(np.pi * t)], color=MID, lw=1.2)
# festoon edge (sagging hem)
xs = np.linspace(1.5, 8.5, 200)
ys = 6.2 - 1.6 * np.sin(np.pi * (xs - 1.5) / 7.0) ** 0.8
ax.plot(xs, ys, color=INK, lw=2)
ax.fill_between(xs, ys, 1.2, color="#e8e2d4", alpha=0.9, zorder=0)
for t in np.linspace(0.1, 0.9, 8):
    x0 = 1.5 + t * 7.0
    y0 = 6.2 - 1.6 * np.sin(np.pi * t) ** 0.8
    ax.plot([x0, x0 + 0.25 * np.sin(4 * t)], [y0, 1.4], color=MID, lw=1)
ax.text(5, 3.6, ar("الطيات تشع من نقطتي الدعم\nوتشكل فستونات تذوب في الكتلة"),
        ha="center", fontsize=11)
ax.text(5, 0.5, ar("كل طية: قمة وقاعدة وأخدود بينها وبين جارتها"),
        ha="center", fontsize=11)
save(fig, "rhead-fig1-two-points.png")

# ---------------------------------------------------------------- figure 2
# Five tones across a fold profile: ridge, valley, reflected and cast light.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.5))
fig.suptitle(ar("درجات النور والظل الخمس على مقطع طية"), fontsize=15)
ax1.set_title(ar("المقطع الجانبي: القمم والوديان"), fontsize=12)
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis("off")
xs = np.linspace(0, 10, 400)
ys = 5 + 3.2 * np.sin(xs * 1.9) * np.exp(-0.06 * xs)
ax1.fill_between(xs, ys, 0.5, color="#cfcfcf", alpha=0.6)
ax1.plot(xs, ys, color=INK, lw=2)
for i, x in enumerate([1.0, 4.3, 7.6]):
    ax1.annotate("", xy=(x, 5 + 3.2 * np.sin(x * 1.9) * np.exp(-0.06 * x)),
                 xytext=(x, 9.3),
                 arrowprops=dict(arrowstyle="->", color=INK))
    ax1.text(x, 9.5, ar("قمة"), ha="center", fontsize=10)
ax1.text(2.6, 1.6, ar("واد"), ha="center", fontsize=10)
ax1.text(5.9, 2.2, ar("واد"), ha="center", fontsize=10)
ax1.text(5, 0.6, ar("القمة الأولى أعلى إسقاطا ثم تتناقص القمم"),
         ha="center", fontsize=10)
tones = [("نور عال", "#f5f5f5"), ("نصف لون", "#bdbdbd"),
         ("ظل عميق", "#4a4a4a"), ("نور منعكس", "#8a8a8a"),
         ("ظل ساقط", "#1c1c1c")]
ax2.set_title(ar("الدرجات الخمس"), fontsize=12)
ax2.set_xlim(0, 5); ax2.set_ylim(0, 10); ax2.axis("off")
for i, (name, c) in enumerate(tones):
    y = 8.4 - i * 1.7
    ax2.add_patch(Rectangle((0.6, y - 0.6), 1.6, 1.2, facecolor=c,
                            edgecolor=INK, lw=1))
    ax2.text(2.5, y, ar(name), va="center", fontsize=11)
ax2.text(2.5, 0.3, ar("أقوى الظلام في الظل الساقط لا في الظل العميق"),
         ha="center", fontsize=10)
save(fig, "rhead-fig2-five-tones.png")

# ---------------------------------------------------------------- figure 3
# Four materials: soft silk round, hard silk sharp, felt square, muslin creasy.
fig, axes = plt.subplots(1, 4, figsize=(13, 6.5))
fig.suptitle(ar("عيون الطيات تختلف باختلاف المادة"), fontsize=15)
xs = np.linspace(0, 10, 300)
specs = [
    ("حرير ناعم", 2.6, 1.5, "مستديرة\nمتصلة متموجة", "#e9d8e8"),
    ("حرير قاس", 3.0, 3.4, "حادة\nتنكسر فجأة", "#d8e2f0"),
    ("صوف ثقيل", 2.2, 0.8, "كبيرة بسيطة\nمربعة العيون", "#e8ddc8"),
    ("موسلين", 1.1, 6.0, "مجعدة\nمتكسرة", "#dcead8"),
]
for ax, (name, amp, freq, note, bg) in zip(axes, specs):
    ys = 5 + amp * np.sin(xs * freq * 0.6)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(ar(name), fontsize=12)
    ax.fill_between(xs, ys, 0.5, color=bg, alpha=0.9)
    ax.plot(xs, ys, color=INK, lw=2)
    ax.plot(xs, ys - 0.9, color=MID, lw=1)
    ax.text(5, 8.8, ar(note), ha="center", fontsize=10)
fig.text(0.5, 0.02, ar("المخمل أغنى المواد وأليقها بأصحاب المقام"),
         ha="center", fontsize=11)
save(fig, "rhead-fig3-materials.png")

# ---------------------------------------------------------------- figure 4
# Points of support on a standing figure; seated figure festoon.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 7))
fig.suptitle(ar("نقاط الدعم على الجسد الواقف والجالس"), fontsize=15)
ax1.set_title(ar("واقف: الدعم الأولي والثانوي"), fontsize=12)
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis("off")
ax1.add_patch(Circle((5, 8.8), 0.7, facecolor="#f2e6cf", edgecolor=INK, lw=1.5))
body = Polygon([(4.2, 8.1), (5.8, 8.1), (6.2, 5.2), (5.6, 2.0),
                (5.9, 0.4), (5.2, 0.4), (4.9, 2.0), (4.4, 5.2)],
               closed=True, facecolor="#f2e6cf", edgecolor=INK, lw=1.5)
ax1.add_patch(body)
supports = [(5, 8.1, "كتف"), (4.35, 6.6, "صدر"), (5.9, 5.4, "ورك"),
            (5.7, 3.4, "فخذ"), (5.85, 1.2, "ركبة")]
for x, y, name in supports:
    ax1.add_patch(Circle((x, y), 0.22, facecolor="black", edgecolor="black"))
    ax1.text(x + 1.6, y, ar(name), va="center", fontsize=10)
for x, y, _ in supports:
    for dx in np.linspace(-1.6, 1.6, 5):
        ax1.plot([x, x + dx], [y, 0.6], color=MID, lw=0.8)
ax1.text(5, 9.7, "", ha="center")
ax2.set_title(ar("جالس: الركبتان نقطتا الدعم"), fontsize=12)
ax2.set_xlim(0, 10); ax2.set_ylim(0, 10); ax2.axis("off")
for x in (2.5, 7.5):
    ax2.add_patch(Circle((x, 7.6), 0.55, facecolor="black", edgecolor="black"))
    ax2.text(x, 8.5, ar("ركبة"), ha="center", fontsize=11)
xs = np.linspace(2.5, 7.5, 200)
ys = 7.4 - 1.8 * np.sin(np.pi * (xs - 2.5) / 5.0)
ax2.plot(xs, ys, color=INK, lw=2)
ax2.fill_between(xs, ys, 1.0, color="#e8e2d4", alpha=0.9, zorder=0)
for t in np.linspace(0.1, 0.9, 7):
    x0 = 2.5 + t * 5.0
    y0 = 7.4 - 1.8 * np.sin(np.pi * t)
    ax2.plot([x0, x0], [y0, 1.2], color=MID, lw=1)
ax2.text(5, 3.2, ar("فستونات منتظمة بين الركبتين\nوالطيات تسقط عموديا منهما"),
         ha="center", fontsize=11)
save(fig, "rhead-fig4-supports.png")

# ---------------------------------------------------------------- figure 5
# Sleeve folds radiate from the elbow; wind turns folds diagonal, then flat.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.5))
fig.suptitle(ar("الكم والريح: إشعاع المرفق وتموج الهواء"), fontsize=15)
ax1.set_title(ar("طيات الكم من ثنية المرفق"), fontsize=12)
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis("off")
ax1.plot([2, 5, 8.5], [8, 5, 7], color=INK, lw=3)
ax1.add_patch(Circle((5, 5), 0.3, facecolor="black", edgecolor="black"))
ax1.text(5, 4.2, ar("المرفق"), ha="center", fontsize=11)
for a in np.linspace(-70, 70, 9):
    r = np.deg2rad(a)
    ax1.plot([5, 5 + 3.6 * np.cos(r - 0.5)], [5, 5 + 3.6 * np.sin(r - 0.5)],
             color=MID, lw=1)
ax1.text(2, 8.7, ar("الكتف"), ha="center", fontsize=10)
ax1.text(8.5, 7.7, ar("المعصم"), ha="center", fontsize=10)
ax1.text(5, 1.2, ar("الذراع المرفوعة: طية رئيسة\nتعبر من الإبط إلى الساعد"),
         ha="center", fontsize=10)
ax2.set_title(ar("الريح: مائل ثم أفقي"), fontsize=12)
ax2.set_xlim(0, 10); ax2.set_ylim(0, 10); ax2.axis("off")
xs = np.linspace(0.5, 9.5, 300)
ax2.plot(xs, 7.5 + 0.7 * np.sin(xs * 1.4), color=INK, lw=2)
ax2.text(5, 8.8, ar("ريح معتدلة: تموجات مائلة"), ha="center", fontsize=10)
ax2.plot(xs, 4.5 + 0.25 * np.sin(xs * 2.2), color=INK, lw=2)
ax2.text(5, 5.6, ar("ريح عنيفة: تموجات أفقية"), ha="center", fontsize=10)
ax2.plot(xs, 2.0 + 0.1 * np.sin(xs * 3.0), color=INK, lw=2)
ax2.text(5, 0.8, ar("الحركة السريعة تجعل الطيات أفقية"), ha="center",
         fontsize=10)
save(fig, "rhead-fig5-sleeve-wind.png")

# ---------------------------------------------------------------- figure 6
# Sections: cordlike Greek relief vs square; diaper pattern broken by folds.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.5))
fig.suptitle(ar("المقاطع والنقش: الأخدود والطية يكسران النمط"), fontsize=15)
ax1.set_title(ar("مقطعان: مستدير ومربع"), fontsize=12)
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis("off")
xs = np.linspace(0.5, 9.5, 300)
ax1.plot(xs, 7.5 + 1.1 * np.sin(xs * 1.6), color=INK, lw=2)
ax1.fill_between(xs, 7.5 + 1.1 * np.sin(xs * 1.6), 6.0,
                 color="#d8e2f0", alpha=0.8)
ax1.text(5, 9.2, ar("نقش بارز إغريقي: حبلي مستدير"), ha="center", fontsize=10)
ys2 = 3.5 + 1.1 * np.sign(np.sin(xs * 1.6)) * 0.9
ax1.plot(xs, ys2, color=INK, lw=2)
ax1.fill_between(xs, ys2, 1.6, color="#e8ddc8", alpha=0.8)
ax1.text(5, 5.2, ar("مقطع مربع أكبر وأصلب"), ha="center", fontsize=10)
ax1.text(5, 0.7, ar("اعتن بالأخاديد والقمم تعتني بنفسها"),
         ha="center", fontsize=10)
ax2.set_title(ar("نمط النقاط يتكسر بالطيات"), fontsize=12)
ax2.set_xlim(0, 10); ax2.set_ylim(0, 10); ax2.axis("off")
for gx in np.linspace(1, 9, 5):
    ax2.plot([gx, gx], [1, 9], color=MID, lw=1)
for gy in np.linspace(1.5, 8.5, 8):
    for gx in np.linspace(1, 9, 9):
        wob = 0.35 * np.sin(gy * 1.2 + gx)
        ax2.add_patch(Circle((gx + wob, gy), 0.18, facecolor=INK,
                             edgecolor="none"))
ax2.text(5, 0.5, ar("النمط المسطح ممل؛ الطيات تمنحه التنوع"),
         ha="center", fontsize=10)
save(fig, "rhead-fig6-sections-pattern.png")

print("done: 6 figures")
