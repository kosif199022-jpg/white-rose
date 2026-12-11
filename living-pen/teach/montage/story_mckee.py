#!/usr/bin/env python3
"""Story (Robert McKee) — Living Pen demo.

Builds a small model story, checks it against five of McKee's rules,
and draws five figures in this folder.

Run:  python3 story_mckee.py
Exit 0 = all checks passed and all figures written.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- model story
# A model story: a journalist (Mara) discovers her newspaper is owned by
# the smuggler she investigates. Value tracked: love/trust.
SCENES = [
    # (scene, act, value, charge at open, charge at close)
    ("Ordinary day", 1, "trust", -1, +1),
    ("Anonymous tip", 1, "trust", +1, -1),   # inciting incident
    ("First lead", 1, "trust", -1, +1),
    ("Act 1 climax: the photo", 1, "trust", +1, -1),
    ("Doubts grow", 2, "trust", -1, +1),
    ("The source lies", 2, "trust", +1, -1),
    ("Mid-act climax: the ledger", 2, "trust", -1, +1),
    ("Betrayal by her editor", 2, "trust", +1, -1),
    ("Penultimate: the offer", 2, "trust", -1, +1),
    ("Crisis: publish or protect", 3, "trust", +1, -1),
    ("Climax: the front page", 3, "trust", -1, +1),
    ("Resolution: the empty office", 3, "trust", -1, +1),
]
INCITING_INDEX = 1            # scene 2 of 12 -> 16.7% of the story
TOTAL_MINUTES = 120
ACT_MINUTES = {1: 30, 2: 70, 3: 20}
NEGATION_LADDER = ["justice", "injustice", "tyranny", "tyranny seen as justice"]
CONTROLLING_IDEA = "Justice triumphs because the protagonist risks everything to tell the truth."
CONTROLLING_VALUE = "justice"
CONTROLLING_CAUSE = "risks everything to tell the truth"

# ------------------------------------------------------------------- checks
def check_value_turns():
    bad = [s for s in SCENES if s[3] == s[4]]
    return bad

def check_inciting():
    pos = (INCITING_INDEX + 1) / len(SCENES) * 100
    return pos, pos <= 25

def check_acts():
    total = sum(ACT_MINUTES.values())
    shares = {a: round(m / total * 100, 1) for a, m in ACT_MINUTES.items()}
    ok = len(ACT_MINUTES) >= 3 and shares[1] <= 30 and shares[2] >= 50
    return shares, ok

def check_negation():
    return len(NEGATION_LADDER) >= 4

def check_controlling_idea():
    words = CONTROLLING_IDEA.split()
    one_sentence = CONTROLLING_IDEA.count(".") == 1
    has_value = CONTROLLING_VALUE in CONTROLLING_IDEA.lower()
    has_cause = "because" in CONTROLLING_IDEA.lower()
    return one_sentence and has_value and has_cause, len(words)

# ------------------------------------------------------------------ figures
def fig_triangle(path):
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.set_title("McKee's Story Triangle", fontsize=13, pad=14)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10.5); ax.axis("off")
    pts = {"Archplot\n(Classical)": (5, 9), "Miniplot": (2, 2), "Antiplot": (8, 2)}
    for label, (x, y) in pts.items():
        ax.plot(x, y, "o", ms=14, color="#7b1e3b")
        if label.startswith("Archplot"):
            # Top-vertex label goes BELOW the apex dot, inside the
            # triangle, so it can never collide with the figure title.
            ax.text(x, y - 0.4, label, ha="center", va="top", fontsize=11, weight="bold")
        else:
            ax.text(x, y + 0.5, label, ha="center", va="bottom", fontsize=11, weight="bold")
    xs = [p[0] for p in pts.values()]; ys = [p[1] for p in pts.values()]
    ax.plot(xs + [xs[0]], ys + [ys[0]], color="#7b1e3b", lw=1.5)
    ax.text(5, 5.6, "closed ending", ha="center", fontsize=9)
    ax.text(3.2, 4.6, "external conflict", ha="center", fontsize=9)
    ax.text(6.8, 4.6, "causality", ha="center", fontsize=9)
    ax.text(5, 0.2, "Master the classical form first.", ha="center", fontsize=10, style="italic")
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

def fig_value_charge(path):
    charges = [s[4] for s in SCENES]
    names = [s[0] for s in SCENES]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.step(range(1, len(SCENES) + 1), charges, where="mid", lw=2, color="#7b1e3b")
    ax.plot(range(1, len(SCENES) + 1), charges, "o", ms=6, color="#7b1e3b")
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_ylim(-1.6, 1.6); ax.set_yticks([-1, 1]); ax.set_yticklabels(["negative", "positive"])
    ax.set_xticks(range(1, len(SCENES) + 1))
    ax.set_xticklabels([f"S{i}" for i in range(1, len(SCENES) + 1)], fontsize=8)
    ax.set_xlabel("Scenes (model story: trust)"); ax.set_ylabel("Value charge")
    ax.set_title("Every scene turns a value: charge of TRUST across 12 scenes", fontsize=11)
    for i, n in enumerate(names, 1):
        if i in (2, 4, 7, 10, 11):
            ax.annotate(n, (i, charges[i - 1]), textcoords="offset points",
                        xytext=(0, 12 if charges[i - 1] > 0 else -18), ha="center", fontsize=7)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

def fig_five_part(path):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    parts = ["Inciting\nIncident", "Progressive\nComplications", "Crisis", "Climax", "Resolution"]
    x = [8, 45, 82, 93, 99]
    ax.plot([0, 100], [0, 0], color="#7b1e3b", lw=2)
    # Top labels staggered on two rows: Climax sits a row higher so it
    # cannot merge with Crisis (left) or Resolution (right).
    top_y = [0.55, 0.55, 0.55, 1.0, 0.55]
    for xi, label, yi in zip(x, parts, top_y):
        ax.plot(xi, 0, "o", ms=12, color="#7b1e3b")
        ax.text(xi, yi, label, ha="center", va="bottom", fontsize=9, weight="bold")
    ax.text(8, -0.55, "within first 25%", ha="center", va="top", fontsize=8)
    ax.text(45, -0.55, "points of no return", ha="center", va="top", fontsize=8)
    ax.text(82, -0.55, "last decision", ha="center", va="top", fontsize=8)
    ax.text(93, -0.55, "irreversible", ha="center", va="top", fontsize=8)
    # "spread of effects" sits a row lower so it cannot merge with
    # "irreversible" beside it.
    ax.text(99, -1.0, "spread of effects", ha="center", va="top", fontsize=8)
    ax.set_xlim(-2, 106); ax.set_ylim(-1.4, 1.45); ax.axis("off")
    ax.set_title("The five-part design on a 120-minute timeline", fontsize=11)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

def fig_negation(path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    steps = ["Positive\njustice", "Contrary\ninjustice", "Contradictory\ntyranny",
             "Negation of the Negation\ntyranny seen as justice"]
    y = [3, 2, 1, 0]
    ax.plot(range(4), y, "-o", ms=10, lw=2, color="#7b1e3b")
    for i, s in enumerate(steps):
        ax.text(i, y[i] + 0.35, s, ha="center", fontsize=9)
    ax.set_xlim(-0.5, 3.5); ax.set_ylim(-0.7, 3.8); ax.axis("off")
    ax.set_title("Antagonism: the Negation of the Negation (Justice)", fontsize=11)
    ax.text(1.5, -0.55, "Stopping at the Contradictory is trivial. Greatness is in the negative side.",
            ha="center", fontsize=9, style="italic")
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

def fig_levels(path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    levels = ["Inner\n(self)", "Personal\n(relationships)", "Extra-personal\n(institutions / world)"]
    # complexity: how many scenes of the model story carry each level
    counts = [9, 11, 8]
    bars = ax.bar(levels, counts, color=["#c9a227", "#7b1e3b", "#2e5e4e"])
    for b, c in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, c + 0.3, f"{c}/12 scenes", ha="center", fontsize=10)
    ax.set_ylim(0, 13); ax.set_ylabel("Scenes carrying the level")
    ax.set_title("Complexity: conflict on all three levels at once", fontsize=11)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

# ---------------------------------------------------------------------- main
def main():
    failures = []

    bad = check_value_turns()
    print(f"[1] Value-turn check: {len(SCENES) - len(bad)}/{len(SCENES)} scenes turn a value")
    if bad:
        failures.append(f"scenes without a turn: {[s[0] for s in bad]}")

    pos, ok = check_inciting()
    print(f"[2] Inciting incident at {pos:.1f}% of the story (<=25% required): {'OK' if ok else 'FAIL'}")
    if not ok:
        failures.append("inciting incident too late")

    shares, ok = check_acts()
    print(f"[3] Act shares {shares}% (3 acts, ~25/58/17): {'OK' if ok else 'FAIL'}")
    if not ok:
        failures.append("act proportions wrong")

    ok = check_negation()
    print(f"[4] Negation ladder: {len(NEGATION_LADDER)} degrees {'OK' if ok else 'FAIL'}")
    if not ok:
        failures.append("negation ladder too short")

    ok, nwords = check_controlling_idea()
    print(f"[5] Controlling idea: one sentence, {nwords} words, value+cause: {'OK' if ok else 'FAIL'}")
    if not ok:
        failures.append("controlling idea malformed")

    figs = [
        ("story_mckee_fig1_triangle.png", fig_triangle),
        ("story_mckee_fig2_value_charge.png", fig_value_charge),
        ("story_mckee_fig3_five_part.png", fig_five_part),
        ("story_mckee_fig4_negation.png", fig_negation),
        ("story_mckee_fig5_levels.png", fig_levels),
    ]
    for name, fn in figs:
        path = os.path.join(HERE, name)
        fn(path)
        size = os.path.getsize(path)
        print(f"figure: {name} ({size} bytes)")
        if size < 1000:
            failures.append(f"figure too small: {name}")

    if failures:
        print("FAILED:", "; ".join(failures))
        return 1
    print(f"All 5 checks passed; {len(figs)} figures written to {HERE}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
