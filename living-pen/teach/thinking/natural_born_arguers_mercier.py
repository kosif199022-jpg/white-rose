# -*- coding: utf-8 -*-
"""
natural_born_arguers_mercier.py — ديمو تنفيذي لدرس «مجادلون بالفطرة»
(ميرسييه، بودري، باجلييري وتروش، 2017 — النظرية الجدلية في الاستدلال).

يحوّل قواعد الدرس إلى إجراءات قابلة للتشغيل:
  1) مسألة المضرب والكرة: الحل الحدسي الخاطئ مقابل الحل الصحيح.
  2) المداولة الجماعية: أفراد متحيّزون + تقييم متبادل = أداء جماعي أعلى.
  3) الفرق بين التقييم الأولي للحجة والتقييم النهائي بعد إنتاج
     الحجج المضادة (لماذا يبدو التقييم متحيزًا وهو ليس كذلك).
  4) حجم الجماعة المثالي (4–5) وانهيار النقاش في الجماعات الكبيرة.
  5) وزن الدليل بحسب الثقة في المصدر (تجربة لقاح فيروس الورم الحليمي).

الأرقام المأخوذة من الورقة نفسها (أو من مصدر تستشهد به): نحو 15%
يحلّون مسألة المضرب والكرة فرادى؛ أداء الجماعة 5 أضعاف أداء الفرد
في تجارب مهمة اختيار واسون (ميرسييه وآخرين 2015) التي تستشهد بها
الورقة؛ المشاركون (حتى الخبراء) قدّروا احتمال إقناع صاحب الإجابة
الصحيحة لصاحب الإجابة الخاطئة بين 50% و75% بينما الواقع قريب من
100%؛ حجم الجماعة المثالي 4–5 أعضاء. أما 75% (= 15% × 5) فليست
رقمًا مطبوعًا في الورقة، بل ضرب توضيحي من عندنا يجمع رقمين من
مهمتين مختلفتين. كل الأرقام الأخرى في المحاكاة توضيحية من عندنا
لشرح الآلية وموسومة كذلك. يخرج 0 عند نجاح كل التأكيدات، وينتج
5 لوحات.
"""

import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(17)

HERE = os.path.dirname(os.path.abspath(__file__))

# أرقام من الورقة نفسها (أو من مصدر تستشهد به)
SOLO_BAT_BALL = 0.15          # نحو 15% يحلّون المسألة فرادى
GROUP_GAIN = 5.0              # أداء الجماعة 5 أضعاف أداء الفرد في تجارب مهمة اختيار واسون (2015)
EST_PERSUADE_LO = 0.50        # تقدير المشاركين: 50%–75%
EST_PERSUADE_HI = 0.75
ACTUAL_PERSUADE = 1.00        # الواقع: قريب من 100%
BEST_GROUP_SIZE = (4, 5)      # الجماعة المثالية 4–5 أعضاء

GROUP_BAT_BALL = SOLO_BAT_BALL * GROUP_GAIN  # ضرب توضيحي من عندنا: 15% × 5 = 75% — ليست رقمًا من الورقة


# ------------------------------------------------------------------
# 1) مسألة المضرب والكرة
# ------------------------------------------------------------------
def bat_and_ball():
    """مضرب وكرة معًا بـ 1.10 دولار، والمضرب أغلى بدولار واحد.
    الإجابة الحدسية 10 سنتات خاطئة؛ الصحيحة 5 سنتات."""
    total, diff = 1.10, 1.00
    ball = (total - diff) / 2.0
    bat = ball + diff
    assert abs(ball - 0.05) < 1e-9, "الكرة 5 سنتات"
    assert abs(bat - 1.05) < 1e-9, "المضرب 1.05 دولار"
    assert abs(bat + ball - total) < 1e-9
    intuitive = 0.10
    assert abs((intuitive + 1.00) + intuitive - total) > 1e-9, \
        "الإجابة الحدسية 10 سنتات لا تحقق المجموع (المضرب يصير 1.10 لا 1.00)"
    return ball, bat


