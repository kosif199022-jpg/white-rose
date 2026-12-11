# -*- coding: utf-8 -*-
"""
peak_ericsson_pool.py — عرض تنفيذي لدرس ملخص كتاب القمة (إريكسون وبول).

المصدر: ملخص فصل بفصل على Scribd، الوثيقة 830550919، الأسطر 0–540 من 541.
الكتاب الكامل لم يُقرأ. كل الأرقام المأخوذة من الملخص مذكورة في التعليقات،
وأي رقم توضيحي آخر موسوم صراحة بأنه توضيحي لا مصدري.

الأشكال الخمسة:
  1 — نمو ستيف في تذكر الأرقام (أرقام مصدرية: 7، 20، 40، 82).
  2 — طالبا مارتن وفيرنبرغر قبل التدريب وبعده (أرقام مصدرية: 9←13، 11←15).
  3 — مقارنة أنواع الممارسة الثلاثة (نموذج توضيحي، لا أرقام مصدرية).
  4 — منطقة الراحة مقابل النمو (نموذج توضيحي، لا أرقام مصدرية).
  5 — ستيف مقابل رينيه (أرقام مصدرية: 82 مقابل 20).
"""

import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """تشكيل النص العربي وعكسه للعرض الصحيح في matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


# ---------------------------------------------------------------- بيانات مصدرية
# ستيف: البداية نحو 7 أرقام؛ الجلسة 60 ← 20 رقمًا؛ الجلسة 100 ← 40؛
# نحو 200 جلسة ← 82 رقمًا. (الملخص، الأسطر 88-100)
STEVE_SESSIONS = [0, 60, 100, 200]
STEVE_DIGITS = [7, 20, 40, 82]

# مارتن وفيرنبرغر: طالب 9←13، وطالب 11←15 خلال أربعة أشهر. (الأسطر 76-86)
MF_BEFORE = [9, 11]
MF_AFTER = [13, 15]

# رينيه: 20 رقمًا بعد 50 ساعة تدريب. ستيف: 82 رقمًا. (الأسطر 256-262)
RENEE_DIGITS = 20
STEVE_FINAL = 82


def fig_steve(path):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(STEVE_SESSIONS, STEVE_DIGITS, marker="o", linewidth=2.5,
            color="#7b1e26")
    for x, y in zip(STEVE_SESSIONS, STEVE_DIGITS):
        ax.annotate(str(y), (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=12)
    ax.set_xlabel(ar("عدد جلسات التدريب"), fontsize=13)
    ax.set_ylabel(ar("أرقام يتذكرها ستيف"), fontsize=13)
    ax.set_title(ar("ستيف: من 7 أرقام إلى 82 رقمًا في نحو 200 جلسة"), fontsize=14)
    ax.set_xlim(-10, 215)
    ax.set_ylim(0, 92)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_martin_fernberger(path):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    x = [0, 1]
    w = 0.35
    ax.bar([i - w / 2 for i in x], MF_BEFORE, w, label=ar("قبل التدريب"),
           color="#8a8d93")
    ax.bar([i + w / 2 for i in x], MF_AFTER, w, label=ar("بعد أربعة أشهر"),
           color="#7b1e26")
    for i, (b, a) in enumerate(zip(MF_BEFORE, MF_AFTER)):
        ax.text(i - w / 2, b + 0.4, str(b), ha="center", fontsize=12)
        ax.text(i + w / 2, a + 0.4, str(a), ha="center", fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels([ar("الطالب الأول"), ar("الطالب الثاني")], fontsize=12)
    ax.set_ylabel(ar("أرقام يتذكرها"), fontsize=13)
    ax.set_title(ar("طالبا مارتن وفيرنبرغر: من 9 إلى 13 ومن 11 إلى 15"), fontsize=14)
    ax.set_ylim(0, 19)
    ax.legend(fontsize=11, loc="upper left")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_practice_types(path):
    # نموذج توضيحي: لا أرقام مصدرية هنا؛ الترتيب فقط هو المستفاد من الملخص.
    labels = [ar("ساذجة"), ar("هادفة"), ar("متعمدة")]
    values = [1, 3, 5]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar(labels, values, color=["#b9bcc2", "#5b7a99", "#7b1e26"], width=0.55)
    for i, v in enumerate(values):
        ax.text(i, v + 0.15, str(v), ha="center", fontsize=12)
    ax.set_ylabel(ar("قوة التحسين، مقياس توضيحي"), fontsize=13)
    ax.set_title(ar("أنواع الممارسة الثلاثة: قوة التحسين نسبيًا"), fontsize=14)
    ax.set_ylim(0, 6)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_comfort_zone(path):
    # نموذج توضيحي لمنحنيين: البقاء في منطقة الراحة يثبت الأداء،
    # وتحديها يرفعه تدريجيًا. لا أرقام مصدرية هنا.
    weeks = list(range(0, 13))
    plateau = [50 + 2 * w for w in weeks]
    growth = [50 + 2 * w + 3 * w for w in weeks]
    plateau = [min(p, 62) for p in plateau]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(weeks, plateau, marker="o", linewidth=2.5, color="#8a8d93",
            label=ar("البقاء في منطقة الراحة"))
    ax.plot(weeks, growth, marker="s", linewidth=2.5, color="#7b1e26",
            label=ar("تحدي منطقة الراحة كل أسبوع"))
    ax.set_xlabel(ar("الأسابيع"), fontsize=13)
    ax.set_ylabel(ar("مستوى الأداء، مقياس توضيحي"), fontsize=13)
    ax.set_title(ar("منطقة الراحة تثبت الأداء، وتحديها يرفعه"), fontsize=14)
    ax.set_ylim(40, 115)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_steve_vs_renee(path):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    names = [ar("ستيف"), ar("رينيه")]
    vals = [STEVE_FINAL, RENEE_DIGITS]
    ax.bar(names, vals, color=["#7b1e26", "#5b7a99"], width=0.5)
    for i, v in enumerate(vals):
        ax.text(i, v + 2, str(v), ha="center", fontsize=13)
    ax.set_ylabel(ar("أقصى أرقام متذكرة"), fontsize=13)
    ax.set_title(ar("ستيف 82 رقمًا مقابل رينيه 20 رقمًا"), fontsize=14)
    ax.set_ylim(0, 95)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    outputs = [
        ("peak_ericsson_pool_fig1_steve_digits.png", fig_steve),
        ("peak_ericsson_pool_fig2_martin_fernberger.png", fig_martin_fernberger),
        ("peak_ericsson_pool_fig3_practice_types.png", fig_practice_types),
        ("peak_ericsson_pool_fig4_comfort_zone.png", fig_comfort_zone),
        ("peak_ericsson_pool_fig5_steve_vs_renee.png", fig_steve_vs_renee),
    ]

    # فحوص ذاتية على البيانات المصدرية قبل الرسم.
    assert STEVE_DIGITS[-1] == 82, "ستيف وصل إلى 82 رقمًا"
    assert STEVE_DIGITS == sorted(STEVE_DIGITS), "نمو ستيف متصاعد"
    assert MF_AFTER[0] - MF_BEFORE[0] == 4, "الطالب الأول تحسن 4 أرقام"
    assert MF_AFTER[1] - MF_BEFORE[1] == 4, "الطالب الثاني تحسن 4 أرقام"
    assert STEVE_FINAL - RENEE_DIGITS == 62, "الفارق بين ستيف ورينيه 62"
    assert len(STEVE_SESSIONS) == len(STEVE_DIGITS) == 4

    sizes = {}
    for name, maker in outputs:
        path = os.path.join(HERE, name)
        maker(path)
        assert os.path.isfile(path), "الشكل مفقود: %s" % name
        size = os.path.getsize(path)
        assert size > 0, "الشكل فارغ: %s" % name
        sizes[name] = size

    print("Steve digits by session: %s" % list(zip(STEVE_SESSIONS, STEVE_DIGITS)))
    print("Steve final digits: %d" % STEVE_FINAL)
    print("Martin-Fernberger gains: +%d and +%d" %
          (MF_AFTER[0] - MF_BEFORE[0], MF_AFTER[1] - MF_BEFORE[1]))
    print("Renee digits after 50 hours: %d" % RENEE_DIGITS)
    print("Steve minus Renee: %d" % (STEVE_FINAL - RENEE_DIGITS))
    print("Figures written:")
    for name in sizes:
        print("  %s : %d bytes" % (name, sizes[name]))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
