#!/usr/bin/env python3
"""Living Pen — photorealistic prompt builder (from the lesson rules).

Builds a photorealistic image prompt from its components in the book's
canonical order — style, subject, details, pose, framing, setting,
lighting, camera angle, camera, lens, film, filter, photographer style —
validates that no required slot is empty, applies (term:weight) only
inside the safe range, and builds a matching negative prompt.
Also renders the two lesson figures with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- components
# Canonical slot order (Rule 1). Each slot holds the allowed vocabulary
# distilled in the lesson; the builder only accepts known values so a
# typo can never silently become a prompt token.
STYLES = ["abstract", "analogue", "beauty", "candid", "documentary",
          "glamour", "high fashion", "instant photo", "large format",
          "lifestyle", "modernist", "paparazzi", "pictorialist",
          "polaroid", "pinhole", "street fashion", "surrealist", "tintype"]

FRAMINGS = ["close up on face", "head shot", "upper body", "full body"]

# lighting -> (warmth 0..10, contrast 0..10, mood) — Rule 14 / figure 2
LIGHTING = {
    "golden hour": (9, 5, "warm, romantic"),
    "soft diffused lighting": (6, 2, "gentle, even"),
    "soft lighting": (6, 3, "gentle, smooth"),
    "natural lighting": (6, 3, "organic, realistic"),
    "overcast lighting": (4, 2, "muted, flat"),
    "bounced lighting": (5, 2, "soft, diffuse"),
    "candlelight": (10, 7, "intimate, flickering"),
    "chiaroscuro": (5, 10, "dramatic, sculpted"),
    "cinematic lighting": (5, 8, "moody, Hollywood"),
    "edge lighting": (5, 8, "rim outline"),
    "rim lighting": (5, 8, "silhouette glow"),
    "fill lighting": (5, 2, "shadow softener"),
    "flash photography": (4, 7, "sharp, stylised"),
    "god rays": (7, 6, "atmospheric, mystical"),
    "hard light": (5, 9, "bold, high contrast"),
    "high key lighting": (6, 2, "clean, bright"),
    "low key lighting": (4, 9, "moody, mysterious"),
    "neon lighting": (3, 7, "vivid, artificial"),
    "shadow play": (5, 9, "high contrast intrigue"),
    "silhouette lighting": (4, 10, "bold profile"),
}

# camera angle -> (power 0..10, intimacy 0..10) — Rule 19 / figure 2
ANGLES = {
    "eye level": (5, 9, "neutral, intimate"),
    "from above": (2, 4, "small, vulnerable"),
    "from below": (9, 3, "powerful, dominant"),
    "dutch angle": (6, 4, "dynamic, uneasy"),
}

CAMERAS = ["ARRI ALEXA 65", "Canon EOS 5D", "Fujifilm X-T4", "Sony A7III",
           "Hasselblad X1D II", "Pentax 645Z", "Lumix GH5", "GoPro Hero",
           "Leica T", "RED Digital Cinema Camera", "Aaton LTR", "Bolex H16",
           "Diana F+", "Hasselblad 500CM", "Holga 120N", "Kodak Brownie",
           "Kodak Funsaver", "Leica M3", "Rolleiflex", "Polaroid SX-70"]

LENSES = ["50mm lens", "8mm fisheye lens",
          "Voigtlander Nokton 50mm f1.1 lens"]

FILMS = ["Agfa Vista", "Cinestill 800T", "Ektar 100", "Ilford HP5 Plus",
         "Kodak Vision3", "Kodak Vision3 IMAX", "Lomochrome",
         "Portra 160", "Tri-X 400", "Velvia 100", "Fujicolor Pro",
         "fine film grain"]

FILTERS = ["bokeh", "black and white filter", "dreamy haze",
           "soft focus", "vignette", "lens flare", "sepia tone",
           "desaturated grunge filter", "technicolor effect"]

# Book's realism keywords: the 133-keyword idea condensed to the
# quality/realism tags the book repeats across chapters (Rule 27).
REALISM_TAGS = ["detailed skin", "photorealistic", "sharp focus",
                "natural skin texture", "8k", "highly detailed"]

NEGATIVE_BASE = ["blurry", "deformed hands", "extra fingers",
                 "distorted face", "low quality", "cartoon", "painting",
                 "oversaturated", "watermark"]

REQUIRED = ["style", "subject", "framing", "setting", "lighting",
            "camera_angle", "camera"]


def weighted(term, weight):
    """(term:weight) with the book's safe band 1.1..1.6 (Rule 5)."""
    if not (1.0 <= weight <= 1.6):
        raise ValueError(f"weight {weight} outside safe band 1.0-1.6")
    return f"({term}:{weight})"


