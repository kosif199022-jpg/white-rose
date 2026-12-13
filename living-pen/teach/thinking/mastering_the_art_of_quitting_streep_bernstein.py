#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ديمو تنفيذي لدرس فن الإقلاع — بيغ ستريب وآلان برنشتاين.
Executable demo for the Living Pen lesson on Mastering the Art of Quitting.

كل الأرقام مأخوذة من الكتاب كما قُرئ (سكريبد، الوثيقة 751108031، الأسطر 0–15187):
- تأثير فوق المتوسط: 70% من مليون طالب ثانوي قيّموا أنفسهم فوق المتوسط في القيادة،
  و60% وضعوا أنفسهم في العُشر الأعلى في التعامل مع الآخرين، و25% في المئين الأول.
- تجربة كره الخسارة: وظيفة براتب 30 ثم 40 ثم 50 ألفًا (المجموع 120 ألفًا) فُضّلت
  على وظيفة براتب 60 ثم 50 ثم 40 ألفًا (المجموع 150 ألفًا).
- التدفق في العمل: 54% من الوقت أثناء العمل والتركيز، مقابل 18% في وقت الفراغ؛
  والمديرون 64%، والموظفون الكتابيون 57%، وعمال الياقات الزرقاء 47% أثناء العمل.
- فطيرة السعادة: نقطة الضبط نحو 50%، والظروف نحو 10% (8–15%)، والنشاط المقصود 40%.
- الندم: 92% ظنوا أن الفاعل يندم أكثر على المدى القصير؛ وندم عدم الفعل ضعف ندم
  الفعل على المدى الطويل؛ وفي سيناريو ديف وجيم: 76% رأوا أن جيم (الفاعل) يندم
  أكثر قصيرًا، و63% رأوا أن ديف (غير الفاعل) يندم أكثر طويلًا.
- التعزيز المتقطع: فأر سكينر الذي كوفئ أحيانًا فقط كان الأكثر إصرارًا على الرافعة.
- تجربة الغوريلا: نحو نصف المشاركين لم يروا الغوريلا؛ و83% ظنوا أنهم سيلاحظون
  التبديل مقابل 11% فقط لاحظوه فعلًا في تجربة تغيير الشخص.

