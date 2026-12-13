#!/usr/bin/env python3
"""Good to Great -- chapter-by-chapter summary (Jim Collins) -- executable demo.

Companion to the lesson teach/thinking/good-to-great-collins.md.
Own code, written for this lesson. No code copied from any source.

Implements the summary's framework as executable procedures:
  1. level5()        -- the five leadership levels; Level 5 = humility +
                       professional will (Rules 1-6).
  2. first_who()     -- rigorous people decisions: re-hire test and the
                       relief test (Rules 7-12).
  3. hedgehog()      -- the three-circle intersection test: best in the
                       world at, economic engine, deeply passionate
                       (Rules 19-25).
  4. flywheel()      -- consistent pushes accumulate into breakthrough;
                       changing direction resets momentum -- the doom loop
                       (Rules 32-37).
  5. tech_test()     -- technology as accelerator, not creator: pioneer
                       only if it fits the hedgehog concept (Rules 28-31).

Numbers used are the summary's own: 11 good-to-great companies, 15 + 15
years, returns at least 3x the market, 6,000 articles, 2,000 pages of
interview transcripts, about 10 person-years of effort, 10 of 11 CEOs from
inside, 6 of 11 with zero layoffs in the ten years before breakthrough
until 1998, 80% of 84 interviewed executives not naming technology among
the top five factors. Curves labelled ILLUSTRATIVE are teaching
reconstructions from the summary's qualitative descriptions, not numbers
printed in the summary.

Run:  python3 good_to_great_collins.py
Writes 5 PNG figures next to this file and prints the computed results.
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import arabic_reshaper  # noqa: E402
from bidi.algorithm import get_display  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# Arabic shaping for figures: matplotlib's default font cannot shape Arabic
# (disconnected letters, scrambled word order), so reshape + bidi-reorder
# every Arabic string drawn in a figure, and use a font with Arabic glyphs.
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text: str) -> str:
    """Return `text` reshaped and bidi-ordered for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


# --- Study numbers (from the summary) --------------------------------------
N_COMPANIES = 11
YEARS_BELOW_MARKET = 15
YEARS_ABOVE_MARKET = 15
RETURN_MULTIPLE = 3  # at least three times the market
N_ARTICLES = 6000
N_TRANSCRIPT_PAGES = 2000
PERSON_YEARS = 10
INSIDER_CEOs = 10  # of 11
ZERO_LAYOFF_COMPANIES = 6  # of 11, ten years before breakthrough to 1998
N_INTERVIEWS = 84
TECH_NOT_TOP5_PCT = 80  # % of interviewed executives


# ------------------------------------------------------------------ Level 5
LEVELS = [
    "فرد قادر",
    "عضو فريق مساهم",
    "مدير كفء",
    "قائد فعال",
    "قائد مستوى خامس",
]


def level5(humility: float, will: float) -> dict:
    """Level 5 = personal humility + professional will.

    Both inputs are 0..1 scores. Returns the level reached and whether
    the leader qualifies as Level 5 (both halves present).
    """
    humility = max(0.0, min(1.0, humility))
    will = max(0.0, min(1.0, will))
    score = (humility + will) / 2.0
    if humility >= 0.7 and will >= 0.7:
        level = 5
    elif score >= 0.75:
        level = 4
    elif score >= 0.55:
        level = 3
    elif score >= 0.35:
        level = 2
    else:
        level = 1
    return {
        "humility": humility,
        "will": will,
        "score": round(score, 2),
        "level": level,
        "is_level5": level == 5,
        "window_or_mirror": "نافذة للفضل ومرآة للخطأ"
        if level == 5
        else "يبحث عن الفضل لنفسه",
    }


def window_mirror(success: bool, level5_leader: bool) -> str:
    """Window and mirror: credit outward on success, blame inward on failure."""
    if level5_leader:
        return "الفضل للخارج" if success else "المسؤولية على النفس"
    return "الفضل للنفس" if success else "اللوم على الخارج"


