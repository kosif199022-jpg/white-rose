#!/usr/bin/env python3
"""Living Pen — image-prompt formula builder (uNIQORNIO lesson).

Implements the book's 10-slot prompt formula:
    style + composition + camera + lighting + subject + details +
    environment + atmosphere + mood + parameters
plus its tricks (:: weights, --no, /blend, narrative prompts) and its
5-step workflow (choose photo -> copy prompt -> paste -> edit -> enjoy).

The vocabularies below are distilled from the book's option tables and
its worked formula example; the example prompts built here are NEW
scenes written for this lesson, not copies of the book's prompts.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- vocabularies
# Slot order is the book's formula (Rule 1). All ten slots are required:
# the book's worked example fills every one of them, and every example
# prompt in the collection ends with parameters.
SLOTS = ["style", "composition", "camera", "lighting", "subject",
         "details", "environment", "atmosphere", "mood", "parameters"]

# Director-as-style signatures (Rule 7) — paraphrased from the book's
# style table: one director = one recognisable visual signature.
DIRECTOR_STYLES = {
    "Wes Anderson": "symmetrical, colorful, whimsical compositions",
    "Quentin Tarantino": "long takes, extreme close-ups, nonlinear story",
    "Christopher Nolan": "dark, atmospheric, visually stunning action",
    "Guillermo del Toro": "gothic, fantastical, striking creature design",
    "Tim Burton": "dark, quirky, gothic visuals with a touch of whimsy",
    "Stanley Kubrick": "symmetrical framing, tracking shots, vivid color",
    "David Fincher": "high-contrast lighting, smooth movement, detail",
    "Ridley Scott": "futuristic, sleek, stunning sci-fi imagery",
    "Martin Scorsese": "fast-paced editing, freeze frames, dynamic camera",
    "Spike Lee": "bold colors, dutch angles, unconventional placement",
}

COMPOSITIONS = ["rule of thirds", "leading lines", "symmetry and patterns",
                "depth of field", "negative space", "color theory",
                "texture", "point of view", "framing",
                "balancing elements"]

# Camera settings the book lists as choosable options (Rule 15).
CAMERA_KEYS = ["aperture", "shutter speed", "ISO", "camera mode",
               "framing", "metering mode", "focus mode", "focus area",
               "white balance", "file format", "drive mode",
               "long exposure", "noise reduction", "color space",
               "image stabilization", "HDR"]

# Lighting options (Rule 19): one named source per prompt.
LIGHTINGS = {
    "natural light": "soft, organic (golden hour / blue hour)",
    "golden hour": "warm, low, romantic",
    "blue hour": "cool, deep, quiet",
    "artificial light": "controlled, specific mood",
    "color gels": "tinted color temperature",
    "shadow play": "depth and visual interest",
    "high key lighting": "bright, overexposed, clean",
    "low key lighting": "dark, underexposed, dramatic",
    "Rembrandt lighting": "triangle highlight on the cheek",
    "butterfly lighting": "butterfly shadow under the nose",
}

# Mood vocabulary (Rule 25) with a teaching map for figure 2:
# (calm 0..10, brightness 0..10). The coordinates are our own
# teaching approximation of the book's words, not the book's data.
MOODS = {
    "serene": (9, 7, "peaceful and calm"),
    "moody": (5, 3, "intense and powerful"),
    "dreamy": (8, 8, "dreamy and passionate"),
    "mysterious": (4, 2, "enigmatic and puzzling"),
    "intense": (2, 4, "intense and powerful"),
    "dramatic": (3, 5, "dramatic and powerful"),
    "joyful": (6, 9, "happy and cheerful"),
    "romantic": (7, 6, "dreamy and passionate"),
    "nostalgic": (6, 4, "sentimental and reflective"),
    "whimsical": (7, 8, "playful and fanciful"),
    "eerie": (2, 1, "eerie and unsettling"),
    "majestic": (5, 8, "grand and awe-inspiring"),
}

# Parameter flags the book documents (Rule 29). Ranges as the book
# describes them; --ar must be an explicit ratio.
PARAM_RANGES = {
    "--ar": r"^\d+:\d+$",          # aspect ratio, e.g. 16:9, 3:2, 9:16
    "--c": (0, 100),              # chaos
    "--q": (0.25, 2),             # quality (book shows --q2, --quality 2)
    "--seed": None,               # any integer
    "--stop": (10, 100),          # completion percentage
    "--s": (0, 1000),             # stylize
    "--v": (1, 6),                # model version (book shows --v5)
}


def weighted(term, weight):
    """:: weight (Rule 32): the book shows ::2 and ::10; :: alone is a
    hard break. Weight must be an integer 1..10."""
    if not isinstance(weight, int) or not (1 <= weight <= 10):
        raise ValueError(f":: weight {weight} outside 1..10")
    return f"{term}::{weight}"


def validate_params(params):
    """Check the parameters slot against the book's flags (Rule 29).

    Returns a list of error strings (empty = valid)."""
    errors = []
    if "--ar" not in params:
        errors.append("missing --ar aspect ratio (Rule 29: always explicit)")
    for flag, value in params.items():
        if flag == "--no":
            continue
        if flag not in PARAM_RANGES:
            errors.append(f"unknown parameter flag {flag}")
            continue
        spec = PARAM_RANGES[flag]
        if isinstance(spec, str):  # regex, e.g. --ar
            if not re.match(spec, str(value)):
                errors.append(f"{flag} value {value!r} is not a ratio W:H")
        elif spec is None:  # --seed: any integer
            if not isinstance(value, int):
                errors.append(f"--seed value {value!r} is not an integer")
        else:
            lo, hi = spec
            num = value
            if isinstance(num, str):
                try:
                    num = float(num) if "." in num else int(num)
                except ValueError:
                    errors.append(f"{flag} value {value!r} is not a number")
                    continue
            if not (lo <= num <= hi):
                errors.append(f"{flag} value {value} outside {lo}..{hi}")
    return errors


def validate(spec):
    """Return the list of formula slots that are missing/empty (Rule 2),
    plus any parameter errors."""
    missing = [slot for slot in SLOTS if not spec.get(slot)]
    if spec.get("style") and spec["style"] not in DIRECTOR_STYLES \
            and spec["style"] not in ("photorealistic", "isometric",
                                      "editorial photography"):
        missing.append("style:unknown-value")
    if spec.get("composition") and spec["composition"] not in COMPOSITIONS:
        missing.append("composition:unknown-value")
    if spec.get("lighting") and spec["lighting"] not in LIGHTINGS:
        missing.append("lighting:unknown-value")
    if spec.get("mood") and spec["mood"] not in MOODS:
        missing.append("mood:unknown-value")
    if spec.get("camera"):
        for key in spec["camera"]:
            if key not in CAMERA_KEYS:
                missing.append(f"camera:unknown-key:{key}")
    if spec.get("parameters"):
        missing += validate_params(spec["parameters"])
    return missing


def format_params(params):
    """Render the parameters slot as Midjourney flags (Rule 29)."""
    parts = []
    for flag in ("--ar", "--v", "--q", "--c", "--s", "--seed", "--stop",
                 "--style", "--niji"):
        if flag in params:
            parts.append(f"{flag} {params[flag]}")
    if "--no" in params:
        parts.append("--no " + ", ".join(params["--no"]))
    return " ".join(parts)


def build_prompt(spec):
    """Assemble the prompt in the book's formula order (Rules 1-3)."""
    missing = validate(spec)
    if missing:
        raise ValueError(f"incomplete prompt, problems: {missing}")
    cam = spec["camera"]
    cam_text = ", ".join(f"{k} {v}" for k, v in cam.items())
    parts = [
        f"in the style of {spec['style']}",
        spec["composition"],
        f"shot with {cam_text}",
        spec["lighting"],
        spec["subject"],
        spec["details"],
        spec["environment"],
        spec["atmosphere"],
        f"{spec['mood']} mood",
        format_params(spec["parameters"]),
    ]
    return " + ".join(parts)


