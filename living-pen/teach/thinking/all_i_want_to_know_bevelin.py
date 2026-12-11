#!/usr/bin/env python3
"""All I Want to Know Is Where I'm Going to Die So I Won't Go There
(Peter Bevelin, 2016) — executable decision engine.

Companion to the lesson teach/thinking/all-i-want-to-know-bevelin.md.
Own code, written for this lesson. No code copied from any source.

Implements the book's method as executable procedures:
  1. invert()        — inversion: turn a goal into fatal mistakes, then
                       into avoid-rules (Rule 1).
  2. chain_success() — mono-linked chains: a chain is no stronger than its
                       weakest link; 10 links at 90% each give only 35%
                       overall success (Rule 10).
  3. compound()      — compound interest: 10% vs 20% over 30 years.
  4. moat_score()    — score a business's economic moat on five factors
                       (Rules 32-34).
  5. filter_ideas()  — the five filters as a funnel: 100 ideas in, only a
                       few survive (Rule 40).
  6. risk_decide()   — probability x consequence: reject anything whose
                       downside wipes you out, however likely the win
                       (Rules 21-23).

Run:  python3 all_i_want_to_know_bevelin.py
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
# NOTE: the family must be a LIST of families (not font.sans-serif): with
# matplotlib 3.6 the sans-serif list does not fall back per glyph, so
# Latin/punctuation (%, =, parens) rendered as tofu boxes; a family list
# falls back to DejaVu Sans for glyphs Noto Sans Arabic lacks.
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text: str) -> str:
    """Return `text` reshaped and bidi-ordered for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


# ------------------------------------------------------------------ inversion
def invert(goal: str, fatal_mistakes: list[str]) -> list[str]:
    """Rule 1: list what guarantees failure, then turn each into an
    avoid-rule. Returns one avoid-rule per fatal mistake."""
    rules = []
    for mistake in fatal_mistakes:
        rules.append(f"لن أفعل: {mistake} — في سبيل «{goal}»")
    return rules


# ------------------------------------------------------------- chain success
def chain_success(link_probability: float, n_links: int) -> float:
    """Probability that a chain of n independent links all succeed."""
    if not 0.0 <= link_probability <= 1.0:
        raise ValueError("link probability must be in [0, 1]")
    if n_links < 1:
        raise ValueError("a chain needs at least one link")
    return link_probability ** n_links


def chain_links_needed(link_probability: float, target: float) -> int:
    """How many links can a chain have and still reach `target` success?"""
    if link_probability >= 1.0:
        return 10 ** 9  # a perfect link never breaks the chain
    return max(1, int(math.log(target) / math.log(link_probability)))


# ----------------------------------------------------------- compound growth
def compound(principal: float, rate: float, years: int) -> float:
    """Value of `principal` after `years` at annual `rate`."""
    return principal * (1.0 + rate) ** years


# ---------------------------------------------------------------- moat score
MOAT_FACTORS = ["تكلفة منخفضة", "علامة", "أساسية", "قوة تسعير",
                "صعوبة التقليد"]


def moat_score(factors: dict[str, float]) -> float:
    """Score a business's moat 0..10 from five factors, each 0..10.

    The weakest factor caps the score: a moat is no stronger than its
    weakest wall, so the score is the mean pulled down by the minimum.
    """
    values = [float(factors.get(f, 0.0)) for f in MOAT_FACTORS]
    if any(v < 0.0 or v > 10.0 for v in values):
        raise ValueError("each factor must be in [0, 10]")
    mean = sum(values) / len(values)
    weakest = min(values)
    return round((mean + weakest) / 2.0, 2)


def moat_verdict(score: float) -> str:
    if score >= 8.0:
        return "خندق قوي — يستحق الدراسة"
    if score >= 6.0:
        return "خندق متوسط — تابع هل يتسع أم يضيق"
    if score >= 4.0:
        return "خندق ضعيف — لا تعتمد عليه"
    return "لا خندق — عمل سلعي، تجنبه"


