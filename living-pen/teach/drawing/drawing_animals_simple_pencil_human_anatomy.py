# -*- coding: utf-8 -*-
"""Demo for: drawing-animals-simple-pencil-human-anatomy.md
Six figures: lion build steps, 8-head canon, balance centres,
face egg, hand cylinders, foot arches. Arabic labels via
arabic_reshaper + python-bidi. Exit 0, regenerates 6 PNGs.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def setup(title):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar(title), fontsize=14)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")

# ---- Fig 1: lion build steps (general lines -> skeleton -> mane -> shade) ----
fig, axes = plt.subplots(1, 4, figsize=(12, 4))
titles = ["خطوط عامة", "هيكل عظمي", "جمجمة ولبدة", "تظليل بثلاثة مستويات"]
for ax, t in zip(axes, titles):
    ax.set_title(ar(t), fontsize=11)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
# panel 1: general lines
ax = axes[0]
ax.plot([1, 9], [7, 7], "k-", lw=1, alpha=.5)
ax.add_patch(mpatches.Circle((7.5, 7), 1.2, fill=False, lw=1, alpha=.5))
ax.add_patch(mpatches.Rectangle((2, 4.5), 5, 2.5, fill=False, lw=1, alpha=.5))
ax.plot([2.5, 2.5, 7, 7], [4.5, 2, 2, 4.5], "k-", lw=1, alpha=.5)
# panel 2: skeleton
ax = axes[1]
ax.plot([2, 8], [6, 6], "k-", lw=1.5)
ax.add_patch(mpatches.Circle((8, 6.5), 0.9, fill=False, lw=1.5))
ax.plot([2.5, 2.5], [6, 2], "k-", lw=1.5); ax.plot([7, 7], [6, 2], "k-", lw=1.5)
ax.plot([3, 7], [6, 6], "k--", lw=1)
# panel 3: skull + mane
ax = axes[2]
th = np.linspace(0, 2 * np.pi, 100)
ax.plot(8 + 2.0 * np.cos(th), 6 + 2.0 * np.sin(th), "k-", lw=1)
ax.add_patch(mpatches.Circle((8, 6), 1.0, fill=False, lw=1.5))
ax.plot([8, 8], [6, 6.8], "k-", lw=1)
ax.plot([7.4, 8.6], [6.4, 6.4], "k-", lw=1)
ax.add_patch(mpatches.Rectangle((2, 4.5), 5, 2.5, fill=False, lw=1.5))
# panel 4: hatching levels
ax = axes[3]
for i, (y0, n, lw) in enumerate([(8, 8, 1), (5.5, 12, 1), (3, 16, 1.4)]):
    for j in range(n):
        x = 1 + j * 0.65
        ax.plot([x, x + 0.9], [y0, y0 - 0.9], "k-", lw=lw, alpha=.7)
    ax.text(5, y0 + 0.6, ar(f"مستوى {i + 1}"), ha="center", fontsize=9)
fig.suptitle(ar("بناء الأسد: من الخطوط العامة إلى التظليل"), fontsize=14)
fig.tight_layout()
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig1_lion.png")

# ---- Fig 2: 8-head canon ----
fig, ax = setup("الجسم المثالي: ثمانية رؤوس")
for i in range(9):
    y = 8 - i
    ax.plot([3.4, 6.6], [y, y], "k--", lw=.7, alpha=.6)
    ax.text(6.8, y, str(i), fontsize=9, va="center")
ax.add_patch(mpatches.Ellipse((5, 7.5), 1.0, 1.0, fill=False, lw=1.5))  # head
ax.plot([5, 5], [7, 5.5], "k-", lw=1.5)  # spine
ax.add_patch(mpatches.Ellipse((5, 5.0), 1.8, 0.9, fill=False, lw=1.5))  # pelvis
ax.add_patch(mpatches.Ellipse((5, 6.3), 1.8, 1.2, fill=False, lw=1.5))  # ribcage
ax.plot([4.1, 3.4], [6.8, 5.0], "k-", lw=1.5); ax.plot([5.9, 6.6], [6.8, 5.0], "k-", lw=1.5)
ax.plot([4.6, 4.2], [4.6, 0], "k-", lw=1.5); ax.plot([5.4, 5.8], [4.6, 0], "k-", lw=1.5)
ax.text(5, 8.6, ar("الرأس = وحدة القياس"), ha="center", fontsize=10)
ax.text(2.2, 5.0, ar("الحوض 3-4"), fontsize=9, va="center")
ax.text(2.2, 2.0, ar("الركبة 6"), fontsize=9, va="center")
ax.text(2.2, 6.0, ar("الحلمتان 2"), fontsize=9, va="center")
ax.set_xlim(0, 9); ax.set_ylim(-0.5, 9.2)
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig2_canon.png")

# ---- Fig 3: balance: CoG vs CoS ----
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, t in zip(axes, ["متوازن", "مائل بثقل على رجل واحدة"]):
    ax.set_title(ar(t), fontsize=12)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
ax = axes[0]
ax.plot([3, 7], [1, 1], "k-", lw=2)  # ground
ax.plot([5, 5], [1, 9], "g--", lw=1.2)
ax.add_patch(mpatches.Circle((5, 8.2), 0.7, fill=False, lw=1.5))
ax.plot([5, 5], [7.5, 4.5], "k-", lw=1.5)
ax.plot([4.3, 4.3], [4.5, 1], "k-", lw=1.5); ax.plot([5.7, 5.7], [4.5, 1], "k-", lw=1.5)
ax.plot(5, 5.5, "ro"); ax.text(5.4, 5.5, ar("مركز الثقل"), fontsize=9, va="center")
ax.plot(5, 1, "bo"); ax.text(5.4, 1.0, ar("مركز الدعم"), fontsize=9, va="center")
ax = axes[1]
ax.plot([2, 8], [1, 1], "k-", lw=2)
ax.plot([3.2, 3.2], [1, 9], "g--", lw=1.2)
ax.add_patch(mpatches.Circle((3.8, 8.2), 0.7, fill=False, lw=1.5))
ax.plot([3.8, 3.2], [7.5, 4.5], "k-", lw=1.5)
ax.plot([3.2, 3.2], [4.5, 1], "k-", lw=2)
ax.plot([3.2, 5.5], [4.5, 4.2], "k-", lw=1)
ax.plot(3.5, 5.5, "ro"); ax.text(3.9, 5.5, ar("مركز الثقل فوق الرجل الحاملة"), fontsize=9, va="center")
fig.suptitle(ar("التوازن: مركز الثقل ومركز الدعم"), fontsize=14)
fig.tight_layout()
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig3_balance.png")

# ---- Fig 4: face egg ----
fig, ax = setup("الوجه بيضة: مواضع الملامح")
th = np.linspace(0, 2 * np.pi, 200)
ax.plot(5 + 2.0 * np.cos(th), 5 + 2.6 * np.sin(th), "k-", lw=1.5)
ax.plot([5, 5], [2.4, 7.6], "k--", lw=.8)
ax.plot([3, 7], [5, 5], "k--", lw=.8)
ax.plot([4, 6], [5, 5], "k-", lw=1.2)  # eye line
ax.add_patch(mpatches.Ellipse((4.2, 5), 0.9, 0.35, fill=False, lw=1.2))
ax.add_patch(mpatches.Ellipse((5.8, 5), 0.9, 0.35, fill=False, lw=1.2))
ax.plot([5, 5], [5, 4.2], "k-", lw=1.2)  # nose
ax.plot([4.6, 5.4], [3.6, 3.6], "k-", lw=1.5)  # mouth
ax.text(7.4, 5, ar("العينان على الخط الأوسط"), fontsize=9, va="center")
ax.text(7.4, 4.2, ar("قاع الأنف نقطتان أسفل"), fontsize=9, va="center")
ax.text(7.4, 3.6, ar("الفم ثلاث نقاط أسفل"), fontsize=9, va="center")
ax.text(7.4, 6.8, ar("خط الشعر نقطتان فوق"), fontsize=9, va="center")
ax.set_xlim(0, 11); ax.set_ylim(2, 8)
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig4_face.png")

# ---- Fig 5: hand as palm + cylinders ----
fig, ax = setup("اليد: راحة وأصابع كأسطوانات")
ax.add_patch(mpatches.FancyBboxPatch((3.5, 2), 3, 3.4,
             boxstyle="round,pad=0.15", fill=False, lw=1.5))
ax.text(5, 3.7, ar("راحة اليد"), ha="center", fontsize=10)
for i, (x, h) in enumerate([(3.7, 3.2), (4.4, 3.8), (5.1, 3.6), (5.8, 3.0)]):
    ax.add_patch(mpatches.Rectangle((x, 5.4), 0.55, h, fill=False, lw=1.2))
    for j in range(1, 3):
        y = 5.4 + j * h / 3
        ax.plot([x, x + 0.55], [y, y], "k--", lw=.7)
ax.add_patch(mpatches.Rectangle((2.6, 4.2), 0.55, 2.0, angle=35, fill=False, lw=1.2))
ax.text(2.0, 6.6, ar("الإبهام مستقل"), fontsize=9)
th = np.linspace(0, np.pi, 60)
ax.plot(5 + 1.8 * np.cos(th), 8.9 + 0.5 * np.sin(th), "r--", lw=1)
ax.text(5, 9.6, ar("مفاصل الأصابع على أقواس"), ha="center", fontsize=9, color="r")
ax.set_xlim(0, 10); ax.set_ylim(1, 10.2)
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig5_hand.png")

# ---- Fig 6: foot arches ----
fig, ax = setup("القدم: ثلاثة أقواس")
x = np.linspace(1, 9, 200)
ax.plot(x, 3 + 0.8 * np.sin((x - 1) / 8 * np.pi), "k-", lw=1.5)
ax.plot([1, 9], [3, 3], "k--", lw=.8)
ax.annotate("", xy=(3, 3.6), xytext=(3, 3.0),
            arrowprops=dict(arrowstyle="<->", lw=1))
ax.text(3.2, 3.3, ar("القوس الطولي الداخلي"), fontsize=9, va="center")
ax.annotate("", xy=(7, 3.5), xytext=(7, 3.0),
            arrowprops=dict(arrowstyle="<->", lw=1))
ax.text(7.2, 3.25, ar("القوس الطولي الخارجي"), fontsize=9, va="center")
ax.plot([5, 5], [3.8, 5.2], "k-", lw=1)
ax.text(5, 5.5, ar("القوس المستعرض أعلى القدم"), ha="center", fontsize=9)
for i, xx in enumerate([8.2, 8.55, 8.9, 9.2]):
    ax.add_patch(mpatches.Circle((xx, 3.4 - i * 0.08), 0.18, fill=False, lw=1))
ax.add_patch(mpatches.Circle((7.7, 3.6), 0.35, fill=False, lw=1.2))
ax.text(7.7, 4.3, ar("الإبهام"), ha="center", fontsize=9)
ax.text(5, 2.2, ar("الأصابع تنحني نحو الأرض دائماً"), ha="center", fontsize=9)
ax.set_xlim(0, 10); ax.set_ylim(1.5, 6)
save(fig, "drawing_animals_simple_pencil_human_anatomy_fig6_foot.png")

print("OK - 6 figures regenerated")
