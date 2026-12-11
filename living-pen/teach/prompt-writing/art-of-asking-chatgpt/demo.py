#!/usr/bin/env python3
"""Demo for the lesson on *The Art of Asking ChatGPT for High-Quality
Answers* (Ibrahim John, 2023).

Applies the book's 23 prompt techniques, in my own implementation, to one
vague prompt and scores the result before and after.  Pure local code:
no model calls, no network.

Pipeline demonstrated
---------------------
1. ``build_prompt`` -- the book's prompt formula: task + instructions + role,
   optionally plus seed-word, few-shot examples, output format and a
   self-consistency check.
2. ``score_prompt`` -- a checklist scorer derived from the lesson's rules
   (specificity, role, instructions, examples, format, length, consistency
   demand, style control).  Scores 0-100.
3. A three-stage rewrite of a vague prompt, scored at every stage, showing
   how the techniques stack (the book's core lesson: combine techniques).
4. Two figures: ``fig1.png`` (before/after quality bars) and ``fig2.png``
   (which techniques each rewrite stage adds).

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit code 0 on success; figures are written next to this file.
"""

import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's prompt formula:  task + instructions + role  (+ extras)
# ---------------------------------------------------------------------------


def build_prompt(task, instructions=None, role=None, seed_word=None,
                 examples=None, output_format=None, length=None,
                 consistency=False):
    """Assemble a prompt from the book's formula components."""
    parts = []
    if role:
        parts.append("As a %s," % role)
    parts.append(task.rstrip(".") + ".")
    if instructions:
        parts.append("Follow these instructions: %s" % instructions)
    if seed_word:
        parts.append("Focus on the seed word '%s'." % seed_word)
    if examples:
        shown = "; ".join("example %d: %s" % (i + 1, e)
                          for i, e in enumerate(examples))
        parts.append("Learn from these examples: %s." % shown)
    if output_format:
        parts.append("Return the answer as %s." % output_format)
    if length:
        parts.append("Keep it to %s." % length)
    if consistency:
        parts.append("Make sure the answer is self-consistent with "
                     "the facts given above.")
    return " ".join(parts)


# ---------------------------------------------------------------------------
# Checklist scorer (rules of the lesson, implemented as checks)
# ---------------------------------------------------------------------------

# (check name, regex or predicate, weight)
CHECKS = [
    ("task is stated", lambda p: len(p.split()) >= 5, 12),
    ("role named", lambda p: bool(re.search(r"\bAs a [A-Za-z]", p)), 12),
    ("instructions given", lambda p: "instruction" in p.lower(), 12),
    ("seed-word anchor", lambda p: "seed word" in p.lower(), 8),
    ("few-shot example", lambda p: "example" in p.lower(), 12),
    ("output format set", lambda p: bool(re.search(
        r"Return the answer as|as a (list|table|paragraph)", p)), 12),
    ("length bounded", lambda p: bool(re.search(
        r"Keep it to|in (one|two|three)|\d+ words", p)), 10),
    ("self-consistency demanded", lambda p: "self-consistent" in p.lower(), 10),
    ("audience / style named", lambda p: bool(re.search(
        r"for (beginners|experts|customers|children|first-time buyers)"
        r"|in a \w+ (tone|style)", p)), 12),
]


def score_prompt(prompt):
    """Return (total 0-100, {check name: passed})."""
    detail = {}
    total = 0
    for name, fn, weight in CHECKS:
        ok = bool(fn(prompt))
        detail[name] = ok
        if ok:
            total += weight
    return total, detail


# ---------------------------------------------------------------------------
# The worked example: one vague prompt, rewritten in three stages
# ---------------------------------------------------------------------------

VAGUE = "Write about phones."

STAGE_1 = build_prompt(
    task="Write a product review of the new Nova X smartphone",
    role="tech expert",
    instructions="the review should be objective, informative and "
                 "highlight the unique features of the phone",
    seed_word="powerful",
)

