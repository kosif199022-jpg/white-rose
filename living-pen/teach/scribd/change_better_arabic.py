# -*- coding: utf-8 -*-
"""
change_better_arabic.py — كود مصاحب لدرس «التغيير للأفضل»
(محمد أسامة / فريق أخضر، دار الكرمة 2021 — 21 ملخصًا لكتب تطوير الذات)

كود أصلي مكتوب من الصفر، يحوّل قواعد الكتاب إلى إجراءات قابلة للتنفيذ:
1) متتبّع عادات بدائرة العادة (إشارة → روتين → مكافأة → رغبة) مع مراحل
   اكتساب العادة الثلاث (مقاومة → عدم راحة → تلقائية) — ملخص 7 (قوة العادات).
2) جلسة تركيز بخطة الدقائق الخمس وقانون باركنسون — ملخصا 9 و10.
3) قائمة قرارات (نموذج عدم الخسارة + نظاما كانمان + انحيازات دوبيلي)
   — ملخصات 13 و16 و18.
4) مقسّم مهارات بأسلوب أول 20 ساعة + كايزن (خطوة صغيرة يومية) — ملخصا 5 و6.
5) مصنّف أولويات أ–ب–ج–د–هـ — ملخص 12 (ابدأ بالأهم).

تشغيل:  python3 change_better_arabic.py
كل الادعاءات تُفحص بـ assert، وأي فشل يرفع استثناءً.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta


# ---------------------------------------------------------------------------
# 1) متتبّع العادات — دائرة العادة + مراحل الاكتساب الثلاث
# ---------------------------------------------------------------------------

@dataclass
class Habit:
    """عادة واحدة بدائرة: إشارة، روتين، مكافأة، ورغبة تتولد بالتكرار."""
    name: str
    cue: str
    routine: str
    reward: str
    days_done: list[date] = field(default_factory=list)

    def mark_done(self, day: date) -> None:
        if day not in self.days_done:
            self.days_done.append(day)
            self.days_done.sort()

    def streak(self, today: date) -> int:
        """أطول سلسلة متصلة تنتهي اليوم (الاستمرارية أهم من النتائج)."""
        done = set(self.days_done)
        n = 0
        d = today
        while d in done:
            n += 1
            d -= timedelta(days=1)
        return n

    def stage(self) -> str:
        """مراحل اكتساب العادة: مقاومة (<14 يومًا) → عدم راحة (<40) → تلقائية."""
        n = len(self.days_done)
        if n < 14:
            return "مقاومة"
        if n < 40:
            return "عدم راحة"
        return "تلقائية"

    def swap_routine(self, new_routine: str) -> "Habit":
        """تغيير العادة = ثبّت الإشارة والمكافأة وغيّر الروتين فقط."""
        return Habit(self.name, self.cue, new_routine, self.reward,
                     days_done=list(self.days_done))


# ---------------------------------------------------------------------------
# 2) جلسة تركيز — خطة الدقائق الخمس + قانون باركنسون
# ---------------------------------------------------------------------------

@dataclass
class FocusSession:
    """جلسة تركيز: مهمة واحدة، موعد نهائي، ودقائق خمس للبدء."""
    task: str
    minutes_planned: int
    deadline_minutes: int  # قانون باركنسون: العمل يتمدد ليملأ الوقت المتاح

    def start(self) -> str:
        if self.minutes_planned <= 0:
            raise ValueError("خطط لعدد دقائق موجب")
        return f"ابدأ بخمس دقائق فقط من: {self.task}"

    def parkinson_estimate(self) -> int:
        """الوقت الفعلي المتوقع = الوقت المتاح كاملًا (العمل يتمدد)."""
        return max(self.minutes_planned, self.deadline_minutes)

    def is_focused_block(self) -> bool:
        """كتلة تركيز سليمة: 20 دقيقة عمل ثم راحة قصيرة (ملخص 10)."""
        return 5 <= self.minutes_planned <= 25


# ---------------------------------------------------------------------------
# 3) قائمة قرارات — نموذج عدم الخسارة + فحص الانحيازات
# ---------------------------------------------------------------------------

BIAS_CHECKLIST = [
    "تأثير الهالة",
    "انحياز المصلحة الذاتية",
    "التفلسف",
    "التفكير المستحث",
    "انحياز الفعل",
    "السببية المضللة",
    "إهمال المعدل الأساسي",
    "انحياز السفينة الناجية",
    "التنافر المعرفي",
]

@dataclass
class Decision:
    """قرار يُفحص بنظام كانمان الثاني قبل اعتماده."""
    question: str
    option_a: str
    option_b: str
    worst_case_a: str
    worst_case_b: str
    checked_biases: list[str] = field(default_factory=list)

    def no_loss_model(self) -> str:
        """نموذج عدم الخسارة: في أسوأ الأحوال أستطيع التعامل مع الأمر."""
        return (
            f"الخيار أ ({self.option_a}): أسوأ حال {self.worst_case_a} — "
            f"أستطيع التعامل معه. الخيار ب ({self.option_b}): أسوأ حال "
            f"{self.worst_case_b} — أستطيع التعامل معه. لا خسارة حقيقية."
        )

    def system_two_check(self) -> bool:
        """النظام الثاني يعمل فقط إذا فُحصت الانحيازات كلها."""
        return set(self.checked_biases) >= set(BIAS_CHECKLIST)

    def reference_point(self, amount: float, income: float) -> float:
        """المرجعية الشخصية: قيمة المبلغ نسبةً إلى الدخل (كانمان)."""
        if income <= 0:
            raise ValueError("الدخل يجب أن يكون موجبًا")
        return amount / income


# ---------------------------------------------------------------------------
# 4) مقسّم مهارات — أول 20 ساعة + كايزن
# ---------------------------------------------------------------------------

def kaizen_steps(goal: str, minutes_per_day: int = 5) -> list[str]:
    """خطوات كايزن: أفعال صغيرة سخيفة الصغر، ثابتة، تتضخم تدريجيًا."""
    if minutes_per_day <= 0:
        raise ValueError("الدقائق اليومية يجب أن تكون موجبة")
    return [
        f"اليوم 1: {minutes_per_day} دقائق فقط نحو «{goal}» (دقيقة مشي أمام التلفاز).",
        f"اليوم 7: كرر {minutes_per_day} دقائق — النجاح الصغير يحمي من خيبة الأمل.",
        f"اليوم 21: زد دقيقة واحدة فقط — التغيير الصغير لا يوقظ استجابة الكر والفر.",
        f"اليوم 30: راجع: هل صار الفعل عادة؟ إن نعم، كبّر الخطوة درجة طفيفة.",
    ]


def first_twenty_hours(skill: str, subskills: list[str]) -> dict:
    """أول 20 ساعة: فكّك المهارة إلى مهارات فرعية، وتدرّب على الأهم أولًا."""
    if not subskills:
        raise ValueError("لا بد من مهارة فرعية واحدة على الأقل")
    hours_each = 20.0 / len(subskills)
    return {
        "skill": skill,
        "subskills": subskills,
        "hours_per_subskill": round(hours_each, 2),
        "total_hours": 20.0,
        "rule": "الكم والسرعة أولًا، لا الإتقان — انتقل للجزئية التالية عند مستوى مقبول.",
    }


# ---------------------------------------------------------------------------
# 5) مصنّف أولويات أ–ب–ج–د–هـ — ابدأ بالأهم
# ---------------------------------------------------------------------------

PRIORITY_ORDER = {"أ": 1, "ب": 2, "ج": 3, "د": 4, "هـ": 5}

def sort_priorities(tasks: list[tuple[str, str]]) -> list[str]:
    """رتّب المهام: أ (عواقب وخيمة) أولًا، ولا تبدأ بـ«ب» ما دام «أ» موجودًا."""
    for _, p in tasks:
        if p not in PRIORITY_ORDER:
            raise ValueError(f"أولوية غير معروفة: {p}")
    ranked = sorted(tasks, key=lambda t: PRIORITY_ORDER[t[1]])
    return [name for name, _ in ranked]


def dip_decision(fits_you: bool, has_end: bool, worth_it: bool) -> str:
    """المنخفض (سيث جودين): شجاع = اعبر الحفرة، حكيم = انسحب قبل الدخول،
    متهور = انزل في حفرة تعلم أنها غير مناسبة لك."""
    if not fits_you:
        return "حكيم: انسحب قبل الدخول — وفّر وقتك لحفرة مناسبة."
    if not has_end:
        return "حكيم: نفق بلا نهاية — اخرج منه قبل أن تُحبس فيه."
    if worth_it:
        return "شجاع: انزل إلى الحفرة واعبرها — النتيجة أجمل من البداية."
    return "متهور: لا تنزل في حفرة تعرف أنك لن تكملها."


# ---------------------------------------------------------------------------
# فحوصات ذاتية (assertions)
# ---------------------------------------------------------------------------

def _run_checks() -> None:
    today = date(2026, 12, 2)

    # --- متتبع العادات ---
    h = Habit("مشي", "بعد الإفطار", "مشي دقيقة واحدة", "شعور بالنشاط")
    for i in range(10):
        h.mark_done(today - timedelta(days=i))
    assert h.streak(today) == 10, h.streak(today)
    assert h.stage() == "مقاومة"
    for i in range(10, 45):
        h.mark_done(today - timedelta(days=i))
    assert h.streak(today) == 45
    assert h.stage() == "تلقائية"
    h2 = h.swap_routine("أكل فاكهة أمام التلفاز")
    assert h2.cue == h.cue and h2.reward == h.reward
    assert h2.routine == "أكل فاكهة أمام التلفاز"

    # --- جلسة تركيز ---
    s = FocusSession("كتابة الدرس", minutes_planned=20, deadline_minutes=20)
    assert "خمس دقائق" in s.start()
    assert s.parkinson_estimate() == 20
    assert s.is_focused_block() is True
    assert FocusSession("x", 60, 60).is_focused_block() is False

    # --- قائمة قرارات ---
    d = Decision("أغيّر عملي؟", "البقاء", "الانتقال",
                 "أطلب ترقية", "أجد عملًا جديدًا",
                 checked_biases=list(BIAS_CHECKLIST))
    assert d.system_two_check() is True
    assert "لا خسارة حقيقية" in d.no_loss_model()
    assert abs(d.reference_point(50, 100) - 0.5) < 1e-9
    assert abs(d.reference_point(50, 30000) - 50 / 30000) < 1e-9
    assert Decision("؟", "أ", "ب", "x", "y").system_two_check() is False

    # --- كايزن + أول 20 ساعة ---
    steps = kaizen_steps("تعلم البرمجة", 5)
    assert len(steps) == 4 and "دقيقة" in steps[0]
    plan = first_twenty_hours("المونتاج", ["قص", "صوت", "ألوان", "تصدير"])
    assert plan["total_hours"] == 20.0
    assert abs(plan["hours_per_subskill"] - 5.0) < 1e-9
    assert math.isclose(sum([plan["hours_per_subskill"]] * 4), 20.0)

    # --- الأولويات + المنخفض ---
    ordered = sort_priorities([("بريد", "ج"), ("امتحان", "أ"),
                               ("تفويض تقرير", "د"), ("حذف قديم", "هـ"),
                               ("اجتماع", "ب")])
    assert ordered == ["امتحان", "اجتماع", "بريد", "تفويض تقرير", "حذف قديم"]
    assert dip_decision(True, True, True).startswith("شجاع")
    assert dip_decision(False, True, True).startswith("حكيم")
    assert dip_decision(True, False, True).startswith("حكيم")
    assert dip_decision(True, True, False).startswith("متهور")

    print("كل الفحوصات نجحت: العادات، التركيز، القرارات، كايزن/20 ساعة، الأولويات، المنخفض.")


if __name__ == "__main__":
    _run_checks()

    # عرض توضيحي سريع
    demo = Habit("قراءة", "بعد العشاء", "قراءة صفحتين", "رضا عن النفس")
    demo.mark_done(date(2026, 12, 2))
    print(f"عادة «{demo.name}»: مرحلة {demo.stage()}، سلسلة {demo.streak(date(2026, 12, 2))} يوم.")
    print(kaizen_steps("تعلم لغة جديدة")[0])
    print(first_twenty_hours("الرسم", ["خط", "ظل", "منظور"])["rule"])
    print(sort_priorities([("مذاكرة", "أ"), ("تصفح", "هـ")]))
    print(dip_decision(True, True, True))
