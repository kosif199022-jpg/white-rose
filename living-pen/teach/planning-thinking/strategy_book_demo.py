#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
strategy_book_demo.py — The Strategy Book (Max McKeown) — executable demo.

Implements the book's core procedures as runnable code, in our own words:
  1. Quick-start strategy canvas (the Big 5 questions + driving/restraining forces)
  2. SWOT prioritisation (impact x probability)
  3. Porter's 5 forces scoring
  4. Generic-strategy positioning map (cost vs differentiation)
  5. Ansoff growth grid recommendation
  6. BCG growth-share matrix classification
  7. Kim & Mauborgne four actions (Eliminate-Reduce-Raise-Create)
  8. Scenario planning 2x2 + Monte Carlo outcome simulation
  9. Decision tree / Burgelman & Grove bet model (expected value)
 10. Kotter's eight phases checklist
 11. Kaplan & Norton balanced scorecard (4 perspectives)
 12. Lewin force-field net score
 13. Greiner growth-and-crisis stage
 14. Virtuous-cycle growth simulation (cumulative advantage)

Example company (illustrative, invented for the demo):
  "Nile Roast" — a small Egyptian specialty-coffee roastery chain.
All numbers are illustrative teaching values, not real company data.
Exit code 0 means every check passed.
"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

CHECKS = []  # (name, ok, detail)


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


# ---------------------------------------------------------------- 1. Canvas
def quick_start_canvas():
    """The Big 5 questions + what pushes us / what stops us (p.178-181)."""
    canvas = {
        "where_are_we": "3 shops in Cairo; #2 in specialty coffee locally; "
                         "roasting capacity 60% used",
        "where_do_we_want_to_go": "Regional leader: 12 shops + online "
                                  "subscriptions across Egypt in 3 years",
        "what_must_change": "Roastery capacity, supply chain, brand, "
                            "staff training, delivery",
        "how_must_change_be_made": "Hire head roaster; partner with farms; "
                                   "franchise-lite model; train baristas",
        "how_to_measure": "Shops, subscription count, margin, NPS, "
                          "repeat-purchase rate",
        "driving_forces": ["coffee culture growing", "delivery apps",
                           "tourism returning", "bean prices stable"],
        "restraining_forces": ["rent inflation", "skilled baristas scarce",
                               "competitor chains expanding", "power cuts"],
    }
    assert all(canvas[k] for k in
               ("where_are_we", "where_do_we_want_to_go", "what_must_change",
                "how_must_change_be_made", "how_to_measure"))
    assert len(canvas["driving_forces"]) >= 3
    assert len(canvas["restraining_forces"]) >= 3
    return canvas


# ---------------------------------------------------------------- 2. SWOT
def swot_prioritise(items):
    """Rank SWOT items by impact (1-5) x probability (1-5)."""
    scored = sorted(
        ((it["name"], it["impact"] * it["prob"], it["box"]) for it in items),
        key=lambda t: -t[1])
    return scored


SWOT_ITEMS = [
    {"name": "Direct-trade farm relationships", "box": "S", "impact": 5, "prob": 5},
    {"name": "Strong local brand / loyal regulars", "box": "S", "impact": 4, "prob": 5},
    {"name": "Small roasting capacity", "box": "W", "impact": 4, "prob": 5},
    {"name": "No delivery / subscription offer", "box": "W", "impact": 4, "prob": 4},
    {"name": "Growing specialty-coffee demand", "box": "O", "impact": 5, "prob": 4},
    {"name": "Office / hotel B2B contracts", "box": "O", "impact": 4, "prob": 3},
    {"name": "Global chain entering Cairo", "box": "T", "impact": 5, "prob": 3},
    {"name": "Bean-price / currency swings", "box": "T", "impact": 4, "prob": 4},
]


# ---------------------------------------------------------------- 3. 5 forces
def five_forces(scores):
    """scores: dict force -> 1..5 (5 = strongest pressure). Returns verdict."""
    total = sum(scores.values())
    avg = total / len(scores)
    verdict = ("Hostile — defend or differentiate fast" if avg >= 4 else
               "Contested — pick a clear position" if avg >= 3 else
               "Favourable — invest for growth")
    return total, round(avg, 2), verdict


FORCES = {"rivalry": 4, "new_entrants": 3, "substitutes": 4,
          "buyer_power": 3, "supplier_power": 2}


