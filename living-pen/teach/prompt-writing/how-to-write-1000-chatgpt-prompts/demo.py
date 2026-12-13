"""Demo for the lesson on Wania Khan's "How to Write 1000+ ChatGPT Prompts"
(ChatGPT Book Writing Prompts Guide, Scribd doc 982051942).

Applies the book's rules in executable form:
  * build_prompt()  - assembles a book-writing prompt from the book's
                      SECRET FORMULA: Context -> Task -> Instruction ->
                      Clarify -> Refine, with {placeholders}, [slots]
                      and # notes.
  * score_prompt()  - grades any prompt against a checklist drawn from
                      the lesson (formula steps present, specific
                      details, length/word-count control, genre, tone,
                      style modifier, language, iteration hook).
  * compare_prompts() - before/after comparison of a vague prompt
                      rewritten with the formula.
  * role_prompt()   - "act as a ..." role prompts (novelist, screenwriter,
                      storyteller, worldbuilder) as the book uses them.
  * style_modifier() - appends one of the book's writing styles or
                      author styles to a prompt.
  * mystery_outline() - the book's mystery-novel structure as a
                      seven-step checklist (crime, detective, setting,
                      suspects, clues/red herrings, suspense, solution).

Also generates the two lesson figures:
  * secret_formula.png - diagram of the five-step secret formula
  * before_after.png   - bar chart of before/after checklist scores

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's secret formula (Chapter 2): Context, Task, Instruction,
# Clarify, Refine.
# ---------------------------------------------------------------------------

FORMULA_STEPS = ["Context", "Task", "Instruction", "Clarify", "Refine"]


def build_prompt(context, task, instruction, clarify="", refine=""):
    """Assemble a prompt from the five steps of the secret formula.

    Each step is one labelled line; empty Clarify/Refine steps are
    dropped so a short prompt stays short. Placeholders such as
    {topic} or [character] survive untouched for the user to fill in.
    """
    parts = [
        ("Context", context),
        ("Task", task),
        ("Instruction", instruction),
        ("Clarify", clarify),
        ("Refine", refine),
    ]
    lines = [f"{label}: {value}" for label, value in parts if value.strip()]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Role prompts ("I want you to act as a ...") — the book's Chapter 9
# pattern for fiction, non-fiction, children's books, screenwriting.
# ---------------------------------------------------------------------------

ROLES = {
    "novelist": "a novelist who writes creative and captivating stories "
                "with an outstanding plotline, engaging characters, and "
                "unexpected climaxes",
    "screenwriter": "a screenwriter who develops an engaging and creative "
                    "script for a feature-length film or a web series",
    "storyteller": "a storyteller who writes entertaining, imaginative "
                   "stories that capture the audience's attention",
    "worldbuilder": "an expert in worldbuilding who describes a setting's "
                    "political system, cultural norms and geography",
    "nonfiction-writer": "a writer who guides me through writing a "
                         "non-fiction book, structuring and organising "
                         "the content step by step",
}


def role_prompt(role, first_request):
    """Build an 'act as' role prompt in the book's pattern."""
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}; choose from {sorted(ROLES)}")
    return (
        f"I want you to act as {ROLES[role]}. "
        f"My first request is: {first_request}"
    )


# ---------------------------------------------------------------------------
# Style modifiers — the book's two closing lists (writing styles and
# author styles) that can be appended to any prompt.
# ---------------------------------------------------------------------------

WRITING_STYLES = [
    "APA style", "MLA style", "Chicago style", "Academic style",
    "Business style", "Creative non-fiction style", "Journalistic style",
    "Technical writing style", "Narrative style", "Descriptive style",
    "Expository style", "Persuasive style", "Poetic style",
    "Fiction style", "Non-fiction style", "Formal style",
    "Informal style", "Scriptwriting style", "Memoir style",
    "Blog writing style",
]

