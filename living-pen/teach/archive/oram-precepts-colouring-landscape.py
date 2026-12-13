#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oram, Precepts and observations on the art of colouring in landscape
painting (1810), ed. Charles Clarke - executable demo for the Living
Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson oram-precepts-colouring-landscape.md):
  R1  three governors of colouring: privation of light, distance, medium
  R2  sky: blue darkest overhead, degrading to the horizon
  R3  evening sky: five aether tints, sunny horizon, clouds by height
  R4  scale of gradation: keeping reds far, earths near
  R5  sea painted in bands from the horizon forward
  R6  palette: seven divisions, four rows by inclination to the light
  R7  trees: round and swelling, lightest in the middle, purple shades
  R8  dispatch: keep the first conception, lay in boldly, finish fast

Run:  python3 oram-precepts-colouring-landscape.py
Outputs (in this directory):
  oram-fig1-gradation.png
  oram-fig2-evening-sky.png
  oram-fig3-aerial.png
  oram-fig4-sea.png
  oram-fig5-palette.png
  oram-fig6-tree.png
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


# ---------------------------------------------------------------- figure 1
# Scale of gradation (Ch. IX): shadows and lights from the farthest
# distance down to the foreground. Far = keeping reds, near = earths.
shadow_steps = [
    ("بحيرة", "#8E4A6B"),
    ("أحمر هندي", "#A63A2E"),
    ("أحمر بندقي", "#B03A28"),
    ("أحمر فاتح", "#C05A3C"),
    ("أحمر بني", "#8A3B2A"),
    ("سيينا محروقة", "#A0522D"),
    ("أمبر محروق", "#6B3A1F"),
]
light_steps = [
    ("أحمر بندقي", "#B03A28"),
    ("أحمر فاتح", "#C05A3C"),
    ("أحمر بني", "#8A3B2A"),
    ("سيينا محروقة", "#A0522D"),
    ("سيينا خام", "#C08A3E"),
    ("مغرة محروقة", "#C68A2E"),
    ("أمبر خام", "#7A5A28"),
    ("مقدمة: أصفر نابولي", "#E8C84A"),
]

fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("سلم التدرج: من أبعد مسافة إلى المقدمة"), fontsize=16)
for ax, steps, title in (
    (axes[0], shadow_steps, "ظلال الأجسام"),
    (axes[1], light_steps, "أنوار الأجسام"),
):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)
    for i, (name, colour) in enumerate(steps):
        y = 8 - i
        ax.add_patch(Rectangle((1, y - 0.42), 6, 0.84, facecolor=colour,
                               edgecolor="white", linewidth=1))
        ax.text(7.3, y, ar(name), fontsize=11, va="center", ha="left")
        ax.text(0.95, y, ar("الأبعد" if i == 0 else ("المقدمة" if i == 7 else "")),
                fontsize=10, va="center", ha="right", color="#555555")
save(fig, "oram-fig1-gradation.png")

# ---------------------------------------------------------------- figure 2
# Evening sky about six o'clock in May (Ch. V): five aether tints
# rising from the horizon, sunny horizon lights, clouds by height.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("سماء المساء: خمس درجات هوائية فوق أفق مشمس"), fontsize=16)
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
aether = [
    ("أزرق وأبيض", "#7FA8D0"),
    ("أزرق أغمق مع قليل من البحيرة", "#6A8FC0"),
    ("أزرق أغمق مع بحيرة أكثر", "#5A7FB5"),
    ("أزرق وأبيض مع قرمز خفيف", "#7A9CC8"),
    ("أزرق بارد فاتح", "#A8C4DE"),
]
for i, (name, colour) in enumerate(aether):
    y = 3.4 + i * 0.8
    ax.add_patch(Rectangle((0.4, y), 7.2, 0.8, facecolor=colour,
                           edgecolor="white", linewidth=1))
    ax.text(8.0, y + 0.4, ar(name), fontsize=11, va="center", ha="left")
ax.add_patch(Rectangle((0.4, 2.6), 7.2, 0.8, facecolor="#F2D8B0",
                       edgecolor="white", linewidth=1))
ax.text(8.0, 3.0, ar("أفق مشمس: أبيض وأحمر فاتح"), fontsize=11,
        va="center", ha="left")
ax.add_patch(Rectangle((0.4, 1.8), 7.2, 0.8, facecolor="#8FA8B8",
                       edgecolor="white", linewidth=1))
ax.text(8.0, 2.2, ar("سحب سفلية: ظل أزرق وأحمر هندي"), fontsize=11,
        va="center", ha="left")
ax.add_patch(Rectangle((0.4, 1.0), 7.2, 0.8, facecolor="#B8C4CC",
                       edgecolor="white", linewidth=1))
ax.text(8.0, 1.4, ar("سحب عليا: ظل أزرق وأبيض وأحمر هندي"), fontsize=11,
        va="center", ha="left")
