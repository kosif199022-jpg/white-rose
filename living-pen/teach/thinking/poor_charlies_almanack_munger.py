#!/usr/bin/env python3
"""Poor Charlie's Almanack (Charles T. Munger, ed. Peter D. Kaufman, 2005)
— executable decision engine.

Companion to the lesson teach/thinking/poor-charlies-almanack-munger.md.
Own code, written for this lesson. No code copied from any source.

Implements the book's method as executable procedures:
  1. invert()        — inversion: turn a goal into fatal mistakes, then
                       into avoid-rules (Rule 1).
  2. compound()      — compound interest: $1 at 13.4% after tax for 30
                       years becomes $43.50; leverage can take it to $176
                       (Rule 7).
  3. moat_score()    — score a business's economic moat on five factors
                       (Rules 9-10).
  4. risk_decide()   — probability x consequence: reject anything whose
                       downside wipes you out, however small the chance
                       (Rules 12-13).
  5. checklist_run() — run a decision past the 25 psychological
                       tendencies as a checklist; count the red flags
                       (Rules 5, 21-40).
  6. chain_success() — a chain is no stronger than its weakest link;
                       10 links at 90% each give only 35% overall success
                       (Rule 24).

Run:  python3 poor_charlies_almanack_munger.py
Writes 5 PNG figures next to this file and prints a worked example.
"""