# ------------------------------------------------- 4. Positioning map
def positioning(cost, differentiation):
    """cost, differentiation: 0..10. Classify on Porter's map."""
    if cost >= 7 and differentiation < 4:
        return "Cost leadership"
    if differentiation >= 7 and cost < 4:
        return "Differentiation"
    if cost >= 5 and differentiation >= 5:
        return "Combined: low cost + differentiation (hard to copy)"
    return "Stuck in the middle — choose or combine deliberately"


# ---------------------------------------------------------------- 5. Ansoff
def ansoff(current_market, new_market, current_product, new_product):
    """Return the four quadrants ranked by risk (1 = lowest risk)."""
    grid = {
        "Market penetration (current product, current market)": 1,
        "Product development (new product, current market)": 2,
        "Market development (current product, new market)": 3,
        "Diversification (new product, new market)": 4,
    }
    ranked = sorted(grid.items(), key=lambda kv: kv[1])
    return ranked


# ---------------------------------------------------------------- 6. BCG
def bcg_classify(products):
    """products: name -> (relative_share 0..2, market_growth 0..0.30)."""
    out = {}
    for name, (share, growth) in products.items():
        if share >= 1.0 and growth >= 0.10:
            cls = "Star"
        elif share >= 1.0:
            cls = "Cash cow"
        elif growth >= 0.10:
            cls = "Question mark"
        else:
            cls = "Dog"
        out[name] = cls
    return out


PRODUCTS = {
    "House blend beans": (1.4, 0.06),
    "Cold brew cans": (0.7, 0.22),
    "Single-origin pourover": (1.1, 0.14),
    "Branded mugs": (0.4, 0.02),
}


# ------------------------------------------------------- 7. Four actions
def four_actions():
    """ERRC grid for a blue-ocean value curve (Kim & Mauborgne)."""
    return {
        "Eliminate": ["table service (self-serve bar)", "printed menus"],
        "Reduce": ["seating area by 30%", "SKU count from 40 to 18"],
        "Raise": ["bean traceability info", "barista craft visibility",
                  "brew speed"],
        "Create": ["coffee-subscription home kits", "roast-your-own evenings"],
    }


# ------------------------------------------------------- 8. Scenarios
def scenario_planning():
    """2 uncertainties x 2 outcomes = 4 named scenarios; Monte Carlo payoff."""
    rng = random.Random(42)
    # Uncertainties: bean-price trend (up/down), delivery-app growth (fast/slow)
    scenarios = {
        "Boom (cheap beans, fast delivery)": (0.30, 0.25),
        "Squeeze (pricey beans, fast delivery)": (-0.10, 0.20),
        "Slow grind (cheap beans, slow delivery)": (0.15, 0.05),
        "Storm (pricey beans, slow delivery)": (-0.25, -0.05),
    }
    # Monte Carlo: yearly margin growth under each scenario, 2000 runs
    results = {}
    for name, (mean, sd) in scenarios.items():
        draws = [rng.gauss(mean, sd) for _ in range(2000)]
        ev = sum(draws) / len(draws)
        p_loss = sum(1 for d in draws if d < 0) / len(draws)
        results[name] = (round(ev, 3), round(p_loss, 3))
    return scenarios, results


# ------------------------------------------------------- 9. Decision tree
def decision_tree():
    """Burgelman & Grove bet model as an expected-value tree.

    Options: Safe bet / Wait to bet / Bet the company / Desperate bet.
    EV = p(success) * payoff - p(fail) * loss. Cash reserves gate the bets.
    """
    cash = 1_000_000  # EGP, illustrative
    options = {
        "Safe bet (validated, affordable)": dict(p=0.8, payoff=400_000,
                                                 loss=100_000, need=100_000),
        "Wait to bet (validate first, then decide)": dict(p=0.7, payoff=350_000,
                                                          loss=50_000, need=50_000),
        "Bet the company (validated, needs all cash)": dict(p=0.6, payoff=2_500_000,
                                                            loss=900_000, need=900_000),
        "Desperate bet (unvalidated, needs all cash)": dict(p=0.3, payoff=2_000_000,
                                                            loss=900_000, need=900_000),
    }
    out = {}
    for name, o in options.items():
        ev = o["p"] * o["payoff"] - (1 - o["p"]) * o["loss"]
        affordable = o["need"] <= cash
        out[name] = (round(ev), affordable)
    best = max(out.items(), key=lambda kv: kv[1][0] if kv[1][1] else -10**18)
    return out, best[0]


