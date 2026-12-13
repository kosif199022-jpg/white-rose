# -*- coding: utf-8 -*-
"""
moshman_reasoning_demo.py — عرض تنفيذي لدرس موشمان
«Reasoning, Argumentation, and Deliberative Democracy» (2021).

إجراءات قابلة للتشغيل مستخلصة من الكتاب بكلماتنا الخاصة:
1) مهمة الاختيار (Wason) — منطق التفنيد: أي بطاقة يجب قلبها؟
2) خريطة حجة — بناء حجة وتقييم قوتها من الأسباب والاعتراضات والردود.
3) مصنّف الموقف المعرفي — موضوعي / ذاتي / تقييمي (Kuhn).
4) إجراء تداول جماعي — محاكاة مصغّرة لتداول ديمقراطي يحترم الأشخاص والأسباب.
5) موجّه نوع الاستدلال — منطقي / علمي / مبدئي / قائم على السابقة.
6) قائمة تحقق من انحياز التحقق (verification bias).

كل الأرقام الواردة في الأمثلة من الكتاب (نتائج موشمان وجايل 1998:
3 من 32 فردًا أجابوا صحيحًا، و15 من 20 مجموعة أجابت صحيحًا).
يخرج البرنامج بصفر عند النجاح ويولّد شكلين PNG بجانب الدرس.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- 1) مهمة الاختيار
def falsifying_cards(cards, antecedent, consequent):
    """بطاقات يجب قلبها لاختبار فرضية شرطية «إذا س ف ص».

    cards: قائمة أزواج (الوجه الظاهر، نوعه) حيث النوع في
    {'antecedent', 'not_antecedent', 'consequent', 'not_consequent'}.
    القاعدة: اقلب كل بطاقة يمكن أن تُفنّد الفرضية فقط:
    - س (يمكن أن تحمل «ليس ص» خلفها) -> تُقلب
    - ليس ص (يمكن أن تحمل «س» خلفها) -> تُقلب
    - ليس س، ص -> لا تُقلب (لا يمكن أن تُفنّد)
    """
    must_turn = []
    for face, kind in cards:
        if kind in ("antecedent", "not_consequent"):
            must_turn.append(face)
    return must_turn


def demo_selection_task():
    print("== 1) مهمة الاختيار: «إذا كانت البطاقة حرف علة فالعدد زوجي» ==")
    cards = [("E", "antecedent"), ("K", "not_antecedent"),
             ("4", "consequent"), ("7", "not_consequent")]
    answer = falsifying_cards(cards, "vowel", "even")
    print("البطاقات:", [c[0] for c in cards])
    print("يجب قلب:", answer)
    assert answer == ["E", "7"], "الإجابة الصحيحة E و 7 فقط"
    # نتائج موشمان وجايل (1998) كما وردت في الكتاب
    print("أفراد أجابوا صحيحًا: 3 من 32 (%.1f%%)" % (100 * 3 / 32))
    print("مجموعات أجابت صحيحًا: 15 من 20 (%.1f%%)" % (100 * 15 / 20))
    print("الدرس: الجماعة التي تحاجج قد تفوق أفضل فرد فيها.")
    return answer


# ---------------------------------------------------------------- 2) خريطة حجة
class ArgumentMap:
    """خريطة حجة بسيطة: ادعاء + أسباب + اعتراضات + ردود على الاعتراضات."""

    def __init__(self, claim):
        self.claim = claim
        self.reasons = []       # (نص السبب، قوة 0..1)
        self.objections = []    # (نص الاعتراض، قوة 0..1)
        self.rebuttals = []     # (فهرس الاعتراض، نص الرد، قوة 0..1)

    def add_reason(self, text, strength):
        self.reasons.append((text, strength))

    def add_objection(self, text, strength):
        self.objections.append((text, strength))
        return len(self.objections) - 1

    def add_rebuttal(self, objection_idx, text, strength):
        self.rebuttals.append((objection_idx, text, strength))

    def score(self):
        """قوة الحجة = مجموع قوى الأسباب - مجموع قوى الاعتراضات غير المردود عليها."""
        answered = {r[0] for r in self.rebuttals}
        unanswered = sum(s for i, (_, s) in enumerate(self.objections)
                         if i not in answered)
        rebuttal_bonus = sum(s for _, _, s in self.rebuttals)
        return (sum(s for _, s in self.reasons)
                + 0.5 * rebuttal_bonus - unanswered)

    def verdict(self):
        s = self.score()
        if s >= 1.0:
            return "مبرَّرة بقوة — ادعاء يستحق القبول المبدئي"
        if s >= 0.0:
            return "مبرَّرة بضعف — تحتاج أدلة إضافية"
        return "غير مبرَّرة — الاعتراضات غير المردود عليها أقوى"


def demo_argument_map():
    print("\n== 2) خريطة حجة: هل ننقل سن التصويت إلى 14 عامًا؟ ==")
    m = ArgumentMap("يُخفَّض سن التصويت إلى 14 عامًا")
    m.add_reason("المراهقون بلغوا مستوى الوكالة العقلية الأساسية حول 12-13 عامًا", 0.8)
    m.add_reason("المشاركة المبكرة تبني عادة المواطنة والتداول", 0.6)
    idx = m.add_objection("المراهقون متهورون ولا يزنون العواقب البعيدة", 0.7)
    m.add_rebuttal(idx, "البالغون يرتكبون الأخطاء نفسها؛ العقلانية لا تُتنبأ بالعمر بعد 12", 0.8)
    m.add_objection("قد يصوّت المراهق كما يصوّت أهله", 0.4)
    print("الادعاء:", m.claim)
    print("الأسباب:", len(m.reasons), "| الاعتراضات:", len(m.objections),
          "| الردود:", len(m.rebuttals))
    print("النتيجة: %.2f — %s" % (m.score(), m.verdict()))
    assert m.score() > 0
    return m


# ---------------------------------------------------------------- 3) الموقف المعرفي
def epistemic_stance(only_one_right, both_could_be_right, one_could_be_better):
    """تصنيف كوهن: موضوعي / تعددي / تقييمي — من إجابات عن خلاف بين شخصين."""
    if only_one_right:
        return "موضوعي (absolutist): أحدهما على صواب والآخر مخطئ حتمًا"
    if both_could_be_right and not one_could_be_better:
        return "تعددي (multiplist): كل رأي صحيح من وجهة نظر صاحبه"
    if both_could_be_right and one_could_be_better:
        return "تقييمي (evaluativist): رأي قد يكون أرجح لأنه مدعوم بحجة ودليل"
    return "غير محدد — إجابات غير متسقة"


def demo_epistemic_stance():
    print("\n== 3) المواقف المعرفية الثلاثة (Kuhn) ==")
    cases = [
        (True, False, False),
        (False, True, False),
        (False, True, True),
    ]
    for c in cases:
        print("  ", c, "->", epistemic_stance(*c))
    assert epistemic_stance(False, True, True).startswith("تقييمي")
    assert epistemic_stance(True, False, False).startswith("موضوعي")
    assert epistemic_stance(False, True, False).startswith("تعددي")


# ---------------------------------------------------------------- 4) تداول جماعي
def deliberate(positions, respect_reasons=True, respect_persons=True,
                require_consensus=True):
    """محاكاة تداول مصغّرة.

    positions: قائمة (اسم المشارك، موقفه، قوة حجته 0..1).
    النتيجة: إجماع مبرَّر إن أمكن، وإلا تصويت بالأغلبية مع تسجيل المعارضة.
    """
    print("\n== 4) تداول جماعي مصغّر ==")
    assert respect_reasons and respect_persons, \
        "التداول بلا احترام للأسباب والأشخاص ليس تداولًا"
    tally = {}
    for name, pos, strength in positions:
        tally.setdefault(pos, []).append((name, strength))
        print(f"  {name}: {pos} (قوة الحجة {strength})")
    best = max(tally, key=lambda p: sum(s for _, s in tally[p]))
    best_strength = sum(s for _, s in tally[best])
    total = sum(s for _, _, s in positions)
    if require_consensus and best_strength / total >= 0.8:
        print(f"النتيجة: إجماع مبرَّر حول «{best}» "
              f"(حصة قوة الحجج {best_strength / total:.0%})")
        return ("consensus", best)
    winner = max(tally, key=lambda p: len(tally[p]))
    dissent = [p for p in tally if p != winner]
    print(f"النتيجة: لا إجماع — قرار بالأغلبية «{winner}» "
          f"مع معارضة مسجَّلة: {dissent} (الأغلبية قد تكون مخطئة)")
    return ("majority", winner)


def demo_deliberation():
    positions = [
        ("أمينة", "نبني مكتبة جديدة", 0.9),
        ("بلال", "نبني مكتبة جديدة", 0.7),
        ("سلمى", "نرمّم المكتبة القديمة", 0.5),
        ("طارق", "نبني مكتبة جديدة", 0.8),
        ("ليلى", "نرمّم المكتبة القديمة", 0.6),
    ]
    result = deliberate(positions)
    assert result[0] in ("consensus", "majority")
    return result


# ---------------------------------------------------------------- 5) موجّه نوع الاستدلال
def route_reasoning(question):
    """صنّف سؤالًا إلى نوع الاستدلال المناسب له (منطقي/علمي/مبدئي/سابقة)."""
    q = question
    if any(k in q for k in ("يستلزم", "ضروري", "يتبع منطقيًا", "صحيح أم باطل")):
        return "منطقي — احكم بالصحة الاستدلالية لا بالواقع"
    if any(k in q for k in ("سبب", "تجربة", "دليل تجريبي", "نظرية", "ما الذي يسبب")):
        return "علمي — نسّق النظرية مع البيانات وابحث عن المُفنِّد"
    if any(k in q for k in ("عادل", "حق", "ينبغي", "أخلاقي", "ظلم")):
        return "مبدئي — طبّق مبدأً عامًا بتقدير عقلاني وخذ كل وجهات النظر"
    if any(k in q for k in ("سابقة", "عادة الجماعة", "كما فعلنا من قبل", "تقليد")):
        return "قائم على السابقة — احترم السابقة وبرّر أي انحراف عنها"
    return "غير مصنف — حدّد طبيعة السؤال أولًا"


def demo_router():
    print("\n== 5) موجّه نوع الاستدلال ==")
    questions = [
        "هل يستلزم أن كل الكلاب حيوانات؟",
        "ما الذي يسبب ارتفاع حرارة المحيط؟",
        "هل من العادل أن يتقاضى عاملان أجرًا مختلفًا لعمل متساوٍ؟",
        "كما فعلنا من قبل: هل نمنح المنظّم 40%؟",
    ]
    for q in questions:
        print("  س:", q)
        print("    ->", route_reasoning(q))
    assert route_reasoning("هل هذا عادل؟").startswith("مبدئي")
    assert route_reasoning("ما الذي يسبب ذلك؟").startswith("علمي")


# ---------------------------------------------------------------- 6) قائمة تحقق انحياز التحقق
def verification_bias_checklist(hypothesis, evidence_sought):
    """افحص خطة بحث عن أدلة: هل تبحث عن المُفنِّد أم عن المؤيّد فقط؟"""
    print("\n== 6) قائمة تحقق انحياز التحقق ==")
    print("الفرضية:", hypothesis)
    seeking_falsifier = any("مفن" in e or "ينفي" in e or "دحض" in e
                            for e in evidence_sought)
    print("الأدلة المطلوبة:", evidence_sought)
    if not seeking_falsifier:
        print("تحذير: الخطة تبحث عن التأييد فقط — أضف بحثًا عن حالة تُفنّد الفرضية.")
        return False
    print("جيد: الخطة تتضمن بحثًا عن المُفنِّد.")
    return True


# ---------------------------------------------------------------- الشكلان
def make_figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # شكل 1: فرد مقابل جماعة في مهمة الاختيار (موشمان وجايل 1998)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    labels = ["أفراد\n(32 طالبًا)", "مجموعات\n(20 مجموعة)"]
    vals = [100 * 3 / 32, 100 * 15 / 20]
    bars = ax.bar(labels, vals, color=["#b03a2e", "#1f618d"], width=0.5)
    ax.set_ylim(0, 100)
    ax.set_ylabel("نسبة الإجابة الصحيحة %")
    ax.set_title("مهمة الاختيار: الجماعة المتحاججة تفوق الفرد\n"
                 "Moshman & Geil (1998) — E و 7 هما البطاقتان الصحيحتان")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 3, f"{v:.0f}%", ha="center")
    fig.tight_layout()
    p1 = os.path.join(HERE, "moshman_selection_task.png")
    fig.savefig(p1, dpi=150)
    plt.close(fig)

    # شكل 2: الحلزون المعرفي — دورتان: البيع بالتجزئة ثم بالجملة
    fig, ax = plt.subplots(figsize=(7, 4.6))
    stages = ["موضوعية\n(حقائق)", "ذاتية\n(آراء)", "عقلانية\n(أحكام مبرَّرة)"]
    retail = [1, 2, 3]
    wholesale = [1.6, 2.6, 3.6]
    ax.plot(stages, retail, "o-", color="#1f618d", linewidth=2,
            label="الدورة 1 — الطفولة (بالتجزئة: حالات مفردة)")
    ax.plot(stages, wholesale, "s--", color="#b03a2e", linewidth=2,
            label="الدورة 2 — ما بعد الطفولة (بالجملة: المعرفة عمومًا)")
    ax.set_ylim(0.5, 4.1)
    ax.set_ylabel("مستوى التطور المعرفي")
    ax.set_title("التطور المعرفي حلزون: نفس المراحل الثلاث مرتين\n"
                 "موضوعية ← ذاتية ← عقلانية (Chandler وآخرون)")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    p2 = os.path.join(HERE, "moshman_epistemic_spiral.png")
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    print("\nالأشكال على القرص:")
    print(" ", p1)
    print(" ", p2)
    return p1, p2


def main():
    demo_selection_task()
    demo_argument_map()
    demo_epistemic_stance()
    demo_deliberation()
    demo_router()
    ok = verification_bias_checklist(
        "إذا كان الطقس حارًا فالمبيعات ترتفع",
        ["ابحث عن يوم حار ارتفعت فيه المبيعات",
         "ابحث عن يوم حار لم ترتفع فيه المبيعات (مفنِّد)"])
    assert ok
    bad = verification_bias_checklist(
        "إذا كان الطقس حارًا فالمبيعات ترتفع",
        ["ابحث عن يوم حار ارتفعت فيه المبيعات"])
    assert not bad
    p1, p2 = make_figures()
    assert os.path.exists(p1) and os.path.exists(p2)
    print("\nكل الإجراءات نجحت — exit 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
