"""Demo for the lesson: ChatGPT Prompting Guide for Illustrations (doc 704509609).

Implements the document's method as code:
- build_illustration_prompt(): an illustration prompt from the eleven
  Firefly aspects in canonical order.
- validate_prompt(): names every missing aspect (by name).
- elaborate(): grows a prompt stage by stage, one aspect group per stage,
  exactly as the document's hill example does.
- PALETTE_EMOTION: palette -> emotion (warm = energy/passion,
  cool = calm/melancholy, complementary = vibrancy, monochromatic = subtlety).
- CAMERA_EFFECT: camera angle -> narrative effect (high = small/vulnerable,
  low = empowered/monumental, close-up = emotion/detail, wide = context).

Figures (written next to this file):
- elaboration_ladder.png: word count per stage of the hill example.
- aspect_coverage.png: the eleven aspects grouped in six groups.
"""

import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# The eleven Firefly aspects, in canonical order (doc lines 52-75).
ELEVEN_ASPECTS = [
    "camera_angle",
    "lighting_condition",
    "lighting_direction",
    "texture",
    "mood",
    "objects",
    "character_details",
    "environment",
    "body_language",
    "posture",
    "verb",
]

# Grouped view of the same eleven aspects (for the coverage figure).
ASPECT_GROUPS = {
    "Subject": ["character_details", "verb", "posture"],
    "Camera": ["camera_angle"],
    "Light": ["lighting_condition", "lighting_direction"],
    "Character": ["body_language", "objects"],
    "Setting": ["environment", "texture"],
    "Mood": ["mood"],
}

PALETTE_EMOTION = {
    "warm": "energy/passion",
    "cool": "calm/melancholy",
    "complementary": "vibrancy",
    "monochromatic": "subtlety",
}

# Palette family expected for each declared emotion (doc Common questions).
EMOTION_PALETTE = {
    "energy": "warm",
    "passion": "warm",
    "calm": "cool",
    "melancholy": "cool",
    "vibrancy": "complementary",
    "subtlety": "monochromatic",
}

CAMERA_EFFECT = {
    "high": "small/vulnerable",
    "low": "empowered/monumental",
    "close-up": "emotion/detail",
    "wide": "context",
}

# The document's own worked example (lines 82-86), kept as data.
HILL_STAGES = [
    "Side view of a man walking up a hill",
    "Side view of an athletic man walking up a steep hill, wearing shorts "
    "and carrying a backpack.",
    "Side view of an athletic man walking up a steep hill, wearing shorts "
    "and carrying a backpack. In the background are hills with the sun "
    "setting.",
]

VERBS = {"walking", "carrying", "running", "looking", "climbing", "sitting",
         "standing", "reading", "painting", "dancing", "flying", "swimming"}


def build_illustration_prompt(slots):
    """Build an illustration prompt from the eleven aspect slots.

    slots: dict aspect -> short phrase. Returns the prompt string with the
    aspects in canonical order, each introduced by its aspect label.
    """
    parts = []
    for aspect in ELEVEN_ASPECTS:
        value = (slots.get(aspect) or "").strip()
        if value:
            parts.append(f"[{aspect}: {value}]")
    return " ".join(parts)


def validate_prompt(prompt):
    """Return the list of aspect labels missing from the prompt (by name)."""
    present = set(re.findall(r"\[([a-z_]+):", prompt))
    return [a for a in ELEVEN_ASPECTS if a not in present]


def elaborate(stages):
    """Grow a prompt stage by stage; each stage adds exactly one aspect group.

    stages: list of dicts, each mapping aspect -> phrase added in that stage.
    Returns the list of cumulative prompts, one per stage.
    """
    cumulative = {}
    prompts = []
    for stage in stages:
        cumulative.update(stage)
        prompts.append(build_illustration_prompt(cumulative))
    return prompts


def palette_for_emotion(emotion):
    """Palette family the document prescribes for a declared emotion."""
    return EMOTION_PALETTE[emotion]


def camera_effect(angle):
    """Narrative effect the document assigns to a camera angle."""
    return CAMERA_EFFECT[angle]


def count_main_verbs(prompt):
    """Count the main action verbs declared in the [verb: ...] slot(s).

    Only the verb slot counts: the word "walking" inside another aspect
    (e.g. "a walking stick" in objects) is not a main verb.
    """
    slots = re.findall(r"\[verb: ([^\]]+)\]", prompt)
    if not slots:
        return 0
    words = [w for slot in slots for w in re.findall(r"[a-z]+", slot.lower())]
    return sum(1 for w in words if w in VERBS)


