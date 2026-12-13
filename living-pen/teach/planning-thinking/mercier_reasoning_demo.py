# -*- coding: utf-8 -*-
"""
mercier_reasoning_demo.py — ديمو تنفيذي لدرس «لماذا يستدل البشر؟»
(ميرسييه وسبيربر — النظرية الجدلية في الاستدلال).

يحوّل قواعد الدرس إلى إجراءات قابلة للتشغيل:
  1) تقييم حجة (مقدّمات → استنتاج) بمعايير صريحة.
  2) محاكاة مداولة جماعية: أفراد ينتجون حلولًا متحيّزة، والجماعة
     ترشّحها بالتقييم — فيتحسّن الأداء فوق أفضل فرد.
  3) قائمة تحقّق من انحياز «جانبي» (myside bias) قبل نشر أي رأي.
  4) اختبار ويسون المبسّط (بطاقات الحروف/الأرقام) كإجراء قابل للتشغيل.
  5) رسم لوحة توضيحية: الفرد مقابل الجماعة في مهام استدلال.

كل الأرقام في المحاكاة توضيحية من عندنا لشرح الآلية، ما عدا النسب
المذكورة صراحة في الورقة (نحو 10% يجتازون مهمة ويسون القياسية فرادى).
يخرج 0 عند نجاح كل التأكيدات.
"""

import random
import statistics

random.seed(7)

# ------------------------------------------------------------------
# 1) تقييم حجة
# ------------------------------------------------------------------

class Argument:
    """حجة = مقدمات + استنتاج + مصدر."""

    def __init__(self, premises, conclusion, source="غير معروف"):
        self.premises = premises          # قائمة جمل
        self.conclusion = conclusion      # جملة
        self.source = source

    def evaluate(self):
        """تقييم صريح بثلاثة معايير (0..1 لكل معيار):
        - صحة المقدمات (افتراضًا: هل المقدمات مقبولة؟)
        - سلامة الربط (هل الاستنتاج يلزم فعلًا؟)
        - وجود بديل أقوى (هل يوجد تفسير منافس لم يُدحض؟)
        النتيجة الكلية = متوسط المعايير.
        """
        # قاعدة مبسطة قابلة للتشغيل: الربط سليم إذا ذُكرت مقدمة
        # تربط صراحة بين المقدمات والاستنتاج (كلمة «إذن/لذلك»).
        link_ok = any(w in self.conclusion for w in ("إذن", "لذلك", "فإن"))
        # المقدمات مقبولة إذا كانت أكثر من مقدمة واحدة ومحددة.
        premises_ok = len(self.premises) >= 2
        # بديل منافس: نعتبره موجودًا ما لم تُذكر مقدمة تستبعده.
        rival_ok = any("لا يوجد" in p or "يستبعد" in p for p in self.premises)
        scores = {
            "premises": 1.0 if premises_ok else 0.3,
            "link": 1.0 if link_ok else 0.4,
            "no_rival": 1.0 if rival_ok else 0.5,
        }
        total = sum(scores.values()) / 3.0
        verdict = "قوية" if total >= 0.8 else ("متوسطة" if total >= 0.55 else "ضعيفة")
        return scores, total, verdict


# ------------------------------------------------------------------
# 2) محاكاة مداولة جماعية (الترشيح بالتقييم)
# ------------------------------------------------------------------

def individual_attempt(correct_prob=0.10):
    """محاولة فردية: ينتج الفرد الحل الصحيح باحتمال صغير
    (مهمة ويسون: نحو 10% فرادى حسب الورقة)."""
    return random.random() < correct_prob


def group_deliberation(n_members=4, correct_prob=0.10, rounds=3):
    """جماعة: كل عضو يقترح حلًا؛ الجماعة تقيّم الحلول وترشّحها.
    في كل جولة، إن اقترح أي عضو الحل الصحيح، يكتشفه التقييم
    الجماعي باحتمال عالٍ (التقييم أسهل من الإنتاج)؛ وإن لم يقترحه
    أحد، تولّد الجولة التالية فرضيات جديدة جزئيًا.
    يعيد (نجحت؟، عدد الجولات المستعملة)."""
    for r in range(1, rounds + 1):
        proposals = [individual_attempt(correct_prob) for _ in range(n_members)]
        if any(proposals):
            # التقييم الجماعي يكتشف الحل الصحيح متى عُرض عليه.
            if random.random() < 0.9:
                return True, r
        # جولة جديدة: فرضيات جديدة جزئيًا (احتمال أعلى قليلًا).
        correct_prob = min(0.35, correct_prob + 0.05)
    return False, rounds


def simulate(n_groups=200, n_members=4):
    """قارن: فرادى مقابل جماعات."""
    solo = sum(individual_attempt() for _ in range(n_groups)) / n_groups
    group = sum(group_deliberation(n_members=n_members)[0]
                for _ in range(n_groups)) / n_groups
    return solo, group


# ------------------------------------------------------------------
# 3) قائمة تحقّق من انحياز جانبي (myside bias)
# ------------------------------------------------------------------

MYSIDE_CHECKLIST = [
    "هل بحثت عن دليل ضد رأيي بقدر ما بحثت عن دليل معه؟",
    "هل جرّبت صياغة أقوى حجة للطرف الآخر قبل الرد؟",
    "هل غيّرت رأيي آخر مرة واجهت فيها دليلًا قويًا؟",
    "هل أقيّم هذه الحجة بالمعيار نفسه لو قالها خصمي؟",
    "هل أسأل نفسي: ما الذي لو كان صحيحًا لأبطل رأيي؟",
]


