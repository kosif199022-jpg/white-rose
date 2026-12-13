#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parkhurst 1898 oil treatise demo for the Living Pen lesson.

Rebuilds the book procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson parkhurst-painter-in-oil.md):
  R6   permanent colours, warm and cool of each primary
  R20  values: seven-step scale, close values, absolute vs relative
  R29  glaze warms over light ground, scumble cools over dark ground
  R23  composition: one main mass, leverage balance, scale
  R37  three planes of light, aerial perspective ridges
  R40  procedure: sketch, study, ebauche, second and third painting

Run:  python3 parkhurst-painter-in-oil.py
Outputs (in this directory):
  parkhurst-fig1-palette.png
  parkhurst-fig2-values.png
  parkhurst-fig3-glaze-scumble.png
  parkhurst-fig4-composition.png
  parkhurst-fig5-planes.png
  parkhurst-fig6-procedure.png
"""
import os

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
    with open(path, "rb") as fh:
        head = fh.read(8)
    assert head == b"\x89PNG\r\n\x1a\n", name
    size = os.path.getsize(path)
    assert size > 5000, name
    print("OK", name, size, "bytes")
    return path


# ---------------------------------------------------------------- figure 1
# The permanent palette: two of each primary, one warm-leaning, one cool.
palette = [
    ("أحمر دافئ", "#C0392B"), ("أحمر بارد", "#8E2A5E"),
    ("أصفر دافئ", "#D68910"), ("أصفر بارد", "#B8B52A"),
    ("أزرق دافئ", "#1F618D"), ("أزرق بارد", "#2E86C1"),
    ("أبيض", "#F4F1EA"), ("أسود عاجي", "#1A1A1A"),
]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.set_xlim(0, 8)
ax.set_ylim(0, 3)
ax.axis("off")
ax.set_title(ar("اللوحة الثابتة: لونان من كل لون أولي — دافئ وبارد"), fontsize=15, pad=14)
for i, (name, hexv) in enumerate(palette):
    x = i % 4
    y = 1 if i < 4 else 0
    ax.add_patch(Rectangle((x * 2 + 0.2, y * 1.2 + 0.2), 1.6, 0.9,
                           facecolor=hexv, edgecolor="#333333", linewidth=1))
    ax.text(x * 2 + 1.0, y * 1.2 + 0.65, ar(name), ha="center", va="center",
            fontsize=12, color="white" if i in (0, 1, 4, 5, 7) else "#222222")
ax.text(4, 2.75, ar("الأحمر والأصفر والأزرق — كل واحد يميل نحو جاره"), ha="center", fontsize=11)
save(fig, "parkhurst-fig1-palette.png")

# ---------------------------------------------------------------- figure 2
# Values: a seven-step scale, then close values vs wide values.
fig, axes = plt.subplots(2, 1, figsize=(10, 5.2))
fig.suptitle(ar("القيم: سلّم من سبع درجات، والقيم المتقاربة أدق من المتباعدة"), fontsize=14)
steps = ["#FFFFFF", "#D9D9D9", "#B3B3B3", "#808080", "#595959", "#2E2E2E", "#000000"]
for i, c in enumerate(steps):
    axes[0].add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor="#333333"))
    axes[0].text(i + 0.5, 0.5, str(i + 1), ha="center", va="center", fontsize=13,
                 color="black" if i < 3 else "white")
axes[0].set_xlim(0, 7)
axes[0].set_ylim(0, 1)
axes[0].axis("off")
axes[0].set_title(ar("سلّم القيم السبع — من الأبيض إلى الأسود"), fontsize=12)
wide = ["#F2F2F2", "#BFBFBF", "#404040", "#0D0D0D"]
close = ["#E8E8E8", "#CFCFCF", "#B8B8B8", "#9E9E9E"]
for i, c in enumerate(wide):
    axes[1].add_patch(Rectangle((i, 0.55), 1, 0.45, facecolor=c, edgecolor="#333333"))
for i, c in enumerate(close):
    axes[1].add_patch(Rectangle((i, 0.0), 1, 0.45, facecolor=c, edgecolor="#333333"))
axes[1].set_xlim(0, 4)
axes[1].set_ylim(0, 1)
axes[1].axis("off")
axes[1].text(2, 0.78, ar("قيم متباعدة — تباين حاد"), ha="center", fontsize=11)
axes[1].text(2, 0.22, ar("قيم متقاربة — تمييز أدق"), ha="center", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "parkhurst-fig2-values.png")

# ---------------------------------------------------------------- figure 3
# Glaze vs scumble: the same thin pigment over a light and a dark ground.
fig, ax = plt.subplots(figsize=(10, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title(ar("الغليز والسكمبل: الطبقة الرقيقة نفسها فوق أرضية فاتحة وداكنة"), fontsize=14, pad=12)
tests = [
    ("مغرة صفراء", "#D2A24A", "#FFCF90", "#5A604B"),
    ("أسود عاجي", "#1A1A1A", "#AD917A", "#072335"),
    ("وردة جنون", "#C24A6B", "#F9A79E", "#53395A"),
]
for row, (name, thick, glaze, scumble) in enumerate(tests):
    y = 3.6 - row * 1.2
    ax.add_patch(Rectangle((0.3, y), 1.6, 0.9, facecolor=thick, edgecolor="#333333"))
    ax.text(1.1, y + 0.45, ar(name), ha="center", va="center", fontsize=11,
            color="white" if row in (1, 2) else "#222222")
    ax.add_patch(Rectangle((2.6, y), 1.6, 0.9, facecolor="#F4F1EA", edgecolor="#333333"))
    ax.add_patch(Rectangle((2.6, y), 1.6, 0.9, facecolor=glaze, edgecolor="none", alpha=0.85))
    ax.add_patch(Rectangle((4.9, y), 1.6, 0.9, facecolor="#1A1A1A", edgecolor="#333333"))
    ax.add_patch(Rectangle((4.9, y), 1.6, 0.9, facecolor=scumble, edgecolor="none", alpha=0.85))
    ax.text(7.2, y + 0.45, ar("سميك"), ha="left", va="center", fontsize=11)
ax.text(3.4, 4.6, ar("غليز فوق فاتح — أدفأ"), ha="center", fontsize=12)
ax.text(5.7, 4.6, ar("سكمبل فوق داكن — أبرد"), ha="center", fontsize=12)
ax.text(5.0, 0.15, ar("السميك وحده يضمن بقاء النغمة كما مزجتها"), ha="center", fontsize=11)
save(fig, "parkhurst-fig3-glaze-scumble.png")

# ---------------------------------------------------------------- figure 4
# Composition: one main mass balanced by small accents (leverage).
fig, ax = plt.subplots(figsize=(10, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title(ar("التكوين: كتلة رئيسية واحدة توازنها لمسات صغيرة — كالرافعة"), fontsize=14, pad=12)
ax.add_patch(Rectangle((0.5, 0.5), 9, 4, facecolor="#F7F3E8", edgecolor="#333333"))
ax.add_patch(Rectangle((1.0, 1.0), 4.5, 3.0, facecolor="#7A4A2B", edgecolor="#333333"))
ax.text(3.25, 2.5, ar("الكتلة الرئيسية"), ha="center", va="center", fontsize=13, color="white")
ax.add_patch(Circle((7.6, 3.4), 0.45, facecolor="#C0392B", edgecolor="#333333"))
ax.text(7.6, 3.4, ar("لمسة"), ha="center", va="center", fontsize=9, color="white")
ax.add_patch(Circle((8.3, 1.4), 0.3, facecolor="#1F618D", edgecolor="#333333"))
ax.add_patch(Rectangle((6.4, 1.0), 1.2, 0.5, facecolor="#D68910", edgecolor="#333333"))
ax.annotate("", xy=(5.5, 0.7), xytext=(1.0, 0.7),
             arrowprops=dict(arrowstyle="<->", color="#333333"))
ax.text(3.25, 0.25, ar("نقطة الارتكاز"), ha="center", fontsize=10)
ax.text(5.0, 4.6, ar("لا تحاول إبراز شيئين معًا — فكرة رئيسية واحدة"), ha="center", fontsize=11)
save(fig, "parkhurst-fig4-composition.png")

# ---------------------------------------------------------------- figure 5
# Three planes of light + aerial perspective ridges.
fig, axes = plt.subplots(1, 2, figsize=(10, 5.0))
fig.suptitle(ar("المنظر: المستويات الثلاثة للضوء، والمنظور الهوائي"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("المستويات الثلاثة"), fontsize=12)
ax.add_patch(Polygon([(1, 1), (9, 1), (9, 3), (1, 3)], closed=True,
                     facecolor="#F2C200", edgecolor="#333333"))
ax.text(5, 2, ar("أفقي — يأخذ الضوء كاملًا ظهرًا"), ha="center", va="center", fontsize=10)
ax.add_patch(Polygon([(1, 4), (2.5, 4), (2.5, 9), (1, 9)], closed=True,
                     facecolor="#5D6D7E", edgecolor="#333333"))
ax.text(1.75, 6.5, ar("عمودي"), ha="center", va="center", fontsize=10, rotation=90, color="white")
ax.add_patch(Polygon([(4, 4), (9, 4), (9, 6), (4, 8)], closed=True,
                     facecolor="#D68910", edgecolor="#333333"))
ax.text(6.5, 5.8, ar("مائل — بينهما"), ha="center", va="center", fontsize=10)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("البعد يقرّب الظلمات من الرمادي"), fontsize=12)
ax.add_patch(Polygon([(0, 0), (10, 0), (10, 3), (0, 3)], closed=True, facecolor="#1E5631"))
ax.add_patch(Polygon([(0, 3), (10, 3), (8, 5.5), (2, 5.5)], closed=True, facecolor="#2E6B4F"))
ax.add_patch(Polygon([(0, 5.5), (10, 5.5), (7, 7.5), (3, 7.5)], closed=True, facecolor="#6E7F80"))
ax.add_patch(Polygon([(0, 7.5), (10, 7.5), (10, 10), (0, 10)], closed=True, facecolor="#AEB6BF"))
ax.text(5, 1.5, ar("قريب — أخضر داكن"), ha="center", fontsize=10, color="white")
ax.text(5, 4.2, ar("أبعد — أخضر رمادي"), ha="center", fontsize=10, color="white")
ax.text(5, 6.5, ar("بعيد — رمادي أزرق"), ha="center", fontsize=10)
ax.text(5, 8.8, ar("السماء أفتح من كل ما تحتها"), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "parkhurst-fig5-planes.png")

# ---------------------------------------------------------------- figure 6
# Procedure in a picture: five stages in order.
stages = [
    ("1", "الاسكتش", "#F2C200"),
    ("2", "الدراسة", "#D68910"),
    ("3", "النقل والتربيع", "#C0392B"),
    ("4", "الطلاء الأول", "#1F618D"),
    ("5", "الطلاء الثاني والثالث", "#2E86C1"),
]
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4)
ax.axis("off")
ax.set_title(ar("مسار اللوحة: من الفكرة إلى الإنهاء — لا تنهِ جزءًا قبل الكل"), fontsize=14, pad=12)
for i, (num, name, color) in enumerate(stages):
    x = 0.3 + i * 1.95
    ax.add_patch(Rectangle((x, 1.4), 1.7, 1.4, facecolor=color, edgecolor="#333333"))
    ax.text(x + 0.85, 2.35, num, ha="center", va="center", fontsize=16, color="white")
    ax.text(x + 0.85, 1.75, ar(name), ha="center", va="center", fontsize=11, color="white")
    if i < 4:
        ax.annotate("", xy=(x + 1.95, 2.1), xytext=(x + 1.7, 2.1),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
ax.text(5, 0.7, ar("اسكتشات تكوين ثم دراسات من الطبيعة ثم نقل ثم طلاء"), ha="center", fontsize=11)
ax.text(5, 0.25, ar("التصحيح بالكشط وإعادة الرسم في أي مرحلة"), ha="center", fontsize=11)
save(fig, "parkhurst-fig6-procedure.png")

print("Parkhurst demo: 6 figures written and verified. Exit 0.")
