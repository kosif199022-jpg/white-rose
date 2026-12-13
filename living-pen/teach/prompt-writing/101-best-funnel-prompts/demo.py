"""Demo for the lesson on *101 Best Funnel Prompts* (FREEDOM FUNNELS).

Implements the lesson's rules as real, executed Python:

* build a funnel prompt from the book's 8-step framework
  (framework -> context -> role -> brainstorm -> prompts -> engineer
  -> formulas -> reverse engineer);
* score any funnel prompt against a checklist drawn from the lesson;
* map copywriting formulas to funnel stages;
* reverse-engineer a reusable template (niche / framework / topics /
  examples) from a finished piece of copy;
* build format variants of one brief that differ only in format and
  aspect ratio (Rule: repurpose, don't re-shoot);
* draw two figures with matplotlib.

Run with the teach venv. Exits 0 only if every check passes.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# ---------------------------------------------------------------------------
# The book's 8-step framework (Rule 7)
# ---------------------------------------------------------------------------

FRAMEWORK_STEPS = [
    "frameworks",      # ask what the model prefers to be fed
    "context",         # describe the business and the offer
    "role",            # assign a specialist role
    "brainstorm",      # ideas, headlines, angles, stories
    "prompts",         # the actual writing prompts
    "engineer",        # optimise and expand the responses
    "formulas",        # test new formulas on the same input
    "reverse engineer",  # turn good outputs back into templates
]

# The book's 16-item context list (Rule 13), in my own summary wording.
CONTEXT_FIELDS = [
    "who you are", "business name", "problem solved", "customer pain",
    "solution sold", "benefits", "impact of solving", "emotions felt",
    "offers", "how it helped people", "testimonials", "backstory",
    "epiphany", "mission", "guarantee", "faqs",
]

# Copywriting formulas collected by the book (Rule 29), mapped to the
# funnel stage each one fits best (Rules 30-32).
FORMULAS = {
    "AIDA": "awareness",
    "Story-Selling": "awareness",
    "PAS": "interest",
    "Pain-Pleasure": "interest",
    "Before-After-Bridge": "desire",
    "Value Proposition": "desire",
    "USP": "desire",
    "EPIC": "desire",
    "Social Proof": "decision",
    "Scarcity": "decision",
    "FAB": "decision",
    "Solution-Focus": "decision",
    "Future Pacing": "decision",
    "Transformational": "decision",
    "Customer Journey": "retention",
}

FUNNEL_STAGES = ["awareness", "interest", "desire", "decision", "retention"]

# The five prompting habits the model recommends in the book (Rule 9).
FIVE_HABITS = [
    "clear and specific",
    "provide context",
    "open-ended questions",
    "natural language",
    "patient",
]


def build_funnel_prompt(context, role, asset, formula, audience,
                        call_to_action):
    """Build one funnel writing prompt from the framework (Rules 7, 13,
    17, 19, 30). Returns the ordered chain of messages, not one blob:
    context first, role second, brainstorm third, then the prompt."""
    missing = [f for f in ("business name", "problem solved", "solution sold",
                           "customer pain", "benefits", "guarantee")
               if f not in context]
    if missing:
        raise ValueError(f"context is missing: {', '.join(missing)}")
    if formula not in FORMULAS:
        raise ValueError(f"unknown formula: {formula}")
    ctx = "; ".join(f"{k}: {context[k]}" for k in sorted(context))
    return [
        ("context",
         f"Here is context about my business before we write anything: {ctx}. "
         "Please restate the offer, the audience and the goal in your own "
         "words so I can check you understood."),
        ("role", f"Act as {role}."),
        ("brainstorm",
         f"Before drafting, give me 5 angles and 10 headlines for a "
         f"{asset} for {audience}. I will pick the best ones."),
        ("prompt",
         f"Write the {asset} for {audience} using the {formula} formula "
         f"({formula} in order). One clear call to action: {call_to_action}."),
    ]


def score_funnel_prompt(prompt):
    """Score a funnel prompt against the lesson checklist (Rules 9, 10,
    13, 17, 24, 30, 31, 36). Returns (score, max_score, failed_checks)."""
    text = prompt.lower()
    checks = {
        "context present": any(w in text for w in
                               ("context", "my business", "we sell", "we offer")),
        "specific role": bool(re.search(r"act as (a |an )?\w+", text)),
        "names an audience": bool(re.search(
            r"for (course creators|small business|busy|parents|owners|"
            r"coaches|freelancers|students|marketers|creators)", text)),
        "one formula named": any(f.lower() in text for f in FORMULAS),
        "one call to action": "call to action" in text or "cta" in text,
        "no immediate ask": not bool(re.match(
            r"\s*(write|give me|create).{0,60}$", text.strip())),
        "no invented proof": not bool(re.search(
            r"\d+%|no\. ?1|best-selling|testimonial", text)),
        "asks for options, not one draft": any(
            w in text for w in ("10 headlines", "5 angles", "give me 5",
                                "give me 10", "options", "ideas")),
    }
    failed = [name for name, ok in checks.items() if not ok]
    return len(checks) - len(failed), len(checks), failed


def reverse_engineer_template(copy_text):
    """Reverse prompt engineering (Rule 34): turn finished copy into a
    reusable template with the niche slots blanked out. The extraction
    is deliberately shallow and honest: it recovers the asset type,
    the formula shape and the topic slots, and marks what it cannot
    know (audience, proof) as blanks to fill from context."""
    text = copy_text.strip()
    asset = "sales page"
    for candidate in ("email", "landing page", "sales page", "ad",
                      "social post", "video script", "headline"):
        if candidate in text.lower():
            asset = candidate
            break
    formula = None
    for name in FORMULAS:
        if name.lower() in text.lower():
            formula = name
            break
    words = re.findall(r"[A-Za-z][A-Za-z\-']+", text)
    topics = sorted({w.lower() for w in words if len(w) > 5})[:5]
    return {
        "niche": "[FILL: niche]",
        "framework": asset,
        "topics": topics or ["[FILL: topics]"],
        "formula": formula or "[FILL: formula — PAS / AIDA / BAB]",
        "examples": [text[:120] + ("..." if len(text) > 120 else "")],
        "audience": "[FILL: audience — from your context, never invented]",
        "proof": "[FILL: real testimonial / number — from your context]",
    }


def build_variants(brief, variants):
    """Repurpose, don't re-shoot (Rule 24 + Director proposal 3): one
    brief generates format variants that differ ONLY in format and
    aspect ratio; subject, audience and benefit stay identical."""
    out = {}
    for name, (fmt, ratio) in variants.items():
        out[name] = (
            f"{brief['subject']} for {brief['audience']}: "
            f"pain {brief['pain']}, benefit {brief['benefit']}, "
            f"formula {brief['formula']}. Format: {fmt}, aspect ratio {ratio}."
        )
    return out


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_framework(path):
    """The 8-step framework as a pipeline (Rule 7)."""
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("101 Best Funnel Prompts — the 8-step framework",
                 fontsize=12, fontweight="bold")
    for i, step in enumerate(FRAMEWORK_STEPS):
        ax.add_patch(plt.Rectangle((i + 0.06, 0.30), 0.88, 0.42,
                                   facecolor="#7b2d26" if i in (1, 4) else "#e8dcc8",
                                   edgecolor="#7b2d26"))
        ax.text(i + 0.5, 0.51, step, ha="center", va="center",
                fontsize=8, color="white" if i in (1, 4) else "#333333")
        if i < 7:
            ax.annotate("", xy=(i + 1.0, 0.51), xytext=(i + 0.94, 0.51),
                        arrowprops=dict(arrowstyle="->", color="#7b2d26"))
    ax.text(4, 0.12, "context (step 2) and prompts (step 5) are the load-bearing steps — "
            "never skip ahead to the writing step", ha="center", fontsize=8,
            style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_formula_stages(path):
    """Which formula fits which funnel stage (Rules 30-32)."""
    counts = {stage: sum(1 for s in FORMULAS.values() if s == stage)
              for stage in FUNNEL_STAGES}
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(list(counts), list(counts.values()), color="#7b2d26")
    ax.set_ylabel("formulas in the book")
    ax.set_title("Copywriting formulas per funnel stage (15 formulas)",
                 fontsize=12, fontweight="bold")
    for bar, stage in zip(bars, counts):
        names = ", ".join(n for n, s in FORMULAS.items() if s == stage)
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                str(int(bar.get_height())), ha="center", fontsize=10)
        ax.text(bar.get_x() + bar.get_width() / 2, -0.9, names,
                ha="center", va="top", fontsize=6.5, rotation=0, wrap=True)
    ax.set_ylim(0, max(counts.values()) + 1)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def main():
    failures = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name
              + (f" — {detail}" if detail else ""))
        if not cond:
            failures.append(name)

    # 1. Framework order and length (Rule 7).
    check("framework has 8 steps in order",
          FRAMEWORK_STEPS == ["frameworks", "context", "role", "brainstorm",
                              "prompts", "engineer", "formulas",
                              "reverse engineer"],
          " -> ".join(FRAMEWORK_STEPS))
    check("context list has 16 items", len(CONTEXT_FIELDS) == 16)
    check("five habits listed", len(FIVE_HABITS) == 5)
    check("15 formulas collected", len(FORMULAS) == 15,
          f"{len(FORMULAS)} formulas")

    # 2. Build a funnel prompt chain (Rules 7, 13, 17, 30).
    context = {
        "business name": "Freedom Funnels Studio",
        "problem solved": "course creators cannot turn traffic into sales",
        "solution sold": "done-for-you sales funnel building",
        "customer pain": "leaving money on the table",
        "benefits": "more sales from the same traffic",
        "guarantee": "14-day money-back guarantee",
    }
    chain = build_funnel_prompt(
        context, role="a highly experienced copywriter from a successful "
        "funnel agency", asset="landing page", formula="PAS",
        audience="course creators", call_to_action="book a free funnel audit")
    check("chain has 4 messages in framework order",
          [m[0] for m in chain] == ["context", "role", "brainstorm", "prompt"])
    check("chain asks for confirmation of context",
          "restate" in chain[0][1])
    check("chain brainstorms before drafting",
          "10 headlines" in chain[2][1])
    check("chain names the formula and the CTA",
          "PAS" in chain[3][1] and "book a free funnel audit" in chain[3][1])
    print("--- built chain ---")
    for kind, msg in chain:
        print(f"[{kind}] {msg}")
    print("--- end chain ---")

    # Missing context must fail loudly (Rule 6/13).
    try:
        build_funnel_prompt({"business name": "X"}, "a copywriter",
                            "email", "AIDA", "creators", "buy now")
        check("missing context raises", False, "no error raised")
    except ValueError as exc:
        check("missing context raises", True, str(exc))
    try:
        build_funnel_prompt(context, "a copywriter", "email", "NOPE",
                            "creators", "buy now")
        check("unknown formula raises", False, "no error raised")
    except ValueError as exc:
        check("unknown formula raises", True, str(exc))

    # 3. Score a good prompt vs the immediate ask (Rules 9, 10, 30).
    good = ("Here is context about my business: we sell done-for-you "
            "funnel building for course creators. Act as a highly "
            "experienced copywriter. Give me 10 headlines and 5 angles "
            "for a landing page for course creators using the PAS formula. "
            "One call to action: book a free audit.")
    good_score, good_max, good_failed = score_funnel_prompt(good)
    check("good prompt scores 8/8",
          good_score == good_max, f"{good_score}/{good_max} failed={good_failed}")
    bad = "Write sales copy for my funnel agency."
    bad_score, bad_max, bad_failed = score_funnel_prompt(bad)
    check("immediate ask scores low", bad_score <= 3,
          f"{bad_score}/{bad_max} failed={bad_failed}")

    # 4. Formula -> stage mapping covers every stage (Rules 30-32).
    covered = {s for s in FORMULAS.values()}
    check("every funnel stage has at least one formula",
          set(FUNNEL_STAGES) <= covered, f"covered={sorted(covered)}")
    check("PAS fits interest, AIDA fits awareness, BAB fits desire",
          FORMULAS["PAS"] == "interest" and FORMULAS["AIDA"] == "awareness"
          and FORMULAS["Before-After-Bridge"] == "desire")

    # 5. Reverse engineering (Rule 34).
    sample = ("PAS sales page for a funnel course: the problem is wasted "
              "traffic, the pain is lost revenue, the solution is a proven "
              "funnel system.")
    template = reverse_engineer_template(sample)
    check("reverse engineering finds the formula",
          template["formula"] == "PAS", str(template["formula"]))
    check("reverse engineering blanks audience and proof",
          template["audience"].startswith("[FILL")
          and template["proof"].startswith("[FILL"))
    check("template has all four slots (Rule 27)",
          all(k in template for k in ("niche", "framework", "topics", "examples")))

    # 6. Variants share the brief, differ only in format/ratio (Rule 24).
    brief = {"subject": "funnel course hero image",
             "audience": "course creators",
             "pain": "leaving money on the table",
             "benefit": "more sales from the same traffic",
             "formula": "PAS"}
    variants = build_variants(brief, {
        "hero": ("landing-page hero", "16:9"),
        "social": ("social post", "9:16"),
        "email": ("email header", "16:9"),
    })
    check("three variants built", len(variants) == 3)
    shared = all(brief["audience"] in v and brief["benefit"] in v
                 for v in variants.values())
    check("variants share audience and benefit", shared)
    check("variants differ in format/ratio",
          len({v.split("Format: ")[1] for v in variants.values()}) == 3)

    # 7. Figures.
    figure_framework(os.path.join(HERE, "funnel_framework.png"))
    figure_formula_stages(os.path.join(HERE, "formula_stage_map.png"))
    figs_ok = all(
        os.path.getsize(os.path.join(HERE, f)) > 1000
        for f in ("funnel_framework.png", "formula_stage_map.png"))
    check("both figures generated and non-trivial", figs_ok)

    print(f"\n{len(failures)} failures" if failures else "\nAll checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
