#!/usr/bin/env python3
"""Art of Strategy (Dixit & Nalebuff) — executable demo for the Living Pen.

Implements, with the book's own numbers:
  1. Prisoners' dilemma payoff matrix (Rainbows End vs B. B. Lean shirts).
  2. Penalty-kick mixed strategy (kicker 38.3% L / 61.7% R, success 79.6%).
  3. Bay Bridge congestion: equilibrium (4000 cars, 40 min) vs optimum (2000, 30 min).
  4. PITS airline screening profits (perfect discrimination vs screening).
  5. Rubinstein bargaining split vs discount factor delta.

Writes 5 PNG figures next to this file and prints the computed results.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def fig1_prisoners_dilemma():
    """Shirt-price dilemma: 80/80 -> 72k each; 70/70 -> 70k each;
    unilateral cut to 70 -> 110k vs 24k. Dominant strategy: cut; Nash: 70/70."""
    prices = ["$80", "$70"]
    # payoffs[RE price][BB price] = (RE profit, BB profit) in $1000
    payoffs = [[(72, 72), (24, 110)], [(110, 24), (70, 70)]]
    fig, ax = plt.subplots(figsize=(6.5, 5.0))
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xticks([0.5, 1.5])
    ax.set_xticklabels(["BB: $80", "BB: $70"])
    ax.set_yticks([0.5, 1.5])
    ax.set_yticklabels(["RE: $70", "RE: $80"])
    ax.set_title("Prisoners' Dilemma: shirt prices (profits, $1000)")
    for i, re_p in enumerate(prices):
        for j, bb_p in enumerate(prices):
            x, y = j + 0.5, 1 - i + 0.5
            re, bb = payoffs[i][j]
            nash = (re_p == "$70" and bb_p == "$70")
            coop = (re_p == "$80" and bb_p == "$80")
            color = "#ffe0e0" if nash else ("#e0ffe0" if coop else "#f2f2f2")
            ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, facecolor=color, edgecolor="black"))
            ax.text(x, y + 0.15, f"RE {re}k", ha="center", fontsize=12)
            ax.text(x, y - 0.18, f"BB {bb}k", ha="center", fontsize=12)
    ax.text(1.0, -0.18, "Nash: both cut to $70 (70k each) -- worse than 80/80 (72k each)",
            ha="center", fontsize=9)
    ax.set_aspect("equal")
    path = os.path.join(HERE, "art_of_strategy_fig1_pd.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("fig1: Nash (70,70) -> 70k each; cooperative (80,80) -> 72k each")
    return path


def fig2_penalty_kicks():
    """Kicker mixes L 38.3% / R 61.7%, success 79.6%; goalie L 41.7% / R 58.3%."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.2))
    labels = ["Left", "Right"]
    kicker = [38.3, 61.7]
    goalie = [41.7, 58.3]
    ax1.bar(labels, kicker, color=["#4a7ebb", "#c0504d"])
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("mix %")
    ax1.set_title("Kicker mix (success 79.6%)")
    for i, v in enumerate(kicker):
        ax1.text(i, v + 2, f"{v}%", ha="center")
    ax2.bar(labels, goalie, color=["#4a7ebb", "#c0504d"])
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("mix %")
    ax2.set_title("Goalie mix")
    for i, v in enumerate(goalie):
        ax2.text(i, v + 2, f"{v}%", ha="center")
    fig.suptitle("Penalty kicks: mixed-strategy Nash equilibrium")
    path = os.path.join(HERE, "art_of_strategy_fig2_penalty.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("fig2: kicker L 38.3% / R 61.7%, success 79.6%; goalie L 41.7% / R 58.3%")
    return path


def fig3_bay_bridge():
    """Bridge time = 20 + 10 min per 2000 cars; BART = 40 min flat.
    Equilibrium: 4000 cars, 40 min. Optimum: 2000 cars, 30 min, saves 20,000 min."""
    cars = np.linspace(0, 10000, 200)
    bridge = 20 + 10 * cars / 2000
    bart = np.full_like(cars, 40.0)
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.plot(cars, bridge, label="Bay Bridge time")
    ax.plot(cars, bart, label="BART time (40 min)")
    ax.plot([4000], [40], "ro", label="Equilibrium: 4000 cars, 40 min")
    ax.plot([2000], [30], "go", label="Optimum: 2000 cars, 30 min")
    ax.fill_between(cars, bridge, 40, where=(cars <= 4000), alpha=0.15)
    ax.set_xlabel("cars on the bridge per hour")
    ax.set_ylabel("travel time (minutes)")
    ax.set_title("Bay Bridge congestion: equilibrium vs social optimum")
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    path = os.path.join(HERE, "art_of_strategy_fig3_bridge.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    saved = 2000 * 10  # 2000 bridge users save 10 min each
    print(f"fig3: equilibrium 4000 cars/40 min; optimum 2000 cars/30 min; saves {saved} person-minutes")
    return path


def fig4_pits_airline():
    """PITS profits per 100 passengers: perfect discrimination 7300,
    screening (first 215 / economy 140) 4750; business-only at 50% mix 7500."""
    labels = ["Perfect\n discrimination", "Screening\n(215 / 140)", "Business only\n(50% mix)"]
    profits = [7300, 4750, 7500]
    fig, ax = plt.subplots(figsize=(7, 4.6))
    bars = ax.bar(labels, profits, color=["#4a7ebb", "#c0504d", "#9bbb59"])
    ax.set_ylabel("profit per 100 passengers ($)")
    ax.set_title("PITS airline: screening costs profit (IC constraint)")
    for b, v in zip(bars, profits):
        ax.text(b.get_x() + b.get_width() / 2, v + 150, f"${v}", ha="center")
    ax.set_ylim(0, 8500)
    path = os.path.join(HERE, "art_of_strategy_fig4_pits.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("fig4: perfect 7300; screening 4750 (sacrifice 2550 = 85 x 30); business-only 7500")
    return path


def fig5_rubinstein():
    """Rubinstein: first proposer gets 1/(1+delta). delta -> 1 gives 50:50;
    delta = 0.5 gives 2:1; delta = 0 gives everything (ultimatum)."""
    delta = np.linspace(0.01, 1.0, 200)
    proposer = 1.0 / (1.0 + delta)
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.plot(delta, proposer, label="first proposer's share = 1/(1+delta)")
    ax.plot(delta, 1 - proposer, label="responder's share", linestyle="--")
    ax.plot([0.5], [1 / 1.5], "ro", label="delta=0.5 -> 2:1 split")
    ax.plot([1.0], [0.5], "go", label="delta=1 -> 50:50")
    ax.set_xlabel("discount factor delta (patience)")
    ax.set_ylabel("share of the pie")
    ax.set_title("Rubinstein bargaining: the patient side wins")
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    path = os.path.join(HERE, "art_of_strategy_fig5_rubinstein.png")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("fig5: delta=1 -> 0.50/0.50; delta=0.5 -> 0.667/0.333; delta=0 -> 1.00/0.00")
    return path


def main():
    paths = [
        fig1_prisoners_dilemma(),
        fig2_penalty_kicks(),
        fig3_bay_bridge(),
        fig4_pits_airline(),
        fig5_rubinstein(),
    ]
    for p in paths:
        size = os.path.getsize(p)
        print(f"wrote {os.path.basename(p)} ({size} bytes)")
    print("OK: 5 figures written, exit 0")


if __name__ == "__main__":
    main()
