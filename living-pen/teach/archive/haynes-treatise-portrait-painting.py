#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Haynes, A Treatise on Portrait Painting from Life (1887) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson haynes-treatise-portrait-painting.md):
  R1  head is eight eyes high, halved by the eye line; one eye between eyes
  R2  begin in masses: highest lights down to deepest shadows, nose shadow darkest
  R3  first stage in monochrome, solid and cool, so warm glazes finish rich
  R4  four stages: monochrome, dead colour, second colouring, re-touching, finish
  R5  palette of few colours; flesh lights and common brown are the basis
  R6  light at forty-five degrees develops most heads well
  R7  centre of the face warmest, cooler tints at the sides
  R8  light colours come forward, dark cool colours retire
  R9  only one brightest part in a picture; all other lights subdued from it
  R10 glazing transparent over opaque gives luminous colour
  R11 reflected light relieves the shaded edge of every feature
  R12 know when to stop; check the work in a mirror

All labels are Arabic, shaped with arabic_reshaper + python-bidi and
rendered in Noto Sans Arabic via the font.family list.

Run:  python3 haynes-treatise-portrait-painting.py
Outputs (in this directory):
  haynes-treatise-portrait-painting_fig1_proportions.png
  haynes-treatise-portrait-painting_fig2_stages.png
  haynes-treatise-portrait-painting_fig3_palette.png
  haynes-treatise-portrait-painting_fig4_light.png
  haynes-treatise-portrait-painting_fig5_flesh.png
  haynes-treatise-portrait-painting_fig6_advance_retire.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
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


PREFIX = "haynes-treatise-portrait-painting"

# ---------------------------------------------------------------- figure 1
# Head proportions: eight eyes top to chin, halved by the eye line.
fig, ax = plt.subplots(figsize=(10, 7.2))
fig.suptitle(ar("نسب الرأس ثماني عيون من القمة إلى الذقن"), fontsize=15)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")

# Head outline: ellipse, top y=9, chin y=1 (8 eye-units tall, 1 unit = 1).
head = Ellipse((4.0, 5.0), 5.0, 8.0, facecolor="#F5D9B8",
               edgecolor="#8A5A2B", lw=2)
ax.add_patch(head)
# Eye line at the half (y=5), nose tip, lips, chin.
levels = [
    (9.0, "قمة الرأس"),
    (5.0, "خط العينين نصف الرأس"),
    (3.375, "طرف الأنف"),
    (2.5, "وسط الشفتين"),
    (1.0, "الذقن"),
]
for y, label in levels:
    ax.plot([1.5, 6.5], [y, y], color="#8A5A2B", lw=1, ls="--")
    ax.text(6.8, y, ar(label), ha="left", va="center", fontsize=11)
# Eyes: two small ellipses on the eye line, one eye-width apart.
for cx in (3.1, 4.9):
    ax.add_patch(Ellipse((cx, 5.0), 1.0, 0.45, facecolor="white",
                         edgecolor="#333333", lw=1.2))
    ax.add_patch(Circle((cx, 5.0), 0.13, facecolor="#333333"))
ax.text(4.0, 4.35, ar("عين بين العينين"), ha="center", va="center",
        fontsize=9, color="#333333")
# Ruler on the left: eight eye-units.
for i in range(9):
    y = 1.0 + i
    ax.plot([0.6, 1.0], [y, y], color="#333333", lw=1.2)
    ax.text(0.45, y, str(i), ha="right", va="center", fontsize=9)
ax.text(0.45, 9.6, ar("عيون"), ha="right", va="center", fontsize=10)
ax.text(4.0, 0.25, ar("العين نحو بوصة والرأس نحو ثماني بوصات ونصف"),
        ha="center", fontsize=11)
save(fig, PREFIX + "_fig1_proportions.png")

