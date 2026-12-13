"""Demo for the lesson on Google's Prompt Engineering Guide (Feb 2025).

Applies the book's rules in executable form:
  * build_prompt()  - assembles a prompt from its components
                      (system, role, context, task, few-shot examples,
                      output spec, config) - the book's prompt anatomy.
  * score_prompt()  - grades any prompt against a checklist derived
                      from the book's best practices (specificity,
                      examples, output format, positive instructions,
                      variables, length control, CoT trigger, config).
  * compare_prompts() - before/after comparison of a vague prompt
                      rewritten with the rules.
  * suggest_config() - the book's starting-point sampling settings.

Also generates the two lesson figures:
  * prompt_anatomy.png  - diagram of the prompt's components
  * before_after.png     - bar chart of before/after scores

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
# The book's starting-point sampling configs (p. 11-12 of the guide)
# ---------------------------------------------------------------------------

CONFIGS = {
    "balanced": {"temperature": 0.2, "top_p": 0.95, "top_k": 30},
    "creative": {"temperature": 0.9, "top_p": 0.99, "top_k": 40},
    "factual": {"temperature": 0.1, "top_p": 0.90, "top_k": 20},
    "single_answer": {"temperature": 0.0, "top_p": 1.0, "top_k": 1},
}


def suggest_config(goal: str) -> dict:
    """Pick a sampling config from the task goal, per the guide's table."""
    goal = goal.lower()
    if any(w in goal for w in ("creative", "story", "brainstorm", "poem", "invent")):
        return dict(CONFIGS["creative"])
    if any(w in goal for w in ("math", "answer", "classify", "exact", "fact")):
        return dict(CONFIGS["single_answer"]) if "single" in goal or "math" in goal \
            else dict(CONFIGS["factual"])
    return dict(CONFIGS["balanced"])


# ---------------------------------------------------------------------------
# Prompt builder: the guide's anatomy (system / role / context / task /
# examples / output spec), rendered as one assembled prompt.
# ---------------------------------------------------------------------------

@dataclass
class PromptSpec:
    system: str = ""          # big-picture purpose + output rules
    role: str = ""            # persona whose voice/expertise to adopt
    context: str = ""         # task-specific background
    task: str = ""            # the instruction, action verb first
    examples: list = field(default_factory=list)  # few-shot (input, output)
    output_format: str = ""   # exact shape: JSON schema, length, labels
    variables: dict = field(default_factory=dict)  # {name: value}


