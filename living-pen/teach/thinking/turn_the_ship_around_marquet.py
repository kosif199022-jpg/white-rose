#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the lesson on L. David Marquet, Turn the Ship Around!
Source read in full: Scribd doc 972434621, Bookey chapter-by-chapter
summary (text layer lines 0-1539). The book itself was NOT read; this
is a summary-lesson. All figures are original code-drawn diagrams of
the ideas in the summary. Every number in the figures is an
ILLUSTRATIVE model number (labelled in the figure), not a measurement
from the book or the submarine: the summary gives no numeric data.
Run: python3 turn_the_ship_around_marquet.py  (exit 0)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

C_DARK = "#1f3864"
C_MID = "#2e75b6"
C_LIGHT = "#bdd7ee"
C_GREEN = "#2e6f4e"
C_RED = "#b33939"
C_GOLD = "#bf8f00"
C_GREY = "#6b7280"


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"{name}: {size} bytes")
    assert size > 0, name
    return path


def check(name, cond, label):
    print(("PASS " if cond else "FAIL ") + name + " " + label)
    assert cond, name


# ---------------------------------------------------------------- fig 1
# Leader-follower vs leader-leader: where decisions sit.
# Illustrative index 0-100, not measured data.
def fig1_models():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    models = [ar("قائد وتابع"), ar("قائد وقائد")]
    at_leader = [90, 30]
    at_team = [10, 70]
    x = [0, 1]
    ax.bar(x, at_leader, 0.55, color=C_RED, label=ar("قرارات عند القائد"))
    ax.bar(x, at_team, 0.55, bottom=at_leader, color=C_GREEN,
           label=ar("قرارات عند الفريق"))
    for i in range(2):
        ax.text(x[i], at_leader[i] / 2, str(at_leader[i]),
                ha="center", va="center", fontsize=12,
                fontweight="bold", color="white")
        ax.text(x[i], at_leader[i] + at_team[i] / 2, str(at_team[i]),
                ha="center", va="center", fontsize=12,
                fontweight="bold", color="white")
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=12)
    ax.set_ylim(0, 108)
    ax.set_ylabel(ar("مؤشر توضيحي من 100"))
    ax.set_title(ar("أين يجلس القرار؟ نموذجان للقيادة"), fontsize=13,
                 fontweight="bold", color=C_DARK)
    ax.legend(fontsize=10, loc="center")
    ax.text(0.5, -14, ar("أرقام توضيحية فقط، لشرح الفكرة لا لقياس واقع"),
            ha="center", fontsize=9, color=C_GREY, transform=ax.transData)
    fig.tight_layout()
    return save(fig, "turn_the_ship_around_marquet_fig1.png")


# ---------------------------------------------------------------- fig 2
# The "I intend to" pipeline: five steps, left to right in reading order.
def fig2_intent():
    fig, ax = plt.subplots(figsize=(9.5, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    steps = [
        (ar("لاحظ الموقف"), C_LIGHT),
        (ar("أعلن نيتك"), C_MID),
        (ar("فكر بصوت عال"), "#7fb3d5"),
        (ar("ناقش وصحح"), C_GOLD),
        (ar("نفذ بثقة"), C_GREEN),
    ]
    for i, (label, color) in enumerate(steps):
        x0 = 0.25 + i * 1.95
        ax.add_patch(FancyBboxPatch((x0, 1.15), 1.7, 1.1,
                                    boxstyle="round,pad=0.06",
                                    facecolor=color, edgecolor=C_DARK, lw=1.4))
        ax.text(x0 + 0.85, 1.7, label, ha="center", va="center",
                fontsize=11, fontweight="bold",
                color="white" if color in (C_MID, C_GREEN) else C_DARK)
        if i < 4:
            ax.add_patch(FancyArrowPatch((x0 + 1.72, 1.7), (x0 + 1.93, 1.7),
                                         arrowstyle="->", mutation_scale=16,
                                         color=C_DARK, lw=1.6))
    ax.text(5, 3.05, ar("من أمر يطاع إلى نية تعلن: مسار أنا أنوي أن"),
            ha="center", fontsize=13, fontweight="bold", color=C_DARK)
    ax.text(5, 0.55, ar("النية المعلنة تحول التابع السلبي إلى قائد يملك قراره"),
            ha="center", fontsize=10, color=C_GREY)
    fig.tight_layout()
    return save(fig, "turn_the_ship_around_marquet_fig2.png")


# ---------------------------------------------------------------- fig 3
# Three pillars + competence must rise as authority is delegated.
# Illustrative curves, not measured data.
def fig3_pillars():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.4))
    ax = axes[0]
    pillars = [ar("التحكم"), ar("الكفاءة"), ar("الوضوح")]
    ax.barh(pillars, [100, 100, 100], color=[C_MID, C_GREEN, C_GOLD],
            height=0.55)
    for i, v in enumerate([ar("إعادة توزيع"), ar("رفع المهارة"), ar("فهم الغاية")]):
        ax.text(50, i, v, ha="center", va="center", fontsize=10,
                fontweight="bold", color="white")
    ax.set_xlim(0, 100)
    ax.set_xlabel(ar("الركائز الثلاث معا"))
    ax.set_title(ar("ركائز نموذج القائد القائد"), fontsize=12,
                 fontweight="bold", color=C_DARK)
    ax = axes[1]
    xs = [0, 25, 50, 75, 100]
    comp = [20, 35, 55, 80, 100]
    ax.plot(xs, comp, color=C_GREEN, lw=2.5, marker="o", ms=6)
    ax.fill_between(xs, comp, color=C_GREEN, alpha=0.12)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 108)
    ax.set_xlabel(ar("السلطة المفوضة للفريق، مؤشر توضيحي"))
    ax.set_ylabel(ar("الكفاءة المطلوبة، مؤشر توضيحي"))
    ax.set_title(ar("كلما نزلت السلطة ارتفعت الكفاءة المطلوبة"),
                 fontsize=12, fontweight="bold", color=C_DARK)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save(fig, "turn_the_ship_around_marquet_fig3.png")


