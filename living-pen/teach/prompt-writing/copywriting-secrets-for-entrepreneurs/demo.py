#!/usr/bin/env python3
"""Demo for the lesson on *Copywriting Secrets for Entrepreneurs*
(Alvaro & Diego Campos, Scribd doc 960961988).

Implements the book's system as real code:

* builders for all ten prompts in the book (diary of pain, diary of the
  dream, objections, clickbait titles, masters' rewrite, positioning,
  fascinations, reels titles, bonus ideas, sell-the-bonus);
* a checklist scorer that grades any copy prompt against the rules of
  the lesson (avatar filled in, role assigned, count requested, DATA
  block, same-chat chaining, no invented claim);
* a small "without-statement" generator and a fascination scorer;
* two figures generated with matplotlib:
  ``copy_pipeline.png`` (the ten prompts as a pipeline) and
  ``idea_counts.png`` (how many ideas each volume prompt asks for).

Run with the teach venv; exits 0 when every check passes.
"""

from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------
# The book's ten prompts, as builders.
# ----------------------------------------------------------------------

MASTERS = ["Gary Halbert", "Eugene Schwartz", "Todd Brown",
           "John Carlton", "Joseph Sugarman"]


def diary_of_pain(avatar: str, pain: str, negative_emotions: str) -> str:
    """Prompt 1 — the avatar's diary page about the pain (Point A)."""
    return (
        f"You just found a diary entry from {avatar} about the struggle "
        f"with {pain}. The entry also describes these negative emotions: "
        f"{negative_emotions}. What does this diary page say? What does it "
        "say about their most repressed emotions and intimate thoughts?"
    )


def diary_of_dream(avatar: str, problem: str) -> str:
    """Prompt 2 — same chat, the diary after the problem is solved (Point B)."""
    return (
        f"Now, write that person's diary page once more, after they have "
        f"already solved the problem of {problem}. What is their life like "
        f"now? How does it feel? What are their most intimate thoughts?"
    )


def objections_list(avatar: str, desire: str, count: int = 20) -> str:
    """Prompt 3a — ask for the avatar's objections / excuses."""
    return (f"Give me a list of {count} objections or excuses that "
            f"{avatar} makes when they want {desire}.")


def without_statement(objection: str, desire: str) -> str:
    """Prompt 3b — turn one objection into a 'without' statement.

    The book's rule: attack the objection; you do not always have to say
    'no'. A time objection can be answered by a short routine, for
    example. Returns the statement plus the objection it attacks.
    """
    return f"Without {objection.lower()} — and still achieve {desire}."


def clickbait_titles(avatar: str, desire: str, vehicle: str = "",
                     count: int = 20) -> str:
    """Prompt 4 — 20 curiosity titles for the avatar's main desire."""
    vehicle_part = f", through {vehicle}" if vehicle else ""
    return (f"Write {count} super clickbait titles for a solution that "
            f"promises {desire} for {avatar}{vehicle_part}.")


def masters_rewrite(titles_prompt: str, master: str) -> str:
    """Prompt 5 — rewrite the titles in the style of a copy legend.

    Must be sent in the SAME chat, immediately after prompt 4.
    """
    if master not in MASTERS:
        raise ValueError(f"unknown master: {master!r}; use one of {MASTERS}")
    return (titles_prompt + "\n\nNow, rewrite each title in the style of "
            f"{master}.")


def positioning_alternatives(avatar: str, desire: str, count: int = 10) -> str:
    """Prompt 6a — what other products does the avatar buy for this desire?"""
    return (f"What other {count} popular products does {avatar} buy "
            f"when they want {desire}?")


def positioning_why_not(desire: str) -> str:
    """Prompt 6b — two sentences each on why each alternative is NOT best."""
    return (f"For each of these, write 2 sentences explaining why they are "
            f"NOT the best option for {desire}.")


def fascinations(niche: str, avatar: str, examples: list[str],
                 count: int = 20) -> str:
    """Prompt 7 — curiosity bullets (fascinations) for a sales page."""
    examples_block = "\n".join(f"- {e}" for e in examples)
    return (
        f"DATA: [Niche] = {niche}\n"
        f"[Avatar] = {avatar}\n"
        "Examples of Fascinations:\n"
        f"{examples_block}\n\n"
        f"Create {count} fascinations that generate curiosity around the "
        "content within my digital product for the niche and avatar "
        "mentioned above. Imagine you are a high-level direct response "
        "copywriter."
    )


def reels_titles(niche: str, avatar: str, vehicle: str,
                 count: int = 20) -> str:
    """Prompt 8 — 20 clickbait titles for TikToks / Reels."""
    return (
        f"DATA: [Niche] = {niche}\n"
        f"[Avatar] = {avatar}\n"
        f"[Transformation vehicle] = {vehicle}\n\n"
        f"Give me a list of {count} super clickbait titles for TikTok and "
        "Reels content to grab the attention of my avatar and present my "
        "vehicle to them in a curious and attractive way. Imagine you are "
        "a high-level direct response copywriter."
    )