AUTHOR_STYLES = [
    "Ernest Hemingway style", "F. Scott Fitzgerald style",
    "Jane Austen style", "Mark Twain style", "Emily Dickinson style",
    "Edgar Allan Poe style", "Langston Hughes style",
    "Toni Morrison style", "Maya Angelou style", "J.D. Salinger style",
]


def style_modifier(prompt, style):
    """Append a writing-style or author-style modifier to a prompt.

    The book's rule: name the style explicitly instead of describing
    it in vague adjectives.
    """
    known = WRITING_STYLES + AUTHOR_STYLES
    if style not in known:
        raise ValueError(f"unknown style {style!r}")
    return f"{prompt.rstrip()} Write it in {style}."


# ---------------------------------------------------------------------------
# Prompt scoring — a checklist drawn from the lesson's rules.
# Each check is worth points; the total is out of 100.
# ---------------------------------------------------------------------------

CHECKS = [
    ("formula: context given", 12,
     lambda p: bool(re.search(r"context\s*:", p, re.I))),
    ("formula: task given", 12,
     lambda p: bool(re.search(r"task\s*:", p, re.I))),
    ("formula: instruction given", 12,
     lambda p: bool(re.search(r"instruction\s*:", p, re.I))),
    ("specific details (numbers, names, places)", 12,
     lambda p: bool(re.search(r"\d+|Paris|London|castle|forest|detective",
                              p, re.I))),
    ("length or word-count control", 10,
     lambda p: bool(re.search(r"\d+\s*(words|pages|chapters|word)",
                              p, re.I))),
    ("genre or audience named", 10,
     lambda p: bool(re.search(r"mystery|fantasy|children|romance|sci-fi|"
                              r"thriller|audience|readers", p, re.I))),
    ("tone named", 10,
     lambda p: bool(re.search(r"suspenseful|whimsical|elegant|dark|"
                              r"humorous|thought-provoking|tone", p, re.I))),
    ("style modifier named", 10,
     lambda p: bool(re.search(r"style", p, re.I))),
    ("language named", 6,
     lambda p: bool(re.search(r"English|Arabic|language", p, re.I))),
    ("iteration hook (follow-up / refine)", 6,
     lambda p: bool(re.search(r"refine|follow[- ]up|revise|next|more "
                              r"detail", p, re.I))),
]


def score_prompt(prompt):
    """Score a prompt 0-100 against the lesson checklist.

    Returns (total, [names of the checks that passed]).
    """
    passed = [name for name, _pts, fn in CHECKS if fn(prompt)]
    total = sum(pts for name, pts, fn in CHECKS if fn(prompt))
    return total, passed


def compare_prompts(vague, rewritten):
    """Score a vague prompt and its formula rewrite; return both totals."""
    before, _ = score_prompt(vague)
    after, _ = score_prompt(rewritten)
    return before, after


# ---------------------------------------------------------------------------
# Mystery-novel structure — the book's seven beats (Chapter 9).
# ---------------------------------------------------------------------------

MYSTERY_BEATS = [
    "Introduce the crime",
    "Introduce the detective",
    "Establish the setting",
    "Introduce the suspects",
    "Add clues and red herrings",
    "Build suspense",
    "Reveal the solution",
]


