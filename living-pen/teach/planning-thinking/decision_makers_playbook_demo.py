#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
decision_makers_playbook_demo.py
Demo executable for the lesson on Simon Mueller & Julia Dhar,
"The Decision Maker's Playbook" (Pearson, 2019).

Implements the book's mental tactics as runnable procedures:
  1. MECE driver-tree check (revenues = price x volume)
  2. De-averaging: weighted mean must equal the reported average
  3. Regression to the mean: simulated extreme performers regress
  4. Marginal thinking: diminishing marginal utility + sunk-cost filter
  5. Scoring model: binary filters, weights, weighted scores, 2x2 plot data
  6. Forced ranking (Borda count) for fast group choices
  7. Cost-benefit / NPV (the book's baking-machine example, net +12,120)
  8. Real-options decision tree (Annie's 24-month lease, expected saving)
  9. RCT: treatment vs control mean difference
 10. Confidence calibration: Brier score + calibration buckets
 11. Pre-mortem + decision-audit checklists as procedures

Generates two figures next to this file:
  - decision_makers_playbook_regression.png  (regression to the mean)
  - decision_makers_playbook_calibration.png (confidence calibration curve)

All numbers are computed here; nothing is asserted without a check.
Exit code 0 only if every check passes.
"""

import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


# ---------------------------------------------------------------- 1. MECE tree
def mece_tree():
    """Driver tree: total revenue = sum of MECE segments (no overlap, no gap)."""
    segments = {"North America": 420, "Europe": 310, "Asia-Pacific": 270}
    total = 1000
    s = sum(segments.values())
    check("MECE tree: segments sum to total", s == total, f"({s} == {total})")
    # deeper level: North America = USA + Canada + Mexico (mutually exclusive)
    na = {"USA": 300, "Canada": 80, "Mexico": 40}
    check("MECE tree: sub-segments sum to parent",
          sum(na.values()) == segments["North America"])
    return segments


# ---------------------------------------------------------------- 2. De-averaging
def deaverage():
    """Weighted mean of sub-groups must reproduce the reported average."""
    groups = [  # (share of population, mean income per household)
        ("bottom 40%", 0.40, 18_000),
        ("middle 40%", 0.40, 45_000),
        ("next 19%", 0.19, 90_000),
        ("top 1%", 0.01, 320_000),
    ]
    weighted = sum(w * m for _, w, m in groups)
    reported = 45_500
    check("De-averaging: weighted mean matches reported average",
          abs(weighted - reported) < 1, f"({weighted:,.0f} vs {reported:,})")
    print(f"      overall mean {weighted:,.0f}; top 1% earns "
          f"{320_000 / 18_000:.1f}x the bottom 40% mean")
    return weighted


# ---------------------------------------------------------------- 3. Regression to the mean
def regression_to_mean():
    """Extreme first-round performers move back toward the mean in round 2.

    skill (fixed per person) + luck (fresh noise each round).
    The top decile of round 1 should score lower on average in round 2.
    """
    rng = random.Random(20261202)
    skill = [rng.gauss(50, 10) for _ in range(2000)]
    r1 = [s + rng.gauss(0, 10) for s in skill]
    r2 = [s + rng.gauss(0, 10) for s in skill]
    order = sorted(range(len(r1)), key=lambda i: r1[i], reverse=True)
    top = order[:200]
    mean_r1_top = statistics.mean(r1[i] for i in top)
    mean_r2_top = statistics.mean(r2[i] for i in top)
    check("Regression to the mean: top decile falls in round 2",
          mean_r2_top < mean_r1_top,
          f"({mean_r1_top:.1f} -> {mean_r2_top:.1f})")
    bottom = order[-200:]
    mean_r1_bot = statistics.mean(r1[i] for i in bottom)
    mean_r2_bot = statistics.mean(r2[i] for i in bottom)
    check("Regression to the mean: bottom decile rises in round 2",
          mean_r2_bot > mean_r1_bot,
          f"({mean_r1_bot:.1f} -> {mean_r2_bot:.1f})")
    return r1, r2, top


# ---------------------------------------------------------------- 4. Marginal thinking
def marginal_thinking():
    """Diminishing marginal utility; sunk costs must not enter the decision."""
    # satisfaction from each successive pizza slice (per-slice utility)
    per_slice = [10, 8, 6, 3, 0, -2]
    check("Marginal utility: diminishing (each next slice adds less)",
          all(per_slice[i] <= per_slice[i - 1] for i in range(1, len(per_slice))),
          f"(per-slice utility {per_slice})")
    # sunk cost: 200 hours already spent learning Spanish must not decide
    # whether the NEXT hour is worth it; only future benefit vs future cost.
    future_benefit_per_hour = 4.0   # value of one more hour, going forward
    future_cost_per_hour = 6.0      # opportunity cost of that hour
    sunk_hours = 200                # already spent, unrecoverable
    go_on = future_benefit_per_hour > future_cost_per_hour
    check("Sunk-cost filter: past 200h ignored; next hour judged on its own",
          go_on is False,
          f"(future benefit {future_benefit_per_hour} < cost {future_cost_per_hour})")
    print(f"      stop: the sunk {sunk_hours}h do not make the next hour worthwhile")
    return per_slice


# ---------------------------------------------------------------- 5. Scoring model
def scoring_model():
    """Binary filters, weights, weighted scores for Simon's car choice."""
    cars = {
        "Car A": {"airbags": True, "price": 18000, "fuel_km_l": 18, "safety": 5},
        "Car B": {"airbags": True, "price": 24000, "fuel_km_l": 22, "safety": 5},
        "Car C": {"airbags": False, "price": 12000, "fuel_km_l": 15, "safety": 3},
        "Car D": {"airbags": True, "price": 30000, "fuel_km_l": 25, "safety": 4},
    }
    budget = 25000
    shortlist = {k: v for k, v in cars.items()
                 if v["airbags"] and v["price"] <= budget}
    check("Scoring: binary filters knock out Car C (no airbags) and Car D (over budget)",
          set(shortlist) == {"Car A", "Car B"}, f"(shortlist {sorted(shortlist)})")
    weights = {"fuel_km_l": 0.4, "safety": 0.6}  # price already handled by filter
    scores = {}
    for name, c in shortlist.items():
        scores[name] = (weights["fuel_km_l"] * c["fuel_km_l"] / 25.0
                        + weights["safety"] * c["safety"] / 5.0)
    winner = max(scores, key=scores.get)
    check("Scoring: weighted winner is Car B (best fuel + top safety)",
          winner == "Car B", f"(scores { {k: round(v, 3) for k, v in scores.items()} })")
    return scores


# ---------------------------------------------------------------- 6. Forced ranking
def forced_ranking():
    """Borda count over the book's lunch example: Mexican wins."""
    ranks = {  # lower rank = more preferred
        "Mexican": [1, 2],
        "Chinese": [3, 1],
        "Italian": [2, 4],
        "Korean": [4, 3],
    }
    totals = {k: sum(v) for k, v in ranks.items()}
    winner = min(totals, key=totals.get)
    check("Forced ranking: Mexican wins with lowest total rank",
          winner == "Mexican" and totals["Mexican"] == 3, f"(totals {totals})")
    return totals


# ---------------------------------------------------------------- 7. Cost-benefit / NPV
def npv(flows, rate):
    # end-of-year flows: first flow discounted one full period
    return sum(f / (1 + rate) ** (t + 1) for t, f in enumerate(flows))


def cost_benefit():
    """Book's baking-machine example: PV benefits 95,855; PV costs 83,735."""
    pv_benefits, pv_costs = 95_855, 83_735
    net = pv_benefits - pv_costs
    check("Cost-benefit: net present value = 95,855 - 83,735 = 12,120",
          net == 12_120, f"(net {net:,})")
    # own NPV sanity check: 10 yearly net flows of 1,300 at 10% discount
    flows = [1300] * 10
    own = npv(flows, 0.10)
    check("NPV helper: 10 x 1,300 at 10% discounts to ~7,988",
          abs(own - 7988) < 5, f"({own:,.0f})")
    return net


# ---------------------------------------------------------------- 8. Real options (Annie's lease)
def real_options():
    """24-month lease at 3,500/mo vs 12-month at 4,000/mo.
    P(stay 24m)=0.8, P(leave after 12m)=0.2; if she leaves early she pays
    the 12-month rent for year 1 and nothing in year 2 (she moves out).
    Expected cost of the 24-month deal = 0.8*84,000 + 0.2*84,000
    (she is locked in, pays all 24 months either way) = 84,000.
    Expected cost of the 12-month deal = 0.8*(48,000+48,000) + 0.2*48,000
    = 86,400. Expected saving of the 24-month lease = 2,400 (book's figure).
    """
    p_stay = 0.8
    cost_24 = 24 * 3500
    cost_12 = p_stay * (12 * 4000 + 12 * 4000) + (1 - p_stay) * (12 * 4000)
    saving = cost_12 - cost_24
    check("Real options: 24-month lease saves 2,400 in expectation",
          abs(saving - 2400) < 1, f"(expected saving {saving:,.0f})")
    # option value: the flexibility to leave after 12 months is worth 2,400
    # in expectation only if P(stay) is low; at P(stay)=0.5 the saving flips:
    cost_12_half = 0.5 * 96000 + 0.5 * 48000
    check("Real options: at P(stay)=0.5 the 24-month lease LOSES money",
          cost_12_half - cost_24 < 0,
          f"(saving {cost_12_half - cost_24:,.0f} -> do not sign)")
    return saving


# ---------------------------------------------------------------- 9. RCT
def rct():
    """PetCo-style A/B test: treatment (price ending .25) vs control (.99)."""
    rng = random.Random(7)
    control = [rng.gauss(100, 15) for _ in range(30)]
    treatment = [rng.gauss(124, 15) for _ in range(30)]  # +24% sales (book)
    lift = (statistics.mean(treatment) - statistics.mean(control)) / statistics.mean(control)
    check("RCT: treatment lifts sales by roughly 24%",
          0.15 < lift < 0.35, f"(lift {lift:.1%})")
    return lift


# ---------------------------------------------------------------- 10. Calibration
def calibration():
    """Brier score + calibration buckets for a set of stated predictions."""
    preds = [  # (stated confidence, outcome 1=True, 0=False)
        (0.9, 1), (0.9, 1), (0.9, 0), (0.9, 1), (0.9, 1),
        (0.8, 1), (0.8, 0), (0.8, 1), (0.8, 1), (0.8, 0),
        (0.6, 1), (0.6, 0), (0.6, 0), (0.6, 1), (0.6, 0),
        (0.5, 1), (0.5, 0), (0.5, 1), (0.5, 0), (0.5, 0),
    ]
    brier = statistics.mean((p - o) ** 2 for p, o in preds)
    check("Calibration: Brier score below 0.25 (better than coin-flip guessing)",
          brier < 0.25, f"(Brier {brier:.3f})")
    buckets = {}
    for p, o in preds:
        buckets.setdefault(p, []).append(o)
    for conf, outcomes in sorted(buckets.items()):
        hit = statistics.mean(outcomes)
        print(f"      confidence {conf:.0%}: actually right {hit:.0%} "
              f"({'overconfident' if hit < conf else 'underconfident' if hit > conf else 'calibrated'})")
    return brier, buckets


# ---------------------------------------------------------------- 11. Checklists as procedures
def checklists():
    """Pre-mortem + decision audit as runnable checklists."""
    premortem = {
        "what went wrong?": "supplier failed to deliver on time",
        "first warning sign": "two late deliveries in a row",
        "second warning sign": "quality complaints rising",
        "who tried to warn us?": "the warehouse lead, in March",
        "why were signs missed?": "optimism + deadline pressure",
    }
    check("Pre-mortem: all five failure questions answered",
          all(v.strip() for v in premortem.values()))
    audit = {
        "would we decide the same today?": "no - costs ran 30% over",
        "what in the analysis changed?": "supplier prices, not demand",
        "did peers decide similarly?": "yes, two peers; one failed the same way",
        "process change": "always present a do-nothing option",
        "shared openly?": "yes, in the team retro",
    }
    check("Decision audit: all five reflection questions answered",
          all(v.strip() for v in audit.values()))
    return premortem, audit


# ---------------------------------------------------------------- figures
def figures(r1, r2, top, buckets):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Figure 1: regression to the mean
    plt.figure(figsize=(7, 4.5))
    plt.scatter(r1, r2, s=6, alpha=0.25, label="all performers")
    plt.scatter([r1[i] for i in top], [r2[i] for i in top], s=18, color="red",
                label="top decile, round 1")
    plt.axvline(statistics.mean(r1), color="grey", ls="--", lw=1)
    plt.axhline(statistics.mean(r2), color="grey", ls="--", lw=1)
    plt.xlabel("Round 1 score")
    plt.ylabel("Round 2 score")
    plt.title("Regression to the mean: round-1 extremes move back toward the average")
    plt.legend()
    plt.tight_layout()
    p1 = os.path.join(HERE, "decision_makers_playbook_regression.png")
    plt.savefig(p1, dpi=120)
    plt.close()

    # Figure 2: calibration curve
    xs = sorted(buckets)
    ys = [statistics.mean(buckets[c]) for c in xs]
    plt.figure(figsize=(6, 4.5))
    plt.plot([0, 1], [0, 1], "k--", label="perfect calibration (45-degree line)")
    plt.plot(xs, ys, "o-", label="stated predictions")
    plt.xlabel("Stated confidence")
    plt.ylabel("Fraction that came true")
    plt.title("Confidence calibration: points below the line = overconfidence")
    plt.legend()
    plt.tight_layout()
    p2 = os.path.join(HERE, "decision_makers_playbook_calibration.png")
    plt.savefig(p2, dpi=120)
    plt.close()
    for p in (p1, p2):
        check("Figure exists on disk", os.path.isfile(p) and os.path.getsize(p) > 0, f"({p})")
    return p1, p2


def main():
    mece_tree()
    deaverage()
    r1, r2, top = regression_to_mean()
    marginal_thinking()
    scoring_model()
    forced_ranking()
    cost_benefit()
    real_options()
    rct()
    _, buckets = calibration()
    checklists()
    figures(r1, r2, top, buckets)
    failed = [c for c in CHECKS if not c[1]]
    print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed.")
    if failed:
        print("FAILED:", [c[0] for c in failed])
        return 1
    print("All Decision Maker's Playbook procedures verified. Exit 0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
