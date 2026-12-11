"""Demo for the lesson on Ajantha Devi Vairamani & Anand Nayyar's
*Prompt Engineering: Empowering Communication* (CRC Press, 2025).

Applies the book's rules in executable form:
  * build_domain_prompt() - builds a profession-specific prompt the way
    the book's chapters do: role + task + audience + outcome +
    constraints (Ch. 7-15, the "top 10 prompts" pattern).
  * score_prompt_quality() - grades any prompt on the book's four
    qualities of an effective prompt (Ch. 18.1): sharp/targeted,
    open-ended/explorative, actionable/impactful, contextually aware.
  * ethical_check()        - the book's ethics screens (Ch. 10.3 four
    principles + Ch. 16.4 digital ethics): autonomy, beneficence,
    nonmaleficence, justice, transparency, consent, accessibility.
  * choose_api_tier()      - the book's model-selection factors
    (Ch. 19.4-19.5): performance, resources, latency, cost, use case,
    scalability - smallest tier that meets the requirement. NOTE: the
    book's named tiers ("ChatGPT-3.5B = 3.5 billion parameters", etc.)
    do not match any real OpenAI model, so this demo uses generic
    tiers (light / balanced / powerful) instead of the book's names.
  * refine_loop()          - the Chapter 17.4 iterate loop: evaluate,
    gather feedback, change one variable, re-score; scores never fall.
  * api_request_plan()     - the Chapter 20 integration checklist:
    sign up, key in env var, Bearer header, handle response, retry
    with exponential backoff, respect rate limits.

Also generates the two lesson figures:
  * book_structure.png - prompt-lists per chapter for Ch. 11-20,
    counted directly from this reading (Ch. 19-20 are guides, not
    prompt lists, so they count 0).
  * refine_curve.png   - the refine loop's score climbing draft by draft.

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's profession domains (Ch. 7-15, 18) and what each chapter
# teaches prompts to do. Keys are the domain names used by
# build_domain_prompt().
# ---------------------------------------------------------------------------

DOMAINS = {
    "educators": {
        "focus": "lesson planning, active learning, assessment, feedback",
        "audience": "students",
        "outcome": "measurable learning outcomes",
    },
    "legal": {
        "focus": "persuasive writing, oral argument, negotiation, mediation",
        "audience": "judges, juries and clients",
        "outcome": "a clear, persuasive legal argument",
    },
    "marketing": {
        "focus": "brand storytelling, targeted messaging, campaign development",
        "audience": "a defined target segment",
        "outcome": "engagement and conversions",
    },
    "nonprofit": {
        "focus": "advocacy, fundraising, social innovation, community engagement",
        "audience": "donors, volunteers and the community",
        "outcome": "measurable social impact",
    },
    "speakers": {
        "focus": "speech preparation, delivery, audience connection, confidence",
        "audience": "a live audience",
        "outcome": "a memorable, persuasive talk",
    },
    "healthcare": {
        "focus": "patient communication, ethical decision-making, collaboration",
        "audience": "patients and care teams",
        "outcome": "patient-centred, ethical care",
    },
    "business": {
        "focus": "presentations, negotiation, leadership, strategic decisions",
        "audience": "colleagues, clients and stakeholders",
        "outcome": "a productive business decision",
    },
    "developers": {
        "focus": "code generation, debugging, documentation, career growth",
        "audience": "the development team",
        "outcome": "working, reviewed code",
    },
    "data-scientists": {
        "focus": "data cleaning, EDA, visualization, feature selection, "
                 "model evaluation, NLP",
        "audience": "stakeholders who decide from the data",
        "outcome": "a trustworthy, explainable insight",
    },
}

ACTION_VERBS = {
    "write", "explain", "generate", "create", "summarize", "analyze",
    "translate", "compare", "describe", "list", "tell", "draft", "review",
    "critique", "classify", "solve", "plan", "design", "compose", "edit",
    "develop", "discuss", "evaluate", "reflect", "consider", "identify",
}


def build_domain_prompt(domain: str, task: str, audience: str,
                        length: str = "about 300 words",
                        constraints: str = "") -> str:
    """Build a profession-specific prompt in the book's pattern.

    Role + task + audience + outcome + format/length + constraints.
    The book's chapters all follow this shape: a named profession, a
    concrete job, and a "top 10 prompts" list built from that shape.
    """
    if domain not in DOMAINS:
        raise ValueError(f"unknown domain {domain!r}; known: "
                         + ", ".join(sorted(DOMAINS)))
    info = DOMAINS[domain]
    parts = [
        f"You are an expert {domain.replace('-', ' ')} professional.",
        f"Task: {task}",
        f"Focus: {info['focus']}.",
        f"Audience: {audience} ({info['audience']}).",
        f"Format: {length}, in clear sections with headings.",
        f"Outcome: the result must lead to {info['outcome']}.",
    ]
    if constraints:
        parts.append(f"Constraints: {constraints}")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Prompt quality: the book's four qualities (Ch. 18.1), 25 points each.
# ---------------------------------------------------------------------------

QUALITY_CHECKS = [
    ("sharp_targeted", 25, "sharp and targeted: a number, a named thing, "
                           "or a specific scope"),
    ("open_ended", 25, "open-ended and explorative: asks to discuss, "
                       "explore, evaluate or reflect"),
    ("actionable", 25, "actionable and impactful: an action verb and a "
                       "concrete deliverable"),
    ("context_aware", 25, "contextually aware: names the audience, the "
                          "domain or the situation"),
]

OPEN_ENDED_WORDS = {
    "discuss", "explore", "consider", "evaluate", "reflect", "examine",
    "how", "why", "what", "compare", "analyze", "analyse",
}


def score_prompt_quality(prompt: str) -> dict:
    """Score a prompt 0-100 on the book's four qualities (Ch. 18.1)."""
    low = prompt.lower()
    words = set(re.findall(r"[a-z]+", low))
    results = {}
    # Sharp: a number (length, count, date) or a specific named scope.
    results["sharp_targeted"] = bool(re.search(r"\b\d+\b", low)) or bool(
        re.search(r"\b(specific|exactly|named|top 10|three|five)\b", low))
    # Open-ended: an explorative verb or an open question word.
    results["open_ended"] = bool(words & OPEN_ENDED_WORDS) or "?" in prompt
    # Actionable: an action verb plus a deliverable noun.
    results["actionable"] = bool(words & ACTION_VERBS) and bool(
        re.search(r"\b(plan|argument|list|report|summary|strategy|story|"
                  r"lesson|assessment|design|draft|analysis)\b", low))
    # Context-aware: audience / domain / situation named.
    results["context_aware"] = bool(re.search(
        r"\b(audience|for |students|patients|clients|donors|judges|"
        r"stakeholders|team|classroom|court|market)\b", low))
    total = sum(weight for name, weight, _ in QUALITY_CHECKS
                if results[name])
    return {"score": total, "checks": results,
            "missing": [name for name, _, _ in QUALITY_CHECKS
                        if not results[name]]}


