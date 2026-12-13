#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ganz, Practical Hints on Painting, Composition, Landscape, and Etching
(1905) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson ganz-practical-hints-painting-composition.md):
  R6   five value steps: shadow, half-dark, middle tint, half-light,
       high light; highest light and strongest dark fixed first
  R13  head in four equal height parts, neck a fifth part
  R14  face width in five equal parts; eyes in 2nd and 4th; mouth
       one eye and a half; ear from eye line to nose line
  R17  first four lines are the most important; reduce difficult
       forms to geometry
  R22  nature's eight colours; black in shades, red/yellow/white
       in light, blue/green in half-tints
  R29  direct method: colour down at once in big solid touches;
       indirect method: monochrome rub-in, then thin painting
       and glazing
  R33  value has two meanings: intensity of a tone, and effect
       of an object against its background
  R37  concentration on the subject; balance; never the principal
       subject exactly in the centre
  R38  repeat lines and forms; triangle, diamond, circle,
       serpentine composition
  R39  sky is the lightest thing in a landscape and painted last;
       a white spot joins separated masses of light
  R40  etching: the drawing reverses in the print; nitric acid
       one part to three of water; biting seven to thirty minutes

Run:  python3 ganz-practical-hints-painting-composition.py
Outputs (in this directory):
  ganz-fig1-value-scale.png
  ganz-fig2-head-proportions.png
  ganz-fig3-face-features.png
  ganz-fig4-composition.png
  ganz-fig5-landscape.png
  ganz-fig6-etching.png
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
# Five value steps + the Venetian quarter rule.
vals = [
    ("الظل", "#1A1A1A"),
    ("نصف الظلام", "#4D4D4D"),
    ("الدرجة الوسطى", "#808080"),
    ("نصف الضوء", "#B3B3B3"),
    ("الضوء", "#F2F2F2"),
]
fig, axes = plt.subplots(2, 1, figsize=(11, 7), gridspec_kw={"height_ratios": [3, 1]})
fig.suptitle(ar("مقياس القيمة: خمس درجات من الظلام إلى الضوء"), fontsize=15)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for i, (name, c) in enumerate(vals):
    x = i * 2
    ax.add_patch(Rectangle((x + 0.2, 2.5), 1.6, 5.5, facecolor=c,
                           edgecolor="black", lw=1))
    ax.text(x + 1.0, 1.6, ar(name), ha="center", va="top", fontsize=11)
ax.text(5, 9.2, ar("أقصى ضوء وأقوى ظلام يوضعان أولا ولا يتجاوزهما شيء"),
        ha="center", fontsize=11)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")
ax.add_patch(Rectangle((0.5, 1.0), 3.0, 1.0, facecolor="#F2F2F2",
                       edgecolor="black", lw=1))
ax.add_patch(Rectangle((3.5, 1.0), 3.0, 1.0, facecolor="#808080",
                       edgecolor="black", lw=1))
ax.add_patch(Rectangle((6.5, 1.0), 3.0, 1.0, facecolor="#1A1A1A",
                       edgecolor="black", lw=1))
ax.text(2.0, 0.5, ar("ضوء"), ha="center", va="top", fontsize=10)
ax.text(5.0, 0.5, ar("وسط"), ha="center", va="top", fontsize=10)
ax.text(8.0, 0.5, ar("ظلام"), ha="center", va="top", fontsize=10)
ax.text(5, 2.6, ar("قاعدة البندقيين في توزيع اللوحة"), ha="center", fontsize=11)
save(fig, "ganz-fig1-value-scale.png")


