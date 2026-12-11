"""Demo for the lesson on
*أكثر من 40 برومبت ChatGPT عالية الطلب لتحقيق الربح* (Scribd doc
1039340597) — 40 Arabic prompts for making money with ChatGPT, in 5
parts (business 1-10, freelancing 11-20, YouTube 21-30, digital
products 31-35, passive income 36-40).

The collection is a list of prompts, not a teaching text, so this demo
encodes the *patterns* the lesson extracts from it, in executable
form:
  * PART_TEMPLATES - one reusable template per part, each with the
    four slots of Rule 34 (budget, skill, time, audience), a role, a
    task, an output format and a verification step - Rules 4, 34.
  * build_profit_prompt() - fills a part template's slots; refuses to
    run with a slot still empty - Rules 28, 34.
  * check_profit_prompt() - grades any profit prompt 0-100 against a
    checklist drawn from the lesson (four slots, action verb, output
    format, verification step, chain position) - Rules 27-30, 34-35.
  * compare_prompts() - a bare question from the book vs. its slotted
    rewrite, scored side by side - Rules 28, 34.
  * library_coverage() - checks a prompt library covers the five
    parts the way the collection covers them (10/10/10/5/5) - Rules
    1, 35.

Also generates the two lesson figures:
  * profit_parts.png - the collection's 5 parts, prompts per part
  * slots_before_after.png - checklist score of a bare question vs.
    its slotted rewrite, per check

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# ---------------------------------------------------------------- parts
# The collection's five parts, with the prompt numbers each part holds
# and the reusable template the lesson builds from it.  The four slots
# (budget, skill, time, audience) are Rule 34: the book's own prompts
# carry none of them except prompt 1, so the templates add them.
PARTS = [
    ("Business & entrepreneurship", 1, 10),
    ("Freelancing & services", 11, 20),
    ("YouTube & video", 21, 30),
    ("Digital products & print on demand", 31, 35),
    ("Passive income", 36, 40),
]

PART_TEMPLATES = {
    "business": (
        "Act as a business planner. My budget is {budget}, my skill is "
        "{skill}, I have {time} per week, my audience is {audience}. "
        "Build a step-by-step AI business roadmap that fits those "
        "numbers, then list the risks and the cost of each step."
    ),
    "freelancing": (
        "Act as a freelance coach. My budget is {budget}, my skill is "
        "{skill}, I have {time} per week, my audience is {audience}. "
        "Write a professional service description for a low-competition "
        "AI service I can sell, then a client proposal template, then "
        "the risks of offering it."
    ),
    "youtube": (
        "Act as a YouTube strategist. My budget is {budget}, my skill "
        "is {skill}, I have {time} per week, my audience is "
        "{audience}. Write a faceless-channel plan: 10 video ideas, "
        "one full script outline, and the thumbnail and title rules, "
        "then the risks of the niche."
    ),
    "products": (
        "Act as a digital-product seller. My budget is {budget}, my "
        "skill is {skill}, I have {time} per week, my audience is "
        "{audience}. Pick the most profitable print-on-demand niche "
        "for me, write one high-converting product description, then "
        "the costs and the risks."
    ),
    "passive": (
        "Act as a passive-income planner. My budget is {budget}, my "
        "skill is {skill}, I have {time} per week, my audience is "
        "{audience}. Design one automated passive-income system I can "
        "run, with the tools, the monthly cost, and how I verify it "
        "pays."
    ),
}

SLOTS = ("budget", "skill", "time", "audience")


def build_profit_prompt(part: str, **slots: str) -> str:
    """Fill a part template; refuse to run with a slot still empty.

    Rule 34: a money prompt with a missing slot is a question, not a
    brief.  A slot may be marked explicitly "unknown" — that counts
    as filled, because the gap is named.
    """
    if part not in PART_TEMPLATES:
        raise ValueError(f"unknown part: {part!r}")
    missing = [s for s in SLOTS if not slots.get(s)]
    if missing:
        raise ValueError(f"missing slots: {', '.join(missing)}")
    return PART_TEMPLATES[part].format(**{s: slots[s] for s in SLOTS})


# ---------------------------------------------------------------- checks
# Checklist drawn from the lesson.  Each check is a (name, test)
# pair; a check passes when its pattern is found in the prompt text.
CHECKS = [
    ("budget slot", re.compile(r"budget", re.I)),
    ("skill slot", re.compile(r"skill", re.I)),
    ("time slot", re.compile(r"(hours?|time|week)", re.I)),
    ("audience slot", re.compile(r"audience", re.I)),
    ("action verb", re.compile(r"\b(build|write|design|pick|create)\b", re.I)),
    ("output format", re.compile(r"\b(plan|roadmap|description|script|template|outline)\b", re.I)),
    ("verification step", re.compile(r"\b(risk|cost|verify|check)\b", re.I)),
    ("chain position", re.compile(r"\b(then|next|after that|feeds)\b", re.I)),
]


def check_profit_prompt(text: str) -> dict:
    """Grade a profit prompt 0-100 against the lesson checklist."""
    results = {name: bool(pat.search(text)) for name, pat in CHECKS}
    score = round(100 * sum(results.values()) / len(results))
    return {"score": score, "checks": results}


def compare_prompts() -> dict:
    """Bare question from the book vs. its slotted rewrite (Rule 34)."""
    bare = "I want to create an AI project that works semi-automatically. What is the best model to start with now?"
    rewritten = build_profit_prompt(
        "business",
        budget="$500",
        skill="video editing",
        time="10 hours",
        audience="small businesses",
    )
    return {
        "bare": check_profit_prompt(bare),
        "rewritten": check_profit_prompt(rewritten),
    }


def library_coverage(library: dict) -> dict:
    """Check a prompt library covers the five parts (10/10/10/5/5)."""
    expected = {name: end - start + 1 for name, start, end in PARTS}
    missing = [name for name in expected if library.get(name, 0) == 0]
    short = {
        name: (library.get(name, 0), expected[name])
        for name in expected
        if 0 < library.get(name, 0) < expected[name]
    }
    return {"complete": not missing and not short, "missing": missing, "short": short}


# ---------------------------------------------------------------- figures
def figure_parts(path: str) -> None:
    """Bar chart: prompts per part in the collection (10/10/10/5/5)."""
    labels = [name.split(" &")[0] for name, _, _ in PARTS]
    counts = [end - start + 1 for _, start, end in PARTS]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    bars = ax.bar(labels, counts, color="#2e7d6b")
    ax.set_ylabel("prompts")
    ax.set_title("The collection's 5 parts — prompts per part (40 total)")
    ax.set_ylim(0, 12)
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, count + 0.4, str(count),
                ha="center", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def figure_before_after(path: str) -> None:
    """Checklist score per check: bare question vs. slotted rewrite."""
    comp = compare_prompts()
    names = [name for name, _ in CHECKS]
    bare = [1 if comp["bare"]["checks"][n] else 0 for n in names]
    fixed = [1 if comp["rewritten"]["checks"][n] else 0 for n in names]
    x = range(len(names))
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.bar([i - 0.2 for i in x], bare, 0.4, label="bare question (as in the book)", color="#c0392b")
    ax.bar([i + 0.2 for i in x], fixed, 0.4, label="slotted rewrite (Rule 34)", color="#2e7d6b")
    ax.set_xticks(list(x))
    ax.set_xticklabels(names, rotation=28, ha="right", fontsize=9)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["fail", "pass"])
    ax.set_title("Checklist per check: bare question vs. slotted rewrite")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main() -> int:
    checks_passed = 0

    def ok(cond: bool, label: str) -> None:
        nonlocal checks_passed
        assert cond, f"FAILED: {label}"
        checks_passed += 1
        print(f"PASS {label}")

    # 1. Every part template builds with all four slots filled.
    for part in PART_TEMPLATES:
        text = build_profit_prompt(
            part, budget="$500", skill="design", time="8 hours", audience="students"
        )
        ok("$500" in text and "design" in text, f"template builds: {part}")

    # 2. A missing slot is refused, naming the slot (Rule 34).
    try:
        build_profit_prompt("business", budget="$500", skill="design", time="8 hours")
        ok(False, "missing audience slot refused")
    except ValueError as exc:
        ok("audience" in str(exc), "missing audience slot refused")

    # 3. A slot marked "unknown" counts as filled (the gap is named).
    text = build_profit_prompt(
        "passive", budget="unknown", skill="unknown", time="unknown", audience="unknown"
    )
    ok("unknown" in text, "unknown slots count as filled")

    # 4. An unknown part is refused.
    try:
        build_profit_prompt("cooking", budget="x", skill="x", time="x", audience="x")
        ok(False, "unknown part refused")
    except ValueError:
        ok(True, "unknown part refused")

    # 5. The bare question scores low; the slotted rewrite scores high.
    comp = compare_prompts()
    ok(comp["bare"]["score"] < 40, f"bare question scores low ({comp['bare']['score']})")
    ok(comp["rewritten"]["score"] >= 85, f"slotted rewrite scores high ({comp['rewritten']['score']})")

    # 6. The rewrite passes the four-slot checks; the bare one fails them.
    for slot in ("budget slot", "skill slot", "time slot", "audience slot"):
        ok(comp["rewritten"]["checks"][slot], f"rewrite passes {slot}")
        ok(not comp["bare"]["checks"][slot], f"bare question fails {slot}")

    # 7. A prompt that is not about money is not scored by this rule:
    # check_profit_prompt is only applied to profit prompts, so a plain
    # greeting scores 0 here and the caller must not apply the rule.
    ok(check_profit_prompt("Hello, how are you?")["score"] == 0,
       "non-profit text scores 0 (rule must not be applied to it)")

    # 8. A full library (10/10/10/5/5) is complete; a gapped one is not.
    full = {name: end - start + 1 for name, start, end in PARTS}
    ok(library_coverage(full)["complete"], "full library (10/10/10/5/5) is complete")
    gapped = dict(full)
    gapped["Passive income"] = 0
    cov = library_coverage(gapped)
    ok(not cov["complete"] and "Passive income" in cov["missing"],
       "library missing passive income is incomplete")

    # 9. Figures are written.
    fig1 = os.path.join(HERE, "profit_parts.png")
    fig2 = os.path.join(HERE, "slots_before_after.png")
    figure_parts(fig1)
    figure_before_after(fig2)
    for fig in (fig1, fig2):
        ok(os.path.isfile(fig) and os.path.getsize(fig) > 1000, f"figure written: {os.path.basename(fig)}")

    print(f"\nCHECKS: {checks_passed} passed, 0 failed")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