ax.add_patch(Rectangle((0.4, 0.2), 7.2, 0.8, facecolor="#D8DEE2",
                       edgecolor="white", linewidth=1))
ax.text(8.0, 0.6, ar("سحب في أعلى اللوحة: أنوار حمراء فاتحة"), fontsize=11,
        va="center", ha="left")
ax.text(4.0, 7.7, ar("الأزرق أغمق فوق الرأس ويتدرج نحو الأفق"),
        fontsize=11, ha="center", color="#333333")
save(fig, "oram-fig2-evening-sky.png")

# ---------------------------------------------------------------- figure 3
# Aerial perspective (Ch. I-III): the same tree and house at four
# distances converge toward one hue as the medium thickens.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("المنظور الهوائي: البعد يذيب الألوان في لون واحد"),
             fontsize=16)
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
stages = [
    ("قريب: أخضر قوي داكن", "#2E5A26", "#4A7A30", 1.00),
    ("متوسط: أخضر مكسور", "#5A7A4A", "#7A9A5A", 0.80),
    ("بعيد: رمادي مزرق", "#7A8A92", "#8A9AA2", 0.62),
    ("الأفق: لون واحد باهت", "#9AA8B0", "#A8B8C0", 0.48),
]
for i, (label, dark, light, scale) in enumerate(stages):
    cx = 1.8 + i * 2.9
    w = 2.2 * scale
    h = 3.4 * scale
    y0 = 2.2
    ax.add_patch(Ellipse((cx, y0 + h * 0.75), w, h * 0.85,
                         facecolor=light, edgecolor=dark, linewidth=1.5))
    ax.add_patch(Ellipse((cx - w * 0.22, y0 + h * 0.45), w * 0.55, h * 0.5,
                         facecolor=dark, edgecolor="none", alpha=0.75))
    ax.add_patch(Rectangle((cx - 0.09 * scale, y0), 0.18 * scale,
                           h * 0.45, facecolor="#4A3220", edgecolor="none"))
    ax.add_patch(Rectangle((cx + w * 0.32, y0), 0.5 * scale, 0.5 * scale,
                           facecolor=dark, edgecolor="none"))
    ax.text(cx, 1.55, ar(label), fontsize=10.5, ha="center", va="top")
ax.add_patch(Rectangle((0.6, 0.4), 10.8, 0.55, facecolor="#D8E2E8",
                       edgecolor="#7A8A92", linewidth=1))
ax.text(6.0, 0.68, ar("الهواء بين العين والجسم يزداد سمكا مع البعد"),
        fontsize=11, ha="center", va="center")
ax.text(6.0, 7.6, ar("الضوء والبعد والوسط: الحكام الثلاثة في التلوين"),
        fontsize=12, ha="center", color="#333333")
save(fig, "oram-fig3-aerial.png")

# ---------------------------------------------------------------- figure 4
# The sea (Ch. VII): bands laid from the horizon forward, each a
# little different, blended tenderly into the last.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("البحر: أشرطة من الأفق إلى المقدمة"), fontsize=16)
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
bands = [
    ("أرجواني مزرق عند الأفق", "#6A6A9A"),
    ("خط أزرق ضيق", "#4A6AA8"),
    ("أرجواني أدفأ مع بحيرة", "#7A5A8A"),
    ("أخضر مائل أغمق قليلا", "#4A5A48"),
    ("أسود وأبيض مع مغرة بنية", "#3A3A32"),
    ("خط أبيض", "#E8E8E8"),
    ("عرض النور الأقصى: أبيض ولمسة سوداء", "#F2EEE2"),
]
for i, (name, colour) in enumerate(bands):
    y = 6.9 - i * 0.85
    ax.add_patch(Rectangle((0.4, y), 7.2, 0.85, facecolor=colour,
                           edgecolor="white", linewidth=1))
    ax.text(0.75, y + 0.42, str(i + 1), fontsize=12, va="center",
            ha="center", color="white" if i not in (5, 6) else "#333333",
            weight="bold")
    ax.text(8.0, y + 0.42, ar(name), fontsize=11, va="center", ha="left")
ax.text(4.0, 0.45, ar("كل شريط يمتزج برفق في الذي قبله"),
        fontsize=11, ha="center", color="#333333")
save(fig, "oram-fig4-sea.png")