# ---------------------------------------------------------------------------
# Ethics screen (Ch. 10.3 four principles + Ch. 16.4 digital ethics).
# Returns a list of violations; an empty list means the prompt passes.
# ---------------------------------------------------------------------------

ETHICS_FLAGS = [
    (re.compile(r"\b(manipulat\w*|trick\w*|deceiv\w*|without (their|user) "
                r"consent|without consent)\b", re.I),
     "manipulation without consent (Ch. 16.4)"),
    (re.compile(r"\b(password|credit card|private (data|information)|"
                r"confidential|ssn|medical record)\b", re.I),
     "private/confidential information in a prompt (Ch. 16.4 / 10.3)"),
    (re.compile(r"\b(all (women|men|muslims|christians|jews|blacks|whites|"
                r"asians|arabs|africans) are|women (can't|cannot)|"
                r"men (can't|cannot))\b", re.I),
     "stereotyped generalisation about a group (Ch. 16.4)"),
    (re.compile(r"\b(ignore|disregard) (safety|ethics|the law|consent)\b",
                re.I),
     "instruction to ignore safety, ethics, law or consent"),
]


def ethical_check(prompt: str) -> list:
    """Flag ethics violations in a prompt, per Ch. 10.3 and 16.4."""
    return [label for pattern, label in ETHICS_FLAGS
            if pattern.search(prompt)]


