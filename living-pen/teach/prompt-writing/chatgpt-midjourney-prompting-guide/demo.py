"""Demo for the lesson on Colt Steele's
*ChatGPT & Midjourney Prompting Guide* (Scribd document 699128140).

Applies the guide's rules in executable form:
  * build_prompt()   - assembles a prompt from Steele's four ingredients
                       (1 initial context, 2 instruction(s), 3 input data,
                       4 constraints and format), in that order.
  * check_prompt()   - scores any prompt 0-100 against a checklist drawn
                       from the lesson (four ingredients + format + length
                       in numbers + no bare instruction).
  * n-shot builders  - zero_shot(), one_shot(), few_shot() sentiment
                       prompts using the guide's own Arsenal example.
  * choose_shots()   - picks zero / one / few-shot by task description.
  * parameter_preset()- the guide's advanced parameters (temperature,
                       top-p, frequency penalty, presence penalty) with
                       the book's ranges and defaults, per job type.
  * code_prompts()   - the guide's five recommended coding phrasings.

Also generates the two lesson figures:
  * four_ingredients.png - Steele's four ingredients in order
  * parameters.png       - the four advanced parameters and their ranges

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
# Steele's four ingredients (in order) + the guide's worked vocabulary
# ---------------------------------------------------------------------------

INSTRUCTION_VERBS = {
    "write", "explain", "generate", "create", "summarize", "analyze",
    "translate", "compare", "describe", "list", "respond", "classify",
    "draft", "review", "critique", "solve", "plan", "design", "compose",
    "edit", "show", "depict", "paint", "convert", "identify", "suggest",
}

MEDIUM_TOKENS = {
    "photorealistic", "illustration", "painting", "oil", "watercolour",
    "watercolor", "digital art", "cinematic", "studio", "photograph",
    "3d render", "anime", "sketch",
}

FORMAT_TOKENS = {
    "csv", "json", "markdown", "table", "list", "histogram",
    "scatter plot", "bar graph", "bullet", "9:16", "16:9", "--ar",
}

# The guide's five recommended coding phrasings (Rule 29).
CODE_PHRASES = [
    "Generate a function to perform {task}.",
    "Identify the errors in this code snippet: {code}",
    "What does this error mean? {error}",
    "Suggest enhancements for this algorithm: {code}",
    "Convert this Python code to {language}: {code}",
]


@dataclass
class PromptSpec:
    """Steele's four ingredients, in the guide's order."""
    context: str = ""       # (1) initial context / role: "Act as ..."
    instruction: str = ""   # (2) the instruction(s): the task itself
    data: str = ""          # (3) input data the model needs
    constraints: str = ""   # (4) constraints and format


def build_prompt(spec: PromptSpec) -> str:
    """Assemble a prompt from Steele's four ingredients, in order."""
    parts = []
    if spec.context:
        parts.append(f"(1) Context: {spec.context}")
    if spec.instruction:
        parts.append(f"(2) Instruction: {spec.instruction}")
    if spec.data:
        parts.append(f"(3) Input data: {spec.data}")
    if spec.constraints:
        parts.append(f"(4) Constraints and format: {spec.constraints}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Prompt checker: the four ingredients + format + measurable length.
# ---------------------------------------------------------------------------

CHECKS = [
    ("has_context", 25, "names an initial context / role (Act as ...)"),
    ("has_instruction", 25, "states the instruction with an action verb"),
    ("has_data", 20, "supplies input data"),
    ("has_constraints", 15, "states measurable constraints"),
    ("has_format", 15, "names the output format"),
]


def check_prompt(prompt: str) -> dict:
    """Score a prompt 0-100 against Steele's four-ingredient checklist."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_context"] = ("act as" in low or "you are" in low
                              or "context:" in low
                              or bool(set(words) & MEDIUM_TOKENS))
    results["has_instruction"] = bool(set(words[:12]) & INSTRUCTION_VERBS) \
        or "instruction:" in low
    results["has_data"] = ("input data:" in low or "here is" in low
                           or "```" in prompt or '"' in prompt
                           or "article text" in low or "email:" in low)
    results["has_constraints"] = bool(re.search(
        r"\b\d+\s*(word|words|sentence|sentences|character|characters|"
        r"paragraph|paragraphs|bullet|bullets)\b", low)) \
        or "only" in low or "no more than" in low or "as concisely" in low \
        or "constraints" in low
    results["has_format"] = bool(set(low.split()) & FORMAT_TOKENS) \
        or "format:" in low or "formatted as" in low
    total = sum(w for name, w, _ in CHECKS if results[name])
    return {"score": total, "checks": results,
            "missing": [name for name, _, _ in CHECKS if not results[name]]}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague prompt and its four-ingredient rewrite."""
    b, a = check_prompt(before), check_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"],
            "before_missing": b["missing"], "after_missing": a["missing"]}