# ------------------------------------------------------- 10. Kotter
KOTTER_PHASES = [
    "Establish a sense of urgency",
    "Create a guiding coalition",
    "Develop a clear vision",
    "Share the vision",
    "Empower people to clear obstacles",
    "Secure short-term wins",
    "Consolidate gains and keep moving",
    "Anchor changes in the culture",
]


def kotter_status(done):
    """done: list of booleans per phase. Returns % complete + first gap."""
    pct = 100 * sum(done) / len(KOTTER_PHASES)
    gap = next((KOTTER_PHASES[i] for i, d in enumerate(done) if not d), None)
    return round(pct, 1), gap


# ------------------------------------------------------- 11. Scorecard
def balanced_scorecard(scores):
    """scores: perspective -> 0..100. Returns average + weakest perspective."""
    avg = sum(scores.values()) / len(scores)
    weakest = min(scores, key=scores.get)
    return round(avg, 1), weakest


SCORECARD = {"Financial": 72, "Customer": 84, "Internal processes": 61,
             "Learning & growth": 58}


# ------------------------------------------------------- 12. Force field
def force_field(driving, restraining):
    """driving/restraining: lists of (force, strength 1..5). Net > 0: change can move."""
    d = sum(s for _, s in driving)
    r = sum(s for _, s in restraining)
    return d, r, d - r


# ------------------------------------------------------- 13. Greiner
def greiner_stage(age_years, size_people):
    """Return (phase, next crisis) from Greiner's growth model."""
    if age_years < 2:
        return "Phase 1 Creativity", "Leadership crisis"
    if age_years < 5:
        return "Phase 2 Direction", "Autonomy crisis"
    if size_people < 150:
        return "Phase 3 Delegation", "Control crisis"
    if size_people < 500:
        return "Phase 4 Coordination", "Red-tape crisis"
    return "Phase 5 Collaboration", "Growth crisis -> alliances"


# ------------------------------------------- 14. Virtuous-cycle simulation
def virtuous_cycle(quarters=12, start_advantage=1.0):
    """Each quarter, advantage reinvests: advantage *= (1 + 0.06 + 0.02*q/12).
    Shows cumulative advantage compounding — the flywheel (Collins)."""
    adv = start_advantage
    path = [adv]
    for q in range(1, quarters + 1):
        adv *= 1 + 0.06 + 0.02 * (q / quarters)
        path.append(round(adv, 3))
    return path


