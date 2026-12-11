#!/usr/bin/env python3
"""Living Pen — Midjourney prompt builder (from the lesson rules).

Builds a Midjourney prompt from the book's five components in the book's
fixed formula — A [image type] of [subject] with [details] in [style]
-- [parameters] — and validates every parameter against the ranges the
book states (--chaos 0-100, --iw 0-3, --q .25/.5/1, --seed 0-4294967295,
--stop 10-100, --weird 0-3000, --repeat 1-40). Also renders the two
lesson figures with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- components
# The book's image-type taxonomy (Rule 4) — the prompt must open with one.
IMAGE_TYPES = [
    "photograph", "illustration", "sketch", "painting", "digital art",
    "vector image", "pixel art", "3d render", "cartoon",
    "comic/graphic art", "infographic", "diagram", "collage", "blueprint",
    "gif", "icon", "logo", "meme", "hdr image", "panorama",
    "pixelated image", "watercolor painting", "oil painting",
    "charcoal drawing", "stencil art", "silhouette", "x-ray image",
    "ultrasound image", "typography art", "graffiti", "mixed media art",
    "chalk art", "3d model", "film/frame", "pixar-style animation",
    "lego art", "woodcut print", "lithograph", "mosaic", "poster art",
    "tattoo art", "augmented reality image", "virtual reality image",
    "hologram", "motion capture image", "polaroid", "still life",
]

# The book's subject taxonomy (Rule 6) — one subject per prompt.
SUBJECTS = [
    "person", "place", "object", "animal", "plant", "landscape",
    "building", "vehicle", "food", "abstract concept", "emotion",
    "celestial body", "weather", "furniture", "clothing", "technology",
    "tool", "machine", "artwork", "historical event", "sports scene",
    "nature", "insect", "body part", "group of people", "cityscape",
    "waterscape", "mountain", "forest", "desert", "room", "toy", "fabric",
    "jewelry", "mythical creature", "symbol", "sign", "pattern", "street",
    "road", "bridge", "monument", "beach", "sky", "underwater scene",
    "fantasy character", "architecture", "transportation", "map", "text",
    "flowers", "tree", "machinery",
]

# The book's detail vocabulary (Rule 8) — grouped by what they control.
DETAILS = {
    "composition": ["composition", "symmetry", "pattern", "focal point",
                    "framing", "scale", "angle", "perspective",
                    "horizon line", "negative space", "balance", "proportion",
                    "repetition", "space", "dimension", "depth"],
    "light_and_colour": ["lighting", "shading", "gradient", "saturation",
                         "hue", "brightness", "contrast", "highlights",
                         "lowlights", "shadows", "reflections", "warmth",
                         "coolness", "tone", "colour", "clarity", "blur",
                         "transparency", "atmosphere"],
    "mood_and_meaning": ["mood", "setting", "background", "theme",
                         "symbolism", "harmony", "motion", "movement",
                         "interaction", "overlay", "texture", "detail",
                         "sharpness", "noise"],
}

# The book's style taxonomy (Rule 10).
STYLES = [
    "cyberpunk", "neon", "vintage", "retro", "minimalist", "abstract",
    "surreal", "photorealistic", "impressionist", "expressionist",
    "futuristic", "steampunk", "gothic", "baroque", "renaissance",
    "art deco", "art nouveau", "cartoonish", "comic book", "fantasy",
    "sci-fi", "noir", "grunge", "pop art", "psychedelic", "modernist",
    "cubist", "flat design", "pixelated", "8-bit", "vaporwave",
    "brutalist", "anime", "realistic", "bohemian", "rustic", "industrial",
    "high-tech", "dystopian", "post-apocalyptic", "whimsical",
    "cinematic", "chibi", "glitch", "kawaii", "street art", "low-poly",
    "hyperrealistic", "graffiti",
]

# ---------------------------------------------------------------- parameters
# flag -> (kind, allowed values / (low, high), what it does) — Rules 14-30.
# kind: "range" (numeric, inclusive), "choice" (one of listed), "flag"
# (present or absent), "text" (free value after the flag).
PARAMETERS = {
    "ar": ("choice", ["1:1", "16:9", "9:16", "3:2", "2:3", "4:3", "5:4",
                      "7:4", "4:5", "21:9"],
          "aspect ratio of the generation"),
    "chaos": ("range", (0, 100), "how varied the results are"),
    "iw": ("range", (0, 3), "image prompt weight relative to text weight"),
    "no": ("text", None, "negative prompting: remove named elements"),
    "q": ("choice", [0.25, 0.5, 1], "rendering quality time spent"),
    "quality": ("choice", [0.25, 0.5, 1], "rendering quality time spent"),
    "repeat": ("range", (1, 40), "jobs created from a single prompt"),
    "seed": ("range", (0, 4294967295), "starting visual-noise field"),
    "stop": ("range", (10, 100), "finish the job partway through"),
    "stylize": ("range", (0, 1000), "strength of Midjourney's default aesthetic"),
    "style": ("choice", ["raw", "4a", "4b", "4c", "cute", "expressive",
                         "original", "scenic", "random", "random-16",
                         "random-64", "random-128"],
              "model version / style-tuner variant"),
    "tile": ("flag", None, "seamless repeating tile"),
    "fast": ("flag", None, "run a single job in Fast Mode"),
    "relax": ("flag", None, "run a single job in Relax Mode"),
    "turbo": ("flag", None, "run a single job in Turbo Mode"),
    "video": ("flag", None, "save a progress video of the initial grid"),
    "weird": ("range", (0, 3000), "explore unusual aesthetics"),
}

# Canonical flag order in the assembled prompt (Rule 13): content flags
# first, then the creative dials, then the mode switches.
FLAG_ORDER = ["ar", "chaos", "iw", "no", "q", "repeat", "seed", "stop",
              "stylize", "style", "tile", "weird", "video", "fast",
              "relax", "turbo"]


def validate_param(flag, value):
    """Check one parameter against the book's stated range (Rules 14-30).

    Returns an error string, or '' when the value is legal.
    """
    if flag not in PARAMETERS:
        return f"unknown parameter --{flag}"
    kind, allowed, _ = PARAMETERS[flag]
    if kind == "flag":
        if value is not None:
            return f"--{flag} takes no value"
        return ""
    if kind == "choice":
        if value not in allowed:
            return f"--{flag} {value!r} not in {allowed}"
        return ""
    if kind == "range":
        low, high = allowed
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return f"--{flag} needs a number, got {value!r}"
        if not (low <= value <= high):
            return f"--{flag} {value} outside {low}-{high}"
        return ""
    if kind == "text":  # --no
        if not value or not str(value).strip():
            return "--no needs the element to remove"
        return ""
    return f"unhandled parameter kind {kind!r}"


def format_param(flag, value):
    """Render one validated parameter as Midjourney text."""
    if PARAMETERS[flag][0] == "flag":
        return f"--{flag}"
    if flag == "no":
        return f"--no {value}"
    return f"--{flag} {value}"


def build_prompt(image_type, subject, details, style, params=None,
                 negative=None):
    """Assemble the book's formula (Rule 1):

    A [image type] of [subject] with [details] in [style] -- [parameters]
    """
    if image_type not in IMAGE_TYPES:
        raise ValueError(f"unknown image type: {image_type!r}")
    if not subject or not subject.strip():
        raise ValueError("subject is empty")
    if style not in STYLES and not style.startswith("in the style of "):
        raise ValueError(f"unknown style: {style!r}")
    if not details or not details.strip():
        raise ValueError("details are empty")
    article = "An" if image_type[0].lower() in "aeiou" else "A"
    words = (f"{article} {image_type} of {subject} with {details} "
             f"in {style} style")
    params = params or {}
    rendered = []
    for flag in FLAG_ORDER:
        if flag in params:
            err = validate_param(flag, params[flag])
            if err:
                raise ValueError(err)
            rendered.append(format_param(flag, params[flag]))
    unknown = sorted(set(params) - set(FLAG_ORDER))
    if unknown:
        raise ValueError(f"unknown parameters: {unknown}")
    if rendered:
        words += " " + " ".join(rendered)
    if negative:
        words += f" --no {negative}"
    return words


def prompt_parts(prompt):
    """Split an assembled prompt back into its five slots (Rule 1 check)."""
    m = re.match(r"^An? (.+?) of (.+) with (.+) in (.+?) style( --.*)?$",
                 prompt)
    if not m:
        return None
    image_type, subject, details, style, tail = m.groups()
    return {"image_type": image_type, "subject": subject,
            "details": details, "style": style,
            "parameters": (tail or "").strip()}


# ------------------------------------------------------------------- figures
def figure_formula(path):
    """Figure 1: the five-slot formula as a pipeline."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    slots = [("1  IMAGE TYPE", "photograph\nillustration\n3D render..."),
             ("2  SUBJECT", "person / place\nanimal / concept..."),
             ("3  DETAILS", "composition\nlight, mood\ntexture..."),
             ("4  STYLE", "cyberpunk\nvintage\ncinematic..."),
             ("5  PARAMETERS", "--ar  --chaos\n--seed  --weird\n--no  --q ...")]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("The Midjourney formula:  A [image type] of [subject] "
                 "with [details] in [style]  --  [parameters]",
                 fontsize=12, pad=12)
    for i, (title, body) in enumerate(slots):
        x = 0.2 + i * 1.96
        color = "#7a3b1e" if i < 4 else "#2e5d4b"
        ax.add_patch(plt.Rectangle((x, 0.7), 1.8, 2.1, facecolor=color,
                                   edgecolor="white"))
        ax.text(x + 0.9, 2.5, title, ha="center", va="center", fontsize=9,
                color="white", weight="bold")
        ax.text(x + 0.9, 1.5, body, ha="center", va="center", fontsize=8,
                color="white")
        if i < len(slots) - 1:
            ax.annotate("", xy=(x + 1.95, 1.75), xytext=(x + 1.8, 1.75),
                        arrowprops=dict(arrowstyle="->", color="#888888",
                                        lw=1.5))
    ax.text(5, 0.25, "Words first, parameters last — parameters come after "
            "'--' and never inside the sentence.",
            ha="center", fontsize=9, style="italic", color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_parameter_ranges(path):
    """Figure 2: numeric parameter ranges on a log scale + example values."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    numeric = [("chaos", 0, 100, 50), ("iw", 0, 3, 1),
               ("q", 0.25, 1, 0.5), ("repeat", 1, 40, 4),
               ("seed", 0, 4294967295, 12345), ("stop", 10, 100, 80),
               ("stylize", 0, 1000, 100), ("weird", 0, 3000, 500)]
    names = [n for n, _, _, _ in numeric]
    lows = np.array([max(lo, 0.01) for _, lo, _, _ in numeric], dtype=float)
    highs = np.array([hi for _, _, hi, _ in numeric], dtype=float)
    examples = np.array([ex for _, _, _, ex in numeric], dtype=float)
    y = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.barh(y, np.log10(highs) - np.log10(lows), left=np.log10(lows),
            height=0.55, color="#7a3b1e", alpha=0.85,
            label="legal range (log scale)")
    ax.scatter(np.log10(np.maximum(examples, 0.01)), y, s=90, color="#2e5d4b",
               zorder=5, label="example value used in the lesson")
    for i, (name, lo, hi, ex) in enumerate(numeric):
        ax.text(np.log10(lows[i]) - 0.15, i, f"{lo:g}–{hi:g}", ha="right",
                va="center", fontsize=8, color="#555555")
    ax.set_yticks(y)
    ax.set_yticklabels([f"--{n}" for n in names])
    ax.set_xlabel("value (log10 scale — seed spans 0 to 4,294,967,295)")
    ax.set_title("Midjourney numeric parameters: legal ranges and one "
                 "example value each")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
EXAMPLES = [
    {  # the book's own worked example, rebuilt from its slots
        "image_type": "polaroid",
        "subject": "the landing on the moon in a hollywood film set",
        "details": "retro props, film-set lighting, detailed texture",
        "style": "retro",
        "params": {"ar": "1:1", "weird": 500},
    },
    {
        "image_type": "photograph",
        "subject": "a young woman with long brown braided hair in a "
                   "burgundy coat",
        "details": "golden hour light, soft shadows, calm mood, "
                   "city street background",
        "style": "cinematic",
        "params": {"ar": "9:16", "chaos": 10, "seed": 12345, "q": 1},
    },
    {
        "image_type": "illustration",
        "subject": "a mythical dragon above a misty mountain lake",
        "details": "dramatic composition, glowing scales, fog, "
                   "high contrast",
        "style": "fantasy",
        "params": {"ar": "16:9", "stylize": 250, "weird": 800,
                   "repeat": 4},
        "negative": "plants",
    },
]


def main():
    print("Midjourney prompt builder — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec["image_type"], spec["subject"],
                              spec["details"], spec["style"],
                              spec.get("params"),
                              spec.get("negative"))
        print(f"\n--- example {i} ---")
        print(prompt)
        parts = prompt_parts(prompt)
        assert parts is not None, f"prompt {i} does not match the formula"
        assert parts["image_type"] == spec["image_type"]
        assert parts["style"] == spec["style"]
        assert parts["subject"] == spec["subject"]
        # every parameter must appear after the words, after '--'
        assert " --" in prompt, f"parameters missing in prompt {i}"
        for flag, value in (spec.get("params") or {}).items():
            assert f"--{flag}" in prompt, f"--{flag} lost in prompt {i}"

    # out-of-range values must be rejected, not silently clipped
    bad_cases = [("chaos", 150), ("chaos", -1), ("iw", 4), ("q", 2),
                 ("seed", 4294967296), ("stop", 5), ("weird", 3001),
                 ("repeat", 41), ("ar", "7:7"), ("style", "banana")]
    for flag, value in bad_cases:
        err = validate_param(flag, value)
        assert err, f"--{flag} {value} was wrongly accepted"
        print(f"rejected as expected: --{flag} {value} -> {err}")
    assert validate_param("chaos", 50) == ""
    assert validate_param("seed", 0) == ""
    assert validate_param("weird", 3000) == ""
    assert validate_param("no", "plants") == ""
    assert validate_param("no", "") != ""
    assert validate_param("tile", None) == ""
    assert validate_param("tile", 1) != ""

    # unknown image type / style / parameter must fail loudly
    for bad in (("hologram-painting", "a cat", "soft light", "retro", {}),
                ("photograph", "a cat", "soft light", "banana", {}),
                ("photograph", "a cat", "soft light", "retro",
                 {"banana": 1})):
        try:
            build_prompt(*bad)
            raise AssertionError(f"accepted bad spec: {bad}")
        except ValueError:
            pass

    # --no removes, never adds: the negative slot is only a removal list
    neg_prompt = build_prompt("photograph", "a garden", "morning light",
                              "realistic", {"ar": "1:1"}, negative="plants")
    assert neg_prompt.endswith("--no plants"), neg_prompt

    fig1 = os.path.join(HERE, "prompt_formula.png")
    fig2 = os.path.join(HERE, "parameter_ranges.png")
    figure_formula(fig1)
    figure_parameter_ranges(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} ({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, 10 bad parameter values "
          "rejected, formula round-trip verified, 2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
