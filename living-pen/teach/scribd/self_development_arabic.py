# -*- coding: utf-8 -*-
"""
إجراءات تنفيذية من درس «تطوير الذات ومهارات الحياة» — عماد صالح العزب.

كودنا الخاص: يحوّل قواعد الكتاب إلى إجراءات قابلة للتنفيذ والاختبار:
  1) مصفوفة قرار موزونة (خطوات اتخاذ القرار الناجح + تحليل SWOT)
  2) نموذج تحضير للتفاوض (BATNA، الهدف، حدّ الانسحاب، مصالح الطرف الآخر)
  3) تدقيق الوقت بقاعدة باريتو 80/20
  4) ميزانية مال شخصية (أهداف SMART + تتبّع + ديون)
  5) فحص الثقة بالنفس (قائمة نقاط القوة مقابل التركيز على السلبيات)

شغّل:  python3 self_development_arabic.py
كل الدوال مغطاة بتأكيدات (assertions) تمرّ عند التشغيل.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# 1) اتخاذ القرار الناجح: مصفوفة موزونة + SWOT
# ---------------------------------------------------------------------------

@dataclass
class Decision:
    """قرار واحد: بدائل، معايير موزونة، ودرجات لكل بديل."""
    problem: str
    options: list[str]
    criteria: dict[str, float]  # اسم المعيار -> وزنه (مجموعها = 1.0)
    scores: dict[str, dict[str, float]]  # بديل -> {معيار: درجة 0..10}

    def __post_init__(self) -> None:
        total = sum(self.criteria.values())
        assert abs(total - 1.0) < 1e-9, "مجموع أوزان المعايير يجب أن يساوي 1.0"
        for opt in self.options:
            assert opt in self.scores, f"البديل {opt!r} بلا درجات"
            for crit in self.criteria:
                assert crit in self.scores[opt], f"البديل {opt!r} بلا درجة للمعيار {crit!r}"
                assert 0.0 <= self.scores[opt][crit] <= 10.0, "الدرجة بين 0 و 10"

    def rank(self) -> list[tuple[str, float]]:
        """ترتيب البدائل من الأفضل إلى الأسوأ حسب الدرجة الموزونة."""
        ranked = []
        for opt in self.options:
            total = sum(self.scores[opt][c] * w for c, w in self.criteria.items())
            ranked.append((opt, round(total, 3)))
        return sorted(ranked, key=lambda pair: pair[1], reverse=True)

    def best(self) -> str:
        return self.rank()[0][0]


def swot_check(swot: dict[str, list[str]]) -> list[str]:
    """يفحص اكتمال تحليل SWOT: القوة/الضعف داخلية، الفرص/التهديدات خارجية.
    يرجع قائمة بالثغرات (فارغة = التحليل مكتمل)."""
    gaps = []
    for key in ("strengths", "weaknesses", "opportunities", "threats"):
        items = swot.get(key, [])
        if not items:
            gaps.append(f"القسم {key} فارغ — التحليل غير مكتمل")
        if len(items) < 2:
            gaps.append(f"القسم {key} فيه عنصر واحد فقط — وسّع النظر")
    return gaps


# ---------------------------------------------------------------------------
# 2) التفاوض: نموذج التحضير
# ---------------------------------------------------------------------------

@dataclass
class NegotiationPrep:
    """تحضير تفاوض: قبل أن تجلس إلى الطاولة."""
    topic: str
    my_target: str            # ما أريد الوصول إليه
    my_walk_away: str         # الحد الذي لا أقبل دونه (BATNA)
    my_best_alternative: str  # بديلي الأفضل إن فشل التفاوض
    other_interests: list[str]      # مصالح الطرف الآخر كما أفهمها
    concessions_i_can_give: list[str]
    concessions_i_want: list[str]

    def checklist(self) -> list[str]:
        """قائمة تحقق: ما الذي ما زال ناقصًا قبل التفاوض؟"""
        missing = []
        if not self.my_target.strip():
            missing.append("حدّد هدفك من التفاوض بوضوح")
        if not self.my_walk_away.strip():
            missing.append("حدّد حدّ الانسحاب (BATNA) قبل أن تبدأ")
        if not self.other_interests:
            missing.append("لم تفهم بعد مصالح الطرف الآخر — اسأل وابحث")
        if not self.concessions_i_can_give:
            missing.append("جهّز تنازلات يمكنك تقديمها مقابل مكاسب")
        if len(self.concessions_i_want) == 0:
            missing.append("حدّد ما الذي تريد الحصول عليه تحديدًا")
        return missing

    def is_ready(self) -> bool:
        return not self.checklist()


def persuasion_pitch(need: str, logical_proof: str, emotional_bridge: str) -> str:
    """يبني خطاب إقناع من ثلاثة عناصر كما يعلّم الكتاب:
    فهم حاجة الطرف الآخر + حجة منطقية + جسر عاطفي — بصدق لا بخداع."""
    assert need.strip() and logical_proof.strip() and emotional_bridge.strip()
    return (
        f"أفهم أن ما يهمّك هو: {need}. "
        f"والدليل المنطقي هو: {logical_proof}. "
        f"ولهذا فهذا الحل يخدمك أنت أيضًا: {emotional_bridge}."
    )


# ---------------------------------------------------------------------------
# 3) إدارة الوقت: تدقيق باريتو 80/20
# ---------------------------------------------------------------------------

@dataclass
class Task:
    name: str
    hours_per_week: float
    impact: float  # 0..10 — أثر المهمة على الهدف

    def __post_init__(self) -> None:
        assert self.hours_per_week >= 0
        assert 0.0 <= self.impact <= 10.0


def pareto_audit(tasks: list[Task]) -> dict:
    """يرتّب المهام بالأثر، ويحدّد أقلّ المهام عددًا التي تصنع معظم الأثر.
    يرجع: المهام الحيوية (أعلى 20% عددًا)، ونسبة الأثر التي تصنعها،
    والمهام منخفضة الأثر التي تستحق التفويض أو الحذف أو قول «لا» لها."""
    assert tasks, "لا مهام للتدقيق"
    ranked = sorted(tasks, key=lambda t: t.impact, reverse=True)
    total_impact = sum(t.impact for t in tasks)
    vital_count = max(1, round(len(tasks) * 0.2))
    vital = ranked[:vital_count]
    vital_impact = sum(t.impact for t in vital)
    low = [t for t in ranked if t.impact <= 3.0]
    return {
        "vital_tasks": [t.name for t in vital],
        "vital_share_of_impact": round(vital_impact / total_impact, 3),
        "low_impact_tasks": [t.name for t in low],
        "total_hours": round(sum(t.hours_per_week for t in tasks), 1),
    }


def say_no_filter(task_name: str, serves_goal: bool, is_urgent: bool) -> str:
    """قاعدة «قل لا»: مهمة لا تخدم هدفك وليست عاجلة حقًا تُرفض أو تُفوَّض."""
    if serves_goal:
        return f"اقبل: «{task_name}» تخدم هدفك — ضعها في جدولك."
    if is_urgent:
        return f"فوّض: «{task_name}» عاجلة لكنها لا تخدم هدفك — فوّضها إن أمكن."
    return f"ارفض بلطف: «{task_name}» لا تخدم هدفك وليست عاجلة — قل لا."


# ---------------------------------------------------------------------------
# 4) إدارة المال: ميزانية + أهداف SMART + ديون
# ---------------------------------------------------------------------------

def smart_goal_check(goal: dict[str, bool]) -> list[str]:
    """يفحص هدفًا ماليًا (أو أي هدف) بمعايير SMART الخمسة.
    goal: مفاتيح specific/measurable/achievable/relevant/time_bound -> True/False."""
    names = {
        "specific": "محدد",
        "measurable": "قابل للقياس",
        "achievable": "قابل للتحقيق",
        "relevant": "ذو صلة بهدفك",
        "time_bound": "محدد بزمن",
    }
    return [f"الهدف ليس {names[k]}" for k, v in goal.items() if not v]


def monthly_budget(income: float, categories: dict[str, float]) -> dict:
    """ميزانية شهرية: يتحقق أن مجموع الفئات لا يتجاوز الدخل،
    ويحسب نسبة الادخار. القاعدة الذهبية: ادّخر أولًا، لا مما يتبقى."""
    assert income > 0, "الدخل يجب أن يكون موجبًا"
    total = sum(categories.values())
    savings = categories.get("ادخار", 0.0) + categories.get("استثمار", 0.0)
    return {
        "income": income,
        "total_spending": round(total, 2),
        "within_income": total <= income,
        "savings_rate": round(savings / income, 3),
        "leftover": round(income - total, 2),
    }


def debt_order(debts: list[tuple[str, float, float]]) -> list[str]:
    """ترتيب سداد الديون: الأعلى فائدة أولًا (كما يعلّم الكتاب)."""
    ranked = sorted(debts, key=lambda d: d[2], reverse=True)  # (الاسم، المبلغ، الفائدة%)
    return [name for name, _amount, _rate in ranked]


# ---------------------------------------------------------------------------
# 5) الثقة بالنفس: ميزان القوة
# ---------------------------------------------------------------------------

def confidence_balance(strengths: list[str], weaknesses: list[str]) -> dict:
    """الثقة تُبنى على وعي متوازن: نقاط قوة معترف بها + نقاط ضعف يُعمل عليها.
    من يركّز على السلبيات وحدها يرى نفسه أصغر مما هو."""
    assert strengths, "لا بد من نقطة قوة واحدة على الأقل — اكتبها"
    return {
        "strengths_count": len(strengths),
        "weaknesses_count": len(weaknesses),
        "focus": ("متوازن — تنظر إلى القوة والضعف معًا"
                  if len(strengths) >= len(weaknesses)
                  else "منحاز للسلبيات — أعد كتابة قائمة قوتك وإنجازاتك"),
        "next_step": (f"اعمل على أضعف نقطة: {weaknesses[0]}"
                      if weaknesses else "حافظ على قوتك وطوّرها"),
    }


# ---------------------------------------------------------------------------
# التشغيل التجريبي + التأكيدات
# ---------------------------------------------------------------------------

def main() -> None:
    # --- 1) قرار: أي مشروع أبدأ به؟ ---
    decision = Decision(
        problem="اختيار مشروع جانبي",
        options=["متجر إلكتروني", "دورة تدريبية", "خدمة استشارية"],
        criteria={"العائد": 0.4, "الوقت المتاح": 0.3, "المخاطرة": 0.3},
        scores={
            "متجر إلكتروني": {"العائد": 7, "الوقت المتاح": 5, "المخاطرة": 4},
            "دورة تدريبية": {"العائد": 8, "الوقت المتاح": 8, "المخاطرة": 7},
            "خدمة استشارية": {"العائد": 6, "الوقت المتاح": 9, "المخاطرة": 8},
        },
    )
    ranking = decision.rank()
    assert decision.best() == "دورة تدريبية", ranking
    assert ranking[0][1] == round(8 * 0.4 + 8 * 0.3 + 7 * 0.3, 3)
    print("القرار الأفضل:", decision.best(), "— الترتيب:", ranking)

    swot = {
        "strengths": ["خبرة في المجال", "جمهور موجود"],
        "weaknesses": ["وقت محدود", "لا ميزانية إعلانات"],
        "opportunities": ["طلب متزايد على التعلم عن بعد", "منصات نشر مجانية"],
        "threats": ["منافسون كثر", "تغير خوارزميات المنصات"],
    }
    assert swot_check(swot) == [], swot_check(swot)
    assert len(swot_check({"strengths": []})) >= 1
    print("تحليل SWOT مكتمل ✓")

    # --- 2) تفاوض: تحضير قبل الجلوس إلى الطاولة ---
    prep = NegotiationPrep(
        topic="تفاوض على راتب",
        my_target="زيادة 20% مع يوم عمل عن بعد",
        my_walk_away="أقل من زيادة 10% أرفض وأبحث عن عرض آخر",
        my_best_alternative="عرض عمل آخر براتب أعلى 15%",
        other_interests=["الاحتفاظ بموظف خبير", "ضبط ميزانية الفريق"],
        concessions_i_can_give=["تحمّل مشروع إضافي", "تدريب زميل جديد"],
        concessions_i_want=["زيادة الراتب", "يوم عمل عن بعد"],
    )
    assert prep.is_ready(), prep.checklist()
    assert len(NegotiationPrep("x", "", "", "", [], [], []).checklist()) >= 4
    pitch = persuasion_pitch(
        "الاحتفاظ بخبرتي في الفريق",
        "أنجزت 3 مشاريع قبل موعدها هذا العام",
        "بقائي يعني استقرار الفريق وعدم تكلفة توظيف بديل",
    )
    assert "الاحتفاظ" in pitch and "3 مشاريع" in pitch
    print("التفاوض جاهز ✓ — خطاب الإقناع:", pitch)

    # --- 3) تدقيق الوقت بقاعدة 80/20 ---
    week = [
        Task("إعداد الدورة التدريبية", 10, 9),
        Task("التعلم والقراءة", 6, 8),
        Task("اجتماعات بلا هدف", 5, 2),
        Task("تصفح وسائل التواصل", 7, 1),
        Task("الرد على رسائل غير مهمة", 4, 2),
        Task("الرياضة", 3, 7),
        Task("التخطيط الأسبوعي", 2, 8),
        Task("أعمال إدارية روتينية", 5, 3),
        Task("زيارات اجتماعية", 4, 5),
        Task("مشاهدة تلفاز", 6, 1),
    ]
    audit = pareto_audit(week)
    assert audit["vital_tasks"] == ["إعداد الدورة التدريبية", "التعلم والقراءة"]
    assert audit["vital_share_of_impact"] >= 0.35
    assert "تصفح وسائل التواصل" in audit["low_impact_tasks"]
    assert audit["total_hours"] == 52.0
    print("تدقيق الوقت:", audit)
    assert say_no_filter("اجتماع بلا هدف", False, False).startswith("ارفض")
    assert say_no_filter("مهمة تخدم هدفي", True, False).startswith("اقبل")
    assert say_no_filter("طلب عاجل من مديري", False, True).startswith("فوّض")
    print("مرشح «قل لا» يعمل ✓")

    # --- 4) المال: ميزانية + هدف SMART + ديون ---
    budget = monthly_budget(5000, {
        "إيجار": 1500, "طعام": 1200, "نقل": 400,
        "ترفيه": 300, "ادخار": 1000, "استثمار": 500, "أخرى": 100,
    })
    assert budget["within_income"] is True
    assert budget["savings_rate"] == 0.3
    assert budget["leftover"] == 0.0
    over = monthly_budget(3000, {"إيجار": 2000, "طعام": 1500})
    assert over["within_income"] is False and over["leftover"] == -500.0
    print("الميزانية:", budget)

    good_goal = {"specific": True, "measurable": True, "achievable": True,
                 "relevant": True, "time_bound": True}
    assert smart_goal_check(good_goal) == []
    bad_goal = {"specific": True, "measurable": False, "achievable": True,
                "relevant": True, "time_bound": False}
    assert len(smart_goal_check(bad_goal)) == 2
    print("فحص SMART يعمل ✓")

    debts = [("بطاقة ائتمانية", 2000, 24.0), ("قرض شخصي", 5000, 12.0),
             ("قرض سيارة", 8000, 8.0)]
    assert debt_order(debts) == ["بطاقة ائتمانية", "قرض شخصي", "قرض سيارة"]
    print("ترتيب سداد الديون: الأعلى فائدة أولًا ✓")

    # --- 5) الثقة بالنفس ---
    balance = confidence_balance(
        ["أجيد الشرح", "ملتزم بالمواعيد", "أتعلم بسرعة"],
        ["أخاف من التحدث أمام جمهور"],
    )
    assert balance["focus"].startswith("متوازن")
    skewed = confidence_balance(["شيء واحد"], ["أ", "ب", "ج"])
    assert "منحاز للسلبيات" in skewed["focus"]
    print("ميزان الثقة:", balance)

    print("\nكل التأكيدات نجحت — الإجراءات التنفيذية الخمسة تعمل.")


if __name__ == "__main__":
    main()
