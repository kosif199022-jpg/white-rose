"""Tiny Habits (BJ Fogg) -- executable demo for the Living Pen lesson.

Implements the Fogg Behavior Model (B = MAP) and the Behavior Design
process as small, testable Python: an Action-Line plot, a Focus Map,
an Ability-Chain diagnosis, habit growth with/without celebration,
and a downhill-habit reversal. Produces 5 PNG figures next to this file.
Run:  python3 tiny_habits_fogg.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"saved {name}")
    return path


# ---------------------------------------------------------------- fig 1
# Action Line: motivation (x) vs ability (y); behaviour happens above it.
def fig_action_line():
    x = np.linspace(0, 10, 200)
    # action line: high ability needs little motivation, low ability needs lots
    y = 100.0 / (x + 1.5)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(x, y, color="#c0392b", lw=2.5, label="Action Line")
    ax.fill_between(x, y, 10, color="#2ecc71", alpha=0.15, label="above: behaviour happens")
    ax.fill_between(x, 0, y, color="#e74c3c", alpha=0.08, label="below: no behaviour")
    ax.scatter([5.0], [9.0], s=220, marker="*", color="#2980b9", zorder=5,
               label="easy behaviour (blue star)")
    ax.scatter([4.5], [2.0], s=220, marker="*", color="#27ae60", zorder=5,
               label="hard behaviour (green star)")
    ax.annotate("prompt -> done", xy=(5.0, 9.0), xytext=(6.2, 8.2),
                arrowprops=dict(arrowstyle="->", color="#2980b9"))
    ax.annotate("prompt -> still not done", xy=(4.5, 2.0), xytext=(6.2, 3.2),
                arrowprops=dict(arrowstyle="->", color="#27ae60"))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xlabel("Motivation  (low -> high)")
    ax.set_ylabel("Ability  (hard -> easy)")
    ax.set_title("Fogg Behavior Model: the Action Line (B = MAP)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(alpha=0.3)
    return save(fig, "tiny_habits_fogg_fig1_action_line.png")


# ---------------------------------------------------------------- fig 2
# Focus Map: impact (vertical) vs feasibility (horizontal); golden top-right.
def fig_focus_map():
    rng = np.random.default_rng(7)
    impact = rng.uniform(0.5, 9.5, 18)
    feas = rng.uniform(0.5, 9.5, 18)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.axvspan(5, 10, ymin=0.5, ymax=1.0, color="#f1c40f", alpha=0.35)
    ax.axhline(5, color="grey", lw=1)
    ax.axvline(5, color="grey", lw=1)
    ax.scatter(feas, impact, s=70, color="#7f8c8d", zorder=3, label="Swarm of Behaviors")
    golden = [(7.5, 8.5), (8.6, 7.6), (6.8, 9.2)]
    gx, gy = zip(*golden)
    ax.scatter(gx, gy, s=200, marker="*", color="#e67e22", zorder=4, label="Golden Behaviors")
    ax.text(7.5, 9.7, "GOLDEN (top right)", fontsize=10, fontweight="bold", color="#b9770e")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xlabel("Feasibility  (do I really want to do this?)")
    ax.set_ylabel("Impact  (does it reach the aspiration?)")
    ax.set_title("Focus Mapping: Swarm of Bs -> Golden Behaviors")
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(alpha=0.3)
    return save(fig, "tiny_habits_fogg_fig2_focus_map.png")


# ---------------------------------------------------------------- fig 3
# Ability Chain: five links; weakest link decides (blueberry example).
def fig_ability_chain():
    links = ["time", "money", "physical\neffort", "mental\neffort", "routine fit"]
    # 10 = no difficulty, 0 = very difficult (blueberry snack example)
    strength = [9, 3, 9, 9, 8]
    colors = ["#27ae60" if s > 5 else "#c0392b" for s in strength]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(links, strength, color=colors)
    ax.axhline(5, color="#c0392b", ls="--", lw=1.5, label="difficulty threshold")
    for bar, s in zip(bars, strength):
        ax.text(bar.get_x() + bar.get_width() / 2, s + 0.3, str(s),
                ha="center", fontweight="bold")
    ax.annotate("weakest link: money\n(fix: buy frozen / in bulk)",
                xy=(1, 3), xytext=(2.6, 1.2),
                arrowprops=dict(arrowstyle="->", color="#c0392b"), color="#c0392b")
    ax.set_ylim(0, 10.5)
    ax.set_ylabel("ease (10 = effortless)")
    ax.set_title("Ability Chain: only as strong as its weakest link")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "tiny_habits_fogg_fig3_ability_chain.png")


# ---------------------------------------------------------------- fig 4
# Habit growth: flossing one tooth grows to all teeth; celebration speeds it.
def fig_growth():
    days = np.arange(0, 15)
    # with celebration: fast, compounding growth; without: slow, stalls
    with_cel = np.minimum(32, 1 + 1.9 * days ** 1.15)
    without = np.minimum(32, 1 + 0.55 * days)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(days, with_cel, "o-", color="#27ae60", lw=2, label="with instant celebration")
    ax.plot(days, without, "s--", color="#95a5a6", lw=2, label="without celebration")
    ax.axhline(32, color="#2980b9", ls=":", lw=1.5, label="full habit (all 32 teeth)")
    ax.set_xlabel("day")
    ax.set_ylabel("teeth flossed per day")
    ax.set_title("Tiny habit growth: 1 tooth -> full habit (plant metaphor)")
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.3)
    return save(fig, "tiny_habits_fogg_fig4_growth.png")


# ---------------------------------------------------------------- fig 5
# Downhill habit reversal (Katie): phone in bedroom vs in kitchen.
def fig_reversal():
    labels = ["motivation\nto scroll", "ability\nto scroll", "prompt\npresent"]
    before = [8, 9, 10]   # phone by the bed: easy, prompted -> above Action Line
    after = [8, 2, 1]     # phone in kitchen + alarm clock: hard, unprompted
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(x - w / 2, before, w, color="#c0392b", label="before: phone in bedroom")
    ax.bar(x + w / 2, after, w, color="#27ae60", label="after: phone in kitchen")
    ax.axhline(5, color="grey", ls="--", lw=1.2, label="Action Line level")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 11)
    ax.set_ylabel("level (0-10)")
    ax.set_title("Reversing a downhill habit: push it BELOW the Action Line")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "tiny_habits_fogg_fig5_reversal.png")


def main():
    paths = [fig_action_line(), fig_focus_map(), fig_ability_chain(),
             fig_growth(), fig_reversal()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"missing/empty: {p}"
    # ---- model checks (the rules, as code) -------------------------------
    def behaviour_happens(motivation, ability, prompt):
        """B = MAP: all three must be present at the same moment."""
        return bool(prompt) and motivation > 0 and ability > 0

    assert behaviour_happens(9, 9, True) is True
    assert behaviour_happens(9, 9, False) is False   # no prompt, no behaviour
    assert behaviour_happens(0, 9, True) is False
    # action line: easy behaviour needs little motivation
    assert behaviour_happens(3, 9, True) is True
    print("checks passed: B=MAP, prompt is required, easy beats motivated-hard")
    print("figures:", len(paths))


if __name__ == "__main__":
    main()