def myside_check(answers):
    """answers: قائمة bool بنفس طول القائمة. يعيد عدد الإجابات
    الصادقة ونسبة اليقظة. كل «لا» = نقطة انحياز مكشوفة."""
    assert len(answers) == len(MYSIDE_CHECKLIST), "عدد الإجابات لا يطابق القائمة"
    honest = sum(1 for a in answers if a)
    return honest, honest / len(answers)


# ------------------------------------------------------------------
# 4) مهمة ويسون المبسّطة (اختيار البطاقات)
# ------------------------------------------------------------------

# القاعدة: «إذا كان على وجه البطاقة حرف متحرك، فعلى ظهرها رقم زوجي».
# البطاقات المعروضة: A (متحرك)، K (ساكن)، 4 (زوجي)، 7 (فردي).
# الإجابة الصحيحة: اقلب A و 7 فقط (الحالة التي قد تُبطل القاعدة).
WASON_CARDS = ["A", "K", "4", "7"]
WASON_CORRECT = {"A", "7"}


def wason_check(picks):
    """picks: مجموعة البطاقات التي اختارها المشارك لقلبها.
    يعيد (صحيحة؟، ملاحظة)."""
    picks = set(picks)
    if picks == WASON_CORRECT:
        return True, "صحيح: فحصت الحالة المؤكِّدة (A) والحالة المُبطِلة المحتملة (7)."
    missed = WASON_CORRECT - picks
    extra = picks - WASON_CORRECT
    note = []
    if missed:
        note.append("فاتتك بطاقة ضرورية: " + "، ".join(sorted(missed)))
    if extra:
        note.append("بطاقة زائدة لا تفيد الفحص: " + "، ".join(sorted(extra)))
    return False, "؛ ".join(note)


# ------------------------------------------------------------------
# 5) اللوحة التوضيحية
# ------------------------------------------------------------------

def draw_figure(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    solo, group = simulate(n_groups=400)
    # أرقام المحاكاة توضيحية؛ القيمة المرجعية من الورقة: ~10% فرادى.
    labels = ["فرد وحده\n(مهمة ويسون)", "جماعة تتداول\n(4 أعضاء، 3 جولات)"]
    values = [solo * 100, group * 100]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(labels, values, color=["#b03a3a", "#2e6b4f"], width=0.55)
    ax.set_ylim(0, 100)
    ax.set_ylabel("نسبة النجاح % (محاكاة توضيحية)")
    ax.set_title("التقييم الجماعي يرشّح الحلول: الجماعة تتفوق على الفرد")
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.0f}%", ha="center")
    ax.axhline(10, color="#888", linestyle="--", linewidth=1)
    ax.text(1.15, 12, "مرجع الورقة: ~10% فرادى", fontsize=8, color="#555")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return solo, group


# ------------------------------------------------------------------
# التشغيل الرئيسي + التأكيدات
# ------------------------------------------------------------------

def main():
    print("=== 1) تقييم حجة ===")
    good = Argument(
        premises=["كل الثدييات تلد صغارًا أحياء", "الحوت ثديي",
                  "لا يوجد ثديي يبيض"],
        conclusion="إذن الحوت يلد صغارًا أحياء",
    )
    scores, total, verdict = good.evaluate()
    print("حجة قوية:", scores, "المجموع: %.2f" % total, "الحكم:", verdict)
    assert verdict == "قوية" and total >= 0.8

    weak = Argument(
        premises=["بعض الطيور لا تطير"],
        conclusion="النعامة تطير",
    )
    _, total_w, verdict_w = weak.evaluate()
    print("حجة ضعيفة:", "المجموع: %.2f" % total_w, "الحكم:", verdict_w)
    assert verdict_w == "ضعيفة"

    print("\n=== 2) محاكاة مداولة جماعية (400 جماعة × 400 فرد) ===")
    solo, group = simulate(n_groups=400)
    print("نجاح الأفراد: %.1f%%" % (solo * 100))
    print("نجاح الجماعات: %.1f%%" % (group * 100))
    assert group > solo, "الجماعة يجب أن تتفوق على الفرد في المحاكاة"
    assert group > 0.5, "المداولة يجب أن ترفع النجاح فوق النصف"

    print("\n=== 3) قائمة تحقّق انحياز جانبي ===")
    honest, ratio = myside_check([True, False, True, True, False])
    print("إجابات صادقة: %d من %d (يقظة %.0f%%)" % (honest, len(MYSIDE_CHECKLIST), ratio * 100))
    assert honest == 3 and abs(ratio - 0.6) < 1e-9
    full, _ = myside_check([True] * 5)
    assert full == 5

    print("\n=== 4) مهمة ويسون ===")
    ok, note = wason_check({"A", "7"})
    print("A + 7:", ok, "-", note)
    assert ok
    ok2, note2 = wason_check({"A", "4"})
    print("A + 4:", ok2, "-", note2)
    assert not ok2

    print("\n=== 5) اللوحة ===")
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    fig_path = os.path.join(here, "mercier_reasoning_group_vs_solo.png")
    s, g = draw_figure(fig_path)
    print("اللوحة:", fig_path, "(فرد %.0f%% / جماعة %.0f%%)" % (s * 100, g * 100))
    assert os.path.exists(fig_path) and os.path.getsize(fig_path) > 1000

    print("\nكل التأكيدات نجحت — exit 0")


if __name__ == "__main__":
    main()
