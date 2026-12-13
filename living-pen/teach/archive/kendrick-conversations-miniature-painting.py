#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kendrick, Conversations on the Art of Miniature Painting (1830)
- executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson kendrick-conversations-miniature-painting.md):
  R1  egg outline divided: eyes on the half line, one eye apart
  R2  nostril on the lower-half division, mouth midway to the chin
  R3  centre line + ear triangle; ear as long as the nose
  R4  palette of twelve positive colours + tint mixtures
  R5  stippling: broad rough touches first, finish last
  R6  dotting off with a moist clean brush; half-closed eyes
  R7  positive light twice/three times brighter than reflected
  R8  cast shadow weaker than real shadow; half light, half shade
  R9  backgrounds built from detached colours blended with grey
  R10 five sittings; child of five heads from two circles

Run:  python3 kendrick-conversations-miniature-painting.py
Outputs (in this directory):
  kendrick-fig1-egg-face.png
  kendrick-fig2-palette.png
  kendrick-fig3-stippling.png
  kendrick-fig4-light-shade.png
  kendrick-fig5-backgrounds.png
  kendrick-fig6-sittings-child.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge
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


def title(ax, text):
    ax.set_title(ar(text), fontsize=13, pad=10)


# ---------------------------------------------------------------- figure 1
# The egg face: half line for the eyes, lower-half division for the
# nostril, mouth midway, hairline, centre line, ear triangle.
fig, ax = plt.subplots(figsize=(9.5, 8))
ax.set_xlim(0, 13.5)
ax.set_ylim(0, 11)
ax.set_aspect("equal")
ax.axis("off")
title(ax, "الوجه البيضاوي: قسمة البيضة وتحديد الملامح")
egg = Ellipse((5, 5.5), 5.6, 8.0, facecolor="#FDF3E3", edgecolor="#5B4636", lw=2)
ax.add_patch(egg)
# half line (eyes)
ax.plot([2.2, 7.8], [5.5, 5.5], color="#B03A2E", lw=1.6, ls="--")
ax.text(8.15, 5.5, ar("خط العينين: نصف البيضة"), va="center", fontsize=10)
# lower half division (nostril)
ax.plot([2.75, 7.25], [3.5, 3.5], color="#B03A2E", lw=1.6, ls="--")
ax.text(8.15, 3.5, ar("المنخر: نصف النصف الأسفل"), va="center", fontsize=10)
# mouth midway between nostril and chin
ax.plot([3.6, 6.4], [2.5, 2.5], color="#B03A2E", lw=1.6, ls="--")
ax.text(8.15, 2.5, ar("الفم: وسط ما بين المنخر والذقن"), va="center", fontsize=10)
# hairline (upper half division)
ax.plot([2.75, 7.25], [7.5, 7.5], color="#B03A2E", lw=1.6, ls="--")
ax.text(8.15, 7.5, ar("منبت الشعر: نصف النصف الأعلى"), va="center", fontsize=10)
# centre line
ax.plot([5, 5], [1.5, 9.5], color="#2E6B8A", lw=1.4, ls=":")
ax.text(5, 10.35, ar("الخط الوسطي"), ha="center", fontsize=10, color="#2E6B8A")
# eyes: one eye apart
for cx in (3.6, 6.4):
    ax.add_patch(Ellipse((cx, 5.5), 1.35, 0.55, facecolor="white",
                         edgecolor="#333333", lw=1.2))
    ax.add_patch(Circle((cx, 5.5), 0.18, facecolor="#333333"))
ax.text(5, 6.35, ar("بين العينين مسافة عين"), ha="center", fontsize=9.5)
# nose
ax.plot([5, 4.85, 5.15], [5.0, 3.5, 3.5], color="#333333", lw=1.2)
# ear triangle: from chin and hairline
ax.plot([5, 2.2], [1.5, 7.5], color="#7D6608", lw=1.2, ls="-.")
ax.plot([5, 7.8], [1.5, 7.5], color="#7D6608", lw=1.2, ls="-.")
ax.add_patch(Ellipse((2.35, 5.5), 0.55, 1.9, facecolor="#F5CBA7",
                     edgecolor="#333333", lw=1.2))
