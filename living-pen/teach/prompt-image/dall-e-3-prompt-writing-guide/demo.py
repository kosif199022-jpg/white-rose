#!/usr/bin/env python3
"""Living Pen — DALL-E 3 Prompt Writing Guide prompt builder (from the lesson rules).

Implements the guide's 12-type ladder as code:

* bare noun:          "a pineapple"
* modifiers:          size / shape / color / material, one word per feature
* relation:           preposition linking subject to a scene
* fusion:             "X that is also Y" — an explicit link is mandatory
* adjective:          one drawn emotion/style/quality word
* verb:               action + direction/context (bare verb refused)
* style:              "in the style of ..." — living-artist style refused
* orientation:        portrait / landscape / vertical / horizontal
* vividness:          vivid / bright / colorful / dull / dark / monochrome
* quality:            high-quality / low-quality / detailed / simple /
                      realistic / cartoonish
* sentence:           a full sentence interpreting meaning and context
* special syntax:     ":image: <prompt> :. num_images=4 num_rows=2
                      num_cols=2 width=512 height=512"

Slots must appear in canonical order (Rule 28); every word is either the
subject or a named slot (Rule 36). Also renders the two lesson figures
with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------- vocabularies
# Distilled from the guide's table (12 types) and its examples.
SIZES = ["tiny", "small", "large", "huge", "giant"]
SHAPES = ["round", "square", "rectangular", "triangular", "oval"]
COLORS = ["red", "blue", "green", "golden", "silver", "black", "white",
          "purple", "orange", "pink"]
MATERIALS = ["metal", "glass", "wood", "stone", "plastic", "fabric",
             "marble", "paper"]
PREPOSITIONS = ["on", "in", "under", "beside", "above", "below", "behind",
                "in front of", "between", "through", "over"]
ADJECTIVES = ["happy", "sad", "calm", "brave", "gentle", "fierce",
              "peaceful", "playful", "majestic", "lonely"]
VERBS = ["flying", "running", "jumping", "swimming", "dancing",
         "climbing", "sleeping", "leaping", "gliding", "drifting"]
# The guide's rule: DALL-E 3 declines the style of a LIVING artist.
# Sample list only (demo data) — the rule itself is the refusal.
LIVING_ARTISTS = ["Yayoi Kusama", "Jeff Koons", "Takashi Murakami",
                  "David Hockney", "Banksy", "Ai Weiwei"]
DECEASED_ARTISTS = ["Frida Kahlo", "Vincent van Gogh", "Claude Monet",
                    "Pablo Picasso", "Leonardo da Vinci"]
MOVEMENTS = ["surrealism", "impressionism", "cubism", "ukiyo-e",
             "art deco", "pop art", "baroque", "minimalism"]
ORIENTATIONS = ["portrait", "landscape", "vertical", "horizontal"]
VIVIDNESS = ["vivid", "bright", "colorful", "dull", "dark", "monochrome"]
QUALITY = ["high-quality", "low-quality", "detailed", "simple",
           "realistic", "cartoonish"]

# Canonical slot order (Rule 28).
SLOT_ORDER = ["subject", "modifiers", "relation", "fusion", "adjective",
              "verb", "style", "orientation", "vividness", "quality"]


def _check(value, vocab, slot):
    """Rule: only known keywords may enter a prompt (no silent typos)."""
    if value not in vocab:
        raise ValueError("unknown %s %r (allowed: %s)"
                         % (slot, value, ", ".join(vocab)))


def _check_style(style):
    """Rule 15: the style of a living artist is refused before sending."""
    for artist in LIVING_ARTISTS:
        if artist.lower() in style.lower():
            raise ValueError(
                "refused: style of a living artist (%s) — use a movement, "
                "a technical description, or a deceased artist instead"
                % artist)
    return style


def build_prompt(subject, modifiers=None, relation=None, fusion=None,
                 adjective=None, verb=None, verb_direction=None,
                 style=None, orientation=None, vividness=None,
                 quality=None):
    """Build a DALL-E 3 prompt from named slots, in canonical order.

    ``modifiers`` is a list of (feature, word) pairs, one word per
    feature (Rule 6): size/shape/color words go right after the article
    ("a large red cube"), material becomes "made of ..." ("a large red
    cube made of metal"). ``relation`` is (preposition, scene) and the
    verb attaches directly to the clause ("a cat on a skateboard",
    "a car flying in the sky"); style / orientation / vividness /
    quality follow after a comma. ``fusion`` is a second subject joined
    with an explicit link (Rule 10). ``verb`` needs a direction
    (Rule 14).
    """
    if not subject or not subject.strip():
        raise ValueError("missing subject — every prompt needs a subject "
                         "(Rule 1)")
    if adjective is not None:
        _check(adjective, ADJECTIVES, "adjective")
    text = subject.strip()
    article, rest = "", text
    for prefix in ("a ", "an "):
        if rest.lower().startswith(prefix):
            article, rest = rest[:len(prefix)], rest[len(prefix):]
            break
    prepend = []
    made_of = None
    for feature, word in (modifiers or []):
        if feature == "size":
            _check(word, SIZES, "size modifier")
        elif feature == "shape":
            _check(word, SHAPES, "shape modifier")
        elif feature == "color":
            _check(word, COLORS, "color modifier")
        elif feature == "material":
            _check(word, MATERIALS, "material modifier")
            made_of = word
            continue
        else:
            raise ValueError("unknown modifier feature %r" % feature)
        prepend.append(word)
    head_words = prepend + ([adjective] if adjective is not None else []) \
        + [rest]
    head = article + " ".join(head_words)
    if fusion is not None:
        # Rule 10: fusion needs an explicit link.
        head = "%s that is also %s" % (head, fusion)
    if made_of is not None:
        head = "%s made of %s" % (head, made_of)
    if relation is not None:
        prep, scene = relation
        _check(prep, PREPOSITIONS, "relation preposition")
        head = "%s %s %s" % (head, prep, scene)
    if verb is not None:
        _check(verb, VERBS, "verb")
        if not verb_direction:
            raise ValueError("verb needs a direction or context "
                             "(Rule 14): 'flying in the sky', not bare "
                             "'flying'")
        head = "%s %s %s" % (head, verb, verb_direction)
    tail = []
    if style is not None:
        _check_style(style)
        tail.append("in the style of %s" % style)
    if orientation is not None:
        _check(orientation, ORIENTATIONS, "orientation")
        tail.append("in %s orientation" % orientation)
    if vividness is not None:
        _check(vividness, VIVIDNESS, "vividness")
        tail.append(vividness)
    if quality is not None:
        _check(quality, QUALITY, "quality")
        tail.append(quality)
    if tail:
        head = "%s, %s" % (head, ", ".join(tail))
    return head


def build_sentence_prompt(sentence):
    """Rule 23: a full sentence — the model interprets meaning/context."""
    if not sentence or not sentence.strip():
        raise ValueError("sentence prompt needs a sentence (Rule 23)")
    text = sentence.strip()
    if len(text.split()) < 5:
        raise ValueError("a sentence prompt needs at least 5 words, "
                         "not a bare phrase (Rule 23)")
    return text


def build_param_syntax(subject, num_images=1, num_rows=1, num_cols=1,
                       width=512, height=512):
    """Rule 26-27: special syntax with positive-integer parameters."""
    for name, value in (("num_images", num_images), ("num_rows", num_rows),
                        ("num_cols", num_cols), ("width", width),
                        ("height", height)):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("%s must be a positive integer, got %r"
                             % (name, value))
    for name, value in (("width", width), ("height", height)):
        if value % 64 != 0:
            raise ValueError("%s must be a multiple of 64, got %d"
                             % (name, value))
    return (":image: %s :. num_images=%d num_rows=%d num_cols=%d "
            "width=%d height=%d"
            % (subject, num_images, num_rows, num_cols, width, height))


def validate_prompt(prompt):
    """Check a prompt against the ladder rules (Rule 36).

    Returns a list of issues (empty = clean). A word with no named slot
    is flagged by the caller supplying the slot map; here we check the
    structural rules that can be read off the text alone.
    """
    issues = []
    low = prompt.lower()
    if "in the style of" in low:
        for artist in LIVING_ARTISTS:
            if artist.lower() in low:
                issues.append("refused: living-artist style (%s)" % artist)
    if "that is also" not in low and low.count(",") >= 2 and " and " in low:
        # Two subjects joined by 'and' with commas is not a fusion.
        issues.append("two subjects without a fusion link — use "
                      "'that is also' (Rule 10)")
    return issues


# ---------------------------------------------------------- figures
def figure_ladder(path):
    """Figure 1: the 12-type ladder, least specific -> most control."""
    types = ["1 bare noun", "2 modifiers", "3 relation", "4 fusion",
             "5 adjective", "6 verb", "7 style", "8 orientation",
             "9 vividness", "10 quality", "11 sentence", "12 syntax"]
    scores = list(range(1, 13))  # control grows rung by rung
    colors = ["#c9c9c9", "#c9c9c9", "#c9c9c9", "#2e6f73", "#2e6f73",
              "#2e6f73", "#2e6f73", "#8e3b46", "#8e3b46", "#8e3b46",
              "#8e3b46", "#c98a2d"]
    fig, ax = plt.subplots(figsize=(11, 5.2))
    bars = ax.barh(types, scores, color=colors, edgecolor="white",
                   height=0.62)
    for bar, n in zip(bars, scores):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(n), ha="left", va="center", fontsize=11,
                fontweight="bold")
    ax.set_xlim(0, 13.5)
    ax.set_xlabel("control over the image (rung number)", fontsize=11)
    ax.set_title("The 12-type prompt ladder — DALL-E 3 Prompt Writing "
                 "Guide", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_slots(path):
    """Figure 2: the canonical slot order — subject + named slots."""
    segments = [("SUBJECT\n(constant)", 1.9, "#8e3b46"),
                ("MODIFIERS", 1.5, "#2e6f73"),
                ("RELATION /\nFUSION / VERB", 1.9, "#2e6f73"),
                ("ADJECTIVE", 1.4, "#2e6f73"),
                ("STYLE", 1.1, "#2e6f73"),
                ("ORIENTATION", 1.6, "#2e6f73"),
                ("VIVIDNESS", 1.5, "#2e6f73"),
                ("QUALITY", 1.3, "#2e6f73")]
    fig, ax = plt.subplots(figsize=(13, 3.4))
    ax.set_xlim(0, 14.6)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    x = 0.15
    for i, (label, w, color) in enumerate(segments):
        box = FancyBboxPatch((x, 1.0), w, 1.5,
                             boxstyle="round,pad=0.06,rounding_size=0.12",
                             facecolor=color, edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(x + w / 2, 1.75, label, ha="center", va="center",
                fontsize=9, fontweight="bold", color="white")
        if i < len(segments) - 1:
            ax.text(x + w + 0.09, 1.75, "+", ha="center", va="center",
                    fontsize=14, fontweight="bold", color="#333333")
        x += w + 0.18
    ax.text(7.3, 3.05, "DALL-E 3 prompt = subject + named slots, in order",
            ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(7.3, 0.55, "every word is either the subject or a named slot — "
            "a word with no slot is a wasted word (Rule 36)",
            ha="center", va="center", fontsize=10, style="italic",
            color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------- checks
def main():
    checks = []

    # 1. Bare noun — the guide's first example (Rule 3).
    assert build_prompt("a pineapple") == "a pineapple"
    checks.append("bare noun prompt built")

    # 2. Modifiers — the guide's second example (Rules 5-6).
    cube = build_prompt("a cube", modifiers=[("size", "large"),
                                             ("color", "red"),
                                             ("material", "metal")])
    assert cube == "a large red cube made of metal", cube
    checks.append("modifiers built in order: size, color, material")

    # 3. Relation — the guide's third example (Rule 7).
    cat = build_prompt("a cat", relation=("on", "a skateboard"))
    assert cat == "a cat on a skateboard", cat
    checks.append("relation prompt built")

    # 4. Fusion needs the explicit link (Rule 10).
    clock = build_prompt("a clock", fusion="a flower")
    assert clock == "a clock that is also a flower", clock
    checks.append("fusion built with 'that is also'")

    # 5. Adjective — the guide's example (Rules 11-12).
    dog = build_prompt("a dog", adjective="happy")
    assert dog == "a happy dog", dog
    checks.append("adjective prompt built")

    # 6. Verb needs a direction (Rule 14).
    car = build_prompt("a car", verb="flying", verb_direction="in the sky")
    assert car == "a car flying in the sky", car
    try:
        build_prompt("a car", verb="flying")
        raise AssertionError("bare verb was accepted")
    except ValueError as exc:
        assert "needs a direction" in str(exc), exc
    checks.append("verb without direction refused")

    # 7. Living-artist style refused; deceased artist allowed (Rule 15).
    try:
        build_prompt("a portrait of a woman",
                     style="Frida Kahlo")
        # Kahlo died in 1954 — allowed by the rule, even though the
        # guide's own example pairs her with the refusal text (Rule 16).
    except ValueError:
        raise AssertionError("deceased artist wrongly refused")
    try:
        build_prompt("a portrait of a woman", style="Yayoi Kusama")
        raise AssertionError("living-artist style was accepted")
    except ValueError as exc:
        assert "living artist" in str(exc), exc
    checks.append("living-artist style refused, deceased allowed")

    # 8. Orientation / vividness / quality — the guide's examples
    #    (Rules 17-22).
    forest = build_prompt("a painting of a forest",
                          orientation="landscape", vividness="vivid",
                          quality="detailed")
    assert forest == ("a painting of a forest, in landscape orientation, "
                      "vivid, detailed"), forest
    photo = build_prompt("a photo of a dog", quality="high-quality")
    assert photo == "a photo of a dog, high-quality", photo
    checks.append("orientation + vividness + quality built in order")

    # 9. Unknown keyword rejected, never silently tokenised.
    try:
        build_prompt("a cube", modifiers=[("color", "chartreuse")])
        raise AssertionError("unknown color was accepted")
    except ValueError as exc:
        assert "unknown color modifier" in str(exc), exc
    checks.append("unknown keyword rejected")

    # 10. Full sentence — the guide's sunset example (Rules 23-24).
    sentence = build_sentence_prompt(
        "A painting of a beautiful sunset over the ocean, with a couple "
        "holding hands on the beach.")
    assert sentence.startswith("A painting of a beautiful sunset"), sentence
    checks.append("sentence prompt built")

    # 11. Special syntax — the guide's parameter example (Rules 26-27).
    syntax = build_param_syntax("a pineapple", num_images=4, num_rows=2,
                                num_cols=2, width=512, height=512)
    assert syntax == (":image: a pineapple :. num_images=4 num_rows=2 "
                      "num_cols=2 width=512 height=512"), syntax
    try:
        build_param_syntax("a pineapple", width=500, height=512)
        raise AssertionError("non-multiple-of-64 width was accepted")
    except ValueError as exc:
        assert "multiple of 64" in str(exc), exc
    try:
        build_param_syntax("a pineapple", num_images=0)
        raise AssertionError("zero num_images was accepted")
    except ValueError as exc:
        assert "positive integer" in str(exc), exc
    checks.append("special syntax built; bad parameters rejected")

    # 12. One-slot change changes one slot only (Rule 29).
    p1 = build_prompt("a cube", modifiers=[("color", "red")])
    p2 = build_prompt("a cube", modifiers=[("color", "blue")])
    assert p1.replace("red", "blue") == p2, (p1, p2)
    checks.append("single-slot swap is isolated")

    # Figures.
    fig1 = os.path.join(HERE, "prompt_ladder.png")
    fig2 = os.path.join(HERE, "prompt_slots.png")
    figure_ladder(fig1)
    figure_slots(fig2)
    for path in (fig1, fig2):
        assert os.path.getsize(path) > 10000, path
    checks.append("figures written: %s, %s"
                  % (os.path.basename(fig1), os.path.basename(fig2)))

    for line in checks:
        print("OK - %s" % line)
    print("ALL CHECKS PASSED (%d)" % len(checks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
