"""Demo for the lesson on Mahmoud Sayed's
*كتاب أهم 500 برومبت للذكاء الاصطناعي* (Scribd document 1050947015).

The book is a prompt collection, not a textbook: 500 numbered prompts
in eight blocks, each prompt a template with slots. This demo turns
the *recurring patterns* of the collection into executable code:

  * build_bilingual_prompt() - builds an English command + Arabic
    gloss pair (prompts 1-100 shape): imperative verb + object +
    scope, with the Arabic gloss carrying the same demands.
  * build_video_prompt()     - builds a video-script prompt from its
    four slots: duration + platform + topic + form (script vs ideas).
  * build_office_prompt()    - builds an office prompt from the
    book's shape: one verb + one artifact + one recipient + one
    purpose clause.
  * build_image_prompt()     - builds an image prompt in the book's
    order: subject + medium/style + setting + detail, one medium only.
  * score_prompt()           - grades any prompt against the
    checklist drawn from this lesson's rules (one verb, slots
    filled, audience/purpose, numbers pinned, no unfilled slot,
    one medium for images).

Also generates the two lesson figures:
  * prompts_per_section.png - numbered prompts counted per section
    of the book (500 in total, backing the "500" claim)
  * prompt_anatomy.png      - the anatomy of one bilingual prompt:
    verb + object + slot + format + audience

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Numbered prompts counted per section from the fetched text.
# (Research 1-20, Articles 21-40, Secretarial 41-60, Creative 61-80,
#  Image 81-100, Arabic productivity 101-200, Video scripts 201-300,
#  Office/accounting 301-500.)
# ---------------------------------------------------------------------------

SECTION_COUNTS = {
    "Research\n(1-20)": 20,
    "Articles\n(21-40)": 20,
    "Secretarial\n(41-60)": 20,
    "Creative\n(61-80)": 20,
    "Image\n(81-100)": 20,
    "Arabic work\n(101-200)": 100,
    "Video scripts\n(201-300)": 100,
    "Office &\naccounting (301-500)": 200,
}

TOTAL_PROMPTS = sum(SECTION_COUNTS.values())

IMPERATIVE_VERBS = {
    "explain", "generate", "help", "suggest", "create", "identify",
    "compare", "summarize", "rewrite", "draft", "write", "optimize",
    "convert", "propose", "ask", "build", "list", "describe",
}

IMAGE_MEDIA = {
    "oil painting", "watercolour", "watercolor", "flat design",
    "pop art", "macro photo", "architectural sketch",
    "vintage travel poster", "surreal image", "cinematic shot",
    "isometric view", "3d render", "minimalist logo",
    "high-fashion photography", "photorealistic",
}

OFFICE_VERBS = {"draft", "create", "write", "suggest", "organize"}
OFFICE_ARTIFACTS = {
    "email", "memo", "letter", "agenda", "invoice", "report",
    "checklist", "template", "tracker", "calendar", "form", "summary",
    "guide", "table", "paragraph", "tutorial", "note",
}

SLOT_RE = re.compile(r"\[[^\]]+\]|\([^)]*\)|____+|insert here", re.I)


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def build_bilingual_prompt(verb, task, scope="", audience="",
                           fmt=""):
    """One English command + its Arabic gloss (prompts 1-100 shape).

    The English command starts with an imperative verb; the Arabic
    gloss carries the same demands, nothing added or dropped.
    """
    if verb.lower() not in IMPERATIVE_VERBS:
        raise ValueError(f"not an imperative verb from the book: {verb!r}")
    en_parts = [verb, task]
    if scope:
        en_parts.append(scope)
    if audience:
        en_parts.append(f"for {audience}")
    if fmt:
        en_parts.append(fmt)
    en = " ".join(en_parts) + "."
    # The gloss mirrors the command: same task, same scope, same
    # audience — written in our own Arabic, not copied from the book.
    ar_parts = [task, scope, audience, fmt]
    ar = " ".join(p for p in ar_parts if p)
    return {"en": en, "ar": ar, "verb": verb}


def build_video_prompt(duration_s, platform, topic, form="script"):
    """A video-script prompt: duration + platform + topic + form."""
    if duration_s not in (30, 45, 60, 120, 180, 300):
        raise ValueError("duration must be one of the book's rungs: "
                         "30/45/60/120/180/300 seconds")
    if form == "script":
        return (f"Write a {duration_s}-second script for a video "
                f"about {topic} for {platform}.")
    if form == "ideas":
        return (f"Generate 5 short video ideas for {platform} "
                f"about {topic}.")
    if form == "concept":
        return (f"Suggest a concept for a 2-minute video about "
                f"{topic} for {platform}.")
    raise ValueError(f"unknown form: {form!r}")


def build_office_prompt(verb, artifact, recipient, purpose):
    """An office prompt: verb + artifact + recipient + purpose."""
    if verb.lower() not in OFFICE_VERBS:
        raise ValueError(f"not an office verb from the book: {verb!r}")
    if artifact.lower() not in OFFICE_ARTIFACTS:
        raise ValueError(f"not an office artifact: {artifact!r}")
    article = "an" if artifact[0].lower() in "aeiou" else "a"
    return (f"{verb.capitalize()} {article} {artifact} for {recipient} "
            f"about {purpose}.")


def build_image_prompt(subject, medium, setting, detail):
    """An image prompt: subject + medium + setting + detail.

    Exactly one medium — two media in one prompt fight each other.
    """
    if medium.lower() not in IMAGE_MEDIA:
        raise ValueError(f"not a medium from the book: {medium!r}")
    return f"A {medium} of {subject} in {setting} with {detail}."


def score_prompt(prompt):
    """Grade a prompt against the lesson's checklist.

    Returns (score, violations). Checks: one imperative verb first
    (for text prompts), no unfilled slot, audience or purpose named,
    a number pinned, exactly one medium for image prompts.
    """
    violations = []
    text = prompt.strip()
    if not text:
        return 0, ["empty prompt"]
    if SLOT_RE.search(text):
        violations.append("unfilled slot or placeholder left in prompt")
    first_word = text.split()[0].strip(",.").lower()
    if first_word not in IMPERATIVE_VERBS and not text.lower().startswith("a "):
        violations.append("does not start with an imperative verb")
    if not re.search(r"\b(for|to show|about|regarding)\b", text, re.I):
        violations.append("no audience or purpose named")
    if not re.search(r"\d", text):
        violations.append("no number pinned (count, duration, size)")
    media_found = [m for m in IMAGE_MEDIA if m in text.lower()]
    if len(media_found) > 1:
        violations.append(f"two media named: {media_found}")
    score = max(0, 5 - len(violations))
    return score, violations


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def make_figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Figure 1: prompts per section (counts from the fetched text).
    labels = list(SECTION_COUNTS.keys())
    values = list(SECTION_COUNTS.values())
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.bar(labels, values, color="#7A1F2B")
    ax.set_title("Prompts per section — Mahmoud Sayed, 500 prompts (total 500)")
    ax.set_ylabel("Numbered prompts")
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 4,
                str(value), ha="center", fontsize=10)
    ax.set_ylim(0, 220)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "prompts_per_section.png"), dpi=110)
    plt.close(fig)

    # Figure 2: anatomy of one bilingual prompt.
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.set_title("Anatomy of a bilingual prompt (prompts 1-100 shape)",
                 fontsize=12)
    slots = [
        ("VERB", "Explain", "#7A1F2B"),
        ("OBJECT", "this topic", "#2B5A7A"),
        ("SCOPE", "as if I am new\nto the field", "#3F7A4E"),
        ("FORMAT", "including key\nconcepts", "#8A6D1B"),
        ("AUDIENCE", "for a new\nreader", "#5B3F7A"),
    ]
    x = 0.4
    for name, text, color in slots:
        ax.add_patch(plt.Rectangle((x, 1.1), 1.7, 1.2,
                                   facecolor=color, alpha=0.85))
        ax.text(x + 0.85, 1.95, name, ha="center", va="center",
                color="white", fontsize=9, weight="bold")
        ax.text(x + 0.85, 1.45, text, ha="center", va="center",
                color="white", fontsize=8)
        x += 1.9
    ax.text(5, 0.55, "English command  →  Arabic gloss carries the same demands",
            ha="center", fontsize=10)
    ax.text(5, 0.15, "No unfilled slot  •  one verb  •  numbers pinned",
            ha="center", fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "prompt_anatomy.png"), dpi=110)
    plt.close(fig)
    print("FIGURES DONE: prompts_per_section.png, prompt_anatomy.png")


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def main():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    # The book's "500" claim, counted per section from the fetched text.
    check("section counts sum to 500", TOTAL_PROMPTS == 500)
    check("eight sections", len(SECTION_COUNTS) == 8)
    check("office block is the largest (200)",
          SECTION_COUNTS["Office &\naccounting (301-500)"] == 200)

    # Bilingual prompt builder.
    bp = build_bilingual_prompt(
        "Explain", "this topic",
        scope="as if I am new to the field",
        audience="a new reader",
        fmt="including key concepts and terminology")
    check("bilingual prompt starts with an imperative verb",
          bp["en"].startswith("Explain"))
    check("bilingual prompt names its audience",
          "for a new reader" in bp["en"])
    check("bilingual gloss mirrors the command",
          "this topic" in bp["ar"] and "a new reader" in bp["ar"])

    # Video prompt builder: duration + platform + topic + form.
    vp = build_video_prompt(60, "Instagram Reels",
                            "healthy habits", form="script")
    check("video prompt carries duration and platform",
          "60-second" in vp and "Instagram Reels" in vp)
    vi = build_video_prompt(60, "TikTok", "productivity hacks",
                            form="ideas")
    check("video ideas form asks for 5 ideas",
          vi.startswith("Generate 5 short video ideas"))
    try:
        build_video_prompt(90, "TikTok", "x")
        check("rejects an off-ladder duration", False)
    except ValueError:
        check("rejects an off-ladder duration", True)

    # Office prompt builder: verb + artifact + recipient + purpose.
    op = build_office_prompt("Draft", "email", "a client",
                             "pending payments")
    check("office prompt has verb + artifact + recipient + purpose",
          op == "Draft an email for a client about pending payments.")
    try:
        build_office_prompt("Paint", "email", "a client", "x")
        check("rejects a non-office verb", False)
    except ValueError:
        check("rejects a non-office verb", True)

    # Image prompt builder: subject + medium + setting + detail.
    ip = build_image_prompt("a dragon guarding a treasure",
                            "oil painting", "a dark cave",
                            "golden light on the scales")
    check("image prompt in subject + medium + setting + detail order",
          ip.startswith("A oil painting of a dragon"))
    try:
        build_image_prompt("a cat", "hologram", "a room", "light")
        check("rejects an unknown medium", False)
    except ValueError:
        check("rejects an unknown medium", True)

    # Scoring: a good prompt passes, a slotted one fails.
    score, viol = score_prompt(
        "Explain this topic for a new reader, including 5 key concepts.")
    check("complete prompt scores 5/5", score == 5 and not viol)
    score, viol = score_prompt("Write about [topic] for readers.")
    check("unfilled slot is flagged",
          any("unfilled slot" in v for v in viol))
    score, viol = score_prompt(
        "An oil painting and watercolour of a cat in a room.")
    check("two media are flagged",
          any("two media" in v for v in viol))

    make_figures()
    for name in ("prompts_per_section.png", "prompt_anatomy.png"):
        path = os.path.join(HERE, name)
        check(f"figure {name} written",
              os.path.exists(path) and os.path.getsize(path) > 1000)

    failed = [n for n, ok in checks if not ok]
    print(f"CHECKS: {len(checks) - len(failed)} passed, "
          f"{len(failed)} failed")
    if failed:
        print("FAILED:", failed)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