def mystery_outline(crime, detective, setting):
    """Return the book's mystery structure filled in with the given facts."""
    filled = {
        "Introduce the crime": crime,
        "Introduce the detective": detective,
        "Establish the setting": setting,
    }
    return [(beat, filled.get(beat, "")) for beat in MYSTERY_BEATS]


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_formula(path):
    """Diagram of the five-step secret formula as a pipeline."""
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    colours = ["#7b2d26", "#a63d2f", "#c96f2e", "#d9a441", "#4a7c59"]
    for i, (step, colour) in enumerate(zip(FORMULA_STEPS, colours)):
        x = 0.3 + i * 1.95
        box = plt.Rectangle((x, 0.8), 1.65, 1.0, facecolor=colour,
                            edgecolor="white", linewidth=2)
        ax.add_patch(box)
        ax.text(x + 0.825, 1.3, step, ha="center", va="center",
                fontsize=11, fontweight="bold", color="white")
        if i < len(FORMULA_STEPS) - 1:
            ax.annotate("", xy=(x + 1.85, 1.3), xytext=(x + 1.65, 1.3),
                        arrowprops=dict(arrowstyle="->", color="#333333",
                                        lw=2))
    ax.text(5, 2.4, "The Secret Formula — Context, Task, Instruction, "
                    "Clarify, Refine", ha="center", fontsize=13,
            fontweight="bold")
    ax.text(5, 0.35, "Each step narrows the model: vague spell in, "
                     "controlled book out.", ha="center", fontsize=10,
            color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_before_after(before, after, path):
    """Bar chart comparing a vague prompt with its formula rewrite."""
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(["Vague prompt", "Formula rewrite"], [before, after],
           color=["#b0b0b0", "#7b2d26"], width=0.55)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Checklist score / 100")
    ax.set_title("Same request, before and after the secret formula")
    for i, value in enumerate([before, after]):
        ax.text(i, value + 2, str(value), ha="center", fontsize=13,
                fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main — worked examples + self-checks
# ---------------------------------------------------------------------------

def main():
    vague = "Write a story about a detective."
    rewritten = build_prompt(
        context="A mystery novel set in a foggy coastal town with a dark "
                "secret; the reader is an adult who loves classic whodunits.",
        task="Write the opening chapter (600-800 words) in which a "
             "detective arrives in town.",
        instruction="Introduce the crime first, then the detective; plant "
                    "two clues and one red herring; end on a cliffhanger.",
        clarify="Tone: suspenseful and elegant. Write it in Narrative style. "
                "Language: English.",
        refine="If the opening feels flat, I will ask for more sensory "
               "detail about the harbour and the fog.",
    )
    before, after = compare_prompts(vague, rewritten)
    print(f"vague prompt score:    {before}/100")
    print(f"formula rewrite score: {after}/100")
    assert before < 40, "vague prompt should score low"
    assert after >= 85, "formula rewrite should score high"
    assert after > before, "rewrite must beat the vague prompt"

    # Role prompt example from the book's pattern.
    rp = role_prompt("novelist",
                     "I need to write a science-fiction novel set in "
                     "the future.")
    assert rp.startswith("I want you to act as") and "novelist" in rp
    print("role prompt:", rp)

    # Style modifier: known styles accepted, unknown rejected.
    styled = style_modifier("Write a chapter about a lighthouse keeper.",
                            "Ernest Hemingway style")
    assert styled.endswith("Write it in Ernest Hemingway style.")
    try:
        style_modifier("Write a chapter.", "Comic Sans style")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown style must raise ValueError")
    print("styles available:", len(WRITING_STYLES), "writing +",
          len(AUTHOR_STYLES), "author styles")

    # Mystery outline keeps the book's seven beats in order.
    outline = mystery_outline(
        "a murder at a remote mansion",
        "a retired detective visiting family",
        "a cliff-top mansion, one stormy night")
    assert [b for b, _ in outline] == MYSTERY_BEATS
    assert outline[0][1] == "a murder at a remote mansion"
    print("mystery beats:", len(outline))

    # Placeholders survive the builder untouched.
    templated = build_prompt(
        context="A [children's book] for readers aged [5-8].",
        task="Generate 5 titles for [children's book].",
        instruction="Keep each title under six words.")
    assert "[children's book]" in templated and "[5-8]" in templated

    figure_formula(os.path.join(HERE, "secret_formula.png"))
    figure_before_after(before, after,
                        os.path.join(HERE, "before_after.png"))
    print("figures written: secret_formula.png, before_after.png")
    print("demo OK")


if __name__ == "__main__":
    main()