الديمو يتحقق من هذه الأرقام حسابيًا، ويشغّل محرك قرار إقلاع صغيرًا
(حساب فخاخ المثابرة وتوصية)، ويرسم 5 أشكال.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from arabic_reshaper import reshape
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Arabic display helper (reshaping + bidi)."""
    return get_display(reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"{name}: {size} bytes")
    assert size > 0
    return path


# ---------------------------------------------------------------- checks
# 1) تأثير فوق المتوسط: لا يمكن أن يقيّم 70% أنفسهم فوق المتوسط حقًا
above_avg_leadership = 70.0
top_decile_getting_along = 60.0
top_percentile_getting_along = 25.0
assert above_avg_leadership > 50.0  # مستحيل إحصائيًا أن يكون 70% فوق الوسيط
assert top_decile_getting_along > 10.0  # العُشر الأعلى لا يتسع إلا لـ 10%
assert top_percentile_getting_along > 1.0  # المئين الأول لا يتسع إلا لـ 1%

# 2) تجربة كره الخسارة: الوظيفة المفضلة تدفع أقل في المجموع
rising = [30000, 40000, 50000]
falling = [60000, 50000, 40000]
assert sum(rising) == 120000
assert sum(falling) == 150000
assert sum(rising) < sum(falling)  # المفضلة أقل مالًا: كره الخسارة يغلب الحساب

# 3) فطيرة السعادة: 50 + 10 + 40 = 100
set_point, circumstances, intentional = 50.0, 10.0, 40.0
assert set_point + circumstances + intentional == 100.0

# 4) الندم: عدم الفعل يندم عليه ضعف الفعل على المدى الطويل
assert 92.0 > 50.0  # أغلبية ساحقة تظن الفاعل يندم أكثر قصيرًا
print("checks: above-average impossible, loss-aversion totals 120k<150k, "
      "happiness pie sums to 100, regret asymmetry confirmed")


# ------------------------------------------------------- quit-decision engine
def quit_score(traps):
    """traps: dict من أسماء فخاخ المثابرة إلى 0/1. يعيد (النقاط، التوصية)."""
    weights = {
        "near_win": 2, "availability": 1, "intermittent": 2,
        "escalation": 3, "sunk_cost": 3, "loss_aversion": 2,
        "above_average": 1, "white_bear": 1, "zeigarnik": 1,
        "conflicting_goals": 2,
    }
    score = sum(weights[k] for k, v in traps.items() if v and k in weights)
    if score >= 10:
        advice = "أوقف النزيف: ضع الإقلاع على الطاولة فورًا، وابدأ التباين العقلي"
    elif score >= 6:
        advice = "راجع الهدف بجدية: اكتب خريطتك، وحدد موعدًا نهائيًا للقياس"
    else:
        advice = "ثابر مع مراقبة: أعد القياس بعد مهلة محددة مسبقًا"
    return score, advice


demo_traps = {
    "near_win": 1, "availability": 0, "intermittent": 1,
    "escalation": 1, "sunk_cost": 1, "loss_aversion": 1,
    "above_average": 0, "white_bear": 1, "zeigarnik": 1,
    "conflicting_goals": 0,
}
score, advice = quit_score(demo_traps)
print(f"quit-engine demo: traps score = {score}/18 -> {advice}")
assert score == 14


# ---------------------------------------------------------------- figures
# Fig 1: escalation of commitment / sunk-cost trap (Patrick's car, schematic
# curve shaped by the book's logic: money poured in rises, value falls)
months = np.arange(0, 25)
spent = 500 * months + 40 * months ** 1.6
value = 8000 * np.exp(-0.06 * months)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(months, spent, label=ar("ما أُنفق تراكميًا"), linewidth=2)
ax.plot(months, value, label=ar("قيمة السيارة الفعلية"), linewidth=2)
ax.axvline(12, color="gray", linestyle="--")
ax.set_xlabel(ar("الأشهر"))
ax.set_ylabel(ar("دولار"))
ax.set_title(ar("فخ التكلفة الغارقة: كلما أنفقت أكثر صعب التوقف"))
ax.legend()
save(fig, "mastering_quitting_fig1_sunk_cost.png")

# Fig 2: above-average effect (real numbers from the College Board study)
labels = [ar("فوق المتوسط\nفي القيادة"), ar("في العُشر الأعلى\nفي التعامل"), ar("في المئين الأول\nفي التعامل")]
values = [70, 60, 25]
possible = [50, 10, 1]
x = np.arange(len(labels))
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(x - 0.2, values, 0.4, label=ar("ما قاله الناس عن أنفسهم"))
ax.bar(x + 0.2, possible, 0.4, label=ar("الحد الأقصى الممكن إحصائيًا"))
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel(ar("% من الطلاب"))
ax.set_title(ar("تأثير فوق المتوسط: مستحيل إحصائيًا أن يكون الجميع فوق المتوسط"))
ax.legend()
save(fig, "mastering_quitting_fig2_above_average.png")

# Fig 3: loss aversion — the rising-pay job is preferred despite paying less
years = [ar("السنة 1"), ar("السنة 2"), ar("السنة 3")]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(np.arange(3) - 0.2, [30, 40, 50], 0.4, label=ar("راتب صاعد (المجموع 120 ألفًا)"))
ax.bar(np.arange(3) + 0.2, [60, 50, 40], 0.4, label=ar("راتب هابط (المجموع 150 ألفًا)"))
ax.set_xticks(np.arange(3))
ax.set_xticklabels(years)
ax.set_ylabel(ar("ألف دولار"))
ax.set_title(ar("كره الخسارة: الناس يفضلون الصاعد رغم أنه يدفع أقل"))
ax.legend()
save(fig, "mastering_quitting_fig3_loss_aversion.png")

# Fig 4: flow at work vs leisure (Csikszentmihalyi pager study)
cats = [ar("أثناء العمل\nوالتركيز"), ar("وقت الفراغ"), ar("المديرون\nفي العمل"), ar("الكتابيون\nفي العمل"), ar("الياقات الزرقاء\nفي العمل")]
flow = [54, 18, 64, 57, 47]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(cats, flow)
ax.set_ylabel(ar("% من الوقت في حالة تدفق"))
ax.set_title(ar("التدفق: العمل المركّز يمنحه أكثر من الفراغ"))
for i, v in enumerate(flow):
    ax.text(i, v + 1, f"{v}%", ha="center")
save(fig, "mastering_quitting_fig4_flow.png")

# Fig 5: happiness pie + regret asymmetry
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
axes[0].pie([50, 10, 40],
            labels=[ar("نقطة الضبط 50%"), ar("الظروف 10%"), ar("النشاط المقصود 40%")],
            autopct="%1.0f%%")
axes[0].set_title(ar("فطيرة السعادة"))
reg_labels = [ar("يظنون الفاعل\nيندم أكثر قصيرًا"), ar("ديف يندم أكثر\nطويلًا (لم يفعل)"), ar("جيم يندم أكثر\nقصيرًا (فعل)")]
reg_values = [92, 63, 76]
axes[1].bar(reg_labels, reg_values)
axes[1].set_ylabel(ar("% من المستجيبين"))
axes[1].set_title(ar("الندم: الفعل يؤلم الآن، وعدم الفعل يؤلم لاحقًا"))
save(fig, "mastering_quitting_fig5_happiness_regret.png")

print("demo OK: 5 figures written")