# ---------------------------------------------------------------- figure 2
# The four painting stages, from monochrome to finish.
stages = [
    ("المرحلة الأولى", "أحادي اللون", "#C9C9C9",
     "أسود وأبيض أو بني وأبيض أساسا صلبا باردا"),
    ("المرحلة الثانية", "التلوين الأول", "#D8C9A8",
     "لون ميت أبرد مما يلزم عند النهاية"),
    ("المرحلة الثالثة", "التلوين الثاني", "#E8B98A",
     "قوة أعم وخط أدق وتعبير وطبع أوضح"),
    ("المرحلة الرابعة", "إعادة اللمس", "#E09A6A",
     "لمسات نصف معتمة تغني الوردي والظلال"),
    ("النهاية", "التزجيج", "#C96A3B",
     "ألوان شفافة فوق المعتم ونقاط النور الأخيرة"),
]
fig, ax = plt.subplots(figsize=(10, 7.2))
fig.suptitle(ar("مراحل رسم البورتريه من الحياة"), fontsize=15)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for i, (stage, name, color, note) in enumerate(stages):
    y = 8.6 - i * 1.7
    ax.add_patch(Rectangle((0.6, y - 0.55), 3.4, 1.1, facecolor=color,
                           edgecolor="#333333", lw=1))
    ax.text(2.3, y + 0.28, ar(stage), ha="center", va="center",
            fontsize=11, weight="bold")
    ax.text(2.3, y - 0.28, ar(name), ha="center", va="center", fontsize=10)
    ax.text(4.4, y, ar(note), ha="left", va="center", fontsize=10)
    if i < len(stages) - 1:
        ax.annotate("", xy=(2.3, y - 1.05), xytext=(2.3, y - 0.62),
                    arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
ax.text(5.0, 0.4, ar("يجف الرأس أياما بين المرحلة الأولى والتلوين"),
        ha="center", fontsize=11)
save(fig, PREFIX + "_fig2_stages.png")

# ---------------------------------------------------------------- figure 3
# The palette: flesh lights, common brown, and the short colour list.
swatches = [
    ("أبيض رقائقي", "#F4F4EE"),
    ("أصفر مغرة", "#D9A441"),
    ("سيينا خام", "#B0703A"),
    ("سيينا محروقة", "#8F3B1F"),
    ("أحمر هندي", "#8E3B2F"),
    ("قرمزي ليك", "#A4133C"),
    ("زنجفر", "#D9381E"),
    ("أزرق أنتويرب", "#2F5D8A"),
    ("أسود عاجي", "#262626"),
    ("بيتومين", "#3A2A1A"),
    ("أصفر نابولي", "#E8C86A"),
    ("أحمر فاتح", "#C25A3C"),
]
fig, ax = plt.subplots(figsize=(10, 7.2))
fig.suptitle(ar("لوحة هاينز ألوان قليلة تكفي كل شيء"), fontsize=15)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for i, (name, color) in enumerate(swatches):
    col = i % 4
    row = i // 4
    x = 0.6 + col * 2.4
    y = 8.4 - row * 1.9
    ax.add_patch(Rectangle((x, y - 0.6), 2.0, 1.2, facecolor=color,
                           edgecolor="#333333", lw=1))
    ax.text(x + 1.0, y - 0.95, ar(name), ha="center", va="top", fontsize=10)
# The two working mixtures, wide bars at the bottom.
ax.add_patch(Rectangle((0.6, 1.9), 8.8, 0.7, facecolor="#F2D3AC",
                       edgecolor="#333333", lw=1))
ax.text(5.0, 2.25, ar("أنوار اللحم أبيض وأصفر مغرة وقليل من الليك"),
        ha="center", va="center", fontsize=11)
ax.add_patch(Rectangle((0.6, 1.0), 8.8, 0.7, facecolor="#6B4A35",
                       edgecolor="#333333", lw=1))
ax.text(5.0, 1.35, ar("البني المشترك أسود عاجي وسيينا محروقة"),
        ha="center", va="center", fontsize=11, color="white")
ax.text(5.0, 0.45, ar("بالأبيض يمينا نحو النور وبالظلال يسارا"),
        ha="center", fontsize=10)
save(fig, PREFIX + "_fig3_palette.png")

# ---------------------------------------------------------------- figure 4
# Light direction: forty-five degrees is best; vertical light is worst.
fig, axes = plt.subplots(1, 3, figsize=(12, 6.4))
fig.suptitle(ar("اتجاه الضوء يصنع الوجه أو يفسده"), fontsize=15)
cases = [
    ("خمس وأربعون درجة", "جيد", "#2E8B3A",
     "الضوء من أعلى الجانب بزاوية خمس وأربعين درجة"),
    ("ضوء عمودي", "سيئ", "#B03030",
     "ثريا غاز فوق الرأس تجعل التجاويف ظلا والخطوط قاسية"),
    ("ضوء أمامي منتشر", "جيد", "#2E8B3A",
     "من الأمام وعلى بعد يجعل الوجه أصغر سنا وألطف"),
]
for ax, (title, verdict, vcolor, note) in zip(axes, cases):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(ar(title), fontsize=12)
    ax.add_patch(Circle((5, 5.5), 3.0, facecolor="#F5D9B8",
                        edgecolor="#8A5A2B", lw=2))
    ax.add_patch(Circle((3.9, 6.0), 0.45, facecolor="#333333"))
    ax.add_patch(Circle((6.1, 6.0), 0.45, facecolor="#333333"))
    ax.plot([4.2, 5.8], [4.6, 4.6], color="#8A5A2B", lw=1.5)
    if title == "خمس وأربعون درجة":
        ax.annotate("", xy=(7.2, 7.2), xytext=(9.5, 9.5),
                    arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2.5))
        ax.add_patch(Polygon([(6.4, 7.6), (7.6, 6.4), (7.2, 5.2)],
                             closed=True, facecolor="#8A5A2B", alpha=0.45))
    elif title == "ضوء عمودي":
        ax.annotate("", xy=(5, 8.2), xytext=(5, 9.8),
                    arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2.5))
        ax.add_patch(Ellipse((5, 2.9), 3.0, 0.7, facecolor="#8A5A2B",
                             alpha=0.45))
        ax.add_patch(Ellipse((5, 6.8), 2.0, 0.8, facecolor="#8A5A2B",
                             alpha=0.45))
    else:
        ax.annotate("", xy=(5, 8.2), xytext=(2.5, 9.8),
                    arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2))
        ax.annotate("", xy=(5, 8.2), xytext=(5, 9.8),
                    arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2))
        ax.annotate("", xy=(5, 8.2), xytext=(7.5, 9.8),
                    arrowprops=dict(arrowstyle="->", color="#E8A020", lw=2))
    ax.text(5, 1.9, ar(verdict), ha="center", fontsize=13,
            color=vcolor, weight="bold")
    ax.text(5, 0.9, ar(note), ha="center", va="top", fontsize=9, wrap=True)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, PREFIX + "_fig4_light.png")

