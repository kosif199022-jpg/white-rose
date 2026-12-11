"""Demo for the lesson on *Prompt Engineering in the Enterprise*
(Koch, Kohne & Brechbuehler, Springer 2025).

Applies the book's rules as working code:

1. Framework builders -- RTF, TAG, BAB, CARE, RISE, EPF and the
   reasoning-model framework (Goal / Return Format / Warnings /
   Context Dump) turn a bare business task into a structured prompt.
2. A PQM scorer implements the Valisory Prompt Quality Model (12 factors
   in 4 criteria: relevance, creativity/originality, linguistic quality
   and style, target-audience appropriateness) as a deterministic
   checklist, so any prompt can be scored 0-100 before it is used.
3. A before/after comparison shows the score jump when a vague request
   is rebuilt with a framework, and two figures are produced.

Run with the teach venv; exits 0. Figures are written next to this file.
"""

import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Framework builders (book ch. 3 and ch. 6)
# ---------------------------------------------------------------------------


def build_rtf(role, task, fmt):
    """Role-Task-Format: role first, then the task, then the output format."""
    return (
        f"You are {role}.\n"
        f"Your task: {task}\n"
        f"Deliver the result as: {fmt}"
    )


def build_tag(task, actions, goal):
    """Task-Action-Goal: task, ordered steps, then the overarching goal."""
    steps = "\n".join(f"{i + 1}. {a}" for i, a in enumerate(actions))
    return (
        f"Task: {task}\n"
        f"Actions:\n{steps}\n"
        f"Goal: {goal}"
    )


def build_bab(before, after, bridge):
    """Before-After-Bridge: current state, target state, plan to bridge."""
    return (
        f"Before: {before}\n"
        f"After: {after}\n"
        f"Bridge: {bridge}"
    )


def build_care(context, actions, result, example):
    """Context-Actions-Result-Example."""
    return (
        f"Context: {context}\n"
        f"Actions: {actions}\n"
        f"Result: {result}\n"
        f"Example: {example}"
    )


def build_rise(role, inputs, steps, expectations):
    """Role-Input-Steps-Expectations."""
    return (
        f"Role: {role}\n"
        f"Input: {inputs}\n"
        f"Steps: {steps}\n"
        f"Expectations: {expectations}"
    )


def build_epf(role, result, task, details, exceptions, audience, fmt, example):
    """Expert Prompt Framework: role, result, task, details, exceptions,
    audience, format, example -- exceptions stated positively where possible."""
    return (
        f"Act as {role}.\n"
        f"I need {result}.\n"
        f"You will {task}.\n"
        f"In doing so, you will {details}.\n"
        f"Please note: {exceptions}.\n"
        f"Develop the result for {audience}.\n"
        f"Deliver the final result as {fmt}.\n"
        f"Here is an example: {example}."
    )


def build_reasoning(goal, return_format, warnings, context_dump):
    """Reasoning-model framework: Goal, Return Format, Warnings, Context
    Dump. No forced chain-of-thought and no role for reasoning models --
    the model supplies its own reasoning path."""
    return (
        f"1. Goal\n{goal}\n\n"
        f"2. Return Format\n{return_format}\n\n"
        f"3. Warnings\n{warnings}\n\n"
        f"4. Context Dump\n{context_dump}"
    )


FRAMEWORKS = {
    "RTF": build_rtf,
    "TAG": build_tag,
    "BAB": build_bab,
    "CARE": build_care,
    "RISE": build_rise,
    "EPF": build_epf,
    "Reasoning": build_reasoning,
}

# ---------------------------------------------------------------------------
# 2. PQM scorer -- Valisory Prompt Quality Model, 12 factors, 0-5 each
# ---------------------------------------------------------------------------

