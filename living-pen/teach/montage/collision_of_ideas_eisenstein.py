"""Demo for W10-182: Sergei Eisenstein, Collision of Ideas (mini-lesson).

Builds 5 figures from the excerpt itself. The excerpt is a 4-page
theoretical essay with NO numeric data, so every number in the figures
is ILLUSTRATIVE (a teaching scale chosen by the lesson, not a number
from the book) -- see the lesson's Honesty Note.

  fig1 - collision vs linkage: two pieces collide and a third concept
         is born; linkage is only bricks in a chain.
  fig2 - the five conflicts inside the frame (illustrative intensity).
  fig3 - near-antagonistic pairs of pieces (illustrative contrast).
  fig4 - montage pieces as engine explosions driving the film forward.
  fig5 - the two unexpected conflicts: object vs dimension (distorted
         lens) and event vs duration (slow motion).

Run:  python3 collision_of_ideas_eisenstein.py
Output: collision_of_ideas_fig1.png .. collision_of_ideas_fig5.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, Ellipse
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")
plt.rcParams.update({"font.size": 11, "axes.titlesize": 13, "axes.labelsize": 11})


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text):
    ax.set_title(ar(text), fontproperties=FONTB, pad=12)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120)
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} too small: {size}"
    print(f"{name}: {size} bytes")
    return path


# ---------------------------------------------------------------- fig1
# Collision (two pieces -> third concept) vs linkage (bricks in a chain)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Rectangle((0.6, 2.4), 2.2, 1.4, facecolor="#7b2d5b", edgecolor="black"))
ax.add_patch(Rectangle((7.2, 2.4), 2.2, 1.4, facecolor="#2e5e4e", edgecolor="black"))
ax.text(1.7, 3.1, ar("قطعة"), ha="center", va="center",
        fontproperties=FONT, color="white")
ax.text(8.3, 3.1, ar("قطعة"), ha="center", va="center",
        fontproperties=FONT, color="white")
ax.add_patch(FancyArrowPatch((2.9, 3.1), (4.6, 3.1), arrowstyle="-|>",
                             mutation_scale=22, color="#7b2d5b", lw=2.5))
ax.add_patch(FancyArrowPatch((7.1, 3.1), (5.4, 3.1), arrowstyle="-|>",
                             mutation_scale=22, color="#2e5e4e", lw=2.5))
ax.plot([5.0], [3.1], marker="*", markersize=42, color="#c9a227",
        markeredgecolor="black")
ax.text(5.0, 4.9, ar("مفهوم ثالث يولد"), ha="center", fontproperties=FONTB)
ax.text(5.0, 0.7, ar("التصادم"), ha="center", fontproperties=FONTB, fontsize=13)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
for i in range(4):
    ax.add_patch(Rectangle((0.7 + i * 2.25, 2.4), 2.0, 1.4,
                           facecolor="#8a8a8a", edgecolor="black"))
ax.text(5.0, 4.9, ar("لا شيء جديد يولد"), ha="center", fontproperties=FONTB)
ax.text(5.0, 0.7, ar("الربط"), ha="center", fontproperties=FONTB, fontsize=13)
ax.text(5.0, 1.6, ar("طوب في سلسلة"), ha="center", fontproperties=FONT)
fig.suptitle(ar("التصادم ضد الربط"), fontproperties=FONTB, fontsize=15)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "collision_of_ideas_fig1.png")

# ---------------------------------------------------------------- fig2
# Five conflicts inside the frame (illustrative intensity 0-10)
conflicts = ["الاتجاهات", "المقاييس", "الأحجام", "الكتل", "الأعماق"]
values = [9, 7, 8, 6, 5]
fig, ax = plt.subplots(figsize=(9, 4.4))
bars = ax.barh([ar(c) for c in conflicts], values, color="#7b2d5b")
ax.set_xlim(0, 10)
ax.set_xlabel(ar("شدة توضيحية من عشرة"), fontproperties=FONT)
title(ax, "الصراعات الخمسة داخل الكادر")
for b, v in zip(bars, values):
    ax.text(v + 0.2, b.get_y() + b.get_height() / 2, str(v),
            va="center", fontsize=11)
ax.invert_yaxis()
fig.tight_layout()
save(fig, "collision_of_ideas_fig2.png")

# ---------------------------------------------------------------- fig3
# Near-antagonistic pairs of pieces (illustrative contrast 0-10)
pairs = ["قريبة وبعيدة", "ظلمة ونور", "حجم ومساحة", "اتجاهات متنوعة"]
first = [9, 8, 7, 8]
second = [3, 2, 4, 3]
x = np.arange(len(pairs))
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.bar(x - 0.2, first, 0.4, label=ar("القطعة الأولى"), color="#7b2d5b")
ax.bar(x + 0.2, second, 0.4, label=ar("القطعة الثانية"), color="#2e5e4e")
ax.set_xticks(x)
ax.set_xticklabels([ar(p) for p in pairs], fontproperties=FONT)
ax.set_ylim(0, 10)
ax.set_ylabel(ar("شدة توضيحية من عشرة"), fontproperties=FONT)
ax.legend(prop=FONT)
title(ax, "أزواج شبه متضادة من القطع")
fig.tight_layout()
save(fig, "collision_of_ideas_fig3.png")

# ---------------------------------------------------------------- fig4
# Engine explosions: impulses driving the film forward
t = np.arange(0, 11)
impulse = np.array([3, 5, 4, 7, 5, 8, 6, 9, 7, 10, 8], dtype=float)
forward = np.cumsum(impulse)
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.stem(t, impulse, basefmt=" ", linefmt="#7b2d5b", markerfmt="o")
ax.set_xlabel(ar("زمن الفيلم"), fontproperties=FONT)
ax.set_ylabel(ar("دفعة الانفجار توضيحية"), fontproperties=FONT)
ax.set_ylim(0, 11)
ax2 = ax.twinx()
ax2.plot(t, forward, color="#c9a227", lw=2.5, marker="s", markersize=4)
ax2.set_ylabel(ar("تقدم الفيلم الكلي توضيحي"), fontproperties=FONT)
ax2.set_ylim(0, 75)
title(ax, "دفعات المحرك تدفع الفيلم إلى الأمام")
fig.tight_layout()
save(fig, "collision_of_ideas_fig4.png")

# ---------------------------------------------------------------- fig5
# Unexpected conflicts: object vs dimension, event vs duration
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Circle((2.6, 3.0), 1.3, facecolor="#2e5e4e", edgecolor="black"))
ax.text(2.6, 1.2, ar("الشيء كما هو"), ha="center", fontproperties=FONT)
ax.add_patch(Ellipse((7.4, 3.0), 3.6, 1.5, facecolor="#7b2d5b", edgecolor="black"))
ax.text(7.4, 1.2, ar("الشيء بعدسة مشوهة"), ha="center", fontproperties=FONT)
ax.annotate("", xy=(5.6, 3.0), xytext=(4.0, 3.0),
            arrowprops=dict(arrowstyle="-|>", color="black", lw=2))
ax.set_title(ar("الشيء ضد بعده"), fontproperties=FONTB)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Rectangle((1.0, 4.0), 8.0, 0.9, facecolor="#2e5e4e", edgecolor="black"))
ax.text(5.0, 4.45, ar("الحدث في زمنه الطبيعي"), ha="center", va="center",
        fontproperties=FONT, color="white")
ax.add_patch(Rectangle((1.0, 2.4), 8.0, 0.9, facecolor="#7b2d5b", edgecolor="black"))
ax.text(5.0, 2.85, ar("الحدث نفسه بحركة بطيئة"), ha="center", va="center",
        fontproperties=FONT, color="white")
ax.text(5.0, 1.4, ar("المدة تتمدد والمعنى يتغير"), ha="center", fontproperties=FONT)
ax.set_title(ar("الحدث ضد مدته"), fontproperties=FONTB)
fig.suptitle(ar("الصراعان غير المتوقعين"), fontproperties=FONTB, fontsize=15)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "collision_of_ideas_fig5.png")

print("ALL CHECKS PASSED: 5 figures written")