ax.text(1.15, 5.5, ar("الأذن"), va="center", ha="center", fontsize=10)
ax.text(1.15, 4.55, ar("بطول الأنف"), va="center", ha="center", fontsize=9)
ax.text(5, 0.55, ar("مثلث الأذن: من الذقن ومنبت الشعر يلتقيان عند موضعها"),
        ha="center", fontsize=10)
save(fig, "kendrick-fig1-egg-face.png")


# ---------------------------------------------------------------- figure 2
# The palette: twelve positive colours kept always on the palette,
# plus the tint mixtures the book lists.
fig, ax = plt.subplots(figsize=(8, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 11)
ax.axis("off")
title(ax, "لوحة الألوان: اثنا عشر لونًا موجبًا وخلطاتها")
palette = [
    ("القرمزي", "#DC143C"), ("الأزرق فوق البحري", "#1F3A93"),
    ("السيينا الخام", "#C68A3C"), ("الأحمر الفاتح", "#CD5C5C"),
    ("الأمبر المحروق", "#6B4226"), ("الأصفر الهندي", "#E8B800"),
    ("بني فان دايك", "#4A2F1D"), ("السيينا المحروقة", "#A0522D"),
    ("النيلي", "#1B3A6B"), ("السيبيا", "#5C4033"),
    ("الأرجواني المجنوني", "#7B2D5E"), ("الوردي المجنوني", "#D47A9B"),
]
for i, (name, col) in enumerate(palette):
    r, c = divmod(i, 3)
    x, y = 0.4 + c * 3.3, 9.4 - r * 1.55
    ax.add_patch(Rectangle((x, y - 0.55), 1.1, 1.1, facecolor=col,
                           edgecolor="#333333", lw=1))
    ax.text(x + 1.35, y, ar(name), va="center", fontsize=10.5)
ax.text(5, 2.95, ar("خلطات من الجدول"), ha="center", fontsize=11.5,
        color="#333333")
mixes = [
    ("لون البشرة", "#E8B48A", "قرمزي + سيينا خام"),
    ("ظلال الوجه الفاتحة", "#9FB3C8", "أزرق فوق البحري + سيينا خام"),
    ("الظل الداكن والأسود", "#3A2E3A", "أرجواني مجنوني + سيبيا + نيلي"),
    ("أخضر الستارة", "#3E7A4E", "نيلي + أصفر هندي"),
    ("شعر أشقر", "#D9B36C", "سيبيا + سيينا خام"),
    ("شعر كستنائي", "#7A3B1E", "سيينا محروقة + سيبيا"),
]
for i, (name, col, recipe) in enumerate(mixes):
    r, c = divmod(i, 2)
    x, y = 0.4 + c * 5.0, 2.15 - r * 0.62
    ax.add_patch(Rectangle((x, y - 0.22), 0.55, 0.44, facecolor=col,
                           edgecolor="#333333", lw=1))
    ax.text(x + 0.75, y, ar(name + " — " + recipe), va="center", fontsize=9.5)
save(fig, "kendrick-fig2-palette.png")


# ---------------------------------------------------------------- figure 3
# Stippling: broad rough touches first, then dotting off with a moist
# clean brush, then careful finish. Three panels.
fig, axes = plt.subplots(1, 3, figsize=(10, 5.2))
fig.suptitle(ar("التنقيط: خشن عريض أولًا ثم التنقيح ثم التشطيب"), fontsize=13)
rng = np.random.default_rng(7)
panels = []
for ax, (label, n, size, alpha) in zip(axes, [
        ("لمسات خشنة عريضة", 26, 260, 0.55),
        ("التنقيح بفرشاة نظيفة رطبة", 60, 90, 0.75),
        ("تشطيب دقيق متناسق", 150, 28, 0.95)]):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(label), fontsize=10.5, pad=8)
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(5 + 3.4 * np.cos(th), 5 + 4.2 * np.sin(th), color="#5B4636", lw=1.6)
    xs = 5 + rng.normal(0, 1.7, n)
    ys = 5 + rng.normal(0, 2.2, n)
    cols = rng.choice(["#C0392B", "#2E6B8A", "#B7950B", "#6B4226"], n)
    sizes = size * rng.uniform(0.5, 1.3, n)
    sc = ax.scatter(xs, ys, s=sizes, c=cols,
                    alpha=alpha, edgecolors="none")
    ax.text(5, 0.35, ar("فرشاة متوسطة وصغيرة؛ الطرف محروق قليلًا"),
            ha="center", fontsize=9)
    panels.append((ax, sc, sizes, n))
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.canvas.draw()
# Rejection sampling: the old clip-path on the scatter did not take
# effect, so dots leaked across the egg outline. Resample each dot
# centre until the whole dot (centre + radius in data units) fits
# inside the ellipse: ((x-5)/3.4)^2 + ((y-5)/4.2)^2 < (1-r)^2.
for ax, sc, sizes, n in panels:
    p0 = ax.transData.transform((0.0, 0.0))
    p1 = ax.transData.transform((1.0, 0.0))
    px_per_unit = p1[0] - p0[0]
    px_per_pt = fig.dpi / 72.0
    offs = np.empty((n, 2))
    for k in range(n):
        r = (np.sqrt(sizes[k]) / 2.0) * px_per_pt / px_per_unit
        best = None
        best_d = 1e9
        for _ in range(1000):
            x = 5 + rng.normal(0, 1.7)
            y = 5 + rng.normal(0, 2.2)
            d = ((x - 5) / 3.4) ** 2 + ((y - 5) / 4.2) ** 2
            if d < (1 - r) ** 2:
                offs[k] = (x, y)
                break
            if d < best_d:
                best_d = d
                best = (x, y)
        else:
            offs[k] = best
    sc.set_offsets(offs)
