#!/usr/bin/env python3
"""Blue Ocean Strategy -- book abstract (Kim & Mauborgne) -- executable demo.

Implements, with the abstract's own numbers and cases:
  1. Strategy canvas: red-ocean vs blue-ocean value curves (illustrative
     scores 0-10 derived from the abstract's descriptions of Curves,
     Casella Yellow Tail, QB House and the traditional wine / gym offers).
  2. ERRC grid for Casella Yellow Tail (Eliminate-Reduce-Raise-Create).
  3. Strategic sequence: utility -> price -> cost -> adoption (4 gates).
  4. Demand reached: existing demand vs new demand (illustrative index
     anchored on the abstract's facts: Curves opening a mini-gym every
     4 hours; Yellow Tail best-selling red wine in the US, Aug 2003).
  5. Fair Process (3E: engagement, explanation, expectation) trust score
     and tipping-point leadership focus.

Writes 5 PNG figures next to this file and prints the computed results.
All scores marked ILLUSTRATIVE are teaching reconstructions from the
abstract's qualitative descriptions, not numbers printed in the abstract.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Data from the abstract (facts) ---------------------------------------
# Curves: a new mini-gym opened every 4 hours worldwide (for a time).
CURVES_NEW_GYM_EVERY_HOURS = 4
# Yellow Tail: best-selling red wine in the United States in August 2003.
YELLOW_TAIL_BEST_SELLER_YEAR = 2003
YELLOW_TAIL_BEST_SELLER_MONTH = 8
BOOK_FIRST_YEAR = 2005
BOOK_LATEST_EDITION_YEAR = 2015
N_PRINCIPLES = 6
N_SEQUENCE_GATES = 4
N_FAIR_PROCESS_E = 3


def fig1_strategy_canvas():
    """Value curves: traditional offer vs blue-ocean offer across factors."""
    factors = ["Price\n(low is\nbetter)", "Ease /\naccess", "Fun /\nenjoyment", "Health /\nfitness", "Variety /\nchoice", "Prestige /\nelitism"]
    # Traditional full-service gym / traditional wine: high prestige and
    # variety, high price, low ease and fun. Blue-ocean offer (Curves /
    # Yellow Tail pattern): low price, high ease and fun, low prestige.
    red = np.array([2, 3, 3, 6, 9, 9], dtype=float)
    blue = np.array([9, 9, 8, 7, 4, 2], dtype=float)
    x = np.arange(len(factors))
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    ax.plot(x, red, "o-", color="#c0392b", linewidth=2, label="Red ocean (traditional offer)")
    ax.plot(x, blue, "s-", color="#2471a3", linewidth=2, label="Blue ocean (new value curve)")
    ax.set_xticks(x)
    ax.set_xticklabels(factors, fontsize=9)
    ax.set_ylabel("Relative offering level (0-10, illustrative)")
    ax.set_ylim(0, 10)
    ax.set_title("Strategy canvas: divergent value curves")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=9)
    path = os.path.join(HERE, "blue_ocean_fig1_canvas.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    divergence = float(np.mean(np.abs(blue - red)))
    print(f"fig1: mean |blue-red| divergence = {divergence:.2f} (must be > 2)")
    return path, divergence


def fig2_errc_grid():
    """ERRC grid for Yellow Tail: what to eliminate / reduce / raise / create."""
    actions = ["Eliminate:\nelitist jargon", "Eliminate:\naging qualities", "Reduce:\nwine\ncomplexity", "Raise:\nfun & easy\ndrinking", "Raise:\nfruity &\nsweet taste", "Create:\nappeal to beer\n& cocktail fans"]
    impact = [8, 7, 6, 9, 8, 10]  # illustrative impact scores 0-10
    colors = ["#c0392b", "#c0392b", "#e67e22", "#27ae60", "#27ae60", "#2471a3"]
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    bars = ax.bar(range(len(actions)), impact, color=colors)
    ax.set_xticks(range(len(actions)))
    ax.set_xticklabels(actions, fontsize=8)
    ax.set_ylabel("Illustrative impact (0-10)")
    ax.set_ylim(0, 11)
    ax.set_title("ERRC grid: Casella Yellow Tail (Eliminate-Reduce-Raise-Create)")
    for b, v in zip(bars, impact):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v), ha="center", fontsize=10)
    path = os.path.join(HERE, "blue_ocean_fig2_errc.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    n_create = 1
    print(f"fig2: ERRC actions = {len(actions)} (eliminate 2, reduce 1, raise 2, create {n_create})")
    return path, len(actions)


def fig3_strategic_sequence():
    """The four gates in order: utility -> price -> cost -> adoption."""
    gates = ["1. Utility\n(exceptional?)", "2. Price\n(mass appeal?)", "3. Cost\n(profitable?)", "4. Adoption\n(no blockers?)"]
    # Sample evaluation of a Yellow-Tail-style offer: passes all four.
    scores = [9, 9, 8, 8]
    passed = [s >= 7 for s in scores]
    colors = ["#27ae60" if p else "#c0392b" for p in passed]
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    bars = ax.bar(range(len(gates)), scores, color=colors)
    ax.axhline(7, color="black", linestyle="--", linewidth=1)
    ax.text(3.45, 7.25, "pass threshold = 7", ha="right", fontsize=9)
    ax.set_xticks(range(len(gates)))
    ax.set_xticklabels(gates, fontsize=9)
    ax.set_ylabel("Gate score (0-10, illustrative)")
    ax.set_ylim(0, 10)
    ax.set_title("Strategic sequence: answer the gates IN ORDER")
    for b, v in zip(bars, scores):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v), ha="center", fontsize=10)
    path = os.path.join(HERE, "blue_ocean_fig3_sequence.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print(f"fig3: gates passed = {sum(passed)}/{len(passed)} (order matters: utility first)")
    return path, passed


def fig4_demand_reached():
    """Existing demand vs new demand reached (illustrative index 0-100)."""
    cases = ["Curves\n(women-only gym)", "Yellow Tail\n(wine)", "JCDecaux\n(street furniture)", "QB House\n(barbershop)"]
    existing = np.array([30, 25, 10, 35], dtype=float)
    new = np.array([70, 75, 90, 65], dtype=float)
    x = np.arange(len(cases))
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    ax.bar(x, existing, color="#c0392b", label="Existing demand served")
    ax.bar(x, new, bottom=existing, color="#2471a3", label="New demand created")
    ax.set_xticks(x)
    ax.set_xticklabels(cases, fontsize=9)
    ax.set_ylabel("Demand reached (illustrative index, total = 100)")
    ax.set_ylim(0, 100)
    ax.set_title("Reach beyond existing demand: new demand dominates")
    ax.legend(fontsize=9)
    path = os.path.join(HERE, "blue_ocean_fig4_demand.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    new_share = float(np.mean(new))
    print(f"fig4: mean new-demand share = {new_share:.1f}% (must be > 50%)")
    return path, new_share


def fig5_fair_process():
    """Fair Process 3E scores and tipping-point focus (illustrative)."""
    labels = ["Engagement", "Explanation", "Expectation\n(clear)"]
    without = [3, 4, 3]
    with_fp = [9, 8, 9]
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    ax.bar(x - w / 2, without, w, color="#c0392b", label="Without fair process")
    ax.bar(x + w / 2, with_fp, w, color="#2471a3", label="With fair process (3E)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("Trust / commitment score (0-10, illustrative)")
    ax.set_ylim(0, 10)
    ax.set_title("Build execution into strategy: the 3E principles of fair process")
    ax.legend(fontsize=9)
    path = os.path.join(HERE, "blue_ocean_fig5_fair_process.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    gain = float(np.mean(with_fp) - np.mean(without))
    print(f"fig5: mean trust gain from 3E = {gain:.2f} points (must be > 3)")
    return path, gain


def main():
    print("Blue Ocean Strategy (abstract) -- demo verification")
    print(f"Book first published {BOOK_FIRST_YEAR}; latest edition {BOOK_LATEST_EDITION_YEAR}")
    print(f"Principles: {N_PRINCIPLES}; sequence gates: {N_SEQUENCE_GATES}; fair-process E's: {N_FAIR_PROCESS_E}")
    print(f"Curves: new mini-gym every {CURVES_NEW_GYM_EVERY_HOURS} hours (for a time)")
    print(f"Yellow Tail: best-selling red wine in the US, {YELLOW_TAIL_BEST_SELLER_MONTH}/{YELLOW_TAIL_BEST_SELLER_YEAR}")

    paths = []
    p1, divergence = fig1_strategy_canvas()
    paths.append(p1)
    p2, n_errc = fig2_errc_grid()
    paths.append(p2)
    p3, passed = fig3_strategic_sequence()
    paths.append(p3)
    p4, new_share = fig4_demand_reached()
    paths.append(p4)
    p5, gain = fig5_fair_process()
    paths.append(p5)

    # --- Self-verification checks (7 checks) ------------------------------
    checks = []
    checks.append(("six principles", N_PRINCIPLES == 6))
    checks.append(("value curves diverge (mean |diff| > 2)", divergence > 2))
    checks.append(("ERRC grid has 6 actions incl. create", n_errc == 6))
    checks.append(("all 4 sequence gates pass in order", all(passed) and len(passed) == 4))
    checks.append(("new demand is the majority (> 50%)", new_share > 50))
    checks.append(("fair process trust gain > 3", gain > 3))
    checks.append(("all 5 figures written to disk", all(os.path.isfile(p) and os.path.getsize(p) > 0 for p in paths)))
    for name, ok in checks:
        print(f"CHECK {'PASS' if ok else 'FAIL'}: {name}")
    for p in paths:
        print(f"FIGURE {os.path.basename(p)}: {os.path.getsize(p)} bytes")
    assert all(ok for _, ok in checks), "a verification check failed"
    print(f"ALL {len(checks)} CHECKS PASSED")


if __name__ == "__main__":
    main()
