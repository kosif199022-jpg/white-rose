"""Demo for the lesson on Beebom's
*100 Best ChatGPT Prompts for All Kinds of Workflow* (2023).

The collection is a list of 100 prompts, not a teaching text, so this
demo encodes the *patterns* the lesson extracts from it, in executable
form:
  * WORKFLOW_TEMPLATES - one reusable template per category (10
    categories x 10 prompts in the collection), each with a role, a
    task, visible slots, a numbered format and output rules - Rules
    3-5, 10-14.
  * build_workflow_prompt() - fills a template's slots; refuses to
    run with a slot still empty - Rule 13.
  * check_workflow_prompt() - grades any workflow prompt 0-100
    against a checklist drawn from the lesson (role, action verb,
    format, numbered length, filled slots, output-only rule, tone,
    context, requirements, no empty adjectives) - Rules 5, 7, 13-18.
  * compare_prompts() - vague request vs. its workflow rewrite.
  * library_coverage() - checks a prompt library covers its
    categories the way the collection covers its ten - Rules 2, 36.

Also generates the two lesson figures:
  * workflow_categories.png - the collection's 10 categories, 10
    prompts each
  * checklist_before_after.png - checklist pass/fail per check,
    vague request vs. workflow rewrite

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
# The collection's structure: 10 categories, 10 prompts each (Rules 2, 36)
# ---------------------------------------------------------------------------

CATEGORIES = [
    "Writing & content creation",
    "Fun",
    "Web development",
    "Music",
    "Career",
    "Education",
    "Marketing",
    "Gaming",
    "Food & cooking",
    "Travel & tourism",
]

PROMPTS_PER_CATEGORY = 10


def library_coverage(counts: dict) -> dict:
    """Check a prompt library covers every category, like the collection.

    Returns missing categories and the total. The collection itself is
    the reference: 10 categories x 10 prompts = 100.
    """
    missing = [c for c in CATEGORIES if counts.get(c, 0) == 0]
    total = sum(counts.get(c, 0) for c in CATEGORIES)
    return {"total": total, "missing": missing,
            "complete": not missing and total >= 100}


# ---------------------------------------------------------------------------
# One reusable workflow template per category (Rules 3-5, 10-14).
# These are my own templates built from the lesson's patterns, not
# copies of the collection's prompts.
# ---------------------------------------------------------------------------

@dataclass
class WorkflowTemplate:
    category: str
    role: str
    task: str                 # contains {slots}
    format: str               # container + size in numbers
    tone: str
    context: str              # contains {slots}
    requirements: str         # inclusions / exclusions
    slots: list = field(default_factory=list)


WORKFLOW_TEMPLATES = {
    "Writing & content creation": WorkflowTemplate(
        category="Writing & content creation",
        role="a creative tech writer",
        task="Write a blog post about {topic}",
        format="a 500-word blog post with an outline",
        tone="conversational and professional",
        context="for {audience} who are new to the subject",
        requirements="include {must_include}; reply only with the post "
                     "and nothing else",
        slots=["topic", "audience", "must_include"],
    ),
    "Fun": WorkflowTemplate(
        category="Fun",
        role="a stand-up comedian",
        task="Create a routine about {topic}",
        format="a 10-line routine in three short parts",
        tone="humorous and friendly",
        context="for {audience} at a casual gathering",
        requirements="include {must_include}; reply only with the "
                     "routine and nothing else",
        slots=["topic", "audience", "must_include"],
    ),
    "Web development": WorkflowTemplate(
        category="Web development",
        role="a Python interpreter",
        task="Execute the Python code for {task_name}",
        format="the program output inside one code block",
        tone="concise and literal",
        context="for {audience} checking a {task_name} script",
        requirements="reply only with the output of the code and "
                     "nothing else; do not write explanations",
        slots=["task_name", "audience"],
    ),
    "Music": WorkflowTemplate(
        category="Music",
        role="a composer",
        task="Write a pop song about {topic}",
        format="a song of 3 verses and 1 chorus, about 200 words",
        tone="warm and uplifting",
        context="for {audience} listening at home",
        requirements="include {must_include}; follow a rhyme scheme "
                     "of AABB; reply only with the lyrics",
        slots=["topic", "audience", "must_include"],
    ),
    "Career": WorkflowTemplate(
        category="Career",
        role="an interviewer",
        task="Ask me the interview questions for the position of "
             "{position}",
        format="one question at a time, 10 questions in total",
        tone="professional and direct",
        context="for a candidate applying to {company}",
        requirements="ask one question and wait for my answer; do not "
                     "write all the questions at once; do not write "
                     "explanations",
        slots=["position", "company"],
    ),
    "Education": WorkflowTemplate(
        category="Education",
        role="a patient school teacher",
        task="Explain {concept} in simple terms",
        format="an explanation of 300 words with 5 examples",
        tone="clear and encouraging",
        context="for {audience} at an 8th-grade reading level",
        requirements="include {must_include}; avoid jargon; reply "
                     "only with the explanation",
        slots=["concept", "audience", "must_include"],
    ),
    "Marketing": WorkflowTemplate(
        category="Marketing",
        role="an advertiser",
        task="Write an advertising campaign for {product}",
        format="a campaign outline of 5 sections, about 400 words",
        tone="persuasive and energetic",
        context="for {audience} aged 18-30",
        requirements="include a call to action; include "
                     "{must_include}; reply only with the campaign",
        slots=["product", "audience", "must_include"],
    ),
    "Gaming": WorkflowTemplate(
        category="Gaming",
        role="a text-based adventure game",
        task="Run a game where I explore {setting}",
        format="one game output inside one code block per turn",
        tone="playful and suspenseful",
        context="for {audience} playing alone",
        requirements="reply only with the game output and nothing "
                     "else; do not write explanations; wait for my "
                     "command before each move",
        slots=["setting", "audience"],
    ),
    "Food & cooking": WorkflowTemplate(
        category="Food & cooking",
        role="a personal chef",
        task="Give me a recipe using {ingredients}",
        format="a recipe for 4 servings with 7 steps",
        tone="friendly and practical",
        context="for {audience} cooking at home in 30 minutes",
        requirements="include portion sizes; include {must_include}; "
                     "reply only with the recipe and nothing else",
        slots=["ingredients", "audience", "must_include"],
    ),
    "Travel & tourism": WorkflowTemplate(
        category="Travel & tourism",
        role="a travel guide",
        task="Plan a trip to {destination}",
        format="a plan of 4 days with a budget of 2000 dollars",
        tone="helpful and enthusiastic",
        context="for {audience} travelling for the first time",
        requirements="include {must_include}; include transport and "
                     "daily costs; reply only with the plan",
        slots=["destination", "audience", "must_include"],
    ),
}


def build_workflow_prompt(template: WorkflowTemplate, **slots) -> str:
    """Fill a template's slots and assemble the workflow prompt.

    Refuses to build with a slot still empty (Rule 13): an unfilled
    slot is a prompt the model will answer by guessing.
    """
    missing = [s for s in template.slots if not slots.get(s)]
    if missing:
        raise ValueError(f"unfilled slots: {', '.join(missing)}")
    body = template.task.format(**slots)
    context = template.context.format(**slots)
    requirements = template.requirements.format(**slots)
    parts = [
        f"You are {template.role}.",
        body + ".",
        f"Format: {template.format}.",
        f"Tone: {template.tone}.",
        f"Context: {context}.",
        f"Requirements: {requirements}.",
    ]
    prompt = "\n".join(parts)
    assert "[Insert" not in prompt and "{" not in prompt, \
        "a slot survived unfilled"
    return prompt


# ---------------------------------------------------------------------------
# Workflow-prompt checklist (Rules 5, 7, 13-18), total out of 100.
# ---------------------------------------------------------------------------

ACTION_VERBS = {
    "write", "explain", "generate", "create", "summarize", "analyze",
    "translate", "compare", "describe", "list", "tell", "draft",
    "review", "critique", "classify", "solve", "plan", "design",
    "compose", "edit", "ask", "execute", "run", "give",
}

EMPTY_ADJECTIVES = {"beautiful", "wonderful", "nice", "pretty", "great"}

CHECKS = [
    ("has_role", 15, "opens with a role (you are / act as)"),
    ("has_action_verb", 10, "states the task with an action verb"),
    ("has_format", 15, "names the output container and shape"),
    ("has_length_number", 15, "pins size in numbers"),
    ("has_no_unfilled_slots", 10, "no slot left unfilled"),
    ("has_output_only_rule", 10, "restricts the reply to the deliverable"),
    ("has_tone", 5, "names a tone"),
    ("has_context", 10, "gives audience or situation context"),
    ("has_requirements", 5, "states inclusions / exclusions"),
    ("no_empty_adjectives", 5, "avoids bare empty adjectives"),
]


def check_workflow_prompt(prompt: str) -> dict:
    """Score a workflow prompt 0-100 against the lesson's checklist."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_role"] = ("you are" in low or "act as" in low)
    results["has_action_verb"] = bool(set(words[:12]) & ACTION_VERBS)
    results["has_format"] = bool(re.search(
        r"\b(blog post|routine|code block|song|question|explanation|"
        r"campaign|recipe|plan|outline|list|table|letter|email)\b", low))
    results["has_length_number"] = bool(re.search(
        r"\b\d+\s*-?\s*(word|words|line|lines|question|questions|step|steps|"
        r"day|days|minute|minutes|verse|verses|section|sections|"
        r"serving|servings|dollar|dollars)\b", low))
    results["has_no_unfilled_slots"] = ("[insert" not in low
                                         and "[" not in low)
    results["has_output_only_rule"] = bool(re.search(
        r"only (with|reply with)|and nothing else", low))
    results["has_tone"] = bool(re.search(
        r"\b(professional|friendly|conversational|humorous|concise|"
        r"warm|persuasive|clear|playful|helpful|direct|"
        r"encouraging|practical|literal|enthusiastic|uplifting)\b", low))
    results["has_context"] = ("context:" in low or "for a" in low
                              or "for an" in low or "for " in low)
    results["has_requirements"] = ("requirement" in low or "include" in low
                                   or "avoid" in low or "must" in low)
    bare = [w for w in EMPTY_ADJECTIVES
            if re.search(r"\b" + w + r"\b", low)]
    results["no_empty_adjectives"] = not bare
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    return {"score": total, "checks": results,
            "missing": [name for name, _, _ in CHECKS
                        if not results[name]]}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague request and its workflow rewrite; rewrite must win."""
    b, a = check_workflow_prompt(before), check_workflow_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"],
            "before_missing": b["missing"],
            "after_missing": a["missing"]}


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_categories(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    counts = [PROMPTS_PER_CATEGORY] * len(CATEGORIES)
    bars = ax.barh(CATEGORIES, counts, color="#2e75b6")
    ax.set_xlabel("Prompts in the collection")
    ax.set_xlim(0, 12)
    ax.set_title("100 Best ChatGPT Prompts for Workflows (Beebom, 2023)\n"
                 "10 categories x 10 prompts = 100 workflow prompts",
                 fontsize=11, fontweight="bold")
    for bar, n in zip(bars, counts):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(n), va="center", fontsize=10, fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_before_after(path: str, before: dict, after: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [name for name, _, _ in CHECKS]
    labels = [n.replace("has_", "").replace("_", " ") for n in names]
    b = [1 if before["checks"][n] else 0 for n in names]
    a = [1 if after["checks"][n] else 0 for n in names]

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    x = range(len(names))
    w = 0.38
    ax.bar([i - w / 2 for i in x], b, w, label="Vague request",
           color="#c0392b")
    ax.bar([i + w / 2 for i in x], a, w, label="Workflow rewrite",
           color="#27ae60")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=9)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["fail", "pass"])
    ax.set_title("Workflow checklist: vague request vs. workflow rewrite",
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
    # --- Library coverage (Rules 2, 36): the collection's own shape ---
    counts = {c: PROMPTS_PER_CATEGORY for c in CATEGORIES}
    coverage = library_coverage(counts)
    assert coverage["total"] == 100, coverage
    assert coverage["complete"] is True, coverage
    assert library_coverage({})["missing"] == CATEGORIES

    # --- Build one workflow prompt per category; every slot filled ---
    built = {}
    for name, template in WORKFLOW_TEMPLATES.items():
        fill = {s: f"<{s}>" for s in template.slots}
        # realistic fillings for the writing template, placeholders for
        # the rest still count as filled slots for the builder's check
        prompt = build_workflow_prompt(template, **fill)
        built[name] = prompt
        score = check_workflow_prompt(prompt)
        assert score["score"] >= 80, \
            f"{name} scored only {score['score']}: {score['missing']}"
    assert len(built) == 10

    # --- Unfilled slot must refuse to build (Rule 13) ---
    writing = WORKFLOW_TEMPLATES["Writing & content creation"]
    try:
        build_workflow_prompt(writing, topic="recycling")
        raise AssertionError("builder accepted an unfilled slot")
    except ValueError as exc:
        assert "unfilled slots" in str(exc)

    # --- Vague vs. workflow rewrite (Rules 3, 14) ---
    vague = "Help me with my resume."
    good = build_workflow_prompt(
        WORKFLOW_TEMPLATES["Career"],
        position="junior data analyst",
        company="a Riyadh tech firm",
    )
    result = compare_prompts(vague, good)
    assert result["after"] > result["before"], "rewrite must outscore vague"
    assert result["after"] >= 80, f"rewrite scored only {result['after']}"
    assert result["before"] <= 40, f"vague scored {result['before']}"

    # --- A realistic writing workflow, scored end to end ---
    article = build_workflow_prompt(
        writing,
        topic="local recycling resources",
        audience="neighbours reading a community newsletter",
        must_include="drop-off locations and opening hours",
    )
    article_score = check_workflow_prompt(article)
    assert article_score["score"] >= 90, article_score
    assert "500-word" in article and "only with the post" in article

    # --- Empty-adjective check (Rule 17 / image-prompt practice) ---
    bad = "You are a photographer. Create a beautiful picture of a dog."
    assert check_workflow_prompt(bad)["checks"]["no_empty_adjectives"] \
        is False
    good_img = ("You are a photographer. Create a photorealistic image "
                "of a fluffy golden retriever puppy sitting in a sunny "
                "garden. Format: one image, 9:16. Tone: warm. Context: "
                "for a family album. Requirements: include soft morning "
                "light; reply only with the image.")
    assert check_workflow_prompt(good_img)["checks"]["no_empty_adjectives"] \
        is True

    # --- Figures ---
    figure_categories(os.path.join(HERE, "workflow_categories.png"))
    figure_before_after(
        os.path.join(HERE, "checklist_before_after.png"),
        check_workflow_prompt(vague), check_workflow_prompt(good))
    assert os.path.getsize(
        os.path.join(HERE, "workflow_categories.png")) > 1000
    assert os.path.getsize(
        os.path.join(HERE, "checklist_before_after.png")) > 1000

    print(json.dumps({
        "collection_total_prompts": coverage["total"],
        "categories": len(CATEGORIES),
        "templates_built": len(built),
        "min_template_score": min(
            check_workflow_prompt(p)["score"] for p in built.values()),
        "vague_prompt_score": result["before"],
        "workflow_prompt_score": result["after"],
        "improvement": result["improvement"],
        "before_missing": result["before_missing"],
        "after_missing": result["after_missing"],
        "article_prompt_score": article_score["score"],
        "figures": ["workflow_categories.png",
                    "checklist_before_after.png"],
    }, indent=2))
    print("\n--- Example workflow prompt (Career) ---\n" + good)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
