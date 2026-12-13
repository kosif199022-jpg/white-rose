"""Demo for the lesson on Alex Wright MBA's
*500+ AI Business Growth Templates* (2025).

Applies the book's rules in executable form. The book is a collection
of ready-to-use business prompt templates, so the demo encodes the
GENERAL patterns the collection repeats, in my own words - it does
not reproduce the book's templates:
  * build_business_prompt() - assembles a business prompt from
    Wright's four-part structure (Ch. 1): context + specific
    instructions + output format + additional parameters.
  * score_business_prompt() - grades any business prompt against a
    checklist drawn from Chapters 1 and 5 and Bonus Section 1.
  * placeholder_audit()     - finds unfilled [bracket] / {{...}}
    placeholders, the book's main failure mode for templates.
  * choose_function()       - maps a task to the book's chapter /
    business function (marketing, sales, service, operations ...).
  * refine_loop()           - the book's test-and-iterate cycle
    (Ch. 1): one change per round, scores never fall.
  * compare_prompts()       - vague prompt vs. structured rewrite.

Also generates the two lesson figures:
  * prompt_structure.png  - Wright's four-part prompt structure
  * score_comparison.png  - vague vs. structured prompt scores across
                            five business functions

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
# The book's business functions (Chapters 2-18), with the prompt families
# each chapter repeats. Keyword lists are my own summary of the chapters.
# ---------------------------------------------------------------------------

FUNCTIONS = {
    "marketing": {
        "chapter": 2,
        "families": ("brand voice", "product descriptions", "content "
                     "strategy", "campaigns", "viral content", "funnels",
                     "competitor analysis"),
        "keywords": ("marketing", "brand", "content", "campaign", "social "
                     "media", "seo", "funnel", "advertis"),
    },
    "sales": {
        "chapter": 3,
        "families": ("prospect research", "sales emails", "call scripts",
                     "meetings", "proposals", "negotiation", "upsell",
                     "sales reports"),
        "keywords": ("sales", "prospect", "cold email", "proposal",
                     "negotiat", "upsell", "pipeline", "deal"),
    },
    "customer_service": {
        "chapter": 4,
        "families": ("faq answers", "troubleshooting", "order handling",
                     "complaints", "feedback analysis", "documentation"),
        "keywords": ("customer service", "support", "complaint",
                     "refund", "troubleshoot", "feedback"),
    },
    "social_media": {
        "chapter": 5,
        "families": ("inspirational posts", "threads", "facebook posts",
                     "linkedin posts", "launch posts", "polls", "giveaways",
                     "calls to action"),
        "keywords": ("instagram", "twitter", "linkedin", "facebook",
                     "tweet", "thread", "hashtag", "reel"),
    },
    "operations": {
        "chapter": 6,
        "families": ("sops", "team communication", "project management",
                     "process optimization", "meeting management"),
        "keywords": ("operations", "sop", "process", "project", "meeting",
                     "workflow", "procedure"),
    },
    "strategy": {
        "chapter": 7,
        "families": ("vision planning", "market research", "growth "
                     "strategies", "innovation catalysts", "risk",
                     "storytelling"),
        "keywords": ("strategy", "growth", "competitor", "market",
                     "vision", "innovation", "blue ocean"),
    },
    "email": {
        "chapter": 8,
        "families": ("story-driven messages", "emotional intelligence",
                     "conversation catalysts", "curiosity triggers",
                     "trust amplifiers"),
        "keywords": ("email", "newsletter", "welcome sequence",
                     "subject line", "outreach"),
    },
    "finance": {
        "chapter": 13,
        "families": ("budget planning", "forecasting", "investment "
                     "analysis", "cash flow", "cost reduction"),
        "keywords": ("budget", "finance", "forecast", "cash flow",
                     "cost", "investment", "roi"),
    },
    "crisis": {
        "chapter": 14,
        "families": ("crisis response", "reputation management",
                     "business continuity", "recovery", "stakeholder "
                     "communication"),
        "keywords": ("crisis", "emergency", "reputation", "recovery",
                     "continuity", "press release"),
    },
    "hr": {
        "chapter": 11,
        "families": ("recruitment", "training", "performance review",
                     "team culture", "engagement"),
        "keywords": ("hiring", "recruit", "interview", "employee",
                     "onboarding", "performance review"),
    },
}


def choose_function(task: str) -> str:
    """Map a task description to the book's chapter / business function."""
    low = task.lower()
    best, best_score = "marketing", 0
    for name, info in FUNCTIONS.items():
        score = sum(1 for kw in info["keywords"] if kw in low)
        if score > best_score:
            best, best_score = name, score
    return best


# ---------------------------------------------------------------------------
# Wright's four-part structure (Chapter 1)
# ---------------------------------------------------------------------------

