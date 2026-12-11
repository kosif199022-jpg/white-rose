#!/usr/bin/env python3
"""logical_fallacies_downes.py — companion code for the Downes lesson.

Executable procedures distilled from Stephen Downes,
"Guide to the Logical Fallacies" (Scribd doc 6889047, lines 0-3808):
  * a census of the guide: 53 fallacy entries in 13 categories,
  * an inductive-inference simulator (the guide's barrel-of-beans example),
  * a conditional-argument checker (modus ponens / modus tollens valid;
    affirming the consequent / denying the antecedent invalid),
  * a causal-structure labeller (post hoc, joint effect, wrong direction,
    complex cause, insignificant cause),
  * a definition tester (too broad / too narrow / exact),
  * a syllogism term counter (three terms only; four terms = fallacy).

Run:  python3 logical_fallacies_downes.py
Produces 5 PNG figures in this directory and exits 0.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))


def fig_path(name):
    return os.path.join(HERE, name)


# ---------------------------------------------------------------- data ---
# Category -> number of fallacy entries, as counted from the guide itself.
CATEGORIES = [
    ("Distraction", 4),
    ("Appeals to Motive", 5),
    ("Changing the Subject", 4),
    ("Inductive", 5),
    ("Statistical Syllogisms", 2),
    ("Causal", 5),
    ("Missing the Point", 3),
    ("Ambiguity", 3),
    ("Category Errors", 2),
    ("Non Sequitur", 3),
    ("Syllogistic", 7),
    ("Explanation", 5),
    ("Definition", 5),
]
TOTAL_FALLACIES = sum(n for _, n in CATEGORIES)
assert TOTAL_FALLACIES == 53, TOTAL_FALLACIES


# ------------------------------------------------------- fig 1: census ---
def fig1_census():
    names = [c for c, _ in CATEGORIES]
    counts = [n for _, n in CATEGORIES]
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#7a1f1f" if n == max(counts) else "#4a6b8a" for n in counts]
    ax.barh(names[::-1], counts[::-1], color=colors[::-1])
    for i, v in enumerate(counts[::-1]):
        ax.text(v + 0.15, i, str(v), va="center", fontsize=11)
    ax.set_xlim(0, 8.5)
    ax.set_xlabel("Fallacy entries")
    ax.set_title("Downes: 53 fallacy entries in 13 categories")
    fig.tight_layout()
    fig.savefig(fig_path("logical_fallacies_downes_fig1_census.png"), dpi=120)
    plt.close(fig)


# ------------------------------------------- fig 2: barrel of beans -----
def fig2_beans():
    rng = np.random.default_rng(7)
    true_p = 0.5  # half of the 1,000 beans are black
    sizes = [10, 100, 1000]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    for ax, n in zip(axes, sizes):
        draws = rng.binomial(n, true_p, size=2000) / n
        ax.hist(draws, bins=30, color="#4a6b8a", edgecolor="white")
        ax.axvline(true_p, color="#7a1f1f", lw=2, label="true 0.50")
        ax.set_title(f"sample n = {n}")
        ax.set_xlabel("sample proportion black")
        ax.set_xlim(0, 1)
    axes[0].set_ylabel("frequency (of 2000 samples)")
    axes[0].legend()
    fig.suptitle("Induction: bigger samples hug the truth (barrel of beans)")
    fig.tight_layout()
    fig.savefig(fig_path("logical_fallacies_downes_fig2_beans.png"), dpi=120)
    plt.close(fig)


# --------------------------------------- fig 3: conditional truth table --
def fig3_conditionals():
    # Worlds (A, B) and the value of A -> B. The fallacies fail exactly
    # in the world A=False, B=True.
    worlds = [(True, True), (True, False), (False, True), (False, False)]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Conditionals: where the two fallacies fail")
    headers = ["world", "A", "B", "A -> B", "affirming\nconsequent", "denying\nantecedent"]
    xs = [0.5, 2.2, 3.4, 4.8, 6.6, 8.6]
    for x, h in zip(xs, headers):
        ax.text(x, 4.4, h, fontsize=10, fontweight="bold", va="center")
    for i, (a, b) in enumerate(worlds):
        y = 3.6 - i * 0.8
        impl = (not a) or b
        aff = "FAILS" if (not a and b) else "holds"
        den = "FAILS" if (not a and b) else "holds"
        row = [f"W{i + 1}", str(a), str(b), str(impl), aff, den]
        for x, cell in zip(xs, row):
            color = "#7a1f1f" if cell == "FAILS" else "black"
            weight = "bold" if cell == "FAILS" else "normal"
            ax.text(x, y, cell, fontsize=11, color=color, fontweight=weight, va="center")
    ax.text(0.5, 0.3,
            "Only W3 (A false, B true) breaks both fallacies: B can be true for another reason.",
            fontsize=10, style="italic")
    fig.tight_layout()
    fig.savefig(fig_path("logical_fallacies_downes_fig3_conditionals.png"), dpi=120)
    plt.close(fig)


# --------------------------------------------- fig 4: causal structures ---
def _arrow(ax, x1, y1, x2, y2, color="#333333", style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=14, color=color, lw=1.8))


def _node(ax, x, y, label):
    ax.add_patch(Circle((x, y), 0.16, facecolor="#e8eef4",
                        edgecolor="#4a6b8a", lw=1.5))
    ax.text(x, y, label, ha="center", va="center", fontsize=11,
            fontweight="bold")


def fig4_causal():
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
    for ax in axes:
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 2.2)
        ax.axis("off")
    # Post hoc: A then B, claimed A -> B, but no link.
    ax = axes[0]
    _node(ax, 0.7, 1.1, "A")
    _node(ax, 2.3, 1.1, "B")
    _arrow(ax, 0.9, 1.1, 2.1, 1.1, color="#7a1f1f")
    ax.text(1.5, 1.55, "claimed", ha="center", color="#7a1f1f", fontsize=9)
    ax.text(1.5, 0.45, "mere sequence", ha="center", fontsize=9, style="italic")
    ax.set_title("Post hoc")
    # Joint effect: C causes both A and B.
    ax = axes[1]
    _node(ax, 1.5, 1.8, "C")
    _node(ax, 0.6, 0.5, "A")
    _node(ax, 2.4, 0.5, "B")
    _arrow(ax, 1.4, 1.65, 0.75, 0.7)
    _arrow(ax, 1.6, 1.65, 2.25, 0.7)
    ax.text(1.5, 0.1, "common cause", ha="center", fontsize=9, style="italic")
    ax.set_title("Joint effect")
    # Wrong direction: B -> A, claimed as A -> B.
    ax = axes[2]
    _node(ax, 0.7, 1.1, "A")
    _node(ax, 2.3, 1.1, "B")
    _arrow(ax, 2.1, 1.1, 0.9, 1.1)
    ax.text(1.5, 1.55, "real: B -> A", ha="center", fontsize=9)
    ax.text(1.5, 0.45, "claimed: A -> B", ha="center", fontsize=9,
            color="#7a1f1f", style="italic")
    ax.set_title("Wrong direction")
    # Complex cause: A1 + A2 + A3 -> E.
    ax = axes[3]
    for x, lab in [(0.5, "A1"), (1.5, "A2"), (2.5, "A3")]:
        _node(ax, x, 1.7, lab)
        _arrow(ax, x, 1.5, 1.5, 0.75)
    _node(ax, 1.5, 0.45, "E")
    ax.text(1.5, 0.05, "one cause is not the cause",
            ha="center", fontsize=9, style="italic")
    ax.set_title("Complex cause")
    fig.suptitle("Causal fallacies: four wrong maps of the same territory")
    fig.tight_layout()
    fig.savefig(fig_path("logical_fallacies_downes_fig4_causal.png"), dpi=120)
    plt.close(fig)


# -------------------------------------------- fig 5: definition tester ---
def fig5_definitions():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    cases = [
        ("Too broad", 1.0, 1.45, "definition covers\nnon-apples (Mars)"),
        ("Too narrow", 1.0, 0.6, "definition misses\nreal apples (yellow)"),
        ("Exact", 1.0, 1.0, "definition = term:\npicks out all and only"),
    ]
    for ax, (title, r_term, r_def, note) in zip(axes, cases):
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-2.5, 1.8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Circle((0, 0), r_term, facecolor="#4a6b8a",
                            alpha=0.45, edgecolor="#4a6b8a", lw=2))
        ax.add_patch(Circle((0, 0), r_def, facecolor="none",
                            edgecolor="#7a1f1f", lw=2, linestyle="--"))
        ax.text(0, 1.55, "term", ha="center", fontsize=10, color="#4a6b8a")
        ax.text(0, -1.55, "definition (dashed)", ha="center", fontsize=10,
                color="#7a1f1f")
        ax.set_title(title)
        ax.text(0, -2.2, note, ha="center", va="top", fontsize=9,
                style="italic")
    fig.suptitle("Definition test: does the definition pick out all and only the term?",
                 y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(fig_path("logical_fallacies_downes_fig5_definitions.png"), dpi=120)
    plt.close(fig)


# ------------------------------------------------------------- checkers ---
def check_conditional(form):
    """form: ('affirm',) etc. Returns 'valid' or 'fallacy'."""
    valid = {"modus ponens", "modus tollens"}
    return "valid" if form in valid else "fallacy"


def count_terms(premises_terms, conclusion_terms):
    """A categorical syllogism must use exactly three terms."""
    return len(set(premises_terms) | set(conclusion_terms))


def sample_ok(sample_n, population_n, min_fraction=0.05):
    """Crude adequacy screen: tiny samples cannot carry a population claim."""
    return sample_n >= max(30, min_fraction * population_n)


def classify_causal(claim):
    """claim: dict with keys present/absent cause/effect patterns."""
    if claim.get("sequence_only"):
        return "Post hoc"
    if claim.get("common_cause"):
        return "Joint effect"
    if claim.get("reversed"):
        return "Wrong direction"
    if claim.get("partial"):
        return "Complex cause"
    if claim.get("tiny_share"):
        return "Insignificant cause"
    return "no causal fallacy detected"


def definition_test(term_set, definition_set):
    if definition_set == term_set:
        return "exact"
    if term_set < definition_set:
        return "too broad"
    if definition_set < term_set:
        return "too narrow"
    return "overlapping but neither contains the other"


def main():
    checks = []
    # Conditional forms.
    checks.append(check_conditional("modus ponens") == "valid")
    checks.append(check_conditional("modus tollens") == "valid")
    checks.append(check_conditional("affirming the consequent") == "fallacy")
    checks.append(check_conditional("denying the antecedent") == "fallacy")
    # Syllogism terms: dogs/animals/cats/mammals is four terms.
    checks.append(count_terms(["dogs", "animals", "cats"], ["dogs", "mammals"]) == 4)
    checks.append(count_terms(["dogs", "animals"], ["dogs", "animals"]) == 2)
    # Sampling: 1 friend cannot speak for a country; 100 of 1000 beans can.
    checks.append(sample_ok(1, 1000) is False)
    checks.append(sample_ok(100, 1000) is True)
    # Causal classification.
    checks.append(classify_causal({"sequence_only": True}) == "Post hoc")
    checks.append(classify_causal({"common_cause": True}) == "Joint effect")
    checks.append(classify_causal({"reversed": True}) == "Wrong direction")
    checks.append(classify_causal({"partial": True}) == "Complex cause")
    checks.append(classify_causal({"tiny_share": True}) == "Insignificant cause")
    # Definition test with the guide's own apple example (sets, own code).
    apples = {"red round apple", "yellow apple", "green apple"}
    red_round_only = {"red round apple"}
    red_round_anything = {"red round apple", "yellow apple", "green apple",
                           "red round planet", "red round ball"}
    checks.append(definition_test(apples, red_round_only) == "too narrow")
    checks.append(definition_test(apples, red_round_anything) == "too broad")
    checks.append(definition_test(apples, set(apples)) == "exact")
    # Census.
    checks.append(TOTAL_FALLACIES == 53)
    checks.append(len(CATEGORIES) == 13)

    fig1_census()
    fig2_beans()
    fig3_conditionals()
    fig4_causal()
    fig5_definitions()

    figs = [
        "logical_fallacies_downes_fig1_census.png",
        "logical_fallacies_downes_fig2_beans.png",
        "logical_fallacies_downes_fig3_conditionals.png",
        "logical_fallacies_downes_fig4_causal.png",
        "logical_fallacies_downes_fig5_definitions.png",
    ]
    for f in figs:
        p = fig_path(f)
        size = os.path.getsize(p)
        print(f"{f}: {size} bytes")
        assert size > 0, f

    print(f"checks: {sum(checks)}/{len(checks)} passed")
    assert all(checks)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