STAGE_2 = build_prompt(
    task="Write a product review of the new Nova X smartphone",
    role="tech expert",
    instructions="the review should be objective, informative and "
                 "highlight the unique features of the phone, and be "
                 "written for first-time buyers",
    seed_word="powerful",
    examples=["Nova 9 review: short, factual, one verdict per feature",
              "Nova 10 review: same structure, prices compared"],
    output_format="a list of five features, each with one verdict",
    length="about 200 words",
)

STAGE_3 = build_prompt(
    task="Write a product review of the new Nova X smartphone",
    role="tech expert",
    instructions="the review should be objective, informative and "
                 "highlight the unique features of the phone, and be "
                 "written for first-time buyers",
    seed_word="powerful",
    examples=["Nova 9 review: short, factual, one verdict per feature",
              "Nova 10 review: same structure, prices compared"],
    output_format="a list of five features, each with one verdict",
    length="about 200 words",
    consistency=True,
)


def main():
    stages = [
        ("Vague prompt", VAGUE),
        ("Stage 1: + role, instructions, seed-word", STAGE_1),
        ("Stage 2: + few-shot, format, length", STAGE_2),
        ("Stage 3: + self-consistency", STAGE_3),
    ]

    print("=== The Art of Asking ChatGPT — demo ===")
    print("Vague prompt: %r\n" % VAGUE)
    scores = []
    for label, prompt in stages:
        total, detail = score_prompt(prompt)
        scores.append(total)
        print("%s\n  score: %d/100" % (label, total))
        print("  prompt: %s" % prompt)
        failed = [n for n, ok in detail.items() if not ok]
        print("  still missing: %s\n" % (", ".join(failed) if failed else "none"))

    assert scores == sorted(scores), "scores must rise at every stage"
    assert scores[0] < 20, "vague prompt must score low"
    assert scores[-1] >= 90, "fully engineered prompt must score >= 90"
    print("Quality gain: %d -> %d (+%d points)\n"
          % (scores[0], scores[-1], scores[-1] - scores[0]))

    # ---- figure 1: before / after bars -------------------------------
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = [s[0].split(":")[0] for s in stages]
    colors = ["#c0392b", "#e67e22", "#2980b9", "#27ae60"]
    bars = ax.bar(labels, scores, color=colors)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Checklist score (0-100)")
    ax.set_title("Prompt quality: vague prompt vs. engineered rewrites\n"
                 "(The Art of Asking ChatGPT — 23 techniques, combined)")
    for b, v in zip(bars, scores):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, str(v),
                ha="center", fontsize=12, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    fig1 = os.path.join(HERE, "fig1.png")
    fig.savefig(fig1, dpi=120)
    plt.close(fig)

    # ---- figure 2: which technique each stage adds ------------------
    tech_stages = {
        "Role": [0, 1, 1, 1],
        "Instructions": [0, 1, 1, 1],
        "Seed-word": [0, 1, 1, 1],
        "Few-shot": [0, 0, 1, 1],
        "Format + length": [0, 0, 1, 1],
        "Self-consistency": [0, 0, 0, 1],
    }
    fig, ax = plt.subplots(figsize=(9, 5))
    bottom = [0, 0, 0, 0]
    cmap = plt.get_cmap("tab10")
    for i, (tech, vals) in enumerate(tech_stages.items()):
        ax.bar(labels, vals, bottom=bottom, label=tech,
               color=cmap(i), edgecolor="white")
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_ylabel("Techniques applied (count)")
    ax.set_title("Techniques stack up: each rewrite stage adds more\n"
                 "(the book's central lesson — combine techniques)")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_ylim(0, 7)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    fig2 = os.path.join(HERE, "fig2.png")
    fig.savefig(fig2, dpi=120)
    plt.close(fig)

    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
        print("wrote %s (%d bytes)" % (path, os.path.getsize(path)))
    print("OK — demo finished, exit 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