@dataclass
class BusinessPromptSpec:
    role: str = ""            # e.g. "a seasoned marketing consultant"
    context: str = ""         # business, industry, audience, situation
    instructions: str = ""    # specific instructions: what to produce
    output_format: str = ""   # shape + length in numbers
    tone: str = ""            # casual / formal / professional / ...
    parameters: str = ""      # limits, constraints, must-include/exclude
    goal: str = ""            # optional: what the output must achieve


def build_business_prompt(spec: BusinessPromptSpec) -> str:
    """Assemble a business prompt from Wright's four parts, in order."""
    parts = []
    if spec.role:
        parts.append(f"You are {spec.role}.")
    if spec.context:
        parts.append(f"Context: {spec.context}")
    if spec.instructions:
        parts.append(spec.instructions)
    if spec.output_format:
        parts.append(f"Output format: {spec.output_format}")
    if spec.tone:
        parts.append(f"Tone: {spec.tone}")
    if spec.parameters:
        parts.append(f"Parameters: {spec.parameters}")
    if spec.goal:
        parts.append(f"Goal: {spec.goal}")
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# Placeholder audit: the book's templates are full of [brackets] and
# {{double braces}} that must be filled before use.
# ---------------------------------------------------------------------------

PLACEHOLDER_RE = re.compile(r"\[[^\]\n]{1,60}\]|\{\{[^}\n]{1,60}\}\}")


def placeholder_audit(prompt: str) -> list:
    """Return every unfilled placeholder still present in a prompt."""
    return PLACEHOLDER_RE.findall(prompt)


# ---------------------------------------------------------------------------
# Scorer: checklist from Chapters 1 and 5 + Bonus Section 1, total 100.
# ---------------------------------------------------------------------------

ACTION_VERBS = {
    "write", "create", "generate", "produce", "draft", "design", "develop",
    "analyze", "compare", "summarize", "list", "provide", "suggest",
    "build", "craft", "compose", "prepare", "outline",
}

CHECKS = [
    ("has_role", 10, "assigns an expert role (act as / you are / serve as)"),
    ("has_context", 15, "gives business context: company, industry, audience"),
    ("has_specific_instructions", 15, "specific instructions with an action verb"),
    ("has_output_format", 15, "names the output format"),
    ("has_length_numbers", 10, "pins length/count in numbers, not adjectives"),
    ("has_tone", 10, "names the tone of voice"),
    ("has_parameters", 10, "states limits / constraints / must-include"),
    ("no_unfilled_placeholders", 10, "no [bracket] or {{brace}} placeholders left"),
    ("has_cta_or_metric", 5, "names a call to action or a success metric"),
]