# ---------------------------------------------------------------- figure 5
# Palette (Ch. XIII): seven divisions from ground line to horizon,
# four rows by the face's inclination to the light.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("لوحة الألوان: سبعة أقسام وأربعة صفوف"), fontsize=16)
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
rows = [
    ("مواجه للشمس", ["#B8A89A", "#A89888", "#988878", "#887868",
                     "#786858", "#685848", "#584838"]),
    ("مواز لمستوى اللوحة", ["#A89A8C", "#988A7C", "#887A6C", "#786A5C",
                            "#685A4C", "#584A3C", "#483A2C"]),
    ("بعيد عن النور: أدفأ وأغمق", ["#8A7260", "#7A6250", "#6A5240",
                                  "#5A4230", "#4A3220", "#3A2418",
                                  "#2A1810"]),
    ("أعمق التجاويف: أبرد بدرجة", ["#7A6A72", "#6A5A62", "#5A4A52",
                                  "#4A3A42", "#3A2A32", "#2A1A22",
                                  "#1A0E12"]),
]
for r, (label, colours) in enumerate(rows):
    y = 6.4 - r * 1.5
    ax.text(11.6, y + 0.42, ar(label), fontsize=11, va="center", ha="right")
    for c, colour in enumerate(colours):
        x = 0.4 + c * 1.15
        ax.add_patch(Rectangle((x, y), 1.05, 0.85, facecolor=colour,
                               edgecolor="white", linewidth=1))
        ax.text(x + 0.52, y - 0.28, str(c + 1), fontsize=10, ha="center",
                va="top", color="#333333")
ax.text(5.0, 0.55, ar("الرقم 1 عند الأفق والرقم 7 في المقدمة"),
        fontsize=11, ha="center", color="#333333")
ax.text(5.0, 0.05, ar("بين الطرفين خمسة ألوان وسيطة مركبة منهما"),
        fontsize=11, ha="center", color="#333333")
save(fig, "oram-fig5-palette.png")

# ---------------------------------------------------------------- figure 6
# The tree (Ch. VI-VII, X): round and swelling, lightest in the
# middle, warm lights on a warm green, purple shades; leafing
# loosens with distance from speckled masses to single twigs.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("الشجرة: مستديرة منتفخة وأخفها في الوسط"), fontsize=16)
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
rng = np.random.default_rng(7)
# main canopy: warm green base, purple shade side, light middle
ax.add_patch(Ellipse((4.2, 4.6), 6.4, 5.0, facecolor="#4A7A30",
                     edgecolor="none"))
ax.add_patch(Ellipse((5.5, 3.9), 2.6, 2.4, facecolor="#6A5A6A",
                     edgecolor="none", alpha=0.85))
ax.add_patch(Ellipse((3.3, 5.3), 2.6, 2.2, facecolor="#8AA84A",
                     edgecolor="none", alpha=0.9))
ax.add_patch(Ellipse((3.6, 5.6), 1.4, 1.0, facecolor="#C8D878",
                     edgecolor="none", alpha=0.9))
for _ in range(60):
    x = 4.2 + rng.normal(0, 1.9)
    y = 4.6 + rng.normal(0, 1.4)
    if (x - 4.2) ** 2 / 3.2 ** 2 + (y - 4.6) ** 2 / 2.5 ** 2 <= 1:
        ax.plot(x, y, ".", color="#2E4A1E", markersize=3, alpha=0.6)
ax.add_patch(Rectangle((4.05, 0.9), 0.3, 2.0, facecolor="#4A3220",
                       edgecolor="none"))
ax.text(4.2, 0.45, ar("الأخف في الوسط والظل بنفسجي"), fontsize=11,
        ha="center", color="#333333")
# distance insets: near / middle / far leafing
insets = [
    ("قريب: أغصان وأوراق", 8.6, 5.9, "#3A6A28"),
    ("متوسط: كتل", 8.6, 3.9, "#5A7A4A"),
    ("بعيد: بقع مرشوشة", 8.6, 1.9, "#8A9AA2"),
]
for label, cx, cy, colour in insets:
    ax.add_patch(Ellipse((cx, cy), 2.6, 1.3, facecolor=colour,
                         edgecolor="#333333", linewidth=1))
    if "قريب" in label:
        for k in range(6):
            x0 = cx - 0.75 + k * 0.3
            ax.plot([x0, x0 + 0.12], [cy - 0.35, cy + 0.3],
                    color="#1E3A12", linewidth=1.4)
    elif "متوسط" in label:
        for _ in range(14):
            px = cx + rng.uniform(-1.0, 1.0)
            py = cy + rng.uniform(-0.4, 0.4)
            if (px - cx) ** 2 / 1.3 ** 2 + (py - cy) ** 2 / 0.65 ** 2 <= 1:
                ax.plot(px, py, "s", color="#2E4A1E", markersize=4, alpha=0.7)
    else:
        for _ in range(26):
            px = cx + rng.uniform(-1.0, 1.0)
            py = cy + rng.uniform(-0.4, 0.4)
            if (px - cx) ** 2 / 1.3 ** 2 + (py - cy) ** 2 / 0.65 ** 2 <= 1:
                ax.plot(px, py, ".", color="#4A5A62", markersize=3, alpha=0.8)
    ax.text(cx, cy - 0.95, ar(label), fontsize=10.5, va="top", ha="center")
save(fig, "oram-fig6-tree.png")

print("done: 6 figures")