# ---------------------------------------------------------------- figures
def make_figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # --- Figure 1: quick-start canvas (Big 5 + forces) ---
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Quick-start strategy canvas — the Big 5 questions",
                 fontsize=13, weight="bold")
    boxes = [
        (0.3, 4.6, 3.0, 1.9, "WHERE ARE WE?\n3 shops, Cairo\n#2 locally"),
        (3.5, 4.6, 3.0, 1.9, "WHERE DO WE\nWANT TO GO?\n12 shops + subs."),
        (6.7, 4.6, 3.0, 1.9, "WHAT MUST\nCHANGE?\nCapacity, brand,\nsupply chain"),
        (0.3, 2.3, 3.0, 1.9, "HOW MUST IT\nBE DONE?\nHire, partner,\nfranchise-lite"),
        (3.5, 2.3, 3.0, 1.9, "HOW TO MEASURE?\nShops, subs,\nmargin, NPS"),
        (6.7, 2.3, 3.0, 1.9, "WHY? / WHY NOT?\nDriving vs\nrestraining forces"),
    ]
    for x, y, w, h, t in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, fill=False, lw=1.5))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(3.5, 5.5), xytext=(3.3, 5.5),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(6.7, 5.5), xytext=(6.5, 5.5),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(5, 0.9, "Strategy = living answers to these five questions, "
            "revisited as the world changes.",
            ha="center", fontsize=10, style="italic")
    ax.text(5, 0.3, "Driving forces: coffee culture, delivery apps, tourism  |  "
            "Restraining: rents, scarce baristas, rival chains",
            ha="center", fontsize=9)
    fig.tight_layout()
    f1 = os.path.join(HERE, "strategy_book_canvas.png")
    fig.savefig(f1, dpi=120)
    plt.close(fig)

    # --- Figure 2: BCG growth-share matrix ---
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 0.30)
    ax.axvline(1.0, color="grey", lw=1)
    ax.axhline(0.10, color="grey", lw=1)
    ax.set_xlabel("Relative market share →")
    ax.set_ylabel("Market growth →")
    ax.set_title("BCG growth-share matrix — Nile Roast portfolio",
                 fontsize=12, weight="bold")
    ax.text(1.5, 0.26, "STAR", fontsize=13, weight="bold", ha="center")
    ax.text(0.5, 0.26, "QUESTION MARK", fontsize=13, weight="bold", ha="center")
    ax.text(1.5, 0.04, "CASH COW", fontsize=13, weight="bold", ha="center")
    ax.text(0.5, 0.04, "DOG", fontsize=13, weight="bold", ha="center")
    for name, (share, growth) in PRODUCTS.items():
        ax.plot(share, growth, "o", ms=11)
        ax.annotate(name, (share, growth), textcoords="offset points",
                    xytext=(8, 6), fontsize=9)
    fig.tight_layout()
    f2 = os.path.join(HERE, "strategy_book_bcg.png")
    fig.savefig(f2, dpi=120)
    plt.close(fig)

    # --- Figure 3: lifecycle S-curves + virtuous cycle ---
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    xs = list(range(0, 25))
    s1 = [1 / (1 + math.exp(-(x - 6) / 2.5)) for x in xs]
    s2 = [1 / (1 + math.exp(-(x - 16) / 2.5)) for x in xs]
    axes[0].plot(xs, s1, label="Curve 1: shops")
    axes[0].plot(xs, s2, label="Curve 2: subscriptions (start early)")
    axes[0].set_title("Growth curves: start the next\nbefore the first declines")
    axes[0].set_xlabel("Quarters")
    axes[0].set_ylabel("Maturity")
    axes[0].legend(fontsize=8)
    path = virtuous_cycle(quarters=12)
    axes[1].plot(range(len(path)), path, marker="o", ms=4)
    axes[1].set_title("Virtuous cycle: cumulative\nadvantage compounds")
    axes[1].set_xlabel("Quarters")
    axes[1].set_ylabel("Advantage index (start = 1.0)")
    fig.tight_layout()
    f3 = os.path.join(HERE, "strategy_book_growth.png")
    fig.savefig(f3, dpi=120)
    plt.close(fig)
    return [f1, f2, f3]