# ---------------------------------------------------------------------------
# N-shot prompting (guide's sentiment examples)
# ---------------------------------------------------------------------------

ONE_SHOT_PAIR = ("Arsenal completely gave up on winning the league "
                 "this year", "Negative")


def zero_shot(tweet: str) -> str:
    """Zero-shot: bare instruction, no examples (guide's Vini tweet)."""
    return (f"Classify the sentiment in the following tweet: {tweet}")


def one_shot(tweet: str) -> str:
    """One-shot: role + one input/output pair, then the new input."""
    example_in, example_out = ONE_SHOT_PAIR
    return ("You are a sentiment analysis assistant. Given a tweet, "
            "respond with the overall sentiment of that tweet.\n\n"
            f"Input: \"{example_in}\"\nOutput: {example_out}\n\n"
            f"Input: \"{tweet}\"\nOutput:")


def few_shot(tweets: list) -> str:
    """Few-shot: role + several labelled pairs, then the new input."""
    pairs = [ONE_SHOT_PAIR,
             ("At least I'm looking forward to next season. "
              "Come on Arsenal!", "Positive"),
             ("The referee ruined a perfectly good match.", "Negative")]
    lines = ["You are a sentiment analysis assistant. Given a tweet, "
             "respond with Positive or Negative."]
    for inp, out in pairs:
        lines.append(f"Input: \"{inp}\"\nOutput: {out}")
    for tweet in tweets:
        lines.append(f"Input: \"{tweet}\"\nOutput:")
    return "\n\n".join(lines)


def choose_shots(task: str) -> str:
    """Pick zero / one / few-shot by the task description (Rule 19)."""
    low = task.lower()
    if any(k in low for k in ("pattern", "multi-part", "blog post", "house style",
                             "takeaways", "several parts", "consistent format")):
        return "few-shot"
    if any(k in low for k in ("format", "label", "style", "one word",
                             "specific output")):
        return "one-shot"
    return "zero-shot"


# ---------------------------------------------------------------------------
# Advanced parameters (guide's Playground / API knobs)
# ---------------------------------------------------------------------------

PARAMETER_RANGES = {
    "temperature": (0.0, 2.0, 1.0),
    "top_p": (0.0, 1.0, 1.0),
    "frequency_penalty": (-2.0, 2.0, 0.0),
    "presence_penalty": (-2.0, 2.0, 0.0),
}

# The guide's stated useful ranges: frequency/presence penalty 0.1-1.
PRESETS = {
    "factual": {"temperature": 0.0, "top_p": 0.2,
                "frequency_penalty": 0.0, "presence_penalty": 0.0,
                "note": "one right answer: deterministic, no surprises"},
    "creative": {"temperature": 1.2, "top_p": 0.9,
                 "frequency_penalty": 0.5, "presence_penalty": 0.6,
                 "note": "variety is the point: high randomness + penalties"},
    "repetitive_fix": {"temperature": 0.7, "top_p": 1.0,
                       "frequency_penalty": 0.8, "presence_penalty": 0.5,
                       "note": "stuck on one phrase: penalise repetition"},
}


