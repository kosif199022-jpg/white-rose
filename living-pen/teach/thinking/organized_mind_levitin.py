#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Daniel J. Levitin, The Organized Mind (Bookey summary, Scribd doc
850630850, lines 0-3761, all 9 chapters). The FULL BOOK was NOT read; every
number below comes from the summary text layer, except where the code
explicitly labels a value ILLUSTRATIVE.

Source numbers used:
  fig1: chapter page spans from the summary's "Best Quotes" section
        (Ch1 36-93, Ch2 94-157, Ch3 158-220, Ch4 221-301, Ch5 302-405,
         Ch6 406-488, Ch7 489-589, Ch8 590-659, Ch9 660-692).
  fig2: "five times the information daily" vs the 1980s (summary Q&A, Ch1).
  fig3: the four decision categories (immediate / delegate / contemplate /
        need more information) - a qualitative classification, no counts.
  fig4: unread e-mail "can effectively reduce your IQ by 10 points"
        (summary quotes, Ch5). Baseline 100 is ILLUSTRATIVE.
  fig5: DARPA balloon challenge - 4,665 volunteers, balloons located in
        under nine hours (summary, Ch4).
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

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
    assert size > 0, name
    return path


# ---------------------------------------------------------------- fig 1
# Chapter page spans from the summary's quotes section.
spans = [("1", 36, 93), ("2", 94, 157), ("3", 158, 220), ("4", 221, 301),
         ("5", 302, 405), ("6", 406, 488), ("7", 489, 589), ("8", 590, 659),
         ("9", 660, 692)]
lengths = [e - s + 1 for _, s, e in spans]
assert lengths == [58, 64, 63, 81, 104, 83, 101, 70, 33], lengths
assert sum(lengths) == 657, sum(lengths)
avg = sum(lengths) / len(lengths)
assert abs(avg - 73.0) < 0.01, avg

fig, ax = plt.subplots(figsize=(10, 6))
labels = [ar(f"الفصل {n}") for n, _, _ in spans]
y = list(range(len(spans)))[::-1]
ax.barh(y, lengths, color="#2e6f8e")
for yi, v in zip(y, lengths):
    ax.text(v + 2, yi, str(v), va="center", fontsize=11)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=12)
ax.set_xlabel(ar("عدد الصفحات"), fontsize=12)
ax.set_title(ar("صفحات الفصول التسعة كما وردت في الملخص"), fontsize=14)
ax.set_xlim(0, 120)
fig.tight_layout()
save(fig, "organized_mind_levitin_fig1.png")
print(f"total pages 36-692: {sum(lengths)}; mean chapter: {avg:.1f}")

# ---------------------------------------------------------------- fig 2
# Information load: today = 5x the 1980s (summary Q&A, chapter 1).
fig, ax = plt.subplots(figsize=(8, 5))
vals = [1, 5]
ax.bar([0, 1], vals, color=["#7ba7bc", "#c0392b"], width=0.55)
ax.set_xticks([0, 1])
ax.set_xticklabels([ar("الثمانينيات"), ar("اليوم")], fontsize=13)
for i, v in enumerate(vals):
    ax.text(i, v + 0.15, f"{v}x" if v > 1 else "1x", ha="center", fontsize=13)
ax.set_ylabel(ar("وحدات المعلومات اليومية"), fontsize=12)
ax.set_title(ar("المعلومات اليومية: خمسة أضعاف ما كانت عليه"), fontsize=14)
ax.set_ylim(0, 6)
fig.tight_layout()
save(fig, "organized_mind_levitin_fig2.png")
print("info factor today vs 1980s: 5x (source)")

# ---------------------------------------------------------------- fig 3
# Four decision categories - qualitative classification, no counts.
cats = ["فوري", "تفويض", "تأمل", "معلومات أكثر"]
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(range(4), [1, 1, 1, 1], color="#2e6f4e", width=0.6)
ax.set_xticks(range(4))
ax.set_xticklabels([ar(c) for c in cats], fontsize=13)
ax.set_yticks([])
ax.set_ylabel(ar("تصنيف نوعي بلا أعداد"), fontsize=12)
ax.set_title(ar("فئات القرارات الأربع"), fontsize=14)
for i in range(4):
    ax.text(i, 1.05, ar("فئة"), ha="center", fontsize=11)
ax.set_ylim(0, 1.4)
fig.tight_layout()
save(fig, "organized_mind_levitin_fig3.png")
print("decision categories: 4 (qualitative, no counts)")

# ---------------------------------------------------------------- fig 4
# Unread e-mail reduces IQ by 10 points (source); baseline 100 ILLUSTRATIVE.
drop = 10
baseline = 100  # ILLUSTRATIVE baseline, chosen only to show the drop
after = baseline - drop
assert after == 90
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar([0, 1], [baseline, after], color=["#2e6f8e", "#c0392b"], width=0.55)
ax.set_xticks([0, 1])
ax.set_xticklabels([ar("قبل: أساس توضيحي"), ar("بعد: بريد غير مقروء")],
                   fontsize=12)
for i, v in enumerate([baseline, after]):
    ax.text(i, v + 3, str(v), ha="center", fontsize=13)
ax.annotate(ar("انخفاض 10 نقاط (من المصدر)"),
            xy=(1, after), xytext=(0.45, 70),
            arrowprops=dict(arrowstyle="->", color="#333333"), fontsize=12)
ax.set_ylabel(ar("نقاط"), fontsize=12)
ax.set_title(ar("كلفة البريد غير المقروء على الأداء"), fontsize=14)
ax.set_ylim(0, 120)
fig.tight_layout()
save(fig, "organized_mind_levitin_fig4.png")
print(f"IQ drop: {drop} points (source); baseline {baseline} ILLUSTRATIVE")

# ---------------------------------------------------------------- fig 5
# DARPA balloon challenge: 4,665 volunteers, under nine hours.
volunteers = 4665
hours = 9  # upper bound: "under nine hours"
assert volunteers == 4665
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
ax1.bar([0], [volunteers], color="#2e6f4e", width=0.5)
ax1.set_xticks([0])
ax1.set_xticklabels([ar("المتطوعون")], fontsize=12)
ax1.text(0, volunteers + 120, "4,665", ha="center", fontsize=13)
ax1.set_ylabel(ar("عدد المتطوعين"), fontsize=12)
ax1.set_title(ar("من وجد البالونات؟"), fontsize=13)
ax1.set_ylim(0, 5400)
ax2.bar([0], [hours], color="#2e6f8e", width=0.5)
ax2.set_xticks([0])
ax2.set_xticklabels([ar("الساعات")], fontsize=12)
ax2.text(0, hours + 0.3, ar("أقل من 9"), ha="center", fontsize=13)
ax2.set_ylabel(ar("ساعات"), fontsize=12)
ax2.set_title(ar("في كم من الوقت؟"), fontsize=13)
ax2.set_ylim(0, 11)
fig.suptitle(ar("تحدي البالونات: قوة الحشد"), fontsize=14)
fig.tight_layout()
save(fig, "organized_mind_levitin_fig5.png")
print(f"DARPA balloons: {volunteers} volunteers, under {hours} hours (source)")

# ---------------------------------------------------------------- checks
for n in range(1, 6):
    p = os.path.join(HERE, f"organized_mind_levitin_fig{n}.png")
    assert os.path.isfile(p) and os.path.getsize(p) > 0, p
print("ALL CHECKS PASSED: 5 figures, all non-empty")