# (criterion, factor, detector keywords / rule)
PQM_FACTORS = [
    ("Relevance", "Question formulation",
     ["task", "develop", "create", "write", "analyse",
      "analyze", "plan", "review", "identify"]),
    ("Relevance", "Specificity",
     ["10", "5", "3", "90 days", "1000", "within", "exactly", "at least",
      "per", "budget", "deadline"]),
    ("Relevance", "Comprehensibility",
     ["step", "first", "then", "finally", "section", "1.", "2."]),
    ("Creativity", "Innovation potential",
     ["novel", "innovative", "creative", "alternative", "new", "original",
      "unusual", "breakthrough"]),
    ("Creativity", "Inspiration",
     ["inspire", "perspective", "fresh", "surprising", "insight", "angle",
      "rethink"]),
    ("Creativity", "Variability",
     ["option", "alternative", "several", "three", "different", "compare",
      "or", "either"]),
    ("Language", "Clarity",
     ["clear", "precise", "specific", "exactly", "unambiguous", "concrete"]),
    ("Language", "Style adaptation",
     ["formal", "friendly", "technical", "plain language", "professional",
      "concise", "tone"]),
    ("Language", "Structure",
     ["\n", "1.", "2.", "table", "list", "section", "heading", "bullet"]),
    ("Audience", "Audience understanding",
     ["for", "audience", "executives", "customers", "team", "managers",
      "homeowners", "stakeholders"]),
    ("Audience", "Addressing the audience",
     ["you", "your", "dear", "colleagues", "readers", "clients"]),
    ("Audience", "Usefulness",
     ["actionable", "decision", "practical", "use", "apply", "next step",
      "recommendation", "checklist"]),
]


def score_pqm(prompt):
    """Score a prompt 0-5 on each of the 12 PQM factors.

    A factor scores 5 when at least two of its detector cues appear in the
    text, 3 when one appears, 0 when none does. Deterministic and
    deliberately simple: it is a checklist, not a language model.
    """
    text = prompt.lower()
    scores = {}
    for criterion, factor, cues in PQM_FACTORS:
        hits = sum(1 for cue in cues if cue.lower() in text)
        scores[(criterion, factor)] = 5 if hits >= 2 else (3 if hits == 1 else 0)
    return scores


def pqm_total(scores):
    """Total 0-100 across the 12 factors (each 0-5, max 60 -> scaled)."""
    return round(100.0 * sum(scores.values()) / (5 * len(scores)))


def pqm_by_criterion(scores):
    out = {}
    for (criterion, _factor), value in scores.items():
        out.setdefault(criterion, []).append(value)
    return {k: round(100.0 * sum(v) / (5 * len(v))) for k, v in out.items()}


# ---------------------------------------------------------------------------
# 3. The business example used through the whole demo
# ---------------------------------------------------------------------------

VAGUE_PROMPT = "Write something about our new product launch."

ENGINEERED_PROMPT = build_epf(
    role="an experienced product marketing manager with 10 years of "
         "experience launching consumer electronics in Europe",
    result="a launch plan for our smart toaster in France",
    task="develop a market-entry strategy with a clear target group, "
         "a SWOT analysis of three factors per quadrant, and a 90-day "
         "timeline",
    details="first identify three possible target groups, select one with "
            "justification, then build the strategy around it, step by step",
    exceptions="use plain language, no technical jargon, and no emojis",
    audience="our executive team and the French sales managers who will "
             "execute the plan",
    fmt="a structured document: executive summary (max 200 words), "
        "target-group table, SWOT table, and a dated 90-day action list",
    example="last year's German launch plan, attached as launch-plan-2025.pdf",
)

REASONING_PROMPT = build_reasoning(
    goal="A detailed review of current best practices in hybrid work, "
         "focused on proven strategies for organisations combining remote "
         "and in-office work, to support a decision on our internal policy.",
    return_format="A structured summary with sections: Definition, "
                  "Advantages and Challenges, Current Trends, Best "
                  "Practices, Sources and Further Reading. Max 1000 words.",
    warnings="Use only current, reputable sources. Avoid general or "
             "outdated statements. Keep the summary concise and clear.",
    context_dump="Our company is revising its remote-work policy. Employee "
                 "needs and operational requirements both matter; emphasis "
                 "on productivity, culture, digital tools, and workplace design.",
)