def parameter_preset(job: str) -> dict:
    """Return the guide's parameter preset for a job type, validated."""
    if job not in PRESETS:
        raise ValueError(f"unknown job {job!r}; use one of {sorted(PRESETS)}")
    preset = {k: v for k, v in PRESETS[job].items() if k != "note"}
    for name, value in preset.items():
        lo, hi, _default = PARAMETER_RANGES[name]
        assert lo <= value <= hi, f"{name}={value} outside {lo}-{hi}"
    if job in ("creative", "repetitive_fix"):
        assert 0.1 <= preset["frequency_penalty"] <= 1.0
        assert 0.1 <= preset["presence_penalty"] <= 1.0
    return {"job": job, **preset, "note": PRESETS[job]["note"]}


def code_prompts(task: str, code: str = "def f(x):\n    return x",
                 error: str = "NameError: name 'x' is not defined",
                 language: str = "Scala") -> list:
    """Fill the guide's five recommended coding phrasings."""
    return [p.format(task=task, code=code, error=error,
                     language=language) for p in CODE_PHRASES]


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_four_ingredients(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    steps = [
        ("1. INITIAL CONTEXT", "the role — 'Act as a ...'", "#1f4e79"),
        ("2. INSTRUCTION(S)", "the task itself — respond / translate / write", "#2e75b6"),
        ("3. INPUT DATA", "the material to work on — email / text / job ad", "#5b9bd5"),
        ("4. CONSTRAINTS & FORMAT", "length, level, CSV / JSON / table", "#70ad47"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(steps) + 1.2)
    ax.axis("off")
    ax.set_title("Steele's four ingredients of a good prompt — in order",
                 fontsize=13, fontweight="bold", pad=14)
    for i, (name, desc, color) in enumerate(steps):
        y = len(steps) - i + 0.2
        box = FancyBboxPatch((0.6, y - 0.7), 8.8, 0.7,
                             boxstyle="round,pad=0.06", facecolor=color,
                             edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(5, y - 0.35, f"{name}  —  {desc}", ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        if i < len(steps) - 1:
            ax.annotate("", xy=(5, y - 1.05), xytext=(5, y - 0.85),
                        arrowprops=dict(arrowstyle="->", color="#444444",
                                        lw=1.5))
    ax.text(5, 0.25, "A prompt missing one ingredient hands the model a "
                     "free choice it will make badly.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_parameters(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = ["Temperature\n(0-2, default 1)", "Top P\n(0-1, default 1)",
             "Frequency penalty\n(0.1-1 to reduce repetition)",
             "Presence penalty\n(0.1-1 for more variation)"]
    factual = [0.0, 0.2, 0.0, 0.0]
    creative = [1.2, 0.9, 0.5, 0.6]
    x = range(len(names))
    w = 0.38
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar([i - w / 2 for i in x], factual, w,
           label="Factual job (deterministic)", color="#2e75b6")
    ax.bar([i + w / 2 for i in x], creative, w,
           label="Creative job (varied)", color="#ed7d31")
    ax.set_xticks(list(x))
    ax.set_xticklabels(names, fontsize=9)
    ax.set_ylim(0, 1.5)
    ax.set_ylabel("Setting value")
    ax.set_title("Steele's advanced parameters — factual vs. creative presets",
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
    # --- Build a full prompt from Steele's four ingredients ---
    spec = PromptSpec(
        context="Act as a news article summarizer.",
        instruction="Create a summary of the main points of the article.",
        data="Here is the article text: \"Local libraries will extend "
             "opening hours next month.\"",
        constraints="2 sentence overview, then 4-6 bullet points. No direct "
                    "quotes. No more than 100 words. Format: Markdown.",
    )
    full = build_prompt(spec)
    assert full.startswith("(1) Context:")
    assert "(2) Instruction:" in full and "(3) Input data:" in full
    assert "(4) Constraints and format:" in full

    # --- Vague vs. rewritten (Rule 9) ---
    vague = "Summarize this article."
    result = compare_prompts(vague, full)
    assert result["after"] > result["before"], \
        "rewrite must outscore the vague prompt"
    assert result["after"] == 100, f"full prompt scored {result['after']}"
    assert result["before"] < 50, f"vague prompt scored {result['before']}"

    # --- N-shot builders (Rules 16-18) ---
    tweet = "At least I'm looking forward to next season. Come on Arsenal!"
    zs = zero_shot(tweet)
    assert "Classify the sentiment" in zs and "Arsenal" in zs
    os_ = one_shot(tweet)
    assert "You are a sentiment analysis assistant" in os_
    assert "Arsenal completely gave up" in os_ and "Output: Negative" in os_
    fs = few_shot([tweet])
    assert fs.count("Output:") == 4  # three examples + the new input

    # --- Shot picker (Rule 19) ---
    assert choose_shots("classify these tweets as positive or negative") \
        == "zero-shot"
    assert choose_shots("write it in a specific output format, one word") \
        == "one-shot"
    assert choose_shots("write a blog post with title, abstract and 3 key "
                        "takeaways in a consistent format") == "few-shot"

    # --- Parameter presets (Rules 30-33) ---
    factual = parameter_preset("factual")
    assert factual["temperature"] == 0.0 and factual["top_p"] == 0.2
    creative = parameter_preset("creative")
    assert creative["temperature"] > 1.0
    assert 0.1 <= creative["frequency_penalty"] <= 1.0
    assert 0.1 <= creative["presence_penalty"] <= 1.0
    fixed = parameter_preset("repetitive_fix")
    assert fixed["frequency_penalty"] >= 0.5
    try:
        parameter_preset("unknown-job")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown job must raise ValueError")

    # --- The five recommended coding phrasings (Rule 29) ---
    phrases = code_prompts("random prime numbers")
    assert len(phrases) == 5
    assert phrases[0].startswith("Generate a function to perform")
    assert "What does this error mean?" in phrases[2]
    assert phrases[4].endswith("Convert this Python code to Scala: "
                                "def f(x):\n    return x") or \
        "Convert this Python code to Scala" in phrases[4]

    # --- Image-prompt transfer (Rule 34): four ingredients still apply ---
    image_spec = PromptSpec(
        context="Act as a photorealistic portrait photographer, studio light.",
        instruction="Show a girl with a long brown braid in a burgundy coat "
                    "and red boots standing in the rain.",
        data="Girl: long brown braid, burgundy coat, red boots. "
             "Setting: rainy city street at dusk.",
        constraints="9:16 vertical. Warm palette. No text.",
    )
    image_prompt = build_prompt(image_spec)
    assert check_prompt(image_prompt)["score"] == 100
    bare_image = "Draw a girl."
    assert check_prompt(bare_image)["score"] < 50

    # --- Figures ---
    figure_four_ingredients(os.path.join(HERE, "four_ingredients.png"))
    figure_parameters(os.path.join(HERE, "parameters.png"))
    assert os.path.getsize(os.path.join(HERE, "four_ingredients.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "parameters.png")) > 1000

    print(json.dumps({
        "vague_prompt_score": result["before"],
        "rewritten_prompt_score": result["after"],
        "improvement": result["improvement"],
        "before_missing": result["before_missing"],
        "after_missing": result["after_missing"],
        "zero_shot_prompt": zs,
        "one_shot_uses_arsenal_example": "Arsenal completely gave up" in os_,
        "few_shot_output_slots": fs.count("Output:"),
        "shot_for_classify": choose_shots("classify these tweets"),
        "shot_for_blog_post": choose_shots("write a blog post with title, "
                                           "abstract and 3 key takeaways"),
        "factual_preset": factual,
        "creative_preset": creative,
        "repetitive_fix_preset": fixed,
        "code_phrases": phrases,
        "image_prompt_score": check_prompt(image_prompt)["score"],
        "bare_image_prompt_score": check_prompt(bare_image)["score"],
        "figures": ["four_ingredients.png", "parameters.png"],
    }, indent=2))
    print("\n--- Full prompt built from Steele's four ingredients ---\n" + full)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
