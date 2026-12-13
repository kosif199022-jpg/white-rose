#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gullick & Timbs, Painting Popularly Explained (1859) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson gullick-timbs-painting-popularly-explained.md):
  R2  four grand styles in chronological order
  R4  gesso ground: chalk and size, white as milk
  R6  hatching and stippling because tempera dries too fast to blend
  R8  three encaustic methods
  R16 mosaic: smalti rods, mastic, Vatican studio
  R23 fresco: one day's plaster, the intonaco
  R29 white ground and thin painting: the internal light
  R30 permanent earths and minerals, fugitive lakes
  R31 glazing, impasting, scumbling
  R39 water-colour: the paper grain is the light

Run:  python3 gullick-timbs-painting-popularly-explained.py
Outputs (in this directory):
  gullick-timbs-fig1-styles.png
  gullick-timbs-fig2-tempera.png
  gullick-timbs-fig3-mosaic.png
  gullick-timbs-fig4-fresco.png
  gullick-timbs-fig5-oil.png
  gullick-timbs-fig6-watercolour.png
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
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- figure 1
# The four grand styles in chronological order, water-colour a tempera kind.
styles = [
    ("تمبيرا", "#D9A441", "ماء وصفار بيض"),
    ("إنكوستيك", "#B03030", "شمع يذاب بالحرارة"),
    ("فريسكو", "#4A7A9B", "جص رطب وجير"),
    ("زيت", "#3E6B2E", "زيت وورنيش"),
]
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("الأنماط الأربعة الكبرى بالترتيب الزمني"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis("off")
ax.plot([1, 11], [6.0, 6.0], color="black", lw=2.5)
for i, (name, c, note) in enumerate(styles):
    x = 2.0 + i * 2.7
    ax.add_patch(Circle((x, 6.0), 0.85, facecolor=c, edgecolor="black", lw=1.5))
    ax.text(x, 6.0, ar(str(i + 1)), ha="center", va="center", color="white",
            fontsize=14, weight="bold")
    ax.text(x, 7.6, ar(name), ha="center", fontsize=13, weight="bold")
    ax.text(x, 4.7, ar(note), ha="center", fontsize=10)
ax.text(6, 9.2, ar("المادة تصنع التاريخ: كل نمط وسيط جديد قبل أن يكون ذوقا جديدا"),
        ha="center", fontsize=11)
ax.add_patch(Rectangle((3.6, 1.2), 4.8, 1.6, facecolor="#EAF2F8",
                       edgecolor="#4A7A9B", lw=1.5))
ax.text(6, 2.4, ar("ألوان مائية"), ha="center", fontsize=12, weight="bold")
ax.text(6, 1.7, ar("نوع من التمبيرا: وسيطها مائي أيضا"), ha="center",
        fontsize=10)
ax.annotate("", xy=(10.8, 0.9), xytext=(1.2, 0.9),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.2))
ax.text(6, 0.4, ar("من مصر القديمة إلى عصر النهضة وما بعده"), ha="center",
        fontsize=10)
save(fig, "gullick-timbs-fig1-styles.png")

# ---------------------------------------------------------------- figure 2
# Tempera: gesso ground, ink outline, hatching because it dries too fast.
fig, axes = plt.subplots(1, 3, figsize=(12, 7.2))
fig.suptitle(ar("التمبيرا: أرضية جسو وخط حبر وتهشير لا مزج"), fontsize=16)

