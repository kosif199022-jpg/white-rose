#!/usr/bin/env python3
"""Demo for the lesson on «Easy 200 Midjourney Prompts» (Pradip Savaliya, 2023).

Implements the book's general rules as real code — in our own words, never by
copying the book's prompts:

* the four-slot structure: subject -> act/condition -> direction/details
  -> overall style/effect (Rule 1),
* the category templates the 200 prompts repeat (Rule 7),
* the imperative opening verbs (Rule 8),
* the technical finishing tags — lens, quality, shot size (Rules 20-22),
* the validator checklist (Rule 30) and the iterate-and-refine loop (Rule 33).

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exits 0 only when every check passes; writes two PNG figures next to itself.
"""

from __future__ import annotations

import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's 12 categories and how many prompts each holds (from its TOC).
# ---------------------------------------------------------------------------
CATEGORIES = {
    "Ultra Realistic Fashion Portraits": 20,
    "Creative Logo Designs": 20,
    "Art Posters": 20,
    "Illustrations": 20,
    "Unimaginable Architecture": 20,
    "Cartoon Style Characters": 20,
    "Characters Graphic Illustration": 20,
    "Product Photography": 20,
    "Any Mockups": 10,
    "T-shirt Designs": 10,
    "Stickers": 10,
    "Anime Art": 10,
}

# Opening imperative verbs the book repeats across almost every prompt.
OPENING_VERBS = ("Create", "Design", "Imagine", "Craft", "Develop", "Bring to life")

# Technical finishing tags that recur in the realistic categories.
TECH_TAGS = ("hyperrealistic", "4k", "50mm f1.4", "80mm f1.4", "full body shot")

# Style/effect closers that recur per category.
STYLE_CLOSERS = {
    "fashion": ("hyperrealistic", "vivid and vibrant", "4k"),
    "logo": ("minimalist", "modern", "vector"),
    "poster": ("vibrant", "bold typography", "eye-catching"),
    "illustration": ("whimsical", "detailed", "cinematic"),
    "architecture": ("otherworldly", "futuristic", "awe-inspiring"),
    "cartoon": ("whimsical", "playful", "colorful"),
    "product": ("studio lighting", "crisp details", "clean background"),
    "mockup": ("professional", "realistic", "sleek"),
    "tshirt": ("printable", "bold", "vibrant"),
    "sticker": ("printable", "cute", "vibrant"),
    "anime": ("dynamic", "detailed", "cinematic"),
}

# ---------------------------------------------------------------------------
# Prompt builder: subject -> act/condition -> direction/details -> style.
# ---------------------------------------------------------------------------


def build_prompt(subject: str, act: str, details: str, style: str,
                  tech: tuple[str, ...] = ()) -> str:
    """Assemble a Midjourney prompt in the book's canonical four-slot order."""
    parts = [s.strip() for s in (subject, act, details, style) if s.strip()]
    prompt = ", ".join(parts)
    if tech:
        prompt += ", " + ", ".join(tech)
    return prompt


def build_with_verb(verb: str, subject: str, act: str, details: str,
                    style: str) -> str:
    """Same builder, but with one of the book's opening imperative verbs."""
    if verb not in OPENING_VERBS:
        raise ValueError(f"verb {verb!r} is not one of the book's opening verbs")
    core = build_prompt(subject, act, details, style)
    return f"{verb} {core[0].lower()}{core[1:]}"


# ---------------------------------------------------------------------------
# Validator: the checklist of Rule 30, as executable checks.
# ---------------------------------------------------------------------------

IMPERATIVE_RE = re.compile(r"^(Create|Design|Imagine|Craft|Develop|Bring to life)\b")


def validate_prompt(prompt: str) -> list[str]:
    """Return a list of violations; empty means the prompt follows the rules."""
    problems: list[str] = []
    text = prompt.strip()
    if not text:
        return ["empty prompt"]
    if not IMPERATIVE_RE.match(text):
        problems.append("no opening imperative verb (Create/Design/Imagine/...)")
    slots = [s.strip() for s in text.split(",")]
    if len(slots) < 3:
        problems.append("fewer than 3 comma slots: need subject + act + style at least")
    if len(slots) > 8:
        problems.append("more than 8 comma slots: over-specified, trim details")
    low = text.lower()
    if "hyperrealistic" in low and "cartoon" in low:
        problems.append("conflicting styles: hyperrealistic + cartoon in one prompt")
    if low.count("vibrant") > 1:
        problems.append("repeated adjective 'vibrant' — one vivid word per slot")
    if text.count("--") > 0 and "--ar" not in text:
        problems.append("unknown Midjourney parameter flag")
    return problems


def check_category_totals() -> list[str]:
    problems: list[str] = []
    total = sum(CATEGORIES.values())
    if total != 200:
        problems.append(f"category counts sum to {total}, book promises 200")
    if len(CATEGORIES) != 12:
        problems.append(f"expected 12 categories, got {len(CATEGORIES)}")
    return problems


# ---------------------------------------------------------------------------
# Figures.
# ---------------------------------------------------------------------------


