#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Annie Duke, Decision-Making Insights (insights summary of
How to Decide), Scribd doc 501579285, lines 0-117 (full text layer).
All numbers below come from that summary: Paris 90% vs Rome 91%;
job example best guess 5 years, upper bound 10 years, lower bound
3 months; decide at about 70% of the information wished for.
Nothing else is invented: curves are illustrative shapes anchored
on those exact numbers, and the lesson says so.

Figures (all in this folder):
  fig1: the three fast tests - decide fast if ANY passes
  fig2: happiness test - impact decays within a week for small calls
  fig3: only-option test - Paris 90% vs Rome 91%, a 1-point gap
  fig4: decision target - bullseye 5y, bounds 3 months to 10 years
  fig5: the 70% rule - decide once ~70% of wished information is in
"""
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#1f3a5f"
GREEN = "#2e6f4e"
RED = "#b33939"
GOLD = "#b8860b"


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"{name}: {size} bytes")
    assert size > 0
    return path


# ------------------------------------------------------- the model
def happiness_test(matters_in_a_week):
    """True = happiness a week from now depends on it -> slow."""
    return matters_in_a_week


def only_option_test(options_passing_standard):
    """True if at least one option would be happily taken alone."""
    return options_passing_standard >= 1


def two_way_door_test(quit_cost):
    """'low' quit cost -> reversible -> fast; 'high' -> slow."""
    return quit_cost == "low"


def decide_fast(matters_in_a_week, options_passing, quit_cost):
    """Fast if ANY of the three tests passes; else slow."""
    if not happiness_test(matters_in_a_week):
        return True, "happiness"
    if only_option_test(options_passing):
        return True, "only-option"
    if two_way_door_test(quit_cost):
        return True, "two-way-door"
    return False, "slow"


class Target:
    """Decision target: bullseye + upper/lower bounds."""

    def __init__(self, best, lower, upper):
        self.best, self.lower, self.upper = best, lower, upper

    def width(self):
        return self.upper - self.lower

    def shock_test(self, outside_value):
        """Would I be shocked if the result fell outside my bounds?
        If not shocked, the bound on that side was wrong: widen it."""
        if outside_value > self.upper:
            self.upper = outside_value
            return "widened-upper"
        if outside_value < self.lower:
            self.lower = outside_value
            return "widened-lower"
        return "bounds-hold"


def ready_to_decide(info_fraction):
    """Bezos rule from the summary: ~70% of wished information."""
    return info_fraction >= 0.70


# ------------------------------------------------------- fig 1
# Flowchart: three tests, fast if ANY passes, slow otherwise.
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("قرّر بسرعة إذا نجح أي اختبار من الثلاثة — وإلا فأبطئ"),
             fontsize=13, weight="bold", color=NAVY)


def box(x, y, w, h, text, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                 boxstyle="round,pad=0.08,rounding_size=0.15",
                 facecolor=color, edgecolor="white", linewidth=1.5))
    ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
            fontsize=11, color="white", weight="bold")


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->",
                 mutation_scale=14, color=NAVY, linewidth=1.4))


box(3.4, 5.0, 3.2, 0.8, "قرار أمامك", NAVY)
for i, (label, y) in enumerate([("اختبار السعادة", 3.8),
                                ("اختبار الخيار الوحيد", 2.6),
                                ("اختبار الباب ذي الاتجاهين", 1.4)]):
    box(0.3, y, 4.4, 0.7, label, GREEN if i != 2 else "#3a7a5c")
    arrow(4.2, 5.0, 6.4, y + 0.35)
box(6.6, 2.2, 3.1, 1.1, "أي اختبار ينجح؟\nقرّر بسرعة", GREEN)
box(6.6, 0.5, 3.1, 1.1, "الثلاثة تفشل؟\nأبطئ وابنِ هدفًا", RED)
arrow(4.7, 4.15, 6.6, 3.0)
arrow(4.7, 2.95, 6.6, 2.9)
arrow(4.7, 1.75, 6.6, 1.2)
fig.tight_layout()
save(fig, "decision_making_insights_duke_fig1_tests.png")

# ------------------------------------------------------- fig 2
# Happiness test: a trivial choice's sting fades within a week;
# a significant one still matters.
days = list(range(0, 8))
trivial = [10, 6, 3.5, 2, 1, 0.4, 0.1, 0.0]
significant = [10, 9.5, 9.2, 9.0, 8.8, 8.6, 8.5, 8.4]
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(days, trivial, marker="o", color=GREEN, linewidth=2.5,
        label=ar("قرار صغير: عشاء أو فيلم أو قميص"))
ax.plot(days, significant, marker="s", color=RED, linewidth=2.5,
        label=ar("قرار كبير: أثره باقٍ بعد أسبوع"))
ax.axvline(7, color=GOLD, linestyle="--", linewidth=1.6)
ax.text(6.2, 9.2, ar("بعد أسبوع"), fontsize=11, color=GOLD, ha="right")
ax.set_xlabel(ar("الأيام بعد القرار"))
ax.set_ylabel(ar("الأثر على السعادة (مقياس توضيحي 0–10)"))
ax.set_title(ar("اختبار السعادة: هل يعتمد سعادتك بعد أسبوع على هذا القرار؟"))
ax.set_xticks(days)
ax.set_ylim(0, 11)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), fontsize=10)
ax.grid(alpha=0.3)
fig.tight_layout()
save(fig, "decision_making_insights_duke_fig2_happiness.png")

# ------------------------------------------------------- fig 3
# Only-option test: Paris 90% vs Rome 91% - a 1-point gap is noise.
fig, ax = plt.subplots(figsize=(8, 4.4))
cities = [ar("باريس"), ar("روما")]
chances = [90, 91]
bars = ax.bar(cities, chances, color=[NAVY, GOLD], width=0.5)
ax.set_ylabel(ar("احتمال إجازة رائعة %"))
ax.set_title(ar("اختبار الخيار الوحيد: 90% مقابل 91% — الفرق نقطة واحدة"))
ax.set_ylim(0, 100)
for b, v in zip(bars, chances):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v}%",
            ha="center", fontsize=13, weight="bold")
ax.annotate(ar("فارق نقطة واحدة لا يستحق ساعات من التردد"),
            xy=(1, 91), xytext=(0.35, 62),
            arrowprops=dict(arrowstyle="->", color=RED),
            fontsize=11, color=RED)
ax.axhline(90, color=GREEN, linestyle="--", linewidth=1.2)
ax.text(1.45, 88, ar("عتبة القبول: 90%"), fontsize=10, color=GREEN)
fig.tight_layout()
save(fig, "decision_making_insights_duke_fig3_only_option.png")

# ------------------------------------------------------- fig 4
# Decision target: job change - best guess 5 years, lower 3 months
# (0.25y), upper 10 years. Shock test widens bounds that do not shock.
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.set_xlim(0, 12)
ax.set_ylim(0, 3)
ax.axis("off")
ax.set_title(ar("هدف القرار: مثال تغيير الوظيفة — كم سنة ستبقى؟"),
             fontsize=13, weight="bold", color=NAVY)
ax.plot([0.5, 11.5], [1.5, 1.5], color=NAVY, linewidth=3,
        solid_capstyle="round")
for x, label, color in [(0.5, "الحد الأدنى\n3 أشهر", RED),
                        (6.0, "أفضل تخمين\n5 سنوات", GREEN),
                        (11.5, "الحد الأعلى\n10 سنوات", RED)]:
    ax.plot([x, x], [1.2, 1.8], color=color, linewidth=3)
    ax.text(x, 2.25, ar(label), ha="center", fontsize=11,
            color=color, weight="bold")
ax.plot([6.0], [1.5], marker="o", markersize=16, color=GREEN,
        markeredgecolor="white", markeredgewidth=2)
ax.text(6.0, 0.55, ar("الهدف: تضييق العرض وتحريك مركز الهدف بالمعلومات"),
        ha="center", fontsize=11, color=NAVY)
ax.annotate("", xy=(0.1, 1.5), xytext=(0.5, 1.5),
            arrowprops=dict(arrowstyle="->", color=RED, lw=2))
ax.text(0.25, 0.55, ar("صدمة؟"), ha="center", fontsize=10, color=RED)
fig.tight_layout()
save(fig, "decision_making_insights_duke_fig4_target.png")

# ------------------------------------------------------- fig 5
# The 70% rule: decision quality rises steeply, then flattens;
# waiting for 100% buys little and costs the decision itself.
info = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
quality = [20, 45, 60, 70, 78, 84, 89, 93, 95, 96, 97]
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.plot(info, quality, marker="o", color=NAVY, linewidth=2.5)
ax.axvline(70, color=GREEN, linestyle="--", linewidth=2)
ax.axhline(93, color=GREEN, linestyle=":", linewidth=1.4)
ax.fill_between([70, 100], 0, 100, color=GREEN, alpha=0.08)
ax.text(71, 30, ar("قرّر هنا: نحو 70%\nمن المعلومات المرغوبة"),
        fontsize=11, color=GREEN, weight="bold")
ax.text(72, 80, ar("انتظار 100% يكسب القليل"), fontsize=10, color=RED,
        bbox=dict(facecolor="white", alpha=0.9, edgecolor="none", pad=2))
ax.set_xlabel(ar("نسبة المعلومات المرغوبة التي جمعتها %"))
ax.set_ylabel(ar("جودة القرار (مقياس توضيحي 0–100)"))
ax.set_title(ar("قاعدة السبعين بالمئة: لا تنتظر كل المعلومات"))
ax.set_xlim(0, 100)
ax.set_ylim(0, 105)
ax.grid(alpha=0.3)
fig.tight_layout()
save(fig, "decision_making_insights_duke_fig5_seventy.png")

# ------------------------------------------------------- checks
print("--- checks ---")
checks = []

fast, why = decide_fast(False, 0, "high")
checks.append(("trivial dinner passes happiness test -> fast", fast and why == "happiness"))

rng = random.Random(7)
fast, why = decide_fast(True, 2, "high")
pick = rng.choice(["paris", "rome"]) if fast else None
checks.append(("two good options pass only-option test -> fast + pick one",
               fast and why == "only-option" and pick in ("paris", "rome")))

fast, why = decide_fast(True, 0, "low")
checks.append(("low quit cost passes two-way-door test -> fast",
               fast and why == "two-way-door"))

fast, why = decide_fast(True, 0, "high")
checks.append(("all three tests fail -> slow path",
               (not fast) and why == "slow"))

t = Target(best=5.0, lower=0.25, upper=10.0)
assert abs(t.width() - 9.75) < 1e-9
result = t.shock_test(15.0)
checks.append(("shock test widens upper bound when 15y would not shock",
               result == "widened-upper" and t.upper == 15.0))
result = t.shock_test(1/12)
checks.append(("shock test widens lower bound when 1 month would not shock",
               result == "widened-lower" and abs(t.lower - 1/12) < 1e-9))
before = t.width()
t2 = Target(best=5.0, lower=2.0, upper=8.0)
checks.append(("research narrows the target width",
               t2.width() < before and t2.width() == 6.0))

checks.append(("70% rule: decide at 70%, wait at 69%",
               ready_to_decide(0.70) and not ready_to_decide(0.69)))

for name, ok in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    assert ok, name

print(f"ALL {len(checks)} CHECKS PASSED")
print("ALL 5 FIGURES GENERATED")
