#!/usr/bin/env python3
"""Bias demos + decision checklist — companion to the Dobelli lesson.

Implements, in our own code, the quantitative ideas from the Bookey summary
of Rolf Dobelli's "The Art of Thinking Clearly" (99 biases):
base rates (ch 28), conjunction (ch 41), small samples (ch 61),
survivorship (ch 1), exponential growth (ch 34), regression to the mean
(ch 19), probability neglect / expected value (ch 26), reference-class
forecasting / planning fallacy (ch 91), the Cognitive Reflection Test
(ch 63), and a bias checklist covering the whole catalogue.

No external dependencies. Deterministic unless a seed is given.
Run:  python3 art_of_thinking_clearly_dobelli.py --test
       python3 art_of_thinking_clearly_dobelli.py --demo
"""
import argparse
import json
import math
import random
import sys

# ---------------------------------------------------------------- base rate
def bayes_base_rate(prior, sensitivity, false_positive):
    """P(disease | positive test) — ch 28 base-rate neglect.

    prior: base rate in the population; sensitivity: P(+|ill);
    false_positive: P(+|healthy). Returns posterior probability.
    """
    p_pos = sensitivity * prior + false_positive * (1 - prior)
    return (sensitivity * prior) / p_pos if p_pos else 0.0


def base_rate_demo():
    # Classic case: 1 in 1,000 has the condition; test is 99% accurate.
    post = bayes_base_rate(0.001, 0.99, 0.01)
    return {
        "prior": 0.001, "sensitivity": 0.99, "false_positive_rate": 0.01,
        "posterior_if_positive": round(post, 4),
        "lesson": "A positive test is still only ~9% likely to be real "
                  "when the base rate is 1 in 1,000. Vivid test, rare event.",
    }


# ---------------------------------------------------------------- conjunction
def conjunction_check(p_a, p_b):
    """P(A and B) can never exceed min(P(A), P(B)) — ch 41.

    Returns dict with the upper bound and whether a claimed joint
    probability violates it (the conjunction fallacy).
    """
    bound = min(p_a, p_b)
    claimed = p_a * p_b  # if independent; the true joint is <= bound anyway
    return {"p_a": p_a, "p_b": p_b, "max_possible_joint": bound,
            "joint_if_independent": round(claimed, 4),
            "rule": "Adding a detail can only shrink (or keep) the "
                    "probability — it can never raise it."}


# ---------------------------------------------------------------- small numbers
def small_numbers_sim(n_small=2, n_large=1000, trials=20000, seed=42):
    """Law of small numbers (ch 61): averages of tiny samples swing wildly.

    Simulates average weight of a branch with n employees (mean 80 kg,
    sd 15) and reports the spread of the sample means.
    """
    rng = random.Random(seed)

    def spread(n):
        # Sample mean of n normals ~ Normal(80, 15/sqrt(n)): one draw
        # per trial is mathematically identical to averaging n draws.
        sd = 15.0 / math.sqrt(n)
        means = sorted(rng.gauss(80, sd) for _ in range(trials))
        lo, hi = means[int(0.025 * trials)], means[int(0.975 * trials)]
        return round(lo, 1), round(hi, 1)

    lo_s, hi_s = spread(n_small)
    lo_l, hi_l = spread(n_large)
    return {"small_branch_n": n_small, "small_95pct_range": [lo_s, hi_s],
            "large_branch_n": n_large, "large_95pct_range": [lo_l, hi_l],
            "lesson": "A 2-person branch 'averaging' 110 kg means nothing; "
                      "a 1,000-person branch averaging 82 kg means a lot."}


# ---------------------------------------------------------------- survivorship
def survivorship_odds(n_ventures=1000, success_rate=0.05, seed=7):
    """Survivorship bias (ch 1): only winners are visible.

    Simulates 1,000 ventures; reports how many survive and what the
    visible 'success stories' hide.
    """
    rng = random.Random(seed)
    survivors = sum(1 for _ in range(n_ventures)
                    if rng.random() < success_rate)
    return {"ventures": n_ventures, "survivors": survivors,
            "failures_hidden": n_ventures - survivors,
            "visible_success_rate": f"{survivors}/{n_ventures}",
            "lesson": "Reading only the survivors' stories estimates the "
                      "odds as ~100%. The graveyard holds the real base rate."}