def bonus_ideas(niche: str, avatar: str, main_promise: str,
                count: int = 20) -> str:
    """Prompt 9 — bonus ideas that overcome objections / speed the result."""
    return (
        f"DATA: [Niche] = {niche}\n"
        f"[Avatar] = {avatar}\n"
        f"[Main promise of the digital program] = {main_promise}\n\n"
        f"Create {count} bonus ideas for this offer. Imagine you are an "
        "experienced digital marketer or a high-level direct response "
        "copywriter. Make sure the bonuses address the avatar's "
        "objections and facilitate the desired outcome, whether it "
        "provides the result faster, with less effort, or in greater "
        "amount."
    )


def sell_the_bonus(bonus_number: int) -> str:
    """Prompt 10 — describe one bonus so people buy the offer for it alone."""
    return (f"I like bonus number {bonus_number}. Create a description "
            "for that bonus, so strong that people want to buy the whole "
            "offer only to get that bonus.")


# ----------------------------------------------------------------------
# Checklist scoring — the lesson's rules as executable checks.
# ----------------------------------------------------------------------

ROLE_PHRASES = ("direct response copywriter", "digital marketer",
                "copywriter")


def score_prompt(prompt: str, *, needs_data_block: bool = False,
                 needs_count: int | None = None) -> dict:
    """Score a copy prompt against the lesson's checklist.

    Returns a dict with one boolean per check plus ``score`` (0..1) and
    ``passed``. Checks: no unfilled [PLACEHOLDER], a role is assigned,
    a count is requested when the prompt asks for a list, a DATA block
    is present when required, and no invented/false claim marker
    ('guaranteed', '1000% return') is present.
    """
    checks = {
        "no_unfilled_placeholders": not re.search(r"\[[A-Z][A-Z _]+\]", prompt),
        "role_assigned": any(p in prompt.lower() for p in ROLE_PHRASES),
        "count_requested": (str(needs_count) in prompt
                            if needs_count else True),
        "data_block_present": ("DATA:" in prompt if needs_data_block
                               else True),
        "no_invented_claim": not re.search(
            r"guaranteed|1000% return|never fail", prompt, re.I),
        "specific_avatar_or_niche": bool(
            re.search(r"[A-Z][a-z]+ [a-z]+", prompt)),
    }
    passed = sum(checks.values())
    total = len(checks)
    checks["score"] = passed / total
    checks["passed"] = passed == total
    return checks


def fascination_score(fascination: str) -> dict:
    """Score one fascination bullet for curiosity (book's rule 22).

    Curiosity markers: a specific number, a secret/never/how-to hook,
    an open loop ('...'), or a surprising contrast. At least one marker
    is required; two or more is strong.
    """
    markers = {
        "specific_number": bool(re.search(r"\b\d+\b", fascination)),
        "secret_hook": bool(re.search(
            r"secret|never|don't want you to know|what you should",
            fascination, re.I)),
        "open_loop": fascination.rstrip().endswith(("...", "..", "?")),
        "how_to": fascination.lower().startswith("how to"),
    }
    hits = sum(markers.values())
    markers["strength"] = ("strong" if hits >= 2 else
                           "ok" if hits == 1 else "weak")
    return markers


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------

def figure_pipeline(path: str) -> None:
    """The ten prompts as a pipeline: know -> dream -> hook -> position
    -> offer."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    stages = [
        ("1. Pain\ndiary", "Point A"),
        ("2. Dream\ndiary", "Point B"),
        ("3. Object-\nions", "'Without'"),
        ("4. Titles", "20 hooks"),
        ("5. Masters", "rewrite"),
        ("6. Position-\ning", "vs 10 rivals"),
        ("7. Fascin-\nations", "20 bullets"),
        ("8. Reels\ntitles", "20 hooks"),
        ("9. Bonus\nideas", "20 bonuses"),
        ("10. Sell\nbonus", "1 description"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2)
    ax.axis("off")
    ax.set_title("Copywriting Secrets — the ten-prompt pipeline "
                 "(same chat, in order)", fontsize=12, pad=12)
    for i, (label, sub) in enumerate(stages):
        x = i + 0.5
        colour = "#7b1e1e" if i in (0, 1) else "#1e4d7b" if i in (6, 8, 9) else "#2e6b34"
        ax.add_patch(plt.Rectangle((x - 0.42, 0.7), 0.84, 0.9,
                                   facecolor=colour, edgecolor="white"))
        ax.text(x, 1.35, label, ha="center", va="center", fontsize=8,
                color="white", weight="bold")
        ax.text(x, 0.9, sub, ha="center", va="center", fontsize=7.5,
                color="white")
        if i < len(stages) - 1:
            ax.annotate("", xy=(x + 0.55, 1.15), xytext=(x + 0.45, 1.15),
                        arrowprops=dict(arrowstyle="->", color="#333333"))
    ax.text(5, 0.25, "Know the avatar  ->  paint the dream  ->  hook curiosity  "
            "->  beat every alternative  ->  make the offer irresistible",
            ha="center", fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_idea_counts(path: str) -> None:
    """How many ideas each volume prompt in the book asks for."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = ["Objections\n(prompt 3)", "Clickbait titles\n(prompt 4)",
              "Alternatives\n(prompt 6)", "Fascinations\n(prompt 7)",
              "Reels titles\n(prompt 8)", "Bonus ideas\n(prompt 9)"]
    counts = [20, 20, 10, 20, 20, 20]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.bar(labels, counts, color="#7b1e1e", edgecolor="white")
    ax.set_ylabel("Ideas requested in one prompt")
    ax.set_title("Volume is a feature: ask for 20, keep the best 3-5",
                 fontsize=12)
    ax.set_ylim(0, 24)
    for bar, n in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, n + 0.6, str(n),
                ha="center", fontsize=10, weight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------
