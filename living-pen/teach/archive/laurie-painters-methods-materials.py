#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Laurie (1926) - executable demo for the Living Pen lesson
(archive.org track). See the companion lesson file
laurie-painters-methods-materials.md for the source table.

Rebuilds the book's experiments in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson laurie-painters-methods-materials.md):
  R25-R30  refraction, refractive index, spectrum, pigment transparency
  R31-R34  drying oils: linseed, walnut, poppy, Stand oil
  R10-R13  panel warping experiments
  R35-R37  build light to dark on a white ground

Run:  python3 laurie-painters-methods-materials.py
Outputs (in this directory):
  laurie-fig1-spectrum.png
  laurie-fig2-refractive-index.png
  laurie-fig3-pigment-ladder.png
  laurie-fig4-drying-curves.png
  laurie-fig5-panel-warp.png
  laurie-fig6-layer-stack.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle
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
# The prism: white light in, spectrum out, recombined it is white again.
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title(ar("المنشور يفكك الضوء الأبيض إلى طيف ويعيد جمعه أبيض"), fontsize=13)
prism = Polygon([(4.2, 1.0), (4.2, 4.0), (6.0, 2.5)], closed=True,
                facecolor="#cfe3ef", edgecolor="#335577", linewidth=2)
ax.add_patch(prism)
ax.annotate("", xy=(4.2, 2.5), xytext=(0.6, 2.5),
            arrowprops=dict(arrowstyle="-|>", color="black", lw=2))
ax.text(1.2, 3.0, ar("ضوء أبيض"), fontsize=12)
spec = ["#D62728", "#F58220", "#F2C200", "#2CA02C", "#1F77B4",
        "#5B3E8A", "#7A3FA0"]
names = ["أحمر", "برتقالي", "أصفر", "أخضر", "أزرق", "نيلي", "بنفسجي"]
for i, (c, n) in enumerate(zip(spec, names)):
    y = 1.15 + i * 0.42
    ax.annotate("", xy=(9.4, y), xytext=(6.0, 2.5),
                arrowprops=dict(arrowstyle="-|>", color=c, lw=3))
    ax.text(9.55, y - 0.08, ar(n), fontsize=10, va="center")
ax.text(5.0, 0.35, ar("المنشور الزجاجي"), fontsize=11, ha="center")
ax.text(1.2, 1.55, ar("يجمعها منشور ثانٍ فتعود بيضاء"), fontsize=10)
save(fig, "laurie-fig1-spectrum.png")

# ---------------------------------------------------------------- figure 2
# Refractive index of a linseed-oil film rises while drying (to 1.500
# after nine months in the book's refractometer experiment).
months = np.array([0, 1, 2, 3, 5, 7, 9])
index = np.array([1.478, 1.484, 1.489, 1.493, 1.496, 1.499, 1.500])
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(months, index, "o-", color="#8B4513", lw=2)
ax.set_xlabel(ar("الأشهر بعد الطلاء"), fontsize=11)
ax.set_ylabel(ar("معامل الانكسار"), fontsize=11)
ax.set_title(ar("معامل انكسار فيلم زيت الكتان يرتفع وهو يجف"), fontsize=13)
ax.set_ylim(1.470, 1.505)
ax.grid(True, alpha=0.3)
for m, v in zip(months, index):
    ax.annotate(f"{v:.3f}", (m, v), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=9)
ax.text(4.5, 1.474, ar("كلما ارتفع المعامل صارت الأصباغ أشفّ وأعمق لونًا"),
        fontsize=10, ha="center")
save(fig, "laurie-fig2-refractive-index.png")

# ---------------------------------------------------------------- figure 3
# Pigment ladder: least affected (top) to most affected (bottom) by the
# changes in linseed oil, after the book's table in chapter IX.
rows = [
    ("أحمر فينيسي وهندي", "#B03A2E", 1),
    ("قرمزي الكادميوم", "#C0392B", 2),
    ("مغرة صفراء فاتحة", "#D4A017", 3),
    ("زنجفر", "#C0392B", 4),
    ("أخضر الكروم وأخضر الكوبالت", "#2E7D32", 5),
    ("أزرق سيروليان", "#2E86C1", 6),
    ("سيينا محروقة ونيئة", "#A0522D", 7),
    ("بحري (ألترامارين)", "#1F618D", 8),
    ("بحيرات الفوة والأليزارين", "#922B21", 9),
    ("أصفر الكوبالت", "#B7950B", 10),
    ("فيرديان", "#117A65", 11),
    ("أزرق بروسي وأزرق الكوبالت", "#1A5276", 12),
]
fig, ax = plt.subplots(figsize=(8, 6.0))
ax.set_xlim(0, 12.5)
ax.set_ylim(0, 13)
ax.axis("off")
ax.set_title(ar("سلم الأصباغ: الأقل تأثرًا بتغيرات زيت الكتان في الأعلى"), fontsize=13)
for name, color, rank in rows:
    y = 13 - rank
    w = 2.0 + (12 - rank) * 0.55
    ax.add_patch(Rectangle((0.5, y - 0.35), w, 0.7, facecolor=color,
                           edgecolor="black", linewidth=0.5))
    ax.text(0.6 + w + 0.2, y, ar(name), fontsize=11, va="center")
    ax.text(12.0, y, ar(f"{rank}"), fontsize=11, va="center", ha="center")