# ------------------------------------------------------------------- filters
FILTERS = [
    ("فلتر الهراء", 0.60),
    ("المهم والمعروف", 0.50),
    ("دائرة الكفاءة", 0.40),
    ("الصعب جدًا", 0.50),
    ("تكلفة الفرصة", 0.40),
]


def filter_ideas(n_ideas: int) -> dict[str, int]:
    """Run `n_ideas` through the five filters; each keeps a fraction."""
    result = {"الأفكار الواردة": n_ideas}
    remaining = float(n_ideas)
    for name, keep in FILTERS:
        remaining = remaining * keep
        result[f"بعد {name}"] = int(round(remaining))
    result["الناجية"] = int(round(remaining))
    return result


# ------------------------------------------------------------- risk decision
def risk_decide(win_probability: float, win_gain: float,
                loss_probability: float, loss_size: float,
                capital: float) -> dict:
    """Rule 22: probability x consequence.

    Reject whenever the loss alone wipes out the capital, no matter how
    likely the win is. Otherwise accept only if expected value is
    positive AND the worst loss is survivable (< 20% of capital).
    """
    expected = win_probability * win_gain - loss_probability * loss_size
    wipes_out = loss_size >= capital
    survivable = loss_size <= 0.20 * capital
    if wipes_out:
        decision = "ارفض — الخسارة تمحو كل شيء"
    elif expected > 0 and survivable:
        decision = "اقبل — عائد متوقع موجب وخسارة محتملة"
    else:
        decision = "ارفض — العائد لا يعوّض الخطر"
    return {
        "القيمة المتوقعة": round(expected, 2),
        "تمحو رأس المال": wipes_out,
        "القرار": decision,
    }