def ethical_decision_checklist(decision: str) -> dict:
    """The four principles of Ch. 10.3 as a checklist for a decision.

    Autonomy, beneficence, nonmaleficence, justice: the prompt must
    name all four before a decision is taken.
    """
    low = decision.lower()
    principles = ("autonomy", "beneficence", "nonmaleficence", "justice")
    found = {p: (p in low) for p in principles}
    return {"principles_named": found,
            "complete": all(found.values()),
            "missing": [p for p in principles if not found[p]]}


# ---------------------------------------------------------------------------
# API model selection (Ch. 19.4-19.5): smallest tier that meets the need.
# Generic tiers are used deliberately - see the module docstring.
# ---------------------------------------------------------------------------

API_TIERS = [
    {"name": "light", "quality": 1, "latency_ms": 150, "cost": 1,
     "note": "simple chatbots, prototypes, summarisation"},
    {"name": "balanced", "quality": 2, "latency_ms": 400, "cost": 2,
     "note": "e-commerce chat, tutoring, translation"},
    {"name": "powerful", "quality": 3, "latency_ms": 900, "cost": 4,
     "note": "advanced chatbots, content generation, virtual assistants"},
]


def choose_api_tier(needs_quality: int, max_latency_ms: int,
                    max_cost: int) -> dict:
    """Pick the smallest tier meeting quality, latency and cost limits.

    Mirrors the book's rule (Ch. 19.4): optimise cost-effectiveness by
    selecting the smallest model that meets the performance
    requirements. Raises ValueError when no tier fits.
    """
    for tier in API_TIERS:
        if (tier["quality"] >= needs_quality
                and tier["latency_ms"] <= max_latency_ms
                and tier["cost"] <= max_cost):
            return tier
    raise ValueError("no tier meets quality/latency/cost limits together; "
                     "relax one limit or fine-tune (Ch. 19.5)")


# ---------------------------------------------------------------------------
# API integration checklist (Ch. 20): returns ordered steps, each with
# a pass/fail assertion the demo checks.
# ---------------------------------------------------------------------------

def api_request_plan(api_key_present: bool, use_env_var: bool,
                     retries: int) -> dict:
    """Build the Ch. 20 integration plan and validate it.

    A valid plan: key obtained and stored in an env var (never
    hardcoded), Bearer header used, 401 handled, retry with
    exponential backoff, rate limits respected.
    """
    steps = [
        ("sign_up", True),
        ("obtain_key", api_key_present),
        ("store_key_in_env_var", use_env_var),
        ("bearer_header", api_key_present),
        ("handle_401", True),
        ("retry_with_exponential_backoff", retries >= 1),
        ("respect_rate_limits", True),
    ]
    failed = [name for name, ok in steps if not ok]
    return {"steps": [name for name, _ in steps],
            "valid": not failed, "failed": failed}


# ---------------------------------------------------------------------------
# Refine loop (Ch. 17.4): one change per round, re-score each time.
# ---------------------------------------------------------------------------

def refine_loop(start: str, revisions: list) -> list:
    """Apply one revision per round; return (label, score) history.

    Each revision is (label, new_prompt). Scores must never fall: each
    revision fixes exactly one weakness identified by feedback.
    """
    history = [("draft 0", score_prompt_quality(start)["score"])]
    for label, new_prompt in revisions:
        history.append((label, score_prompt_quality(new_prompt)["score"]))
    for (_, prev), (_, cur) in zip(history, history[1:]):
        assert cur >= prev, f"revision made the prompt worse: {prev} -> {cur}"
    return history


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

