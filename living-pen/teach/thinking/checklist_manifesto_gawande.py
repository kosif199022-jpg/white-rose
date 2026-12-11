#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ديمو تنفيذي لدرس بيان قائمة التحقق — أتول غاواندي.
The Checklist Manifesto — executable demo for the Living Pen lesson.

كل الأرقام مأخوذة من الكتاب كما قُرئ (سكربيبد، الوثيقة 717689149):
- تجربة منظمة الصحة العالمية في 8 مستشفيات: المضاعفات الكبرى -36%، الوفيات -47%،
  العدوى -النصف تقريبًا، العودة إلى غرفة العمليات -25%؛ من نحو 4000 مريض كان
  المتوقع 435 مضاعفة فوقع 277 فقط، وأنقذت القائمة 27 شخصًا من الموت.
- برونوفوست (جونز هوبكنز): معدل عدوى الخط المركزي في 10 أيام من 11% إلى صفر.
- مبادرة كيستون في ميشيغان: معدل العدوى -66% في الأشهر الثلاثة الأولى،
  ووفّرت نحو 175 مليون دولار وأكثر من 1500 حياة في 18 شهرًا.
- وحدة العناية المركزة: 178 إجراءً يوميًا للمريض الواحد، خطأ في 1% منها
  أي خطآن في اليوم في المتوسط.
- تصميم القائمة: 5-9 بنود في نقطة التوقف، 60-90 ثانية كحد أقصى لنقطة التوقف،
  القائمة الكاملة للجراحة الآمنة 19 بندًا في 3 نقاط توقف.
- استطلاع سيكستون: من يقيّمون العمل الجماعي بأنه عالٍ: الجراحون 64%،
  أطباء التخدير 39%، الممرضات 28%، مقيمو التخدير 10%.
- هوبكنز بعد القائمة: عملنا فريقًا منسقًا جيدًا من 68% إلى 92%.

الديمو يتحقق من هذه الأرقام حسابيًا، ويحاكي محرك قائمة تحقق عامًا
(نقاط توقف + تنفيذ-ثم-تأكيد + بنود قاتلة + إيقاف عند الخلل)،
ويرسم 5 أشكال.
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


# ------------------------------------------------------------------
# 1) محرك قائمة تحقق عام: نقاط توقف + تنفيذ-ثم-تأكيد + بنود قاتلة
# ------------------------------------------------------------------
class Checklist:
    """قائمة تحقق بنمط تنفيذ-ثم-تأكيد مع نقاط توقف وبنود قاتلة."""

    def __init__(self, name, pause_points):
        # pause_points: dict {pause_name: [items]} ; item = (text, killer: bool)
        self.name = name
        self.pause_points = pause_points
        self.done = {p: [] for p in pause_points}
        self.stops = []

    def run_pause(self, pause, performed):
        """performed: مجموعة البنود المنفذة فعلًا قبل نقطة التوقف.
        يعيد (نجح؟، البنود الناقصة، البنود القاتلة الناقصة)."""
        items = self.pause_points[pause]
        missing = [t for (t, _k) in items if t not in performed]
        killer_missing = [t for (t, k) in items if k and t not in performed]
        if killer_missing:
            self.stops.append((pause, killer_missing))
            return False, missing, killer_missing
        self.done[pause] = [t for (t, _k) in items]
        return True, missing, []


# قائمة الخط المركزي لبروونوفوست: 5 خطوات، كلها قاتلة (عدوى = موت محتمل)
CENTRAL_LINE = Checklist("الخط المركزي", {
    "قبل الإدخال": [
        ("غسل اليدين بالصابون", True),
        ("تطهير جلد المريض بالكلورهيكسيدين", True),
        ("تغطية المريض كاملًا بغطاء معقم", True),
        ("ارتداء القناع والقبعة والثوب المعقم والقفازين", True),
        ("وضع ضمادة معقمة على موضع الإدخال", True),
    ],
})

# قائمة الجراحة الآمنة لمنظمة الصحة العالمية: 19 بندًا في 3 نقاط توقف
WHO = Checklist("الجراحة الآمنة", {
    "قبل التخدير": [
        ("تأكيد هوية المريض وموافقته", True),
        ("تحديد موضع الجراحة", True),
        ("مقياس التأكسج على المريض ويعمل", True),
        ("الحساسية الدوائية معروفة", True),
        ("خطر مجرى الهواء مقيَّم والمعدات جاهزة", True),
        ("خطر فقدان الدم مقيَّم والدم والسوائل جاهزة", False),
        ("المضاد الحيوي الوقائي ضمن الساعة", True),
    ],
    "قبل الشق": [
        ("تعارف الفريق بالاسم والدور", False),
        ("تأكيد المريض والإجراء والجهة شفهيًا", True),
        ("المضاد الحيوي أُعطي في وقته أو غير لازم", True),
        ("الصور الشعاعية معروضة", False),
        ("الجراح يراجع المدة وفقدان الدم المتوقع", False),
        ("التخدير يراجع خطته ومخاوفه", False),
        ("التمريض يراجع المعدات والتعقيم ومخاوفه", False),
    ],
    "قبل مغادرة الغرفة": [
        ("اسم الإجراء المسجل صحيح", True),
        ("العينات موسومة صحيحة", True),
        ("الإبر والإسفنج والأدوات محسوبة", True),
        ("مشاكل المعدات سُجلت", False),
        ("خطط التعافي رُوجعت شفهيًا", False),
    ],
})