# ------------------------------------------------------------------- figures
def _save(fig, name: str) -> str:
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_chain() -> str:
    """Fig 1: chain success collapses as links are added (90% each)."""
    links = list(range(1, 16))
    probs = [chain_success(0.90, n) for n in links]
    mono = [0.90] * len(links)
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(links, [p * 100 for p in probs], marker="o", linewidth=2,
            label=ar("سلسلة متعددة الحلقات (90% لكل حلقة)"))
    ax.plot(links, [p * 100 for p in mono], linestyle="--",
            label=ar("سلسلة أحادية الحلقة (90%)"))
    ax.axhline(50, color="gray", linewidth=0.8, linestyle=":")
    ax.annotate(ar("10 حلقات = 35% فقط"), xy=(10, 34.9), xytext=(11, 55),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel(ar("عدد الحلقات في السلسلة"))
    ax.set_ylabel(ar("احتمال النجاح الكلي %"))
    ax.set_title(ar("السلسلة لا أقوى من أضعف حلقاتها"))
    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(alpha=0.3)
    return _save(fig, "bevelin_fig1_chain.png")


def fig_compound() -> str:
    """Fig 2: 10% vs 20% compounding over 30 years."""
    years = list(range(0, 31))
    slow = [compound(1.0, 0.10, y) for y in years]
    fast = [compound(1.0, 0.20, y) for y in years]
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(years, slow, marker="o", markevery=5, linewidth=2,
            label=ar("10% سنويًا"))
    ax.plot(years, fast, marker="s", markevery=5, linewidth=2,
            label=ar("20% سنويًا"))
    ax.annotate(ar(f"30 سنة: {fast[-1]:.0f} مقابل {slow[-1]:.0f}"),
                xy=(30, fast[-1]), xytext=(12, 150),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel(ar("السنوات"))
    ax.set_ylabel(ar("قيمة الوحدة الواحدة"))
    ax.set_title(ar("الفائدة المركبة: الفرق الصغير يتضخم مع الزمن"))
    ax.legend()
    ax.grid(alpha=0.3)
    return _save(fig, "bevelin_fig2_compound.png")


def fig_moat() -> str:
    """Fig 3: moat factors for a sample business, with acceptance line."""
    sample = {"تكلفة منخفضة": 9, "علامة": 8, "أساسية": 8,
              "قوة تسعير": 9, "صعوبة التقليد": 8}
    labels = MOAT_FACTORS
    values = [sample[f] for f in labels]
    score = moat_score(sample)
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    bars = ax.bar([ar(f) for f in labels], values, color="#2e7d32")
    ax.axhline(8.0, color="red", linestyle="--", linewidth=1.2,
               label=ar("حد الخندق القوي (8)"))
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.3, str(v),
                ha="center")
    ax.set_ylim(0, 11)
    ax.set_ylabel(ar("التقييم من 10"))
    ax.set_title(ar(f"تقييم الخندق — النتيجة {score}/10: "
                    f"{moat_verdict(score)}"))
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    return _save(fig, "bevelin_fig3_moat.png")


def fig_filters() -> str:
    """Fig 4: the funnel — 100 ideas through five filters."""
    funnel = filter_ideas(100)
    labels = list(funnel.keys())
    values = list(funnel.values())
    fig, ax = plt.subplots(figsize=(8.0, 4.5))
    bars = ax.barh([ar(l) for l in labels[::-1]], values[::-1],
                   color="#1565c0")
    for bar, v in zip(bars, values[::-1]):
        ax.text(v + 2, bar.get_y() + bar.get_height() / 2, str(v),
                va="center")
    ax.set_xlim(0, 115)
    ax.set_xlabel(ar("الأفكار الباقية"))
    ax.set_title(ar("قمع الفلاتر: من 100 فكرة إلى الناجيات"))
    ax.grid(axis="x", alpha=0.3)
    return _save(fig, "bevelin_fig4_filters.png")


def fig_risk() -> str:
    """Fig 5: probability vs consequence — the reject zone."""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.axhspan(0.8, 1.0, xmin=0.0, xmax=1.0, color="red", alpha=0.25)
    ax.text(0.5, 0.9, ar("منطقة الرفض: خسارة تمحو رأس المال\nمهما كان الاحتمال"),
            ha="center", va="center", fontsize=10)
    ax.axhspan(0.0, 0.2, xmin=0.0, xmax=1.0, color="green", alpha=0.15)
    # accept-zone label sits left (x=0.22) so the green marker at x=0.60
    # no longer plots on top of its text
    ax.text(0.22, 0.1, ar("منطقة القبول: خسارة محتملة وعائد موجب"),
            ha="center", va="center", fontsize=10)
    # two example bets
    ax.plot([0.83], [0.95], marker="X", markersize=12, color="red")
    # roulette label moved below the red band (y=0.68, arrow to the marker)
    # so it no longer merges with the red reject-zone heading at y=0.9
    ax.annotate(ar("روليت روسي: 83% فوز\nلكن الخسارة = الحياة"),
                xy=(0.83, 0.95), xytext=(0.83, 0.68),
                ha="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="red"))
    ax.plot([0.60], [0.10], marker="o", markersize=10, color="green")
    ax.text(0.60, 0.22, ar("رهان صغير: 60% فوز\nوالخسارة 10% من رأس المال"),
            ha="center", fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel(ar("احتمال الفوز"))
    ax.set_ylabel(ar("حجم الخسارة كنسبة من رأس المال"))
    ax.set_title(ar("الخطر = الاحتمال × العاقبة"))
    ax.grid(alpha=0.3)
    return _save(fig, "bevelin_fig5_risk.png")


# ------------------------------------------------------------------ self-test
def self_test() -> tuple[int, int]:
    checks = []

    # inversion returns one avoid-rule per mistake
    rules = invert("هدف", ["خطأ أ", "خطأ ب"])
    checks.append(len(rules) == 2)

    # chain: 0.9 ** 10 == 0.3487 (the book's example)
    checks.append(abs(chain_success(0.90, 10) - 0.3486784401) < 1e-9)
    checks.append(chain_success(1.0, 5) == 1.0)
    checks.append(chain_links_needed(0.90, 0.50) == 6)

    # compound: 10% for 20y ~ 6.7x; 20% for 30y ~ 237x
    checks.append(abs(compound(1.0, 0.10, 20) - 6.7275) < 0.01)
    checks.append(compound(1.0, 0.20, 30) > 200)
    checks.append(compound(100, 0.0, 10) == 100)

    # moat: strong sample scores >= 8; weak factor pulls it down
    strong = {"تكلفة منخفضة": 9, "علامة": 8, "أساسية": 8,
              "قوة تسعير": 9, "صعوبة التقليد": 8}
    checks.append(moat_score(strong) >= 8.0)
    weak = dict(strong, **{"قوة تسعير": 1})
    checks.append(moat_score(weak) < moat_score(strong))
    checks.append(moat_verdict(8.5).startswith("خندق قوي"))
    try:
        moat_score({"تكلفة منخفضة": 11})
        checks.append(False)
    except ValueError:
        checks.append(True)

    # filters: 100 ideas shrink to a handful
    funnel = filter_ideas(100)
    checks.append(funnel["الأفكار الواردة"] == 100)
    checks.append(1 <= funnel["الناجية"] <= 5)

    # risk: wiping out capital is always rejected
    r1 = risk_decide(0.83, 1_000_000, 0.17, 1_000_000, 1_000_000)
    checks.append(r1["تمحو رأس المال"] is True)
    checks.append("ارفض" in r1["القرار"])
    r2 = risk_decide(0.60, 100, 0.40, 10, 100)
    checks.append(r2["القرار"].startswith("اقبل"))

    # figures exist and are non-empty
    figures = [fig_chain(), fig_compound(), fig_moat(), fig_filters(),
               fig_risk()]
    checks.append(len(figures) == 5)
    checks.append(all(os.path.getsize(p) > 5000 for p in figures))

    passed = sum(1 for c in checks if c)
    return passed, len(checks)


def worked_example() -> None:
    print("=== مثال عملي: هل أشتري متجرًا صغيرًا؟ ===")
    avoid = invert("أشتري متجرًا صغيرًا",
                   ["أقترض ثمنه كاملًا",
                    "أشتري بلا فهم لزبائنه",
                    "أهمل فحص خندقه التنافسي"])
    for rule in avoid:
        print(" -", rule)
    print("سلسلة من 10 شروط (90% لكل شرط):",
          f"{chain_success(0.90, 10):.1%} نجاح كلي")
    print("قيمة 1000 بعد 30 سنة: 10% ->",
          f"{compound(1000, 0.10, 30):,.0f} ؛ 20% ->",
          f"{compound(1000, 0.20, 30):,.0f}")
    sample = {"تكلفة منخفضة": 9, "علامة": 8, "أساسية": 8,
              "قوة تسعير": 9, "صعوبة التقليد": 8}
    score = moat_score(sample)
    print(f"خندق المتجر: {score}/10 — {moat_verdict(score)}")
    print("قمع الفلاتر من 100 فكرة:", filter_ideas(100))
    print("رهان خاسر مهما كان احتماله:",
          risk_decide(0.83, 1_000_000, 0.17, 1_000_000, 1_000_000))


def main() -> int:
    passed, total = self_test()
    print(f"self-test: {passed}/{total} checks passed")
    if passed != total:
        return 1
    worked_example()
    print("figures written next to this file:")
    for name in ("bevelin_fig1_chain.png", "bevelin_fig2_compound.png",
                 "bevelin_fig3_moat.png", "bevelin_fig4_filters.png",
                 "bevelin_fig5_risk.png"):
        path = os.path.join(HERE, name)
        print(f" - {name}: {os.path.getsize(path)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