def score_business_prompt(prompt: str) -> dict:
    """Score a business prompt 0-100 against Wright's structure."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_role"] = ("you are" in low or "act as" in low
                           or "serve as" in low)
    results["has_context"] = ("context:" in low or "audience" in low
                              or "industry" in low or "company" in low
                              or "business" in low)
    results["has_specific_instructions"] = bool(set(words[:25]) & ACTION_VERBS) \
        and len(words) >= 15
    results["has_output_format"] = bool(re.search(
        r"\b(post|email|report|plan|strategy|proposal|script|list|table|"
        r"outline|template|summary|guide|checklist|framework|message|"
        r"reply|press release)\b", low))
    results["has_length_numbers"] = bool(re.search(
        r"\b\d+\s*(word|words|day|days|week|weeks|point|points|idea|ideas|"
        r"sentence|sentences|version|versions|minute|minutes|slide|slides|"
        r"character|characters)\b", low))
    results["has_tone"] = bool(re.search(
        r"\b(professional|friendly|casual|formal|enthusiastic|persuasive|"
        r"conversational|inspirational|thoughtful|humorous|positive)\b",
        low))
    results["has_parameters"] = ("parameter" in low or "include" in low
                                 or "avoid" in low or "must" in low
                                 or "limit" in low or "no more than" in low
                                 or "at most" in low)
    results["no_unfilled_placeholders"] = not placeholder_audit(prompt)
    results["has_cta_or_metric"] = ("call to action" in low or "cta" in low
                                    or "metric" in low or "kpi" in low
                                    or "conversion" in low or "roi" in low)
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    return {"score": total, "checks": results,
            "missing": [name for name, _, _ in CHECKS if not results[name]]}


def compare_prompts(before: str, after: str) -> dict:
    """Score a vague prompt and its structured rewrite; rewrite must win."""
    b, a = score_business_prompt(before), score_business_prompt(after)
    return {"before": b["score"], "after": a["score"],
            "improvement": a["score"] - b["score"],
            "before_missing": b["missing"], "after_missing": a["missing"]}


def refine_loop(start: str, revisions: list) -> list:
    """Apply one revision per round; return the score history.

    Mirrors the book's Chapter 1 test-and-iterate cycle: test, verify,
    modify one thing, save the version that works. Scores must never
    fall - each revision fixes one identified weakness.
    """
    history = [("draft 0", score_business_prompt(start)["score"])]
    for label, new_prompt in revisions:
        history.append((label, score_business_prompt(new_prompt)["score"]))
    for (_, prev), (_, cur) in zip(history, history[1:]):
        assert cur >= prev, f"revision made the prompt worse: {prev} -> {cur}"
    return history


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_structure(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    layers = [
        ("1  CONTEXT", "business, industry, audience, situation", "#1f4e79"),
        ("2  SPECIFIC INSTRUCTIONS", "action verb + exactly what to produce",
         "#2e75b6"),
        ("3  OUTPUT FORMAT", "shape + length in numbers", "#5b9bd5"),
        ("4  ADDITIONAL PARAMETERS", "limits, constraints, must-include / exclude",
         "#70ad47"),
        ("OPTIONAL", "role up front  ·  goal  ·  tone", "#808080"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(layers) + 1)
    ax.axis("off")
    ax.set_title("Wright's four-part business prompt — Ch. 1",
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
    ax.text(5, 0.25, "Fill every [bracket] and {{placeholder}} before use — "
                     "an unfilled template is not a prompt.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_score_comparison(path: str, scores: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = list(scores.keys())
    before = [scores[k][0] for k in labels]
    after = [scores[k][1] for k in labels]
    x = range(len(labels))
    w = 0.38
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.bar([i - w / 2 for i in x], before, w,
           label="Vague prompt (book's 'insufficient' example)",
           color="#c0392b")
    ax.bar([i + w / 2 for i in x], after, w,
           label="Structured rewrite (four-part + tone + limits)",
           color="#27ae60")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=16, ha="right", fontsize=9)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Checklist score (0-100)")
    ax.set_title("Vague vs. structured business prompts — same task, "
                 "five functions",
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
    # --- Build a full business prompt from Wright's four parts (Ch. 1) ---
    spec = BusinessPromptSpec(
        role="a seasoned marketing consultant",
        context="a local coffee shop in Riyadh targeting young professionals "
                "in the specialty-coffee industry",
        instructions="Create a 30-day social media marketing plan with five "
                     "post ideas per week, each with hashtags",
        output_format="a table with one row per day: date, post idea, "
                      "caption, hashtags; 30 days total",
        tone="casual and friendly",
        parameters="each caption no more than 25 words; include a call to "
                   "action in every post; avoid discount language",
        goal="convert followers into in-store visits",
    )
    full = build_business_prompt(spec)
    assert "You are a seasoned marketing consultant." in full
    assert "Context:" in full and "Output format:" in full
    assert "Parameters:" in full and "Goal:" in full
    assert score_business_prompt(full)["score"] >= 85, \
        f"full prompt scored only {score_business_prompt(full)['score']}"

    # --- Vague vs. structured (Ch. 1: "Help me with marketing" is insufficient) ---
    vague = "Help me with marketing."
    result = compare_prompts(vague, full)
    assert result["after"] > result["before"]
    assert result["after"] - result["before"] >= 50

    # --- Placeholder audit (Ch. 2-3 templates are full of them) ---
    raw_template = ("Create a 30-day plan for [business name] targeting "
                    "[audience] in the {{industry}} sector.")
    assert len(placeholder_audit(raw_template)) == 3
    filled = raw_template.replace("[business name]", "Jake's Cakes") \
        .replace("[audience]", "families") \
        .replace("{{industry}}", "bakery")
    assert placeholder_audit(filled) == []
    assert score_business_prompt(filled)["checks"]["no_unfilled_placeholders"]
    assert not score_business_prompt(raw_template)["checks"][
        "no_unfilled_placeholders"]

    # --- Function picker (Ch. 2-18) ---
    assert choose_function("write a cold email to a prospect") == "sales"
    assert choose_function("create an Instagram post with hashtags") == \
        "social_media"
    assert choose_function("draft a budget forecast for next year") == "finance"
    assert choose_function("write a press release after a product recall") == \
        "crisis"
    assert choose_function("write a job description and interview questions") == \
        "hr"
    assert choose_function("build a brand voice guide") == "marketing"

    # --- Refine loop (Ch. 1 + Bonus 1): one change per round ---
    draft0 = "Write a business email."
    draft1 = ("Write a follow-up email to a potential client who attended "
              "our product demo last week.")
    draft2 = ("You are a sales consultant. Write a follow-up email to a "
              "potential client who attended our product demo last week. "
              "Output format: one email, 150 words maximum. Tone: "
              "professional and friendly.")
    draft3 = ("You are a sales consultant. Context: a SaaS company selling "
              "inventory software to auto-parts warehouses in Riyadh. "
              "Write a follow-up email to a potential client who attended "
              "our product demo last week. Output format: one email, 150 "
              "words maximum. Tone: professional and friendly. "
              "Parameters: include a call to action to book a second demo; "
              "avoid discount language. Goal: convert the demo into a "
              "paid trial.")
    history = refine_loop(draft0, [("add specifics", draft1),
                                   ("add role+format+tone", draft2),
                                   ("add context+parameters+goal", draft3)])
    assert history[-1][1] >= 85, f"final draft scored only {history[-1][1]}"

    # --- Score comparison across five business functions ---
    comparisons = {
        "marketing": ("Help me with marketing.",
                      build_business_prompt(BusinessPromptSpec(
                          role="a senior brand strategist",
                          context="a bakery in Riyadh targeting families",
                          instructions="Create a brand voice guide with tone "
                                       "traits and vocabulary preferences",
                          output_format="a guide with 5 tone traits, 5 do "
                                        "examples and 5 do-not examples",
                          tone="warm and professional",
                          parameters="include 3 example phrases; avoid "
                                     "competitor wording",
                          goal="a voice every writer can copy"))),
        "sales": ("Write a sales email.",
                  build_business_prompt(BusinessPromptSpec(
                      role="a sales consultant",
                      context="a SaaS company selling to auto-parts "
                              "warehouses",
                      instructions="Write a cold email introducing our "
                                   "inventory software and its benefits",
                      output_format="one email, 120 words maximum, with a "
                                    "subject line",
                      tone="professional",
                      parameters="include a call to action to book a demo; "
                                 "mention ROI",
                      goal="book a demo call"))),
        "service": ("Help with a customer complaint.",
                    build_business_prompt(BusinessPromptSpec(
                        role="head of customer support",
                        context="an online store; a customer received a "
                                "defective product",
                        instructions="Write an empathetic reply offering a "
                                     "replacement or repair",
                        output_format="one message, 100 words maximum",
                        tone="empathetic and professional",
                        parameters="acknowledge the frustration first; "
                                   "include the next steps and a timeframe; "
                                   "end with a call to action to confirm the "
                                   "replacement",
                        goal="keep the customer and resolve the issue"))),
        "finance": ("Make a budget.",
                    build_business_prompt(BusinessPromptSpec(
                        role="a financial analyst",
                        context="a small retail store with seasonal sales",
                        instructions="Create a monthly budget template with "
                                     "projected costs and income",
                        output_format="a table with 12 rows, one per month, "
                                      "plus a yearly total",
                        tone="professional",
                        parameters="flag any month where costs exceed income; "
                                   "include a cash-flow metric",
                        goal="a budget the owner can track weekly"))),
        "crisis": ("Write something about the crisis.",
                   build_business_prompt(BusinessPromptSpec(
                       role="a crisis communications lead",
                       context="a product recall affecting one batch of "
                               "goods",
                       instructions="Write a press release that rebuilds "
                                    "confidence after the recall",
                       output_format="one press release, 300 words maximum, "
                                     "with a headline and 3 key points",
                       tone="honest and accountable",
                       parameters="state what happened, what was fixed, and "
                                  "what customers should do; avoid blame "
                                  "language",
                       goal="restore trust with customers and partners"))),
    }
    scores = {}
    for name, (vague_p, good_p) in comparisons.items():
        r = compare_prompts(vague_p, good_p)
        assert r["after"] > r["before"] + 40, f"{name}: {r}"
        assert r["after"] >= 70, f"{name}: {r}"
        scores[name] = (r["before"], r["after"])

    # --- Figures ---
    figure_structure(os.path.join(HERE, "prompt_structure.png"))
    figure_score_comparison(os.path.join(HERE, "score_comparison.png"), scores)
    assert os.path.getsize(os.path.join(HERE, "prompt_structure.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "score_comparison.png")) > 1000

    print(json.dumps({
        "full_prompt_score": score_business_prompt(full)["score"],
        "vague_vs_structured": result,
        "refine_history": history,
        "function_scores": scores,
        "placeholder_audit_raw": placeholder_audit(raw_template),
        "placeholder_audit_filled": placeholder_audit(filled),
        "chapter_for_sales": FUNCTIONS["sales"]["chapter"],
        "chapter_for_social": FUNCTIONS["social_media"]["chapter"],
        "figures": ["prompt_structure.png", "score_comparison.png"],
    }, indent=2))
    print("\n--- Full business prompt built from Wright's four parts ---\n" + full)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