# ---------------------------------------------------------------------------
# 4. Run the comparison and draw the figures
# ---------------------------------------------------------------------------


def main():
    vague = score_pqm(VAGUE_PROMPT)
    engineered = score_pqm(ENGINEERED_PROMPT)

    print("=== PQM scores (0-100) ===")
    print(f"Vague prompt:      {pqm_total(vague)}")
    print(f"Engineered (EPF):  {pqm_total(engineered)}")
    print("By criterion (engineered):", pqm_by_criterion(engineered))
    print()
    print("=== Engineered prompt (EPF) ===")
    print(ENGINEERED_PROMPT)
    print()
    print("=== Framework outputs all build (smoke check) ===")
    task = "a potential analysis for a vitamin-enriched fruit juice"
    built = {
        "RTF": build_rtf("a senior market analyst",
                          "develop a potential analysis for the juice",
                          "a table plus a one-paragraph recommendation"),
        "TAG": build_tag(task,
                         ["identify target groups", "select one with "
                          "justification",
                          "run a SWOT analysis with three factors each"],
                         "identify the customer market with the highest "
                         "revenue potential"),
        "BAB": build_bab("the juice sells only in Germany",
                         "the juice sells in France with 10,000 units in "
                         "the first quarter",
                         "develop a market-entry strategy to reach the target"),
        "CARE": build_care("productivity coach adapting a workshop for "
                           "executives",
                           "develop a schedule of individual and group "
                           "exercises",
                           "a schedule in the same structure as the attached "
                           "workshop file",
                           "the existing workshop concept file"),
        "RISE": build_rise("an experienced project manager",
                           "stakeholder overview and risk matrix attached",
                           "develop a step-by-step stakeholder plan, one "
                           "objective per step",
                           "raise stakeholder satisfaction from 67% to 85% "
                           "within 90 days"),
        "EPF": ENGINEERED_PROMPT,
        "Reasoning": REASONING_PROMPT,
    }
    for name, text in built.items():
        assert len(text) > 80, name
        print(f"  {name}: {len(text)} chars, PQM {pqm_total(score_pqm(text))}")
    assert pqm_total(engineered) > pqm_total(vague), "EPF must beat vague"
    assert pqm_total(engineered) >= 60, "engineered prompt must pass 60"

    # ---- Figure 1: PQM factor comparison, vague vs engineered ----
    labels = [f"{criterion[:4]}: {factor}" for (criterion, factor) in vague]
    v_vals = [vague[k] for k in vague]
    e_vals = [engineered[k] for k in engineered]
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar([i - 0.2 for i in x], v_vals, 0.4, label="Vague prompt",
           color="#c0392b")
    ax.bar([i + 0.2 for i in x], e_vals, 0.4, label="Engineered (EPF)",
           color="#2e7d32")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=38, ha="right", fontsize=8)
    ax.set_ylabel("PQM factor score (0-5)")
    ax.set_ylim(0, 5.6)
    ax.set_title("Valisory Prompt Quality Model: vague vs engineered prompt")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig1 = os.path.join(HERE, "fig1.png")
    fig.savefig(fig1, dpi=150)
    plt.close(fig)

    # ---- Figure 2: PQM totals per framework on the same business task ----
    names = list(built)
    totals = [pqm_total(score_pqm(built[n])) for n in names]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#2e7d32" if t >= 60 else "#e67e22" for t in totals]
    ax.bar(names, totals, color=colors)
    ax.axhline(60, color="#c0392b", linestyle="--", linewidth=1,
               label="Pass mark 60")
    ax.set_ylabel("PQM total (0-100)")
    ax.set_ylim(0, 105)
    ax.set_title("Same business task, built with each prompt framework")
    for i, t in enumerate(totals):
        ax.text(i, t + 2, str(t), ha="center", fontsize=10)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig2 = os.path.join(HERE, "fig2.png")
    fig.savefig(fig2, dpi=150)
    plt.close(fig)

    print()
    print(f"Figures written: {fig1}, {fig2}")
    print("All framework builders OK; PQM comparison OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