def figure_elaboration_ladder(path):
    """Bar chart: word count per stage of the document's hill example."""
    counts = [len(s.split()) for s in HILL_STAGES]
    labels = ["Stage 1\nshort prompt", "Stage 2\ncharacter added",
              "Stage 3\nbackground added"]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(labels, counts, color=["#7FB069", "#E9C46A", "#E76F51"])
    ax.set_ylabel("Words in the prompt")
    ax.set_title("Gradual elaboration: the hill example grows one group per stage")
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                str(count), ha="center", fontsize=12)
    ax.set_ylim(0, max(counts) + 6)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def figure_aspect_coverage(path):
    """Grouped bar: the eleven aspects in their six groups."""
    groups = list(ASPECT_GROUPS)
    counts = [len(ASPECT_GROUPS[g]) for g in groups]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(groups, counts, color="#2A9D8F")
    ax.set_xlabel("Number of aspects")
    ax.set_title("The eleven Firefly aspects, grouped (total 11)")
    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                str(count), va="center", fontsize=12)
    ax.set_xlim(0, max(counts) + 1)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)

    # 1. A complete prompt (all eleven aspects) validates clean.
    full_slots = {
        "camera_angle": "side view",
        "lighting_condition": "soft diffused sunset light",
        "lighting_direction": "backlighting",
        "texture": "rough paper grain",
        "mood": "melancholy",
        "objects": "a worn backpack and a walking stick",
        "character_details": "athletic man, shorts, grey hair",
        "environment": "steep hills at sunset",
        "body_language": "shoulders relaxed, open palms",
        "posture": "leaning forward uphill",
        "verb": "walking",
    }
    full = build_illustration_prompt(full_slots)
    check("complete prompt has no missing aspects", validate_prompt(full) == [])
    check("complete prompt has exactly one main verb",
          count_main_verbs(full) == 1)

    # 2. A prompt missing one aspect is flagged by that aspect's name.
    partial = dict(full_slots)
    del partial["lighting_direction"]
    missing = validate_prompt(build_illustration_prompt(partial))
    check("missing aspect named by name", missing == ["lighting_direction"])

    # 3. elaborate() grows one aspect group per stage (hill example).
    stages = [
        {"camera_angle": "side view", "verb": "walking",
         "environment": "a hill"},
        {"character_details": "athletic man, shorts, backpack"},
        {"environment": "steep hills with the sun setting",
         "lighting_condition": "warm sunset light"},
    ]
    grown = elaborate(stages)
    check("elaborate returns one prompt per stage", len(grown) == 3)
    words = [len(p.split()) for p in grown]
    check("each stage is longer than the previous",
          words[0] < words[1] < words[2])

    # 4. The document's own hill example grows word by word, stage by stage.
    hill_counts = [len(s.split()) for s in HILL_STAGES]
    check("hill example: 9 -> 17 -> 26 words",
          hill_counts == [9, 17, 26])

    # 5. Palette -> emotion mapping follows the document.
    check("warm palette means energy/passion",
          PALETTE_EMOTION["warm"] == "energy/passion")
    check("cool palette means calm/melancholy",
          PALETTE_EMOTION["cool"] == "calm/melancholy")
    check("melancholy emotion prescribes a cool palette",
          palette_for_emotion("melancholy") == "cool")
    check("energy emotion prescribes a warm palette",
          palette_for_emotion("energy") == "warm")

    # 6. Camera angle -> effect mapping follows the document.
    check("high angle makes the subject small/vulnerable",
          camera_effect("high") == "small/vulnerable")
    check("low angle empowers/monumentalizes",
          camera_effect("low") == "empowered/monumental")
    check("close-up emphasizes emotion/detail",
          camera_effect("close-up") == "emotion/detail")
    check("wide angle gives context",
          camera_effect("wide") == "context")

    # 7. A prompt with no verb is caught; a prompt with two verbs is caught.
    no_verb = build_illustration_prompt(
        {k: v for k, v in full_slots.items() if k != "verb"})
    check("prompt without a verb is caught", count_main_verbs(no_verb) == 0)
    two_verbs = full + " [verb: running]"
    check("prompt with two verbs is caught", count_main_verbs(two_verbs) == 2)

    # 8. Eleven aspects, six groups, no aspect lost in grouping.
    grouped = [a for g in ASPECT_GROUPS.values() for a in g]
    check("grouped aspects cover all eleven, no duplicates",
          sorted(grouped) == sorted(ELEVEN_ASPECTS))

    # 9. Figures are written.
    fig1 = figure_elaboration_ladder(os.path.join(HERE, "elaboration_ladder.png"))
    fig2 = figure_aspect_coverage(os.path.join(HERE, "aspect_coverage.png"))
    check("figure elaboration_ladder.png written",
          os.path.isfile(fig1) and os.path.getsize(fig1) > 0)
    check("figure aspect_coverage.png written",
          os.path.isfile(fig2) and os.path.getsize(fig2) > 0)

    failed = [name for name, ok in checks if not ok]
    print(f"CHECKS: {len(checks) - len(failed)} passed, {len(failed)} failed")
    if failed:
        print("FAILED:", failed)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
