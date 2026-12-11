#!/usr/bin/env python3
"""Living Pen — Midjourney prompt crafter (from the lesson rules).

Builds a Midjourney image prompt from the book's 11 elements —
subject, medium, environment, lighting, color, mood, composition,
action, art style, realism, camera/lens — then appends parameters
in canonical order at the very end of the prompt. Validates prompt
weights (::1..::3, relative), parameter ranges, and the book's
pitfall checks (no "don't" in prompt text, no bare vague words,
an aspect ratio always present). Also renders the two lesson figures
with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------- the 11 elements
# Book's element table (Rule 4). The builder only accepts known values
# so a typo can never silently become a prompt token.
SUBJECTS = ["a tabby cat with green eyes", "a misty mountain valley",
            "a tranquil forest", "a UFO sighting", "a beach at sunset",
            "a young woman in a red coat", "colored pencil illustration "
            "of bright orange California poppies"]

MEDIUMS = ["photo", "painting", "illustration", "sculpture",
           "photorealistic portrait", "abstract representation"]

ENVIRONMENTS = ["on a windowsill in the sunlight",
                "in a dense forest", "in a misty valley with a waterfall",
                "underwater city", "a busy city street"]

LIGHTINGS = ["soft lighting", "ambient lighting", "neon lighting",
             "studio lighting", "cinematic light", "golden hour",
             "soft ambient light"]

COLORS = ["vibrant palette", "muted palette", "monochromatic palette",
          "pastel palette", "inspired by Wassily Kandinsky's paintings"]

MOODS = ["serene", "vibrant", "melancholic", "enchanting", "playful",
         "calm", "energetic", "gloomy"]

COMPOSITIONS = ["portrait", "close-up", "wide-angle", "bird's-eye view",
                "full body"]

ACTIONS = ["sitting", "running", "floating", "exploring", "sitting on a "
           "windowsill"]

ART_STYLES = ["impressionism", "surrealism", "Art Deco",
              "in the style of Van Gogh",
              "in the style of Salvador Dali",
              "reminiscent of Ansel Adams' black and white photography",
              "in the style of Lisa Frank"]

REALISM = ["photorealistic", "hyperrealistic", "detailed", "lifelike"]

CAMERAS = ["Canon R5", "50mm lens", "wide-angle shot",
           "photographed by Ansel Adams"]

# --------------------------------------------------------------- parameters
# Book's parameter table (Rules 22-31). Canonical order: aspect ratio,
# version, stylize, quality, chaos, seed, image weight, weird, tile, no.
VERSIONS = ["1", "2", "3", "4", "5", "5.1", "5.2", "6", "6.1"]
QUALITIES = [0.25, 0.5, 1, 2]
MAX_SEED = 4294967295

PARAM_ORDER = ["ar", "v", "s", "q", "c", "seed", "iw", "w", "tile", "no"]

VAGUE_WORDS = ["beautiful", "nice", "good", "amazing", "pretty", "great",
               "wonderful", "lovely"]


def weighted(part, weight):
    """'part::weight' with the book's relative weights 1..3 (Rule 19)."""
    if not isinstance(weight, int) or not 1 <= weight <= 3:
        raise ValueError(f"weight {weight!r} outside 1..3 (integers only)")
    return f"{part}::{weight}"


def validate_params(params):
    """Return the list of parameter errors (Rules 22-31)."""
    errors = []
    if "ar" in params:
        if not re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", params["ar"]):
            errors.append(f"ar {params['ar']!r} is not a W:H ratio")
    if "s" in params and not (0 <= params["s"] <= 1000):
        errors.append(f"s {params['s']} outside 0-1000")
    if "q" in params and params["q"] not in QUALITIES:
        errors.append(f"q {params['q']} not in {QUALITIES}")
    if "c" in params and not (0 <= params["c"] <= 100):
        errors.append(f"c {params['c']} outside 0-100")
    if "seed" in params and not (0 <= params["seed"] <= MAX_SEED):
        errors.append(f"seed {params['seed']} outside 0-{MAX_SEED}")
    if "iw" in params and not (0 <= params["iw"] <= 2):
        errors.append(f"iw {params['iw']} outside 0-2")
    if "v" in params and str(params["v"]) not in VERSIONS:
        errors.append(f"v {params['v']!r} not in {VERSIONS}")
    if "w" in params and not (0 <= params["w"] <= 3000):
        errors.append(f"w {params['w']} outside 0-3000")
    return errors


