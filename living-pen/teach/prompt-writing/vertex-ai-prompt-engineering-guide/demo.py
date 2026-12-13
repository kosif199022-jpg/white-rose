"""Demo for the Vertex AI Prompt Engineering Guide lesson.

Builds Gemini prompts from the guide's ten components, scores them
before/after applying the guide's rules (simplify, specify, shorten the
preamble, one example, XML structure, instructions at the end, safety
settings, temperature choice), and draws two figures:
  prompt_anatomy.png  - the ten prompt components and their weight
  temperature_and_recall.png - temperature by task + needle recall

Run: teach/.venv-demos/bin/python demo.py
"""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- The guide's ten prompt components (in its own order) -------------
COMPONENTS = [
    ("Persona", "role + what it is great at"),
    ("Goal", "mission / objective"),
    ("Instructions", "steps or user journey"),
    ("Tone", "style, voice, mood"),
    ("Safeguards", "safety rules grounding the bot"),
    ("Context", "background, documents, data"),
    ("Examples", "few-shot exemplars"),
    ("Constraints", "guardrails, do / do not"),
    ("Output format", "JSON, table, markdown..."),
    ("Priming", "trigger sentences + prefill"),
]

# --- Temperature guidance straight from the guide ---------------------
TEMP_START = 0.5          # "Try to set temperature to 0.5 in Gemini-Pro to start"
TEMP_LOW = 0.1            # terse extraction example ran at 0.1
TEMP_HIGH = 0.7           # same prompt at 0.7 improved the JSON format
RECALL_BEFORE = 20        # needle test: from <20% ...
RECALL_AFTER = 100        # ... to ~100% recall


def count_sentences(text):
    return len([s for s in re.split(r"[.!?]\s+", text.strip()) if s.strip()])


def build_prompt(persona="", goal="", instructions="", tone="",
                 safeguards="", context="", examples=None, constraints="",
                 output_format="", priming="", prefill=""):
    """Assemble a Gemini prompt in the guide's component order."""
    parts = []
    if persona:
        parts.append(persona.strip())
    if goal:
        parts.append(goal.strip())
    if context:
        parts.append("<DOCUMENT>\n" + context.strip() + "\n</DOCUMENT>")
    if examples:
        ex = "\n".join(examples)
        parts.append("<EXAMPLES>\n" + ex + "\n</EXAMPLES>")
    if constraints:
        parts.append("<RULES>\n" + constraints.strip() + "\n</RULES>")
    if safeguards:
        parts.append(safeguards.strip())
    if tone:
        parts.append("Tone: " + tone.strip())
    if output_format:
        parts.append("Output format: " + output_format.strip())
    if instructions:
        parts.append("<INSTRUCTIONS>\n" + instructions.strip()
                     + "\n</INSTRUCTIONS>")
    if priming:
        parts.append(priming.strip())
    if prefill:
        parts.append(prefill.strip())
    return "\n\n".join(parts)


def evaluate_prompt(prompt, examples_count=0):
    """Score a prompt against the guide's rules; return violations."""
    errors = []
    if not re.search(r"You are a|Assume you are", prompt):
        errors.append("no persona (Tip 3)")
    if "JSON" not in prompt and "table" not in prompt.lower() \
            and "markdown" not in prompt.lower():
        errors.append("no output format specified (components)")
    if examples_count > 2:
        errors.append("more than 2 examples (Tip 7 / guidelines)")
    if examples_count == 0 and "Extract" in prompt:
        errors.append("no example for a format-sensitive task (Tip 7)")
    if "<" not in prompt or ">" not in prompt:
        errors.append("no XML tags / separators (Tips 9-11)")
    if "<INSTRUCTIONS>" in prompt:
        tail = prompt[prompt.rfind("</INSTRUCTIONS>"):]
        if len(tail.strip()) > 200:
            errors.append("instructions not near the end (Tip 12)")
    if prompt.count("Always") + prompt.count("ALWAYS") > 2:
        errors.append("instructions repeated (guidelines)")
    if "Sorry, couldn't find" not in prompt \
            and "I do not have this information" not in prompt:
        errors.append("no default catch-all output (Tip 8)")
    # Preamble = the opening sentences before the first structured tag.
    preamble = prompt.split("<")[0]
    if count_sentences(preamble) > 3 and "You are" in preamble:
        errors.append("preamble longer than 2-3 sentences (Tip 4)")
    return errors


def recommend_temperature(task):
    """Temperature per the guide: start 0.5, low for facts/code,
    high for creative / instruction-following."""
    task = task.lower()
    if any(k in task for k in ("code", "factual", "extract", "json")):
        return TEMP_LOW
    if any(k in task for k in ("creative", "itinerary", "story",
                               "brainstorm")):
        return TEMP_HIGH
    return TEMP_START


