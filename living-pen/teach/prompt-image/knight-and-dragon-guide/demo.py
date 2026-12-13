"""Demo for the Knight & Dragon lesson.

Builds Shot 1 (Knight) and Shot 2 (Dragon) image prompts plus the combined
3-beat continuous video prompt from named slots, then validates the rules
from the lesson: identity lock (Rules 6-11), one-change-only (Rule 17),
orientation per shot (Rules 26-27), shared lighting + grade (Rules 23, 28),
and duration + named cut point (Rules 30-32). Also draws the two figures.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python knight-and-dragon-guide/demo.py
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Slots (our own example values, built from the lesson's rules) --------

IDENTITY = {
    "lock": "preserve the subject's exact facial features, skin tone, jawline, and likeness — do not alter his identity",
    "hair": "short fashion-fade haircut with tight taper on the sides and clean, neatly styled short top",
    "hair_nots": ["long", "tousled", "curly", "wavy", "messy", "windblown at length"],
    "gaze": "eyes looking off to the side into the distance, not toward the camera lens",
    "expression": "calm, confident, relaxed expression, chin level, a subtle half-smile",
    "build": "masculine facial structure, broad shoulders",
    "gender": "Male subject only",
}

ARMOR = {
    "plate": "heavy, battle-forged silver plate armor: thick slightly domed chestplate with subtle engraved battle motifs down the center",
    "pauldrons": "oversized rounded pauldrons extending past the shoulder line",
    "gorget": "reinforced high gorget",
    "arms": "thick vambraces and gauntlets with visible knuckle plating, chainmail underlayer at the joints and underarms",
    "wear": "subtle battle-worn scuffs and scratches, lived-in warrior look, not pristine",
    "sword": "large broadsword with a thick crossguard and leather-wrapped grip hanging at his hip",
    "cape_shot1": "weathered dark-grey cape fastened at one shoulder with a metal clasp, hanging heavy",
    "cape_shot2": "flowing ivory-white cape",
}

SHARED = {
    "background": "vast foggy green grassland at dawn, thick atmospheric mist rolling low across tall grass, large boulders barely visible in the distance, no other people or structures",
    "lighting": "soft, diffused, cool blue-grey overcast morning light, no harsh shadows, slightly hazy atmosphere",
    "grade": "muted desaturated cool blue-green color grade, subtle film grain",
}

DRAGON = {
    "design": "pearlescent white scales with iridescent shimmer strongest along the neck and shoulder, smoother and more matte near the face, soft rounded frill spikes along the jaw and brow, rope-and-leather harness around the horns and snout",
    "eyes": "eyes closed in a calm, resting expression",
    "framing": "tight framing where the dragon's head, neck, and folded wing fill most of the frame, knight standing at the same distance and position in the grass, seen from behind",
}


def build_shot1():
    parts = [
        "Using the face and identity from the uploaded photo, " + IDENTITY["lock"] + ".",
        IDENTITY["gender"] + ", " + IDENTITY["hair"] + " — NOT " + ", NOT ".join(IDENTITY["hair_nots"]) + ".",
        IDENTITY["build"] + ". " + IDENTITY["gaze"] + " — " + IDENTITY["expression"] + ", no direct eye contact with the viewer.",
        "He wears " + ARMOR["plate"] + ", " + ARMOR["pauldrons"] + ", " + ARMOR["gorget"] + ", " + ARMOR["arms"] + ".",
        ARMOR["cape_shot1"] + ". " + ARMOR["sword"] + ". " + ARMOR["wear"] + ".",
        "He holds a clear plastic iced coffee cup with a domed lid and straw in his armored gauntlet hand, sipping casually through the straw.",
        "Composition: close-up selfie-style shot, camera held at arm's length by the subject, slightly low angle, strong jawline emphasized, off-center framing, subject's gaze directed past the camera into the distance rather than at the lens.",
        "Background: " + SHARED["background"] + ".",
        "Lighting: " + SHARED["lighting"] + ".",
        "Style: hyperrealistic cinematic photography, shallow depth of field with background softly blurred, subtle film grain, muted desaturated cool-toned color grade, portrait orientation 9:16, high detail on armor texture and metal reflections, masculine and rugged aesthetic.",
    ]
    return "\n".join(parts)


def build_shot2():
    parts = [
        "Use a dragon reference frame as your base image for this one.",
        "Using this image as the exact reference for composition, camera distance, low camera angle, dragon head and neck shape, proportions, wing position, and the knight's pose and positioning — keep all of this identical, do not change the framing, scale relationship, or camera perspective in any way.",
        "Keep the dragon's eyes closed in the same calm, resting expression shown in the reference. Keep the same colossal scale illusion created by the low angle and distance. " + DRAGON["framing"] + ".",
        "Keep the dragon design as is: " + DRAGON["design"] + ".",
        "Only change: update the knight's cape to a " + ARMOR["cape_shot2"] + " instead of dark charcoal, to match the reference's brighter tone — keep everything else about his armor exactly the same.",
        "Lighting: " + SHARED["lighting"] + ", gentle highlights on scale texture, hazy atmospheric fog in the background — matching the reference image's mood and tone exactly.",
        "Style: photorealistic CGI creature design, epic fantasy cinematography, " + SHARED["grade"] + ", landscape orientation 16:9, same grain and film quality as the reference.",
    ]
    return "\n".join(parts)


BEATS = [
    ("Opening beat", "Handheld selfie-style POV, held at arm's length, natural subtle handheld shake. A broad-shouldered male knight in heavy battle-forged silver plate armor with a dark charcoal cape and short fashion-fade haircut sips iced coffee through a straw, gaze fixed off to the side into the distance, never at the camera. In one confident motion, he throws the entire cup away out of frame, arm fully extending. Expression stays calm and unbothered. Cape and hair move gently in the wind."),
    ("Transition beat", "The camera suddenly slips from his grip — rapid downward motion blur as if falling, grass and ground rushing past, brief flash to black on impact."),
    ("Final beat", "The camera settles at a low, ground-level angle, looking up at a colossal white dragon lying in the misty grassland ahead — pearlescent iridescent scales, soft rounded frill spikes along the jaw and brow, curved horns wrapped in a rope-and-leather harness. The same knight now stands small in the grass facing the dragon, dwarfed by its massive scale. The dragon's eyes are closed at first, then slowly open, glowing amber-gold, gaze shifting to lock directly onto the knight. Its jaw gradually opens wider, building tension, then releases a powerful roar directly at him — sudden motion blur and camera shake as the force of the roar blasts toward him, cape whipping backward, grass flattening and rippling away, fog swirling turbulently. The knight stands still and unafraid throughout."),
]


def build_combined():
    header = (
        "A cinematic continuous sequence, portrait orientation 9:16, hyperrealistic, "
        + SHARED["grade"] + ", foggy grassland at dawn throughout. "
        "Total duration: 12-14 seconds, one continuous take with a hard camera-drop transition in the middle."
    )
    body = "\n".join(f"{name}: {text}" for name, text in BEATS)
    return header + "\n" + body


# --- Validators -------------------------------------------------------------

def check_identity_lock(prompt):
    return "do not alter his identity" in prompt and "exact facial features" in prompt


def check_hair_nots(prompt):
    return all(f"NOT {n}" in prompt for n in IDENTITY["hair_nots"])


def check_one_change_only(shot2):
    return shot2.count("Only change:") == 1 and "keep everything else about his armor exactly the same" in shot2


def check_orientation(shot1, shot2):
    return "9:16" in shot1 and "16:9" in shot2


def check_shared_lighting_grade(shot1, shot2):
    return SHARED["lighting"] in shot1 and SHARED["lighting"] in shot2 and SHARED["grade"] in shot2


def check_combined(combined):
    beats_ok = all(name in combined for name, _ in BEATS)
    duration_ok = "12-14 seconds" in combined and "one continuous take" in combined
    cut_ok = "flash to black" in combined
    return beats_ok and duration_ok and cut_ok


# --- Figures -----------------------------------------------------------------

def draw_workflow():
    fig, ax = plt.subplots(figsize=(14.3, 5.0))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Knight & Dragon workflow: 5 steps, 2 shots, 1 cut", fontsize=14, fontweight="bold")
    steps = ["1\nOpen tool\n(Flow)", "2\nUpload photo\n(front-facing)", "3\nPaste prompt\n(Shot 1 or 2)", "4\nReview\n(face, armor,\npose, framing)", "5\nAnimate\n(Omni Flash)"]
    for i, s in enumerate(steps):
        x = 0.4 + i * 2.0
        ax.add_patch(plt.Rectangle((x, 2.6), 1.6, 1.6, facecolor="#dfe9f5", edgecolor="#2f4b7c", linewidth=1.5))
        ax.text(x + 0.8, 3.4, s, ha="center", va="center", fontsize=9)
        if i < 4:
            ax.annotate("", xy=(x + 1.95, 3.4), xytext=(x + 1.65, 3.4),
                        arrowprops=dict(arrowstyle="->", color="#2f4b7c", lw=1.5))
    ax.add_patch(plt.Rectangle((2.4, 0.5), 4.4, 1.4, facecolor="#e8f3e8", edgecolor="#2e6b34", linewidth=1.5))
    ax.text(4.6, 1.2, "Shot 1: Knight (9:16)\nShot 2: Dragon (16:9)\ngenerated separately", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(7.0, 1.2), xytext=(6.85, 1.2), arrowprops=dict(arrowstyle="->", color="#2e6b34", lw=1.5))
    ax.add_patch(plt.Rectangle((7.2, 0.5), 4.4, 1.4, facecolor="#fbeed3", edgecolor="#8a6d1b", linewidth=1.5))
    ax.text(9.4, 1.2, "Cut on the black flash\n(coffee-throw end\n-> dragon reveal)", ha="center", va="center", fontsize=9)
    path = os.path.join(HERE, "workflow_pipeline.png")
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return path


def draw_beats():
    fig, ax = plt.subplots(figsize=(14.3, 4.4))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("Combined prompt: 3 beats, 12-14 seconds, one hard camera-drop transition", fontsize=13, fontweight="bold")
    spans = [("Opening beat\n(selfie, coffee sip\n-> cup thrown)", 0.4, 6.0, "#dfe9f5"),
             ("Transition\n(camera drop +\nblack flash)", 6.6, 1.8, "#fbeed3"),
             ("Final beat\n(dragon reveal\n-> roar)", 8.6, 5.0, "#e8f3e8")]
    for label, x, w, color in spans:
        ax.add_patch(plt.Rectangle((x, 1.4), w, 1.6, facecolor=color, edgecolor="#333333", linewidth=1.5))
        ax.text(x + w / 2, 2.2, label, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(13.6, 0.9), xytext=(0.4, 0.9), arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
    ax.text(0.4, 0.5, "0 s", fontsize=9)
    ax.text(6.9, 0.5, "~7 s", fontsize=9)
    ax.text(13.2, 0.5, "12-14 s", fontsize=9)
    ax.text(7.0, 3.5, "CUT POINT: flash to black on impact", ha="center", fontsize=10, fontweight="bold", color="#8a2a1b")
    path = os.path.join(HERE, "beat_timeline.png")
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    shot1 = build_shot1()
    shot2 = build_shot2()
    combined = build_combined()

    checks = [
        ("identity lock in Shot 1", check_identity_lock(shot1)),
        ("hair NOT-list complete in Shot 1", check_hair_nots(shot1)),
        ("one change only in Shot 2", check_one_change_only(shot2)),
        ("orientation matches shot (9:16 / 16:9)", check_orientation(shot1, shot2)),
        ("shared lighting + grade across shots", check_shared_lighting_grade(shot1, shot2)),
        ("combined prompt: 3 beats + duration + cut point", check_combined(combined)),
        ("Shot 1 has no 'long hair' escape", "NOT long" in shot1),
        ("Shot 2 keeps dragon eyes closed", "eyes closed" in shot2),
        ("Shot 2 keeps reference framing identical", "keep all of this identical" in shot2),
        ("combined prompt keeps knight unafraid", "stands still and unafraid" in combined),
        ("combined prompt keeps grade", SHARED["grade"] in combined),
        ("combined prompt names the cup throw", "throws the entire cup away" in combined),
    ]
    passed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        passed += ok
    print(f"CHECKS: {passed} passed, {len(checks) - passed} failed")

    f1 = draw_workflow()
    f2 = draw_beats()
    print(f"FIGURES DONE: {os.path.basename(f1)}, {os.path.basename(f2)}")

    if passed == len(checks):
        print("ALL CHECKS PASSED")
        return 0
    print("SOME CHECKS FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