# ------------------------------------------------------------------
# 2) محاكاة المداولة: إنتاج متحيّز + تقييم منصف = ترشيح جماعي
# ------------------------------------------------------------------
def deliberate(n_members=4, n_rounds=2000):
    """كل عضو يبدأ بإجابة خاطئة غالبًا (15% صواب)، ثم تعرض الحجج
    ويقيّمها الأعضاء بإنصاف: الحجة القوية تنتشر، والضعيفة تُرفض.
    النتيجة توضيحية لشرح الآلية لا رقمًا من الورقة."""
    solo_correct = 0
    group_correct = 0
    for _ in range(n_rounds):
        answers = [random.random() < SOLO_BAT_BALL for _ in range(n_members)]
        solo_correct += sum(answers) / n_members
        # إن وُجدت إجابة صحيحة واحدة على الأقل، فالتقييم الجماعي
        # يعرّف الجماعة عليها (الحجة القوية تنتصر في النقاش)
        group_correct += 1 if any(answers) else 0
    solo_rate = solo_correct / n_rounds
    group_rate = group_correct / n_rounds
    assert abs(solo_rate - SOLO_BAT_BALL) < 0.03, solo_rate
    assert group_rate > solo_rate, "الجماعة أفضل من متوسط الفرد"
    # احتمال وجود صائب واحد على الأقل في جماعة من 4:
    # 1 - 0.85^4 ≈ 0.48 — أي أن الترشيح وحده لا يكفي، بل يلزم
    # أن تكون الحجة القوية مقنعة فعلًا (وهذا ما يحدث في الواقع:
    # الإقناع قريب من 100%).
    return solo_rate, group_rate


# ------------------------------------------------------------------
# 3) التقييم الأولي مقابل التقييم النهائي
# ------------------------------------------------------------------
def initial_vs_final_rating():
    """حجة قوية بنتيجتها مخالفة لرأي القارئ: التقييم الأولي (أثناء
    القراءة) منصف، أما التقييم النهائي فينخفض بعد إنتاج حجج مضادة.
    القيم توضيحية لشرح التمييز الذي تقدّمه الورقة."""
    initial = 0.80   # تقييم أولي منصف لحجة قوية
    final = 0.45     # بعد توليد حجج مضادة للدفاع عن الرأي القديم
    assert initial > final, "التقييم النهائي أشد تحيزًا من الأولي"
    assert 0.0 <= final < initial <= 1.0
    return initial, final


# ------------------------------------------------------------------
# 4) حجم الجماعة: جودة النقاش مقابل عدد الأعضاء (توضيحي)
# ------------------------------------------------------------------
def group_size_curve(sizes=range(2, 13)):
    """جودة النقاش ترتفع مع تنوّع الآراء ثم تنهار حين يكبر العدد
    فينقطع إيقاع المحادثة. الذروة عند 4–5 كما تقول الورقة."""
    quality = {}
    for n in sizes:
        diversity = 1.0 - 0.85 ** n          # تنوّع الآراء يزداد
        rhythm = 1.0 if n <= 5 else max(0.15, 1.0 - 0.12 * (n - 5))
        quality[n] = round(diversity * rhythm, 3)
    best = max(quality, key=quality.get)
    assert best in BEST_GROUP_SIZE, best
    return quality


# ------------------------------------------------------------------
# 5) وزن الدليل بحسب الثقة في المصدر (تجربة اللقاح — توضيحي)
# ------------------------------------------------------------------
def trust_weights():
    """الدليل نفسه يؤثر أكثر حين يأتي من مصدر موثوق (يتفق مع آراء
    القارئ السياسية) منه حين يأتي من مصدر غير موثوق. القيم توضيحية."""
    trusted = 0.85
    unattributed = 0.55
    untrusted = 0.30
    assert trusted > unattributed > untrusted
    return trusted, unattributed, untrusted


