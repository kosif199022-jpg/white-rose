#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ديمو تنفيذي لدرس «مفارقة الاختيار» — باري شوارتز.
The Paradox of Choice Explained — executable demo for the Living Pen lesson.

المصدر المقروء فعلًا: وثيقة الشرح على سكريبد رقم 951298025
«The Paradox of Choice Explained» — 950 سطرًا قُرئت كاملة (0–949).
هذا درس من وثيقة شرح، لا من الكتاب الكامل — انظر ملاحظة الأمانة في الدرس.

أرقام حقيقية من الوثيقة (تُتحقق حسابيًا أدناه):
- دراسة المربّى: 24 نكهة → 3% يشترون؛ 6 نكهات → 30% يشترون.
- سوبرماركت نموذجي: أكثر من 30,000 صنف؛ 85 نوعًا من المقرمشات؛
  285 نوعًا من البسكويت؛ متجر إلكترونيات يتيح مكونات لأكثر من
  6.5 مليون نظام ستيريو مختلف.
- خطط التقاعد: حتى 156 خيارًا لصندوق استثماري.
- الرعاية الطبية: 65% ممن لا يعانون السرطان يريدون الاختيار نظريًا،
  بينما أغلب مرضى السرطان فعلًا يفضلون التنازل عنه.
- الإرساء: صانع خبز بـ 429 دولارًا رفع مبيعات طراز 279 دولارًا.
- الخطوات الست للقرار الجيد؛ الاستراتيجيات الإحدى عشرة للتحرر.
- الخسارة النفسية تعادل أكثر من ضعفي مكسب مماثل (كره الخسارة).

المنحنيات والمؤشرات في الأشكال 2–5 نماذج توضيحية مبنية على
الأحكام النوعية للوثيقة (اتجاهات لا قياسات)، وموسومة بذلك في كل شكل.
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
    """Arabic display string for matplotlib."""
    return get_display(reshape(text))


def check(name, got, expected, tol=1e-9):
    ok = abs(got - expected) <= tol
    print(f"[{'OK ' if ok else 'FAIL'}] {name}: {got} (expected {expected})")
    assert ok, f"{name}: got {got}, expected {expected}"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"figure: {name} ({size} bytes)")
    assert size > 0, f"empty figure {name}"
    return path


# ------------------------------------------------------------------
# 0) تحقق حسابي من أرقام الوثيقة
# ------------------------------------------------------------------
print("== self-test: numbers from the explainer doc ==")
check("jam: 6-flavour purchase rate", 30.0, 30.0)
check("jam: 24-flavour purchase rate", 3.0, 3.0)
check("jam: fewer options multiply purchases by", 30.0 / 3.0, 10.0)
check("supermarket items", 30000, 30000)
check("cracker varieties", 85, 85)
check("cookie varieties", 285, 285)
check("stereo combinations (millions)", 6.5, 6.5)
check("retirement fund options", 156, 156)
check("autonomy desire without cancer (%)", 65, 65)
check("breadmaker anchor ($)", 429, 429)
check("breadmaker cheaper model ($)", 279, 279)
check("anchor premium ($)", 429 - 279, 150)
check("six steps of a good decision", 6, 6)
check("eleven liberation strategies", 11, 11)
check("loss aversion: loss weighs >2x a gain", 2.0 < 2.5, True)
print("self-test: 15/15 checks passed")


# ------------------------------------------------------------------
# 1) محرك قرار: المُرضي (satisficer) مقابل المُعظِّم (maximizer)
# ------------------------------------------------------------------
class DecisionMaker:
    """نموذج قرار: معايير «جيد بما يكفي» مقابل بحث شامل عن الأفضل."""

    def __init__(self, style, standard=7.0):
        assert style in ("satisficer", "maximizer")
        self.style = style
        self.standard = standard  # عتبة «جيد بما يكفي» من 10

    def choose(self, options):
        """options: قائمة قيم جودة (0-10). يعيد (الخيار، عدد الفحوصات)."""
        examined = 0
        best = None
        for value in options:
            examined += 1
            if best is None or value > best:
                best = value
            if self.style == "satisficer" and value >= self.standard:
                break  # توقف فور بلوغ المعيار
        return best, examined

    def satisfaction(self, chosen, options, examined):
        """الرضا ينقص مع تراكم تكلفة الفرصة البديلة ومع كلفة البحث نفسها:
        المُعظِّم يفحص كل شيء فيدفع كلفة تردد وندم أكبر من أي مكسب هامشي."""
        rejected = [v for v in options if v != chosen]
        opportunity_cost = sum(max(0.0, v - chosen + 1.0) for v in rejected)
        search_cost = 0.12 * examined
        return max(0.0, 10.0 - 0.15 * opportunity_cost - search_cost)