def blend_note(n_images):
    """/blend (Rule 33): the book allows 2-5 images merged into one."""
    if not (2 <= n_images <= 5):
        raise ValueError(f"/blend needs 2..5 images, got {n_images}")
    return (f"/blend {n_images} images: the bot reads the concepts and "
            f"aesthetics of each image and merges them into a novel image")


def lighting_setting_check(spec):
    """Warn when lighting and environment disagree (Rule 21).

    Returns a warning string or ''.
    """
    env = spec.get("environment", "").lower()
    light = spec.get("lighting", "")
    if "night" in env and light in ("golden hour", "natural light"):
        return (f"mismatch: {light} is daylight, but the environment "
                f"is at night; use artificial / neon / cinematic light")
    if "bright beach" in env and light == "low key lighting":
        return ("mismatch: low key lighting fights a bright beach; "
                "use golden hour or natural light")
    return ""


# ------------------------------------------------------------------- figures
def figure_formula_pipeline(path):
    """Figure 1: the 10-slot formula in canonical order."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(SLOTS) + 1)
    ax.axis("off")
    ax.set_title("Image prompt = 10 slots in fixed order "
                 "(style first, parameters last)", fontsize=12, pad=14)
    for i, slot in enumerate(SLOTS):
        y = len(SLOTS) - i
        ax.add_patch(plt.Rectangle((0.6, y - 0.35), 8.0, 0.7,
                                   facecolor="#7a4a21", edgecolor="white"))
        ax.text(4.6, y, slot.upper(), ha="center", va="center",
                fontsize=10, color="white", weight="bold")
        ax.text(9.0, y, "required", ha="left", va="center", fontsize=8,
                color="#555555")
        if i < len(SLOTS) - 1:
            ax.annotate("", xy=(4.6, y - 0.55), xytext=(4.6, y - 0.95),
                        arrowprops=dict(arrowstyle="->", color="#888888"))
    ax.text(5, 0.3, "Tricks ride on top: :: weights, --no, /blend, "
            "narrative prompts.", ha="center", fontsize=9,
            style="italic", color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_mood_map(path):
    """Figure 2: the book's 12 mood words on calm x brightness axes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5.2))
    for mood, (calm, bright, gloss) in MOODS.items():
        ax.scatter([calm], [bright], s=110, color="#7a4a21",
                   edgecolor="white", zorder=3)
        ax.annotate(f"{mood}\n({gloss})", (calm, bright), fontsize=7.5,
                    xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel("calm  (0 restless  ->  10 peaceful)")
    ax.set_ylabel("brightness  (0 dark  ->  10 radiant)")
    ax.set_title("Mood words: one clear word sets the feeling (Rule 25)")
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 11)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
# Three NEW scenes (written for this lesson) that fill every slot of
# the formula — they demonstrate the structure, they are not the
# book's example prompts.
EXAMPLES = [
    {
        "style": "Wes Anderson",
        "composition": "symmetry and patterns",
        "camera": {"aperture": "f/2.8", "ISO": "100",
                   "focus mode": "manual"},
        "lighting": "golden hour",
        "subject": "a cantilevered villa on a cliffside",
        "details": "floor-to-ceiling glass, white concrete, warm wood",
        "environment": "a Mediterranean coast at dusk",
        "atmosphere": "sea mist drifting over the terrace",
        "mood": "serene",
        "parameters": {"--ar": "16:9", "--v": 5, "--q": 2},
    },
    {
        "style": "Stanley Kubrick",
        "composition": "rule of thirds",
        "camera": {"aperture": "f/8", "ISO": "100",
                   "white balance": "daylight"},
        "lighting": "natural light",
        "subject": "a hygge breakfast in a warm bed",
        "details": "fur blanket, curved wooden deck, teal lake view",
        "environment": "a glass cabin in the mountains at sunrise",
        "atmosphere": "morning mist over clear water",
        "mood": "nostalgic",
        "parameters": {"--ar": "3:2", "--v": 5, "--s": 250},
    },
    {
        "style": "Ridley Scott",
        "composition": "leading lines",
        "camera": {"aperture": "f/1.8", "ISO": "400",
                   "long exposure": "off"},
        "lighting": "artificial light",
        "subject": "a cyberpunk bedroom with a neon-lit window",
        "details": "ultrawide monitor, glowing control panels, cables",
        "environment": "a tower apartment above a neon city at night",
        "atmosphere": "rain streaks on the glass, electric haze",
        "mood": "mysterious",
        "parameters": {"--ar": "3:2", "--v": 5, "--c": 30,
                       "--no": ["plants", "daylight"]},
    },
]


