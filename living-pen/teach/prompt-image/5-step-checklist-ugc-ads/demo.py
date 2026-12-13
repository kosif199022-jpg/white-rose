#!/usr/bin/env python3
"""Demo for the lesson: 5-Step Checklist — UGC Ads That Look 100% Real.

Builds UGC ad prompts from the five steps (character ID card, audio spec,
colon-format dialogue, camera direction, layered sections) and validates
them. Generates two figures:
  - ugc_prompt_layers.png   (the seven layered sections in canonical order)
  - word_count_ladder.png   (bad 30-word prompt vs good 150+ word prompt)
Run: teach/.venv-demos/bin/python demo.py
"""
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The five steps, as code
# ---------------------------------------------------------------------------

# Step 1 — Character ID card: all 8 fields, reused verbatim everywhere.
CHARACTER_ID_CARD = {
    "name": "Maya",
    "age": 28,
    "face_shape": "oval face with a defined jawline",
    "eyes": "warm brown almond eyes, wide-set",
    "nose": "straight nose, medium proportions",
    "lips": "full lips, medium mouth width",
    "skin": "warm olive skin tone with golden undertone",
    "hair": "dark wavy hair, shoulder length, middle part",
    "features": "light freckles across the nose, smile lines",
}

SECTIONS_ORDER = [
    "character",
    "setting",
    "action",
    "camera",
    "lighting",
    "dialogue",
    "audio",
    "quality control",
]

FORBIDDENS = [
    "on-screen text",
    "subtitles",
    "watermark",
    "deformed hands",
    "music",
    "crowd noise",
    "extra faces",
]

# Step 5 — canonical layered order (character first, quality control last).
LAYER_TITLES = [
    ("character", "Character ID card (8 fields, verbatim)"),
    ("setting", "Setting (specific environment)"),
    ("action", "Action (with timestamps)"),
    ("camera", "Camera (shot + movement + angle)"),
    ("lighting", "Lighting (source, direction, quality)"),
    ("dialogue", "Dialogue (colon format)"),
    ("audio", "Audio (ambience + exclusions)"),
    ("quality control", "Quality control (forbiddens list)"),
]


def id_card_text(card):
    """Step 1: render the ID card as one reusable verbatim block."""
    return (
        f"{card['name']}, {card['age']}, {card['face_shape']}, "
        f"{card['eyes']}, {card['nose']}, {card['lips']}, "
        f"{card['skin']}, {card['hair']}, {card['features']}"
    )


def build_ugc_prompt(card, setting, action, camera, lighting,
                     dialogue_line, emotion, audio, negatives):
    """Build a layered UGC ad prompt (steps 1-5)."""
    sections = {
        "character": id_card_text(card),
        "setting": setting,
        "action": action,
        "camera": camera,
        "lighting": lighting,
        # Step 3 — colon format: physical action + says: + line + emotion.
        "dialogue": (
            f"she looks at the camera and says: '{dialogue_line}' "
            f"with {emotion}"
        ),
        # Step 2 — audio: ambience + explicit exclusion list.
        "audio": audio,
        "quality control": "no " + ", no ".join(negatives),
    }
    lines = [f"{name}: {sections[name]}" for name in SECTIONS_ORDER]
    return "\n".join(lines)


def word_count(text):
    return len(text.split())


