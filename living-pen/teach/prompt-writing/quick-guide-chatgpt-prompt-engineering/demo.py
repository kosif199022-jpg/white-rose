"""Demo for the lesson on Sabit Ekin's
"Quick Guide to ChatGPT Prompt Engineering" (Scribd doc 647848099).

Applies the guide's rules in executable form:
  * build_prompt()      - assembles a prompt from role, context, task,
                          examples, explicit constraints, output spec and
                          verbosity (the guide's Sections 3.1-3.5).
  * classify_question() - System 1 (fast, factual) vs System 2 (slow,
                          analytical) routing (Section 3.4).
  * suggest_sampling()  - temperature / max_tokens picks from the task
                          goal (Section 5.1; low temp 0.2 factual,
                          high temp 1.0 creative, as in the guide).
  * estimate_tokens()   - rough words -> tokens budget check, so a low
                          token limit never silently truncates an answer.
  * build_chain()       - prompt chaining for multi-turn conversations
                          (Section 5.2): each step feeds the previous
                          answer into the next, narrower question.
  * flag_ambiguity()    - spots vague or contradictory prompts and
                          drafts the clarifying question (Section 5.4).
  * score_prompt()      - grades any prompt 0-100 against a checklist
                          drawn from the guide (clarity, constraints,
                          examples, verbosity, role, domain vocabulary,
                          inclusive wording, System 2 trigger).
  * external_data_prompt() - the guide's Section 4.3 pattern: fetch
                          fresh data first (here a local stand-in), then
                          hand the facts to the model to summarise.

Also generates the two lesson figures:
  * temperature-spectrum.png - determinism vs creativity across
    temperature 0.0-1.0, with the guide's 0.2 / 1.0 markers.
  * before-after-chain.png   - checklist score of a vague prompt vs its
    rewrite, plus the three-step chain that deepens it.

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
# Prompt builder: role + context + task + examples + constraints + output
# ---------------------------------------------------------------------------

@dataclass
class PromptSpec:
    role: str = ""            # persona whose expertise to borrow
    context: str = ""         # background facts the model needs
    task: str = ""            # the instruction, specific verb first
    examples: list = field(default_factory=list)  # (input, output) pairs
    constraints: list = field(default_factory=list)  # length/format/scope
    output_format: str = ""   # exact shape of the answer
    verbosity: str = ""       # "brief" or "detailed"


def build_prompt(spec: PromptSpec) -> str:
    """Assemble a complete prompt in the guide's recommended order."""
    parts = []
    if spec.role:
        parts.append(f"Act as {spec.role}.")
    if spec.context:
        parts.append(f"Context: {spec.context}")
    parts.append(spec.task)
    for i, (inp, out) in enumerate(spec.examples, 1):
        parts.append(f"Example {i}:\nInput: {inp}\nOutput: {out}")
    for constraint in spec.constraints:
        parts.append(f"Constraint: {constraint}")
    if spec.verbosity:
        parts.append(f"Answer in a {spec.verbosity} style.")
    if spec.output_format:
        parts.append(f"Return the output as follows: {spec.output_format}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# System 1 vs System 2 routing (guide Section 3.4)
# ---------------------------------------------------------------------------

SYSTEM2_MARKERS = {
    "discuss", "compare", "evaluate", "weigh", "advantages", "disadvantages",
    "analyse", "analyze", "trade-off", "tradeoff", "pros and cons",
    "scenario", "imagine", "why", "how would", "what if", "decide",
}

SYSTEM1_MARKERS = {
    "what is the capital", "who is", "when did", "where is", "how many",
    "list the", "name the", "define",
}


def classify_question(prompt: str) -> str:
    """Return 'system1' for fast factual questions, 'system2' for analysis."""
    low = prompt.lower()
    if any(m in low for m in SYSTEM2_MARKERS):
        return "system2"
    if any(m in low for m in SYSTEM1_MARKERS):
        return "system1"
    # Long prompts with several clauses usually ask for reasoning.
    if len(low.split()) > 25 and (" and " in low or " or " in low):
        return "system2"
    return "system1"


# ---------------------------------------------------------------------------
# Temperature and token control (guide Section 5.1 + 4.4)
# ---------------------------------------------------------------------------

SAMPLING = {
    "factual": {"temperature": 0.2, "note": "focused, deterministic"},
    "creative": {"temperature": 1.0, "note": "diverse, surprising"},
    "balanced": {"temperature": 0.7, "note": "middle ground"},
}


def suggest_sampling(goal: str) -> dict:
    """Pick temperature from the task goal, per the guide's 0.2 / 1.0 poles."""
    goal = goal.lower()
    if any(w in goal for w in ("poem", "story", "brainstorm", "invent",
                               "creative", "slogan", "name ideas")):
        return dict(SAMPLING["creative"])
    if any(w in goal for w in ("fact", "summarise", "summarize", "list",
                               "extract", "classify", "code", "explain")):
        return dict(SAMPLING["factual"])
    return dict(SAMPLING["balanced"])


def estimate_tokens(text: str) -> int:
    """Rough budget: ~1.3 tokens per English word (guide: tokens are
    words or word pieces; a low max_tokens truncates, it does not shorten)."""
    words = len(text.split())
    return int(words * 1.3) + 1


def token_budget_ok(prompt: str, max_tokens: int, expected_words: int) -> bool:
    """True only if max_tokens covers the answer the prompt asks for."""
    return max_tokens >= estimate_tokens(" ".join(["word"] * expected_words))


# ---------------------------------------------------------------------------
# Prompt chaining (guide Section 5.2)
# ---------------------------------------------------------------------------

def build_chain(topic: str, steps: list) -> list:
    """Build a multi-turn chain: step 1 asks broadly, each later step
    narrows using the previous answer (passed as {previous_answer})."""
    chain = []
    previous = None
    for i, step in enumerate(steps, 1):
        text = step.replace("{topic}", topic)
        if previous is not None:
            text = text.replace("{previous_answer}", previous)
        chain.append(f"Turn {i}: {text}")
        previous = f"[answer to turn {i} about {topic}]"
    return chain


# ---------------------------------------------------------------------------
# Ambiguity handling (guide Section 5.4)
# ---------------------------------------------------------------------------

VAGUE_WORDS = {"it", "that", "thing", "stuff", "this", "charge", "best",
               "good", "fast", "long"}


def flag_ambiguity(prompt: str) -> dict:
    """Flag a vague or contradictory prompt and draft a clarifying question.

    Returns {"ambiguous": bool, "reasons": [...], "clarifying_question": str}.
    """
    low = prompt.lower()
    reasons = []
    if len(low.split()) <= 6:
        reasons.append("too short to pin down the subject")
    if re.search(r"\b(it|that|this|thing|stuff)\b", low) and "context:" not in low:
        reasons.append("pronoun or filler word with no stated referent")
    if " or " in low and "?" in low and len(low.split()) < 18:
        reasons.append("two options offered with no criteria to choose between")
    question = ""
    if reasons:
        subject = prompt.strip().rstrip("?").split()[-3:]
        question = ("Your request is ambiguous. Please specify exactly what "
                    f"you mean by '{' '.join(subject)}', and what you want "
                    "the answer to cover.")
    return {"ambiguous": bool(reasons), "reasons": reasons,
            "clarifying_question": question}


# ---------------------------------------------------------------------------
# External data first, model second (guide Section 4.3)
# ---------------------------------------------------------------------------

def external_data_prompt(topic: str, facts: dict) -> str:
    """Build a prompt that hands verified fresh facts to the model instead
    of asking it to recall them (the guide's weather/Wikipedia pattern)."""
    facts_text = "; ".join(f"{k}: {v}" for k, v in facts.items())
    return (f"The verified facts about {topic} are: {facts_text}. "
            f"Using only these facts, write a brief summary of {topic} "
            f"in plain language.")


# ---------------------------------------------------------------------------
# Prompt scorer: checklist drawn from the guide, total out of 100
# ---------------------------------------------------------------------------

CHECKS = [
    ("specific_task", 15, "names a specific task, not a vague topic"),
    ("has_role", 10, "sets a role / persona"),
    ("has_context", 10, "gives context or background"),
    ("has_examples", 15, "includes examples"),
    ("has_constraints", 15, "states explicit constraints (length/format/scope)"),
    ("verbosity_control", 10, "controls verbosity (brief / detailed)"),
    ("output_format", 10, "asks for a structured output format"),
    ("inclusive_wording", 5, "uses inclusive wording (diverse range, various)"),
    ("system2_trigger", 10, "asks for reasoning when the task needs it"),
]


def score_prompt(prompt: str) -> dict:
    """Score a prompt 0-100 against the guide's checklist."""
    low = prompt.lower()
    results = {}
    results["specific_task"] = bool(re.search(
        r"\b(describe|explain|summarize|list|compare|write|give|provide|"
        r"analyse|analyze|classify)\b.{0,60}\b(in|about|of|for|the)\b", low)) \
        and len(low.split()) > 8
    results["has_role"] = "act as" in low or "you are" in low
    results["has_context"] = "context:" in low
    results["has_examples"] = "example" in low
    results["has_constraints"] = bool(re.search(
        r"\b(in \d+ (sentence|word|paragraph|bullet)s?|at most|no more than|"
        r"exactly \d+|only|three sentences)\b", low))
    results["verbosity_control"] = "brief" in low or "detailed" in low
    results["output_format"] = bool(re.search(
        r"\b(json|bullet|numbered|table|headings|step by step)\b", low))
    results["inclusive_wording"] = bool(re.search(
        r"\b(diverse|various|range of|including)\b", low))
    results["system2_trigger"] = bool(re.search(
        r"\b(step by step|pros and cons|advantages and disadvantages|"
        r"weigh|trade-off)\b", low))
    total = sum(w for name, w, _ in CHECKS if results[name])
    return {"score": total, "checks": results,
            "detail": {n: (w if results[n] else 0) for n, w, _ in CHECKS}}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague prompt and its rewrite; the rewrite must win."""
    b, a = score_prompt(before), score_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"]}


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_temperature(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    temps = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    determinism = [100, 92, 74, 55, 36, 18]
    creativity = [8, 20, 38, 58, 78, 95]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot(temps, determinism, marker="o", linewidth=2.5, color="#1f4e79",
            label="Determinism / focus")
    ax.plot(temps, creativity, marker="s", linewidth=2.5, color="#ed7d31",
            label="Creativity / diversity")
    ax.axvline(0.2, color="#1f4e79", linestyle="--", alpha=0.6)
    ax.axvline(1.0, color="#ed7d31", linestyle="--", alpha=0.6)
    ax.text(0.2, 104, "0.2 — factual", ha="center", fontsize=9, color="#1f4e79",
            fontweight="bold")
    ax.text(1.0, 104, "1.0 — creative", ha="center", fontsize=9, color="#ed7d31",
            fontweight="bold")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 112)
    ax.set_xlabel("Temperature")
    ax.set_ylabel("Relative strength / 100")
    ax.set_title("Temperature: low = focused, high = creative (Ekin, §5.1)",
                 fontsize=11, fontweight="bold")
    ax.legend(loc="center")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_before_after(before: int, after: int, path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.4))
    bars = ax1.bar(["Before\n(vague)", "After\n(rewritten)"],
                   [before, after], color=["#c0392b", "#27ae60"], width=0.55)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Checklist score / 100")
    ax1.set_title("Before / after rewrite", fontsize=11, fontweight="bold")
    for bar, value in zip(bars, [before, after]):
        ax1.text(bar.get_x() + bar.get_width() / 2, value + 2, str(value),
                 ha="center", fontsize=13, fontweight="bold")
    ax1.grid(axis="y", alpha=0.3)

    steps = ["1. Broad\nquestion", "2. Narrow\nto one part", "3. Ask for\nthe detail"]
    ax2.barh(steps, [1, 2, 3], color=["#5b9bd5", "#2e75b6", "#1f4e79"])
    ax2.set_xlim(0, 3.4)
    ax2.set_xlabel("Depth of the conversation →")
    ax2.set_title("Prompt chain: each turn narrows (§5.2)",
                  fontsize=11, fontweight="bold")
    for i, v in enumerate([1, 2, 3]):
        ax2.text(v + 0.05, i, f"turn {v}", va="center", fontsize=10)
    ax2.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    # 1. Vague prompt vs rewrite with the guide's rules.
    vague = "Tell me about the water cycle."
    spec = PromptSpec(
        role="a patient science teacher writing for a 12-year-old",
        context="The reader has never studied evaporation or condensation.",
        task="Explain the water cycle in three sentences, naming evaporation, "
             "condensation and precipitation in order.",
        examples=[("Topic: the Moon", "Output: three short plain sentences.")],
        constraints=["exactly three sentences", "plain words, no jargon"],
        verbosity="brief",
        output_format="numbered sentences, one per line",
    )
    rewritten = build_prompt(spec)
    assert "Act as" in rewritten and "Constraint:" in rewritten
    assert "Example 1" in rewritten and "three sentences" in rewritten

    result = compare_prompts(vague, rewritten)
    assert result["after"] > result["before"], "rewrite must outscore vague"
    assert result["after"] >= 70, f"rewrite scored only {result['after']}"

    # 2. System 1 vs System 2 routing.
    assert classify_question("What is the capital of Japan?") == "system1"
    assert classify_question(
        "Discuss the advantages and disadvantages of two firms merging "
        "in a scenario where one sells renewable energy.") == "system2"

    # 3. Sampling: creative vs factual poles from the guide.
    assert suggest_sampling("write a poem about spring")["temperature"] == 1.0
    assert suggest_sampling("summarise these facts")["temperature"] == 0.2
    assert suggest_sampling("give me an overview")["temperature"] == 0.7

    # 4. Token budget: a low limit truncates, it does not shorten.
    assert estimate_tokens("one two three four five") >= 6
    assert token_budget_ok(rewritten, max_tokens=200, expected_words=60) is True
    assert token_budget_ok(rewritten, max_tokens=10, expected_words=60) is False

    # 5. Prompt chaining: broad -> narrow -> detail.
    chain = build_chain("green tea", [
        "What are the health benefits of {topic}?",
        "Tell me more about the antioxidants mentioned in {previous_answer}.",
        "Which single antioxidant from {previous_answer} is most studied, and why?",
    ])
    assert len(chain) == 3 and chain[0].startswith("Turn 1:")
    assert "Turn 3" in chain[2]

    # 6. Ambiguity: short, pronoun-heavy prompt gets flagged.
    flagged = flag_ambiguity("How long does it take to charge?")
    assert flagged["ambiguous"] is True
    assert flagged["clarifying_question"], "must draft a clarifying question"
    clear = flag_ambiguity(
        "Context: a phone battery. How many minutes does it take to charge "
        "a phone battery from 0 to 100 percent using a 25W charger?")
    assert clear["ambiguous"] is False

    # 7. External data first (guide §4.3 pattern, local stand-in facts).
    ext = external_data_prompt("today's weather in Cairo", {
        "temperature": "31 degrees Celsius",
        "condition": "sunny with a light breeze",
    })
    assert "31 degrees" in ext and "Using only these facts" in ext

    figure_temperature(os.path.join(HERE, "temperature-spectrum.png"))
    figure_before_after(result["before"], result["after"],
                        os.path.join(HERE, "before-after-chain.png"))
    for fig in ("temperature-spectrum.png", "before-after-chain.png"):
        assert os.path.getsize(os.path.join(HERE, fig)) > 1000, fig

    print(json.dumps({
        "vague_prompt_score": result["before"],
        "rewritten_prompt_score": result["after"],
        "improvement": result["improvement"],
        "sampling_poem": suggest_sampling("write a poem about spring"),
        "sampling_summary": suggest_sampling("summarise these facts"),
        "system1": classify_question("What is the capital of Japan?"),
        "system2": classify_question("Discuss the advantages and disadvantages of two firms merging"),
        "chain_turns": len(chain),
        "ambiguous_flagged": flagged["ambiguous"],
        "figures": ["temperature-spectrum.png", "before-after-chain.png"],
    }, indent=2))
    print("\n--- Rewritten prompt ---\n" + rewritten)
    print("\n--- Chain ---")
    print("\n".join(chain))
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