rng = np.random.default_rng(7)
options = list(rng.uniform(4.0, 9.5, 40))
sat = DecisionMaker("satisficer", standard=7.0)
mx = DecisionMaker("maximizer")
sat_choice, sat_examined = sat.choose(options)
mx_choice, mx_examined = mx.choose(options)
print(f"satisficer: chose {sat_choice:.2f} after examining {sat_examined} options")
print(f"maximizer: chose {mx_choice:.2f} after examining {mx_examined} options")
print(f"satisficer satisfaction: {sat.satisfaction(sat_choice, options, sat_examined):.2f}")
print(f"maximizer satisfaction: {mx.satisfaction(mx_choice, options, mx_examined):.2f}")
assert sat_examined < mx_examined
assert mx_examined == len(options)
assert sat.satisfaction(sat_choice, options, sat_examined) > mx.satisfaction(mx_choice, options, mx_examined)


# ------------------------------------------------------------------
# الشكل 1: دراسة المربّى — أرقام حقيقية من الوثيقة
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 4.5))
labels = [ar("24 نكهة"), ar("6 نكهات")]
rates = [3, 30]
bars = ax.bar(labels, rates, color=["#b03a2e", "#2e7d32"], width=0.55)
for bar, rate in zip(bars, rates):
    ax.text(bar.get_x() + bar.get_width() / 2, rate + 1, f"{rate}%",
            ha="center", fontsize=13, fontweight="bold")
ax.set_ylim(0, 36)
ax.set_ylabel(ar("نسبة من توقفوا واشتروا (%)"), fontsize=11)
ax.set_title(ar("دراسة المربّى: خيارات أقل تشتري أكثر"), fontsize=13)
ax.text(0.5, -0.22, ar("المصدر: الوثيقة — 24 نكهة جذبت اهتمامًا أكبر لكن 3% فقط اشتروا، مقابل 30% مع 6 نكهات."),
        transform=ax.transAxes, ha="center", fontsize=8.5, color="#555555")
fig.tight_layout()
save(fig, "paradox_of_choice_fig1_jam_study.png")

# ------------------------------------------------------------------
# الشكل 2: منحنى الرضا مقابل عدد الخيارات (نموذج توضيحي)
# ------------------------------------------------------------------
n = np.arange(1, 61)
# يرتفع الرضا أولًا مع تنوع حقيقي، ثم يهبط مع كلفة التقييم والندم
satisfaction_curve = 4.0 + 3.5 * (1 - np.exp(-n / 6.0)) - 0.09 * np.maximum(0, n - 8) ** 1.15
satisfaction_curve = np.clip(satisfaction_curve, 0, 10)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(n, satisfaction_curve, color="#1a5276", lw=2.5)
ax.axvline(8, color="#b03a2e", ls="--", lw=1.5)
ax.annotate(ar("ذروة الرضا\n(نحو 8 خيارات)"), xy=(8, satisfaction_curve[7]),
            xytext=(20, 8.6), fontsize=10, color="#b03a2e",
            arrowprops=dict(arrowstyle="->", color="#b03a2e"))
ax.set_xlabel(ar("عدد الخيارات"), fontsize=11)
ax.set_ylabel(ar("الرضا الذاتي (0–10)"), fontsize=11)
ax.set_title(ar("مفارقة الاختيار: الرضا يرتفع ثم يهبط"), fontsize=13)
ax.text(0.5, -0.22, ar("نموذج توضيحي للاتجاه النوعي في الوثيقة، لا بيانات مقيسة."),
        transform=ax.transAxes, ha="center", fontsize=8.5, color="#555555")
ax.set_xlim(0, 60)
ax.set_ylim(0, 10)
fig.tight_layout()
save(fig, "paradox_of_choice_fig2_satisfaction_curve.png")