# ---------------------------------------------------------------- exponential
def exponential_days(doubling_days=1, start_fraction=1 / 2**48,
                     target=1.0):
    """Lily pond (ch 34 / ch 63): doubling daily, half-covered on day 47.

    Returns the day the pond is half covered and fully covered.
    """
    days_to_full = math.log(target / start_fraction, 2) * doubling_days
    return {"doubling_days": doubling_days,
            "day_half_covered": days_to_full - doubling_days,
            "day_fully_covered": days_to_full,
            "lesson": "Exponential growth looks flat, then explodes: "
                      "half-covered one day before fully covered."}


# ---------------------------------------------------------------- regression
def regression_to_mean(extreme, mean, correlation):
    """Ch 19: an extreme measurement is expected to move back toward
    the mean on re-measurement. correlation r in [0, 1]."""
    expected_next = mean + correlation * (extreme - mean)
    return {"observed": extreme, "population_mean": mean,
            "correlation": correlation,
            "expected_next_measurement": round(expected_next, 2),
            "lesson": "A terrible year after a great year is usually not "
                      "the consultant's doing — it is the mean calling."}


# ---------------------------------------------------------------- expected value
def expected_value(probability, payoff, cost=0.0):
    """Ch 26: neglect of probability — judge by EV, not jackpot size."""
    return {"probability": probability, "payoff": payoff, "cost": cost,
            "expected_value": round(probability * payoff - cost, 2)}


def jackpot_demo():
    big = expected_value(1 / 100_000_000, 10_000_000, cost=1)
    small = expected_value(1 / 10_000, 10_000, cost=1)
    return {"mega_jackpot": big, "small_game": small,
            "lesson": "The $10M jackpot has EV ≈ -$0.90 per $1 ticket; "
                      "the $10k game has EV ≈ $0.00. The big number "
                      "seduces; the odds decide."}


# ---------------------------------------------------------------- planning fallacy
def reference_class_estimate(inside_estimate, optimism_factor=2.0):
    """Ch 91 planning fallacy: correct an inside-view estimate with the
    outside view. Default factor 2x: most projects take about twice
    the planned time (Dobelli's rule of thumb in the summary)."""
    return {"inside_estimate": inside_estimate,
            "reference_class_estimate": inside_estimate * optimism_factor,
            "factor": optimism_factor,
            "lesson": "Your plan is the inside view. Multiply by the "
                      "base rate of similar projects before committing."}


# ---------------------------------------------------------------- CRT
CRT = [
    ("A bat and a ball cost $1.10. The bat costs $1.00 more than the "
     "ball. How much does the ball cost?", 0.05, 0.10),
    ("If 5 machines take 5 minutes to make 5 widgets, how long would "
     "100 machines take to make 100 widgets?", 5, 100),
    ("In a lake, a patch of lily pads doubles in size every day. If it "
     "takes 48 days to cover the lake, how long to cover half?", 47, 24),
]


def crt_quiz(answers):
    """Ch 63: the Cognitive Reflection Test. answers: list of 3 numbers.
    Returns score and the intuitive (wrong) answer for each miss."""
    results = []
    for (q, correct, intuitive), given in zip(CRT, answers):
        results.append({"question": q[:60] + "...",
                        "your_answer": given, "correct": correct,
                        "intuitive_trap": intuitive,
                        "right": abs(given - correct) < 1e-9})
    return {"score": sum(r["right"] for r in results), "of": 3,
            "detail": results}


# ---------------------------------------------------------------- checklist
CHECKLIST = [
    ("survivorship", "Did I look at the failures, not just the winners?"),
    ("base_rate", "Do I know the base rate — what usually happens?"),
    ("disconfirming", "Did I actively seek evidence AGAINST my belief?"),
    ("selection", "Was this sample selected for success (school, method, guru)?"),
    ("small_numbers", "Is this statistic based on a tiny sample?"),
    ("single_cause", "Am I blaming one cause for a multi-cause outcome?"),
    ("cherry_picking", "Did I pick the examples that fit and drop the rest?"),
    ("forecast", "Does this forecaster have a tracked record and skin in the game?"),
    ("incentive", "What incentive is behind this advice / offer?"),
    ("alternative_paths", "What unseen risks did the winner survive by luck?"),
    ("averages", "Does an outlier dominate this average — check the median?"),
    ("attention", "What am I NOT seeing — what is the gorilla in the room?"),
    ("news", "Does this news change any decision I will actually make?"),
    ("default", "Am I choosing this only because it is the default?"),
    ("regret", "Am I acting now only to avoid future regret?"),
    ("house_money", "Would I spend this 'found' money as carefully as earned money?"),
]