def draw_anatomy(path):
    names = [c[0] for c in COMPONENTS]
    notes = [c[1] for c in COMPONENTS]
    fig, ax = plt.subplots(figsize=(10, 6))
    y = list(range(len(names)))[::-1]
    ax.barh(y, [1] * len(names), color="#2e6fb7", height=0.62)
    for yi, name, note in zip(y, names, notes):
        ax.text(0.02, yi, f"{name}  —  {note}", va="center", ha="left",
                color="white", fontsize=10, fontweight="bold")
    ax.set_yticks([])
    ax.set_xlim(0, 1)
    ax.set_xlabel("The ten prompt components — Vertex AI Gemini Prompting Cheat Sheet")
    ax.set_title("Prompt anatomy: every Gemini prompt is built from ten slots")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_temperature_recall(path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    tasks = ["Factual /\ncode /\nextraction", "Start here\n(Gemini-Pro)",
             "Creative /\ninstruction-\nfollowing"]
    temps = [TEMP_LOW, TEMP_START, TEMP_HIGH]
    ax1.bar(tasks, temps, color=["#2e6fb7", "#4caf50", "#e07b39"])
    ax1.set_ylabel("temperature")
    ax1.set_ylim(0, 1.0)
    ax1.set_title("Temperature by task (guide: start at 0.5)")
    for x, t in zip(tasks, temps):
        ax1.text(x, t + 0.04, str(t), ha="center", fontweight="bold")
    ax2.bar(["Before\n(prompt work)", "After\n(prompt work)"],
            [RECALL_BEFORE, RECALL_AFTER],
            color=["#c0392b", "#4caf50"])
    ax2.set_ylabel("needle-in-the-haystack recall (%)")
    ax2.set_ylim(0, 110)
    ax2.set_title("Needle recall: <20% to ~100% (Tip 13)")
    for x, v in zip(["Before\n(prompt work)", "After\n(prompt work)"],
                    [RECALL_BEFORE, RECALL_AFTER]):
        ax2.text(x, v + 3, f"~{v}%" if v == 100 else f"<{v}%",
                 ha="center", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    # --- Before: the vague prompt the guide warns about (Tip 2) ------
    vague = "Summarize the meeting notes."
    vague_errors = evaluate_prompt(vague)

    # --- After: same task rebuilt with the guide's components --------
    good = build_prompt(
        persona="You are a professional technical writer for XYZ products "
                "with excellent reading comprehension capabilities.",
        goal="Give a coherent answer to the customer query from the "
             "technical sources provided.",
        context="Meeting transcript of 2024-01-15: speakers A, B, C "
                "discussed the launch date and the pricing change.",
        examples=["Example: input 'notes...' -> output 'Summary: ...'"],
        instructions="1. Summarize the meeting notes in a single "
                     "paragraph.\n"
                     "2. Write a markdown list of the speakers and each "
                     "of their key points.\n"
                     "3. List the next steps or action items suggested "
                     "by the speakers, if any.",
        constraints="Do not add information that is not in the sources. "
                    "If a source is missing, say so.",
        output_format="Single paragraph, then a markdown list of speakers "
                      "and key points, then a list of next steps.",
        tone="professional, objective",
        safeguards="If there is no data that can help answer the question, "
                   "respond with \"I do not have this information.\"",
        priming="Customer: please summarize the meeting.",
        prefill="Summary:",
    )
    good_errors = evaluate_prompt(good, examples_count=1)

    print("BEFORE (vague prompt):", repr(vague))
    print("  violations:", len(vague_errors))
    for e in vague_errors:
        print("   -", e)
    print("AFTER (rebuilt prompt):", len(good.splitlines()), "lines")
    print("  violations:", len(good_errors))
    for e in good_errors:
        print("   -", e)
    assert vague_errors, "the vague prompt should violate rules"
    assert not good_errors, "the rebuilt prompt should pass: %s" % good_errors

    # --- Temperature recommendations ----------------------------------
    for task, want in [("extract items as JSON", TEMP_LOW),
                       ("plan a travel itinerary", TEMP_HIGH),
                       ("answer a support question", TEMP_START)]:
        got = recommend_temperature(task)
        print(f"temperature for {task!r}: {got}")
        assert got == want, (task, got, want)

    # --- Safety settings: the guide's 3-step pattern ------------------
    safety = {
        "HARM_CATEGORY_HARASSMENT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_ONLY_HIGH",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_ONLY_HIGH",
    }
    print("safety categories configured:", len(safety))
    assert len(safety) == 4

    # --- Figures -------------------------------------------------------
    fig1 = os.path.join(HERE, "prompt_anatomy.png")
    fig2 = os.path.join(HERE, "temperature_and_recall.png")
    draw_anatomy(fig1)
    draw_temperature_recall(fig2)
    for f in (fig1, fig2):
        size = os.path.getsize(f)
        print("figure:", f, size, "bytes")
        assert size > 5000, f

    print("DEMO OK: vague=%d violations, rebuilt=%d violations"
          % (len(vague_errors), len(good_errors)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