save(fig, "kendrick-fig3-stippling.png")


# ---------------------------------------------------------------- figure 4
# Light and shade: positive light vs reflected light, cast shadow,
# half light / half shade, square broad masses, serpentine line.
fig, axes = plt.subplots(1, 2, figsize=(10, 5.6))
fig.suptitle(ar("النور والظل: الموجب والمنعكس والساقط"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("نور موجب أقوى مرتين أو ثلاثًا"), fontsize=10.5, pad=8)
ax.add_patch(Rectangle((0.5, 0.5), 4.2, 9, facecolor="#FDEBD0",
                       edgecolor="#333333", lw=1))
ax.add_patch(Rectangle((5.3, 0.5), 4.2, 9, facecolor="#D6DBDF",
                       edgecolor="#333333", lw=1))
ax.annotate("", xy=(2.6, 8.6), xytext=(2.6, 5.2),
            arrowprops=dict(arrowstyle="->", color="#B9770E", lw=2.2))
ax.text(2.6, 9.3, ar("نور موجب"), ha="center", fontsize=10)
ax.text(2.6, 3.4, ar("مباشر قوي"), ha="center", fontsize=9.5)
ax.text(7.4, 9.3, ar("نور منعكس"), ha="center", fontsize=10)
ax.text(7.4, 3.4, ar("خافت بين ظلين"), ha="center", fontsize=9.5)
ax.annotate("", xy=(7.4, 8.6), xytext=(7.4, 5.2),
            arrowprops=dict(arrowstyle="->", color="#7F8C8D", lw=1.2))
ax.text(5, 0.15, ar("النور المنعكس أخفت دائمًا من الموجب"),
        ha="center", fontsize=9.5)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("نصف نور ونصف ظل: كتل مربعة عريضة"), fontsize=10.5, pad=8)
ax.add_patch(Rectangle((1, 1), 4, 8, facecolor="#F9E79F", edgecolor="#333333", lw=1))
ax.add_patch(Rectangle((5, 1), 4, 8, facecolor="#5D6D7E", edgecolor="#333333", lw=1))
ax.text(3, 5, ar("نور"), ha="center", fontsize=12)
ax.text(7, 5, ar("ظل"), ha="center", fontsize=12, color="white")
ax.plot([1, 3, 5, 7, 9], [0.4, 0.4, 0.4, 0.4, 0.4], color="white", lw=0)
ax.text(5, 0.15, ar("الظل الساقط أخف من الظل الحقيقي"),
        ha="center", fontsize=9.5)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "kendrick-fig4-light-shade.png")