# ---------------------------------------------------------------- fig 4
# Deliberate action: illustrative error counts before/after.
def fig4_deliberate():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    labels = [ar("قبل الفعل المتعمد"), ar("بعد الفعل المتعمد")]
    vals = [12, 3]
    bars = ax.bar(labels, vals, 0.5, color=[C_RED, C_GREEN])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v),
                ha="center", fontsize=13, fontweight="bold", color=C_DARK)
    ax.set_ylim(0, 14)
    ax.set_ylabel(ar("أخطاء توضيحية لكل 100 فعل"))
    ax.set_title(ar("توقف، انطق فعلك، ثم نفذ: أخطاء أقل"), fontsize=13,
                 fontweight="bold", color=C_DARK)
    ax.text(0.5, -1.2, ar("الأرقام نموذج توضيحي، لا قياس منقول من الكتاب"),
            ha="center", fontsize=9, color=C_GREY, transform=ax.transData)
    fig.tight_layout()
    return save(fig, "turn_the_ship_around_marquet_fig4.png")


# ---------------------------------------------------------------- fig 5
# Early small rudder vs late large rudder: illustrative trajectories.
def fig5_rudder():
    fig, ax = plt.subplots(figsize=(9.0, 4.6))
    xs = list(range(0, 101))
    course = [0.0] * 101
    ax.plot(xs, course, color=C_DARK, lw=2, ls="--",
            label=ar("المسار المطلوب"))
    early = []
    late = []
    for x in xs:
        if x < 20:
            early.append(0.35 * x / 20.0)
        elif x < 45:
            early.append(0.35 - 0.35 * (x - 20) / 25.0)
        else:
            early.append(0.0)
        if x < 60:
            late.append(0.35 * x / 60.0)
        elif x < 85:
            late.append(0.35 - 0.9 * (x - 60) / 25.0)
        else:
            late.append(0.35 - 0.9 + 0.55 * (x - 85) / 15.0)
    ax.plot(xs, early, color=C_GREEN, lw=2.5,
            label=ar("تصحيح مبكر صغير"))
    ax.plot(xs, late, color=C_RED, lw=2.5,
            label=ar("تصحيح متأخر كبير"))
    ax.axhline(0.35, color=C_GREY, lw=1, ls=":")
    ax.text(99, 0.37, ar("الصخور"), ha="right", fontsize=10, color=C_RED)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, 0.6)
    ax.set_xlabel(ar("الزمن، مؤشر توضيحي"))
    ax.set_ylabel(ar("الانحراف عن المسار، مؤشر توضيحي"))
    ax.set_title(ar("دفة صغيرة بعيدا عن الصخور خير من دفة كبيرة قربها"),
                 fontsize=12, fontweight="bold", color=C_DARK)
    ax.legend(fontsize=10, loc="lower left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save(fig, "turn_the_ship_around_marquet_fig5.png")


def main():
    paths = [fig1_models(), fig2_intent(), fig3_pillars(),
             fig4_deliberate(), fig5_rudder()]
    for p in paths:
        check(p, os.path.exists(p) and os.path.getsize(p) > 0,
              "non-empty figure")
    total = sum(os.path.getsize(p) for p in paths)
    print(f"figures: {len(paths)} total_bytes={total}")
    print("SELF-CHECK 5/5 PASS")


if __name__ == "__main__":
    main()
