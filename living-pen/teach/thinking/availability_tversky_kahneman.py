#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Tversky & Kahneman (1973), "Availability: A Heuristic for
Judging Frequency and Probability", Cognitive Psychology 5, 207-232.
All numbers below are taken from the paper as read on Scribd doc 733037018
(lines 0-2008); nothing is invented. Where the paper reports only a
qualitative pattern (e.g. judged medians "decrease with r"), the figure
shows the exact correct values and annotates the qualitative pattern
instead of fabricating judged numbers.

Figures (all in this folder):
  fig1: Study 3 - letter-position judgments (judged 2:1 vs actual 1:2 for K)
  fig2: Studies 4 & 6 - paths (40 vs 18 vs 512) and factorial (2250 vs 512 vs 40320)
  fig3: Study 5 - correct committee counts C(10,r) + disjoint-group availability
  fig4: Study 7 - correct binomial (n=6, p=5/6) vs the judged reversal
  fig5: Studies 8 & 10 - fame recall, frequency error, trait-pair recall
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

# Arabic font: Noto Sans Arabic (present on this machine).
for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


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


# ---------------------------------------------------------------- fig 1
# Study 3: 152 subjects; 105 judged the first position more likely for a
# majority of the five letters (K, L, N, R, V); median estimated ratio 2:1
# for each letter. In fact all five letters are more frequent in the third
# position; for K a typical text has twice as many third-position as
# first-position words (actual first:third = 1:2).
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
ax.bar([ar("الحكم الوسيط\n(الأول : الثالث)"), ar("الحقيقة لحرف K\n(الأول : الثالث)")],
       [2.0, 0.5], color=["#b33939", "#2e6f4e"], width=0.55)
ax.axhline(1.0, color="gray", lw=1, ls="--")
ax.set_ylabel(ar("النسبة (الأول ÷ الثالث)"))
ax.set_title(ar("الدراسة 3: أين يظهر الحرف أكثر؟"))
for i, v in enumerate([2.0, 0.5]):
    ax.text(i, v + 0.12, f"{v}:1" if v > 1 else "1:2", ha="center", fontsize=11)
ax.set_ylim(0, 2.5)

ax = axes[1]
ax.bar([ar("حكموا بالأول\nأغلبية الحروف"), ar("حكموا بالثالث\nأغلبية الحروف")],
       [105, 47], color=["#b33939", "#2e6f4e"], width=0.55)
ax.set_ylabel(ar("عدد المشاركين (من 152)"))
ax.set_title(ar("الدراسة 3: 105 من 152 أخطأوا الاتجاه"))
for i, v in enumerate([105, 47]):
    ax.text(i, v + 3, str(v), ha="center", fontsize=11)
ax.set_ylim(0, 120)
fig.tight_layout()
save(fig, "availability_fig1_letters.png")

# ---------------------------------------------------------------- fig 2
# Study 4: paths A vs B - medians 40 vs 18, actual 512 in both (5**3 = 2**9).
# Study 6: factorial 8! = 40320; descending median 2250 (N=87), ascending 512 (N=114).
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
ax.bar([ar("تقدير البنية أ"), ar("تقدير البنية ب"), ar("الصحيح (كلتاهما)")],
       [40, 18, 512], color=["#b33939", "#c97b2d", "#2e6f4e"], width=0.55)
ax.set_yscale("log")
ax.set_ylabel(ar("عدد المسارات (مقياس لوغاريتمي)"))
ax.set_title(ar("الدراسة 4: مسارات أ تبدو أكثر"))
for i, v in enumerate([40, 18, 512]):
    ax.text(i, v * 1.25, str(v), ha="center", fontsize=11)
ax.set_ylim(5, 1500)

ax = axes[1]
ax.bar([ar("تنازلي 8×7×..."), ar("تصاعدي 1×2×..."), ar("الصحيح 8!")],
       [2250, 512, 40320], color=["#b33939", "#c97b2d", "#2e6f4e"], width=0.55)
ax.set_yscale("log")
ax.set_ylabel(ar("التقدير (مقياس لوغاريتمي)"))
ax.set_title(ar("الدراسة 6: مضروب 8 = 40320"))
for i, v in enumerate([2250, 512, 40320]):
    ax.text(i, v * 1.25, f"{v:,}", ha="center", fontsize=11)
ax.set_ylim(100, 150000)
fig.tight_layout()
save(fig, "availability_fig2_paths_factorial.png")