# ------------------------------------------------------------------
# اللوحات الخمس
# ------------------------------------------------------------------
def fig1_bat_ball():
    labels = ["Solo\n(individual)", "Group\n(discussion)"]
    vals = [SOLO_BAT_BALL * 100, GROUP_BAT_BALL * 100]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(labels, vals, color=["#b03a2e", "#1e8449"])
    ax.set_ylim(0, 100)
    ax.set_ylabel("Correct answers (%)")
    ax.set_title("Bat and Ball: solo ~15% (paper)\n5x gain is Wason task — 75% is illustrative")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.0f}%",
                ha="center", fontsize=12)
    fig.tight_layout()
    p = os.path.join(HERE, "natural_born_arguers_fig1_bat_ball.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig2_estimated_vs_actual():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    axes[0].bar(["Estimated\n(50-75%)", "Actual\n(~100%)"],
                [62.5, 100.0], color=["#7d3c98", "#1e8449"])
    axes[0].set_ylim(0, 110)
    axes[0].set_ylabel("Chance the correct answer convinces (%)")
    axes[0].set_title("Persuasion: estimated vs actual")
    axes[1].bar(["Estimated gain\n(small)", "Actual gain\n(5x)"],
                [1.2, 5.0], color=["#7d3c98", "#1e8449"])
    axes[1].set_ylabel("Group performance / individual performance")
    axes[1].set_title("Group benefit: estimated vs actual")
    fig.suptitle("People (even experts) underestimate argumentation")
    fig.tight_layout()
    p = os.path.join(HERE, "natural_born_arguers_fig2_estimated_vs_actual.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig3_production_vs_evaluation():
    initial, final = initial_vs_final_rating()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    cats = ["Argument\nproduction\n(myside bias, lazy)",
            "Initial evaluation\n(fair, on the spot)",
            "Final rating\nafter counterarguments"]
    vals = [0.25, initial, final]
    bars = ax.bar(cats, vals, color=["#b03a2e", "#1e8449", "#ca6f1e"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Quality / fairness (0-1, illustrative)")
    ax.set_title("Production is biased, evaluation is fair — then bias creeps back")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}",
                ha="center", fontsize=11)
    fig.tight_layout()
    p = os.path.join(HERE, "natural_born_arguers_fig3_production_vs_evaluation.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig4_group_size():
    quality = group_size_curve()
    xs = sorted(quality)
    ys = [quality[n] for n in xs]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(xs, ys, marker="o", color="#1a5276")
    ax.axvspan(4, 5, color="#1e8449", alpha=0.15)
    ax.axvline(4, color="#1e8449", linestyle="--", linewidth=1)
    ax.axvline(5, color="#1e8449", linestyle="--", linewidth=1)
    ax.set_xlabel("Group size (members)")
    ax.set_ylabel("Discussion quality (0-1, illustrative)")
    ax.set_title("Discussion quality peaks at 4-5 members (paper: 4-5)")
    ax.set_xticks(xs)
    fig.tight_layout()
    p = os.path.join(HERE, "natural_born_arguers_fig4_group_size.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig5_trust():
    trusted, unattributed, untrusted = trust_weights()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    cats = ["Trusted source\n(shares views)", "Unattributed",
            "Untrusted source\n(opposing views)"]
    vals = [trusted, unattributed, untrusted]
    bars = ax.bar(cats, vals, color=["#1e8449", "#5d6d7e", "#b03a2e"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Weight given to the same evidence (0-1, illustrative)")
    ax.set_title("Same evidence, different weight: trust in the source decides")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}",
                ha="center", fontsize=11)
    fig.tight_layout()
    p = os.path.join(HERE, "natural_born_arguers_fig5_trust.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def main():
    ball, bat = bat_and_ball()
    print(f"Bat and Ball: ball = ${ball:.2f}, bat = ${bat:.2f} (intuitive $0.10 is wrong)")
    solo_rate, group_rate = deliberate()
    print(f"Deliberation sim (illustrative): solo {solo_rate:.1%}, "
          f"group {group_rate:.1%} — group beats the average individual")
    print(f"Paper: solo ~15% (Bat and Ball); 5x gain is Wason task (Mercier et al. 2015); 15% x 5 = {GROUP_BAT_BALL:.0%} illustrative only")
    initial, final = initial_vs_final_rating()
    print(f"Argument rating: initial {initial:.2f} (fair) vs final {final:.2f} "
          f"(after counterarguments)")
    quality = group_size_curve()
    best = max(quality, key=quality.get)
    print(f"Best group size in curve: {best} members (paper: 4-5)")
    t, u, w = trust_weights()
    print(f"Evidence weight: trusted {t:.2f} > unattributed {u:.2f} > "
          f"untrusted {w:.2f}")
    assert abs(GROUP_BAT_BALL - 0.75) < 1e-9, "illustrative: 5 x 15% = 75%"
    assert ACTUAL_PERSUADE > EST_PERSUADE_HI, "actual persuasion beats estimates"
    assert best in BEST_GROUP_SIZE
    paths = [fig1_bat_ball(), fig2_estimated_vs_actual(),
             fig3_production_vs_evaluation(), fig4_group_size(), fig5_trust()]
    for p in paths:
        size = os.path.getsize(p)
        assert size > 0, p
        print(f"Figure: {os.path.basename(p)} ({size} bytes)")
    print("كل التأكيدات نجحت — exit 0")


if __name__ == "__main__":
    main()