# ------------------------------------------------------- First who, then what
def first_who(would_rehire: bool, relieved_if_left: bool) -> str:
    """The two bus tests: would you hire this person again? Would you be
    secretly relieved if they left for a new opportunity?"""
    if would_rehire and not relieved_if_left:
        return "يبقى في الحافلة"
    if not would_rehire and relieved_if_left:
        return "ينزل من الحافلة"
    return "انقله إلى مقعد آخر وجرّب"


def rigorous_hire(doubt: bool) -> str:
    """When in doubt, do not hire -- keep looking."""
    return "لا توظّف، واستمر في البحث" if doubt else "وظّف بعد التحقق"


# ------------------------------------------------------------------ Hedgehog
def hedgehog(best_at: bool, economic: bool, passionate: bool) -> dict:
    """The three circles must ALL intersect. One missing circle means the
    concept is not a hedgehog concept yet."""
    circles = {"best_at": best_at, "economic": economic, "passionate": passionate}
    n = sum(circles.values())
    return {
        "circles": circles,
        "intersecting": n,
        "is_hedgehog": n == 3,
        "verdict": (
            "مفهوم القنفذ مكتمل"
            if n == 3
            else "ينقصه %d من الدوائر الثلاث" % (3 - n)
        ),
    }


def council_decision(members: int) -> bool:
    """The council: 5 to 12 people who argue in search of understanding."""
    return 5 <= members <= 12


# ------------------------------------------------------------------ Flywheel
def flywheel(pushes: int, consistent: bool = True) -> list[float]:
    """Each consistent push adds momentum; the wheel turns faster and
    faster until breakthrough. Inconsistent pushes reset the wheel.

    Returns the speed after each push (illustrative units).
    """
    speed = 0.0
    speeds = []
    for _ in range(pushes):
        if consistent:
            speed += 1.0 + 0.08 * speed  # compounding: each push builds on the last
        else:
            speed = max(0.0, speed - 2.0)  # doom loop: new direction stalls it
        speeds.append(round(speed, 2))
    return speeds


def doom_loop(changes: int) -> list[float]:
    """Repeated direction changes: momentum never accumulates."""
    return flywheel(changes, consistent=False)


# ------------------------------------------------------------- Technology test
def tech_test(fits_hedgehog: bool) -> str:
    """Does the technology fit the hedgehog concept? If yes, pioneer in
    applying it; if no, ignore it entirely."""
    return "كن رائدًا في تطبيقه" if fits_hedgehog else "تجاهله تمامًا"


def stockdale(face_facts: bool, keep_faith: bool) -> str:
    """The Stockdale Paradox: face the brutal facts AND never lose faith
    you will prevail in the end."""
    if face_facts and keep_faith:
        return "مفارقة ستوكديل: واجه الحقيقة وتمسّك بالإيمان"
    if face_facts:
        return "حقائق بلا إيمان: إحباط دائم"
    if keep_faith:
        return "إيمان بلا حقائق: أمل كاذب"
    return "لا حقائق ولا إيمان: حلقة هلاك"


# ------------------------------------------------------------------- Figures
def fig1_levels():
    """The five leadership levels as a rising staircase."""
    scores = [1, 2, 3, 4, 5]
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    bars = ax.bar(range(5), scores, color=["#7fb3d5", "#5499c7", "#2e86c1", "#2471a3", "#7d3c98"])
    for b, lvl in zip(bars, LEVELS):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.15,
                ar(lvl), ha="center", va="bottom", fontsize=11)
    ax.set_xticks(range(5))
    ax.set_xticklabels([ar("المستوى %d" % (i + 1)) for i in range(5)], fontsize=10)
    ax.set_ylabel(ar("عمق القيادة"), fontsize=11)
    ax.set_ylim(0, 6.2)
    ax.set_title(ar("مستويات القيادة الخمسة — القمة تواضع وعزم"), fontsize=13)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "good_to_great_collins_fig1.png"), dpi=150)
    plt.close(fig)