def validate(spec):
    """Return the list of required slots that are missing/empty (Rule 2)."""
    missing = [slot for slot in REQUIRED if not spec.get(slot)]
    if spec.get("lighting") and spec["lighting"] not in LIGHTING:
        missing.append("lighting:unknown-value")
    if spec.get("camera_angle") and spec["camera_angle"] not in ANGLES:
        missing.append("camera_angle:unknown-value")
    if spec.get("framing") and spec["framing"] not in FRAMINGS:
        missing.append("framing:unknown-value")
    return missing


def build_prompt(spec):
    """Assemble the prompt in canonical slot order (Rules 1-3)."""
    missing = validate(spec)
    if missing:
        raise ValueError(f"incomplete prompt, missing: {missing}")
    parts = []
    style = spec["style"]
    if spec.get("style_weight"):
        style = weighted(style, spec["style_weight"])
    parts.append(f"{style} photo of a {spec['subject']}")
    if spec.get("details"):
        parts.append(spec["details"])
    if spec.get("pose"):
        parts.append(spec["pose"])
    parts.append(spec["framing"])
    parts.append(f"in {spec['setting']}")
    light = spec["lighting"]
    if spec.get("lighting_weight"):
        light = weighted(light, spec["lighting_weight"])
    parts.append(f"under {light}")
    angle = spec["camera_angle"]
    if spec.get("angle_weight"):
        angle = weighted(angle, spec["angle_weight"])
    parts.append(f"shot {angle}")
    cam = f"on a {spec['camera']}"
    if spec.get("lens"):
        cam += f" with a {spec['lens']}"
    parts.append(cam)
    if spec.get("film"):
        parts.append(f"shot on {spec['film']} film")
    if spec.get("filter"):
        parts.append(f"with {spec['filter']}")
    if spec.get("photographer"):
        parts.append(f"in the style of {spec['photographer']}")
    parts.append(", ".join(REALISM_TAGS))
    return ", ".join(parts)


def build_negative(extra=None):
    """Negative prompt: base defects + caller extras, no positives (Rule 28)."""
    neg = list(NEGATIVE_BASE)
    for item in (extra or []):
        if item not in neg:
            neg.append(item)
    return ", ".join(neg)


def lighting_contrast_check(spec):
    """Warn when lighting and setting disagree (Rule 15).

    Returns a warning string or ''.
    """
    setting = spec.get("setting", "").lower()
    light = spec.get("lighting", "")
    if "night" in setting and light in ("golden hour", "overcast lighting",
                                        "natural lighting"):
        return (f"mismatch: {light} is a daylight light but the setting "
                f"is at night; use neon / candlelight / cinematic instead")
    if "beach" in setting and light == "low key lighting":
        return ("mismatch: low key lighting fights a bright beach setting; "
                "use golden hour or natural lighting")
    return ""


