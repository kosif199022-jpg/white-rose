"""Demo for the lesson on Michael Miller's
*AI Prompt Engineering: Absolute Beginner's Guide* (Pearson, 2026).

Applies the book's rules in executable form:
  * build_prompt()   - assembles a prompt from Miller's six components
                       (task, format, topic, tone, context,
                       requirements/constraints) plus optional elements
                       (goal, role, examples) - Chapter 3.
  * score_prompt()   - grades any prompt against a checklist drawn from
                       the book's anatomy, output-spec and best-practice
                       rules (Ch. 3-4).
  * choose_strategy()- picks one of the six strategies (Ch. 5-11) from a
                       task description, with the book's trade-off.
  * refine_loop()    - simulates the Chapter 15 iterate loop: prompt,
                       response, reflect, revise - one change per round.
  * compare_prompts()- before/after comparison of a vague prompt
                       rewritten with the rules.

Also generates the two lesson figures:
  * prompt_anatomy.png - diagram of Miller's six prompt components
  * strategy_map.png   - which strategy fits which task, with the
                         cost/accuracy trade-off

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Miller's six components (Chapter 3) + optional elements
# ---------------------------------------------------------------------------

ACTION_VERBS = {
    "write", "explain", "generate", "create", "summarize", "analyze",
    "translate", "compare", "describe", "list", "tell", "draft", "review",
    "critique", "classify", "solve", "plan", "design", "compose", "edit",
}

# The six strategies (Chapter 5) and the tasks each is best for.
STRATEGIES = {
    "zero-shot": {
        "best_for": ("simple", "quick", "question", "email", "summary",
                     "translate", "chat"),
        "cost": 1, "accuracy": 2,
        "note": "fast, simple; no examples; leaves much open to interpretation",
    },
    "one-shot": {
        "best_for": ("format", "style", "example", "scholarly", "legal",
                     "specific output"),
        "cost": 2, "accuracy": 3,
        "note": "one example pins the format; needs a good example",
    },
    "few-shot": {
        "best_for": ("pattern", "list", "faq", "classify", "consistent",
                     "exact wording"),
        "cost": 3, "accuracy": 4,
        "note": "2-5 examples teach a pattern; long prompts; risk of overfit",
    },
    "role-based": {
        "best_for": ("audience", "teacher", "expert", "persona", "fiction",
                     "interview", "simulate"),
        "cost": 2, "accuracy": 3,
        "note": "persona steers tone and expertise; can carry the role's bias",
    },
    "chain-of-thought": {
        "best_for": ("math", "logic", "reasoning", "step", "deduce", "plan",
                     "word problem"),
        "cost": 3, "accuracy": 4,
        "note": "shows the steps; verbose; can hallucinate faulty reasoning",
    },
    "self-consistency": {
        "best_for": ("critical", "trust", "verify", "multiple paths",
                     "high stakes", "complex reasoning"),
        "cost": 5, "accuracy": 5,
        "note": "several paths, majority answer; slowest and most expensive",
    },
}


def choose_strategy(task: str) -> str:
    """Pick the book's recommended strategy for a task description."""
    low = task.lower()
    best, best_score = "zero-shot", 0
    for name, info in STRATEGIES.items():
        score = sum(1 for kw in info["best_for"] if kw in low)
        if score > best_score:
            best, best_score = name, score
    return best


@dataclass
class PromptSpec:
    task: str = ""            # action verb first: what the model must do
    format: str = ""          # output shape + length
    topic: str = ""           # specific subject
    tone: str = ""            # professional, friendly, scholarly, ...
    context: str = ""         # audience, situation, background
    requirements: str = ""    # must-include / must-exclude, constraints
    goal: str = ""            # optional: what the output should achieve
    role: str = ""            # optional: persona the model assumes
    examples: list = field(default_factory=list)  # optional: few-shot pairs


