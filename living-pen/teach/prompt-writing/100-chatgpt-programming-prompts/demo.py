"""Demo for the lesson on '100+ ChatGPT Programming Prompts' (Scribd 645290884).

The book is a collection of prompt TEMPLATES for programming, not a
textbook: every section gives a bracketed template plus filled-in
examples. This demo executes the lesson's rules as real code:

1. Build programming prompts from the book's template patterns
   (algorithm / function / tool / cutting-edge / app-with-stack /
   knowledge), filling every slot.
2. Score any programming prompt against the lesson's six-point
   checklist (verb, language, input, output, constraint, specificity).
3. Generate the book's app x stack matrix (12 app ideas x 6 stacks)
   and verify its size.
4. Show the beginner -> seasoned specificity ladder for function prompts.
5. Draw two figures: checklist scores (vague vs. filled) and the number
   of examples the book actually gives per section.

Run with the teach venv; exits 0 only if every check passes.
"""

import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- templates
# Each template mirrors the STRUCTURE of the book's section templates
# (bracketed slots), rewritten in our own wording; no template text is
# copied verbatim from the book.

TEMPLATES = {
    "algorithm": (
        "Implement a {algorithm} algorithm in {language} to {goal}, "
        "taking {input_desc} as input and returning {output_desc}. "
        "State the time and space complexity and handle {edge_case}."
    ),
    "function": (
        "Write a function in {language} that takes {input_desc} as input "
        "and returns {output_desc}. It must {constraint}."
    ),
    "tool": (
        "Build a {tool} in {language} that {goal}. It takes {input_desc} "
        "as input and returns {output_desc}, following {constraint}."
    ),
    "horizons": (
        "Write a short program in {language} using {library} that "
        "{goal}, taking {input_desc} as input and returning "
        "{output_desc}, demonstrating {concept} for a developer learning "
        "this stack."
    ),
    "cutting_edge": (
        "Write a program in {language} that {goal} using {technique}. "
        "It takes {input_desc} as input and produces {output_desc}."
    ),
    "app": (
        "Develop a {app} using {stack} that {goal}. It takes {input_desc} "
        "as input and must support {feature} and store data in {storage}."
    ),
    "knowledge": (
        "Explain {concept} in the context of {context}, covering "
        "{aspect} and giving one concrete example."
    ),
}

# The book's app x stack matrix, counted from the text actually read:
# 12 app ideas repeated across 6 stacks (JavaScript, React, Python,
# PHP, Go, Solidity) = 72 prompts.
APP_IDEAS = [
    "web scraper", "weather app", "recommendation system",
    "scheduling app", "chatbot", "recipe database and search engine",
    "task management app", "code-snippet sharing platform",
    "job board", "budgeting app", "music player app",
    "real-time voting system",
]

STACKS = {
    "JavaScript": "Node.js, Express, and MongoDB",
    "React": "React components and Material-UI",
    "Python": "Flask and SQLite",
    "PHP": "the Laravel framework and a MySQL database",
    "Go": "the Gin framework and a NoSQL database",
    "Solidity": "smart contracts on the Ethereum network",
}

# Example counts per section, counted from the text actually read.
SECTION_EXAMPLE_COUNTS = {
    "Algorithms": 24,
    "Simple tools": 12,
    "New horizons": 12,
    "Functions": 24,
    "Cutting-edge": 12,
    "Apps x stacks": 72,
    "Knowledge": 12,
}

ACTION_VERBS = {
    "implement", "write", "build", "develop", "create", "explain",
    "discuss", "describe", "generate",
}

LANGUAGES = {
    "python", "java", "javascript", "c++", "go", "rust", "r",
    "ruby", "swift", "typescript", "c#", "php", "solidity", "matlab",
    # Frameworks and libraries name the stack just as a language does.
    "react", "flask", "django", "laravel", "symfony", "gin", "echo",
    "node", "express", "angular", "vue", "next", "meteor", "jquery",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "sqlalchemy",
}