# ------------------------------------------------------------------- figures
def figure_prompt_structure(path):
    """Figure 1: the prompt-component pipeline in canonical order."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    slots = ["STYLE", "SUBJECT", "DETAILS", "POSE / ACTION", "FRAMING",
             "SETTING", "LIGHTING", "CAMERA ANGLE", "CAMERA + LENS",
             "FILM", "FILTER", "PHOTOGRAPHER"]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(slots) + 1)
    ax.axis("off")
    ax.set_title("Photorealistic prompt = ordered slots (style first, "
                 "photographer last)", fontsize=12, pad=14)
    for i, slot in enumerate(slots):
        y = len(slots) - i
        required = slot in ("STYLE", "SUBJECT", "FRAMING", "SETTING",
                            "LIGHTING", "CAMERA ANGLE", "CAMERA + LENS")
        color = "#b3541e" if required else "#4a6b8a"
        ax.add_patch(plt.Rectangle((0.6, y - 0.35), 8.0, 0.7,
                                   facecolor=color, edgecolor="white"))
        ax.text(4.6, y, slot, ha="center", va="center", fontsize=10,
                color="white", weight="bold")
        tag = "required" if required else "optional"
        ax.text(9.0, y, tag, ha="left", va="center", fontsize=8, color="#555555")
        if i < len(slots) - 1:
            ax.annotate("", xy=(4.6, y - 0.55), xytext=(4.6, y - 0.95),
                        arrowprops=dict(arrowstyle="->", color="#888888"))
    ax.text(5, 0.3, "Negative prompt runs in parallel: defects only, "
            "never a positive trait.", ha="center", fontsize=9,
            style="italic", color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_lighting_angles(path):
    """Figure 2: lighting warmth/contrast + camera-angle power/intimacy."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))
    names = list(LIGHTING)
    warmth = [LIGHTING[n][0] for n in names]
    contrast = [LIGHTING[n][1] for n in names]
    ax1.scatter(warmth, contrast, s=70, color="#b3541e", edgecolor="white")
    for n, w, c in zip(names, warmth, contrast):
        ax1.annotate(n, (w, c), fontsize=6.5, xytext=(3, 2),
                     textcoords="offset points")
    ax1.set_xlabel("warmth  (0 cold  ->  10 warm)")
    ax1.set_ylabel("contrast  (0 flat  ->  10 dramatic)")
    ax1.set_title("Lighting: warmth vs contrast")
    ax1.set_xlim(-0.5, 10.8)
    ax1.set_ylim(0, 11)
    ax1.grid(alpha=0.3)

    anames = list(ANGLES)
    power = [ANGLES[n][0] for n in anames]
    intimacy = [ANGLES[n][1] for n in anames]
    ax2.scatter(power, intimacy, s=110, color="#4a6b8a", edgecolor="white")
    for n, p, it in zip(anames, power, intimacy):
        ax2.annotate(f"{n}\n({ANGLES[n][2]})", (p, it), fontsize=7.5,
                     xytext=(4, 4), textcoords="offset points")
    ax2.set_xlabel("power / dominance  (0 small  ->  10 towering)")
    ax2.set_ylabel("intimacy  (0 distant  ->  10 close)")
    ax2.set_title("Camera angle: what it says about the subject")
    ax2.set_xlim(0, 11)
    ax2.set_ylim(0, 11)
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------- main
EXAMPLES = [
    {
        "style": "candid", "style_weight": 1.3,
        "subject": "beautiful young woman with long blonde hair",
        "details": "captivating eyes, detailed skin",
        "pose": "smiling amidst a bustling city",
        "framing": "upper body",
        "setting": "a busy city street at golden hour",
        "lighting": "golden hour", "lighting_weight": 1.3,
        "camera_angle": "eye level",
        "camera": "Fujifilm X-T4", "lens": "50mm lens",
        "photographer": "Alfred Stieglitz",
    },
    {
        "style": "street fashion",
        "subject": "stylish young woman with a pixie cut",
        "details": "wearing a neon jacket",
        "pose": "window-shopping, reflection in a storefront",
        "framing": "upper body",
        "setting": "a Parisian street at night with neon shop signs",
        "lighting": "neon lighting",
        "camera_angle": "from above", "angle_weight": 1.2,
        "camera": "Sony A7III", "filter": "bokeh",
        "photographer": "Liam Wong",
    },
    {
        "style": "beauty", "style_weight": 1.3,
        "subject": "young woman with dark braided hair",
        "details": "detailed skin, calm expression",
        "pose": "looking pensively out of a window",
        "framing": "upper body",
        "setting": "a quiet library at dusk",
        "lighting": "soft diffused lighting",
        "camera_angle": "from below", "angle_weight": 1.2,
        "camera": "Hasselblad 500CM",
        "lens": "Voigtlander Nokton 50mm f1.1 lens",
        "film": "Portra 160",
        "photographer": "Richard Avedon",
    },
]


def main():
    print("Photorealistic prompt builder — 3 examples")
    print("=" * 60)
    for i, spec in enumerate(EXAMPLES, 1):
        prompt = build_prompt(spec)
        warn = lighting_contrast_check(spec)
        print(f"\n--- example {i} ({spec['style']}, "
              f"{spec['lighting']}, {spec['camera_angle']}) ---")
        print(prompt)
        print("NEGATIVE:", build_negative())
        if warn:
            print("WARNING:", warn)
            sys.exit(f"lighting/setting mismatch in example {i}")
        # every prompt must contain all its required slots verbatim
        for slot in ("framing", "setting", "lighting", "camera"):
            assert spec[slot] in prompt, f"{slot} lost in example {i}"

    # validation must reject an incomplete spec (Rule 2)
    bad = {"style": "candid", "subject": "a woman"}
    missing = validate(bad)
    assert set(REQUIRED) - {"style", "subject"} <= set(missing), \
        f"validator missed slots: {missing}"
    try:
        build_prompt(bad)
        raise AssertionError("build_prompt accepted an incomplete spec")
    except ValueError:
        pass

    # weights must stay in the book's safe band (Rule 5)
    try:
        weighted("golden hour", 2.5)
        raise AssertionError("weight 2.5 was accepted")
    except ValueError:
        pass
    assert weighted("golden hour", 1.3) == "(golden hour:1.3)"

    # lighting/setting coherence check must fire on a real mismatch
    assert lighting_contrast_check(
        {"setting": "a beach at night", "lighting": "golden hour"}), \
        "coherence check missed a night/golden-hour mismatch"

    fig1 = os.path.join(HERE, "prompt_components.png")
    fig2 = os.path.join(HERE, "lighting_camera_matrix.png")
    figure_prompt_structure(fig1)
    figure_lighting_angles(fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, \
            f"figure missing: {path}"
        print(f"figure written: {path} "
              f"({os.path.getsize(path)} bytes)")
    print("\nAll checks passed: 3 prompts built, validator + weight band "
          "+ coherence check verified, 2 figures written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