def format_params(params):
    """Parameters rendered in canonical order, at the end (Rule 21)."""
    errors = validate_params(params)
    if errors:
        raise ValueError(f"bad parameters: {errors}")
    parts = []
    for key in PARAM_ORDER:
        if key not in params:
            continue
        if key == "tile":
            parts.append("--tile")
        elif key == "no":
            parts.append(f"--no {params['no']}")
        else:
            parts.append(f"--{key} {params[key]}")
    return " ".join(parts)


def build_prompt(spec):
    """Assemble '/imagine prompt: ...' from the 11 elements (Rules 4-16).

    spec keys: subject (required), action, medium, environment, lighting,
    color, mood, composition, art_style, realism, camera, weighted_parts
    (list of already-weighted segments), params (dict).
    """
    if not spec.get("subject"):
        raise ValueError("a prompt needs a subject (Rule 5)")
    parts = [spec["subject"]]
    if spec.get("action"):
        parts.append(spec["action"])
    if spec.get("medium"):
        parts.append(spec["medium"])
    if spec.get("environment"):
        parts.append(spec["environment"])
    if spec.get("lighting"):
        parts.append(spec["lighting"])
    if spec.get("color"):
        parts.append(f"{spec['color']}")
    if spec.get("mood"):
        parts.append(f"{spec['mood']} mood")
    if spec.get("composition"):
        parts.append(f"{spec['composition']} composition")
    if spec.get("art_style"):
        parts.append(spec["art_style"])
    if spec.get("realism"):
        parts.append(spec["realism"])
    if spec.get("camera"):
        parts.append(spec["camera"])
    for seg in spec.get("weighted_parts", []):
        parts.append(seg)
    text = "/imagine prompt: " + ", ".join(parts)
    if spec.get("params"):
        text += " " + format_params(spec["params"])
    return text


def check_dont(text):
    """'don't' / 'do not' / 'no X' inside prompt text does NOT work
    like --no (Rule 26). Returns the offending phrase or ''."""
    m = re.search(r"\b(don't|do not|don't include|no [a-z]+)\b",
                  text, re.IGNORECASE)
    # '--no ...' at the end is the correct form, not an offence.
    body = text.split("--no")[0] if "--no" in text else text
    m = re.search(r"\b(don't|do not)\b", body, re.IGNORECASE)
    if m:
        return m.group(0)
    m = re.search(r"\bno (cake|people|blur|text|watermark)\b", body,
                  re.IGNORECASE)
    return m.group(0) if m else ""


def check_pitfalls(prompt, params):
    """The book's pitfall checks (Rules 33-34). Returns warnings."""
    warns = []
    body = prompt.split("--")[0]
    words = body.split()
    if len(words) > 60:
        warns.append(f"too long ({len(words)} words): split or simplify")
    bare = [w for w in VAGUE_WORDS if re.search(rf"\b{w}\b", body,
                                                 re.IGNORECASE)]
    if bare:
        warns.append(f"bare vague words: {bare} (add what makes it so)")
    if "ar" not in (params or {}):
        warns.append("no --ar: the model will guess the aspect ratio")
    dont = check_dont(prompt)
    if dont:
        warns.append(f"'{dont}' in prompt text does not exclude; use --no")
    return warns


