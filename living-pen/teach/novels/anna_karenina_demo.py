# -*- coding: utf-8 -*-
"""
anna_karenina_demo.py — نماذج تنفيذية لدرس «آنا كارينينا» (تولستوي).

كُتب من الصفر لهذا الدرس. كل الأرقام نموذج الدرس الخاص: مقاييس تأويلية
من 0 إلى 10 مبنية على أحداث الحبكة كما قُرئت، وليست عدًّا مقاسًا من النص.

النماذج الأربعة:
1. منحنيَا التوتر للخطين المتوازيين (خط آنا وخط ليفين) عبر الأجزاء الثمانية.
2. حلزون الغيرة عند آنا: مؤشر الغيرة ومؤشر الحرية عبر الأجزاء 1–7.
3. بحث ليفين: الشك مقابل الإيمان عبر الأجزاء الثمانية.
4. متتبع صورة السكة الحديدية: ظهورات النذير الثلاثة وتصاعد ضغطها.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = [1, 2, 3, 4, 5, 6, 7, 8]

# ---------------------------------------------------------------- 1. التوتر
# خط آنا: ينتهي في الجزء السابع (موتها)؛ الجزء الثامن «ما بعد» يُرسم
# كقيمة منخفضة تمثل غيابها وحزن فرونسكي.
ANNA_TENSION = [3, 6, 5, 8, 6, 7, 10, 4]
LEVIN_TENSION = [6, 5, 4, 7, 8, 5, 6, 9]

# ------------------------------------------------------- 2. حلزون الغيرة
# الغيرة عند آنا تكبر كلما ضاقت حريتها؛ الجزء الثامن بلا قيمة (ماتت).
ANNA_JEALOUSY = [1, 3, 2, 4, 5, 6, 9, None]
ANNA_FREEDOM = [8, 6, 7, 4, 5, 4, 1, None]

# -------------------------------------------------------- 3. بحث ليفين
LEVIN_DOUBT = [8, 7, 6, 7, 6, 5, 6, 2]
LEVIN_FAITH = [2, 2, 3, 3, 4, 5, 5, 9]

# ------------------------------------------- 4. صورة السكة الحديدية
# ثلاث ضربات: لقاء المحطة (ج1)، السباق (ج2)، الموت (ج7).
RAILWAY_STRIKES = [
    (1, "station meeting, worker dies"),
    (2, "the race, the mare breaks"),
    (7, "Anna under the train"),
]
RAILWAY_PRESSURE = [2, 5, 5, 6, 6, 7, 10, 3]


def mean(values):
    xs = [v for v in values if v is not None]
    return sum(xs) / len(xs)


def check(condition, message):
    assert condition, message


def main():
    # ---- فحوصات النماذج قبل الرسم
    check(len(ANNA_TENSION) == 8 and len(LEVIN_TENSION) == 8, "tension length")
    check(max(ANNA_TENSION) == 10 and ANNA_TENSION[6] == 10,
          "Anna tension peaks at Part VII (death)")
    check(LEVIN_FAITH[-1] == 9 and LEVIN_DOUBT[-1] == 2,
          "Levin ends in faith, doubt falls")
    check(LEVIN_FAITH[-1] > LEVIN_DOUBT[-1], "faith overtakes doubt in Part VIII")
    check(all(j is None or f is None or j + f <= 10
              for j, f in zip(ANNA_JEALOUSY, ANNA_FREEDOM)),
          "jealousy + freedom never exceed 10")
    check(ANNA_JEALOUSY[6] == 9, "jealousy peaks in Part VII")
    check(len(RAILWAY_STRIKES) == 3, "three railway strikes")
    check(RAILWAY_PRESSURE[6] == 10, "railway pressure peaks at the death")

    # ---- الشكل 1: منحنيَا التوتر المتوازيان
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(PARTS, ANNA_TENSION, marker="o", label="Anna line")
    ax.plot(PARTS, LEVIN_TENSION, marker="s", label="Levin line")
    ax.set_xticks(PARTS)
    ax.set_xlabel("Part")
    ax.set_ylabel("Tension (0-10)")
    ax.set_title("Anna Karenina: two parallel tension curves")
    ax.annotate("death (VII)", xy=(7, 10), xytext=(5.4, 9.4),
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("faith (VIII)", xy=(8, 9), xytext=(6.2, 7.6),
                arrowprops=dict(arrowstyle="->"))
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig1 = os.path.join(HERE, "anna_karenina_tension.png")
    fig.tight_layout()
    fig.savefig(fig1, dpi=120)
    plt.close(fig)

    # ---- الشكل 2: حلزون الغيرة + بحث ليفين
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
    p7 = PARTS[:7]
    ax1.plot(p7, ANNA_JEALOUSY[:7], marker="o", color="crimson",
             label="jealousy")
    ax1.plot(p7, ANNA_FREEDOM[:7], marker="s", color="teal",
             label="freedom")
    ax1.set_xticks(p7)
    ax1.set_xlabel("Part")
    ax1.set_ylabel("Index (0-10)")
    ax1.set_title("Anna: jealousy spiral (Parts I-VII)")
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    ax2.plot(PARTS, LEVIN_DOUBT, marker="o", label="doubt")
    ax2.plot(PARTS, LEVIN_FAITH, marker="s", label="faith")
    ax2.set_xticks(PARTS)
    ax2.set_xlabel("Part")
    ax2.set_ylabel("Index (0-10)")
    ax2.set_title("Levin: doubt gives way to faith")
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    fig2 = os.path.join(HERE, "anna_karenina_levin.png")
    fig.tight_layout()
    fig.savefig(fig2, dpi=120)
    plt.close(fig)

    # ---- التقرير
    print("parts: 8")
    print("Anna tension:  %s" % ANNA_TENSION)
    print("Levin tension: %s" % LEVIN_TENSION)
    print("mean Anna tension: %.2f / 10" % mean(ANNA_TENSION))
    print("mean Levin tension: %.2f / 10" % mean(LEVIN_TENSION))
    print("Anna peak tension: 10 at Part VII (death)")
    print("Levin peak tension: 9 at Part VIII (faith)")
    print("jealousy: %s" % [j if j is not None else "-" for j in ANNA_JEALOUSY])
    print("freedom:  %s" % [f if f is not None else "-" for f in ANNA_FREEDOM])
    print("jealousy x9 from Part I (1) to Part VII (9); freedom 8 -> 1")
    print("Levin doubt: %s" % LEVIN_DOUBT)
    print("Levin faith: %s" % LEVIN_FAITH)
    print("doubt 8 -> 2, faith 2 -> 9 (crossing in Part VIII)")
    print("railway strikes: %d (Parts I, II, VII)" % len(RAILWAY_STRIKES))
    for part, what in RAILWAY_STRIKES:
        print("  Part %s: %s" % (part, what))
    print("railway pressure peaks: 10 at Part VII")
    print("figure saved: %s" % fig1)
    print("figure saved: %s" % fig2)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