# ---------------------------------------------------------------- fig 3
# Study 5: correct C(10,r) is symmetric, peak 252 at r=5. Judged medians
# decreased with r (paper, Fig. 1; exact judged numbers are illegible in
# the text layer, so only the direction is annotated). Availability
# mechanism from the paper: disjoint committees one can see at a glance
# are floor(10/r); small committees are more distinct and easier to picture.
rs = list(range(2, 9))
correct = [math.comb(10, r) for r in rs]
disjoint = [10 // r for r in rs]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
ax.plot(rs, correct, "o-", color="#2e6f4e", lw=2)
ax.axvline(5, color="gray", lw=1, ls="--")
ax.set_xlabel(ar("حجم اللجنة ر"))
ax.set_ylabel(ar("عدد اللجان الصحيح"))
ax.set_title(ar("الدراسة 5: العدد الصحيح متماثل، قمته 252 عند ر=5"))
for r, c in zip(rs, correct):
    ax.text(r, c + 12, str(c), ha="center", fontsize=9)
ax.set_ylim(0, 300)

ax = axes[1]
ax.bar([str(r) for r in rs], disjoint, color="#b33939", width=0.6)
ax.set_xlabel(ar("حجم اللجنة ر"))
ax.set_ylabel(ar("لجان منفصلة تُرى بنظرة واحدة"))
ax.set_title(ar("لماذا تبدو اللجان الصغيرة أكثر؟"))
for i, v in enumerate(disjoint):
    ax.text(i, v + 0.15, str(v), ha="center", fontsize=11)
ax.set_ylim(0, 6)
fig.tight_layout()
save(fig, "availability_fig3_committees.png")

# ---------------------------------------------------------------- fig 4
# Study 7: binomial n=6, p=5/6. Correct: P(6X)=0.335, P(5X1O)=0.402,
# P(4X2O)=0.201, P(3X3O)=0.054, P(2X4O)=0.008, P(1X5O)=0.001, P(0X6O)~0.
# Judged: 54 of 73 subjects said 6X paths are more numerous than 5X1O
# paths (the reverse of the truth); card version: 71 of 82 judged 5X1O
# most frequent (representativeness). No judged percentages are invented.
ks = list(range(7))
probs = [math.comb(6, k) * (5 / 6) ** k * (1 / 6) ** (6 - k) for k in ks]
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar([f"{k}X" for k in ks], probs,
              color=["#2e6f4e" if k != 6 else "#b33939" for k in ks], width=0.6)
ax.set_xlabel(ar("عدد X في عينة من 6"))
ax.set_ylabel(ar("الاحتمال الصحيح"))
ax.set_title(ar("الدراسة 7: الصحيح أن 5X و1O أكثر من 6X — لكن 54 من 73 حكموا بالعكس"))
for b, p in zip(bars, probs):
    ax.text(b.get_x() + b.get_width() / 2, p + 0.012, f"{p:.3f}",
            ha="center", fontsize=10)
ax.annotate(ar("القمة الحقيقية هنا"),
            xy=(5, probs[5]), xytext=(3.2, 0.36),
            arrowprops=dict(arrowstyle="->", color="#2e6f4e"), fontsize=11,
            color="#2e6f4e")
ax.set_ylim(0, 0.48)
fig.tight_layout()
save(fig, "availability_fig4_binomial.png")

# ---------------------------------------------------------------- fig 5
# Study 8: 39-name lists (19 famous of one sex, 20 less famous of the
# other). Recall: 12.3 of 19 famous vs 8.4 of 20 less famous; 57 of 86
# recalled more famous names; frequency: 80 of 99 wrongly judged the
# famous class more frequent.
# Study 10: trait pairs - recall 41% HR vs 19% UR; assessed-recall
# correlation with actual recall r=0.84.
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
ax.bar([ar("أسماء مشهورة\n(من 19)"), ar("أسماء أقل شهرة\n(من 20)")],
       [12.3, 8.4], color=["#b33939", "#2e6f4e"], width=0.55)
ax.set_ylabel(ar("متوسط الأسماء المسترجعة"))
ax.set_title(ar("الدراسة 8: المشهور يُسترجع أكثر — و80 من 99 أخطأوا العدد"))
for i, v in enumerate([12.3, 8.4]):
    ax.text(i, v + 0.4, str(v), ha="center", fontsize=11)
ax.set_ylim(0, 15)

ax = axes[1]
ax.bar([ar("أزواج مترابطة"), ar("أزواج غير مترابطة")],
       [41, 19], color=["#b33939", "#2e6f4e"], width=0.55)
ax.set_ylabel(ar("نسبة الاسترجاع الصحيح %"))
ax.set_title(ar("الدراسة 10: الترابط يرفع الاسترجاع والتقدير معًا"))
for i, v in enumerate([41, 19]):
    ax.text(i, v + 1.5, f"{v}%", ha="center", fontsize=11)
ax.set_ylim(0, 50)
fig.tight_layout()
save(fig, "availability_fig5_fame_traits.png")

print("ALL 5 FIGURES GENERATED")