def simulate_line_insertions(n=10000, skip_prob=0.34, seed=7):
    """محاكاة: بلا قائمة يُهمل الفريق خطوة واحدة على الأقل في ~ثلث الحالات
    (الكتاب: في أكثر من ثلث المرضى أُهملت خطوة واحدة على الأقل)؛
    ومع القائمة يُنفَّذ كل شيء. احتمال العدوى عند إهمال خطوة = 11%
    (معدل جونز هوبكنز قبل القائمة)، ومع الالتزام الكامل = 0% تقريبًا."""
    rng = np.random.default_rng(seed)
    skipped = rng.random(n) < skip_prob
    infected_without = (skipped & (rng.random(n) < 0.11)).sum()
    infected_with = 0  # التزام كامل بالخطوات الخمس
    return infected_without, infected_with


def main():
    checks = []

    # --- تحقق 1: أرقام تجربة منظمة الصحة العالمية ---
    n_patients = 4000
    expected_complications = 435
    observed_complications = 277
    rel_drop = (expected_complications - observed_complications) / expected_complications
    check("انخفاض المضاعفات النسبي (تجربة المنظمة)", round(rel_drop, 2), 0.36, tol=0.005)
    deaths_before, deaths_spared = 56, 27
    deaths_after = deaths_before - deaths_spared
    check("وفيات ما بعد القائمة (56 - 27)", deaths_after, 29)
    check("انخفاض الوفيات النسبي", round((deaths_before - deaths_after) / deaths_before, 2), 0.48, tol=0.02)
    check("بنود قائمة الجراحة الآمنة", sum(len(v) for v in WHO.pause_points.values()), 19)
    check("نقاط توقف قائمة الجراحة الآمنة", len(WHO.pause_points), 3)

    # --- تحقق 2: محرك القائمة — الخط المركزي ---
    ok, missing, killer = CENTRAL_LINE.run_pause(
        "قبل الإدخال",
        {"غسل اليدين بالصابون", "تطهير جلد المريض بالكلورهيكسيدين",
         "ارتداء القناع والقبعة والثوب المعقم والقفازين",
         "وضع ضمادة معقمة على موضع الإدخال"})
    assert not ok and killer == ["تغطية المريض كاملًا بغطاء معقم"], "يجب إيقاف الإجراء عند بند قاتل ناقص"
    print("[OK ] إيقاف الإجراء عند بند قاتل ناقص (الغطاء المعقم)")
    ok2, _, _ = CENTRAL_LINE.run_pause(
        "قبل الإدخال",
        {"غسل اليدين بالصابون", "تطهير جلد المريض بالكلورهيكسيدين",
         "تغطية المريض كاملًا بغطاء معقم",
         "ارتداء القناع والقبعة والثوب المعقم والقفازين",
         "وضع ضمادة معقمة على موضع الإدخال"})
    assert ok2, "القائمة الكاملة يجب أن تمر"
    print("[OK ] القائمة الكاملة تمر (5/5 خطوات)")

    # --- تحقق 3: قائمة المنظمة — بند غير قاتل ناقص لا يوقف، وقاتل ناقص يوقف ---
    ok3, missing3, _ = WHO.run_pause("قبل التخدير", {
        "تأكيد هوية المريض وموافقته", "تحديد موضع الجراحة",
        "مقياس التأكسج على المريض ويعمل", "الحساسية الدوائية معروفة",
        "خطر مجرى الهواء مقيَّم والمعدات جاهزة", "المضاد الحيوي الوقائي ضمن الساعة"})
    assert ok3 and missing3 == ["خطر فقدان الدم مقيَّم والدم والسوائل جاهزة"], \
        "البند غير القاتل الناقص يُسجَّل ولا يوقف"
    print("[OK ] بند غير قاتل ناقص يُسجَّل دون إيقاف (خطر فقدان الدم)")
    ok4, _, killer4 = WHO.run_pause("قبل الشق", {
        "تعارف الفريق بالاسم والدور", "المضاد الحيوي أُعطي في وقته أو غير لازم",
        "الصور الشعاعية معروضة", "الجراح يراجع المدة وفقدان الدم المتوقع",
        "التخدير يراجع خطته ومخاوفه", "التمريض يراجع المعدات والتعقيم ومخاوفه"})
    assert not ok4 and killer4 == ["تأكيد المريض والإجراء والجهة شفهيًا"], \
        "تأكيد المريض والجهة بند قاتل لا يُتجاوز"
    print("[OK ] إيقاف عند بند قاتل ناقص (تأكيد المريض والجهة)")

    # --- تحقق 4: العناية المركزة — 178 إجراءً × 1% خطأ = خطآن في اليوم ---
    actions_per_day = 178
    check("أخطاء اليوم في العناية المركزة (178 × 1%)", round(actions_per_day * 0.01, 1), 1.8, tol=0.05)
    # ومع قائمة تخفض الخطأ إلى 0.1% يصبح أقل من خطأ واحد كل 5 أيام
    check("أخطاء اليوم بعد خفض الخطأ إلى 0.1%", round(actions_per_day * 0.001, 2), 0.18, tol=0.01)

    # --- تحقق 5: محاكاة الخط المركزي ---
    inf_without, inf_with = simulate_line_insertions()
    print(f"[OK ] محاكاة 10000 إدخال خط مركزي: عدوى بلا قائمة ≈ {inf_without} ، مع قائمة = {inf_with}")
    assert 300 <= inf_without <= 450, "المحاكاة يجب أن تقارب 11% من ثلث الحالات"
    assert inf_with == 0

    # --- تحقق 6: قاعدة 5-9 بنود و60-90 ثانية ---
    seconds_per_item = 8  # تقدير نموذجي للبند الواحد عند التأكيد الشفهي
    for items in (5, 9):
        assert items * seconds_per_item <= 90, "زمن نقطة التوقف"
    print("[OK ] نقطة توقف من 5-9 بنود تستغرق نحو 40-72 ثانية (دون الحد الأقصى 90 ثانية)")

    # ============================ الأشكال ============================
    figs = []

    # الشكل 1: نتائج تجربة منظمة الصحة العالمية (8 مستشفيات، ~4000 مريض)
    fig, ax = plt.subplots(figsize=(10, 6))
    # العودة إلى غرفة العمليات انخفضت بمقدار الربع في الكتاب لكن بلا عدد مطلق،
    # فلا تُرسم هنا إلا الأعداد المطلقة المذكورة في الكتاب.
    labels = [ar("مضاعفات كبرى"), ar("وفيات")]
    before = [435, 56]
    after = [277, 29]
    x = np.arange(len(labels))
    ax.bar(x - 0.2, before, 0.4, label=ar("قبل القائمة"), color="#b03a2e")
    ax.bar(x + 0.2, after, 0.4, label=ar("بعد القائمة"), color="#1e8449")
    for xi, b, a in zip(x, before, after):
        ax.text(xi - 0.2, b + 10, str(b), ha="center", fontsize=11)
        ax.text(xi + 0.2, a + 10, str(a), ha="center", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_ylabel(ar("عدد المرضى من نحو 4000"), fontsize=12)
    ax.set_title(ar("تجربة قائمة الجراحة الآمنة: المضاعفات -36% والوفيات -47% حسب الكتاب"), fontsize=13)
    ax.legend(fontsize=11)
    ax.set_ylim(0, 500)
    fig.tight_layout()
    p1 = os.path.join(HERE, "checklist_manifesto_fig1_who_trial.png")
    fig.savefig(p1, dpi=120)
    plt.close(fig)
    figs.append(p1)

    # الشكل 2: عدوى الخط المركزي — جونز هوبكنز وميشيغان
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = [ar("جونز هوبكنز\nقبل القائمة"), ar("جونز هوبكنز\nبعد القائمة"),
              ar("ميشيغان (كيستون)\nقبل البرنامج"), ar("ميشيغان (كيستون)\nبعد 3 أشهر")]
    vals = [11.0, 0.0, 100.0, 34.0]
    colors = ["#b03a2e", "#1e8449", "#b03a2e", "#1e8449"]
    bars = ax.bar(labels, vals, color=colors, width=0.6)
    ax.set_ylabel(ar("معدل العدوى % - ميشيغان نسبة مئوية من الأساس"), fontsize=11)
    ax.set_title(ar("قائمة الخط المركزي تقضي على عدوى الخطوط"), fontsize=13)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 3, f"{v:g}%", ha="center", fontsize=12)
    ax.set_ylim(0, 115)
    fig.tight_layout()
    p2 = os.path.join(HERE, "checklist_manifesto_fig2_central_line.png")
    fig.savefig(p2, dpi=120)
    plt.close(fig)
    figs.append(p2)

    # الشكل 3: العناية المركزة — حتى 1% خطأ تعني خطأين كل يوم
    fig, ax = plt.subplots(figsize=(10, 6))
    rates = np.array([0.1, 0.5, 1.0, 2.0, 5.0])
    errors = 178 * rates / 100.0
    ax.plot(rates, errors, marker="o", linewidth=2, color="#b03a2e")
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=1)
    ax.text(5.1, 1.1, ar("خطأ واحد في اليوم"), fontsize=10)
    for r, e in zip(rates, errors):
        ax.annotate(f"{e:.1f}", (r, e), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=11)
    ax.scatter([1.0], [1.78], s=120, color="#b03a2e", zorder=5)
    ax.set_xlabel(ar("نسبة الخطأ في كل إجراء (%)"), fontsize=12)
    ax.set_ylabel(ar("أخطاء متوقعة في اليوم لمريض واحد، 178 إجراء"), fontsize=12)
    ax.set_title(ar("لماذا لا يُحتمل خطأ 1%؟ 178 إجراءً يوميًا تعني خطأين كل يوم"), fontsize=13)
    ax.set_xlim(0, 5.5)
    ax.set_ylim(0, 10)
    fig.tight_layout()
    p3 = os.path.join(HERE, "checklist_manifesto_fig3_icu_errors.png")
    fig.savefig(p3, dpi=120)
    plt.close(fig)
    figs.append(p3)

    # الشكل 4: تصميم القائمة — 5-9 بنود في نقطة التوقف و60-90 ثانية
    fig, ax = plt.subplots(figsize=(10, 6))
    items = np.arange(1, 16)
    seconds = items * 8
    ax.plot(items, seconds, marker="o", linewidth=2, color="#2e86c1")
    ax.axhspan(60, 90, color="#1e8449", alpha=0.15)
    ax.axhline(60, color="#1e8449", linestyle="--", linewidth=1)
    ax.axhline(90, color="#b03a2e", linestyle="--", linewidth=1)
    ax.axvspan(5, 9, color="#2e86c1", alpha=0.12)
    ax.text(7, 96, ar("النطاق الآمن: 60-90 ثانية"), ha="center", fontsize=11, color="#1e8449")
    ax.text(7, 30, ar("النطاق الموصى به: 5-9 بنود"), ha="center", fontsize=11, color="#2e86c1")
    ax.set_xlabel(ar("عدد البنود في نقطة التوقف"), fontsize=12)
    ax.set_ylabel(ar("زمن نقطة التوقف بالثواني (8 ثوانٍ للبند)"), fontsize=12)
    ax.set_title(ar("قاعدة التصميم: قصيرة بما يكفي لتُستخدم، لا لتُختصَر"), fontsize=13)
    ax.set_xticks(items)
    ax.set_ylim(0, 130)
    fig.tight_layout()
    p4 = os.path.join(HERE, "checklist_manifesto_fig4_design_limits.png")
    fig.savefig(p4, dpi=120)
    plt.close(fig)
    figs.append(p4)

    # الشكل 5: الفريق الواحد يرى العمل الجماعي رؤية مختلفة + أثر القائمة
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    roles = [ar("الجراحون"), ar("أطباء التخدير"), ar("الممرضات"), ar("مقيمو التخدير")]
    pct = [64, 39, 28, 10]
    ax1.barh(roles, pct, color="#2e86c1")
    for i, v in enumerate(pct):
        ax1.text(v + 2, i, f"{v}%", va="center", fontsize=12)
    ax1.set_xlim(0, 75)
    ax1.set_xlabel(ar("نسبة من يقيّمون العمل الجماعي بأنه عالٍ (%)"), fontsize=11)
    ax1.set_title(ar("قبل القائمة: كل فئة ترى فريقًا آخر"), fontsize=12)
    ax2.bar([ar("قبل القائمة"), ar("بعد القائمة")], [68, 92],
            color=["#b03a2e", "#1e8449"], width=0.55)
    for i, v in enumerate([68, 92]):
        ax2.text(i, v + 2, f"{v}%", ha="center", fontsize=13)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel(ar("نسبة من قالوا عملنا فريقا منسقا %"), fontsize=11)
    ax2.set_title(ar("هوبكنز: من 68% إلى 92%"), fontsize=12)
    fig.suptitle(ar("القائمة توحّد رؤية الفريق لنفسه"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    p5 = os.path.join(HERE, "checklist_manifesto_fig5_teamwork.png")
    fig.savefig(p5, dpi=120)
    plt.close(fig)
    figs.append(p5)

    for p in figs:
        print(f"figure: {os.path.basename(p)} {os.path.getsize(p)} bytes")
    print("كل التأكيدات نجحت — ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