def build_prompt(spec: PromptSpec) -> str:
    """Assemble a complete prompt from Miller's components, in order."""
    parts = []
    if spec.role:
        parts.append(f"You are {spec.role}.")
    if spec.task:
        parts.append(spec.task)
    if spec.format:
        parts.append(f"Format: {spec.format}")
    if spec.topic:
        parts.append(f"Topic: {spec.topic}")
    if spec.tone:
        parts.append(f"Tone: {spec.tone}")
    if spec.context:
        parts.append(f"Context: {spec.context}")
    if spec.requirements:
        parts.append(f"Requirements: {spec.requirements}")
    for i, (inp, out) in enumerate(spec.examples, 1):
        parts.append(f"Example {i}:\nInput: {inp}\nOutput: {out}")
    if spec.goal:
        parts.append(f"Goal: {spec.goal}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Prompt scorer: checklist from Chapters 3-4, total out of 100.
# ---------------------------------------------------------------------------

EMPTY_ADJECTIVES = {"beautiful", "wonderful", "nice", "pretty", "great"}

CHECKS = [
    ("has_action_verb", 15, "opens with a clear action verb"),
    ("has_format", 15, "specifies the output format"),
    ("has_length", 10, "pins length in numbers (words/pages/minutes)"),
    ("has_topic_detail", 10, "topic is specific, not a bare noun"),
    ("has_tone", 10, "names a tone or style"),
    ("has_context", 10, "gives audience or background context"),
    ("has_requirements", 10, "states requirements / constraints"),
    ("has_role_or_goal", 10, "sets a role or a goal"),
    ("has_examples", 5, "includes an example (one-/few-shot)"),
    ("no_empty_adjectives", 5, "avoids bare empty adjectives"),
]


def score_prompt(prompt: str) -> dict:
    """Score a prompt 0-100 against Miller's anatomy checklist."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_action_verb"] = bool(words and words[0] in ACTION_VERBS) \
        or bool(set(words[:10]) & ACTION_VERBS)
    results["has_format"] = bool(re.search(
        r"\b(blog post|email|report|article|essay|story|poem|list|table|"
        r"json|mla|apa|letter|memo|slides|presentation|summary)\b", low))
    results["has_length"] = bool(re.search(
        r"\b\d+\s*(word|words|page|pages|minute|minutes|sentence|"
        r"paragraph|slide|second)s?\b", low))
    results["has_topic_detail"] = len(re.findall(r"[a-z]+", low)) >= 12
    results["has_tone"] = bool(re.search(
        r"\b(professional|friendly|scholarly|formal|casual|academic|"
        r"conversational|humorous|concise|warm|persuasive)\b", low))
    results["has_context"] = "context:" in low or "audience" in low \
        or "for a" in low or "for an" in low
    results["has_requirements"] = "requirement" in low or "include" in low \
        or "avoid" in low or "must" in low
    results["has_role_or_goal"] = ("you are" in low or "act as" in low
                                   or "goal:" in low)
    results["has_examples"] = "example" in low
    bare = [w for w in EMPTY_ADJECTIVES if re.search(
        r"\b" + w + r"\b", low)]
    results["no_empty_adjectives"] = not bare
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    detail = {name: (weight if results[name] else 0)
              for name, weight, _ in CHECKS}
    return {"score": total, "checks": results, "detail": detail,
            "missing": [name for name, _, _ in CHECKS if not results[name]]}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague prompt and its rewritten version; the rewrite must win."""
    b, a = score_prompt(before), score_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"],
            "before_missing": b["missing"], "after_missing": a["missing"]}


# ---------------------------------------------------------------------------
# Refine loop (Chapter 15): one change per round, re-score each time.
# ---------------------------------------------------------------------------

