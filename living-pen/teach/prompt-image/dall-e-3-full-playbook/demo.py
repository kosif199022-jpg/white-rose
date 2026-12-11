#!/usr/bin/env python3
"""Living Pen — DALL-E 3 Full Playbook prompt builder (from the lesson rules).

Implements the playbook's prompt formulas as code:

* photo:      "[subject], [angle], [effect], [time of day], [film], [era]"
              (camera brand is accepted but flagged — the book proves it
              barely influences the output)
* painting:   "[subject] in the style of [movement] by [artist],
              '[artwork]', [era]"
* story:      "[subject], [category], [medium] [category], [drawing style],
              [theme], [era style]"
* action:     "[character] [adverb-verb action] [context]"
* design:     fixed skeleton per kind (sticker / logo / app icon / emoji /
              pattern / word art / white board / clean backdrop / fashion)
* expand:     ChatGPT-style expansion — a short prompt plus the style
              reference's descriptive keywords, medium and composition.

Also renders the two lesson figures with matplotlib.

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
# Distilled from the playbook (Parts 2-7). The builder only accepts known
# values, so a typo can never silently become a prompt token.
ANGLES = ["eye-level", "high angle", "low angle", "wide angle", "macro shot",
          "close-up shot", "medium shot", "long shot", "bird's eye view",
          "worm's eye view", "sideways", "aerial", "selfie", "group selfie",
          "POV", "fisheye lens"]
EFFECTS = ["selective color", "over the shoulder", "frame in a frame",
           "group portrait", "bokeh", "long exposure", "neon lights",
           "steel wool", "moonlit", "star trail", "silhouette", "reflections"]
TIMES_OF_DAY = ["sunrise", "morning", "noon", "afternoon",
                "golden hour", "blue hour", "night", "midnight"]
FILMS = ["Kodak Portra", "Kodak Tri-X", "Kodak Ektar 100", "Kodak T-MAX",
         "Fujifilm Pro 400H", "Lomo X-Pro", "CineStill 800T",
         "LomoChrome Purple"]
ERAS = ["1890s", "1900s", "1920s", "1930s", "1960s", "1970s", "1980s"]
BRANDS = ["Fujifilm X", "Canon EOS R", "Sony A7", "Nikon Z",
          "iPhone", "Samsung", "Huawei", "OPPO"]
MOVEMENTS = ["Renaissance", "Dutch Golden Age", "Neoclassicism",
             "Romanticism", "Realism", "Impressionism", "Post-Impressionism",
             "Song Dynasty", "Ukiyo-e"]
MEDIUMS = ["textile", "sculpture", "printmaking", "digital art", "drawing",
           "painting", "other"]
CATEGORIES = ["manga", "animation", "storyboard", "comic", "cartoon",
              "webtoon", "anime", "illustration"]
THEMES = ["cyberpunk", "steampunk", "noir", "post-apocalyptic", "fantasy",
          "sci-fi", "comedy", "horror", "mystery", "romance", "adventure"]
ACTION_FAMILIES = ["posture", "expression", "movement", "interaction",
                   "gesture"]
DESIGN_KINDS = ["sticker", "logo", "app icon", "emoji", "pattern",
                "word art", "white board", "clean backdrop", "fashion"]

# Style references the book expands with ChatGPT: artwork -> its keywords.
STYLE_KEYWORDS = {
    "The Great Wave off Kanagawa": ["Ukiyo-e style painting",
                                    "woodblock print textures",
                                    "Mt. Fuji in the backdrop",
                                    "movement of the sea"],
    "Napoleon Crossing the Alps": ["dramatic lighting",
                                   "dynamic composition",
                                   "snowy mountain backdrop",
                                   "sense of movement and power"],
    "Mona Lisa": ["Renaissance portrait", "soft sfumato shading",
                   "serene expression", "landscape backdrop"],
    "The Starry Night": ["swirling night sky", "expressive brushstrokes",
                          "vivid blues and yellows", "dreamlike village"],
}


def _check(value, vocab, slot):
    """Rule: only known keywords may enter a prompt (no silent typos)."""
    if value not in vocab:
        raise ValueError("unknown %s %r (allowed: %s)"
                         % (slot, value, ", ".join(vocab)))


# ---------------------------------------------------------- builders
def build_photo_prompt(subject, angle, effect, time_of_day, film, era,
                       brand=None):
    """Playbook Part 2: '[subject], [photo-related style]'.

    Returns (prompt, notes). The five strong variables are mandatory;
    camera brand is optional and always flagged as weak (Rule 10).
    """
    _check(angle, ANGLES, "angle/shot")
    _check(effect, EFFECTS, "style/effect")
    _check(time_of_day, TIMES_OF_DAY, "time of day")
    _check(film, FILMS, "camera film")
    _check(era, ERAS, "time/era")
    notes = []
    tail = ""
    if brand is not None:
        _check(brand, BRANDS, "camera brand")
        tail = ", %s" % brand
        notes.append("camera brand has little influence on the output "
                     "(playbook §2.6) — keep it or drop it, never rely on it")
    prompt = "%s, %s, %s, %s, %s, %s%s" % (subject, angle, effect,
                                            time_of_day, film, era, tail)
    return prompt, notes


def build_painting_prompt(subject, movement, artist, artwork, era):
    """Playbook Part 3: '[subject] + [style/artist/artwork/era]'."""
    _check(movement, MOVEMENTS, "art movement")
    return ("%s in the style of %s by %s, '%s', %s"
            % (subject, movement, artist, artwork, era))


def build_story_prompt(subject, category, medium, drawing_style, theme,
                       era_style):
    """Playbook Part 5: '[subject] + [style]' with the story triple."""
    _check(category, CATEGORIES, "category")
    _check(medium, MEDIUMS, "art medium")
    _check(theme, THEMES, "theme")
    return ("%s, %s, %s %s, %s, %s, %s"
            % (subject, category, medium, category, drawing_style,
               theme, era_style))


def build_action_prompt(character, family, action, context):
    """Playbook Part 7: '[character] + [action with context]'.

    ``action`` must carry its adverb ('leaping playfully'), ``context``
    must say where/after what ('after a mouse').
    """
    _check(family, ACTION_FAMILIES, "action family")
    if len(action.split()) < 2:
        raise ValueError("action needs an adverb: 'leaping playfully', "
                         "not bare 'leaping' (Rule 30)")
    if not context:
        raise ValueError("action needs a context (Rule 28)")
    return "%s %s %s" % (character, action, context)


def build_design_prompt(kind, subject, style=None, text=None):
    """Playbook Part 6: fixed skeleton per design kind."""
    _check(kind, DESIGN_KINDS, "design kind")
    if kind == "sticker":
        if not text:
            raise ValueError("sticker needs short text (Rule 25)")
        return "sticker, %s, '%s'" % (subject, text)
    if kind == "logo":
        return "%s logo, %s" % (style or "minimal", subject)
    if kind == "app icon":
        return "%s app icon, %s" % (style or "flat design", subject)
    if kind == "emoji":
        return "%s emoji pack, %s" % (style or "facial expressions", subject)
    if kind == "pattern":
        return "%s pattern, %s" % (style or "floral", subject)
    if kind == "word art":
        return "%s, '%s', %s" % (subject, text or "sale", style or "neon")
    if kind == "white board":
        return "%s holding a white %s" % (subject, style or "board")
    if kind == "clean backdrop":
        return "%s, %s background" % (subject, style or "white")
    if kind == "fashion":
        return "%s in a dress, %s" % (subject, style or "cotton")
    raise AssertionError("unreachable")


def expand_with_chatgpt(short_prompt, artwork):
    """Playbook Part 8: expand a short prompt with ChatGPT.

    Adds the style reference's descriptive keywords, medium and a
    composition clause — the BEFORE/AFTER move of the book.
    """
    if artwork not in STYLE_KEYWORDS:
        raise ValueError("unknown artwork reference %r" % artwork)
    keywords = STYLE_KEYWORDS[artwork]
    expanded = ("%s. %s, with %s, %s, and %s, in a composition that "
                "captures the style of '%s'."
                % (short_prompt, keywords[0], keywords[1], keywords[2],
                   keywords[3], artwork))
    return expanded


def validate_photo_prompt(prompt):
    """Check a photo prompt against the five strong variables (Rule 12).

    Returns a list of issues (empty = complete). Brand alone never
    counts as a variable.
    """
    issues = []
    low = prompt.lower()
    if not any(a in low for a in [a.lower() for a in ANGLES]):
        issues.append("missing angle/shot")
    if not any(e in low for e in [e.lower() for e in EFFECTS]):
        issues.append("missing style/effect")
    if not any(t in low for t in [t.lower() for t in TIMES_OF_DAY]):
        issues.append("missing time of day")
    if not any(f in low for f in [f.lower() for f in FILMS]):
        issues.append("missing camera film")
    if not any(e in low for e in [e.lower() for e in ERAS]):
        issues.append("missing time/era")
    return issues


# ---------------------------------------------------------- figures
def figure_photo_formula(path):
    """Figure 1: the photo-prompt formula — constant + variables."""
    segments = [("SUBJECT\n(constant)", 2.0, "#8e3b46"),
                ("ANGLE / SHOT", 1.7, "#2e6f73"),
                ("STYLE / EFFECT", 1.7, "#2e6f73"),
                ("TIME OF DAY", 1.7, "#2e6f73"),
                ("CAMERA FILM", 1.7, "#2e6f73"),
                ("TIME / ERA", 1.7, "#2e6f73"),
                ("BRAND\n(weak)", 1.5, "#b9b9b9")]
    fig, ax = plt.subplots(figsize=(12, 3.2))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    x = 0.15
    for i, (label, w, color) in enumerate(segments):
        box = FancyBboxPatch((x, 1.0), w, 1.4,
                             boxstyle="round,pad=0.06,rounding_size=0.12",
                             facecolor=color, edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(x + w / 2, 1.7, label, ha="center", va="center",
                fontsize=9, fontweight="bold",
                color="white" if color != "#b9b9b9" else "#333333")
        if i < len(segments) - 1:
            ax.text(x + w + 0.09, 1.7, "+", ha="center", va="center",
                    fontsize=14, fontweight="bold", color="#333333")
        x += w + 0.18
    ax.text(6.75, 2.85, "DALL-E 3 photo prompt = constant + variables",
            ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(6.75, 0.55, "[subject], [photo-related style]  —  brand barely "
            "influences the output (playbook §2.6)",
            ha="center", va="center", fontsize=10, style="italic",
            color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_variables_per_part(path):
    """Figure 2: keyword variables per part of the playbook."""
    parts = ["Part 2\nPhotography", "Part 3\nArt movements",
             "Part 4\nArt mediums", "Part 5\nStorytelling",
             "Part 6\nDesign & text", "Part 7\nActions"]
    counts = [6, 9, 7, 6, 9, 5]  # variables listed per part in the book
    colors = ["#2e6f73", "#8e3b46", "#c98a2d", "#2e6f73", "#8e3b46", "#c98a2d"]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(parts, counts, color=colors, edgecolor="white", width=0.62)
    for bar, n in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                str(n), ha="center", va="bottom", fontsize=12,
                fontweight="bold")
    ax.set_ylim(0, 10.5)
    ax.set_ylabel("keyword variables listed", fontsize=11)
    ax.set_title("Keyword variables per part — DALL-E 3 Full Playbook",
                 fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------- checks
def main():
    checks = []

    # 1. Photo prompt — the book's canonical formula.
    prompt, notes = build_photo_prompt(
        "a red bicycle", "low angle", "bokeh", "golden hour",
        "Kodak Portra", "1980s")
    assert prompt == ("a red bicycle, low angle, bokeh, golden hour, "
                      "Kodak Portra, 1980s"), prompt
    assert notes == [], notes
    assert validate_photo_prompt(prompt) == []
    checks.append("photo prompt built in canonical order")

    # 2. Brand is accepted but flagged as weak (Rule 10).
    prompt_b, notes_b = build_photo_prompt(
        "a red bicycle", "low angle", "bokeh", "golden hour",
        "Kodak Portra", "1980s", brand="Sony A7")
    assert prompt_b.endswith(", Sony A7"), prompt_b
    assert len(notes_b) == 1 and "little influence" in notes_b[0], notes_b
    checks.append("camera brand accepted but flagged weak")

    # 3. Unknown keyword is rejected, never silently tokenised.
    try:
        build_photo_prompt("a red bicycle", "sideways-up", "bokeh",
                           "golden hour", "Kodak Portra", "1980s")
        raise AssertionError("bad angle was accepted")
    except ValueError as exc:
        assert "unknown angle/shot" in str(exc), exc
    checks.append("unknown angle rejected")

    # 4. Validation catches a missing variable by name.
    issues = validate_photo_prompt(
        "a red bicycle, low angle, bokeh, Kodak Portra, 1980s")
    assert issues == ["missing time of day"], issues
    checks.append("validator names the missing variable")

    # 5. Painting prompt — the movement quadruple (Rule 13).
    painting = build_painting_prompt(
        "a white cat", "Ukiyo-e", "Katsushika Hokusai",
        "The Great Wave off Kanagawa", "1830s")
    assert painting == ("a white cat in the style of Ukiyo-e by "
                        "Katsushika Hokusai, 'The Great Wave off "
                        "Kanagawa', 1830s"), painting
    checks.append("painting quadruple built")

    # 6. Story prompt — category + medium + drawing style + theme + era.
    story = build_story_prompt("a little frog", "manga", "drawing",
                               "chibi drawing", "fantasy", "1990s")
    assert story == ("a little frog, manga, drawing manga, chibi drawing, "
                     "fantasy, 1990s"), story
    checks.append("story triple built")

    # 7. Action prompt — adverb + context are mandatory (Rules 28, 30).
    action = build_action_prompt("a white cat", "movement",
                                 "leaping playfully", "after a mouse")
    assert action == "a white cat leaping playfully after a mouse", action
    try:
        build_action_prompt("a white cat", "movement", "leaping",
                            "after a mouse")
        raise AssertionError("bare verb was accepted")
    except ValueError as exc:
        assert "needs an adverb" in str(exc), exc
    checks.append("action needs adverb + context")

    # 8. Design prompts follow their fixed skeletons (Rule 24).
    assert build_design_prompt("sticker", "a coffee cup",
                               text="excuse me") == \
        "sticker, a coffee cup, 'excuse me'"
    assert build_design_prompt("logo", "a coffee cup",
                               style="hand-drawn") == \
        "hand-drawn logo, a coffee cup"
    assert build_design_prompt("clean backdrop", "a 3-seater sofa",
                               style="white") == \
        "a 3-seater sofa, white background"
    checks.append("design skeletons built")

    # 9. ChatGPT expansion adds the style's keywords (Rule 32).
    expanded = expand_with_chatgpt(
        "painting of a pure white cat with blue eyes dressed in yellow",
        "The Great Wave off Kanagawa")
    assert "woodblock print textures" in expanded, expanded
    assert "Mt. Fuji in the backdrop" in expanded, expanded
    assert len(expanded) > 200, len(expanded)
    checks.append("ChatGPT expansion adds descriptive keywords")

    # 10. One-variable change changes one slot only (Rule 3).
    p1, _ = build_photo_prompt("a red bicycle", "low angle", "bokeh",
                               "golden hour", "Kodak Portra", "1980s")
    p2, _ = build_photo_prompt("a red bicycle", "low angle", "bokeh",
                               "blue hour", "Kodak Portra", "1980s")
    assert p1.replace("golden hour", "blue hour") == p2, (p1, p2)
    checks.append("single-variable swap is isolated")

    # Figures.
    fig1 = os.path.join(HERE, "photo_prompt_formula.png")
    fig2 = os.path.join(HERE, "variables_per_part.png")
    figure_photo_formula(fig1)
    figure_variables_per_part(fig2)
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