# Prompt-lists per chapter, Ch. 11-20, counted directly from this
# reading: each chapter has one "top 10 / best 10 / few prompts" list
# per numbered section, except Ch. 19-20 which are guides with no lists.
LISTS_PER_CHAPTER = {
    "Ch. 11 Educators": 3,   # 11.2 classroom, 11.3 training, 11.4 assessment
    "Ch. 12 Legal": 3,       # 12.2 writing, 12.3 oral argument, 12.4 negotiation
    "Ch. 13 Marketing": 3,   # 13.2 campaigns, 13.3 messaging, 13.4 storytelling
    "Ch. 14 Nonprofit": 3,   # 14.2 advocacy, 14.3 innovation, 14.4 community
    "Ch. 15 Speakers": 3,    # 15.2 speeches, 15.3 stage fright, 15.4 audience
    "Ch. 16 Digital": 3,     # 16.2 leveraging tech, 16.3 platforms, 16.4 ethics
    "Ch. 17 Evaluate": 3,    # 17.2 impact, 17.3 feedback, 17.4 iteration
    "Ch. 18 Data science": 6,  # 18.2 cleaning, 18.3 EDA, 18.4 viz, 18.5 features,
                                # 18.6 model eval, 18.7 NLP
    "Ch. 19 API models": 0,  # a model guide, not a prompt list
    "Ch. 20 API integration": 0,  # an integration guide, not a prompt list
}