def refine_loop(start: str, revisions: list) -> list:
    """Apply one revision per round; return the score history.

    Each revision is (label, new_prompt). The loop mirrors the book's
    prompt -> response -> reflect -> revise cycle with one variable
    changed per round.
    """
    history = [("draft 0", score_prompt(start)["score"])]
    for label, new_prompt in revisions:
        history.append((label, score_prompt(new_prompt)["score"]))
    # Scores must never go down in a well-run loop (each revision fixes
    # one identified weakness).
    for (_, prev), (_, cur) in zip(history, history[1:]):
        assert cur >= prev, f"revision made the prompt worse: {prev} -> {cur}"
    return history


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_anatomy(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    layers = [
        ("TASK", "action verb first — what the model must do", "#1f4e79"),
        ("FORMAT", "output shape + length in numbers", "#2e75b6"),
        ("TOPIC", "specific subject, narrowed with detail", "#5b9bd5"),
        ("TONE", "professional / friendly / scholarly / …", "#70ad47"),
        ("CONTEXT", "audience, situation, background, level", "#ed7d31"),
        ("REQUIREMENTS", "must-include / must-exclude / constraints", "#7030a0"),
        ("OPTIONAL", "goal · role · examples", "#808080"),
    ]
    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(layers) + 1)
    ax.axis("off")
    ax.set_title("Anatomy of a prompt — Miller, Ch. 3",
                 fontsize=13, fontweight="bold", pad=14)
    for i, (name, desc, color) in enumerate(layers):
        y = len(layers) - i
        width = 9.0 - i * 0.55
        box = FancyBboxPatch((0.5 + i * 0.28, y - 0.72), width, 0.72,
                             boxstyle="round,pad=0.06", facecolor=color,
                             edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(0.5 + i * 0.28 + width / 2, y - 0.36,
                f"{name}  —  {desc}", ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
    ax.text(5, 0.25, "Six components, in order — a prompt missing one leaves "
                     "the model guessing.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_strategy_map(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(STRATEGIES.keys())
    cost = [STRATEGIES[n]["cost"] for n in names]
    accuracy = [STRATEGIES[n]["accuracy"] for n in names]
    labels = ["zero-shot", "one-shot", "few-shot",
              "role-based", "chain-of-thought", "self-consistency"]

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    x = range(len(names))
    w = 0.38
    ax.bar([i - w / 2 for i in x], cost, w, label="Cost (1=cheap, 5=expensive)",
           color="#c0392b")
    ax.bar([i + w / 2 for i in x], accuracy, w,
           label="Accuracy on hard tasks (1-5)", color="#27ae60")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
    ax.set_ylim(0, 5.6)
    ax.set_ylabel("Relative score (1-5)")
    ax.set_title("The six strategies — cost vs. accuracy (Miller, Ch. 5)",
                 fontsize=11, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    # --- Build a full prompt from Miller's six components (Ch. 3) ---
    spec = PromptSpec(
        role="a friendly tech blogger writing for beginners",
        task="Write a blog post about the top 5 video game consoles",
        format="3 paragraphs, about 500 words, with a bulleted list",
        topic="video game consoles for first-time buyers",
        tone="conversational and friendly",
        context="for readers in Cairo who own no console yet",
        requirements="include prices in Egyptian pounds; avoid jargon",
        goal="convince the reader to pick one console and buy it",
        examples=[("Topic: chess", "a 1 paragraph beginner guide.")],
    )
    full = build_prompt(spec)
    assert "You are a friendly tech blogger" in full
    assert "Format:" in full and "Requirements:" in full
    assert "Example 1" in full and "Goal:" in full

    # --- Vague vs. rewritten (Ch. 2, Table 2.1 pattern) ---
    vague = "Write a blog post about video game consoles."
    result = compare_prompts(vague, full)
    assert result["after"] > result["before"], "rewrite must outscore the vague prompt"
    assert result["after"] >= 70, f"rewrite scored only {result['after']}"

    # --- Strategy picker (Ch. 5) ---
    assert choose_strategy("solve this math word problem step by step") == \
        "chain-of-thought"
    assert choose_strategy("classify these reviews as positive or negative") == \
        "few-shot"
    assert choose_strategy("explain gravity like a teacher for children") == \
        "role-based"
    assert choose_strategy("write a quick email to my aunt") == "zero-shot"
    assert choose_strategy("verify this critical answer with multiple paths") == \
        "self-consistency"
    assert choose_strategy("write a report in the style of this example") == \
        "one-shot"

    # --- Refine loop (Ch. 15): one change per round, scores never fall ---
    draft0 = "Write something about recycling."
    draft1 = ("Write a 500-word article about local recycling resources.")
    draft2 = ("Write a 500-word article for a neighbourhood newspaper about "
              "local recycling resources, at an 8th grade reading level.")
    draft3 = ("Write a 500-word article for a neighbourhood newspaper about "
              "local recycling resources, at an 8th grade reading level. "
              "Tone: friendly and professional. Context: for residents who "
              "have never recycled. Requirements: include drop-off locations "
              "and opening hours; avoid jargon.")
    history = refine_loop(draft0, [("add format+length", draft1),
                                   ("add audience+level", draft2),
                                   ("add tone+context+requirements", draft3)])
    assert history[-1][1] >= 70, f"final draft scored only {history[-1][1]}"

    # --- Empty-adjective check (Ch. 18 best practice) ---
    bad_image = "Generate a beautiful picture of a dog."
    assert score_prompt(bad_image)["checks"]["no_empty_adjectives"] is False
    good_image = ("Generate a photorealistic image of a fluffy golden "
                  "retriever puppy sitting in a sunny garden.")
    assert score_prompt(good_image)["checks"]["no_empty_adjectives"] is True

    # --- Figures ---
    figure_anatomy(os.path.join(HERE, "prompt_anatomy.png"))
    figure_strategy_map(os.path.join(HERE, "strategy_map.png"))
    assert os.path.getsize(os.path.join(HERE, "prompt_anatomy.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "strategy_map.png")) > 1000

    print(json.dumps({
        "vague_prompt_score": result["before"],
        "rewritten_prompt_score": result["after"],
        "improvement": result["improvement"],
        "before_missing": result["before_missing"],
        "after_missing": result["after_missing"],
        "refine_history": history,
        "strategy_for_math": choose_strategy("solve this math word problem"),
        "strategy_for_classify": choose_strategy("classify these reviews"),
        "figures": ["prompt_anatomy.png", "strategy_map.png"],
    }, indent=2))
    print("\n--- Full prompt built from Miller's six components ---\n" + full)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
