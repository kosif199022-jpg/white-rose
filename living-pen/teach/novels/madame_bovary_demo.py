#!/usr/bin/env python3
"""Madame Bovary — narrative-structure demo (Living Pen, novels track).

Models Flaubert's machinery in runnable code, in our own words:
  1. The longing/reality gap ("bovarysme"): Emma's imagined life vs her
     provincial life, tracked chapter by chapter across the 35 chapters.
  2. Character-arc tracker for Emma, Charles, Leon, Rodolphe and Homais.
  3. The debt spiral: Lheureux's bills compounding until ruin.
  4. The imagery engine: recurring motifs (windows, letters, clothes,
     the blind beggar, arsenic) and where they strike.

No text from the novel is quoted anywhere in this file.
Produces madame_bovary_arc.png next to this script. Exit 0 on success.
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "madame_bovary_arc.png")

# ---------------------------------------------------------------- structure
# 35 chapters: Part I 1-9, Part II 1-15, Part III 1-11.
CHAPTERS = [(p, c) for p, n in ((1, 9), (2, 15), (3, 11)) for c in range(1, n + 1)]
assert len(CHAPTERS) == 35
LABELS = [f"{p}.{c}" for p, c in CHAPTERS]


def part_of(i):
    return CHAPTERS[i][0]


# ---------------------------------------------------------------- 1. the gap
# Longing (0-10) and reality (0-10) per chapter, scored from the plot beats:
# convent dreams -> marriage disappointment -> ball at Vaubyessard (peak
# longing) -> Yonville boredom -> Leon -> Rodolphe -> debt -> ruin.
LONGING = [
    6, 7, 5, 6, 8, 9, 8, 10, 7,      # Part I: convent, wedding, the ball
    6, 7, 8, 8, 9, 9, 10, 9, 8, 7,   # Part II: Yonville, Leon, Rodolphe
    9, 10, 9, 8, 7,                  # Part II end: letters, debts begin
    10, 9, 10, 8, 6, 5, 4, 3, 2, 2, 1,  # Part III: last hopes -> collapse
]
REALITY = [
    4, 4, 5, 4, 3, 3, 4, 3, 4,       # Part I: school, farm, dull marriage
    5, 4, 4, 5, 4, 5, 4, 5, 5, 6,    # Part II: Yonville routine, small joys
    5, 4, 4, 5, 4,                  # Part II end: bills arrive
    3, 3, 2, 3, 2, 2, 1, 1, 1, 1, 1,  # Part III: ruin closes in
]
assert len(LONGING) == 35 and len(REALITY) == 35
GAP = [l - r for l, r in zip(LONGING, REALITY)]


def bovarysme_index(gap):
    """Mean longing-minus-reality gap: the novel's engine in one number."""
    return sum(gap) / len(gap)


# ---------------------------------------------------------------- 2. arcs
# Each arc: (hope, disillusion, agency) per part, 0-10.
ARCS = {
    "Emma":    [(8, 2, 6), (9, 6, 7), (3, 10, 3)],
    "Charles": [(6, 2, 4), (7, 3, 4), (4, 9, 2)],
    "Leon":    [(0, 0, 0), (8, 4, 5), (5, 7, 4)],
    "Rodolphe": [(0, 0, 0), (7, 2, 8), (2, 3, 6)],
    "Homais":  [(5, 1, 6), (6, 1, 7), (9, 0, 9)],
}


def arc_direction(arc):
    """Net change in hope from first active part to last."""
    active = [a for a in arc if a != (0, 0, 0)]
    return active[-1][0] - active[0][0]


# ---------------------------------------------------------------- 3. debt
def debt_spiral(principal=1000.0, rate=0.25, renewals=8):
    """Lheureux's trick: each renewal rolls old bills into a bigger one."""
    balances = [principal]
    for _ in range(renewals):
        balances.append(round(balances[-1] * (1 + rate) + 350, 2))
    return balances


# ---------------------------------------------------------------- 4. motifs
MOTIFS = {
    "window (looking out, longing)": [1, 5, 8, 12, 18, 24, 30, 34],
    "letter (promises, then evidence)": [4, 9, 16, 22, 26, 31, 33],
    "fine clothes / luxury goods": [6, 8, 14, 20, 25, 29, 32],
    "the blind beggar (conscience)": [26, 33, 34],
    "arsenic (the end of dreaming)": [34, 35],
    "the chemist's shop (bourgeois triumph)": [10, 20, 30, 35],
}


def motif_pressure(motifs, n=35):
    """How many motifs strike in each chapter: the noose tightening."""
    pressure = [0] * n
    for hits in motifs.values():
        for h in hits:
            pressure[h - 1] += 1
    return pressure


# ---------------------------------------------------------------- run + figure
def main():
    gap_mean = bovarysme_index(GAP)
    print(f"chapters: {len(CHAPTERS)} (Part I 9, Part II 15, Part III 11)")
    print(f"mean longing-reality gap (bovarysme index): {gap_mean:.2f} / 10")
    print(f"peak gap: {max(GAP)} at chapter {LABELS[GAP.index(max(GAP))]}"
          f" (Part III, the last height of dreaming before the fall)")
    print(f"final gap: {GAP[-1]} (longing collapses with reality)")
    for name, arc in ARCS.items():
        print(f"arc {name:9s} hope {arc[0][0]} -> {arc[-1][0]}"
              f" (net {arc_direction(arc):+d}), disillusion ends {arc[-1][1]}")
    debts = debt_spiral()
    print("debt spiral (francs): " + " -> ".join(f"{d:,.0f}" for d in debts))
    print(f"debt growth x{debts[-1] / debts[0]:.1f} over {len(debts) - 1} renewals")
    pressure = motif_pressure(MOTIFS)
    print(f"motif pressure peaks at chapter {pressure.index(max(pressure)) + 1}"
          f" ({max(pressure)} motifs strike)")
    assert gap_mean > 2.0, "gap should dominate the novel"
    assert debts[-1] > 5 * debts[0], "debt must spiral out of control"
    assert pressure[-1] >= 2, "the ending must be motif-dense"

    x = list(range(1, 36))
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
    fig.suptitle("Madame Bovary — the machinery: longing vs reality, debt, motifs",
                 fontsize=13)
    ax = axes[0]
    ax.plot(x, LONGING, marker="o", ms=3, label="longing (imagined life)")
    ax.plot(x, REALITY, marker="s", ms=3, label="reality (provincial life)")
    ax.fill_between(x, LONGING, REALITY, alpha=0.15)
    ax.axvline(9.5, ls="--", lw=1)
    ax.axvline(24.5, ls="--", lw=1)
    ax.text(5, 10.6, "Part I", ha="center")
    ax.text(17, 10.6, "Part II", ha="center")
    ax.text(30, 10.6, "Part III", ha="center")
    ax.set_ylabel("intensity / 10")
    ax.set_ylim(0, 11.5)
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title("1. The gap: longing above reality until both collapse")

    ax = axes[1]
    ax.plot(range(len(debts)), debts, marker="D", color="#8b0000")
    ax.set_ylabel("francs owed")
    ax.set_title("2. The debt spiral: each renewal rolls old bills into a bigger one")
    ax.grid(alpha=0.3)

    ax = axes[2]
    ax.bar(x, pressure, color="#2f4f4f")
    ax.set_xlabel("chapter (1-9 Part I, 10-24 Part II, 25-35 Part III)")
    ax.set_ylabel("motifs striking")
    ax.set_title("3. Motif pressure: the noose tightens toward the end")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(FIG, dpi=130)
    print(f"figure saved: {FIG}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
