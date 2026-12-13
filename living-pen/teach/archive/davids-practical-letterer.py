#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hackes/Binger, Davids' Practical Letterer (1903) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson davids-practical-letterer.md):
  R1  few good tools beat many cheap ones
  R2  charge the brush, shape it, refill before it runs dry
  R3  strokes are continuous, never short and choppy
  R4  train the eye on a ruled grid, no pencil measuring
  R5  circles in two strokes, brush lifted past the join
  R6  capital widths group by relative size
  R7  spacing by letter width, centering by finger guide
  R8  flat stroke: whole pen edge touches, pressure makes width
  R9  shade parallel, thin, in one colour
  R10 layout: straight lines, few styles, one display line

Run:  python3 davids-practical-letterer.py
Outputs (in this directory):
  davids-fig1-strokes.png
  davids-fig2-proportion.png
  davids-fig3-circles.png
  davids-fig4-flat-stroke.png
  davids-fig5-layout.png
  davids-fig6-shading.png
"""
import os

import numpy as np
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
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- figure 1
# Initiating chart: the first lesson strokes in numbered order.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("لوحة البداية: ضربات مستقيمة بأرقام الترتيب"), fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.text(5, 9.4, ar("اليد ثابتة على الطاولة والحركة من الساعد والأصابع"),
        ha="center", fontsize=11)
# grid of cells: two rows of three
for r in range(2):
    for c in range(3):
        x0, y0 = 0.7 + c * 2.9, 2.4 + r * 3.4
        ax.add_patch(Rectangle((x0, y0), 2.5, 2.6, fill=False,
                               edgecolor="#999999", lw=1))
# Fig A: vertical strokes in order 5, 3, 2, 4
ax.text(1.9, 8.1, ar("أ"), ha="center", fontsize=12, weight="bold")
ax.plot([1.3, 1.3], [6.9, 7.7], color="black", lw=4)
ax.plot([1.9, 1.9], [6.9, 7.7], color="black", lw=4)
ax.plot([2.5, 2.5], [6.9, 7.7], color="black", lw=4)
ax.text(1.3, 6.5, "5", ha="center", fontsize=10)
ax.text(1.9, 6.5, "3", ha="center", fontsize=10)
ax.text(2.5, 6.5, "2", ha="center", fontsize=10)
# Fig B: horizontal lines made left to right
ax.text(4.8, 8.1, ar("ب"), ha="center", fontsize=12, weight="bold")
for i, y in enumerate([7.6, 7.3, 7.0]):
    ax.plot([3.8, 5.8], [y, y], color="black", lw=3)
    ax.annotate("", xy=(5.8, y), xytext=(5.4, y),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.5))
ax.text(4.8, 6.5, ar("من اليسار إلى اليمين"), ha="center", fontsize=10)
# Fig E/F: diagonal strokes right to left and left to right
ax.text(7.7, 8.1, ar("ج"), ha="center", fontsize=12, weight="bold")
ax.plot([7.0, 8.4], [7.7, 6.9], color="black", lw=3)
ax.plot([7.3, 8.7], [7.7, 6.9], color="black", lw=3)
ax.annotate("", xy=(7.0, 7.7), xytext=(7.4, 7.5),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.5))
ax.text(7.7, 6.5, ar("مائل من اليمين"), ha="center", fontsize=10)
# lower row: hand rest + no pencil + speed note
ax.text(1.9, 4.7, ar("د"), ha="center", fontsize=12, weight="bold")
ax.add_patch(Rectangle((0.9, 3.5), 2.0, 0.7, facecolor="#E8DCC8",
                       edgecolor="black", lw=1.2))
ax.text(1.9, 3.85, ar("راحة اليد"), ha="center", fontsize=11)
ax.text(1.9, 2.9, ar("ورقة نظيفة تحت اليد"), ha="center", fontsize=10)
ax.text(4.8, 4.7, ar("هـ"), ha="center", fontsize=12, weight="bold")
ax.text(4.8, 3.9, ar("بلا قلم رصاص"), ha="center", fontsize=12)
ax.text(4.8, 3.3, ar("العين تقيس المسافة"), ha="center", fontsize=10)
ax.text(4.8, 2.9, ar("بالتدريب لا بالقياس"), ha="center", fontsize=10)
ax.text(7.7, 4.7, ar("و"), ha="center", fontsize=12, weight="bold")
ax.text(7.7, 3.9, ar("السرعة أولا"), ha="center", fontsize=12)
ax.text(7.7, 3.3, ar("ابدأ بجرأة ولا تبالغ في الحذر"), ha="center", fontsize=10)
ax.text(7.7, 2.9, ar("عشر مرات لكل حركة"), ha="center", fontsize=10)
ax.text(5, 1.2, ar("الضربة الواحدة المستمرة خير من ضربات قصيرة متقطعة"),
        ha="center", fontsize=11)
save(fig, "davids-fig1-strokes.png")

# ---------------------------------------------------------------- figure 2
# Comparative widths of capitals, one inch as the unit.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("عرض الحروف الكبيرة: البوصة وحدة القياس"), fontsize=16)
groups = [
    ("أضيق حرف", "I", 1.0, "#1F5FBF"),
    ("حرف واحد", "J", 2.0, "#2E8B3A"),
    ("المجموعة الوسطى", "E F H L N P S T U V Z", 2.5, "#D62728"),
    ("المجموعة العريضة", "A B C D G K O Q R X Y", 2.75, "#F58220"),
    ("حرف واحد", "M", 3.0, "#7B4BA6"),
    ("أعرض حرف", "W", 3.5, "#8B4513"),
]
ypos = np.arange(len(groups))[::-1]
ax.barh(ypos, [g[2] for g in groups], height=0.55,
        color=[g[3] for g in groups], edgecolor="black", lw=1)
for y, g in zip(ypos, groups):
    ax.text(g[2] + 0.08, y, str(g[2]), va="center", fontsize=11)
    ax.text(0.05, y, g[1], va="center", fontsize=11, color="white",
            weight="bold")
ax.set_yticks(ypos)
ax.set_yticklabels([ar(g[0]) for g in groups], fontsize=11)
ax.set_xlabel(ar("العرض بالبوصة"), fontsize=11)
ax.set_xlim(0, 4.1)
ax.set_ylim(-0.6, len(groups) - 0.4)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.text(2.0, -0.55, ar("الحرف الأول هو الأضيق والباقي يقاس عليه بالعين"),
        ha="center", fontsize=10)
save(fig, "davids-fig2-proportion.png")

# ---------------------------------------------------------------- figure 3
# Circles in two strokes, interlocked circles, and the S curve.
fig, axes = plt.subplots(1, 3, figsize=(12, 7.2))
fig.suptitle(ar("الدائرة بضربتين والحرف المنحني بضربة واحدة"), fontsize=16)

ax = axes[0]
ax.set_title(ar("دائرة بضربتين"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
th = np.linspace(0, np.pi, 100)
ax.plot(5 + 3.2 * np.cos(th), 5 + 3.2 * np.sin(th), color="black", lw=3)
ax.plot(5 + 3.2 * np.cos(np.linspace(np.pi, 2 * np.pi, 100)),
        5 + 3.2 * np.sin(np.linspace(np.pi, 2 * np.pi, 100)),
        color="#D62728", lw=3)
ax.text(5, 8.9, ar("الضربة الأولى"), ha="center", fontsize=10)
ax.text(5, 1.0, ar("الضربة الثانية"), ha="center", fontsize=10)
ax.annotate("", xy=(8.2, 5), xytext=(7.2, 5.6),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.5))
ax.text(5, 5, ar("ارفع الفرشاة"), ha="center", fontsize=10)
ax.text(5, 4.2, ar("بعد نقطة اللقاء"), ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("دائرتان متشابكتان"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
c1 = Circle((3.8, 5), 2.6, fill=False, edgecolor="black", lw=3)
c2 = Circle((6.2, 5), 2.6, fill=False, edgecolor="#D62728", lw=3)
ax.add_patch(c1); ax.add_patch(c2)
ax.text(5, 8.9, ar("تتداخل الضربات عند اللقاء"), ha="center", fontsize=10)
ax.text(5, 1.0, ar("ثم اعكس الاتجاه"), ha="center", fontsize=10)

ax = axes[2]
ax.set_title(ar("حرف سين بضربة واحدة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
t = np.linspace(0, 1, 200)
x = 5 + 2.6 * np.sin(t * 2 * np.pi * 0.9)
y = 8.2 - t * 6.4
ax.plot(x, y, color="black", lw=3)
ax.annotate("", xy=(x[-1], y[-1]), xytext=(x[-2], y[-2]),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.5))
ax.text(5, 9.2, ar("ابدأ من الأعلى"), ha="center", fontsize=10)
ax.text(5, 1.0, ar("وانته بسرعة دون توقف"), ha="center", fontsize=10)
save(fig, "davids-fig3-circles.png")

# ---------------------------------------------------------------- figure 4
# Flat stroke: whole pen edge touches; pressure changes the width.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الضربة المسطحة: حافة القلم كلها تلمس الورق"), fontsize=16)

ax = axes[0]
ax.set_title(ar("الضغط يصنع السمك"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# three strokes: thin, medium, thick - drawn as tapered polygons
ax.add_patch(Polygon([(1.5, 8.5), (2.0, 8.5), (2.0, 2.0), (1.5, 2.0)],
                     closed=True, facecolor="black"))
ax.text(1.75, 1.3, ar("رفيع"), ha="center", fontsize=11)
ax.add_patch(Polygon([(4.2, 8.5), (5.6, 8.5), (5.6, 2.0), (4.2, 2.0)],
                     closed=True, facecolor="black"))
ax.text(4.9, 1.3, ar("متوسط"), ha="center", fontsize=11)
ax.add_patch(Polygon([(7.2, 8.5), (9.3, 8.5), (9.3, 2.0), (7.2, 2.0)],
                     closed=True, facecolor="black"))
ax.text(8.25, 1.3, ar("سميك"), ha="center", fontsize=11)
ax.text(5, 9.3, ar("اضغط أكثر للخط العريض وخفف للخط الرفيع"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("حرف بحافة مسطحة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# stylised letter C built from a thick arc and thin terminals
th = np.linspace(np.pi * 0.25, np.pi * 1.75, 120)
ax.plot(5 + 3.0 * np.cos(th), 5 + 3.0 * np.sin(th), color="black", lw=14,
        solid_capstyle="butt")
ax.plot(5 + 3.0 * np.cos(th), 5 + 3.0 * np.sin(th), color="black", lw=2)
ax.text(5, 9.3, ar("كل جزء من الحافة يلمس الورق"), ha="center", fontsize=10)
ax.text(5, 1.0, ar("مهما كان الخط رفيعا"), ha="center", fontsize=10)
save(fig, "davids-fig4-flat-stroke.png")

# ---------------------------------------------------------------- figure 5
# Show-card layout: margins, centering, display line, few styles.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("تخطيط بطاقة العرض: هامش واسع وسطر عرض واحد"), fontsize=16)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# the card
ax.add_patch(Rectangle((0.8, 1.0), 8.4, 8.0, facecolor="#FDF6E3",
                       edgecolor="black", lw=2))
# margin guides (dashed)
ax.plot([1.6, 8.4], [8.2, 8.2], color="#D62728", lw=1, ls=(0, (4, 3)))
ax.plot([1.6, 8.4], [1.8, 1.8], color="#D62728", lw=1, ls=(0, (4, 3)))
ax.plot([1.6, 1.6], [1.8, 8.2], color="#D62728", lw=1, ls=(0, (4, 3)))
ax.plot([8.4, 8.4], [1.8, 8.2], color="#D62728", lw=1, ls=(0, (4, 3)))
ax.text(5, 8.6, ar("هامش واسع من كل الجهات"), ha="center", fontsize=11,
        color="#D62728")
# display line in capitals (stylised blocks)
ax.text(5, 7.0, ar("سطر العرض بحروف كبيرة"), ha="center", fontsize=14,
        weight="bold")
ax.plot([2.2, 7.8], [6.4, 6.4], color="black", lw=1)
ax.text(5, 5.6, ar("كلمة الجذب بخط عريض"), ha="center", fontsize=12)
ax.text(5, 4.8, ar("بقية النص بحروف أصغر"), ha="center", fontsize=11)
ax.text(5, 4.0, ar("بأقل عدد من الكلمات"), ha="center", fontsize=11)
ax.plot([3.0, 7.0], [3.4, 3.4], color="black", lw=1)
ax.text(5, 2.7, ar("خطوط مستقيمة وأسلوب واحد أو اثنان"), ha="center",
        fontsize=11)
ax.text(5, 0.5, ar("ارسم الكلمات بخطوط باهتة أولا ثم اكتب فوقها بالفرشاة"),
        ha="center", fontsize=10)
save(fig, "davids-fig5-layout.png")

# ---------------------------------------------------------------- figure 6
# Shading and colour combinations for show-cards.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("التظليل ومزج الألوان على بطاقة العرض"), fontsize=16)

ax = axes[0]
ax.set_title(ar("تظليل مواز من جهة واحدة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# block letter A: black body + grey offset shade
ax.add_patch(Polygon([(2.0, 2.0), (5.0, 8.5), (8.0, 2.0), (6.8, 2.0),
                      (5.0, 6.2), (3.2, 2.0)], closed=True,
                     facecolor="#BBBBBB", edgecolor="none"))
ax.add_patch(Polygon([(1.6, 2.4), (4.6, 8.9), (7.6, 2.4), (6.4, 2.4),
                      (4.6, 6.6), (2.8, 2.4)], closed=True,
                     facecolor="black", edgecolor="none"))
ax.text(4.6, 4.0, ar("أ"), ha="center", va="center", fontsize=12,
        color="white", weight="bold")
ax.text(5, 1.3, ar("ظل رمادي مواز للحرف"), ha="center", fontsize=10)
ax.text(5, 9.3, ar("دهان سائل يتدفق بسهولة"), ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("تركيبات لونية ناجحة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
combos = [
    ("أبيض على أسود", "white", "black"),
    ("أسود على أبيض", "black", "white"),
    ("ذهبي على أحمر داكن", "#C9A227", "#7A1F1F"),
    ("أبيض وذهبي على أخضر داكن", "white", "#1E4D2B"),
    ("أسود مظلل بالأبيض", "black", "#3E6B8E"),
]
for i, (name, fg, bg) in enumerate(combos):
    y = 8.2 - i * 1.55
    ax.add_patch(Rectangle((0.6, y - 0.55), 8.8, 1.1, facecolor=bg,
                           edgecolor="black", lw=1))
    ax.text(5, y, ar(name), ha="center", va="center", fontsize=11,
            color=fg, weight="bold")
ax.text(5, 0.5, ar("لون واحد للبطاقة كلها غالبا يكفي"), ha="center",
        fontsize=10)
save(fig, "davids-fig6-shading.png")

print("done")
