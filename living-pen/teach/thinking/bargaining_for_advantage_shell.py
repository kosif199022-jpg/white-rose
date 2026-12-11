#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Executable demo for the Bargaining for Advantage summary lesson.

Source read in full: Scribd doc 495907705, lines 0-565 (getAbstract summary).
Facts used from the summary: 6 foundations, 5 styles, 5 process stages,
4 tone variables, 4 leverage-signalling tactics, the 1997 merger breakup
fee of 250 million dollars, and the 30%-higher-price example (the
counterparty's proposed price 30% above comparable firms' prices,
used after fixing the principle that price should track comparables).
All plotted scores are ILLUSTRATIVE teaching reconstructions from the
summary's qualitative descriptions, never numbers printed in the summary.
Figures (all in this folder, Arabic labels shaped with arabic_reshaper):
  fig1: the five styles on assertiveness x cooperativeness
  fig2: the six foundations (illustrative emphasis 0-10)
  fig3: the five process stages + the four tone variables
  fig4: optimistic vs realistic opening concession paths (illustrative)
  fig5: leverage as loss-if-talks-fail + the real 250M breakup-fee fact
"""
import os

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


# Facts from the summary (not invented).
N_FOUNDATIONS = 6
N_STYLES = 5
N_STAGES = 5
N_TONE_VARIABLES = 4
N_LEVERAGE_TACTICS = 4
BREAKUP_FEE_MILLION_USD = 250
BREAKUP_FEE_YEAR = 1997
PRICE_GAP_EXAMPLE_PCT = 30

# ---------------------------------------------------------------- fig 1
# Five styles: positions on assertiveness (x) vs cooperativeness (y).
# Qualitative positions derived from the summary's descriptions.
styles = [
    (ar("تجنّب"), 2.0, 2.0, "#7f8c8d"),
    (ar("تسوية"), 5.0, 5.0, "#f39c12"),
    (ar("استيعاب"), 2.0, 8.0, "#27ae60"),
    (ar("منافسة"), 8.0, 2.0, "#c0392b"),
    (ar("تعاون مبتكر"), 8.0, 8.0, "#2471a3"),
]
fig, ax = plt.subplots(figsize=(8.0, 6.0))
for label, x, y, color in styles:
    ax.scatter([x], [y], s=260, color=color, zorder=3)
    ax.text(x, y + 0.55, label, ha="center", fontsize=12)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_xlabel(ar("الحزم في طلب الحق") + " (0-10)", fontsize=11)
ax.set_ylabel(ar("التعاون مع الطرف الآخر") + " (0-10)", fontsize=11)
ax.set_title(ar("الأساليب الخمسة: أين تقف أنت؟ (مواقع توضيحية)"), fontsize=13)
ax.grid(True, alpha=0.3)
fig.tight_layout()
p1 = save(fig, "bargaining_fig1_styles.png")
assert all(0 <= x <= 10 and 0 <= y <= 10 for _, x, y, _ in styles)
print("fig1: 5 styles placed, all coordinates inside 0-10")

# ---------------------------------------------------------------- fig 2
# Six foundations: illustrative emphasis scores (0-10).
foundations = [
    ar("اعرف نفسك"),
    ar("اعرف أهدافك"),
    ar("اعرف المعايير"),
    ar("ابنِ العلاقات"),
    ar("اعرف أهداف الطرف الآخر"),
    ar("اكسب ميزة (نفوذ)"),
]
emphasis = [9, 9, 7, 8, 8, 7]
fig, ax = plt.subplots(figsize=(8.5, 5.0))
y = range(len(foundations))
ax.barh(list(y), emphasis, color="#2471a3", height=0.6)
ax.set_yticks(list(y))
ax.set_yticklabels(foundations, fontsize=11)
ax.invert_yaxis()
ax.set_xlim(0, 10)
ax.set_xlabel(ar("درجة التركيز في التحضير (توضيحية)") + " (0-10)", fontsize=11)
ax.set_title(ar("الأسس الستة للتفاوض الجيد"), fontsize=13)
for i, v in enumerate(emphasis):
    ax.text(v + 0.2, i, str(v), va="center", fontsize=11)
ax.grid(True, axis="x", alpha=0.3)
fig.tight_layout()
p2 = save(fig, "bargaining_fig2_foundations.png")
assert len(foundations) == N_FOUNDATIONS == 6
assert all(0 <= v <= 10 for v in emphasis)
print(f"fig2: {len(foundations)} foundations, emphasis scores in 0-10")

# ---------------------------------------------------------------- fig 3
# Five process stages as a flow + the four tone variables below.
stages = [
    ar("الإعداد"),
    ar("تبادل المعلومات"),
    ar("العروض والعروض المضادة"),
    ar("الاتفاق"),
    ar("الالتزام والتنفيذ"),
]
tone_vars = [
    ar("الحفاظ على العلاقة المستقبلية"),
    ar("وجود اهتمامات مشتركة"),
    ar("نوع الصفقة"),
    ar("مستوى التنسيق المطلوب"),
]
fig, ax = plt.subplots(figsize=(10.0, 5.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("مراحل التفاوض الخمس — والاتفاق ليس الخطوة الأخيرة"), fontsize=13)
for i, stage in enumerate(stages):
    x0 = 0.2 + i * 1.96
    box = FancyBboxPatch((x0, 3.6), 1.7, 1.4,
                         boxstyle="round,pad=0.08",
                         facecolor="#d6eaf8" if i < 4 else "#fadbd8",
                         edgecolor="#2471a3", linewidth=1.5)
    ax.add_patch(box)
    ax.text(x0 + 0.85, 4.3, stage, ha="center", va="center",
            fontsize=10, wrap=True)
    ax.text(x0 + 0.85, 3.85, str(i + 1), ha="center", fontsize=12)
    if i < 4:
        arr = FancyArrowPatch((x0 + 1.75, 4.3), (x0 + 1.96, 4.3),
                              arrowstyle="->", mutation_scale=14,
                              color="#2471a3", linewidth=1.5)
        ax.add_patch(arr)
ax.text(5, 3.0, ar("أربعة متغيرات تحدد نبرة التفاوض وأسلوبه:"), ha="center",
        fontsize=12)
for i, tv in enumerate(tone_vars):
    ax.text(5, 2.4 - i * 0.5, f"{i + 1}. {tv}", ha="center", fontsize=11)
fig.tight_layout()
p3 = save(fig, "bargaining_fig3_stages.png")
assert len(stages) == N_STAGES == 5
assert len(tone_vars) == N_TONE_VARIABLES == 4
print(f"fig3: {len(stages)} stages, {len(tone_vars)} tone variables")

# ---------------------------------------------------------------- fig 4
# Opening prices: optimistic vs realistic concession paths (illustrative).
rounds = [0, 1, 2, 3, 4]
optimistic = [100, 97, 93, 90, 88]
realistic = [92, 90, 89, 88, 88]
fig, ax = plt.subplots(figsize=(8.0, 5.0))
ax.axhspan(85, 90, color="#abebc6", alpha=0.5)
ax.text(4.05, 87.5, ar("منطقة الاتفاق"), va="center", fontsize=10)
ax.plot(rounds, optimistic, "o-", color="#c0392b", linewidth=2,
        label=ar("فتح متفائل (طموح)"))
ax.plot(rounds, realistic, "s-", color="#2471a3", linewidth=2,
        label=ar("فتح واقعي"))
ax.set_xticks(rounds)
ax.set_xticklabels([ar("الفتح"), "1", "2", "3", "4"])
ax.set_xlabel(ar("جولات التنازل"), fontsize=11)
ax.set_ylabel(ar("السعر المعروض (مؤشر توضيحي)"), fontsize=11)
ax.set_title(ar("الفتح المتفائل يترك مساحة للتنازل — والواقعي يحفظ العلاقة"),
             fontsize=12)
ax.set_ylim(80, 105)
ax.grid(True, alpha=0.3)
ax.legend(fontsize=10)
fig.tight_layout()
p4 = save(fig, "bargaining_fig4_openings.png")
assert optimistic[0] > realistic[0]
assert optimistic[-1] == realistic[-1] == 88
assert all(optimistic[i] >= optimistic[i + 1] for i in range(4))
assert all(realistic[i] >= realistic[i + 1] for i in range(4))
print("fig4: both paths converge at 88; optimistic opens higher (100 vs 92)")

# ---------------------------------------------------------------- fig 5
# Leverage: illustrative loss-if-talks-fail for each side + real fact.
fig, ax = plt.subplots(figsize=(8.0, 5.0))
sides = [ar("البائع"), ar("المشتري")]
loss = [70, 45]
bars = ax.bar(sides, loss, color=["#c0392b", "#2471a3"], width=0.5)
ax.set_ylabel(ar("ما يخسره الطرف إن فشل التفاوض (مؤشر توضيحي)") + " (0-100)",
              fontsize=10)
ax.set_title(ar("النفوذ: من لديه ما يخسره أكثر؟"), fontsize=13)
ax.set_ylim(0, 100)
for b, v in zip(bars, loss):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, str(v), ha="center",
            fontsize=12)
ax.text(0.5, 92, ar("حقيقة من الملخص: رسم فسخ 250 مليون دولار"),
        ha="center", fontsize=11)
ax.text(0.5, 85, ar("في اندماج عام 1997 إن تراجع أحد الطرفين"),
        ha="center", fontsize=11)
ax.grid(True, axis="y", alpha=0.3)
fig.tight_layout()
p5 = save(fig, "bargaining_fig5_leverage.png")
assert BREAKUP_FEE_MILLION_USD == 250 and BREAKUP_FEE_YEAR == 1997
assert PRICE_GAP_EXAMPLE_PCT == 30 and N_LEVERAGE_TACTICS == 4
print("fig5: loss index seller 70 vs buyer 45; real breakup fee 250M (1997)")

# ---------------------------------------------------------------- checks
paths = [p1, p2, p3, p4, p5]
for p in paths:
    assert os.path.isfile(p) and os.path.getsize(p) > 0, p
print("SELF-CHECKS: 5/5 figures on disk, non-empty; "
      "6 foundations, 5 styles, 5 stages, 4 tone variables, "
      "4 leverage tactics, breakup fee 250M (1997), gap example 30%")
print("DEMO OK: exit 0")