def main():
    print("Image-prompt formula builder — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec)
        warn = lighting_setting_check(spec)
        print(f"\n--- example {i} ({spec['style']}, {spec['mood']}, "
              f"{spec['parameters'].get('--ar')}) ---")
        print(prompt)
        if warn:
            print("WARNING:", warn)
            sys.exit(f"lighting/environment mismatch in example {i}")
        for slot in SLOTS:
            assert spec[slot], f"{slot} empty in example {i}"
        assert spec["parameters"]["--ar"] in prompt

    # validator must reject an incomplete spec (Rule 2)
    bad = {"style": "Wes Anderson", "subject": "a villa"}
    missing = validate(bad)
    assert len(missing) >= 8, f"validator missed slots: {missing}"
    try:
        build_prompt(bad)
        raise AssertionError("build_prompt accepted an incomplete spec")
    except ValueError:
        pass

    # parameters must be validated (Rule 29)
    assert validate_params({"--v": "5"}) == [
        "missing --ar aspect ratio (Rule 29: always explicit)"]
    assert validate_params({"--ar": "16:9", "--c": 150}) == [
        "--c value 150 outside 0..100"]
    assert validate_params({"--ar": "16:9", "--seed": "abc"}) == [
        "--seed value 'abc' is not an integer"]
    assert validate_params({"--ar": "16:9", "--v": 5}) == []

    # :: weights stay in 1..10 (Rule 32)
    assert weighted("villa", 2) == "villa::2"
    try:
        weighted("villa", 11)
        raise AssertionError("::11 was accepted")
    except ValueError:
        pass

    # /blend takes 2..5 images (Rule 33)
    assert blend_note(3).startswith("/blend 3 images")
    try:
        blend_note(6)
        raise AssertionError("/blend accepted 6 images")
    except ValueError:
        pass

    # coherence check must fire on a real mismatch (Rule 21)
    assert lighting_setting_check(
        {"environment": "a street at night",
         "lighting": "golden hour"}), \
        "coherence check missed a night/golden-hour mismatch"

    fig1 = os.path.join(HERE, "formula_pipeline.png")
    fig2 = os.path.join(HERE, "mood_map.png")
    figure_formula_pipeline(fig1)
    figure_mood_map(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} ({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, validator + parameter "
          "ranges + :: weights + /blend + coherence verified, "
          "2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