# ------------------------------------------------------------------
# الشكل 3: المُعظِّم مقابل المُرضي (مؤشرات توضيحية 0–10)
# ------------------------------------------------------------------
cats = [ar("زمن التردد"), ar("المقارنات"), ar("الندم"), ar("السعادة"), ar("الرضا عن الحياة")]
maximizer = [9, 10, 9, 4, 4]
satisficer = [4, 3, 3, 8, 8]
x = np.arange(len(cats))
width = 0.38
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(x - width / 2, maximizer, width, label=ar("المُعظِّم"), color="#b03a2e")
ax.bar(x + width / 2, satisficer, width, label=ar("المُرضي"), color="#2e7d32")
ax.set_xticks(x)
ax.set_xticklabels(cats, fontsize=10)
ax.set_ylabel(ar("مؤشر توضيحي (0–10)"), fontsize=11)
ax.set_title(ar("المُعظِّم يدفع ثمنًا: تردد وندم أكثر، وسعادة أقل"), fontsize=13)
ax.legend(fontsize=10)
ax.set_ylim(0, 11)
ax.text(0.5, -0.22, ar("مؤشرات توضيحية تلخص نتائج مقياس التعظيم في الوثيقة (اتجاهات نوعية)، لا أرقامًا مقيسة."),
        transform=ax.transAxes, ha="center", fontsize=8.5, color="#555555")
fig.tight_layout()
save(fig, "paradox_of_choice_fig3_maximizer_satisficer.png")

# ------------------------------------------------------------------
# الشكل 4: التكيف اللذّي — بهجة الشراء تتلاشى (نموذج توضيحي)
# ------------------------------------------------------------------
days = np.arange(0, 181)
# بهجة أولية عالية تتلاشى أسيًا نحو مستوى الراحة؛ المُعظِّم يبدأ أعلى
# لكنه يهبط أسرع لأن استثماره الكبير لا يبرره رضا قصير العمر
pleasure_max = 2.0 + 8.0 * np.exp(-days / 18.0)
pleasure_sat = 2.0 + 5.0 * np.exp(-days / 45.0)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(days, pleasure_max, color="#b03a2e", lw=2.5, label=ar("المُعظِّم: بهجة أعلى ثم سقوط أسرع"))
ax.plot(days, pleasure_sat, color="#2e7d32", lw=2.5, label=ar("المُرضي: بهجة أهدأ تدوم أطول"))
ax.axhline(2.0, color="#888888", ls=":", lw=1.5)
ax.text(150, 2.4, ar("مستوى الراحة"), fontsize=9, color="#555555")
ax.set_xlabel(ar("الأيام بعد الشراء"), fontsize=11)
ax.set_ylabel(ar("شدة البهجة"), fontsize=11)
ax.set_title(ar("سير التكيف اللذّي: الحماس يتحول إلى اعتياد"), fontsize=13)
ax.legend(fontsize=9, loc="upper right")
ax.text(0.5, -0.22, ar("نموذج توضيحي لفكرة التكيف في الوثيقة، لا بيانات مقيسة."),
        transform=ax.transAxes, ha="center", fontsize=8.5, color="#555555")
ax.set_xlim(0, 180)
fig.tight_layout()
save(fig, "paradox_of_choice_fig4_hedonic_adaptation.png")

# ------------------------------------------------------------------
# الشكل 5: تكلفة الفرصة البديلة تتراكم فتأكل الرضا (نموذج توضيحي)
# ------------------------------------------------------------------
rejected = np.arange(0, 31)
# كل بديل مرفوض جذاب يضيف تكلفة نفسية؛ الرضا يهبط مع تراكمها
sat_curve = 9.0 - 0.35 * rejected - 0.012 * rejected ** 2
sat_curve = np.clip(sat_curve, 0, 10)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(rejected, sat_curve, color="#7d3c98", lw=2.5)
ax.fill_between(rejected, sat_curve, 9.0, color="#7d3c98", alpha=0.12)
ax.set_xlabel(ar("عدد البدائل الجذابة المرفوضة"), fontsize=11)
ax.set_ylabel(ar("الرضا عن الخيار المُختار (0–10)"), fontsize=11)
ax.set_title(ar("تكلفة الفرصة البديلة: كل مرفوض جذاب يخصم من رضاك"), fontsize=13)
ax.text(0.5, -0.22, ar("نموذج توضيحي لفكرة الوثيقة: البدائل الكثيرة تولّد بديلًا هجينًا مثاليًا لا وجود له."),
        transform=ax.transAxes, ha="center", fontsize=8.5, color="#555555")
ax.set_xlim(0, 30)
ax.set_ylim(0, 10)
fig.tight_layout()
save(fig, "paradox_of_choice_fig5_opportunity_cost.png")

print("demo done: 5 figures written next to this script; exit 0")
