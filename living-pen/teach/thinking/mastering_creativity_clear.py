# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس: دليل إتقان الإبداع: جيمس كلير
المصدر المقروء: الدليل المجاني الكامل، وثيقة Scribd رقم 527025872
(الطبقة النصية كاملة، السطر 0 إلى السطر 1308).
الأرقام المأخوذة من الدليل نفسه: 1500 ورقة لإردوش، 150–200 إعادة كتابة
لزوساك في 3 سنوات، 8–9 مقالات شهريًا لكلير منها 2–3 جيدة، 30 سنة تدريب
لبيكاسو مقابل 30 ثانية للرسم، 50 كلمة لتحدي دكتور سوس، طقس ثارب
5:30 صباحًا وتمرين ساعتين.
أما المنحنيات نفسها فهي نماذج توضيحية (ليست قياسات من الدليل)، ومكتوب
عليها ذلك في كل شكل وفي الدرس.
ينتج 5 أشكال (PNG) في المجلد نفسه، ويتحقق ذاتيًا من وجودها وحجمها.
تشغيل: python3 mastering_creativity_clear.py  (يخرج برمز 0)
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

CHECKS = []


def ar(text):
    """تشكيل النص العربي وعكسه للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"check: {name} -> {'PASS' if ok else 'FAIL'}")
    assert ok, name


def save(fig, n):
    path = os.path.join(HERE, f"mastering_creativity_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"fig{n}: {path} ({size} bytes)")
    check(f"fig{n} exists and non-empty", size > 5000)
    return path


BLUE = "#1f5fa8"
GREEN = "#1f7a4d"
ORANGE = "#c17c2a"
GREY = "#6b7280"
RED = "#a83232"

# ------------------------------------------------------------------
# الشكل 1: قاعدة الفرص المتساوية: كلما زاد حجم العمل زاد عدد الأعمال الجيدة
# نموذج توضيحي: احتمال أن يكون أي عمل جيدًا ثابت تقريبًا، فالعدد المتوقع
# للأعمال الجيدة ينمو مع حجم الإنتاج. أرقام الدليل: إردوش 1500 ورقة،
# وكلير 8–9 مقالات شهريًا منها 2–3 جيدة.
# ------------------------------------------------------------------
volume = np.array([10, 50, 100, 200, 500, 1000, 1500])
p_good = 0.25  # توضيحي: ربع الأعمال جيدة (مثل 2-3 من 8-9)
expected_good = volume * p_good
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.bar([str(v) for v in volume], expected_good, color=BLUE)
ax.set_xlabel(ar("حجم العمل المنتج بعدد الأعمال"))
ax.set_ylabel(ar("عدد الأعمال الجيدة المتوقع توضيحي"))
ax.set_title(ar("الشكل 1: قاعدة الفرص المتساوية: الحجم يصنع الحظ"))
for i, v in enumerate(expected_good):
    ax.text(i, v + 8, str(int(v)), ha="center", fontsize=9)
ax.text(0.02, 0.96, ar("نموذج توضيحي: ربع الأعمال جيدة: إردوش: 1500 ورقة"),
        transform=ax.transAxes, va="top", fontsize=9, color=GREY)
save(fig, 1)
print("fig1: expected good at 1500 works =", int(expected_good[-1]))
check("more volume gives more good works", expected_good[-1] > expected_good[0])

# ------------------------------------------------------------------
# الشكل 2: بيكاسو: 30 سنة تدريب مقابل 30 ثانية رسم
# نموذج توضيحي: المهارة تنمو منحنى لوجستيًا عبر السنين؛ قيمة العمل
# في الدقيقة الأخيرة ثمرة التراكم كله.
# ------------------------------------------------------------------
years = np.arange(0, 31)
skill = 1.0 / (1.0 + np.exp(-(years - 12) / 5.0))
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(years, skill, color=GREEN, lw=2.5, marker="o", markevery=5)
ax.axvline(30, color=RED, ls="--", lw=1.2)
ax.set_xlabel(ar("سنوات الممارسة"))
ax.set_ylabel(ar("مستوى المهارة توضيحي من 0 إلى 1"))
ax.set_title(ar("الشكل 2: ثلاثون سنة تصنع ثلاثين ثانية"))
ax.text(29.2, 0.55, ar("30 سنة"), color=RED, fontsize=10, ha="right")
ax.text(0.02, 0.96, ar("نموذج توضيحي: الدليل: بيكاسو رسم تحفته في 30 ثانية بعد 30 سنة"),
        transform=ax.transAxes, va="top", fontsize=9, color=GREY)
save(fig, 2)
print("fig2: skill at year 0 =", round(float(skill[0]), 3),
      "at year 30 =", round(float(skill[-1]), 3))
check("skill grows with years of practice", skill[-1] > skill[0] + 0.5)

# ------------------------------------------------------------------
# الشكل 3: الجدول مقابل انتظار الدافع: الإنتاج الأسبوعي على 12 أسبوعًا
# نموذج توضيحي: صاحب الجدول ينتج بثبات كل أسبوع، ومنتظر الدافع ينتج
# في أسابيع متفرقة فقط. الدليل: كلير يكتب كل اثنين وخميس.
# ------------------------------------------------------------------
weeks = np.arange(1, 13)
scheduled = np.full(12, 2)  # مقالان كل أسبوع: الاثنين والخميس
rng = np.random.default_rng(7)
motivated = rng.choice([0, 0, 1, 3], size=12)  # متقطع: أسابيع صفر وأسابيع اندفاع
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.bar(weeks - 0.2, scheduled, width=0.4, color=BLUE, label=ar("بجدول ثابت: مقالان أسبوعيًا"))
ax.bar(weeks + 0.2, motivated, width=0.4, color=ORANGE, label=ar("بانتظار الدافع: متقطع"))
ax.set_xlabel(ar("الأسبوع"))
ax.set_ylabel(ar("عدد المقالات في الأسبوع توضيحي"))
ax.set_title(ar("الشكل 3: الجدول هو النظام، والدافع لا يُعتمد عليه"))
ax.legend(loc="upper left", fontsize=9)
ax.set_xticks(weeks)
save(fig, 3)
print("fig3: scheduled total =", int(scheduled.sum()),
      "motivated total =", int(motivated.sum()))
check("scheduled output is steady (24 in 12 weeks)", int(scheduled.sum()) == 24)
check("scheduled beats sporadic in total", int(scheduled.sum()) > int(motivated.sum()))

# ------------------------------------------------------------------
# الشكل 4: قوة القيود: منحنى مقلوب توضيحي
# قيد معتدل يرفع الإبداع لأنه يجبر على حلول جديدة؛ قيد خانق يقتله.
# الدليل: دكتور سوس كتب بكتابه بـ 50 كلمة فقط فصار الأكثر مبيعًا.
# ------------------------------------------------------------------
tightness = np.linspace(0, 10, 101)
creativity = 0.3 + 0.9 * np.exp(-((tightness - 5.0) ** 2) / 6.0) - 0.25 * tightness / 10.0
creativity = np.clip(creativity, 0, None)
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(tightness, creativity, color=GREEN, lw=2.5)
ax.axvline(5.0, color=RED, ls="--", lw=1.2)
ax.set_xlabel(ar("شدة القيد من 0 بلا حدود إلى 10 قيد خانق"))
ax.set_ylabel(ar("قوة الإبداع توضيحي"))
ax.set_title(ar("الشكل 4: القيد المعتدل يلهب الإبداع"))
ax.text(5.1, max(creativity) * 0.92, ar("قيد سوس: 50 كلمة"), color=RED, fontsize=10)
ax.text(0.02, 0.04, ar("نموذج توضيحي: الدليل: القيد يلهمك ويجبرك على الإنجاز"),
        transform=ax.transAxes, fontsize=9, color=GREY)
save(fig, 4)
print("fig4: creativity at tightness 0 =", round(float(creativity[0]), 3),
      "at 5 =", round(float(creativity[50]), 3),
      "at 10 =", round(float(creativity[-1]), 3))
check("moderate constraint beats no constraint", creativity[50] > creativity[0])
check("choking constraint kills creativity", creativity[-1] < creativity[50])

# ------------------------------------------------------------------
# الشكل 5: الدافع يأتي بعد البدء: طقس ثارب كبوابة دخول
# نموذج توضيحي: الدافع منخفض قبل البدء، يرتفع بعد دقائق من الانطلاق
# (قانون نيوتن الأول على العادات). الدليل: ثارب تستيقظ 5:30 وتستقل
# سيارة الأجرة؛ الطقس هو السيارة لا التمرين نفسه.
# ------------------------------------------------------------------
minutes = np.arange(0, 61)
before = np.full(10, 0.15)
after = 0.15 + 0.75 * (1 - np.exp(-np.arange(0, 51) / 12.0))
motivation = np.concatenate([before, after])
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(minutes, motivation, color=BLUE, lw=2.5)
ax.axvline(10, color=RED, ls="--", lw=1.2)
ax.set_xlabel(ar("الدقائق منذ لحظة البدء"))
ax.set_ylabel(ar("مستوى الدافع توضيحي من 0 إلى 1"))
ax.set_title(ar("الشكل 5: ابدأ أولًا، والدافع يلحق بك"))
ax.text(11, 0.25, ar("لحظة البدء: الطقس يفتح الباب"), color=RED, fontsize=10)
ax.text(0.02, 0.96, ar("نموذج توضيحي: الدليل: ثارب 5:30 صباحًا، سيارة أجرة، تمرين ساعتين"),
        transform=ax.transAxes, va="top", fontsize=9, color=GREY)
save(fig, 5)
print("fig5: motivation at minute 0 =", round(float(motivation[0]), 3),
      "at minute 60 =", round(float(motivation[-1]), 3))
check("motivation rises after starting", motivation[-1] > motivation[0] + 0.4)

print(f"ALL CHECKS PASSED: {len(CHECKS)} checks")