def fig2_hedgehog():
    """The hedgehog concept: intersection of three circles."""
    fig, ax = plt.subplots(figsize=(8.0, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    circles = [
        (4.2, 4.0, "#2e86c1", "الأفضل في العالم"),
        (5.8, 4.0, "#27ae60", "محرك الاقتصاد"),
        (5.0, 2.6, "#e67e22", "الشغف العميق"),
    ]
    for x, y, color, _ in circles:
        ax.add_patch(plt.Circle((x, y), 2.1, color=color, alpha=0.35,
                                edgecolor=color, linewidth=2))
    ax.text(4.2, 5.6, ar("الأفضل في العالم"), ha="center", fontsize=11)
    ax.text(5.8, 5.6, ar("محرك الاقتصاد"), ha="center", fontsize=11)
    ax.text(5.0, 0.9, ar("الشغف العميق"), ha="center", fontsize=11)
    ax.text(5.0, 3.9, ar("مفهوم القنفذ"), ha="center", fontsize=12, fontweight="bold")
    ax.text(5.0, 3.4, ar("تقاطع الدوائر الثلاث"), ha="center", fontsize=10)
    ax.set_title(ar("مفهوم القنفذ — البساطة داخل الدوائر الثلاث"), fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "good_to_great_collins_fig2.png"), dpi=150)
    plt.close(fig)


def fig3_flywheel():
    """Flywheel (consistent pushes compound) vs doom loop (direction
    changes stall the wheel). Illustrative curves."""
    pushes = np.arange(0, 21)
    fly = np.array([0.0] + flywheel(20, consistent=True))
    doom = np.array([0.0] + doom_loop(20))
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    ax.plot(pushes, fly, "o-", color="#27ae60", linewidth=2, label=ar("دولاب الموازنة: دفعات متسقة"))
    ax.plot(pushes, doom, "x--", color="#c0392b", linewidth=2, label=ar("حلقة الهلاك: تغيير الاتجاه"))
    ax.set_xlabel(ar("عدد الدفعات"), fontsize=11)
    ax.set_ylabel(ar("الزخم (وحدات توضيحية)"), fontsize=11)
    ax.set_title(ar("الدولاب مقابل حلقة الهلاك — التراكم لا الحدث الواحد"), fontsize=13)
    ax.legend(fontsize=10, loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "good_to_great_collins_fig3.png"), dpi=150)
    plt.close(fig)


def fig4_study():
    """The study's own numbers: 11 companies, 15+15 years, 3x market,
    6,000 articles, 2,000 transcript pages, 10 of 11 insider CEOs."""
    labels = [
        "شركات عظيمة",
        "سنوات دون السوق",
        "سنوات فوق السوق",
        "أضعاف السوق",
        "قادة من الداخل",
        "بلا تسريحات",
    ]
    values = [11, 15, 15, 3, 10, 6]
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    bars = ax.barh(range(len(labels)), values, color="#2471a3")
    for b, v in zip(bars, values):
        ax.text(v + 0.3, b.get_y() + b.get_height() / 2, str(v),
                va="center", fontsize=11)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels([ar(l) for l in labels], fontsize=11)
    ax.set_xlabel(ar("العدد (من الملخص)"), fontsize=11)
    ax.set_xlim(0, 18)
    ax.set_title(ar("أرقام الدراسة — إحدى عشرة شركة من الجيد إلى العظيم"), fontsize=13)
    ax.grid(True, axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "good_to_great_collins_fig4.png"), dpi=150)
    plt.close(fig)


def fig5_tech():
    """Technology: 80% of 84 interviewed executives did not name it among
    the top five factors -- accelerator, not creator."""
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    cats = ["لم يذكروا التكنولوجيا\nضمن العوامل الخمسة الأولى",
            "ذكروها ضمن\nالعوامل الخمسة الأولى"]
    vals = [80, 20]
    bars = ax.bar(range(2), vals, color=["#27ae60", "#c0392b"], width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, "%d%%" % v,
                ha="center", fontsize=13, fontweight="bold")
    ax.set_xticks(range(2))
    ax.set_xticklabels([ar(c) for c in cats], fontsize=11)
    ax.set_ylabel(ar("نسبة المدراء التنفيذيين (٪)"), fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_title(ar("التكنولوجيا مسرِّع لا صانع — 84 مقابلة"), fontsize=13)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "good_to_great_collins_fig5.png"), dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------- Main