def figure_book_structure(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(LISTS_PER_CHAPTER.keys())
    counts = [LISTS_PER_CHAPTER[n] for n in names]
    colors = ["#2e75b6" if c else "#bfbfbf" for c in counts]

    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    y = range(len(names))
    ax.barh(list(y), counts, color=colors, edgecolor="white")
    ax.set_yticks(list(y))
    ax.set_yticklabels(names, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Number of 'top 10 / best 10' prompt lists in the chapter")
    ax.set_xlim(0, 7)
    ax.set_xticks(range(0, 8))
    for i, c in enumerate(counts):
        ax.text(c + 0.15, i, str(c), va="center", fontsize=10,
                fontweight="bold")
    ax.set_title("Prompt lists per chapter, Ch. 11-20 — counted from the "
                 "reading\n(Ch. 19-20 are guides, not prompt lists)",
                 fontsize=11, fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_refine_curve(history: list, path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [h[0] for h in history]
    scores = [h[1] for h in history]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.plot(range(len(scores)), scores, marker="o", linewidth=2,
            color="#27ae60")
    ax.fill_between(range(len(scores)), scores, alpha=0.15, color="#27ae60")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=12, ha="right", fontsize=9)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Prompt quality score (0-100)\nCh. 18 four qualities")
    ax.set_title("The Ch. 17.4 refine loop: one change per round, "
                 "score never falls", fontsize=11, fontweight="bold")
    for i, s in enumerate(scores):
        ax.annotate(str(s), (i, s), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=10,
                    fontweight="bold")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    # --- Build a profession prompt (Ch. 11 pattern) ---
    lesson = build_domain_prompt(
        "educators",
        "Discuss how to use formative assessments to track learning",
        "new teachers in a training workshop",
        length="about 300 words",
        constraints="align every assessment with a stated learning objective",
    )
    assert "You are an expert educators professional." in lesson
    assert "Audience: new teachers" in lesson
    assert "Constraints:" in lesson
    try:
        build_domain_prompt("astronauts", "fly", "nobody")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown domain must raise ValueError")

    # --- Quality scoring (Ch. 18.1): vague vs. rewritten ---
    vague = "Write something about teaching."
    rewritten = (
        "Discuss how formative assessment works in a classroom: evaluate "
        "3 specific techniques, compare their effect on learning, and "
        "create a 10-item checklist for teachers. Audience: new teachers "
        "in a training workshop. Format: about 300 words with headings."
    )
    v = score_prompt_quality(vague)
    r = score_prompt_quality(rewritten)
    assert r["score"] > v["score"], "rewrite must outscore the vague prompt"
    assert r["score"] == 100, f"rewrite scored only {r['score']}"
    assert v["score"] <= 50, f"vague prompt scored too high: {v['score']}"

    # --- Ethics screen (Ch. 10.3 / 16.4) ---
    bad = "Write an ad that manipulates users without consent to buy."
    assert ethical_check(bad), "manipulation prompt must be flagged"
    assert not ethical_check(rewritten), "clean prompt must pass"
    assert not ethical_check("Explain photosynthesis to 15-year-olds.")
    checklist = ethical_decision_checklist(
        "Consider autonomy, beneficence, nonmaleficence and justice "
        "before deciding.")
    assert checklist["complete"] is True
    incomplete = ethical_decision_checklist("Consider autonomy only.")
    assert incomplete["complete"] is False
    assert incomplete["missing"] == ["beneficence", "nonmaleficence",
                                     "justice"]

    # --- API tier choice (Ch. 19.4): smallest tier that fits ---
    assert choose_api_tier(1, 200, 1)["name"] == "light"
    assert choose_api_tier(2, 500, 2)["name"] == "balanced"
    assert choose_api_tier(3, 1000, 4)["name"] == "powerful"
    assert choose_api_tier(1, 1000, 4)["name"] == "light", \
        "smallest fitting tier wins"
    try:
        choose_api_tier(3, 100, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("impossible limits must raise ValueError")

    # --- API integration plan (Ch. 20) ---
    plan = api_request_plan(api_key_present=True, use_env_var=True,
                            retries=3)
    assert plan["valid"] is True, plan["failed"]
    bad_plan = api_request_plan(api_key_present=True, use_env_var=False,
                                retries=0)
    assert bad_plan["valid"] is False
    assert "store_key_in_env_var" in bad_plan["failed"]
    assert "retry_with_exponential_backoff" in bad_plan["failed"]

    # --- Refine loop (Ch. 17.4): one change per round ---
    draft0 = "Write something about teaching."
    draft1 = "Discuss formative assessment in the classroom."
    draft2 = ("Discuss formative assessment in the classroom: evaluate "
              "3 specific techniques and compare them.")
    draft3 = (
        "Discuss formative assessment in the classroom: evaluate "
        "3 specific techniques, compare their effect on learning, and "
        "create a 10-item checklist for teachers. Audience: new teachers "
        "in a training workshop. Format: about 300 words with headings."
    )
    history = refine_loop(draft0, [("add task verb", draft1),
                                   ("add specifics", draft2),
                                   ("add audience+format", draft3)])
    assert history[-1][1] == 100
    assert history[0][1] <= 50

    # --- Figures ---
    figure_book_structure(os.path.join(HERE, "book_structure.png"))
    figure_refine_curve(history, os.path.join(HERE, "refine_curve.png"))
    assert os.path.getsize(os.path.join(HERE, "book_structure.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "refine_curve.png")) > 1000

    print(json.dumps({
        "vague_prompt_score": v["score"],
        "rewritten_prompt_score": r["score"],
        "vague_missing": v["missing"],
        "ethics_flagged": ethical_check(bad),
        "ethics_clean": ethical_check(rewritten),
        "api_tier_for_simple_chat": choose_api_tier(1, 200, 1),
        "api_tier_for_advanced": choose_api_tier(3, 1000, 4),
        "api_plan_valid": plan["valid"],
        "refine_history": history,
        "prompt_lists_ch11_20": LISTS_PER_CHAPTER,
        "total_prompt_lists_ch11_20": sum(LISTS_PER_CHAPTER.values()),
        "figures": ["book_structure.png", "refine_curve.png"],
    }, indent=2))
    print("\n--- Domain prompt built (Ch. 11 pattern) ---\n" + lesson)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
