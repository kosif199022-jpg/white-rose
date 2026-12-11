# -*- coding: utf-8 -*-
"""
عقلية الكشّاف — أدوات المراجعة ككود قابل للتنفيذ.

المصدر المُدرَّس: مراجعة أسترال كودكس تن لكتاب جوليا غاليف
«عقلية الكشّاف» — سكريبد، الوثيقة 694738296. هذا الملف لا ينقل
نص المراجعة حرفيًا؛ بل يحوّل أدواتها (تحديث الاحتمالات، الاختبارات
المضادة للواقع، المعايرة، كشف لغة الجندي، خطة «ماذا لو كان صحيحًا»)
إلى دوال قابلة للفحص، ويرسم خمسة أشكال، ثم يتحقق من نفسه.

التشغيل:  python3 scout_mindset_galef_review.py
الخروج:  0 عند نجاح كل الفحوصات.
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


def ar(text):
    """تشكيل نص عربي لعرضه في matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def pick_arabic_font():
    for name in ("Noto Naskh Arabic", "Amiri", "Cairo", "Noto Sans Arabic",
                 "Scheherazade New", "Lateef"):
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except Exception:
            continue
    return "DejaVu Sans"


FONT = pick_arabic_font()
# قائمة خطوط: العربي أولًا، ثم خط لاتيني احتياطي للأرقام و«%» والأقواس.
plt.rcParams["font.family"] = [FONT, "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


# ---------------------------------------------------------------- أدوات
def update_probability(prior, likelihood_ratio):
    """تحديث بايزي: احتمال قبلي + نسبة ترجيح الدليل = احتمال بعدي."""
    odds = prior / (1.0 - prior) * likelihood_ratio
    return odds / (1.0 + odds)


def brier_score(forecasts, outcomes):
    """متوسط مربع الخطأ بين الثقة المعلنة والنتيجة (0 = معايرة مثالية)."""
    return sum((f - o) ** 2 for f, o in zip(forecasts, outcomes)) / len(forecasts)


SOLDIER_WORDS = ["destroy", "crush", "defeat", "attack", "surrender",
                 "entrenched", "shoot down", "poke holes", "knock-down",
                 "undermine", "weaken", "battle", "enemy", "win"]
SCOUT_WORDS = ["evidence", "accurate", "update", "uncertain", "explore",
               "measure", "test", "observe", "revise", "curious",
               "calibrate", "consider", "truth", "map"]


def mindset_score(text):
    """عدّ كلمات لغة الجندي مقابل لغة الكشّاف في نص إنجليزي قصير."""
    low = text.lower()
    soldier = sum(low.count(w) for w in SOLDIER_WORDS)
    scout = sum(low.count(w) for w in SCOUT_WORDS)
    total = soldier + scout
    if total == 0:
        return {"soldier": 0, "scout": 0, "verdict": "no-signal"}
    verdict = "soldier" if soldier > scout else "scout"
    return {"soldier": soldier, "scout": scout, "verdict": verdict}


def counterfactual_consistency(judgment_mine, judgment_theirs):
    """اختبار تبديل الطرف: الحكم نفسه على الفعل نفسه يجب أن يتساوى.

    judgment_mine: شدة إدانتي حين يفعلها فريقي (0..10).
    judgment_theirs: شدة إدانتي حين يفعلها الفريق الآخر (0..10).
    يعيد الفجوة؛ فجوة كبيرة = تحيّز حزبي لا مبدأ ثابت.
    """
    return abs(judgment_mine - judgment_theirs)


def status_quo_test(prefer_now, prefer_if_reversed):
    """اختبار الوضع القائم: هل أفضّل الحالي لمجرد أنه الحالي؟

    prefer_now: تفضيلي للوضع الحالي (0..10).
    prefer_if_reversed: تفضيلي له لو كان هو البديل الجديد (0..10).
    """
    return prefer_now - prefer_if_reversed


def plan_if_true(fear_cost, plan_cost):
    """خطة «ماذا لو كان صحيحًا»: وجود خطة رخيصة يخفف مقاومة الحقيقة.

    يعيد نسبة التخفيف: كلما كانت كلفة الخطة أقل من كلفة الخوف،
    قلّت المقاومة العاطفية لتقبّل الحقيقة.
    """
    if fear_cost <= 0:
        return 0.0
    return max(0.0, 1.0 - plan_cost / fear_cost)


# ---------------------------------------------------------------- أشكال
def fig_update(path):
    """الشكل 1: تحديث احتمال 90% إلى 70% مقابل قلب ثنائي."""
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = [ar("قبل الدليل: 90%"), ar("بعد الدليل: 70%"),
              ar("القلب الثنائي: 100% أو 0%")]
    values = [90, 70, 0]
    colors = ["#8e7cc3", "#3d85c6", "#cc0000"]
    ax.bar(labels, values, color=colors)
    ax.set_ylim(0, 105)
    ax.set_ylabel(ar("درجة الثقة %"))
    ax.set_title(ar("التحديث الاحتمالي ألطف من القلب الثنائي"))
    for i, v in enumerate(values):
        ax.text(i, v + 3, f"{v}%", ha="center")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_calibration(path):
    """الشكل 2: منحنى المعايرة — الثقة المعلنة مقابل التكرار الفعلي."""
    stated = [50, 60, 70, 80, 90, 100]
    observed = [52, 58, 71, 76, 88, 97]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(stated, stated, "--", color="#999999",
            label=ar("معايرة مثالية"))
    ax.plot(stated, observed, "o-", color="#3d85c6",
            label=ar("المُقيَّم الفعلي"))
    ax.set_xlabel(ar("الثقة المعلنة %"))
    ax.set_ylabel(ar("نسبة الصواب الفعلية %"))
    ax.set_title(ar("المعايرة: هل ثقتك تساوي صوابك؟"))
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_language(path):
    """الشكل 3: لغة الجندي مقابل لغة الكشّاف في نصين نموذجيين."""
    soldier_text = ("We must destroy their argument, crush the enemy, "
                    "shoot down every claim and win this battle.")
    scout_text = ("Let us measure the evidence, update our estimate, "
                  "test the claim and consider what is accurate.")
    s1 = mindset_score(soldier_text)
    s2 = mindset_score(scout_text)
    fig, ax = plt.subplots(figsize=(7, 4))
    x = [0, 1]
    ax.bar([i - 0.2 for i in x], [s1["soldier"], s2["soldier"]], 0.4,
           color="#cc0000", label=ar("كلمات الجندي"))
    ax.bar([i + 0.2 for i in x], [s1["scout"], s2["scout"]], 0.4,
           color="#3d85c6", label=ar("كلمات الكشّاف"))
    ax.set_xticks(x)
    ax.set_xticklabels([ar("نص الجندي"), ar("نص الكشّاف")])
    ax.set_ylabel(ar("عدد الكلمات"))
    ax.set_title(ar("اللغة تكشف العقلية قبل الحجة"))
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_counterfactual(path):
    """الشكل 4: فجوة الحكم الحزبي قبل الاختبار المضاد وبعده."""
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = [ar("قبل الاختبار"), ar("بعد الاختبار")]
    gaps = [7.0, 1.0]
    ax.bar(labels, gaps, color=["#cc0000", "#6aa84f"])
    ax.set_ylim(0, 10)
    ax.set_ylabel(ar("فجوة الإدانة بين الفريقين (0–10)"))
    ax.set_title(ar("اختبار تبديل الطرف يكشف التحيّز ثم يضيّقه"))
    for i, v in enumerate(gaps):
        ax.text(i, v + 0.3, f"{v:.0f}", ha="center")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_founders(path):
    """الشكل 5: ثقة المؤسسين المعلنة بنجاح مشاريعهم (من المراجعة).

    بيزوس 30%؛ ماسك أقل من 10% — الشريط مرسوم إلى 10% بوصفه حدًا
    أعلى لا قيمة دقيقة، وعليه وسم «<10%»؛ بانكمان-فرايد 20–25%
    مرسومة كمدى أفقي (شريط من 20 إلى 25) لا كنقطة، ووسمها
    «20–25%». لا يرد في المراجعة رقم لبوتيرين، فلم يُدرج في الشكل.
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    names = [ar("بيزوس: أمازون"), ar("ماسك: سبيس إكس"),
             ar("بانكمان-فرايد")]
    # بيزوس: قيمة دقيقة من المراجعة.
    ax.barh(names[0], 30, color="#3d85c6")
    ax.text(30 + 2, 0, "30%", va="center")
    # ماسك: «أقل من 10%» — الشريط إلى 10% حدٌّ أعلى، بلون أفتح
    # وتخطيط، والوسم «<10%» لا «10%».
    ax.barh(names[1], 10, color="#9db9d5", hatch="//", edgecolor="#3d85c6")
    ax.text(10 + 2, 1, "<10%", va="center")
    # بانكمان-فرايد: مدى 20–25% كشريط من 20 إلى 25، لا نقطة وسطى.
    ax.barh(names[2], 5, left=20, color="#3d85c6")
    ax.text(25 + 2, 2, "20–25%", va="center")
    ax.set_xlim(0, 100)
    ax.set_xlabel(ar("فرصة النجاح المعلنة %"))
    ax.set_title(ar("الواثقون علنًا كانوا صرحاء بعدم اليقين"))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


FIGURES = [
    ("scout_mindset_fig1_update.png", fig_update),
    ("scout_mindset_fig2_calibration.png", fig_calibration),
    ("scout_mindset_fig3_language.png", fig_language),
    ("scout_mindset_fig4_counterfactual.png", fig_counterfactual),
    ("scout_mindset_fig5_founders.png", fig_founders),
]


# ---------------------------------------------------------------- فحوصات
def run_checks():
    checks = []

    # الفحص 1: تحديث الاحتمال — 90% مع دليل معاكس معتدل تصبح ~70%.
    post = update_probability(0.90, 0.259)
    checks.append(("probability-update-90-to-70",
                   abs(post - 0.70) < 0.02, f"posterior={post:.3f}"))

    # الفحص 2: المعايرة — درجة براير لمُقيَّم جيد أقل من 0.10.
    forecasts = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    outcomes = [1, 1, 1, 1, 1, 1]
    score = brier_score(forecasts, outcomes)
    checks.append(("brier-score-below-0.10", score < 0.10,
                   f"brier={score:.4f}"))

    # الفحص 3: كاشف اللغة يميّز نص الجندي عن نص الكشّاف.
    s_soldier = mindset_score("We must destroy their argument and win this battle.")
    s_scout = mindset_score("Let us measure the evidence and update our estimate.")
    ok = (s_soldier["verdict"] == "soldier"
          and s_scout["verdict"] == "scout")
    checks.append(("language-detector-separates", ok,
                   f"soldier={s_soldier} scout={s_scout}"))

    # الفحص 4: اختبار تبديل الطرف يكشف فجوة 7 ثم يضيّقها إلى 1.
    gap_before = counterfactual_consistency(2.0, 9.0)
    gap_after = counterfactual_consistency(4.5, 5.5)
    ok = gap_before == 7.0 and gap_after == 1.0 and gap_after < gap_before
    checks.append(("counterfactual-gap-shrinks", ok,
                   f"before={gap_before} after={gap_after}"))

    # الفحص 5: خطة «ماذا لو كان صحيحًا» تخفف المقاومة.
    relief = plan_if_true(fear_cost=10.0, plan_cost=2.0)
    checks.append(("plan-if-true-relief-0.8", abs(relief - 0.8) < 1e-9,
                   f"relief={relief:.2f}"))

    # الفحص 6: اختبار الوضع القائم يكشف تفضيلًا سببه الاعتياد.
    bias = status_quo_test(prefer_now=8.0, prefer_if_reversed=3.0)
    checks.append(("status-quo-bias-5", bias == 5.0, f"bias={bias}"))

    # الفحص 7: الأشكال الخمسة موجودة وغير فارغة.
    missing = [n for n, _ in FIGURES
               if not os.path.exists(os.path.join(HERE, n))
               or os.path.getsize(os.path.join(HERE, n)) == 0]
    checks.append(("five-figures-on-disk", not missing,
                   f"missing={missing}"))

    return checks


def main():
    for name, fn in FIGURES:
        fn(os.path.join(HERE, name))
        print(f"figure: {name} "
              f"({os.path.getsize(os.path.join(HERE, name))} bytes)")

    checks = run_checks()
    failed = 0
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        failed += 0 if ok else 1
    print(f"verification: {len(checks) - failed}/{len(checks)} checks passed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
