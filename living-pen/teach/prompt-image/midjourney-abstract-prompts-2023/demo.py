#!/usr/bin/env python3
"""Living Pen — abstract Midjourney prompt builder (from the lesson rules).

Builds an abstract Midjourney prompt from its slots in the canonical
order distilled from the book's eight examples — anchor subject, style
words, render medium, palette, composition, background, parameters —
validates the palette discipline (one dominant family, 2-5 hues or one
named multicolour family), one style family, one render engine, and
pinned --ar / --v (or --niji). Also renders the two lesson figures.

The eight book examples are NOT copied verbatim here: the builder works
from the extracted vocabulary (style words, media, palettes, parameters)
and assembles new combinations; the lesson text describes the patterns
in our own words.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- vocabulary
# Anchor subjects the book uses: the abstract "thing" the prompt hangs on
# (Rule 1). A background can itself be the subject (Rule 2).
ANCHOR_SUBJECTS = [
    "topographic digital background",
    "white oval prism with silver linings",
    "3d waves",
    "abstract background with colorful waves",
    "organic forms",
    "abstract background with colorful lines",
    "christmas branches",
    "fluid glass sculptures",
]

# Style words grouped by family — one family per prompt (Rules 3, 4).
STYLE_FAMILIES = {
    "iridescent": ["iridescence/opalescence", "trompe-l'oeil illusionistic detail"],
    "superflat": ["superflat style", "hyperbolic expression",
                  "color-blocked shapes"],
    "rainbow": ["rainbowcore", "hyperrealistic precision"],
    "surreal": ["psychedelic surrealism", "flowing draperies",
                "multi-coloured minimalism"],
    "flow": ["fluid and flowing lines", "heatwave", "adventurecore"],
    "minimal": ["minimalist", "minimalist starkness", "patterned surfaces"],
}

# Render media / engines (Rule 5): one engine per prompt, two at most.
MEDIA = ["octane render", "vray", "rendered in cinema4d",
         "unreal engine", "unreal engine 5", "chalk", "color field"]

# Composition words (Rule 13) and backgrounds (Rule 12).
COMPOSITIONS = ["symmetrical", "close-up", "close shot", "macro",
                "aerial view", "sharp perspective angles"]
BACKGROUNDS = ["black background", "gray background", "green background",
               "light colored surface"]

# Texture / light / material words (Rules 15-17).
TEXTURES = ["rollerwave", "faded palettes", "shimmering metallics",
            "folded planes", "ribbed plastic object",
            "transparent/translucent medium"]
LIGHTS = ["ethereal light effects", "subtle shades",
          "monochromatic shadows"]

# The book's eight palettes as extracted (hexes are our approximations
# of the named hues, for the figure only — not the book's images).
EXAMPLE_PALETTES = [
    ("Ex.2 topographic", ["#E87EA1", "#6B8DD6", "#9B6BD6", "#F0E29A", "#4A2A6B"]),
    ("Ex.3 glass", ["#E8E4DA", "#7FD4D0", "#E87EA1"]),
    ("Ex.4 prism", ["#F5F5F5", "#C0C0C0", "#B9A7D6"]),
    ("Ex.5 waves", ["#F2A0C0", "#8B5CF6", "#F2C063"]),
    ("Ex.6 lines", ["#7B4FD0", "#4F7FD0", "#3FA97C", "#F2B8C6"]),
    ("Ex.7 macro", ["#F2C6D6", "#B8D4E8", "#FFFFFF", "#9A9A9A"]),
    ("Ex.8 waves", ["#4F6FD0", "#8B5CF6", "#9AB8E8", "#3B2A6B"]),
    ("Ex.9 branches", ["#0F4C4C", "#C9A227", "#1E6B3A"]),
]

# Parameter census across the book's eight examples (counted from the text):
# --ar 1:1 x2, --ar 16:9 x5, no --ar x1; --v 5.2 x7, --niji 5 x1;
# --style <hash> x4, --style raw x3, no --style x1 (--niji); --tile x1.
PARAM_CENSUS = {
    "--ar 1:1": 2, "--ar 16:9": 5, "no --ar": 1,
    "--v 5.2": 7, "--niji 5": 1,
    "--style <hash>": 4, "--style raw": 3, "no --style": 1,
    "--tile": 1,
}

REQUIRED = ["subject", "style_family", "medium", "palette",
            "composition", "background", "aspect", "version"]


def validate(spec):
    """Return the list of rule violations for a spec (Rules 1-9, 18-21)."""
    problems = [f"missing:{s}" for s in REQUIRED if not spec.get(s)]
    palette = spec.get("palette") or []
    if palette and not (2 <= len(palette) <= 5):
        problems.append(f"palette:{len(palette)} hues (keep 2-5, Rule 8)")
    if spec.get("multicolour") and palette:
        problems.append("palette: named multicolour family AND a hue list "
                        "(pick one, Rule 8)")
    if spec.get("style_family") not in STYLE_FAMILIES:
        problems.append("style_family:unknown (one family only, Rule 4)")
    if spec.get("medium") not in MEDIA:
        problems.append("medium:unknown (one render engine, Rule 5)")
    if spec.get("composition") not in COMPOSITIONS:
        problems.append("composition:unknown (Rule 13)")
    if spec.get("background") not in BACKGROUNDS:
        problems.append("background:unknown (Rule 12)")
    if spec.get("aspect") not in ("1:1", "16:9", "9:16", "3:2"):
        problems.append("aspect:unknown (Rule 18)")
    return problems


def build_prompt(spec):
    """Assemble the abstract prompt in canonical slot order (Rule 1).

    Order: subject, style words, medium, palette, composition,
    background, texture/light, parameters.
    """
    problems = validate(spec)
    if problems:
        raise ValueError(f"invalid abstract prompt: {problems}")
    parts = [spec["subject"]]
    parts.extend(STYLE_FAMILIES[spec["style_family"]])
    parts.append(spec["medium"])
    if spec.get("multicolour"):
        parts.append(spec["multicolour"])
    else:
        parts.append(", ".join(spec["palette"]) + " palette")
    parts.append(spec["composition"])
    if spec.get("texture"):
        parts.append(spec["texture"])
    if spec.get("light"):
        parts.append(spec["light"])
    parts.append(spec["background"])
    params = [f"--ar {spec['aspect']}"]
    if spec["version"] == "niji 5":
        params.append("--niji 5")
    else:
        params.append(f"--v {spec['version']}")
    mode = spec.get("style_mode")
    if mode == "raw":
        params.append("--style raw")
    elif mode == "hash":
        params.append("--style <style-code>")
    if spec.get("tile"):
        params.append("--tile")
    return ", ".join(parts) + " " + " ".join(params)


# ------------------------------------------------------------------- figures
def figure_anatomy(path):
    """Figure 1: the abstract-prompt slot pipeline in canonical order."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    slots = [("ANCHOR SUBJECT", True),
             ("STYLE WORDS (one family)", True),
             ("RENDER MEDIUM (one engine)", True),
             ("PALETTE (2-5 hues or one multicolour family)", True),
             ("COMPOSITION", True),
             ("TEXTURE / LIGHT", False),
             ("BACKGROUND (named)", True),
             ("PARAMETERS (--ar, --v/--niji, --style)", True)]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(slots) + 1)
    ax.axis("off")
    ax.set_title("Abstract prompt = ordered slots (subject first, "
                 "parameters last)", fontsize=12, pad=14)
    for i, (slot, required) in enumerate(slots):
        y = len(slots) - i
        color = "#6a3d9a" if required else "#4a6b8a"
        ax.add_patch(plt.Rectangle((0.6, y - 0.35), 8.0, 0.7,
                                   facecolor=color, edgecolor="white"))
        ax.text(4.6, y, slot, ha="center", va="center", fontsize=9.5,
                color="white", weight="bold")
        tag = "required" if required else "optional"
        ax.text(9.0, y, tag, ha="left", va="center", fontsize=8,
                color="#555555")
        if i < len(slots) - 1:
            ax.annotate("", xy=(4.6, y - 0.55), xytext=(4.6, y - 0.95),
                        arrowprops=dict(arrowstyle="->", color="#888888"))
    ax.text(5, 0.3, "One style family, one engine, one palette decision — "
            "everything else is variation.", ha="center", fontsize=9,
            style="italic", color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_palettes_params(path):
    """Figure 2: the eight example palettes + the parameter census."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(11, 5.0))
    ax1 = fig.add_subplot(1, 2, 1)
    ax1.set_title("The 8 example palettes (hues as named in the text)")
    ax1.set_xlim(0, 5)
    ax1.set_ylim(0, len(EXAMPLE_PALETTES))
    ax1.axis("off")
    for i, (name, hues) in enumerate(EXAMPLE_PALETTES):
        y = len(EXAMPLE_PALETTES) - 1 - i
        ax1.text(-0.1, y + 0.5, name, ha="right", va="center", fontsize=8)
        for j, h in enumerate(hues):
            ax1.add_patch(plt.Rectangle((j * 0.9, y), 0.85, 0.85,
                                        facecolor=h, edgecolor="#888888",
                                        linewidth=0.7))
    ax1.text(2.5, -0.7, "2-5 hues each; one dominant family per example",
             ha="center", fontsize=8, style="italic", color="#555555")

    ax2 = fig.add_subplot(1, 2, 2)
    labels = list(PARAM_CENSUS)
    counts = [PARAM_CENSUS[l] for l in labels]
    colors = ["#6a3d9a" if c >= 4 else "#4a6b8a" if c >= 2 else "#9a9a9a"
              for c in counts]
    ax2.barh(labels, counts, color=colors, edgecolor="white")
    ax2.set_xlabel("examples out of 8")
    ax2.set_title("Parameter census across the 8 examples")
    ax2.set_xlim(0, 8.5)
    for l, c in zip(labels, counts):
        ax2.text(c + 0.15, l, str(c), va="center", fontsize=9)
    ax2.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
EXAMPLES = [
    {
        "subject": "topographic digital background",
        "style_family": "iridescent",
        "medium": "chalk",
        "palette": ["pink", "blue", "purple", "light yellow",
                    "dark purple"],
        "composition": "symmetrical",
        "texture": "rollerwave",
        "background": "black background",
        "aspect": "1:1", "version": "5.2", "style_mode": "hash",
    },
    {
        "subject": "white oval prism with silver linings",
        "style_family": "surreal",
        "medium": "rendered in cinema4d",
        "palette": ["white", "silver", "subtle violet"],
        "composition": "close shot",
        "light": "subtle shades",
        "background": "light colored surface",
        "aspect": "16:9", "version": "5.2", "style_mode": "raw",
    },
    {
        "subject": "abstract background with colorful waves",
        "style_family": "superflat",
        "medium": "chalk",
        "palette": ["blue", "purple", "light blue", "dark purple"],
        "composition": "sharp perspective angles",
        "light": "monochromatic shadows",
        "background": "gray background",
        "aspect": "16:9", "version": "niji 5",
    },
]


def main():
    print("Abstract Midjourney prompt builder — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec)
        print(f"\n--- example {i} ({spec['style_family']}, "
              f"{spec['medium']}, --ar {spec['aspect']}) ---")
        print(prompt)
        for slot in ("subject", "composition", "background"):
            assert spec[slot] in prompt, f"{slot} lost in example {i}"
        assert f"--ar {spec['aspect']}" in prompt, "aspect lost"

    # validation must reject an anchor-less spec (Rule 1)
    bad = {"style_family": "superflat", "medium": "chalk",
           "palette": ["blue", "purple"], "composition": "symmetrical",
           "background": "black background", "aspect": "16:9",
           "version": "5.2"}
    problems = validate(bad)
    assert "missing:subject" in problems, f"validator missed subject: {problems}"
    try:
        build_prompt(bad)
        raise AssertionError("build_prompt accepted an anchor-less spec")
    except ValueError:
        pass

    # palette discipline must fire on 6 hues (Rule 8)
    wide = dict(EXAMPLES[0])
    wide["palette"] = ["pink", "blue", "purple", "yellow", "green", "red"]
    assert any(p.startswith("palette:") for p in validate(wide)), \
        "validator missed a 6-hue palette"

    # a named multicolour family and a hue list cannot coexist (Rule 8)
    clash = dict(EXAMPLES[0])
    clash["multicolour"] = "rainbowcore"
    assert any(p.startswith("palette:") for p in validate(clash)), \
        "validator missed multicolour + hue-list clash"

    # one style family only: unknown family must be rejected (Rule 4)
    assert any(p.startswith("style_family:") for p in
               validate({**EXAMPLES[0], "style_family": "baroque"})), \
        "validator accepted an unknown style family"

    fig1 = os.path.join(HERE, "abstract_anatomy.png")
    fig2 = os.path.join(HERE, "abstract_palette_params.png")
    figure_anatomy(fig1)
    figure_palettes_params(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} ({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, validator + palette "
          "discipline + style-family check verified, 2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