# ---------------------------------------------------------------- figure 5
# Flesh tints across the face: warm centre, cool sides, greenish by shade.
fig, ax = plt.subplots(figsize=(10, 7.2))
fig.suptitle(ar("ترتيب ألوان اللحم عبر الوجه"), fontsize=15)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# Gradient strip built from many thin vertical bands.
n = 200
xs = np.linspace(0.6, 9.4, n)
# Colour ramp: dark warm shade, greenish grey, bluey grey, pinky grey,
# pale orange, yellowish white light, then mirrored.
ramp = [
    (0.00, (0.45, 0.25, 0.15)),
    (0.12, (0.45, 0.42, 0.35)),
    (0.24, (0.55, 0.60, 0.62)),
    (0.36, (0.78, 0.62, 0.62)),
    (0.46, (0.90, 0.66, 0.42)),
    (0.50, (0.98, 0.90, 0.78)),
    (0.54, (0.90, 0.66, 0.42)),
    (0.64, (0.78, 0.62, 0.62)),
    (0.76, (0.55, 0.60, 0.62)),
    (0.88, (0.45, 0.42, 0.35)),
    (1.00, (0.45, 0.25, 0.15)),
]
for i in range(n - 1):
    t = i / (n - 1)
    for j in range(len(ramp) - 1):
        t0, c0 = ramp[j]
        t1, c1 = ramp[j + 1]
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            c = tuple(c0[k] + f * (c1[k] - c0[k]) for k in range(3))
            break
    ax.add_patch(Rectangle((xs[i], 5.2), xs[i + 1] - xs[i], 2.6,
                           facecolor=c, edgecolor="none"))
