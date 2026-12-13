# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس: العمل العميق — كال نيوبورت
المصدر المقروء: ملخّص فصلًا فصلًا (مستند 1055742630) + ملاحظات مفصّلة
(مستند 537911534). كل الأرقام في الأشكال توضيحية فقط، وليست من الكتاب،
وهي مرسومة لتوضيح الأفكار: معادلة الجودة، وتقسيم الأسبوع، وبقايا الانتباه،
والفلسفات الأربع، ولوحة النتائج.
ينتج 5 أشكال (PNG) في المجلد نفسه، ويتحقق ذاتيًا من وجودها وحجمها.
"""
import os

import arabic_reshaper
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bidi.algorithm import get_display
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))

FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """تشكيل النص العربي وعكسه للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


FIGS = []
DEEP = "#1f6f5c"
SHALLOW = "#c17c2a"
MID = "#3a7ca5"
LIGHT = "#8fb8a8"
GREY = "#6b7280"

# ------------------------------------------------------------------
# الشكل 1: معادلة الجودة — الجودة = الوقت × شدة التركيز (توضيحي)
# ------------------------------------------------------------------
hours = np.array([0, 1, 2, 3, 4, 5, 6])
fig, ax = plt.subplots(figsize=(8, 4.6))
for intensity, color, label in [
    (1.0, DEEP, "تركيز كامل"),
    (0.7, MID, "تركيز متوسط"),
    (0.4, SHALLOW, "تركيز ضعيف"),
]:
    ax.plot(hours, hours * intensity, marker="o", color=color, label=ar(label))
ax.set_xlabel(ar("ساعات العمل"))
ax.set_ylabel(ar("جودة المخرجات بوحدات توضيحية"))
ax.set_title(ar("جودة العمل تساوي الوقت في شدة التركيز، رسم توضيحي"))
ax.legend(loc="upper left", fontsize=9)
ax.grid(alpha=0.3)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "deep_work_newport_fig1_quality.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 2: أسبوع توضيحي — ساعات عميقة مقابل ساعات سطحية
# ------------------------------------------------------------------
days = ["السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"]
deep_h = [2, 3, 4, 3, 4, 3, 0]
shallow_h = [3, 3, 4, 5, 4, 3, 2]
fig, ax = plt.subplots(figsize=(8, 4.6))
x = np.arange(len(days))
ax.bar(x, deep_h, color=DEEP, label=ar("عمل عميق"))
ax.bar(x, shallow_h, bottom=deep_h, color=SHALLOW, label=ar("عمل سطحي"))
for i, (d, s) in enumerate(zip(deep_h, shallow_h)):
    ax.text(i, d + s + 0.3, str(d + s), ha="center", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels([ar(d) for d in days], fontsize=9)
ax.set_ylabel(ar("ساعات اليوم"))
ax.set_title(ar("أسبوع توضيحي: العمق أولًا والسطحي على الأطراف"))
ax.legend(loc="upper right", fontsize=9)
ax.set_ylim(0, 9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "deep_work_newport_fig2_week.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 3: بقايا الانتباه بعد التبديل بين مهمتين (توضيحي)
# ------------------------------------------------------------------
minutes = np.array([0, 5, 10, 20, 30, 45, 60])
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(minutes, 100 * np.exp(-minutes / 12.0), marker="o", color=SHALLOW,
        label=ar("بدّلت قبل إنهاء المهمة الأولى"))
ax.plot(minutes, 100 * np.exp(-minutes / 25.0), marker="s", color=DEEP,
        label=ar("أنهيت المهمة الأولى ثم بدّلت"))
ax.set_xlabel(ar("دقائق منذ التبديل"))
ax.set_ylabel(ar("بقايا الانتباه على المهمة السابقة ٪"))
ax.set_title(ar("التبديل يترك بقايا انتباه: منحنيان توضيحيان"))
ax.legend(loc="upper right", fontsize=9)
ax.grid(alpha=0.3)
ax.set_ylim(0, 105)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "deep_work_newport_fig3_residue.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 4: الفلسفات الأربع لجدولة العمل العميق (توضيحي)
# ------------------------------------------------------------------
names = ["رهباني", "ثنائي", "إيقاعي", "صحفي"]
depth_share = [95, 60, 55, 40]
flexibility = [10, 45, 70, 95]
fig, ax = plt.subplots(figsize=(8, 4.6))
x = np.arange(len(names))
w = 0.38
ax.bar(x - w / 2, depth_share, w, color=DEEP, label=ar("حصة العمق ٪"))
ax.bar(x + w / 2, flexibility, w, color=MID, label=ar("المرونة ٪"))
ax.set_xticks(x)
ax.set_xticklabels([ar(n) for n in names], fontsize=10)
ax.set_ylabel(ar("النسبة المئوية: تقدير توضيحي"))
ax.set_title(ar("الفلسفات الأربع: عمق مقابل مرونة"))
ax.legend(loc="upper right", fontsize=9)
ax.set_ylim(0, 110)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "deep_work_newport_fig4_philosophies.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 5: لوحة النتائج — سلسلة 30 يومًا توضيحية وهدف 3 ساعات
# ------------------------------------------------------------------
rng = np.random.default_rng(7)
daily = np.round(rng.normal(2.6, 0.9, 30), 1)
daily = np.clip(daily, 0, 5)
days30 = np.arange(1, 31)
fig, ax = plt.subplots(figsize=(9, 4.6))
colors = [DEEP if v >= 3 else SHALLOW for v in daily]
ax.bar(days30, daily, color=colors, width=0.8)
ax.axhline(3, color="#a03a2a", linestyle="--", linewidth=1.2,
           label=ar("هدف اليوم: 3 ساعات"))
ax.set_xlabel(ar("يوم الشهر"))
ax.set_ylabel(ar("ساعات العمل العميق"))
ax.set_title(ar("لوحة النتائج: سلسلة توضيحية من 30 يومًا"))
ax.legend(loc="upper right", fontsize=9)
ax.set_ylim(0, 5.5)
ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "deep_work_newport_fig5_scoreboard.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# فحوص ذاتية
# ------------------------------------------------------------------
assert len(FIGS) == 5, "expected 5 figures"
total = 0
for path in FIGS:
    assert os.path.isfile(path), "missing: " + path
    size = os.path.getsize(path)
    assert size > 0, "empty: " + path
    total += size
    print("FIGURE: " + os.path.basename(path) + " " + str(size) + " bytes")
print("FIGURES: 5")
print("TOTAL BYTES: " + str(total))
print("SELF-CHECKS: OK")
print("EXIT: 0")