def build_prompt(spec: PromptSpec) -> str:
    """Assemble a complete prompt from its components, in the guide's order."""
    parts = []
    if spec.system:
        parts.append(f"System: {spec.system}")
    if spec.role:
        parts.append(f"You are {spec.role}.")
    if spec.context:
        parts.append(f"Context: {spec.context}")
    task = spec.task
    for name, value in spec.variables.items():
        task = task.replace("{" + name + "}", str(value))
    parts.append(task)
    for i, (inp, out) in enumerate(spec.examples, 1):
        parts.append(f"Example {i}:\nInput: {inp}\nOutput: {out}")
    if spec.output_format:
        parts.append(f"Return the output as follows: {spec.output_format}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Prompt scorer: checklist checks, each worth points, total out of 100.
# ---------------------------------------------------------------------------

ACTION_VERBS = {
    "act", "analyze", "categorize", "classify", "contrast", "compare",
    "create", "describe", "define", "evaluate", "extract", "find",
    "generate", "identify", "list", "measure", "organize", "parse",
    "pick", "predict", "provide", "rank", "recommend", "return",
    "retrieve", "rewrite", "select", "show", "sort", "summarize",
    "translate", "write",
}

CHECKS = [
    ("has_action_verb", 10, "opens with a clear action verb"),
    ("has_role_or_system", 10, "sets a role or system purpose"),
    ("has_context", 10, "gives task-specific context"),
    ("specific_output", 15, "specifies the output (length, shape, labels)"),
    ("has_examples", 15, "includes one-shot / few-shot examples"),
    ("positive_instructions", 10, "uses positive instructions, not bans"),
    ("uses_variables", 5, "uses {variables} instead of hard-coded values"),
    ("length_control", 5, "controls output length"),
    ("structured_format", 10, "asks for a structured format (JSON/schema)"),
    ("cot_trigger", 10, "asks for step-by-step reasoning when reasoning is needed"),
]


def score_prompt(prompt: str) -> dict:
    """Score a prompt 0-100 against the guide's best-practice checklist."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_action_verb"] = bool(words and words[0] in ACTION_VERBS) or \
        bool(set(words[:8]) & ACTION_VERBS)
    results["has_role_or_system"] = ("you are" in low or "act as" in low
                                      or low.startswith("system:"))
    results["has_context"] = "context:" in low
    results["specific_output"] = bool(re.search(
        r"\b(\d+\s*(paragraph|sentence|word|bullet|item|line)s?|json|uppercase|"
        r"only return|exactly|at most|no more than)\b", low))
    results["has_examples"] = "example" in low
    results["positive_instructions"] = not bool(re.search(
        r"\b(do not|don't|never|avoid|no )\b", low)) or "only" in low
    results["uses_variables"] = bool(re.search(r"\{[a-z_]+\}", prompt))
    results["length_control"] = bool(re.search(
        r"\b(\d+\s*(paragraph|word|sentence)s?|tweet length|in one paragraph)\b", low))
    results["structured_format"] = "json" in low or "schema" in low
    results["cot_trigger"] = "step by step" in low or "think step" in low
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    detail = {name: (weight if results[name] else 0)
              for name, weight, _ in CHECKS}
    return {"score": total, "checks": results, "detail": detail}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague prompt and its rewritten version; the rewrite must win."""
    b, a = score_prompt(before), score_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"],
            "before_detail": b["detail"], "after_detail": a["detail"]}


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_anatomy(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    layers = [
        ("SYSTEM", "big-picture purpose + output rules", "#1f4e79"),
        ("ROLE", "persona: voice, expertise, tone", "#2e75b6"),
        ("CONTEXT", "task-specific background facts", "#5b9bd5"),
        ("TASK", "instruction, action verb first", "#70ad47"),
        ("EXAMPLES", "few-shot: 3-5 diverse, incl. edge cases", "#ed7d31"),
        ("OUTPUT SPEC", "format, length, labels, JSON schema", "#7030a0"),
        ("CONFIG", "temperature / top-K / top-P / token limit", "#808080"),
    ]
    fig, ax = plt.subplots(figsize=(9, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(layers) + 1)
    ax.axis("off")
    ax.set_title("Anatomy of a prompt — Google Prompt Engineering Guide",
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
    ax.text(5, 0.25, "Read top to bottom: purpose first, task second, format last.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_before_after(before: int, after: int, path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4.6))
    bars = ax.bar(["Before\n(vague prompt)", "After\n(rewritten with the rules)"],
                  [before, after], color=["#c0392b", "#27ae60"], width=0.55)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Checklist score / 100")
    ax.set_title("Before / after: the same task, rewritten with the guide's rules",
                 fontsize=11, fontweight="bold")
    for bar, value in zip(bars, [before, after]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 2, str(value),
                ha="center", fontsize=13, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    vague = "Write a blog post about video game consoles."
    spec = PromptSpec(
        system="Return only the requested output, in valid JSON.",
        role="a friendly tech blogger writing for beginners",
        context="The reader owns no console yet and wants buying advice.",
        task="Write a 3 paragraph blog post about the top 5 video game "
             "consoles for {city} readers.",
        variables={"city": "Cairo"},
        examples=[("Topic: chess", "Output: a 1 paragraph beginner guide."),
                  ("Topic: cameras", "Output: a 1 paragraph beginner guide.")],
        output_format='JSON: {"title": string, "paragraphs": [string, string, string]}',
    )
    rewritten = build_prompt(spec)
    assert "{city}" not in rewritten and "Cairo" in rewritten, "variables not substituted"
    assert "Example 1" in rewritten and "JSON" in rewritten

    result = compare_prompts(vague, rewritten)
    assert result["after"] > result["before"], "rewrite must outscore the vague prompt"
    assert result["after"] >= 70, f"rewrite scored only {result['after']}"

    # Config suggestions follow the book's starting points.
    assert suggest_config("write a creative story") == CONFIGS["creative"]
    assert suggest_config("solve this math problem") == CONFIGS["single_answer"]
    assert suggest_config("summarize this article") == CONFIGS["balanced"]

    # Few-shot classification prompt, the book's Table 2 pattern.
    few = PromptSpec(
        task="Classify movie reviews as POSITIVE, NEUTRAL or NEGATIVE.",
        examples=[('Review: "A masterpiece."', "Sentiment: POSITIVE"),
                  ('Review: "I could not finish it."', "Sentiment: NEGATIVE"),
                  ('Review: "It was fine."', "Sentiment: NEUTRAL")],
        output_format="Only return the label in uppercase.",
    )
    few_text = build_prompt(few)
    assert few_text.count("Example") == 3

    # Chain-of-thought trigger on a reasoning task.
    cot = score_prompt("When I was 3, my partner was 3 times my age. "
                       "Now I am 20. How old is my partner? "
                       "Let's think step by step.")
    assert cot["checks"]["cot_trigger"] is True

    figure_anatomy(os.path.join(HERE, "prompt_anatomy.png"))
    figure_before_after(result["before"], result["after"],
                        os.path.join(HERE, "before_after.png"))
    assert os.path.getsize(os.path.join(HERE, "prompt_anatomy.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "before_after.png")) > 1000

    print(json.dumps({
        "vague_prompt_score": result["before"],
        "rewritten_prompt_score": result["after"],
        "improvement": result["improvement"],
        "config_creative": suggest_config("write a creative story"),
        "config_math": suggest_config("solve this math problem"),
        "figures": ["prompt_anatomy.png", "before_after.png"],
    }, indent=2))
    print("\n--- Rewritten prompt ---\n" + rewritten)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