def bias_checklist(answers):
    """answers: dict key -> True (checked / safe) or False (at risk).
    Returns risk score and the unchecked items."""
    unchecked = [k for k, _ in CHECKLIST if not answers.get(k, False)]
    return {"checked": len(CHECKLIST) - len(unchecked),
            "of": len(CHECKLIST),
            "risk": "LOW" if len(unchecked) <= 3 else
                    "MEDIUM" if len(unchecked) <= 7 else "HIGH",
            "unchecked_biases": unchecked}


# ---------------------------------------------------------------- CLI
def run_tests():
    ok = []

    def check(name, cond):
        ok.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    post = bayes_base_rate(0.001, 0.99, 0.01)
    check("base rate: positive test still unlikely (~0.09)",
          abs(post - 0.0902) < 0.005)
    check("base rate: certain test + common condition -> ~1",
          abs(bayes_base_rate(0.5, 1.0, 0.0) - 1.0) < 1e-9)
    c = conjunction_check(0.6, 0.3)
    check("conjunction: joint <= min(P(A),P(B))",
          c["max_possible_joint"] == 0.3 and c["joint_if_independent"] == 0.18)
    s = small_numbers_sim()
    small_w = s["small_95pct_range"][1] - s["small_95pct_range"][0]
    large_w = s["large_95pct_range"][1] - s["large_95pct_range"][0]
    check("small numbers: tiny sample swings far wider than large",
          small_w > 10 * large_w)
    v = survivorship_odds()
    check("survivorship: ~5% of 1000 survive", 30 <= v["survivors"] <= 70)
    e = exponential_days()
    check("lily pond: half-covered day 47, full day 48",
          e["day_half_covered"] == 47 and e["day_fully_covered"] == 48)
    r = regression_to_mean(190, 100, 0.5)
    check("regression to mean: 190 -> expected 145",
          r["expected_next_measurement"] == 145.0)
    j = jackpot_demo()
    check("jackpot EV < small-game EV",
          j["mega_jackpot"]["expected_value"] < j["small_game"]["expected_value"])
    p = reference_class_estimate(6)
    check("planning fallacy: 6 months -> 12 reference-class",
          p["reference_class_estimate"] == 12.0)
    q = crt_quiz([0.05, 5, 47])
    check("CRT: all three correct answers score 3/3", q["score"] == 3)
    q2 = crt_quiz([0.10, 100, 24])
    check("CRT: all three intuitive traps score 0/3", q2["score"] == 0)
    full = bias_checklist({k: True for k, _ in CHECKLIST})
    check("checklist: all checked -> LOW risk",
          full["risk"] == "LOW" and full["checked"] == 16)
    none = bias_checklist({})
    check("checklist: none checked -> HIGH risk, 16 unchecked",
          none["risk"] == "HIGH" and len(none["unchecked_biases"]) == 16)
    print()
    failed = [n for n, c_ in ok if not c_]
    print(f"{len(ok) - len(failed)}/{len(ok)} tests passed")
    if failed:
        print("FAILED:", failed)
        return 1
    print("ALL TESTS PASSED")
    return 0


def run_demo():
    print("== base rate (ch 28) ==")
    print(json.dumps(base_rate_demo(), indent=2, ensure_ascii=False))
    print("\n== conjunction (ch 41) ==")
    print(json.dumps(conjunction_check(0.6, 0.3), indent=2))
    print("\n== small numbers (ch 61) ==")
    print(json.dumps(small_numbers_sim(), indent=2))
    print("\n== survivorship (ch 1) ==")
    print(json.dumps(survivorship_odds(), indent=2))
    print("\n== lily pond (ch 34/63) ==")
    print(json.dumps(exponential_days(), indent=2))
    print("\n== regression to mean (ch 19) ==")
    print(json.dumps(regression_to_mean(190, 100, 0.5), indent=2))
    print("\n== jackpot vs small game (ch 26) ==")
    print(json.dumps(jackpot_demo(), indent=2, ensure_ascii=False))
    print("\n== planning fallacy (ch 91) ==")
    print(json.dumps(reference_class_estimate(6), indent=2))
    print("\n== CRT (ch 63): intuitive answers ==")
    print(json.dumps(crt_quiz([0.10, 100, 24]), indent=2))
    print("\n== bias checklist: nothing checked ==")
    print(json.dumps(bias_checklist({}), indent=2))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Dobelli bias demos + checklist")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.test:
        sys.exit(run_tests())
    sys.exit(run_demo())