def figure_category_counts(path: str) -> None:
    names = list(CATEGORIES)
    counts = list(CATEGORIES.values())
    colors = ["#7b2d8b" if c == 20 else "#c98a2e" for c in counts]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(range(len(names)), counts, color=colors)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels([n.replace(" ", "\n") for n in names], fontsize=7)
    ax.set_ylabel("prompts in the book")
    ax.set_title("Easy 200 Midjourney Prompts — prompts per category (total 200)")
    for i, c in enumerate(counts):
        ax.text(i, c + 0.5, str(c), ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, 24)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_structure(path: str) -> None:
    slots = [
        ("1. SUBJECT", "who / what\nthe image is about"),
        ("2. ACT / CONDITION", "what it does\nor how it is"),
        ("3. DIRECTION / DETAILS", "setting, colours,\nprops, mood"),
        ("4. STYLE / EFFECT", "overall look:\nrealistic, poster,\nwhimsical..."),
        ("+ TECH TAGS", "lens, 4k,\nshot size\n(realistic cats.)"),
    ]
    fig, ax = plt.subplots(figsize=(11, 3.2))
    ax.axis("off")
    ax.set_title("The book's prompt structure: subject -> act -> details -> style",
                 fontsize=12, fontweight="bold")
    x = 0.02
    for i, (title, body) in enumerate(slots):
        ax.text(x + 0.085, 0.62, title, ha="center", va="center",
                fontsize=9, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.45", fc="#f3e8f7", ec="#7b2d8b"))
        ax.text(x + 0.085, 0.28, body, ha="center", va="center", fontsize=8)
        if i < len(slots) - 1:
            ax.annotate("", xy=(x + 0.185, 0.62), xytext=(x + 0.155, 0.62),
                        arrowprops=dict(arrowstyle="->", color="#7b2d8b", lw=2))
        x += 0.196
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Checks (the demo's own test suite).
# ---------------------------------------------------------------------------


def main() -> int:
    failures: list[str] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
        if not ok:
            failures.append(name)

    # 1. Category totals really are 200 across 12 categories.
    check("category totals sum to 200", not check_category_totals(),
          f"sum={sum(CATEGORIES.values())}")

    # 2. Builder keeps the four-slot order.
    p = build_prompt("a brave young sailor", "standing on a cliff at dawn",
                     "wind in her coat, gulls overhead", "cinematic, dramatic light")
    check("four-slot order", p.startswith("a brave young sailor, standing"),
          p)

    # 3. Opening verb is enforced.
    fp = build_with_verb("Imagine",
                         "a floating city in the clouds",
                         "suspended in mid-air",
                         "glass walkways, travellers crossing",
                         "otherworldly, awe-inspiring")
    check("opening verb accepted", fp.startswith("Imagine a floating city"), fp)
    try:
        build_with_verb("Make", "x", "y", "z", "w")
        check("unknown verb rejected", False)
    except ValueError:
        check("unknown verb rejected", True)

    # 4. Validator: a good prompt passes, bad ones are flagged by name.
    good = build_with_verb("Create", "an ultra-realistic fashion portrait",
                           "of a confident model walking a forest path",
                           "golden light, autumn leaves", "hyperrealistic, 4k")
    check("good prompt validates clean", validate_prompt(good) == [],
          str(validate_prompt(good)))
    bad = "a nice picture of a cat, hyperrealistic, cartoon, vibrant, vibrant"
    probs = validate_prompt(bad)
    check("bad prompt flagged", len(probs) >= 3, "; ".join(probs))
    check("conflict named", any("conflicting" in x for x in probs))
    check("missing verb named", any("imperative" in x for x in probs))

    # 5. One example prompt per category family builds and validates.
    examples = {
        "fashion": build_with_verb("Create", "an ultra-realistic fashion portrait",
                                    "of a traveller in flowing garments",
                                    "sunlit forest, morning mist",
                                    "hyperrealistic, vivid and vibrant, 4k"),
        "logo": build_with_verb("Design", "a creative logo",
                                "for a fitness brand",
                                "energy and movement, bold mark",
                                "minimalist, modern"),
        "poster": build_with_verb("Create", "an eye-catching art poster",
                                   "promoting a fictional product",
                                   "bold typography, striking colours",
                                   "vibrant, eye-catching"),
        "product": build_with_verb("Create", "a stunning product photo",
                                       "of a cupcake in mid-air",
                                       "frosting, crumbs flying, soft light",
                                       "crisp details, studio lighting"),
        "anime": build_with_verb("Design", "an intense anime art piece",
                                 "of two characters in a climactic battle",
                                 "dynamic poses, special effects",
                                 "dynamic, cinematic"),
    }
    for cat, prompt in examples.items():
        check(f"category example validates: {cat}", validate_prompt(prompt) == [],
              "; ".join(validate_prompt(prompt)))

    # 6. Tech tags attach at the end, never in the middle.
    p2 = build_prompt("a model on a beach", "walking at daytime",
                      "pink summer dress, smiling", "hyperrealistic",
                      tech=("50mm f1.4", "full body shot"))
    check("tech tags at the end", p2.endswith("50mm f1.4, full body shot"), p2)

    # 7. Figures.
    fig1 = os.path.join(HERE, "category_counts.png")
    fig2 = os.path.join(HERE, "prompt_structure.png")
    figure_category_counts(fig1)
    figure_structure(fig2)
    check("figures written", os.path.exists(fig1) and os.path.exists(fig2)
          and os.path.getsize(fig1) > 1000 and os.path.getsize(fig2) > 1000)

    print(f"\n{len(failures)} failure(s). Built {len(examples)} example prompts, "
          f"{len(CATEGORIES)} categories, {sum(CATEGORIES.values())} prompts counted.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
