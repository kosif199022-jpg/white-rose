#!/usr/bin/env python3
"""Living Pen — Midjourney /imagine prompt builder (from the lesson rules).

Builds a Midjourney prompt from the book's three parts — PROMPT + STYLE
+ PARAMETER — validates every parameter against the ranges the book
documents, expands {a, b} permutations while counting the jobs they
create, and renders the two lesson figures with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ vocabulary
# Style vocabulary distilled from the book's aesthetic/style/medium
# guides (Rules 6-7, 25). The builder only accepts known style tokens so
# a typo can never silently become a prompt token.
LIGHTING = [
    "backlighting", "beautiful lighting", "bioluminescence", "blue hour",
    "cinematic lighting", "crepuscular rays", "dappled light", "dawn",
    "dramatic lighting", "dusk", "fluorescent", "golden hour",
    "lens flare", "midnight", "moody lighting", "moonlight", "overcast",
    "rembrandt lighting", "rim lighting", "shimmering light", "sunbeams",
    "sunset", "torchlit", "twilight hour",
]

MEDIUMS = [
    "acrylic painting", "airbrush", "charcoal drawing", "chiaroscuro",
    "gouache",
    "impasto oil painting", "ink illustration", "linocut",
    "oil on canvas", "pencil sketch", "pointillism", "stained glass",
    "stencil", "tapestry", "ukiyo-e", "vector art", "watercolor",
]

STYLES = [
    "anime", "art nouveau", "cinematic", "concept art", "cyberpunk",
    "dark fantasy", "dieselpunk", "dreamy", "ethereal", "fantasy",
    "graphic novel", "hyperrealistic", "impressionism", "monochrome",
    "photorealistic", "pixel art", "solarpunk", "steampunk",
    "ultra detailed", "vibrant",
]

# Photographic trigger words the book tested as actually working (Rule 15).
PHOTO_TRIGGERS = ["80mm lens", "100mm lens", "35mm lens", "50mm lens",
                  "300mm lens", "8mm lens", "f/2.8", "f/8", "f/1.8",
                  "portrait street photo", "award winning photography"]

# Aspect ratios the book allows per version (Rule 34).
AR_BY_VERSION = {
    "4a": {"1:1", "2:3", "3:2"},
    "4b": {"1:1", "2:3", "3:2"},
    "4c": {"1:1", "2:3", "3:2", "1:2", "2:1"},
    "3": {"1:1", "2:3", "3:2", "16:9", "9:16", "1920:1080"},
    "niji": {"1:1", "2:3", "3:2"},
}

# --stylize range per version (Rule 30).
STYLIZE_RANGE = {"4": (0, 1000), "3": (625, 60000), "test": (1250, 5000)}

# --iw range the book documents (Rule 13); only valid with --v 3.
IW_RANGE = (-1.0, 2.0)

NEGATIVE_DEFAULTS = ["black and white", "words", "text", "signature",
                     "watermark"]


def weighted(term, weight):
    """Multi-prompt part 'term::weight' (Rules 8-10).

    Weights are proportions: 1 is neutral, 2 is twice as important,
    -0.5 is the same as --no for that part.
    """
    if not (-1.0 <= weight <= 5.0):
        raise ValueError(f"weight {weight} outside -1..5")
    return f"{term}::{weight:g}"


def build_prompt(spec):
    """Assemble '/imagine PROMPT + STYLE + PARAMETER' (Rule 1).

    spec keys: subject (str), styles (list of (token, weight) or str),
    lighting (str, optional), lens (str, optional), params (dict).
    """
    if not spec.get("subject"):
        raise ValueError("prompt needs a subject (Rule 1)")
    parts = [spec["subject"]]
    for entry in spec.get("styles", []):
        token, weight = entry if isinstance(entry, tuple) else (entry, None)
        if token not in LIGHTING + MEDIUMS + STYLES + PHOTO_TRIGGERS \
                and not token.startswith("by "):
            raise ValueError(f"unknown style token: {token!r}")
        parts.append(weighted(token, weight) if weight is not None else token)
    if spec.get("lighting"):
        if spec["lighting"] not in LIGHTING:
            raise ValueError(f"unknown lighting: {spec['lighting']!r}")
        parts.append(spec["lighting"])
    if spec.get("lens"):
        parts.append(spec["lens"])
    prompt = "/imagine " + ", ".join(parts)
    params = validate_params(spec.get("params", {}))
    if params:
        prompt += " " + params
    return prompt


def validate_params(params):
    """Validate the PARAMETER part and render it (Rules 13, 30-34).

    Returns the rendered parameter string ('' when empty).
    Raises ValueError on any out-of-range or version-incompatible value.
    """
    out = []
    version = str(params.get("v", "4c")) if params.get("v") else "4c"
    if "ar" in params:
        allowed = AR_BY_VERSION.get(version, AR_BY_VERSION["4c"])
        if params["ar"] not in allowed:
            raise ValueError(
                f"--ar {params['ar']} not allowed in version {version} "
                f"(allowed: {sorted(allowed)})")
        out.append(f"--ar {params['ar']}")
    if "s" in params:
        lo, hi = STYLIZE_RANGE.get(
            "test" if version == "test" else ("3" if version == "3" else "4"))
        if not (lo <= params["s"] <= hi):
            raise ValueError(
                f"--stylize {params['s']} outside {lo}..{hi} for v{version}")
        out.append(f"--s {params['s']}")
    if "q" in params:
        if params["q"] not in (0.25, 0.5, 1, 2):
            raise ValueError(f"--q {params['q']} must be 0.25, 0.5, 1 or 2")
        out.append(f"--q {params['q']}")
    if "iw" in params:
        if version != "3":
            raise ValueError("--iw only works with --v 3 (Rule 13)")
        if not (IW_RANGE[0] <= params["iw"] <= IW_RANGE[1]):
            raise ValueError(f"--iw {params['iw']} outside -1..2")
        out.append(f"--iw {params['iw']}")
    if "seed" in params:
        if not isinstance(params["seed"], int) or params["seed"] < 0:
            raise ValueError("--seed must be a non-negative integer")
        out.append(f"--seed {params['seed']}")
    if "chaos" in params:
        if not (0 <= params["chaos"] <= 100):
            raise ValueError("--chaos must be 0..100")
        out.append(f"--chaos {params['chaos']}")
    if "repeat" in params:
        if not (1 <= params["repeat"] <= 40):
            raise ValueError("--repeat must be 1..40")
        out.append(f"--repeat {params['repeat']}")
    if "v" in params:
        out.append(f"--v {params['v']}")
    if "niji" in params and params["niji"]:
        out.append("--niji")
    if "no" in params:
        banned = [item.strip() for item in params["no"] if item.strip()]
        if not banned:
            raise ValueError("--no needs at least one item")
        out.append("--no " + ", ".join(banned))
    if "tile" in params and params["tile"]:
        if version != "3":
            raise ValueError("--tile only works with --v 3")
        out.append("--tile")
    return " ".join(out)


def expand_permutations(prompt):
    """Expand {a, b, c} groups into every job (Rule 35).

    Returns the list of expanded prompts. The book warns the job count
    multiplies, so the count is part of the result.
    """
    groups = re.findall(r"\{([^{}]+)\}", prompt)
    if not groups:
        return [prompt]
    options = [[item.strip() for item in g.split(",")] for g in groups]
    total = 1
    for opts in options:
        total *= len(opts)
    expanded = []
    for combo in itertools.product(*options):
        text = prompt
        for group, choice in zip(groups, combo):
            text = text.replace("{" + group + "}", choice, 1)
        expanded.append(text)
    assert len(expanded) == total
    return expanded


def build_negative(extra=None):
    """--no list: defects only, never a positive trait (Rules 4, 33)."""
    neg = list(NEGATIVE_DEFAULTS)
    for item in (extra or []):
        if item not in neg:
            neg.append(item)
    return "--no " + ", ".join(neg)


# ------------------------------------------------------------------- figures
def figure_prompt_anatomy(path):
    """Figure 1: /imagine = PROMPT + STYLE + PARAMETER (Rule 1)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blocks = [
        ("/imagine", "#333333", "the command"),
        ("PROMPT\nbrunette woman portrait", "#b3541e",
         "what: subject + details"),
        ("STYLE\n:: chiaroscuro, 85mm lens", "#4a6b8a",
         "how: artist, medium, movement"),
        ("PARAMETER\n--ar 2:3 --v 4 --s 250", "#5a7d4f",
         "technical: ratio, version, stylize"),
    ]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("/imagine  =  PROMPT  +  STYLE  +  PARAMETER",
                 fontsize=13, weight="bold", pad=12)
    x = 0.3
    for i, (label, color, note) in enumerate(blocks):
        w = 2.1 if i == 0 else 2.6
        ax.add_patch(plt.Rectangle((x, 1.1), w, 1.5, facecolor=color,
                                   edgecolor="white"))
        ax.text(x + w / 2, 1.85, label, ha="center", va="center",
                fontsize=9.5, color="white", weight="bold")
        ax.text(x + w / 2, 0.75, note, ha="center", va="center",
                fontsize=8.5, color="#444444", style="italic")
        if i < len(blocks) - 1:
            ax.text(x + w + 0.12, 1.85, "+", ha="center", va="center",
                    fontsize=16, weight="bold", color="#333333")
        x += w + 0.35
    ax.text(5, 0.15, "Leave a part out and the bot fills it with its own "
            "'house style' — an empty slot is a choice, not neutral.",
            ha="center", fontsize=9, color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_ratios_and_stylize(path):
    """Figure 2: aspect ratios as frames + the --stylize scale (Rules 30, 34)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    ratios = [("1:1", 1.0, 1.0), ("2:3", 2.0, 3.0), ("3:2", 3.0, 2.0),
              ("16:9", 16.0, 9.0), ("9:16", 9.0, 16.0)]
    ax1.set_title("Aspect ratios: pick the frame for the use")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6)
    ax1.axis("off")
    x = 0.3
    for name, w, h in ratios:
        scale = 2.6 / max(w, h)
        rw, rh = w * scale, h * scale
        ax1.add_patch(Rectangle((x, (5.2 - rh) / 2 + 0.4), rw, rh,
                                facecolor="#4a6b8a", edgecolor="white"))
        ax1.text(x + rw / 2, 0.6, name, ha="center", fontsize=9,
                 weight="bold")
        use = {"1:1": "square", "2:3": "portrait", "3:2": "landscape",
               "16:9": "video", "9:16": "reel / story"}[name]
        ax1.text(x + rw / 2, 0.2, use, ha="center", fontsize=7.5,
                 color="#555555")
        x += rw + 0.45
    ax1.text(5, 5.6, "v4a/v4b allow only 1:1, 2:3, 3:2 — 16:9 needs v3",
             ha="center", fontsize=8.5, color="#b3541e")

    ax2.set_title("--stylize: more style, less fidelity to the words")
    ax2.set_xlim(0, 1000)
    ax2.set_ylim(0, 10)
    ax2.set_xlabel("--s value (v4: 0–1000)")
    ax2.set_yticks([])
    for spine in ("top", "right", "left"):
        ax2.spines[spine].set_visible(False)
    stops = [(0, "literal:\nwords win"), (250, "balanced"),
             (500, "stylised"), (750, "very stylised"),
             (1000, "style wins:\nwords ignored")]
    for value, label in stops:
        ax2.plot([value, value], [2, 7], color="#b3541e", lw=2)
        ax2.text(value, 8.2, label, ha="center", fontsize=8)
        ax2.text(value, 1.0, str(value), ha="center", fontsize=8,
                 weight="bold")
    ax2.annotate("", xy=(1000, 5), xytext=(0, 5),
                 arrowprops=dict(arrowstyle="->", color="#888888", lw=1.5))
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
EXAMPLES = [
    {
        "subject": "brunette woman portrait",
        "styles": [("chiaroscuro", None), ("by Annie Leibovitz", None)],
        "lighting": "rim lighting",
        "lens": "80mm lens, f/2.8",
        "params": {"ar": "2:3", "v": "4c", "s": 250},
    },
    {
        "subject": "beach during the golden hour",
        "styles": [("photorealistic", None)],
        "lighting": "golden hour",
        "lens": "16mm lens",
        "params": {"ar": "3:2", "v": "4c", "q": 2},
    },
    {
        "subject": "little female hedgehog reading a fairy tale book",
        "styles": [("fantasy", None)],
        "lighting": "dawn",
        "params": {"ar": "2:3", "v": "4c", "seed": 1079435428,
                   "no": ["human"]},
    },
]


def main():
    print("Midjourney /imagine prompt builder — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec)
        print(f"\n--- example {i} ---")
        print(prompt)
        assert prompt.startswith("/imagine "), "prompt lost its command"
        assert "--ar" in prompt, "aspect ratio lost"

    # Weights: proportions, and --no equals a -0.5 weight (Rules 8, 10, 33)
    assert weighted("portrait by Frieke Janssens", 2) == \
        "portrait by Frieke Janssens::2"
    assert weighted("humans", -1) == "humans::-1"
    try:
        weighted("style", 9)
        raise AssertionError("weight 9 was accepted")
    except ValueError:
        pass

    # Version-bound parameters must be rejected (Rules 13, 34)
    try:
        validate_params({"ar": "16:9", "v": "4c"})
        raise AssertionError("--ar 16:9 accepted in v4c")
    except ValueError:
        pass
    try:
        validate_params({"iw": 1, "v": "4c"})
        raise AssertionError("--iw accepted outside v3")
    except ValueError:
        pass
    assert validate_params({"iw": 1, "v": "3"}) == "--iw 1 --v 3"
    try:
        validate_params({"s": 1500, "v": "4c"})
        raise AssertionError("--s 1500 accepted in v4")
    except ValueError:
        pass
    assert validate_params({"q": 2}) == "--q 2"

    # Permutations multiply jobs — count before confirming (Rule 35)
    jobs = expand_permutations(
        "/imagine a {cyberpunk, dieselpunk, vaporwave} {dog, cat}")
    assert len(jobs) == 6, f"expected 6 jobs, got {len(jobs)}"
    print(f"\npermutations: 3 styles x 2 animals = {len(jobs)} jobs")
    for job in jobs:
        print("  job:", job)

    # Negative prompt is defects only (Rule 33)
    neg = build_negative(["extra fingers"])
    assert "extra fingers" in neg and "beautiful" not in neg
    print("\nnegative:", neg)

    fig1 = os.path.join(HERE, "prompt_anatomy.png")
    fig2 = os.path.join(HERE, "ratios_and_stylize.png")
    figure_prompt_anatomy(fig1)
    figure_ratios_and_stylize(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} ({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, parameter validation + "
          "permutation count verified, 2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