# ---------------------------------------------------------------- main
def main():
    print("=== The Strategy Book — executable demo (Max McKeown) ===\n")

    canvas = quick_start_canvas()
    print("1) QUICK-START CANVAS")
    for k, v in canvas.items():
        print(f"   {k}: {v}")
    check("canvas complete", True)

    print("\n2) SWOT PRIORITISED (impact x probability)")
    ranked = swot_prioritise(SWOT_ITEMS)
    for name, score, box in ranked:
        print(f"   [{box}] {score:2d}  {name}")
    check("swot top item is the farm relationships",
          ranked[0][0] == "Direct-trade farm relationships", ranked[0][0])
    check("swot links strengths to opportunities",
          any(b == "S" for _, _, b in ranked[:3]) and
          any(b == "O" for _, _, b in ranked[:4]))

    print("\n3) PORTER'S 5 FORCES")
    total, avg, verdict = five_forces(FORCES)
    print(f"   total={total} avg={avg} -> {verdict}")
    check("5 forces contested", verdict.startswith("Contested"))

    print("\n4) POSITIONING MAP (cost vs differentiation)")
    for label, (c, d) in {"Nile Roast now": (6, 6),
                          "Global chain": (8, 3),
                          "Artisan rival": (3, 8)}.items():
        print(f"   {label}: cost={c} diff={d} -> {positioning(c, d)}")
    check("positioning combined advantage recognised",
          positioning(6, 6).startswith("Combined"))

    print("\n5) ANSOFF GROWTH GRID (ranked by risk)")
    for name, risk in ansoff(True, True, True, True):
        print(f"   risk {risk}: {name}")
    check("ansoff penetration is lowest risk",
          ansoff(True, True, True, True)[0][1] == 1)

    print("\n6) BCG MATRIX")
    bcg = bcg_classify(PRODUCTS)
    for name, cls in bcg.items():
        print(f"   {name}: {cls}")
    check("bcg cold brew is a question mark",
          bcg["Cold brew cans"] == "Question mark")
    check("bcg house blend is a cash cow",
          bcg["House blend beans"] == "Cash cow")

    print("\n7) FOUR ACTIONS (blue ocean)")
    for action, items in four_actions().items():
        print(f"   {action}: {', '.join(items)}")
    check("four actions all non-empty",
          all(four_actions()[k] for k in
              ("Eliminate", "Reduce", "Raise", "Create")))

    print("\n8) SCENARIO PLANNING + MONTE CARLO (2000 runs each)")
    _, scen = scenario_planning()
    for name, (ev, p_loss) in scen.items():
        print(f"   {name}: EV margin growth {ev:+.3f}, P(loss) {p_loss:.3f}")
    check("boom scenario beats storm scenario",
          scen["Boom (cheap beans, fast delivery)"][0] >
          scen["Storm (pricey beans, slow delivery)"][0])
    check("storm scenario usually loses money",
          scen["Storm (pricey beans, slow delivery)"][1] > 0.5)

    print("\n9) DECISION TREE / BET MODEL (EV in EGP)")
    tree, best = decision_tree()
    for name, (ev, afford) in tree.items():
        print(f"   EV {ev:>9,}  affordable={afford}  {name}")
    print(f"   Best raw-EV affordable bet: {best}")
    # Risk-adjusted view: EV per EGP put at risk (loss). Validating first wins.
    losses = {"Safe bet (validated, affordable)": 100_000,
              "Wait to bet (validate first, then decide)": 50_000,
              "Bet the company (validated, needs all cash)": 900_000,
              "Desperate bet (unvalidated, needs all cash)": 900_000}
    ratio = {n: round(ev / losses[n], 2) for n, (ev, _) in tree.items()}
    for n, r in sorted(ratio.items(), key=lambda kv: -kv[1]):
        print(f"   EV/loss {r:>6}  {n}")
    best_ratio = max(ratio, key=ratio.get)
    print(f"   Best EV per EGP at risk: {best_ratio}")
    check("safe bet has positive EV", tree["Safe bet (validated, affordable)"][0] > 0)
    check("desperate bet is the worst option",
          tree["Desperate bet (unvalidated, needs all cash)"][0] ==
          min(v[0] for v in tree.values()))
    check("best raw EV is a validated bet, never the desperate one",
          best == "Bet the company (validated, needs all cash)")
    check("validating first gives the best EV per EGP at risk",
          best_ratio == "Wait to bet (validate first, then decide)")

    print("\n10) KOTTER'S EIGHT PHASES")
    done = [True, True, True, False, False, False, False, False]
    pct, gap = kotter_status(done)
    print(f"   {pct}% done; next gap: {gap}")
    check("kotter 37.5% done with 3 phases", pct == 37.5 and
          gap == "Share the vision")

    print("\n11) BALANCED SCORECARD")
    avg, weakest = balanced_scorecard(SCORECARD)
    print(f"   average={avg}; weakest perspective: {weakest}")
    check("scorecard weakest is learning & growth",
          weakest == "Learning & growth")

    print("\n12) LEWIN FORCE FIELD")
    d, r, net = force_field(
        [("coffee culture", 4), ("delivery apps", 3), ("tourism", 3)],
        [("rents", 4), ("scarce baristas", 3), ("rival chains", 2)])
    print(f"   driving={d} restraining={r} net={net} -> "
          f"{'change can move' if net > 0 else 'reduce restraining forces first'}")
    check("force field net is +1", net == 1)

    print("\n13) GREINER GROWTH & CRISIS")
    phase, crisis = greiner_stage(age_years=4, size_people=28)
    print(f"   4-year-old, 28 people -> {phase}; next: {crisis}")
    check("greiner phase 2 direction", phase == "Phase 2 Direction")

    print("\n14) VIRTUOUS CYCLE (12 quarters)")
    path = virtuous_cycle(quarters=12)
    print(f"   advantage path: {path}")
    check("virtuous cycle compounds above 2x",
          path[-1] > 2.0)

    print("\n15) FIGURES")
    figs = make_figures()
    for f in figs:
        ok = os.path.exists(f) and os.path.getsize(f) > 0
        print(f"   {os.path.basename(f)}: {os.path.getsize(f)} bytes")
        check(f"figure exists: {os.path.basename(f)}", ok)

    failed = [c for c in CHECKS if not c[1]]
    print(f"\n=== {len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed ===")
    if failed:
        print("FAILED:", [c[0] for c in failed])
        return 1
    print("All Strategy Book procedures executed successfully. Exit 0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