def score_explanation_prompt(prompt):
    """Score a knowledge/explanation prompt 0-3 on its own checklist.

    Explanation prompts produce words, not code, so the six-point code
    checklist does not apply to them: a good one names (1) the concept,
    (2) the context it belongs to, and (3) the aspect to cover. Forcing
    a language or an input/output onto it would be a false requirement.
    Returns (score, {check_name: bool}).
    """
    text = prompt.lower()
    checks = {
        "concept": bool(re.search(r"\b(explain|discuss|describe)\b", text)),
        "context": bool(re.search(r"\bin the context of\b", text)),
        "aspect": bool(re.search(r"\bcovering\b", text)),
    }
    return sum(checks.values()), checks


def build_prompt(category, **slots):
    """Fill a template of the given category with the given slots."""
    if category not in TEMPLATES:
        raise ValueError(f"unknown category: {category}")
    template = TEMPLATES[category]
    missing = set(re.findall(r"\{(\w+)\}", template)) - set(slots)
    if missing:
        raise ValueError(f"missing slots for {category}: {sorted(missing)}")
    return template.format(**slots)


# ---------------------------------------------------------------- checklist
def score_prompt(prompt):
    """Score a programming prompt 0-6 on the lesson checklist.

    Checks: (1) action verb, (2) language named, (3) input described,
    (4) output described, (5) constraint present, (6) specific detail
    (a number, a named structure, or a concrete noun phrase).
    Returns (score, {check_name: bool}).
    """
    text = prompt.lower()
    checks = {
        "action_verb": any(v in text for v in ACTION_VERBS),
        "language": any(lang in text for lang in LANGUAGES),
        "input": bool(re.search(r"\b(input|takes?|given|receives?)\b", text)),
        "output": bool(
            re.search(r"\b(return|output|produce|display|store)\w*\b", text)
        ),
        "constraint": bool(
            re.search(
                r"\b(must|only|exactly|at most|at least|complexity|"
                r"handle|without|never)\b",
                text,
            )
        ),
        "specific_detail": bool(
            re.search(r"\b\d+\b", text)
            or re.search(
                r"\b(sorted|array|graph|tree|hash|queue|stack|database|"
                r"api|file|json|sql)\b",
                text,
            )
        ),
    }
    return sum(checks.values()), checks


# ---------------------------------------------------------------- figures
def draw_figures(vague_score, filled_scores):
    fig1 = os.path.join(HERE, "prompt_completeness.png")
    labels = ["Vague prompt"] + [c.replace("_", " ").title() for c in filled_scores]
    scores = [vague_score] + list(filled_scores.values())
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(labels, scores, color=["#b03030"] + ["#2e7d5b"] * len(filled_scores))
    ax.set_ylim(0, 6.5)
    ax.set_ylabel("Checklist score (0-6)")
    ax.set_title("Programming-prompt checklist: vague vs. slot-filled prompts")
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 0.15,
                str(score), ha="center", fontsize=10)
    plt.xticks(rotation=18, ha="right")
    plt.tight_layout()
    fig.savefig(fig1, dpi=150)
    plt.close(fig)

    fig2 = os.path.join(HERE, "template_coverage.png")
    names = list(SECTION_EXAMPLE_COUNTS)
    counts = list(SECTION_EXAMPLE_COUNTS.values())
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(names, counts, color="#2e5b7d")
    ax.set_ylabel("Examples counted in the book")
    ax.set_title("Examples per section in '100+ ChatGPT Programming Prompts'")
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, count + 1,
                str(count), ha="center", fontsize=10)
    plt.xticks(rotation=18, ha="right")
    plt.tight_layout()
    fig.savefig(fig2, dpi=150)
    plt.close(fig)
    return fig1, fig2