def main() -> int:
    checks = []

    def check(name: str, cond: bool):
        checks.append((name, cond))
        print(("PASS " if cond else "FAIL ") + name)

    # Worked example 1: a Level 5 leader (Darwin Smith pattern).
    l5 = level5(0.9, 0.95)
    print("Level 5 example:", l5)
    check("level5(0.9, 0.95) reaches level 5", l5["level"] == 5 and l5["is_level5"])
    check("window/mirror on success credits outward",
          window_mirror(True, True) == "الفضل للخارج")
    check("window/mirror on failure takes blame inward",
          window_mirror(False, True) == "المسؤولية على النفس")
    check("celebrity leader is not Level 5",
          level5(0.2, 0.9)["level"] < 5)

    # Worked example 2: first who, then what.
    print("Bus tests:", first_who(True, False), "|", first_who(False, True),
          "|", first_who(False, False))
    check("right person stays on the bus",
          first_who(True, False) == "يبقى في الحافلة")
    check("wrong person gets off the bus",
          first_who(False, True) == "ينزل من الحافلة")
    check("doubt means do not hire",
          rigorous_hire(True) == "لا توظّف، واستمر في البحث")

    # Worked example 3: hedgehog -- Walgreens pattern (all three circles).
    hg = hedgehog(True, True, True)
    print("Hedgehog (Walgreens pattern):", hg)
    check("three circles intersect", hg["is_hedgehog"])
    check("two circles are not enough",
          not hedgehog(True, True, False)["is_hedgehog"])
    check("council of 5..12 is valid",
          council_decision(8) and not council_decision(3))

    # Worked example 4: flywheel vs doom loop after 20 pushes.
    fly = flywheel(20, consistent=True)
    doom = doom_loop(20)
    print("Flywheel after 20 pushes:", fly[-1], "| Doom loop:", doom[-1])
    check("consistent pushes build momentum", fly[-1] > 20)
    check("doom loop stalls at zero", doom[-1] == 0.0)
    check("flywheel is monotone increasing",
          all(b > a for a, b in zip(fly, fly[1:])))

    # Worked example 5: technology test + Stockdale paradox.
    print("Tech test:", tech_test(True), "|", tech_test(False))
    check("fitting tech is pioneered",
          tech_test(True) == "كن رائدًا في تطبيقه")
    check("non-fitting tech is ignored",
          tech_test(False) == "تجاهله تمامًا")
    check("Stockdale needs facts and faith",
          "ستوكديل" in stockdale(True, True))
    check("facts without faith demoralise",
          stockdale(True, False) == "حقائق بلا إيمان: إحباط دائم")

    # Study numbers sanity.
    check("11 good-to-great companies", N_COMPANIES == 11)
    check("insider CEOs 10 of 11", INSIDER_CEOs == 10)
    check("returns at least 3x market", RETURN_MULTIPLE == 3)
    check("6,000 articles", N_ARTICLES == 6000)
    check("80% of 84 interviews", TECH_NOT_TOP5_PCT == 80 and N_INTERVIEWS == 84)

    fig1_levels()
    fig2_hedgehog()
    fig3_flywheel()
    fig4_study()
    fig5_tech()
    for i in range(1, 6):
        p = os.path.join(HERE, "good_to_great_collins_fig%d.png" % i)
        size = os.path.getsize(p) if os.path.exists(p) else 0
        print("fig%d: %d bytes" % (i, size))
        check("fig%d exists and non-empty" % i, size > 0)

    failed = [n for n, ok in checks if not ok]
    print("checks: %d passed, %d failed" % (len(checks) - len(failed), len(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
