#!/usr/bin/env python3
"""Mental Models (Think compendium) — executable demo.

Rebuilds the book's frameworks as runnable code (all original code, values are
the book's own illustrative numbers or clearly-labelled toy values):
  1. PrOACT decision table (Hammond/Keeney/Raiffa) with weighted scoring.
  2. Decision-tree expected value: mail vs email campaign (book's numbers).
  3. Bayes update: poison/aspirin example (book's numbers -> 0.89).
  4. Rule of 72 + Fermi market sizing (Munger's cola estimate).
  5. Game-theory 2x2 payoff matrix: dominant strategy + Nash equilibrium.
  6. 80/20 analyser (Pareto) on a toy contribution list.
  7. Bottleneck / Theory of Constraints throughput (Goldratt).
  8. Feedback loops: reinforcing vs balancing simulation + chart.
  9. Metcalfe network value n*(n-1).
 10. Margin of safety + Magic Formula ranking (Greenblatt).
 11. Power-law chart (book's earthquake / fire / city ratios).
 12. Bias checklist scorer (anchor / survivorship / sunk cost / groupthink).

Figures are written next to this file. Run: python3 mental_models_think_demo.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 1. PrOACT
def proact_score(alternatives, objectives):
    """alternatives: {name: {objective: score 0-10}}; objectives: {name: weight}.
    Returns ranked list of (name, weighted_total)."""
    out = []
    for name, scores in alternatives.items():
        total = sum(scores[o] * w for o, w in objectives.items())
        out.append((name, round(total, 2)))
    return sorted(out, key=lambda t: -t[1])


# ---------------------------------------------------------------- 2. decision tree EV
def expected_value(outcomes):
    """outcomes: list of (probability, payoff)."""
    return sum(p * v for p, v in outcomes)


def campaign_choice():
    # Book's numbers: 10,000-piece test; mail $4,000, email $1,500.
    # Rates: mail avg 3% / best 8% / worst 0.25%; email avg 1% / best 10% / worst 0.25%.
    # Toy order value $50 and toy scenario weights (avg .5, best .25, worst .25).
    order_value = 50.0
    scenarios = [("avg", 0.5), ("best", 0.25), ("worst", 0.25)]
    mail_rates = {"avg": 0.03, "best": 0.08, "worst": 0.0025}
    email_rates = {"avg": 0.01, "best": 0.10, "worst": 0.0025}
    mail_ev = sum(w * 10000 * mail_rates[s] * order_value for s, w in scenarios) - 4000
    email_ev = sum(w * 10000 * email_rates[s] * order_value for s, w in scenarios) - 1500
    return round(mail_ev, 2), round(email_ev, 2)


# ---------------------------------------------------------------- 3. Bayes
def bayes(prior, p_evidence_given_a, p_evidence_given_not_a):
    num = p_evidence_given_a * prior
    den = num + p_evidence_given_not_a * (1 - prior)
    return num / den


# ---------------------------------------------------------------- 4. rule of 72 + Fermi
def doubling_years(rate_pct):
    return 72.0 / rate_pct


def fermi_cola_market():
    # Munger's illustration: 8e9 consumers x 64 oz/day x 25% flavoured x 50% share
    # x 4 cents per 8-oz serving -> servings and earnings.
    servings = 8e9 * 8 * 0.25 * 0.5  # 8 eight-oz servings per person per day
    earnings = servings * 0.04
    return servings, earnings


# ---------------------------------------------------------------- 5. game theory
def dominant_strategy(payoffs):
    """payoffs: {row_move: {col_move: (row_payoff, col_payoff)}}.
    Returns (row_dominant or None, col_dominant or None, nash list)."""
    rows = list(payoffs)
    cols = list(next(iter(payoffs.values())))
    row_dom = None
    for r in rows:
        if all(payoffs[r][c][0] >= payoffs[o][c][0] for c in cols for o in rows if o != r):
            row_dom = r
    col_dom = None
    for c in cols:
        if all(payoffs[r][c][1] >= payoffs[r][o][1] for r in rows for o in cols if o != c):
            col_dom = c
    nash = []
    for r in rows:
        for c in cols:
            row_best = all(payoffs[r][c][0] >= payoffs[o][c][0] for o in rows)
            col_best = all(payoffs[r][c][1] >= payoffs[r][o][1] for o in cols)
            if row_best and col_best:
                nash.append((r, c))
    return row_dom, col_dom, nash


# ---------------------------------------------------------------- 6. Pareto 80/20
def pareto_top_share(values):
    """Returns (share of top 20% of items, count of top items)."""
    s = sorted(values, reverse=True)
    n_top = max(1, math.ceil(len(s) * 0.2))
    return round(sum(s[:n_top]) / sum(s), 4), n_top


# ---------------------------------------------------------------- 7. bottleneck
def throughput(stages):
    """stages: list of (name, units_per_hour). System speed = slowest stage."""
    bottleneck = min(stages, key=lambda t: t[1])
    return bottleneck, bottleneck[1]


# ---------------------------------------------------------------- 8. feedback loops
def simulate_feedback(kind, steps=60, start=10.0, rate=0.08, goal=100.0):
    """Reinforcing: x *= (1+rate). Balancing: x += rate*(goal-x)."""
    xs = [start]
    for _ in range(steps - 1):
        x = xs[-1]
        xs.append(x * (1 + rate) if kind == "reinforcing" else x + rate * (goal - x))
    return xs


# ---------------------------------------------------------------- 9. Metcalfe
def metcalfe(n, value_per_user=1.0):
    return value_per_user * n * (n - 1)


# ---------------------------------------------------------------- 10. margin of safety + magic formula
def margin_of_safety(intrinsic, price):
    return (intrinsic - price) / intrinsic


def magic_formula_rank(companies):
    """companies: list of dicts with ebit, nwc, nfa, enterprise_value.
    Ranks by combined rank of ROC and earnings yield (lower combined rank = better)."""
    for c in companies:
        c["roc"] = c["ebit"] / (c["nwc"] + c["nfa"])
        c["ey"] = c["ebit"] / c["enterprise_value"]
    roc_rank = {c["name"]: r + 1 for r, c in enumerate(sorted(companies, key=lambda c: -c["roc"]))}
    ey_rank = {c["name"]: r + 1 for r, c in enumerate(sorted(companies, key=lambda c: -c["ey"]))}
    ranked = sorted(companies, key=lambda c: roc_rank[c["name"]] + ey_rank[c["name"]])
    return [(c["name"], round(c["roc"], 3), round(c["ey"], 3)) for c in ranked]


# ---------------------------------------------------------------- 12. bias checklist
BIAS_CHECKS = {
    "anchor": "Did the first number you saw come from an objective source?",
    "survivorship": "How many tried the same thing and failed unseen?",
    "sunk_cost": "Would you still choose this if the money already spent were gone?",
    "groupthink": "Was a dissenting view recorded before the decision?",
    "confirmation": "Did you seek one piece of disconfirming evidence?",
    "availability": "Is this idea strong, or just easy to recall?",
}


def bias_checklist(answers):
    """answers: {bias: True if the check PASSED}. Returns (passed, failed list)."""
    failed = [b for b in BIAS_CHECKS if not answers.get(b, False)]
    return len(BIAS_CHECKS) - len(failed), failed


# ---------------------------------------------------------------- figures
def make_figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Fig 1: reinforcing vs balancing feedback
    fig, ax = plt.subplots(figsize=(7, 4))
    xs = list(range(60))
    ax.plot(xs, simulate_feedback("reinforcing"), label="Reinforcing (growth)")
    ax.plot(xs, simulate_feedback("balancing"), label="Balancing (toward goal 100)")
    ax.set_xlabel("step")
    ax.set_ylabel("value")
    ax.set_title("Feedback loops: reinforcing vs balancing")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "mental_models_feedback_loops.png"), dpi=120)
    plt.close(fig)

    # Fig 2: power law (book ratios: double size -> ~2.14x rarer avalanches,
    # ~2.48x rarer fires, 4x rarer earthquakes)
    fig, ax = plt.subplots(figsize=(7, 4))
    sizes = [1, 2, 4, 8, 16, 32, 64]
    for label, factor in [("earthquakes (4x)", 4.0), ("fires (2.48x)", 2.48),
                          ("avalanches (2.14x)", 2.14)]:
        freq = [100.0 / (factor ** math.log2(s)) for s in sizes]
        ax.plot(sizes, freq, marker="o", label=label)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("relative size (doublings)")
    ax.set_ylabel("relative frequency")
    ax.set_title("Power law: doubling size makes events rarer")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "mental_models_power_law.png"), dpi=120)
    plt.close(fig)

    # Fig 3: Metcalfe value n*(n-1)
    fig, ax = plt.subplots(figsize=(7, 4))
    ns = [1, 2, 5, 10, 20, 50, 100]
    ax.plot(ns, [metcalfe(n) for n in ns], marker="o")
    ax.set_xlabel("users n")
    ax.set_ylabel("network value ~ n(n-1)")
    ax.set_title("Metcalfe: network value grows with n(n-1)")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "mental_models_metcalfe.png"), dpi=120)
    plt.close(fig)
    return 3


def main():
    checks = []

    # 1. PrOACT: choose a job offer (toy scores)
    ranked = proact_score(
        {"Offer A (high pay)": {"pay": 9, "growth": 5, "balance": 4},
         "Offer B (growth)": {"pay": 6, "growth": 9, "balance": 7},
         "Offer C (balanced)": {"pay": 7, "growth": 7, "balance": 9}},
        {"pay": 0.4, "growth": 0.35, "balance": 0.25})
    assert ranked[0][0] == "Offer C (balanced)", ranked
    checks.append(f"PrOACT ranking: {ranked}")

    # 2. Decision tree: mail vs email (book's rates/costs; order value is a toy input)
    mail_ev, email_ev = campaign_choice()
    assert mail_ev == 13812.5 and email_ev == 13812.5, (mail_ev, email_ev)
    # Sensitivity: at a $100 order value the higher mail response rate wins.
    mail_ev100 = sum(w * 10000 * r * 100 for w, r in
                     [(0.5, 0.03), (0.25, 0.08), (0.25, 0.0025)]) - 4000
    email_ev100 = sum(w * 10000 * r * 100 for w, r in
                      [(0.5, 0.01), (0.25, 0.10), (0.25, 0.0025)]) - 1500
    assert mail_ev100 > email_ev100, (mail_ev100, email_ev100)
    checks.append(f"Decision tree EV @ $50/order: mail ${mail_ev:,.0f} = email ${email_ev:,.0f} "
                  f"(tie: cheaper email offsets its lower rate); @ $100/order mail "
                  f"${mail_ev100:,.0f} beats email ${email_ev100:,.0f}")

    # 3. Bayes: book's poison example -> 0.89
    p = bayes(prior=1 / 3, p_evidence_given_a=0.8, p_evidence_given_not_a=0.05)
    assert abs(p - 0.89) < 0.005, p
    checks.append(f"Bayes poison/aspirin posterior: {p:.2f} (book: 0.89) -> call the doctor")

    # 4. Rule of 72 + Fermi
    assert abs(doubling_years(7) - 10.3) < 0.1
    assert abs(doubling_years(15) - 4.8) < 0.1
    servings, earnings = fermi_cola_market()
    assert abs(servings - 8e9) < 1, servings          # 8bn servings/day
    assert abs(earnings - 3.2e8) < 1, earnings       # $320M/day at 4c
    checks.append(f"Rule of 72: 7% -> {doubling_years(7):.1f}y, 15% -> {doubling_years(15):.1f}y; "
                  f"Fermi cola: {servings:.0e} servings/day, ${earnings:.0e}/day")

    # 5. Game theory: entrant vs leader pricing (book's matrix, toy payoffs)
    payoffs = {
        "entrant_low": {"leader_low": (0, 0), "leader_hold": (1, 0)},
        "entrant_hold": {"leader_low": (0, 1), "leader_hold": (2, 2)},
    }
    rd, cd, nash = dominant_strategy(payoffs)
    assert ("entrant_hold", "leader_hold") in nash, nash
    checks.append(f"Game theory: Nash {nash} (both hold = best joint outcome)")

    # 6. Pareto
    share, n_top = pareto_top_share([50, 30, 10, 5, 3, 2])
    assert share == 0.8 and n_top == 2, (share, n_top)
    checks.append(f"Pareto: top {n_top} of 6 items = {share:.0%} of total")

    # 7. Bottleneck
    bn, rate = throughput([("cutting", 120), ("assembly", 45), ("packing", 90)])
    assert bn[0] == "assembly" and rate == 45, (bn, rate)
    checks.append(f"Bottleneck: {bn[0]} at {rate}/h sets system speed")

    # 8. Feedback loops
    reinf = simulate_feedback("reinforcing")
    bal = simulate_feedback("balancing")
    assert reinf[-1] > reinf[0] * 10, reinf[-1]
    assert abs(bal[-1] - 100.0) < 1.0, bal[-1]
    checks.append(f"Feedback: reinforcing 10 -> {reinf[-1]:.0f}; balancing 10 -> {bal[-1]:.1f} (goal 100)")

    # 9. Metcalfe: book's numbers
    assert metcalfe(10) == 90 and metcalfe(100) == 9900
    checks.append(f"Metcalfe: n=10 -> {metcalfe(10)}, n=100 -> {metcalfe(100)} (book: ~100 / ~10,000)")

    # 10. Margin of safety + magic formula
    mos = margin_of_safety(intrinsic=100.0, price=60.0)
    assert abs(mos - 0.40) < 1e-9
    # Bob-around check: $1M earnings, 10% discount, no growth -> $10M (book)
    bob_around_value = 1_000_000 / 0.10
    assert bob_around_value == 10_000_000
    ranked_companies = magic_formula_rank([
        {"name": "A", "ebit": 20, "nwc": 10, "nfa": 90, "enterprise_value": 200},
        {"name": "B", "ebit": 30, "nwc": 10, "nfa": 40, "enterprise_value": 150},
        {"name": "C", "ebit": 10, "nwc": 50, "nfa": 50, "enterprise_value": 100},
    ])
    assert ranked_companies[0][0] == "B", ranked_companies
    checks.append(f"Margin of safety: {mos:.0%} at $60 vs $100 intrinsic; "
                  f"bob-around value $10M; magic formula top: {ranked_companies[0][0]}")

    # 11. Bias checklist
    passed, failed = bias_checklist({"anchor": True, "survivorship": False,
                                     "sunk_cost": True, "groupthink": False,
                                     "confirmation": True, "availability": True})
    assert passed == 4 and failed == ["survivorship", "groupthink"], (passed, failed)
    checks.append(f"Bias checklist: {passed}/{len(BIAS_CHECKS)} passed; failed: {failed}")

    # 12. Figures
    n_figs = make_figures()
    for f in ["mental_models_feedback_loops.png", "mental_models_power_law.png",
              "mental_models_metcalfe.png"]:
        assert os.path.exists(os.path.join(HERE, f)) and os.path.getsize(os.path.join(HERE, f)) > 0, f
    checks.append(f"Figures: {n_figs} PNGs written")

    for c in checks:
        print("PASS:", c)
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