from __future__ import annotations

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import arabic_reshaper  # noqa: E402
from bidi.algorithm import get_display  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# Arabic shaping for figures: matplotlib's default font cannot shape Arabic
# (disconnected letters, scrambled word order), so reshape + bidi-reorder
# every Arabic string drawn in a figure, and use a font with Arabic glyphs.
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text: str) -> str:
    """Reshape + bidi-reorder an Arabic string for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


# ---------------------------------------------------------------- functions

def invert(goal: str, fatal_mistakes: list[str]) -> list[str]:
    """Rule 1: turn a goal into fatal mistakes, then into avoid-rules."""
    return [f"لن أفعل: {m}" for m in fatal_mistakes]


def compound(principal: float, rate: float, years: int) -> float:
    """Rule 7: compound interest — principal * (1 + rate) ** years."""
    return principal * (1.0 + rate) ** years


def moat_score(factors: dict[str, float]) -> float:
    """Rules 9-10: average of five moat factors, each 0-10."""
    if not factors:
        return 0.0
    return sum(factors.values()) / len(factors)


def risk_decide(probability: float, loss: float, ruin_threshold: float = 100000.0) -> str:
    """Rules 12-13: expected loss = p * loss; reject ruin whatever the odds."""
    if loss >= ruin_threshold:
        return "مرفوض — خسارة كارثية مهما كان الاحتمال صغيرًا"
    expected = probability * loss
    if expected > 1000.0:
        return f"مرفوض — الخسارة المتوقعة {expected:,.0f} كبيرة"
    return f"مقبول — الخسارة المتوقعة {expected:,.0f} صغيرة"


def chain_success(link_prob: float, n_links: int) -> float:
    """Rule 24: a chain's success is the product of its links' probabilities."""
    return link_prob ** n_links


# The 25 psychological tendencies from Talk Eleven, as a checklist.
TENDENCIES = [
    "فرط الاستجابة للمكافأة والعقاب",
    "الحب",
    "الكره",
    "تجنب الشك",
    "تجنب عدم الاتساق",
    "الفضول",
    "العدالة الكانطية",
    "الحسد والغيرة",
    "المعاملة بالمثل",
    "التأثير من الارتباط المجرد",
    "الإنكار المتجنب للألم",
    "تقدير الذات المفرط",
    "التفاؤل المفرط",
    "رد الفعل على الحرمان",
    "الدليل الاجتماعي",
    "رد فعل التباين",
    "تأثير الضغط",
    "إساءة وزن المتاح",
    "الاستخدام أو الفقد",
    "تأثير المخدرات",
    "تأثير الشيخوخة",
    "تأثير السلطة",
    "الثرثرة",
    "احترام السبب",
    "لولابالوزا",
]


def checklist_run(flags: dict[str, bool]) -> dict[str, object]:
    """Rules 5, 21-40: count how many of the 25 tendencies flag the decision.

    ``flags`` maps tendency names (or short keys) to True when the tendency
    is active in this decision. Returns the count, the share, and the names.
    """
    active = [name for name in TENDENCIES if flags.get(name, False)]
    # also accept short keys that appear as substrings of a tendency name
    for key, value in flags.items():
        if value and key not in TENDENCIES:
            for name in TENDENCIES:
                if key in name and name not in active:
                    active.append(name)
    return {
        "الأعلام الحمراء": len(active),
        "من 25": len(TENDENCIES),
        "النسبة": len(active) / len(TENDENCIES),
        "الميول النشطة": active,
    }


# ---------------------------------------------------------------- self-test

def self_test() -> list[str]:
    """20 checks; returns the list of failures (empty = all passed)."""
    failures = []

    def check(name: str, cond: bool) -> None:
        if not cond:
            failures.append(name)

    # compound (Rule 7): $1 at 13.4% for 30 years ≈ $43.50 (book's table)
    check("compound 13.4% x 30y", abs(compound(1.0, 0.134, 30) - 43.5) < 1.0)
    check("compound 10% x 30y", abs(compound(1.0, 0.10, 30) - 17.45) < 0.1)
    check("compound 20% x 30y", abs(compound(1.0, 0.20, 30) - 237.38) < 1.0)
    check("compound zero years", compound(100.0, 0.15, 0) == 100.0)
    check("compound zero rate", compound(100.0, 0.0, 10) == 100.0)
    # invert (Rule 1)
    rules = invert("أطلق متجرًا", ["ديون", "شريك سيئ"])
    check("invert count", len(rules) == 2)
    check("invert wording", all(r.startswith("لن أفعل:") for r in rules))
    check("invert empty", invert("هدف", []) == [])
    # moat (Rules 9-10)
    check("moat strong", abs(moat_score({"أ": 9, "ب": 8, "ج": 8, "د": 9, "هـ": 8}) - 8.4) < 1e-9)
    check("moat empty", moat_score({}) == 0.0)
    check("moat weak", moat_score({"أ": 2, "ب": 3}) < 5.0)
    # risk (Rules 12-13)
    check("risk ruin rejected", risk_decide(0.001, 1000000).startswith("مرفوض"))
    check("risk small accepted", risk_decide(0.01, 100.0).startswith("مقبول"))
    check("risk big expected rejected", risk_decide(0.5, 10000).startswith("مرفوض"))
    # chain (Rule 24): 10 links at 90% ≈ 0.3487
    check("chain 10x90%", abs(chain_success(0.90, 10) - 0.3487) < 0.001)
    check("chain single link", chain_success(0.90, 1) == 0.90)
    # checklist (Rules 5, 21-40)
    check("tendencies count", len(TENDENCIES) == 25)
    res = checklist_run({"الحسد والغيرة": True, "الدليل الاجتماعي": True})
    check("checklist count", res["الأعلام الحمراء"] == 2)
    check("checklist share", abs(res["النسبة"] - 2 / 25) < 1e-9)
    check("checklist empty", checklist_run({})["الأعلام الحمراء"] == 0)
    return failures


# ---------------------------------------------------------------- figures

def fig_compound() -> str:
    years = list(range(0, 31))
    plt.figure(figsize=(8, 5))
    for rate, label, style in [
        (0.10, "عائد 10% سنويًا", "-"),
        (0.134, "عائد 13.4% سنويًا بعد الضرائب", "-"),
        (0.20, "عائد 20% سنويًا", "-"),
    ]:
        plt.plot(years, [compound(1.0, rate, y) for y in years], style, label=ar(label), linewidth=2)
    plt.xlabel(ar("السنوات"))
    plt.ylabel(ar("قيمة دولار واحد"))
    plt.title(ar("الفائدة المركبة: دولار واحد خلال 30 سنة"))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    path = os.path.join(HERE, "munger_fig1_compound.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return path


def fig_chain() -> str:
    links = list(range(1, 11))
    plt.figure(figsize=(8, 5))
    plt.plot(links, [chain_success(0.90, n) for n in links], "o-", label=ar("سلسلة: كل حلقة 90%"), linewidth=2)
    plt.axhline(0.90, color="gray", linestyle="--", label=ar("قرار أحادي الحلقة: 90%"))
    plt.xlabel(ar("عدد الحلقات"))
    plt.ylabel(ar("احتمال النجاح الكلي"))
    plt.title(ar("سلسلة القرار: عشر حلقات بنسبة 90% تعطي 35% فقط"))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    path = os.path.join(HERE, "munger_fig2_chain.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return path


def fig_loss() -> str:
    # Deprivation-Superreaction (Rule 33): a $10 loss hurts more than a
    # $10 gain pleases; a near-miss loss is felt almost like a real loss.
    amounts = ["10", "50", "100", "500"]
    gain = [10, 50, 100, 500]
    loss = [-18, -90, -180, -900]  # losses felt ~1.8x gains
    near_miss = [-15, -75, -150, -750]  # almost-lost felt nearly like lost
    x = range(len(amounts))
    plt.figure(figsize=(8, 5))
    plt.bar([i - 0.25 for i in x], gain, 0.25, label=ar("فرح الكسب"))
    plt.bar([i for i in x], loss, 0.25, label=ar("ألم الخسارة"))
    plt.bar([i + 0.25 for i in x], near_miss, 0.25, label=ar("ألم الكاد-مفقود"))
    plt.xticks(list(x), [ar(f"${a}") for a in amounts])
    plt.axhline(0, color="black", linewidth=0.8)
    plt.ylabel(ar("الشعور (وحدات)"))
    plt.title(ar("الحرمان: ألم الخسارة أكبر من فرح الكسب المكافئ"))
    plt.legend()
    plt.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    path = os.path.join(HERE, "munger_fig3_loss.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return path


def fig_lollapalooza() -> str:
    # Lollapalooza (Rule 3 / Tendency 25): outcome severity grows faster
    # than linearly with the number of tendencies acting together.
    n = list(range(0, 8))
    severity = [0, 1, 3, 6, 11, 18, 27, 40]
    plt.figure(figsize=(8, 5))
    plt.plot(n, severity, "o-", linewidth=2)
    plt.axvline(6, color="gray", linestyle="--")
    plt.text(6.1, 30, ar("تجربة ميلغرام: نحو 6 ميول"), fontsize=9)
    plt.xlabel(ar("عدد الميول المجتمعة في الاتجاه نفسه"))
    plt.ylabel(ar("شدة النتيجة"))
    plt.title(ar("لولابالوزا: اجتماع الميول يصنع نتيجة أكبر من مجموعها"))
    plt.grid(alpha=0.3)
    plt.tight_layout()
    path = os.path.join(HERE, "munger_fig4_lollapalooza.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return path


def fig_checklist() -> str:
    # Checklist (Rule 5): errors caught as more of the 25 tendencies are
    # examined before deciding.
    examined = list(range(0, 26, 5))
    caught = [0, 2, 5, 8, 11, 13]
    plt.figure(figsize=(8, 5))
    plt.plot(examined, caught, "o-", linewidth=2)
    plt.xlabel(ar("عدد الميول المفحوصة من 25"))
    plt.ylabel(ar("عدد الأخطاء المكتشفة قبل القرار"))
    plt.title(ar("قائمة التحقق: كلما فحصت ميولًا أكثر اكتشفت أخطاء أكثر"))
    plt.grid(alpha=0.3)
    plt.tight_layout()
    path = os.path.join(HERE, "munger_fig5_checklist.png")
    plt.savefig(path, dpi=120)
    plt.close()
    return path


# ---------------------------------------------------------------- main

def main() -> int:
    failures = self_test()
    print(f"self-test: {20 - len(failures)}/20 checks passed")
    if failures:
        for name in failures:
            print(f"  FAIL: {name}")
        return 1

    print("— مثال عملي: تقييم فرصة استثمارية بمنهج مونغر —")
    print(f"دولار واحد بعائد 13.4% بعد الضرائب خلال 30 سنة = ${compound(1.0, 0.134, 30):.2f}")
    print(f"دولار واحد بعائد 10% خلال 30 سنة = ${compound(1.0, 0.10, 30):.2f}")
    print(f"دولار واحد بعائد 20% خلال 30 سنة = ${compound(1.0, 0.20, 30):.2f}")
    print("قواعد التجنب بالقلب:", invert("أطلق متجرًا إلكترونيًا",
          ["ديون قبل أول مبيعة", "شريك لا أثق به", "منتج لا أفهمه"]))
    print(f"تقييم الخندق: {moat_score({'تكلفة منخفضة': 9, 'علامة': 8, 'أساسية': 8, 'قوة تسعير': 9, 'صعوبة التقليد': 8}):.1f}/10 — خندق قوي")
    print("قرار مخاطرة (احتمال 1% لخسارة مليون):", risk_decide(0.01, 1000000))
    print(f"سلسلة من 10 حلقات بنسبة 90%: نجاح كلي {chain_success(0.90, 10):.1%}")
    res = checklist_run({"الحسد والغيرة": True, "الدليل الاجتماعي": True,
                         "التفاؤل المفرط": True, "تأثير السلطة": True})
    print(f"قائمة تحقق الميول: {res['الأعلام الحمراء']} أعلام حمراء من 25 "
          f"({res['النسبة']:.0%}) — {res['الميول النشطة']}")

    paths = [fig_compound(), fig_chain(), fig_loss(), fig_lollapalooza(), fig_checklist()]
    for path in paths:
        print(f"wrote {os.path.basename(path)} ({os.path.getsize(path)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
