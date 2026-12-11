"""PrOACT decision model (Hammond, Keeney & Raiffa, Smart Choices, 2002)
as summarised in MPM 815 Lecture 2 notes (Scribd doc 676570232).

Executable model of the eight PrOACT elements on an illustrative example
(choosing a contractor for a building project). All numbers are
illustrative, invented here to demonstrate the mechanics — the notes
name the consequences table but publish no numeric contents.

Elements: Problem, Objectives, Alternatives, Consequences, Tradeoffs,
Uncertainty (risk profile + decision tree), Risk Tolerance, Linked Decisions.
Run: python3 proact_decision_model_demo.py  -> exit 0, all asserts pass.
"""

# --- Problem (Rule 1, 5) -------------------------------------------------
PROBLEM = "Choose a contractor for the warehouse build; decide by Friday; owner: project manager."

# --- Objectives (Rule 6): name -> (weight, higher_is_better) --------------
OBJECTIVES = {
    "cost_k": (0.35, False),      # total cost in $k, lower is better
    "quality": (0.30, True),      # quality score 0-10
    "duration_wk": (0.20, False), # weeks, lower is better
    "reputation": (0.15, True),   # reputation score 0-10
}
assert abs(sum(w for w, _ in OBJECTIVES.values()) - 1.0) < 1e-9

# --- Alternatives (Rule 7) + Consequences table (Rule 8) ------------------
# rows: alternative -> objective -> consequence value
CONSEQUENCES = {
    "Alpha Builders": {"cost_k": 420, "quality": 8.0, "duration_wk": 26, "reputation": 9.0},
    "Beta Contracting": {"cost_k": 380, "quality": 6.0, "duration_wk": 30, "reputation": 6.0},
    "Gamma Works": {"cost_k": 460, "quality": 9.0, "duration_wk": 22, "reputation": 8.0},
    "Delta Budget Co": {"cost_k": 430, "quality": 5.0, "duration_wk": 32, "reputation": 5.0},
}


def rank_table(consequences):
    """Ranking table (Rule 9): rank 1 = best per objective."""
    table = {}
    for alt in consequences:
        table[alt] = {}
    for obj, (_, higher_better) in OBJECTIVES.items():
        ordered = sorted(consequences, key=lambda a: consequences[a][obj],
                         reverse=higher_better)
        for rank, alt in enumerate(ordered, start=1):
            table[alt][obj] = rank
    return table


def dominated(consequences):
    """Rule 10: drop alternatives dominated on every objective (>= on all,
    strictly better on at least one)."""
    drop = []
    for a in consequences:
        for b in consequences:
            if a == b:
                continue
            better_or_equal = True
            strictly_better = False
            for obj, (_, higher) in OBJECTIVES.items():
                va, vb = consequences[a][obj], consequences[b][obj]
                if higher:
                    if vb < va:
                        better_or_equal = False
                    if vb > va:
                        strictly_better = True
                else:
                    if vb > va:
                        better_or_equal = False
                    if vb < va:
                        strictly_better = True
            if better_or_equal and strictly_better:
                drop.append(a)
                break
    return drop


def weighted_score(consequences):
    """Normalise each objective 0..1 (best=1) and take the weighted sum."""
    scores = {}
    for obj, (w, higher) in OBJECTIVES.items():
        vals = [c[obj] for c in consequences.values()]
        lo, hi = min(vals), max(vals)
        for alt, c in consequences.items():
            norm = (c[obj] - lo) / (hi - lo) if hi > lo else 1.0
            if not higher:
                norm = 1.0 - norm
            scores[alt] = scores.get(alt, 0.0) + w * norm
    return scores


# --- Uncertainty: risk profile (Rule 11) ----------------------------------
# For the leading alternative: key uncertainty = delivery delay.
# Four risk-profile questions answered: uncertainty, outcomes, chances, consequences.
RISK_PROFILE = {
    "uncertainty": "delivery delay (weeks beyond plan)",
    "outcomes": [(0, 0.5, 0), (4, 0.3, 20), (10, 0.2, 60)],  # (delay wk, prob, extra cost $k)
}
assert abs(sum(p for _, p, _ in RISK_PROFILE["outcomes"]) - 1.0) < 1e-9