def validate_ugc_prompt(prompt, card):
    """Validate a UGC ad prompt against the five steps. Returns failures."""
    failures = []
    low = prompt.lower()

    # Step 1 — ID card present verbatim, all 8 fields.
    card_text = id_card_text(card)
    if card_text not in prompt:
        failures.append("character ID card not reused verbatim")
    for field in ("face_shape", "eyes", "nose", "lips", "skin",
                  "hair", "features"):
        if card[field] not in prompt:
            failures.append(f"ID card field missing: {field}")
    if card["name"] not in prompt:
        failures.append("character name missing")

    # Step 2 — audio: ambience + exclusion list.
    if "audio:" not in low:
        failures.append("audio section missing")
    if "no music" not in low or "no crowd noise" not in low:
        failures.append("audio exclusion list missing (no music / no crowd noise)")

    # Step 3 — dialogue colon format; reject bare 'says "..."'.
    if "says: '" not in prompt and 'says: "' not in prompt:
        failures.append("dialogue not in colon format (missing 'says:')")
    if re.search(r"\bsays\s+['\"]", prompt):
        failures.append("bare dialogue pattern found: says \"...\" without colon")
    if "looks at the camera" not in low:
        failures.append("dialogue has no physical action before the line")

    # Step 4 — camera: shot type + movement + angle.
    if not any(s in low for s in ("close-up", "medium shot", "wide shot")):
        failures.append("camera shot type missing")
    if not any(m in low for m in ("static", "slow push-in", "handheld")):
        failures.append("camera movement missing")
    if "eye level" not in low:
        failures.append("camera angle missing")

    # Step 5 — seven sections in canonical order.
    positions = []
    for name in SECTIONS_ORDER:
        pos = low.find(name + ":")
        if pos < 0:
            failures.append(f"section missing: {name}")
        positions.append(pos)
    if all(p >= 0 for p in positions) and positions != sorted(positions):
        failures.append("sections out of canonical order")

    # Step 5 — quality control forbiddens.
    for item in FORBIDDENS:
        if item not in low:
            failures.append(f"forbidden item missing from quality control: {item}")

    # Step 5 — length: good prompt is 150+ words.
    wc = word_count(prompt)
    if wc < 100:
        failures.append(f"prompt too short: {wc} words (bad prompt is 30 words)")
    elif wc < 150:
        failures.append(f"prompt under 150 words: {wc} words (warning)")

    return failures


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def draw_layers(path):
    """Figure 1: the seven layered sections in canonical order."""
    fig, ax = plt.subplots(figsize=(11.0, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(LAYER_TITLES))
    ax.axis("off")
    ax.set_title("UGC ad prompt — seven layered sections, canonical order",
                 fontsize=13, weight="bold")
    colors = ["#7a1f2b", "#8a5a00", "#1f5c3d", "#1f3a5c",
              "#5c3a1f", "#3a1f5c", "#1f4d5c", "#333333"]
    for i, (name, desc) in enumerate(LAYER_TITLES):
        y = len(LAYER_TITLES) - 1 - i
        ax.add_patch(plt.Rectangle((0.5, y + 0.15), 9.0, 0.7,
                                   facecolor=colors[i], edgecolor="none",
                                   alpha=0.9))
        ax.text(0.8, y + 0.5, f"{i + 1}. {name.upper()}",
                color="white", fontsize=11, weight="bold",
                va="center")
        ax.text(3.6, y + 0.5, desc, color="white", fontsize=10, va="center")
    ax.text(5, -0.4, "character first — quality control last",
            ha="center", fontsize=10, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def draw_word_ladder(path):
    """Figure 2: bad 30-word prompt vs good 150+ word prompt."""
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    labels = ["bad prompt\n(30 words)", "minimum\n(100 words)",
              "good prompt\n(150+ words)"]
    values = [30, 100, 160]
    colors = ["#b03a2e", "#d4a017", "#1f5c3d"]
    bars = ax.bar(labels, values, color=colors, width=0.6)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 4, str(v),
                ha="center", fontsize=11, weight="bold")
    ax.axhline(150, color="#1f5c3d", linestyle="--", linewidth=1)
    ax.text(-0.45, 154, "150 words", fontsize=9, color="#1f5c3d",
            ha="left", va="bottom")
    ax.set_ylabel("words in the prompt")
    ax.set_title("Prompt length ladder — every 10 specific words is one\n"
                 "fewer decision left to the model",
                 fontsize=12, weight="bold")
    ax.set_ylim(0, 185)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def main():
    checks = []

    def check(name, ok, detail=""):
        checks.append(ok)
        print(("PASS " if ok else "FAIL ") + name
              + (f" — {detail}" if detail else ""))

    kitchen_audio = ("audio: quiet morning ambience, subtle coffee maker "
                     "sounds, no music, no crowd noise")
    office_audio = ("audio: professional atmosphere, soft keyboard clicks, "
                    "no music, no crowd noise")

    # Three prompts, same ID card verbatim (step 1: repeatability).
    kitchen = build_ugc_prompt(
        CHARACTER_ID_CARD,
        setting="a bright home kitchen in the morning, sunlight through "
                "a window on the left, a coffee maker and a ceramic mug "
                "on the wooden counter",
        action="0-3s: she looks at the camera and smiles; 3-10s: she lifts "
               "the mug, takes a slow sip and nods; 10-15s: she places the "
               "mug down and points at it",
        camera="medium shot from waist up, camera at eye level (thats where "
               "the camera is), slight handheld shake for authenticity",
        lighting="soft natural morning light from the window on the left, "
                 "warm and gentle",
        dialogue_line="this is the first coffee that actually tastes like "
                      "a cafe",
        emotion="genuine excitement",
        audio=kitchen_audio,
        negatives=FORBIDDENS,
    )
    office = build_ugc_prompt(
        CHARACTER_ID_CARD,
        setting="a modern office desk in daylight, a laptop, a notebook "
               "and a small plant on the desk, city view through the "
               "window behind her",
        action="0-3s: she looks at the camera and smiles; 3-10s: she types "
               "a few keys and turns the laptop screen toward the camera; "
               "10-15s: she gives a thumbs up",
        camera="medium shot from waist up, camera at eye level (thats where "
               "the camera is), static with a slow push-in",
        lighting="bright daylight from the office window, soft and even",
        dialogue_line="I finished the whole report before lunch today",
        emotion="warm pride",
        audio=office_audio,
        negatives=FORBIDDENS,
    )
    street = build_ugc_prompt(
        CHARACTER_ID_CARD,
        setting="a quiet residential street at golden hour, trees and "
               "parked bicycles, warm evening light on the pavement",
        action="0-3s: she walks toward the camera smiling; 3-10s: she "
               "stops, turns and shows the product in her hand; 10-15s: "
               "she waves goodbye",
        camera="wide shot, camera at eye level (thats where the camera is), "
               "slow push-in with slight handheld shake",
        lighting="warm golden hour sunlight from behind the camera, soft "
                 "and flattering",
        dialogue_line="I use this every single morning and it never lets "
                      "me down",
        emotion="relaxed confidence",
        audio=("audio: quiet street ambience, distant birdsong, soft "
               "footsteps, no music, no crowd noise"),
        negatives=FORBIDDENS,
    )

    for label, prompt in (("kitchen", kitchen), ("office", office),
                          ("street", street)):
        failures = validate_ugc_prompt(prompt, CHARACTER_ID_CARD)
        check(f"{label} prompt passes all five steps",
              not failures, "; ".join(failures) or
              f"{word_count(prompt)} words, ID card verbatim")

    # Same ID card block in all three prompts (step 1: one face, 50 videos).
    card = id_card_text(CHARACTER_ID_CARD)
    check("ID card identical in all three prompts",
          kitchen.count(card) == 1 and office.count(card) == 1
          and street.count(card) == 1,
          "one verbatim card per prompt")

    # Rejections — each broken prompt must fail with a named reason.
    broken = []

    no_audio = kitchen.replace(", no music, no crowd noise", "")
    broken.append(("no audio exclusions rejected",
                   validate_ugc_prompt(no_audio, CHARACTER_ID_CARD)))

    bare_dialogue = kitchen.replace(
        "she looks at the camera and says: 'this is the first coffee "
        "that actually tastes like a cafe' with genuine excitement",
        "she says 'this is the first coffee that actually tastes like "
        "a cafe'")
    broken.append(("bare dialogue rejected",
                   validate_ugc_prompt(bare_dialogue, CHARACTER_ID_CARD)))

    no_camera = kitchen.replace(
        "medium shot from waist up, camera at eye level (thats where the "
        "camera is), slight handheld shake for authenticity",
        "camera shows person")
    broken.append(("generic camera rejected",
                   validate_ugc_prompt(no_camera, CHARACTER_ID_CARD)))

    short = "character: Maya, 28, oval face. setting: kitchen. action: she smiles."
    broken.append(("30-word prompt rejected",
                   validate_ugc_prompt(short, CHARACTER_ID_CARD)))

    no_qc = "\n".join(line for line in kitchen.splitlines()
                      if not line.startswith("quality control:"))
    broken.append(("missing quality control rejected",
                   validate_ugc_prompt(no_qc, CHARACTER_ID_CARD)))

    for name, failures in broken:
        check(name, len(failures) > 0, "; ".join(failures[:2]))

    # Figures.
    fig1 = draw_layers(os.path.join(HERE, "ugc_prompt_layers.png"))
    fig2 = draw_word_ladder(os.path.join(HERE, "word_count_ladder.png"))
    check("figures written",
          os.path.exists(fig1) and os.path.exists(fig2),
          f"{os.path.basename(fig1)}, {os.path.basename(fig2)}")

    passed = sum(checks)
    total = len(checks)
    print(f"\nCHECKS: {passed} passed, {total - passed} failed")
    if passed == total:
        print("ALL CHECKS PASSED")
        return 0
    print("SOME CHECKS FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
