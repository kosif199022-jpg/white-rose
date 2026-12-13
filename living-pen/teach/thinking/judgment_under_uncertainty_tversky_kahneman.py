"""Judgment Under Uncertainty demo — companion code for the Living Pen lesson on
Tversky & Kahneman, "Judgment Under Uncertainty: Heuristics and Biases"
(Science, 1974, vol. 185, pp. 1124-1131).

Original code written from scratch for this lesson. It turns the paper's
experiments into executable decision procedures and reproduces their numbers:

1. Base rates (engineers/lawyers): Bayes' rule vs. the representativeness
   shortcut that ignores priors. Paper: odds ratio should be (.7/.3)^2 = 5.44,
   subjects gave essentially the same judgment in both conditions.
2. Sample size (hospitals): P(more than 60% boys in a day) for n=15 vs n=45.
   Paper: 21 of 95 students chose each hospital; correct answer is the small one.
3. Anchoring (wheel of fortune): median estimates 25 vs 45 for anchors 10 vs 65;
   multiplication 1x2x...x8 median 512 vs 8x7x...x1 median 2250, correct 40320.
4. Conjunctive vs disjunctive events (Bar-Hillel): 0.9^7 = 0.48 < 0.50 simple
   < 1 - 0.9^7 = 0.52; subjects bet on the less likely event in both comparisons.
5. Regression to the mean + calibration: extreme first measurements move back
   toward the mean on re-measurement; stated 98% intervals miss ~30% of truths.

Run:  python3 judgment_under_uncertainty_tversky_kahneman.py
Writes 5 PNG figures next to this file and prints the reproduced numbers.
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1974)


# ---------------------------------------------------------------- procedures
def bayes_posterior(prior_engineer, likelihood_ratio):
    """Posterior odds for engineer vs lawyer from prior odds x likelihood ratio.

    likelihood_ratio = P(description | engineer) / P(description | lawyer).
    With an uninformative description the ratio is 1 and the posterior
    equals the prior — the paper's 'Dick' case.
    """
    prior_odds = prior_engineer / (1.0 - prior_engineer)
    post_odds = prior_odds * likelihood_ratio
    return post_odds / (1.0 + post_odds)


def prob_more_than_60pct_boys(n, p_boy=0.5):
    """P(more than 60% boys in one day) for a hospital with n births a day."""
    from math import comb
    k_min = int(math.floor(0.6 * n)) + 1
    return sum(comb(n, k) * p_boy ** k * (1 - p_boy) ** (n - k)
               for k in range(k_min, n + 1))


def conjunctive_prob(p_stage, n_stages):
    """P(all stages succeed) — the chain structure of a plan."""
    return p_stage ** n_stages


def disjunctive_prob(p_stage, n_stages):
    """P(at least one of n components fails / succeeds) — the funnel structure."""
    return 1.0 - (1.0 - p_stage) ** n_stages


def regression_prediction(x_first, mean, correlation):
    """Best (regressed) prediction of a second measurement from the first.

    E[Y | X = x] = mean + correlation * (x - mean). Extreme first scores
    predict less extreme second scores — the flight-instructor effect.
    """
    return mean + correlation * (x_first - mean)


def widen_interval(low, high, factor=1.5):
    """Counter anchoring in confidence intervals: widen around the midpoint."""
    mid = 0.5 * (low + high)
    half = 0.5 * (high - low) * factor
    return mid - half, mid + half


# ---------------------------------------------------------------- self-tests
def self_test():
    # Paper's numbers, reproduced exactly.
    assert abs((0.7 / 0.3) ** 2 - 5.44) < 0.01
    assert abs(bayes_posterior(0.7, 1.0) - 0.7) < 1e-9      # Dick: no info -> prior
    assert abs(bayes_posterior(0.3, 1.0) - 0.3) < 1e-9
    assert abs(math.factorial(8) - 40320) < 1e-9
    assert abs(conjunctive_prob(0.9, 7) - 0.4782969) < 1e-6
    assert abs(disjunctive_prob(0.1, 7) - 0.5217031) < 1e-6
    assert abs(prob_more_than_60pct_boys(15) - prob_more_than_60pct_boys(45)) > 0.05
    assert prob_more_than_60pct_boys(15) > prob_more_than_60pct_boys(45)
    assert abs(regression_prediction(90, 70, 0.5) - 80.0) < 1e-9
    # Committee combinatorics from the paper: C(10,2) = C(10,8) = 45.
    assert math.comb(10, 2) == 45 and math.comb(10, 8) == 45
    print("self-test: 10/10 checks passed")


# ---------------------------------------------------------------- figures
def fig_base_rates(path):
    priors = [0.3, 0.7]
    labels = ["30 engineers / 70 lawyers", "70 engineers / 30 lawyers"]
    bayes = [bayes_posterior(p, 1.0) for p in priors]
    intuitive = [0.5, 0.5]  # subjects judged ~.5 in both conditions (Dick case)
    x = np.arange(2)
    plt.figure(figsize=(7, 4.5))
    plt.bar(x - 0.18, bayes, 0.36, label="Bayes (correct)")
    plt.bar(x + 0.18, intuitive, 0.36, label="Intuitive judgment (paper)")
    plt.xticks(x, labels)
    plt.ylabel("P(engineer | uninformative description)")
    plt.ylim(0, 1)
    plt.title("Base-rate neglect: the prior should move the answer, it does not")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_sample_size(path):
    ns = np.arange(5, 101)
    ps = [prob_more_than_60pct_boys(int(n)) for n in ns]
    plt.figure(figsize=(7, 4.5))
    plt.plot(ns, ps)
    plt.scatter([15, 45],
                [prob_more_than_60pct_boys(15), prob_more_than_60pct_boys(45)],
                zorder=5)
    plt.annotate("small hospital n=15", (15, prob_more_than_60pct_boys(15)),
                 textcoords="offset points", xytext=(8, 8))
    plt.annotate("large hospital n=45", (45, prob_more_than_60pct_boys(45)),
                 textcoords="offset points", xytext=(8, -18))
    plt.xlabel("births per day (sample size n)")
    plt.ylabel("P(more than 60% boys in a day)")
    plt.title("Sample size matters: small samples stray from 50% far more often")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_anchoring(path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.5))
    ax1.bar(["anchor 10", "anchor 65"], [25, 45], width=0.5)
    ax1.set_ylabel("median estimate: % of African countries in the UN")
    ax1.set_ylim(0, 60)
    ax1.set_title("Wheel of fortune anchor")
    for i, v in enumerate([25, 45]):
        ax1.text(i, v + 1.5, str(v), ha="center")
    ax2.bar(["1x2x...x8\nmedian 512", "8x7x...x1\nmedian 2250", "correct\n40320"],
            [512, 2250, 40320], width=0.5)
    ax2.set_yscale("log")
    ax2.set_ylabel("estimated product (log scale)")
    ax2.set_title("Partial-product anchor")
    for i, v in enumerate([512, 2250, 40320]):
        ax2.text(i, v * 1.15, f"{v:,}", ha="center")
    fig.suptitle("Anchoring: the starting point drags the answer toward itself")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def fig_conjunctive(path):
    stages = np.arange(1, 11)
    conj = [conjunctive_prob(0.9, int(n)) for n in stages]
    disj_fail = [disjunctive_prob(0.05, int(n)) for n in stages]
    plt.figure(figsize=(7, 4.5))
    plt.plot(stages, conj, marker="o", label="plan succeeds: 0.9^n stages")
    plt.plot(stages, disj_fail, marker="s",
             label="system fails: 1-(0.95)^n, 5% per component")
    plt.axhline(0.5, color="gray", linestyle="--")
    plt.xlabel("number of stages / components")
    plt.ylabel("probability")
    plt.ylim(0, 1)
    plt.title("Conjunctions shrink, disjunctions grow — anchoring hides both")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_regression(path):
    # Simulate: first measurement extreme, second regresses toward the mean.
    mean, sd, corr = 70.0, 10.0, 0.6
    z1 = rng.standard_normal(400)
    z2 = rng.standard_normal(400)
    x = mean + sd * z1
    y = mean + sd * (corr * z1 + math.sqrt(1 - corr ** 2) * z2)
    top = x > mean + 1.5 * sd
    plt.figure(figsize=(7, 4.5))
    plt.scatter(x, y, s=12, alpha=0.5, label="all cases")
    plt.scatter(x[top], y[top], s=20, label="top 1.5 SD on first test")
    plt.axvline(mean + 1.5 * sd, color="gray", linestyle="--")
    plt.axhline(y[top].mean(), color="red", linestyle="--",
                label=f"their 2nd-test mean: {y[top].mean():.1f}")
    plt.plot([40, 100], [40, 100], color="black", linewidth=0.8)
    plt.xlabel("first measurement")
    plt.ylabel("second measurement")
    plt.title("Regression to the mean: extremes fall back even with no treatment")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()
    return float(y[top].mean())


def main():
    self_test()
    figs = {
        "judgment_under_uncertainty_fig1_base_rates.png": fig_base_rates,
        "judgment_under_uncertainty_fig2_sample_size.png": fig_sample_size,
        "judgment_under_uncertainty_fig3_anchoring.png": fig_anchoring,
        "judgment_under_uncertainty_fig4_conjunctive.png": fig_conjunctive,
        "judgment_under_uncertainty_fig5_regression.png": fig_regression,
    }
    reg_mean = None
    for name, fn in figs.items():
        out = fn(os.path.join(HERE, name))
        if name.endswith("regression.png"):
            reg_mean = out
        print(f"wrote {name}")
    print(f"(2nd-test mean of top group: {reg_mean:.1f})")
    print()
    print("Reproduced numbers from the paper:")
    print(f"  Bayes odds ratio (70/30 vs 30/70 priors): {(0.7/0.3)**2:.2f} (paper 5.44)")
    print(f"  P(>60% boys), n=15: {prob_more_than_60pct_boys(15):.3f}  "
          f"n=45: {prob_more_than_60pct_boys(45):.3f}")
    print(f"  8! = {math.factorial(8)} (paper medians 512 ascending, 2250 descending)")
    print(f"  conjunctive 0.9^7 = {conjunctive_prob(0.9, 7):.3f} (paper .48); "
          f"disjunctive 1-0.9^7 = {disjunctive_prob(0.1, 7):.3f} (paper .52)")
    print(f"  C(10,2) = C(10,8) = {math.comb(10, 2)} (paper medians 70 vs 20)")


if __name__ == "__main__":
    main()
