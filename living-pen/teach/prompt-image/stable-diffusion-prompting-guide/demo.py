#!/usr/bin/env python3
"""Living Pen — Stable Diffusion prompt builder (from the lesson rules).

Builds a Stable Diffusion image prompt in the book's canonical order —
subject first (person + action + place), then medium, then style, then
additional details (one precise colour, one named lighting, one theme
word) — with a separate negative-prompt field (Rules 11, 25-28). Validates
the seven keyword categories (Rule 1), the weight syntax
(keyword:factor) with factor inside 0.1-2.0 on at most three words
(Rule 32), the strength brackets () / [] (Rule 34), and rejects any
named real person in a face-blend context (Rule 35). Renders the two
lesson figures with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ vocab
# The seven keyword categories (Rule 1). Medium, style, colour and
# lighting are mandatory; art-site is optional.
CATEGORIES = ["subject", "medium", "style", "art_site",
              "resolution", "colour", "lighting"]

# Weight syntax (Rule 32): (keyword:factor), factor inside 0.1-2.0,
# at most three weighted words per prompt.
WEIGHT_RE = re.compile(r"\(([^():]+):([0-9]*\.?[0-9]+)\)")
WEIGHT_MIN, WEIGHT_MAX, WEIGHT_LIMIT = 0.1, 2.0, 3

# Negation words that belong in the negative field only (Rule 25).
NEGATION_WORDS = ["no ", "not ", "without ", "don't ", "never ",
                  "بلا ", "بدون ", "لا "]

# Sample denylist for the face rule (Rule 35): illustrative only — the
# Director rule uses a real registry. Any named real person in a face
# context is rejected outright.
REAL_PERSON_NAMES = ["Tom Cruise", "Taylor Swift", "Brad Pitt",
                     "Leonardo DiCaprio", "Scarlett Johansson"]

# ------------------------------------------------------------------ builder
def build_sd_prompt(subject, medium, style, colour, lighting,
                    theme=None, resolution=None, art_site=None,
                    weights=None, negative=None):
    """Build an SD prompt in canonical order (Rule 11).

    Returns (positive, negative) strings. Raises ValueError on any
    rule violation so the checks below can catch it.
    """
    for name, value in (("subject", subject), ("medium", medium),
                        ("style", style), ("colour", colour),
                        ("lighting", lighting)):
        if not value or not str(value).strip():
            raise ValueError("missing mandatory category: %s" % name)
    parts = [subject, medium, style]
    if art_site:
        parts.append(art_site)
    if resolution:
        parts.append(resolution)
    parts.append(colour)
    parts.append(lighting)
    if theme:
        parts.append(theme)
    weights = weights or {}
    if len(weights) > WEIGHT_LIMIT:
        raise ValueError("too many weighted words: %d (max %d)"
                         % (len(weights), WEIGHT_LIMIT))
    for word, factor in weights.items():
        if not (WEIGHT_MIN <= factor <= WEIGHT_MAX):
            raise ValueError("weight out of range: (%s:%.2f)" % (word, factor))
        parts.append("(%s:%.2f)" % (word, factor))
    positive = ", ".join(parts)
    return positive, (negative or "")


def validate_prompt(positive, negative):
    """Return a list of violations (empty = valid). Rules 1, 11, 25, 32,
    34, 35 — the same checks the Director rule sd_prompt_anatomy runs."""
    problems = []
    low = positive.lower()
    # Rule 11: the prompt must start with the subject, not with a
    # colour, a lighting word or a style word.
    first = positive.split(",")[0].strip().lower()
    if any(first.startswith(w) for w in ("iridescent", "gold", "studio",
                                         "golden", "digital art",
                                         "oil painting", "hyperreal")):
        problems.append("order: prompt starts with a detail, not the subject")
    # Rule 25: no negation words inside the positive prompt.
    for word in NEGATION_WORDS:
        if word in low:
            problems.append("negation inside positive prompt: %r" % word.strip())
    # Rule 32: weights must be (keyword:factor) with factor in range.
    for match in WEIGHT_RE.finditer(positive):
        factor = float(match.group(2))
        if not (WEIGHT_MIN <= factor <= WEIGHT_MAX):
            problems.append("weight out of range: (%s:%s)"
                            % (match.group(1), match.group(2)))
    if len(WEIGHT_RE.findall(positive)) > WEIGHT_LIMIT:
        problems.append("too many weighted words")
    # Rule 34: no nested brackets, no bracket around a whole sentence.
    if "((" in positive or "[[" in positive:
        problems.append("nested brackets")
    if re.search(r"\([^()]{60,}\)", positive):
        problems.append("bracket around a whole sentence")
    # Rule 35: no named real person in a face context.
    if "face" in low or "portrait" in low:
        for name in REAL_PERSON_NAMES:
            if name.lower() in low:
                problems.append("real person in face context: %s" % name)
    # Rule 28: a negative field must exist (may be empty only when the
    # caller explicitly passes None — here we require one).
    if negative is None:
        problems.append("missing negative-prompt field")
    return problems


# ------------------------------------------------------------------ figures
def draw_anatomy(path):
    """Figure 1: the seven categories in canonical order (Rules 1, 11)."""
    fig, ax = plt.subplots(figsize=(13.0, 4.6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.set_title("SD prompt anatomy — seven categories, canonical order",
                 fontsize=13, weight="bold", pad=14)
    boxes = [
        ("1 SUBJECT", "person + action + place\n(mandatory, first)", "#2e6f8e"),
        ("2 MEDIUM", "digital art / oil painting\n(mandatory)", "#3a8a5f"),
        ("3 STYLE", "hyperrealistic / fantasy\n(mandatory)", "#7a6a2f"),
        ("4 ART SITE", "Artstation / DeviantArt\n(optional)", "#8e6f2e"),
        ("5 RESOLUTION", "highly detailed\nsharp focus", "#6a4a8e"),
        ("6 COLOUR", "one precise colour\niridescent gold", "#8e2f5f"),
        ("7 LIGHTING", "studio lighting\n+ theme word", "#2f5f8e"),
    ]
    for i, (title, body, colour) in enumerate(boxes):
        x = 0.25 + i * 1.82
        rect = plt.Rectangle((x, 1.1), 1.62, 2.5, facecolor=colour,
                             edgecolor="white", linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x + 0.81, 3.25, title, ha="center", va="center",
                fontsize=9, weight="bold", color="white")
        ax.text(x + 0.81, 2.2, body, ha="center", va="center",
                fontsize=7.5, color="white")
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + 1.82, 2.35), xytext=(x + 1.62, 2.35),
                        arrowprops=dict(arrowstyle="->", color="#333333",
                                        lw=1.5))
    ax.text(6.5, 0.55, "then a SEPARATE negative field: no deformities, no text, no watermark",
            ha="center", fontsize=10, style="italic", color="#333333")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def draw_weight_ladder(path):
    """Figure 2: the weight ladder — (keyword:factor) and () / [] (Rules
    32, 34)."""
    fig, ax = plt.subplots(figsize=(11.0, 5.5))
    ax.set_xlim(0.0, 2.1)
    ax.set_ylim(0, 10)
    ax.set_xlabel("(keyword:factor) — factor range 0.1 – 2.0", fontsize=11)
    ax.set_title("Weight ladder: () raises slightly, [] lowers slightly",
                 fontsize=13, weight="bold", pad=12)
    ax.axvspan(0.1, 2.0, color="#dfeee2", alpha=0.9)
    ax.axvline(1.0, color="#2e6f8e", lw=2, linestyle="--")
    ax.text(1.0, 9.4, "factor 1.0 = neutral", ha="center", fontsize=10,
            color="#2e6f8e", weight="bold")
    for factor, label, colour in (
            (0.1, "(gold:0.1)\nbarely there", "#8e2f5f"),
            (0.5, "(blue:0.5)\nhalved", "#6a4a8e"),
            (1.5, "(gold:1.5)\nraised", "#3a8a5f"),
            (2.0, "(gold:2.0)\nmaximum", "#2e6f8e")):
        ax.plot([factor], [5.0], marker="o", markersize=16, color=colour)
        ax.text(factor, 6.2, label, ha="center", fontsize=9.5, weight="bold")
    ax.plot([0.05], [2.2], marker="o", markersize=12, color="#b03a2e")
    ax.text(0.05, 3.1, "(word)  = slight raise\n[word]  = slight lower",
            ha="left", fontsize=10)
    ax.plot([2.05], [2.2], marker="x", markersize=14, color="#b03a2e", mew=2)
    ax.text(2.05, 3.1, "(gold:3.0)  = OUT OF RANGE\n((word))  = nested, rejected",
            ha="right", fontsize=10, color="#b03a2e")
    ax.set_yticks([])
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ checks
def main():
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name
              + (" — " + detail if detail else ""))
        if not ok:
            return False
        return True

    # 1-3. Build three prompts in canonical order (Rules 11-12).
    p1, n1 = build_sd_prompt(
        "a beautiful woman, in a mall in Dubai, wearing a blue dress, "
        "against a store backdrop",
        "digital art", "hyperrealistic", "iridescent gold",
        "studio lighting", theme="modern",
        resolution="highly detailed, sharp focus",
        art_site="Artstation",
        weights={"gold": 1.5},
        negative="no deformities, no text, no watermark")
    check("build Dubai portrait in canonical order",
          p1.startswith("a beautiful woman")
          and "digital art" in p1 and "hyperrealistic" in p1,
          p1[:60] + "...")
    check("negative field is separate", n1.startswith("no deformities"))

    p2, n2 = build_sd_prompt(
        "a lighthouse on a rocky coast at dusk",
        "oil painting", "impressionist", "deep teal",
        "golden hour light", theme="romantic",
        resolution="highly detailed",
        weights={"teal": 0.5, "gold": 1.2},
        negative="no deformities, no blurry")
    check("build lighthouse with two weights",
          "(teal:0.50)" in p2 and "(gold:1.20)" in p2)

    p3, n3 = build_sd_prompt(
        "a glass perfume bottle on a marble podium",
        "photography", "minimalist", "soft white",
        "studio lighting", theme="modern",
        resolution="sharp focus",
        negative="no text, no watermark, no deformities")
    check("build product shot", "photography" in p3)

    # 4-6. The three built prompts validate clean.
    for label, pos, neg in (("portrait", p1, n1), ("lighthouse", p2, n2),
                            ("product", p3, n3)):
        check("validate " + label, validate_prompt(pos, neg) == [],
              "; ".join(validate_prompt(pos, neg)) or "clean")

    # 7. Order violation: starting with a colour is flagged (Rule 11).
    bad_order = ("iridescent gold, a beautiful woman, digital art, "
                 "hyperrealistic, studio lighting")
    check("flag prompt starting with a colour",
          any("order" in p for p in validate_prompt(bad_order, "no text")))

    # 8. Negation inside the positive prompt is flagged (Rule 25).
    bad_neg = ("a beautiful woman, digital art, no deformities, "
               "studio lighting")
    check("flag negation inside positive prompt",
          any("negation" in p for p in validate_prompt(bad_neg, "no text")))

    # 9. Out-of-range weight is flagged (Rule 32).
    bad_weight = ("a lighthouse, oil painting, (gold:3.00), studio lighting")
    check("flag weight 3.0 out of range",
          any("out of range" in p for p in validate_prompt(bad_weight, "")))

    # 10. More than three weighted words is rejected at build time.
    try:
        build_sd_prompt("a cat", "digital art", "fantasy", "orange",
                        "studio lighting",
                        weights={"a": 1.0, "b": 1.0, "c": 1.0, "d": 1.0})
        check("reject four weighted words", False)
    except ValueError as exc:
        check("reject four weighted words", True, str(exc))

    # 11. Nested brackets are flagged (Rule 34).
    bad_brackets = "a cat, digital art, ((soft light)), studio lighting"
    check("flag nested brackets",
          any("nested" in p for p in validate_prompt(bad_brackets, "")))

    # 12. A named real person in a face context is rejected (Rule 35).
    bad_face = ("portrait of Tom Cruise, digital art, hyperrealistic, "
                "studio lighting")
    check("reject real person in face context",
          any("real person" in p for p in validate_prompt(bad_face, "")))

    # 13. Missing a mandatory category raises at build time (Rule 1).
    try:
        build_sd_prompt("a cat", "", "fantasy", "orange", "studio lighting")
        check("reject missing medium", False)
    except ValueError as exc:
        check("reject missing medium", True, str(exc))

    # 14-15. Figures.
    fig1 = os.path.join(HERE, "prompt_anatomy.png")
    fig2 = os.path.join(HERE, "weight_ladder.png")
    draw_anatomy(fig1)
    draw_weight_ladder(fig2)
    check("figure prompt_anatomy.png written",
          os.path.exists(fig1) and os.path.getsize(fig1) > 1000,
          "%d bytes" % os.path.getsize(fig1))
    check("figure weight_ladder.png written",
          os.path.exists(fig2) and os.path.getsize(fig2) > 1000,
          "%d bytes" % os.path.getsize(fig2))

    failed = [name for name, ok in checks if not ok]
    print("\nCHECKS: %d passed, %d failed"
          % (len(checks) - len(failed), len(failed)))
    if failed:
        print("FAILURES: " + "; ".join(failed))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