# Self-test
# ----------------------------------------------------------------------

def main() -> int:
    avatar = "women over 50 who want to lose weight"
    pain = "joint pain that keeps them from playing with their grandchildren"
    desire = "lose 10 kilos without a gym"

    # Build all ten prompts.
    p1 = diary_of_pain(avatar, pain, "shame, frustration, fear of ageing")
    p2 = diary_of_dream(avatar, pain)
    p3 = objections_list(avatar, desire)
    p4 = clickbait_titles(avatar, desire, "a 15-minute home routine")
    p5 = masters_rewrite(p4, "Gary Halbert")
    p6a = positioning_alternatives(avatar, "learn English")
    p6b = positioning_why_not("learn English as a second language")
    p7 = fascinations("losing weight", avatar,
                      ["How to melt 1 pound of belly fat in a week",
                       "What doctors don't want you to know about gastritis..."])
    p8 = reels_titles("losing weight", avatar, "a 15-minute home routine")
    p9 = bonus_ideas("losing weight", avatar,
                     "lose 10 kilos in 12 weeks without a gym")
    p10 = sell_the_bonus(3)

    prompts = [p1, p2, p3, p4, p5, p6a + "\n\n" + p6b, p7, p8, p9, p10]
    assert len(prompts) == 10, "the book has exactly ten prompts"
    for p in prompts:
        assert p and len(p) > 40, f"prompt too short: {p[:40]!r}"

    # Prompt 5 must chain prompt 4 in the same chat.
    assert p4.split("\n")[0] in p5, "masters rewrite must contain prompt 4"
    assert "Gary Halbert" in p5
    # Unknown master is rejected.
    try:
        masters_rewrite(p4, "Not A Copywriter")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown master should raise ValueError")

    # Checklist: fascinations / reels / bonus prompts carry DATA + role + 20.
    for name, prompt in (("fascinations", p7), ("reels", p8), ("bonuses", p9)):
        result = score_prompt(prompt, needs_data_block=True, needs_count=20)
        assert result["passed"], f"{name} failed checklist: {result}"
    # A prompt with an unfilled placeholder fails the checklist.
    bad = score_prompt("Write titles for [AVATAR] about [DESIRE].")
    assert not bad["no_unfilled_placeholders"], "placeholder check missed"
    # An invented claim fails the checklist.
    scam = score_prompt("Guaranteed 1000% return, never fail!")
    assert not scam["no_invented_claim"], "invented-claim check missed"

    # 'Without' statements: one per top objection, keep the best 3-5.
    top_objections = ["enough time to train", "money for a gym",
                      "cooking separate meals"]
    statements = [without_statement(o, desire) for o in top_objections]
    assert len(statements) == 3
    assert all(s.startswith("Without ") for s in statements)

    # Fascination scoring: the book's own examples must score strong/ok.
    examples = [
        "How to melt 1 pound of abdominal fat in a week — just consuming "
        "1 gram of this rare root from India in the mornings.",
        "What doctors don't want you to know about gastritis...",
        "The 5 words you must tell her so she never forgets you...",
        "A plain sentence with no hook at all",
    ]
    scores = [fascination_score(e) for e in examples]
    assert scores[0]["strength"] == "strong", scores[0]
    assert scores[1]["strength"] == "strong", scores[1]
    assert scores[2]["strength"] == "strong", scores[2]
    assert scores[3]["strength"] == "weak", scores[3]

    # Figures.
    figure_pipeline(os.path.join(HERE, "copy_pipeline.png"))
    figure_idea_counts(os.path.join(HERE, "idea_counts.png"))
    for name in ("copy_pipeline.png", "idea_counts.png"):
        path = os.path.join(HERE, name)
        assert os.path.getsize(path) > 5000, f"{name} looks empty"

    print("All 10 book prompts built.")
    print("Checklist: fascinations / reels / bonuses pass; "
          "placeholder + invented-claim prompts correctly rejected.")
    print(f"'Without' statements built: {len(statements)} "
          "(keep the best 3-5 of 20 objections).")
    print("Fascination scoring: 3 book examples strong, 1 plain sentence weak.")
    print("Figures written: copy_pipeline.png, idea_counts.png")
    print("DEMO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
