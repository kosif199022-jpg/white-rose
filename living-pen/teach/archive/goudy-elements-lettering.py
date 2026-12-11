# -*- coding: utf-8 -*-
"""Goudy, Elements of Lettering (1922) — demo figures.
Rebuilds the book's procedures in code: O construction, geometry
as building blocks, Trajan capitals, optical spacing, old vs modern
contrast, and decorative forms. All labels are Arabic, shaped with
arabic_reshaper + python-bidi. Run: python3 goudy-elements-lettering.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text):
    ax.set_title(ar(text), fontsize=15, pad=12)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(path))
    return path


# ---- Figure 1: O constructed in its square ---------------------------
fig, ax = plt.subplots(figsize=(7, 7))
ax.set_xlim(-0.2, 2.2)
ax.set_ylim(-0.2, 2.2)
ax.set_aspect("equal")
ax.axis("off")
title(ax, "بناء الواو في مربعها")
sq = mpatches.Rectangle((0, 0), 2, 2, fill=False, lw=1.5, edgecolor="black")
ax.add_patch(sq)
ax.plot([0, 2], [1, 1], color="gray", lw=1, ls="--")
ax.plot([1, 1], [0, 2], color="gray", lw=1, ls="--")
for cx in (0.5, 1.5):
    ax.add_patch(Circle((cx, 1), 0.5, fill=False, lw=1.2,
                        edgecolor="#2a6ea6", ls="--"))
    ax.plot(cx, 1, "o", color="#2a6ea6", ms=5)
# hand-shaped O: ellipse outline, slightly narrower, drawn free
ax.add_patch(Ellipse((1, 1), 1.7, 1.9, fill=False, lw=3.5, edgecolor="black"))
ax.text(0.12, 1.82, ar("قطر"), ha="left", fontsize=11, color="#2a6ea6")
ax.text(1.88, 1.82, ar("دائرتان"), ha="right", fontsize=11, color="#2a6ea6")
ax.text(1, -0.18, ar("تشكيل باليد إلى تناسب أعدل"), ha="center", fontsize=12)
save(fig, "goudy-fig1-o-construction.png")

# ---- Figure 2: geometry as building blocks ---------------------------
fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
for a in axes:
    a.set_aspect("equal")
    a.axis("off")
title(axes[0], "دوائر")
axes[0].add_patch(Circle((0.5, 0.5), 0.32, fill=False, lw=3))
axes[0].set_xlim(0, 1)
axes[0].set_ylim(0, 1)
title(axes[1], "أقواس")
th = np.linspace(0, np.pi * 1.2, 100)
axes[1].plot(0.5 + 0.35 * np.cos(th), 0.5 + 0.35 * np.sin(th), lw=3)
axes[1].set_xlim(0, 1)
axes[1].set_ylim(0, 1)
title(axes[2], "خطوط مستقيمة")
axes[2].plot([0.2, 0.2, 0.8, 0.8], [0.15, 0.85, 0.85, 0.15], lw=3, color="black")
axes[2].plot([0.2, 0.8], [0.5, 0.5], lw=2, color="black")
axes[2].set_xlim(0, 1)
axes[2].set_ylim(0, 1)
title(axes[3], "الهندسة وحدها لا تكفي")
axes[3].add_patch(Ellipse((0.5, 0.5), 0.55, 0.75, fill=False, lw=3))
axes[3].plot([0.5, 0.5], [0.15, 0.85], lw=1.2, ls="--", color="#b03a2e")
axes[3].set_xlim(0, 1)
axes[3].set_ylim(0, 1)
fig.suptitle(ar("الحروف دوائر وأقواس وخطوط مستقيمة"), fontsize=15, y=1.02)
fig.tight_layout()
save(fig, "goudy-fig2-geometry.png")

# ---- Figure 3: Trajan capitals ---------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.2)
ax.axis("off")
ax.set_title(ar("حروف حجرية رومانية"), fontsize=15, pad=12)
ax.plot([0.3, 9.7], [3.6, 3.6], color="gray", lw=1, ls="--")
ax.plot([0.3, 9.7], [0.6, 0.6], color="gray", lw=1, ls="--")
ax.text(0.5, 3.75, ar("خط الرأس"), fontsize=10, color="gray")
ax.text(0.5, 0.25, ar("خط القاعدة"), fontsize=10, color="gray")
for x, ch in [(1.6, "A"), (3.6, "R"), (5.6, "D"), (7.6, "O")]:
    ax.text(x, 0.7, ch, fontsize=110, family="DejaVu Serif",
            ha="center", va="bottom", color="black")
ax.text(8.9, 2.0, ar("ساق سميكة"), fontsize=11, color="#2a6ea6")
ax.text(8.9, 1.5, ar("خط شعر رفيع"), fontsize=11, color="#b03a2e")
ax.text(5, 0.05, ar("تناسب كلاسيكي وتباين مدروس"), ha="center", fontsize=11)
save(fig, "goudy-fig3-trajan.png")

# ---- Figure 4: optical vs mechanical spacing -------------------------
fig, axes = plt.subplots(2, 1, figsize=(9, 4.6))
for a in axes:
    a.set_xlim(0, 10)
    a.set_ylim(0, 2)
    a.axis("off")
axes[0].set_title(ar("تباعد آلي متساو"), fontsize=14)
axes[0].text(1.5, 0.3, "A", fontsize=64, family="DejaVu Serif", ha="center")
axes[0].text(4.0, 0.3, "V", fontsize=64, family="DejaVu Serif", ha="center")
axes[0].text(6.5, 0.3, "A", fontsize=64, family="DejaVu Serif", ha="center")
axes[0].text(9.0, 0.3, "V", fontsize=64, family="DejaVu Serif", ha="center")
axes[0].text(5, 1.75, ar("فراغ واسع بين الحروف"), ha="center",
             fontsize=11, color="#b03a2e")
axes[1].set_title(ar("تباعد بصري مضبوط"), fontsize=14)
axes[1].text(2.2, 0.3, "A", fontsize=64, family="DejaVu Serif", ha="center")
axes[1].text(3.6, 0.3, "V", fontsize=64, family="DejaVu Serif", ha="center")
axes[1].text(5.4, 0.3, "A", fontsize=64, family="DejaVu Serif", ha="center")
axes[1].text(6.8, 0.3, "V", fontsize=64, family="DejaVu Serif", ha="center")
axes[1].text(5, 1.75, ar("العين تحكم لا المسطرة"), ha="center",
             fontsize=11, color="#2a6ea6")
fig.tight_layout()
save(fig, "goudy-fig4-spacing.png")

# ---- Figure 5: old style vs modern contrast --------------------------
def draw_h(ax, x0, thick, thin, label, color):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title(ar(label), fontsize=13, color=color)
    # left stem thick, right stem thick, crossbar thin
    ax.add_patch(mpatches.Rectangle((x0, 0.3), thick, 2.6, color="black"))
    ax.add_patch(mpatches.Rectangle((x0 + 1.6, 0.3), thick, 2.6, color="black"))
    ax.add_patch(mpatches.Rectangle((x0, 1.45), 1.6 + thick, thin, color="black"))
    # serifs
    for sx in (x0, x0 + 1.6):
        ax.add_patch(mpatches.Rectangle((sx - 0.18, 2.9), thick + 0.36, thin,
                                        color="black"))
        ax.add_patch(mpatches.Rectangle((sx - 0.18, 0.3), thick + 0.36, thin,
                                        color="black"))


fig, axes = plt.subplots(1, 3, figsize=(10, 4.0))
draw_h(axes[0], 0.5, 0.42, 0.16, "طراز قديم", "#2a6ea6")
draw_h(axes[1], 0.5, 0.55, 0.06, "طراز حديث", "#b03a2e")
draw_h(axes[2], 0.5, 0.48, 0.14, "غودي الحديث", "#1e7a34")
fig.suptitle(ar("تباين الساق وخط الشعر"), fontsize=15, y=1.04)
fig.tight_layout()
save(fig, "goudy-fig5-contrast.png")

# ---- Figure 6: decorative forms --------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
for a in axes:
    a.set_aspect("equal")
    a.axis("off")
axes[0].set_title(ar("لومباردي"), fontsize=14)
axes[0].add_patch(mpatches.Rectangle((0.25, 0.15), 0.5, 0.7,
                                     facecolor="#7a1f2b", edgecolor="none"))
axes[0].add_patch(Circle((0.5, 0.5), 0.22, facecolor="white", edgecolor="none"))
axes[0].text(0.5, 0.42, "A", fontsize=52, family="DejaVu Serif",
             ha="center", va="center", color="#7a1f2b", weight="bold")
axes[0].set_xlim(0, 1)
axes[0].set_ylim(0, 1)
axes[1].set_title(ar("قوطي"), fontsize=14)
for i, x in enumerate(np.linspace(0.12, 0.88, 7)):
    axes[1].add_patch(mpatches.Rectangle((x, 0.15), 0.07, 0.7, color="black"))
axes[1].plot([0.1, 0.9], [0.5, 0.5], color="black", lw=1)
axes[1].set_xlim(0, 1)
axes[1].set_ylim(0, 1)
axes[2].set_title(ar("زخرفة متدلية"), fontsize=14)
axes[2].text(0.5, 0.55, "Q", fontsize=64, family="DejaVu Serif",
             ha="center", va="center", style="italic")
t = np.linspace(0, 2 * np.pi, 200)
axes[2].plot(0.5 + 0.38 * np.cos(t), 0.5 + 0.38 * np.sin(t) * 0.35,
             color="#b03a2e", lw=2)
axes[2].set_xlim(0, 1)
axes[2].set_ylim(0, 1)
fig.suptitle(ar("زخرفة في موضعها وباعتدال"), fontsize=15, y=1.02)
fig.tight_layout()
save(fig, "goudy-fig6-decorative.png")

print("done")