ax = axes[0]
ax.set_title(ar("طبقات اللوحة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
layers = [
    (7.6, 1.6, "#F5EFE0", "لون تمبيرا"),
    (5.9, 1.6, "#8A4A2E", "ذهب على بول أرمني"),
    (4.2, 1.6, "#FFFFFF", "جسو: طباشير وغراء"),
    (2.5, 1.6, "#C9A227", "لوح خشبي"),
]
for y, h, c, lab in layers:
    ax.add_patch(Rectangle((1.5, y), 7, h, facecolor=c, edgecolor="black", lw=1.2))
    ax.text(5, y + h / 2, ar(lab), ha="center", va="center", fontsize=10)
ax.text(5, 0.9, ar("الجسو أبيض كالحليب أملس كالعاج"), ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("خط حبر ثم ألوان محلية"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#F5EFE0",
                       edgecolor="black", lw=1.2))
ax.add_patch(Circle((5, 5.8), 1.5, fill=False, edgecolor="black", lw=2))
ax.plot([3.2, 6.8], [3.6, 3.6], color="black", lw=2)
ax.plot([5, 5], [1.9, 3.6], color="black", lw=2)
ax.add_patch(Circle((5, 5.8), 1.0, facecolor="#D9A441", edgecolor="none",
                    alpha=0.7))
ax.text(5, 0.9, ar("رسم فحمي ثم تحديد بالحبر"), ha="center", fontsize=10)

ax = axes[2]
ax.set_title(ar("تهشير وتنقيط"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#F5EFE0",
                       edgecolor="black", lw=1.2))
for i in range(6):
    y = 7.6 - i * 0.85
    ax.plot([2.2, 7.8], [y, y - 0.25], color="#5B3A1E", lw=1.6)
rng = np.random.default_rng(3)
for _ in range(60):
    x = rng.uniform(2.2, 7.8); y = rng.uniform(2.0, 3.4)
    ax.plot(x, y, marker=".", color="#5B3A1E", ms=5)
ax.text(5, 0.9, ar("الوسيط يجف سريعا فلا مزج"), ha="center", fontsize=10)
save(fig, "gullick-timbs-fig2-tempera.png")

# ---------------------------------------------------------------- figure 3
# Mosaic: smalti rods set in mastic on a Travertine slab, from a cartoon.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الفسيفساء: مكعبات زجاجية في مصطكى من رسم كرتوني"), fontsize=16)

ax = axes[0]
ax.set_title(ar("مكعبات ملونة على شبكة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(11)
palette = ["#B03030", "#D9A441", "#2E8B3A", "#1F5FBF", "#7B4BA6", "#F2C200"]
for i in range(8):
    for j in range(8):
        c = palette[(i + j) % 6] if (i - 4) ** 2 + (j - 4) ** 2 < 14 else "#E8E0D0"
        ax.add_patch(Rectangle((1 + j, 1 + i), 0.95, 0.95, facecolor=c,
                               edgecolor="white", lw=0.8))
ax.text(5, 0.5, ar("عشرة آلاف لون في مشغل الفاتيكان"), ha="center",
        fontsize=10)

ax = axes[1]
ax.set_title(ar("طبقات العمل"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
layers = [
    (7.6, 1.6, "#B03030", "مكعبات زجاجية"),
    (5.9, 1.6, "#C9B89A", "مصطكى: رخام مكلس وزيت"),
    (4.2, 1.6, "#A8A8A8", "لوح ترافرتين"),
    (2.5, 1.6, "#5B5B5B", "مشابك حديدية"),
]
for y, h, c, lab in layers:
    ax.add_patch(Rectangle((1.5, y), 7, h, facecolor=c, edgecolor="black", lw=1.2))
    ax.text(5, y + h / 2, ar(lab), ha="center", va="center", fontsize=10,
            color="white" if c in ("#B03030", "#5B5B5B") else "black")
ax.text(5, 0.9, ar("الكرتون لا غنى عنه والتلميع كالبلور لا أعلى"), ha="center",
        fontsize=10)
save(fig, "gullick-timbs-fig3-mosaic.png")

# ---------------------------------------------------------------- figure 4
# Fresco: one day's plaster, cartoon pounced, colours sink into the lime.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("الفريسكو: جص يوم واحد وألوان تغوص في الجير"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((0.5, 1.0), 11, 8, facecolor="#E8DCC8",
                       edgecolor="black", lw=2))
# three day-plasters, the middle one still wet
for i, (x0, lab, c) in enumerate([(0.5, "أمس: جاف", "#D8CBB0"),
                                  (4.2, "اليوم: رطب", "#F5EFE0"),
                                  (7.9, "غدا: لم يوضع بعد", "#C0B49A")]):
    ax.add_patch(Rectangle((x0, 3.5), 3.6, 5.5, facecolor=c,
                           edgecolor="black", lw=1.2))
    ax.text(x0 + 1.8, 8.5, ar(lab), ha="center", fontsize=11, weight="bold")
    if i == 1:
        ax.add_patch(Circle((x0 + 1.8, 6.2), 0.9, facecolor="#4A7A9B",
                            edgecolor="black", lw=1.2))
        ax.plot([x0 + 0.6, x0 + 3.0], [4.4, 4.4], color="#B03030", lw=2)
        ax.text(x0 + 1.8, 5.0, ar("لون يغوص"), ha="center", fontsize=9)
    else:
        ax.text(x0 + 1.8, 6.2, ar("جص جاف"), ha="center", fontsize=10)
ax.plot([4.2, 4.2], [3.5, 9.0], color="#B03030", lw=2, ls="--")
ax.plot([7.9, 7.9], [3.5, 9.0], color="#B03030", lw=2, ls="--")
ax.text(6, 2.7, ar("الوصلات تخفى في الخطوط والظلال"), ha="center", fontsize=11)
ax.text(6, 1.9, ar("لا تصلح إلا أصباغ تتحمل الجير وألوان ترابية"), ha="center",
        fontsize=11)
ax.text(6, 1.1, ar("الأزرق وحده زاه والجير نفسه أبيض اللوحة"), ha="center",
        fontsize=11)
save(fig, "gullick-timbs-fig4-fresco.png")

# ---------------------------------------------------------------- figure 5
# Oil: glazing, impasting, scumbling - three ways of laying colour.
fig, axes = plt.subplots(1, 3, figsize=(12, 7.2))
fig.suptitle(ar("الزيت: تزجيج وتحمیل وتمويه"), fontsize=16)

ax = axes[0]
ax.set_title(ar("تزجيج شفاف"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#F5EFE0",
                       edgecolor="black", lw=1.2))
ax.add_patch(Circle((5, 5), 2.6, facecolor="#F2C200", edgecolor="none",
                    alpha=0.85))
ax.add_patch(Circle((5, 5), 2.6, facecolor="#1F5FBF", edgecolor="none",
                    alpha=0.45))
ax.text(5, 5, ar("أخضر"), ha="center", va="center", fontsize=12,
        weight="bold", color="white")
ax.text(5, 0.9, ar("أزرق شفاف فوق أصفر معتم"), ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("تحميل سميك"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#E8DCC8",
                       edgecolor="black", lw=1.2))
for (cx, cy, r) in [(4.2, 6.0, 1.4), (5.8, 5.0, 1.2), (4.8, 3.8, 1.0)]:
    ax.add_patch(Circle((cx, cy), r, facecolor="#F5EFE0", edgecolor="#C9A227",
                        lw=2))
ax.text(5, 0.9, ar("الأنوار صلبة والظلال رقيقة"), ha="center", fontsize=10)

ax = axes[2]
ax.set_title(ar("تمويه معتم رقيق"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((1.5, 1.5), 7, 7, facecolor="#E8C8C0",
                       edgecolor="black", lw=1.2))
ax.add_patch(Rectangle((2.0, 5.0), 6, 2.6, facecolor="#D8D8D8",
                       edgecolor="none", alpha=0.75))
ax.text(5, 6.3, ar("رمادي لؤلؤي"), ha="center", fontsize=11)
ax.text(5, 0.9, ar("دم تحت الجلد يظهر من خلاله"), ha="center", fontsize=10)
save(fig, "gullick-timbs-fig5-oil.png")

# ---------------------------------------------------------------- figure 6
# Water-colour: the paper grain is the light; fading causes.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الألوان المائية: حبيبات الورق هي النور"), fontsize=16)

ax = axes[0]
ax.set_title(ar("اللون على قمم الحبيبات"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
xs = np.linspace(0, 10, 300)
grain = 5 + 0.8 * np.sin(xs * 3.0) + 0.3 * np.sin(xs * 9.0)
ax.fill_between(xs, 0, grain, color="#F5EFE0", edgecolor="black", lw=1)
ax.fill_between(xs, grain - 0.35, grain, color="#4A7A9B", alpha=0.8)
ax.text(5, 8.6, ar("الورق الأبيض هو أعلى الأنوار"), ha="center", fontsize=11)
ax.text(5, 1.2, ar("تنقيط على القمم لا غسلة مسطحة"), ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("لماذا تبهت؟"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
causes = [
    ("ألوان نباتية", 0.9, "#B03030"),
    ("نيلي يصير أحمر صدئا", 0.75, "#7B4BA6"),
    ("ورق مبيض بالكلور", 0.6, "#D9A441"),
    ("عجينة شب وحمض", 0.45, "#2E8B3A"),
]
for lab, v, c in causes:
    y = 8.2 - causes.index((lab, v, c)) * 1.6
    ax.add_patch(Rectangle((1.0, y - 0.45), 8 * v, 0.9, facecolor=c,
                           edgecolor="black", lw=1))
    ax.text(1.2, y, ar(lab), ha="left", va="center", fontsize=10,
            color="white", weight="bold")
ax.text(5, 0.9, ar("المخطوطات نجت: ألوان معدنية معتمة"), ha="center",
        fontsize=10)
save(fig, "gullick-timbs-fig6-watercolour.png")

print("done: 6 figures")