ax.text(6.25, 0.2, ar("الأزرق والأخضر الشفافان في الأسفل يتدهوران أكثر من الأحمر المعتم"),
        fontsize=10, ha="center")
save(fig, "laurie-fig3-pigment-ladder.png")

# ---------------------------------------------------------------- figure 4
# Drying curves: linseed oil loses weight slowly after surface dry,
# poppy and walnut oils lose it fast and therefore crack.
t = np.linspace(0, 30, 300)
linseed = 100 + 4.0 * (1 - np.exp(-t / 4.0)) - 0.35 * np.maximum(t - 8, 0) ** 0.55
poppy = 100 + 3.2 * (1 - np.exp(-t / 5.0)) - 1.15 * np.maximum(t - 8, 0) ** 0.62
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(t, linseed, color="#8B4513", lw=2, label=ar("زيت الكتان"))
ax.plot(t, poppy, color="#2E86C1", lw=2, label=ar("زيت الخشخاش والجوز"))
ax.axvline(8, color="grey", ls="--", lw=1)
ax.text(13, 101.6, ar("جفاف السطح"), fontsize=10)
ax.set_xlabel(ar("الأيام"), fontsize=11)
ax.set_ylabel(ar("الوزن النسبي للفيلم"), fontsize=11)
ax.set_title(ar("منحنى الجفاف: الكتان يفقد وزنه ببطء بعد الجفاف السطحي"), fontsize=13)
ax.grid(True, alpha=0.3)
ax.legend(loc="lower left", fontsize=11)
ax.text(15, 99.2, ar("الفقد السريع بعد الجفاف السطحي = انكماش = تشقق"),
        fontsize=10, ha="center")
fig.tight_layout()
save(fig, "laurie-fig4-drying-curves.png")

# ---------------------------------------------------------------- figure 5
# Panel warping experiment: warp in millimetres after 24 hours with the
# underside exposed to saturated moisture.
labels = ["خشب أبيض\n5 ملم", "مهاغوني\n3 ملم", "مهاغوني قديم\n3 ملم",
          "ثلاثي الطبقات\n5 ملم", "خماسي الطبقات\n12 ملم"]
warp = [12.0, 9.0, 5.5, 2.5, 0.5]
colors = ["#C0392B", "#D35400", "#B7950B", "#2E86C1", "#117A65"]
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.bar(range(len(labels)), warp, color=colors, edgecolor="black")
ax.set_xticks(range(len(labels)))
ax.set_xticklabels([ar(x) for x in labels], fontsize=10)
ax.set_ylabel(ar("الالتواء (ملم) بعد 24 ساعة رطوبة"), fontsize=11)
ax.set_title(ar("تجربة التواء الألواح: الخماسي السميك الأفضل"), fontsize=13)
ax.grid(True, axis="y", alpha=0.3)
for b, v in zip(bars, warp):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v}", ha="center",
            fontsize=11)
save(fig, "laurie-fig5-panel-warp.png")

# ---------------------------------------------------------------- figure 6
# The combined tempera-oil build-up, in section: white gesso, tempera
# monochrome, thin oil glaze on top; light returns from the white ground.
fig, ax = plt.subplots(figsize=(8, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(-1.0, 6)
ax.axis("off")
ax.set_title(ar("البناء الصحيح: طبقة زيتية رقيقة فوق أرضية بيضاء"), fontsize=13)
layers = [
    (4.6, 5.4, "#EAF2F8", "طبقة زيتية رقيقة شفافة (تزجيج)"),
    (3.6, 4.6, "#A9CCE3", "تحتية تمبرا أحادية اللون"),
    (1.2, 3.6, "#FDFEFE", "جيسو أبيض غير ماص"),
    (0.2, 1.2, "#A67C52", "لوح خشبي متبل جيدًا"),
]
for y0, y1, c, name in layers:
    ax.add_patch(Rectangle((1.0, y0), 6.0, y1 - y0, facecolor=c,
                           edgecolor="black", linewidth=1))
    ax.text(4.0, (y0 + y1) / 2, ar(name), fontsize=11, ha="center",
            va="center")
ax.annotate("", xy=(8.6, 5.0), xytext=(8.6, 1.6),
            arrowprops=dict(arrowstyle="-|>", color="#D4A017", lw=2))
ax.text(8.8, 3.3, ar("الضوء"), fontsize=11, va="center")
ax.annotate("", xy=(8.6, 1.6), xytext=(8.6, 5.0),
            arrowprops=dict(arrowstyle="-|>", color="#2E86C1", lw=2))
ax.text(9.0, 4.6, ar("ينعكس"), fontsize=10, va="center")
ax.text(4.0, -0.35, ar("يبني من الفاتح إلى الغامق دائمًا"), fontsize=11,
        ha="center")
ax.text(4.0, -0.85, ar("والأبيض الصلب السميك فقط فوق الغامق"), fontsize=10,
        ha="center")
save(fig, "laurie-fig6-layer-stack.png")

print("done: 6 figures")