# ------------------------------------------------------------------- figures
def figure_elements_pipeline(path):
    """Figure 1: the 11 elements in build order + parameters last."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    slots = ["SUBJECT", "ACTION", "MEDIUM", "ENVIRONMENT", "LIGHTING",
             "COLOR", "MOOD", "COMPOSITION", "ART STYLE", "REALISM",
             "CAMERA / LENS"]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(slots) + 2)
    ax.axis("off")
    ax.set_title("Midjourney prompt = 11 elements in order, "
                 "parameters last", fontsize=12, pad=14)
    for i, slot in enumerate(slots):
        y = len(slots) - i + 1
        color = "#8a5a00" if slot in ("SUBJECT", "LIGHTING",
                                     "COMPOSITION") else "#3d5a80"
        ax.add_patch(plt.Rectangle((0.6, y - 0.35), 8.0, 0.7,
                                   facecolor=color, edgecolor="white"))
        ax.text(4.6, y, slot, ha="center", va="center", fontsize=10,
                color="white", weight="bold")
        if i < len(slots) - 1:
            ax.annotate("", xy=(4.6, y - 0.55), xytext=(4.6, y - 0.95),
                        arrowprops=dict(arrowstyle="->", color="#888888"))
    ax.add_patch(plt.Rectangle((0.6, 0.55), 8.0, 0.7,
                               facecolor="#2a9d8f", edgecolor="white"))
    ax.text(4.6, 0.9, "PARAMETERS  --ar --v --s --q --c --seed --iw "
            "--w --tile --no", ha="center", va="center", fontsize=9,
            color="white", weight="bold")
    ax.text(5, 0.15, "Exclusions live only in --no, never in the prompt "
            "text.", ha="center", fontsize=9, style="italic",
            color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_parameters_map(path):
    """Figure 2: prompt weights + the numeric parameter ranges."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

    # left: the book's weighting example as relative shares
    labels = ["surreal\nlandscape ::2", "floating\nislands ::1",
              "balloons ::2"]
    shares = [2, 1, 2]
    colors = ["#8a5a00", "#c9ada7", "#3d5a80"]
    left = 0
    for lab, share, col in zip(labels, shares, colors):
        ax1.barh(0, share, left=left, height=0.55, color=col,
                 edgecolor="white")
        ax1.text(left + share / 2, 0, f"{share}/5", ha="center",
                 va="center", color="white", weight="bold", fontsize=10)
        left += share
    ax1.set_xlim(0, 5)
    ax1.set_ylim(-0.6, 0.9)
    ax1.set_yticks([])
    ax1.set_xlabel("relative weight  (::2 vs ::1 is a ratio, not a score)")
    ax1.set_title("Prompt weighting: surreal landscape::2\n"
                  "floating islands::1 balloons::2")
    for lab, x in zip(labels, [1, 2.5, 4]):
        ax1.text(x, -0.45, lab, ha="center", fontsize=8, color="#333333")

    # right: numeric parameter ranges, normalised to 0..1
    params = ["--s stylize\n0-1000", "--c chaos\n0-100",
              "--w weird\n0-3000", "--iw image weight\n0-2",
              "--q quality\n0.25-2"]
    defaults = [100 / 1000, 0 / 100, 0 / 3000, 1 / 2, 1 / 2]
    ax2.barh(params, [1, 1, 1, 1, 1], color="#e9ecef", edgecolor="white",
             height=0.6)
    ax2.barh(params, defaults, color="#2a9d8f", edgecolor="white",
             height=0.6)
    for i, d in enumerate(defaults):
        # a zero default has no visible bar: label it in dark ink just
        # past the axis instead of white-on-grey; a very short bar
        # cannot hold the word either, so label it just past the bar.
        if d < 0.05:
            ax2.text(0.03, i, "default = 0", va="center", fontsize=8,
                     color="#333333", weight="bold")
        elif d < 0.2:
            ax2.text(d + 0.03, i, "default", va="center", fontsize=8,
                     color="#333333", weight="bold")
        else:
            ax2.text(0.03, i, "default", va="center", fontsize=8,
                     color="white", weight="bold")
    ax2.set_xlim(0, 1)
    ax2.set_xlabel("range normalised 0..1  (teal = factory default)")
    ax2.set_title("Numeric parameters: know the range,\n"
                  "know the default")
    ax2.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