# ---------------------------------------------------------------- figure 5
# Backgrounds: grey shot background from detached colours, brown
# ground, red curtain, sky.
fig, axes = plt.subplots(2, 2, figsize=(10, 7.2))
fig.suptitle(ar("الخلفيات: ألوان منفصلة تُدمج برمادي ناعم"), fontsize=13)
panels = [
    ("خلفية رمادية مشربة", ["#1F3A93", "#E8B800", "#7B2D5E", "#3E7A4E",
                            "#A93226"], "#8A8A8A"),
    ("خلفية بنية غنية", ["#E8B800", "#7B2D5E", "#8A5A2B", "#6B4226",
                         "#C68A3C"], "#5C4033"),
    ("ستارة حمراء", ["#A93226", "#7B2D5E"], "#5C1A24"),
    ("سماء", ["#1F3A93", "#C68A3C"], "#7FA8C9"),
]
for ax, (label, cols, blend) in zip(axes.flat, panels):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(label), fontsize=10.5, pad=6)
    rng = np.random.default_rng(11)
    for i, col in enumerate(cols):
        x = rng.uniform(1.8, 8.2)
        y = rng.uniform(1.7, 4.9)
        ax.add_patch(Circle((x, y), rng.uniform(0.9, 1.4), facecolor=col,
                            edgecolor="none", alpha=0.85))
    # soft grey veil over the detached colours
    veil = Rectangle((0, 0), 10, 6.4, facecolor=blend, alpha=0.28,
                     edgecolor="none")
    ax.add_patch(veil)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "kendrick-fig5-backgrounds.png")


# ---------------------------------------------------------------- figure 6
# The five sittings and the child: two circles in three parts,
# five heads high, arms two heads.
fig, axes = plt.subplots(1, 2, figsize=(10, 5.6))
fig.suptitle(ar("الجلسات الخمس وطفل بخمسة رؤوس"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("الجلسات الخمس"), fontsize=10.5, pad=8)
steps = [
    ("الأولى", "رسم عام خشن", "#F5CBA7"),
    ("الثانية", "تفصيل الملامح", "#F0C27A"),
    ("الثالثة", "العيون والأنوار", "#E8A87C"),
    ("الرابعة", "رفع قوة الألوان", "#D98E5F"),
    ("الخامسة", "التشطيب والتوقف", "#C06B3E"),
]
for i, (name, desc, col) in enumerate(steps):
    y = 8.6 - i * 1.75
    ax.add_patch(Rectangle((1.2, y - 0.55), 7.6, 1.25, facecolor=col,
                           edgecolor="#333333", lw=1))
    ax.text(5, y + 0.12, ar(name + " — " + desc), ha="center",
            va="center", fontsize=10, color="white" if i >= 3 else "#333333")
ax.text(5, 0.3, ar("توقف حين لا تحسّن اللمسة الأخيرة شيئًا"),
        ha="center", fontsize=9.5)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("طفل: دائرتان في ثلاثة أقسام"), fontsize=10.5, pad=8)
ax.add_patch(Circle((5, 7.6), 1.55, facecolor="#FDF3E3",
                    edgecolor="#5B4636", lw=1.8))
ax.add_patch(Circle((5, 6.05), 1.55, facecolor="none",
                    edgecolor="#2E6B8A", lw=1.4, ls="--"))
for y in (8.63, 7.6, 6.57, 5.53):
    ax.plot([3.45, 6.55], [y, y], color="#B03A2E", lw=1, ls=":")
ax.text(7.0, 8.63, ar("أعلى الرأس"), va="center", fontsize=9)
ax.text(7.0, 7.6, ar("العينان"), va="center", fontsize=9)
ax.text(7.0, 6.57, ar("الأنف والفم"), va="center", fontsize=9)
# body: five heads
ax.plot([5, 5], [4.5, 0.6], color="#5B4636", lw=2)
for i in range(5):
    y = 4.5 - i * 0.78
    ax.plot([4.4, 5.6], [y, y], color="#B03A2E", lw=1, ls=":")
ax.text(6.6, 2.6, ar("الطول خمسة رؤوس"), va="center", fontsize=9)
ax.text(6.6, 1.7, ar("الذراع رأسان"), va="center", fontsize=9)
ax.text(5, 0.15, ar("الذراع المثنية مع الساق المستقيمة"),
        ha="center", fontsize=9.5)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "kendrick-fig6-sittings-child.png")

print("done")