expected_extra_cost = sum(p * c for _, p, c in RISK_PROFILE["outcomes"])


# --- Decision tree (Rule 13): sign now vs wait for a new bid --------------
# Sign now: certain cost 420. Wait: 60% a cheaper bid arrives (380), else 460.
def expected_value(outcomes):
    return sum(p * v for p, v in outcomes)


EV_SIGN_NOW = 420.0
EV_WAIT = expected_value([(0.6, 380.0), (0.4, 460.0)])


# --- Risk tolerance (Rule 14): concave utility over cost -------------------
def utility(cost_k, risk_aversion=0.002):
    """Utility of a cost outcome; concave -> risk-averse."""
    import math
    return -math.exp(risk_aversion * cost_k)


EU_SIGN_NOW = utility(420.0)
EU_WAIT = 0.6 * utility(380.0) + 0.4 * utility(460.0)


# --- Linked decisions (Rule 16): the six steps -----------------------------
LINKED_STEPS = [
    "Understand the basic decision problem",
    "Identify ways to reduce critical uncertainties",
    "Identify future decisions linked to the basic decision",
    "Understand relationships in linked decisions",
    "Decide what to do in the basic decision",
    "Treat later decisions as new decision problems",
]


def main():
    print("PROBLEM:", PROBLEM)
    ranks = rank_table(CONSEQUENCES)
    print("\nRanking table (1 = best per objective):")
    for alt in sorted(CONSEQUENCES):
        print(f"  {alt:18s} {ranks[alt]}")
    drop = dominated(CONSEQUENCES)
    print("\nDominated (drop):", drop)
    remaining = {a: c for a, c in CONSEQUENCES.items() if a not in drop}
    scores = weighted_score(remaining)
    best = max(scores, key=scores.get)
    print("\nWeighted scores (after dropping dominated):")
    for alt, s in sorted(scores.items(), key=lambda kv: -kv[1]):
        print(f"  {alt:18s} {s:.3f}")
    print(f"\nBest by weighted score: {best}")
    print(f"\nRisk profile for {best}: {RISK_PROFILE['uncertainty']}")
    print(f"  expected extra cost from delay: ${expected_extra_cost:.1f}k")
    print(f"\nDecision tree: EV(sign now) = ${EV_SIGN_NOW:.0f}k, "
          f"EV(wait) = ${EV_WAIT:.0f}k -> {'wait' if EV_WAIT < EV_SIGN_NOW else 'sign now'}")
    print(f"Risk tolerance (utility): EU(sign) = {EU_SIGN_NOW:.4f}, EU(wait) = {EU_WAIT:.4f} "
          f"-> {'wait' if EU_WAIT > EU_SIGN_NOW else 'sign now'} (risk-averse)")
    print("\nLinked-decision steps:")
    for i, step in enumerate(LINKED_STEPS, 1):
        print(f"  {i}. {step}")

    # --- assertions -------------------------------------------------------
    assert drop == ["Delta Budget Co"], drop  # dominated by Beta on every objective
    assert ranks["Gamma Works"]["duration_wk"] == 1
    assert ranks["Beta Contracting"]["cost_k"] == 1
    assert best == "Alpha Builders", best
    assert abs(expected_extra_cost - 18.0) < 1e-9
    assert abs(EV_WAIT - 412.0) < 1e-9
    assert EV_WAIT < EV_SIGN_NOW  # waiting has lower expected cost
    assert EU_WAIT > EU_SIGN_NOW  # ...and still wins for a risk-averse decider here:
    # the wait gamble's bad branch ($460k) is not far enough above $420k to
    # outweigh the good branch ($380k) at this aversion level.
    assert len(LINKED_STEPS) == 6
    assert len(OBJECTIVES) == 4 and len(CONSEQUENCES) == 4
    print("\nAll assertions passed.")


if __name__ == "__main__":
    main()