# ---------------------------------------------------------------- figure 2
# Head proportions: four equal height parts, neck a fifth; width five parts.
fig, axes = plt.subplots(1, 2, figsize=(11, 7))
fig.suptitle(ar("نسب الرأس: أربعة أقسام للارتفاع وخمسة أجزاء للعرض"), fontsize=15)
ax = axes[0]
ax.set_title(ar("الارتفاع أربعة أقسام والعنق خمس"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.axis("off")
ax.add_patch(Ellipse((5, 8.5), 5.4, 7.0, facecolor="#F5E6CC",
                     edgecolor="black", lw=1.5))
ax.add_patch(Rectangle((4.0, 1.0), 2.0, 2.6, facecolor="#F5E6CC",
                       edgecolor="black", lw=1.5))
for y in [11.2, 9.45, 7.7, 5.95, 4.2]:
    ax.plot([1.2, 8.8], [y, y], color="black", lw=0.8, ls="--")
ax.plot([1.2, 1.2], [4.2, 11.2], color="black", lw=1)
for i, y in enumerate([10.3, 8.6, 6.8, 5.1]):
    ax.text(0.9, y, ar(str(i + 1)), ha="center", va="center", fontsize=12)
ax.text(5, 2.2, ar("العنق"), ha="center", fontsize=11)
ax.text(5, 0.4, ar("كل قسم يساوي ربع ارتفاع الرأس"), ha="center", fontsize=10)
ax = axes[1]
ax.set_title(ar("العرض خمسة أجزاء"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.axis("off")
ax.add_patch(Ellipse((5, 7.5), 6.0, 8.0, facecolor="#F5E6CC",
                     edgecolor="black", lw=1.5))
for x in [2.0, 3.2, 4.4, 5.6, 6.8, 8.0]:
    ax.plot([x, x], [3.5, 11.5], color="black", lw=0.8, ls="--")
ax.add_patch(Ellipse((3.8, 8.6), 1.0, 0.45, facecolor="white",
                     edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((6.2, 8.6), 1.0, 0.45, facecolor="white",
                     edgecolor="black", lw=1.2))
ax.add_patch(Circle((3.8, 8.6), 0.16, facecolor="black"))
ax.add_patch(Circle((6.2, 8.6), 0.16, facecolor="black"))
ax.plot([4.4, 5.6], [8.6, 6.4], color="black", lw=1.2)
ax.plot([5.6, 4.4], [6.4, 6.4], color="black", lw=1.0)
ax.plot([4.0, 6.0], [4.6, 4.6], color="black", lw=1.5)
ax.text(3.8, 9.6, ar("عين"), ha="center", fontsize=10)
ax.text(6.2, 9.6, ar("عين"), ha="center", fontsize=10)
ax.text(7.1, 7.2, ar("أنف"), ha="center", fontsize=10)
ax.text(5.0, 2.9, ar("فم بعرض عين ونصف"), ha="center", fontsize=10)
ax.text(5.0, 0.6, ar("العينان في الجزء الثاني والرابع والأنف في الثالث"),
        ha="center", fontsize=10)
save(fig, "ganz-fig2-head-proportions.png")


# ---------------------------------------------------------------- figure 3
# Face features, one by one: nose, eye, ear, mouth.
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
fig.suptitle(ar("ملامح الوجه: كل ملمح يدرس وحده أولا"), fontsize=15)
ax = axes[0, 0]
ax.set_title(ar("الأنف من الأمام"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.plot([4.6, 4.2, 4.0, 4.3, 4.0], [9.0, 7.0, 5.0, 3.2, 2.0],
        color="black", lw=1.6)
ax.plot([5.4, 5.8, 6.0, 5.7, 6.0], [9.0, 7.0, 5.0, 3.2, 2.0],
        color="black", lw=1.6)
ax.add_patch(Ellipse((3.4, 2.2), 1.6, 0.9, facecolor="none",
                     edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((6.6, 2.2), 1.6, 0.9, facecolor="none",
                     edgecolor="black", lw=1.2))
ax.text(5, 0.6, ar("خطان ينحنيان للداخل ثم للخارج"), ha="center", fontsize=10)
ax = axes[0, 1]
ax.set_title(ar("العين"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Ellipse((5, 5.5), 5.0, 2.6, facecolor="white",
                     edgecolor="black", lw=1.6))
ax.add_patch(Circle((5, 5.5), 1.5, facecolor="#7FA8C9", edgecolor="black",
                    lw=1.2))
ax.add_patch(Circle((5, 5.5), 0.7, facecolor="black"))
ax.plot([2.5, 7.5], [7.6, 7.6], color="black", lw=1.4)
ax.plot([2.2, 3.0, 5.0, 7.0, 7.8], [8.6, 9.2, 9.3, 9.2, 8.6],
        color="black", lw=1.4)
ax.text(5, 1.2, ar("كرة فيها قزحية وبؤبؤ يضيق في الضوء"), ha="center",
        fontsize=10)
ax = axes[1, 0]
ax.set_title(ar("الأذن"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
t = np.linspace(0, 1.6 * np.pi, 80)
ax.plot(5 + 2.2 * np.cos(t) * 0.9, 5 + 2.8 * np.sin(t), color="black", lw=1.6)
ax.plot(5 + 1.3 * np.cos(t) * 0.9, 5 + 1.8 * np.sin(t), color="black", lw=1.2)
ax.add_patch(Circle((5.6, 4.2), 0.5, facecolor="none", edgecolor="black",
                    lw=1.2))
ax.text(5, 0.8, ar("حلزون وحفر منحنية وشحمة"), ha="center", fontsize=10)
ax = axes[1, 1]
ax.set_title(ar("الفم"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.plot([2.0, 3.5, 5.0, 6.5, 8.0], [6.0, 6.8, 6.2, 6.8, 6.0],
        color="black", lw=1.6)
ax.plot([2.0, 3.5, 5.0, 6.5, 8.0], [5.4, 4.9, 5.0, 4.9, 5.4],
        color="black", lw=1.6)
ax.plot([2.0, 3.0, 5.0, 7.0, 8.0], [3.6, 3.0, 3.1, 3.0, 3.6],
        color="black", lw=1.4)
ax.text(5, 1.2, ar("أربعة خطوط تحدد الشفتين"), ha="center", fontsize=10)
save(fig, "ganz-fig3-face-features.png")


# ---------------------------------------------------------------- figure 4
# Composition schemes: diagonal, triangle, diamond, circle, serpentine,
# central light.
fig, axes = plt.subplots(2, 3, figsize=(12, 8))
fig.suptitle(ar("مخططات التكوين: التركيز والتوازن والتكرار"), fontsize=15)
schemes = [
    ("القطر", "diag"), ("المثلث", "tri"), ("المعين", "diamond"),
    ("الدائرة", "circle"), ("الخط الثعباني", "serp"), ("الضوء المركزي", "central"),
]
for ax, (name, kind) in zip(axes.flat, schemes):
    ax.set_title(ar(name), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#F7F3EA",
                           edgecolor="black", lw=1.2))
    if kind == "diag":
        ax.plot([0.5, 9.5], [9.5, 0.5], color="black", lw=1.2, ls="--")
        ax.add_patch(Polygon([(0.5, 0.5), (9.5, 0.5), (0.5, 9.5)],
                             closed=True, facecolor="#3A3A3A", alpha=0.55))
        ax.add_patch(Circle((7.5, 7.5), 1.0, facecolor="#D9A441",
                            edgecolor="black", lw=1))
    elif kind == "tri":
        ax.add_patch(Polygon([(5, 8.5), (1.5, 1.5), (8.5, 1.5)],
                             closed=True, facecolor="none", edgecolor="black",
                             lw=1.5))
        ax.add_patch(Circle((5, 6.5), 0.9, facecolor="#D9A441",
                            edgecolor="black", lw=1))
        ax.add_patch(Circle((3.2, 2.6), 0.6, facecolor="#7FA8C9",
                            edgecolor="black", lw=1))
        ax.add_patch(Circle((6.8, 2.6), 0.6, facecolor="#7FA8C9",
                            edgecolor="black", lw=1))
    elif kind == "diamond":
        ax.add_patch(Polygon([(5, 9.0), (8.5, 5.0), (5, 1.0), (1.5, 5.0)],
                             closed=True, facecolor="none", edgecolor="black",
                             lw=1.5))
        ax.add_patch(Circle((5, 5.0), 0.9, facecolor="#D9A441",
                            edgecolor="black", lw=1))
        ax.add_patch(Circle((5, 7.6), 0.5, facecolor="#7FA8C9",
                            edgecolor="black", lw=1))
        ax.add_patch(Circle((5, 2.6), 0.5, facecolor="#7FA8C9",
                            edgecolor="black", lw=1))
    elif kind == "circle":
        ax.add_patch(Circle((5, 5), 3.6, facecolor="none", edgecolor="black",
                            lw=1.5))
        for ang in [20, 90, 160, 230, 300]:
            r = np.deg2rad(ang)
            ax.add_patch(Circle((5 + 3.6 * np.cos(r), 5 + 3.6 * np.sin(r)),
                                0.6, facecolor="#7FA8C9", edgecolor="black",
                                lw=1))
        ax.add_patch(Circle((5, 5), 0.9, facecolor="#D9A441",
                            edgecolor="black", lw=1))
    elif kind == "serp":
        xs = np.linspace(1.0, 9.0, 100)
        ys = 5 + 2.8 * np.sin((xs - 1.0) / 8.0 * 2 * np.pi)
        ax.plot(xs, ys, color="black", lw=1.6)
        for x, y in [(2.0, 7.2), (4.0, 3.0), (6.0, 7.2), (8.0, 3.0)]:
            ax.add_patch(Circle((x, y), 0.7, facecolor="#7FA8C9",
                                edgecolor="black", lw=1))
    else:
        ax.add_patch(Circle((5, 5), 1.6, facecolor="#F2D06B",
                            edgecolor="black", lw=1.2))
        ax.add_patch(Circle((5, 5), 3.4, facecolor="none", edgecolor="black",
                            lw=1.0, ls="--"))
        ax.add_patch(Circle((5, 5), 4.2, facecolor="none", edgecolor="black",
                            lw=0.8, ls=":"))
fig.text(0.5, 0.02, ar("لا يوضع الموضوع الرئيسي في المركز تماما"),
         ha="center", fontsize=11)
save(fig, "ganz-fig4-composition.png")


# ---------------------------------------------------------------- figure 5
# Landscape: sky lightest, tree trunk = sum of branches, mirror water,
# distant blue hills.
fig, ax = plt.subplots(figsize=(12, 7))
fig.suptitle(ar("المنظر الطبيعي: السماء أفتح شيء والماء مرآة"), fontsize=15)
ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis("off")
sky = np.linspace(0, 1, 100).reshape(1, -1)
ax.imshow(sky, extent=(0, 12, 5.5, 10), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "sky", ["#DCE9F5", "#8FB8D8"]))
ax.add_patch(Circle((9.5, 8.6), 0.55, facecolor="#FFF3C4",
                    edgecolor="#E8C86A", lw=1.2))
for cx, cy, r in [(2.5, 8.8, 1.1), (4.0, 8.4, 0.9), (6.0, 9.0, 1.0)]:
    ax.add_patch(Ellipse((cx, cy), 2 * r, 1.1 * r, facecolor="white",
                         edgecolor="none", alpha=0.85))
ax.add_patch(Polygon([(0, 5.5), (4, 7.0), (8, 6.2), (12, 7.2), (12, 5.5)],
                     closed=True, facecolor="#9FB8D8", edgecolor="none"))
ax.add_patch(Polygon([(0, 5.5), (12, 5.5), (12, 3.0), (0, 3.0)],
                     closed=True, facecolor="#7A9A5B", edgecolor="none"))
ax.add_patch(Polygon([(0, 3.0), (12, 3.0), (12, 0), (0, 0)],
                     closed=True, facecolor="#6FA8C9", edgecolor="none"))
ax.plot([3.0, 3.0], [3.0, 7.6], color="#5B4636", lw=7, solid_capstyle="round")
ax.plot([3.0, 1.8], [6.2, 7.8], color="#5B4636", lw=3)
ax.plot([3.0, 4.2], [6.6, 8.0], color="#5B4636", lw=3)
ax.plot([3.0, 3.6], [5.6, 7.0], color="#5B4636", lw=2)
ax.add_patch(Ellipse((3.0, 8.2), 4.6, 2.6, facecolor="#4E7A3A",
                     edgecolor="none"))
ax.add_patch(Ellipse((1.6, 7.6), 2.2, 1.4, facecolor="#5B8A45",
                     edgecolor="none"))
ax.plot([3.0, 3.0], [3.0, 1.4], color="#5B4636", lw=5, alpha=0.45)
ax.add_patch(Ellipse((3.0, 1.2), 4.2, 1.0, facecolor="#4E7A3A",
                     edgecolor="none", alpha=0.4))
ax.plot([9.5, 9.5], [3.0, 1.6], color="#FFF3C4", lw=2, alpha=0.8)
ax.text(9.3, 4.3, ar("الشجرة: الجذع يساوي مجموع فروعه"), ha="center",
        fontsize=10)
ax.text(9.5, 9.4, ar("السماء أفتح شيء"), ha="center", fontsize=11)
ax.text(8.0, 0.6, ar("الماء يعكس ما فوقه بنفس الحجم والمسافة"), ha="center",
        fontsize=11)
ax.text(1.2, 5.9, ar("البعيد مزرق"), ha="center", fontsize=10)
save(fig, "ganz-fig5-landscape.png")


# ---------------------------------------------------------------- figure 6
# Etching: five steps + biting time scale.
fig, axes = plt.subplots(2, 1, figsize=(11, 7), gridspec_kw={"height_ratios": [3, 1]})
fig.suptitle(ar("الحفر: من الأرضية الشمعية إلى أول طبعة"), fontsize=15)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
steps = [
    ("الأرضية", "شمع يسخن ويدخن"),
    ("الإبرة", "خط يكشف النحاس"),
    ("حمام الحمض", "واحد إلى ثلاثة"),
    ("الإيقاف", "الدقيق أولا"),
    ("الطباعة", "ورق مبلل ومكبس"),
]
for i, (name, note) in enumerate(steps):
    x = i * 2 + 0.2
    ax.add_patch(Rectangle((x, 2.2), 1.6, 2.2, facecolor="#EDE6D6",
                           edgecolor="black", lw=1.2))
    ax.text(x + 0.8, 3.9, ar(str(i + 1)), ha="center", fontsize=14)
    ax.text(x + 0.8, 3.1, ar(name), ha="center", fontsize=11)
    ax.text(x + 0.8, 2.5, ar(note), ha="center", fontsize=9)
    if i < 4:
        ax.annotate("", xy=(x + 1.9, 3.3), xytext=(x + 1.7, 3.3),
                    arrowprops=dict(arrowstyle="->", lw=1.5))
ax.text(5, 5.4, ar("الرسم ينعكس في الطبعة فاعكس خطوطك قبل الحفر"),
        ha="center", fontsize=11)
ax.text(5, 1.4, ar("الخط المحفور مقطعه يو فيحمل حبرا أكثر من الخط المنقوش في"),
        ha="center", fontsize=10)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")
ax.add_patch(Rectangle((0.5, 1.2), 9.0, 0.7, facecolor="#D9E2EC",
                       edgecolor="black", lw=1))
ax.add_patch(Rectangle((0.5, 1.2), 2.0, 0.7, facecolor="#7FA8C9",
                       edgecolor="black", lw=1))
ax.add_patch(Rectangle((7.0, 1.2), 2.5, 0.7, facecolor="#2E5A7A",
                       edgecolor="black", lw=1))
ax.text(1.5, 0.7, ar("سبع دقائق"), ha="center", va="top", fontsize=10)
ax.text(5.0, 0.7, ar("عض وسط"), ha="center", va="top", fontsize=10)
ax.text(8.25, 0.7, ar("ثلاثون دقيقة"), ha="center", va="top", fontsize=10)
ax.text(5, 2.5, ar("زمن العض في حمام الحمض النتريكي"), ha="center", fontsize=11)
save(fig, "ganz-fig6-etching.png")

print("All 6 figures written. OK")