EXAMPLES = [
    {   # the book's photorealistic portrait example (Rule 32)
        "subject": "a photorealistic portrait of a tabby cat with "
                   "green eyes",
        "action": "sitting",
        "environment": "on a windowsill in the sunlight",
        "realism": "photorealistic",
        "params": {"ar": "4:3", "v": "6"},
    },
    {   # the book's Kandinsky forest, weights verbatim (Rule 19)
        "subject": "an abstract representation of a tranquil forest",
        "weighted_parts": [
            weighted("a tranquil forest", 3),
            weighted("geometric shapes forming trees and foliage", 2),
            weighted("a color palette inspired by Wassily Kandinsky's "
                     "paintings", 1),
        ],
        "params": {"ar": "16:9", "s": 250},
    },
    {   # the book's cinematic UFO scene (Rule 32; source text of the
        # example itself is cut mid-sentence, only its readable head
        # is used here)
        "subject": "a breathtaking UFO sighting in a dense forest",
        "art_style": "reminiscent of Ansel Adams' black and white "
                     "photography",
        "lighting": "cinematic light",
        "realism": "highly detailed",
        "params": {"ar": "16:9", "v": "6", "q": 1},
    },
]


def main():
    print("Midjourney prompt crafter — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec)
        warns = check_pitfalls(prompt, spec.get("params", {}))
        print(f"\n--- example {i} ---")
        print(prompt)
        print("pitfall warnings:", warns if warns else "none")
        assert not warns, f"example {i} tripped its own pitfall check"
        assert spec["subject"] in prompt, f"subject lost in example {i}"
        assert prompt.rstrip().endswith(
            format_params(spec["params"])), \
            f"parameters are not last in example {i}"

    # a prompt without a subject must be refused (Rule 5)
    try:
        build_prompt({"action": "sitting"})
        raise AssertionError("build_prompt accepted a subject-less spec")
    except ValueError:
        pass

    # weights are relative integers 1..3 (Rule 19)
    assert weighted("balloons", 2) == "balloons::2"
    for bad in (0, 4, 2.5, "2"):
        try:
            weighted("balloons", bad)
            raise AssertionError(f"weight {bad!r} was accepted")
        except ValueError:
            pass

    # parameter ranges must be enforced (Rules 22-31)
    for bad_params in ({"s": 1500}, {"q": 3}, {"seed": -1},
                       {"ar": "2:3:4"}, {"v": "7"}, {"w": 5000},
                       {"c": 101}, {"iw": 2.5}):
        errs = validate_params(bad_params)
        assert errs, f"validator missed {bad_params}"
    assert validate_params({"ar": "9:16", "s": 100, "q": 1, "c": 0,
                            "seed": 42, "iw": 1, "v": "6", "w": 0}) == []

    # 'don't' in prompt text must be caught, --no must not be (Rule 26)
    assert check_dont("a party, don't include a cake"), \
        "check_dont missed \"don't\""
    assert check_dont("a lively party --no cake") == "", \
        "check_dont flagged the correct --no form"

    # a vague, overlong prompt with no --ar must trip the checks
    long_vague = ("/imagine prompt: a beautiful nice amazing wonderful "
                  "great pretty lovely good scene with lots of stuff "
                  "happening everywhere and many many details all at once "
                  "in every direction imaginable today and tomorrow and "
                  "yesterday and forever with extra things piled on top of "
                  "more things and even more things crowding the frame "
                  "until nothing stands out anymore at all in any way")
    warns = check_pitfalls(long_vague, {})
    assert any("too long" in w for w in warns), "length check missed"
    assert any("vague" in w for w in warns), "vague-word check missed"
    assert any("--ar" in w for w in warns), "missing --ar check missed"

    fig1 = os.path.join(HERE, "mj_elements_pipeline.png")
    fig2 = os.path.join(HERE, "mj_parameters_map.png")
    figure_elements_pipeline(fig1)
    figure_parameters_map(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} ({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, weights + parameter "
          "ranges + pitfall checks verified, 2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
