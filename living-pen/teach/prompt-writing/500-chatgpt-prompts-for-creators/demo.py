"""Demo for the lesson on Kumail Mehdi's
*500+ ChatGPT Prompts for Creators* (First Edition, May 2025).

The book is a prompt collection, not a textbook: 22 workflow chapters,
each split into phases, each phase a list of templated prompts with
slots like (topic), (audience) and [Your Niche]. This demo turns the
*recurring patterns* of the collection into executable code:

  * build_creator_prompt() - fills a phase template's slots and
    assembles a complete creator prompt (role + number + format +
    topic + audience + facts + exclusion + follow-up).
  * score_creator_prompt() - grades any creator prompt against the
    checklist drawn from the lesson's rules (Ch. 1 technique table
    and Ch. 24's five tips).
  * chain_workflow()       - builds a phase-by-phase prompt chain for
    a whole workflow (research -> outline -> draft -> optimize ->
    promote), each step feeding the previous step's output forward.
  * flag_sensitive()       - marks prompts that need human
    verification before use (the book's own health-chapter caveat).
  * CHAPTER_COUNTS         - the numbered prompts counted per chapter
    from the fetched text (701 in total, backing the "500+" claim).

Also generates the two lesson figures:
  * prompts_per_chapter.png - numbered prompts per workflow chapter
  * creator_pipeline.png    - the six-phase creator workflow pipeline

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
# Numbered prompts counted per workflow chapter from the fetched text.
# (Ch. 1 is the introduction/technique table, Ch. 24 the five tips,
#  Ch. 25 the wrap-up/upsell; they carry no numbered prompt lists.)
# ---------------------------------------------------------------------------

CHAPTER_COUNTS = {
    "02 Blogging": 28,
    "03 SEO": 34,
    "04 Marketing": 48,
    "05 Business": 31,
    "06 Storytelling": 32,
    "07 Web Dev": 35,
    "08 Students": 32,
    "09 Education": 29,
    "10 Comedy": 35,
    "11 History": 32,
    "12 Health": 32,
    "13 Art": 28,
    "14 Food": 32,
    "15 Music": 32,
    "16 Gaming": 27,
    "17 Pets": 28,
    "18 Finance": 25,
    "19 Fitness": 40,
    "20 Science": 32,
    "21 Technology": 30,
    "22 Sports": 30,
    "23 Travel": 29,
}

# The six-phase creator workflow (Ch. 2) — the book's spine, repeated
# in different shapes by almost every other workflow chapter.
CREATOR_PHASES = [
    "Research & Ideation",
    "Structuring & Outlining",
    "Writing the Post",
    "Optimization & Engagement",
    "Visuals & Multimedia",
    "Promotion & Community",
]

WORKFLOWS = {
    "blogging": CREATOR_PHASES,
    "seo": [
        "Keyword Research & Ideation",
        "Content Creation & Optimization",
        "On-Page & Technical SEO",
        "Link Building & Outreach",
        "Performance Tracking & Analytics",
        "Local & Sustained SEO",
    ],
    "marketing": [
        "Research, Audience & Positioning",
        "Messaging & Copywriting",
        "Email Marketing & Nurture",
        "Social Media & Content",
        "Video & Visual Messaging",
        "Campaign Management",
        "Optimization, Testing & ROI",
        "Content Strategy & Thought Leadership",
    ],
    "storytelling": [
        "Ideation & Concept",
        "Worldbuilding & Character Design",
        "Plot, Structure & Outline",
        "Scene Writing & Emotional Depth",
        "Marketing, Hooks & Publishing",
    ],
}

# ---------------------------------------------------------------------------
# Prompt builder: one template per phase kind, slots filled by the caller.
# The template itself encodes the book's recurring moves: a role, a
# number, a format, an audience, facts first, an exclusion, and a
# follow-up question (Ch. 1 table + Ch. 24 tips 2 and 3).
# ---------------------------------------------------------------------------

PHASE_TEMPLATES = {
    "research": (
        "You are an expert {role}. List {count} {deliverable} about {topic} "
        "for {audience}. Use these facts: {facts}. "
        "Present the results as {output_format}. "
        "Avoid {exclusion}. After the list, ask me two follow-up questions "
        "to narrow the topic further."
    ),
    "outline": (
        "You are an expert {role}. Create an outline for {topic} for "
        "{audience}, using the outline above as the starting point. "
        "Use these facts: {facts}. The outline must have {count} sections "
        "and be presented as {output_format}. "
        "Avoid {exclusion}. After the outline, ask me two follow-up "
        "questions to refine the structure."
    ),
    "draft": (
        "You are an expert {role}. Write a {length} draft about {topic} "
        "for {audience}, following the outline above section by section. "
        "Use these facts: {facts}. Tone: {tone}. "
        "Avoid {exclusion}. After the draft, ask me two follow-up "
        "questions to improve it."
    ),
    "optimize": (
        "You are an expert {role}. Give me {count} ways to optimize the "
        "draft above about {topic} for {audience}, focusing on {focus}. "
        "Use these facts: {facts}. Present them as {output_format}. "
        "Avoid {exclusion}. After the list, ask me two follow-up "
        "questions about which option to apply first."
    ),
    "promote": (
        "You are an expert {role}. Create {count} promotional {deliverable} "
        "for {topic} aimed at {audience}, based on the draft above. "
        "Use these facts: {facts}. Tone: {tone}. "
        "Avoid {exclusion}. After the posts, ask me two follow-up "
        "questions to pick the strongest one."
    ),
}

# Which template kind each creator phase uses.
PHASE_KIND = {
    "Research & Ideation": "research",
    "Structuring & Outlining": "outline",
    "Writing the Post": "draft",
    "Optimization & Engagement": "optimize",
    "Visuals & Multimedia": "optimize",
    "Promotion & Community": "promote",
}


def build_creator_prompt(template_kind: str, **slots) -> str:
    """Fill a phase template; fail loudly if any slot is left empty."""
    template = PHASE_TEMPLATES[template_kind]
    prompt = template.format(**slots)
    leftover = re.findall(r"\{[^}]+\}", prompt)
    assert not leftover, f"unfilled slots remain: {leftover}"
    return prompt


# ---------------------------------------------------------------------------
# Scorer: the lesson's checklist, total out of 100.
# ---------------------------------------------------------------------------

CHECKS = [
    ("has_role", 15, "assigns a role or style anchor (act as / you are)"),
    ("has_audience", 15, "names who the output is for"),
    ("has_number", 10, "pins a count or a length in numbers"),
    ("has_format", 15, "specifies the output format"),
    ("has_specific_topic", 10, "topic is specific, not a bare noun"),
    ("has_facts_first", 10, "supplies facts/data before asking"),
    ("has_exclusion", 10, "states what to avoid or leave out"),
    ("has_followup", 5, "asks the model to ask follow-up questions"),
    ("no_empty_slots", 10, "no unfilled (topic) / [niche] placeholders"),
]


def score_creator_prompt(prompt: str) -> dict:
    """Score a creator prompt 0-100 against the lesson checklist."""
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_role"] = ("you are" in low or "act as" in low
                           or "in the style of" in low)
    results["has_audience"] = "for " in low or "audience" in low
    results["has_number"] = bool(re.search(r"\b\d+\b", low)) and bool(
        re.search(r"\b(word|words|section|sections|way|ways|idea|ideas|"
                  r"headline|headlines|tip|tips|post|posts|email|emails|"
                  r"minute|minutes|promotional)\b", low))
    results["has_format"] = bool(re.search(
        r"\b(table|list|outline|blog post|post|posts|email|script|article|"
        r"bulleted|numbered|checklist|headline|carousel|summary)\b", low))
    results["has_specific_topic"] = len(words) >= 15
    results["has_facts_first"] = ("use these facts" in low
                                  or "based on" in low or "paste" in low)
    results["has_exclusion"] = ("avoid" in low or "don't" in low
                                or "do not include" in low
                                or "only explain" in low)
    results["has_followup"] = "follow-up question" in low
    results["no_empty_slots"] = not re.search(r"\[[^\]]+\]|\((topic|"
                                              r"audience|niche|insert[^)]*)\)",
                                              prompt, re.IGNORECASE)
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    detail = {name: (weight if results[name] else 0)
              for name, weight, _ in CHECKS}
    return {"score": total, "checks": results, "detail": detail,
            "missing": [name for name, _, _ in CHECKS if not results[name]]}


# ---------------------------------------------------------------------------
# Workflow chaining: one prompt per phase, each feeding the last forward.
# ---------------------------------------------------------------------------

def chain_workflow(workflow: str, topic: str, audience: str,
                   facts: str) -> list:
    """Build the phase-by-phase prompt chain for one workflow."""
    phases = WORKFLOWS[workflow]
    chain = []
    for phase in phases:
        kind = PHASE_KIND.get(phase, "research")
        slots = {
            "role": "content strategist",
            "count": 10,
            "deliverable": "ideas",
            "topic": topic,
            "audience": audience,
            "facts": facts,
            "output_format": "a numbered list",
            "exclusion": "generic advice with no examples",
            "length": "800-word",
            "tone": "friendly and professional",
            "focus": "headlines and readability",
        }
        prompt = build_creator_prompt(kind, **slots)
        chain.append((phase, prompt))
    return chain


def choose_phase(task: str) -> str:
    """Pick the creator-workflow phase a task belongs to."""
    low = task.lower()
    if any(k in low for k in ("keyword", "idea", "brainstorm", "research",
                              "trending", "topic")):
        return "Research & Ideation"
    if any(k in low for k in ("outline", "structure", "plan", "organize")):
        return "Structuring & Outlining"
    if any(k in low for k in ("headline", "optimize", "seo", "engagement",
                              "convert")):
        return "Optimization & Engagement"
    if any(k in low for k in ("write", "draft", "introduction", "story",
                              "chapter")):
        return "Writing the Post"
    if any(k in low for k in ("image", "video", "visual", "graphic",
                              "audio")):
        return "Visuals & Multimedia"
    return "Promotion & Community"


# ---------------------------------------------------------------------------
# Sensitive topics: the book's own health-chapter caveat, generalised.
# A prompt touching these must be verified against a trusted source
# before its answer is used — the model is not the authority.
# ---------------------------------------------------------------------------

SENSITIVE_TOPICS = ("health", "medical", "diagnos", "treatment",
                    "invest", "finance", "legal", "tax", "drug",
                    "disease", "therapy")


def flag_sensitive(prompt: str) -> str | None:
    """Return the sensitive topic found, or None if the prompt is safe."""
    low = prompt.lower()
    for topic in SENSITIVE_TOPICS:
        if topic in low:
            return topic
    return None


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_prompts_per_chapter(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(CHAPTER_COUNTS.keys())
    counts = [CHAPTER_COUNTS[n] for n in names]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    colors = ["#2e75b6" if c >= 30 else "#5b9bd5" for c in counts]
    ax.bar(names, counts, color=colors)
    ax.axhline(500 / 22, color="#c0392b", linestyle="--", linewidth=1,
               label="average if exactly 500 prompts (22.7/chapter)")
    for i, c in enumerate(counts):
        ax.text(i, c + 0.8, str(c), ha="center", fontsize=8)
    ax.set_ylabel("Numbered prompts counted")
    ax.set_ylim(0, max(counts) + 6)
    ax.set_title("Numbered prompts per workflow chapter — Mehdi (2025)\n"
                 "701 counted in total: the '500+' claim holds",
                 fontsize=11, fontweight="bold")
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_creator_pipeline(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ax.set_title("The creator workflow pipeline — Ch. 2 (repeated by "
                 "every workflow chapter)",
                 fontsize=11, fontweight="bold", pad=12)
    colors = ["#1f4e79", "#2e75b6", "#5b9bd5", "#70ad47", "#ed7d31",
              "#7030a0"]
    labels = ["Research &\nIdeation", "Structuring &\nOutlining",
              "Writing\nthe Post", "Optimization &\nEngagement",
              "Visuals &\nMultimedia", "Promotion &\nCommunity"]
    box_w, gap = 1.45, 0.2
    for i, (phase, color) in enumerate(zip(CREATOR_PHASES, colors)):
        x = 0.15 + i * (box_w + gap)
        box = FancyBboxPatch((x, 1.0), box_w, 1.3,
                             boxstyle="round,pad=0.05", facecolor=color,
                             edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(x + box_w / 2, 1.95, f"{i + 1}", ha="center", va="center",
                color="white", fontsize=13, fontweight="bold")
        ax.text(x + box_w / 2, 1.35, labels[i], ha="center", va="center",
                color="white", fontsize=8.5, fontweight="bold")
        if i < len(CREATOR_PHASES) - 1:
            arrow = FancyArrowPatch((x + box_w + 0.02, 1.65),
                                    (x + box_w + gap - 0.02, 1.65),
                                    arrowstyle="->", mutation_scale=14,
                                    color="#444444", linewidth=1.5)
            ax.add_patch(arrow)
    ax.text(5, 0.55, "Each phase's output is the next phase's input — "
                     "one prompt per phase, chained in order.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    # --- Chapter counts back the "500+" claim ---
    total = sum(CHAPTER_COUNTS.values())
    assert total == 701, f"chapter counts sum to {total}, expected 701"
    assert total > 500, "the book's 500+ claim must hold on the count"

    # --- Build one full creator prompt (research phase) ---
    research = build_creator_prompt(
        "research", role="SEO strategist", count=10,
        deliverable="long-tail keyword ideas",
        topic="home baking for beginners",
        audience="beginner home bakers in Cairo",
        facts="the blog already ranks for 'easy bread recipes'",
        output_format="a table with keyword and search intent",
        exclusion="keywords about professional bakeries")
    assert "You are an expert SEO strategist" in research
    assert "10 long-tail keyword ideas" in research
    scored = score_creator_prompt(research)
    assert scored["score"] >= 90, f"built prompt scored {scored['score']}"

    # --- Vague vs. built (Ch. 1: better prompt, better answer) ---
    vague = "Write a blog post about baking."
    vague_score = score_creator_prompt(vague)["score"]
    assert vague_score <= 30, f"vague prompt scored {vague_score}, too high"
    assert scored["score"] - vague_score >= 50

    # --- Phase picker (Ch. 2 workflow) ---
    assert choose_phase("find trending keywords for my niche") == \
        "Research & Ideation"
    assert choose_phase("make an outline for my post") == \
        "Structuring & Outlining"
    assert choose_phase("write the introduction") == "Writing the Post"
    assert choose_phase("write better headlines") == \
        "Optimization & Engagement"
    assert choose_phase("make a video script for the post") == \
        "Visuals & Multimedia"
    assert choose_phase("promote the post on social media") == \
        "Promotion & Community"

    # --- Full workflow chain: 6 phases, each feeding the last ---
    chain = chain_workflow("blogging", "home baking for beginners",
                           "beginner home bakers in Cairo",
                           "the blog already ranks for 'easy bread recipes'")
    assert len(chain) == 6, f"blogging chain has {len(chain)} phases"
    assert [p for p, _ in chain] == CREATOR_PHASES
    for phase, prompt in chain:
        assert score_creator_prompt(prompt)["score"] >= 90, \
            f"phase {phase} prompt scored low"
        assert "home baking for beginners" in prompt
    assert "outline above" in chain[1][1]  # outline feeds on research
    assert "draft above" in chain[3][1]    # optimize feeds on the draft

    # --- Unfilled slots must fail loudly, not silently ship ---
    try:
        build_creator_prompt("research", role="coach", count=5)
        raise AssertionError("missing slots did not raise")
    except KeyError:
        pass  # .format() raises on a missing keyword — acceptable

    # --- Sensitive-topic flag (the book's health-chapter caveat) ---
    health = "What are the most effective treatments for depression today?"
    assert flag_sensitive(health) == "treatment"
    assert flag_sensitive(research) is None

    # --- Figures ---
    figure_prompts_per_chapter(
        os.path.join(HERE, "prompts_per_chapter.png"))
    figure_creator_pipeline(os.path.join(HERE, "creator_pipeline.png"))
    assert os.path.getsize(
        os.path.join(HERE, "prompts_per_chapter.png")) > 1000
    assert os.path.getsize(
        os.path.join(HERE, "creator_pipeline.png")) > 1000

    print(json.dumps({
        "numbered_prompts_counted": total,
        "book_claim": "500+",
        "claim_holds": total > 500,
        "built_prompt_score": scored["score"],
        "vague_prompt_score": vague_score,
        "improvement": scored["score"] - vague_score,
        "chain_phases": [p for p, _ in chain],
        "chain_scores": [score_creator_prompt(p)["score"]
                         for _, p in chain],
        "sensitive_flag_for_health_prompt": flag_sensitive(health),
        "figures": ["prompts_per_chapter.png", "creator_pipeline.png"],
    }, indent=2))
    print("\n--- Built creator prompt (research phase) ---\n" + research)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