ax.add_patch(Rectangle((0.6, 5.2), 8.8, 2.6, facecolor="none",
                       edgecolor="#333333", lw=1.5))
zones = [
    (1.1, "ظل دافئ غني"),
    (2.4, "رمادي مخضر"),
    (3.6, "رمادي مزرق"),
    (6.6, "برتقالي باهت"),
    (8.0, "رمادي مخضر"),
    (8.9, "ظل دافئ غني"),
]
for x, label in zones:
    ax.plot([x, x], [5.2, 4.7], color="#333333", lw=1)
    ax.text(x, 4.4, ar(label), ha="center", va="top", fontsize=9,
            rotation=35)
ax.text(5.0, 8.65, ar("نور أبيض مصفر"), ha="center", fontsize=9)
ax.plot([5.0, 5.0], [8.5, 7.9], color="#333333", lw=1)
ax.text(3.9, 8.35, ar("رمادي وردي"), ha="center", fontsize=9)
ax.plot([4.15, 4.6], [8.2, 7.9], color="#333333", lw=1)
ax.text(5.0, 9.2, ar("وسط الوجه أدفأ ما فيه والأطراف أبرد"),
        ha="center", fontsize=12)
ax.text(5.0, 2.5, ar("الرمادي الأخضر بجانب الظل الداكن يجعل اللحم نظيفا"),
        ha="center", fontsize=11)
ax.text(5.0, 1.8, ar("لا رمادي بارد في الأنوار أبدا وإلا اتسخ اللون"),
        ha="center", fontsize=11)
ax.text(5.0, 0.9, ar("في البشرة الشقراء لا لون موجب إلا قليل قرب النور ونصف النور"),
        ha="center", fontsize=10)
save(fig, PREFIX + "_fig5_flesh.png")

# ---------------------------------------------------------------- figure 6
# Advancing and retiring colours, and the one brightest part.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("ألوان تتقدم وألوان تنسحب"), fontsize=15)
forward = [("أبيض", "#F4F4EE"), ("أصفر", "#F2C200"),
           ("أحمر", "#C03028"), ("أحمر وردي", "#D06070")]
retire = [("رمادي", "#8A8A8A"), ("أخضر", "#4A7A4A"),
          ("بني", "#6B4A35"), ("أسود", "#262626")]
ax = axes[0]
ax.set_title(ar("تتقدم إلى الأمام"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for i, (name, color) in enumerate(forward):
    y = 8.2 - i * 1.7
    ax.add_patch(Rectangle((2.5, y - 0.6), 5.0, 1.2, facecolor=color,
                           edgecolor="#333333", lw=1))
    ax.text(5.0, y, ar(name), ha="center", va="center", fontsize=11)
ax.annotate("", xy=(5, 1.3), xytext=(5, 0.4),
            arrowprops=dict(arrowstyle="->", color="#333333", lw=2))
ax.text(5, 0.1, ar("توضع على الشكل والملحقات الأمامية"),
        ha="center", va="top", fontsize=9)
ax = axes[1]
ax.set_title(ar("تنسحب إلى الخلف"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for i, (name, color) in enumerate(retire):
    y = 8.2 - i * 1.7
    ax.add_patch(Rectangle((2.5, y - 0.6), 5.0, 1.2, facecolor=color,
                           edgecolor="#333333", lw=1))
    ax.text(5.0, y, ar(name), ha="center", va="center", fontsize=11,
            color="white" if name in ("بني", "أسود") else "black")
ax.annotate("", xy=(5, 0.4), xytext=(5, 1.3),
            arrowprops=dict(arrowstyle="->", color="#333333", lw=2))
ax.text(5, 0.1, ar("توضع في الخلفية بتضاد أخف"),
        ha="center", va="top", fontsize=9)
fig.text(0.5, 0.02, ar("الخلفية تكرر ألوان المقدمة بدرجة أقل"),
         ha="center", fontsize=11)
fig.tight_layout(rect=[0, 0.05, 1, 0.92])
save(fig, PREFIX + "_fig6_advance_retire.png")

print("demo done")