# ---------------------------------------------------------------- checks
def main():
    failures = []

    def check(name, ok, detail=""):
        print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
        if not ok:
            failures.append(name)

    # 1. Build one prompt per category, all slots filled.
    filled = {
        "algorithm": build_prompt(
            "algorithm", algorithm="binary search", language="Python",
            goal="find a value in a sorted array",
            input_desc="a sorted list of integers and a target value",
            output_desc="the index of the target or -1",
            edge_case="an empty list and a missing value",
        ),
        "function": build_prompt(
            "function", language="Python",
            input_desc="a list of integers",
            output_desc="the second largest integer",
            constraint="run in a single pass without sorting",
        ),
        "tool": build_prompt(
            "tool", tool="password generator", language="Java",
            goal="generate random secure passwords",
            input_desc="a requested length",
            output_desc="a password of exactly that length",
            constraint="at least one upper-case letter, one digit and one symbol",
        ),
        "horizons": build_prompt(
            "horizons", language="Rust", library="the standard library",
            goal="read a file and count word frequencies",
            input_desc="a text file path",
            output_desc="a sorted list of words with their counts",
            concept="file I/O and ownership",
        ),
        "cutting_edge": build_prompt(
            "cutting_edge", language="Python",
            goal="recognise objects in images",
            technique="computer-vision techniques",
            input_desc="an image file",
            output_desc="a list of detected objects with confidence scores",
        ),
        "app": build_prompt(
            "app", app="weather app", stack="React components and Ant Design",
            goal="show real-time weather for the user's location",
            input_desc="a city name",
            feature="search by city name", storage="local state",
        ),
        "knowledge": build_prompt(
            "knowledge", concept="microservices architecture",
            context="software development",
            aspect="its benefits and limitations",
        ),
    }
    for category, prompt in filled.items():
        check(f"build {category}", len(prompt) > 40, f"({len(prompt)} chars)")

    # 2. Missing slots must fail loudly, not silently produce a vague prompt.
    try:
        build_prompt("function", language="Python")
        check("missing slots raise", False)
    except ValueError:
        check("missing slots raise", True)

    # 3. Checklist: a vague prompt scores low; filled prompts score high.
    vague = "Write some code for me."
    vague_score, _ = score_prompt(vague)
    check("vague prompt scores low", vague_score <= 2, f"score={vague_score}/6")
    filled_scores = {}
    for category, prompt in filled.items():
        if category == "knowledge":
            # Explanation prompts use their own 3-point checklist.
            score, _ = score_explanation_prompt(prompt)
            check(f"checklist {category} (explanation 0-3)",
                  score == 3, f"score={score}/3")
            continue
        score, _ = score_prompt(prompt)
        filled_scores[category] = score
        check(f"checklist {category}", score >= 5, f"score={score}/6")

    # 4. App x stack matrix: 12 ideas x 6 stacks = 72 prompts, all distinct.
    grid = []
    for app in APP_IDEAS:
        for stack_name, stack in STACKS.items():
            grid.append(build_prompt(
                "app", app=app, stack=stack,
                goal="serve its users reliably",
                input_desc="user records",
                feature="create, view and edit records",
                storage="its database",
            ))
    check("stack matrix size", len(grid) == 72, f"n={len(grid)}")
    check("stack matrix distinct", len(set(grid)) == 72)

    # 5. Specificity ladder: beginner vs. seasoned function prompts.
    beginner = build_prompt(
        "function", language="Python",
        input_desc="two integers",
        output_desc="their sum",
        constraint="use only basic arithmetic",
    )
    seasoned = build_prompt(
        "function", language="Python",
        input_desc="a string",
        output_desc="the longest palindromic substring",
        constraint="run in O(n) time using Manacher's algorithm",
    )
    b_score, _ = score_prompt(beginner)
    s_score, s_checks = score_prompt(seasoned)
    check("ladder: seasoned names an algorithm",
          "manacher" in seasoned.lower())
    check("ladder: seasoned states complexity",
          "o(n)" in seasoned.lower() and s_checks["constraint"])
    check("ladder: both score >= 5", b_score >= 5 and s_score >= 5,
          f"beginner={b_score}/6 seasoned={s_score}/6")

    # 6. Section counts match the text actually read (168 examples total).
    total = sum(SECTION_EXAMPLE_COUNTS.values())
    check("example total is 168", total == 168, f"total={total}")

    # 7. Figures.
    fig1, fig2 = draw_figures(vague_score, filled_scores)
    check("figures exist",
          os.path.exists(fig1) and os.path.exists(fig2)
          and os.path.getsize(fig1) > 0 and os.path.getsize(fig2) > 0,
          f"{os.path.basename(fig1)}, {os.path.basename(fig2)}")

    print()
    print(f"Filled prompts scored: {filled_scores}")
    print(f"Stack matrix: {len(grid)} prompts (12 ideas x 6 stacks)")
    print(f"Examples counted in the book: {total}")
    if failures:
        print(f"FAILED: {len(failures)} check(s): {failures}")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
