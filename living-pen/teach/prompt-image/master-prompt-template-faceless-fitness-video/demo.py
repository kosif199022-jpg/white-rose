#!/usr/bin/env python3
"""Demo for the lesson: MASTER PROMPT TEMPLATE — Faceless Fitness Video
Workflow (Scribd doc 997515016).

Implements the template's six-stage workflow as code: idea generation,
script (six parts, ~150 words/minute), scene breakdown (one idea, 5-6 s
per scene), image prompts from a FIXED character base (only pose, action,
workout, camera view and props may change), and animation prompts (five
mandatory slots). Generates two figures:
  - workflow_stages.png   (the six stages with their pause gates)
  - scene_timing.png       (scene length 5-6 s and script length in words)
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
# Stage 4 — the FIXED character base: identical in every scene prompt.
# (The template's example character: an orange faceless superhero. The
# method is the fixed base; the character itself is the template's own.)
# ---------------------------------------------------------------------------

BASE_CHARACTER = (
    "A stylized faceless superhero character in a clean vector cartoon "
    "style, full-body view from head to toe, with a lean, athletic "
    "muscular build (defined muscles but not overly bulky), bold shading, "
    "and smooth highlights. The character's skin tone is bright orange "
    "with solid black outlines. The head is smooth and faceless with "
    "white oval eyes outlined in black (no pupils or facial features). "
    "The character wears relaxed dark gray athletic shorts extending to "
    "mid-thigh and dark gray arm sleeves covering from above the elbows "
    "to the wrists. The overall style is modern comic/anime-inspired, "
    "using flat colors, bold outlines, and minimalist lighting. "
    "Backgrounds are plain white or light gray gradient with soft shadows "
    "beneath the character for depth."
)

ALLOWED_FRAMINGS = ["full-body", "mid-shot", "side profile", "top-down",
                    "3/4 angle"]
ALLOWED_ENVIRONMENTS = ["gym", "home", "outdoor",
                        "minimal digital workspace"]
ALLOWED_CAMERA_TYPES = ["static", "dolly in", "dolly out", "pan", "zoom",
                        "handheld"]
SCRIPT_PARTS = ["Hook", "Value Promise", "Step-by-Step Content",
                "Common Mistakes", "7-Day Action Plan", "Call To Action"]
STAGES = [
    ("1", "Idea Generation", "pause: select an idea"),
    ("2", "Script Generation", "pause: approve the script"),
    ("3", "Scene Breakdown", "5-6 s per scene"),
    ("4", "Image Prompts", "fixed character base"),
    ("5", "Animation Prompts", "optional — five slots"),
    ("6", "Stage 6", "does NOT exist in the document"),
]
WORDS_PER_MINUTE = 150


# ---------------------------------------------------------------------------
# Stage 1 — idea generation
# ---------------------------------------------------------------------------

def build_idea(title, hook, pain_point, why_it_performs):
    """One video idea: title under 80 chars, one-line hook, a pain point,
    and a reason it will perform."""
    return {
        "title": title,
        "hook": hook,
        "pain_point": pain_point,
        "why_it_performs": why_it_performs,
    }


def validate_idea(idea):
    """Stage 1 rules: title under 80 chars, hook is one line, a pain
    point is named, a reason is given."""
    failures = []
    if len(idea["title"]) >= 80:
        failures.append(f"title too long: {len(idea['title'])} chars "
                        "(must be under 80)")
    if "\n" in idea["hook"].strip():
        failures.append("hook must be one line")
    if not idea["pain_point"].strip():
        failures.append("pain point missing")
    if not idea["why_it_performs"].strip():
        failures.append("reason it will perform missing")
    return failures


# ---------------------------------------------------------------------------
# Stage 2 — script generation
# ---------------------------------------------------------------------------

def build_script(minutes, parts):
    """A script in the six-part structure, ~150 words per minute."""
    return {"minutes": minutes, "parts": parts,
            "target_words": minutes * WORDS_PER_MINUTE}


def validate_script(script):
    """Stage 2 rules: six parts in order, length matches ~150 wpm."""
    failures = []
    names = [p["name"] for p in script["parts"]]
    if names != SCRIPT_PARTS:
        failures.append(f"script parts out of order or incomplete: {names}")
    words = sum(len(p["text"].split()) for p in script["parts"])
    target = script["target_words"]
    if abs(words - target) > target * 0.25:
        failures.append(f"script is {words} words, target is ~{target} "
                        f"({script['minutes']} min at 150 wpm)")
    if not script["parts"][0]["text"]:
        failures.append("Hook is empty (first 10 seconds must hook)")
    return failures


# ---------------------------------------------------------------------------
# Stage 3 — scene breakdown
# ---------------------------------------------------------------------------

def build_scene(number, narration, visual, duration_s):
    """One scene: a single idea, one narration line, 5-6 seconds."""
    return {"number": number, "narration": narration, "visual": visual,
            "duration_s": duration_s}


def validate_scene(scene):
    """Stage 3 rules: duration 5-6 s, narration present, visual present."""
    failures = []
    if not 5 <= scene["duration_s"] <= 6:
        failures.append(f"scene {scene['number']} lasts "
                        f"{scene['duration_s']} s (must be 5-6 s)")
    if not scene["narration"].strip():
        failures.append(f"scene {scene['number']} has no narration line")
    if not scene["visual"].strip():
        failures.append(f"scene {scene['number']} has no visual concept")
    return failures


def scene_count_for(minutes):
    """How many 5-6 s scenes an 8 or 10 minute video needs."""
    total = minutes * 60
    return (int(total // 6), int(total // 5))


# ---------------------------------------------------------------------------
# Stage 4 — image prompts from the fixed character base
# ---------------------------------------------------------------------------

def build_image_prompt(scene_number, action, environment, framing,
                       props=""):
    """Stage 4 format: [base] performing [action]. Environment: [...].
    Add [props]. Lighting: soft neutral light with bold shading.
    Camera framing: [framing]. Style: consistent vector cartoon
    aesthetic, flat colors, smooth highlights."""
    prompt = (
        f"{BASE_CHARACTER} performing {action}. "
        f"Environment: {environment}. "
    )
    if props:
        prompt += f"Add {props}. "
    prompt += ("Lighting: soft neutral light with bold shading. "
               f"Camera framing: {framing}. Style: consistent vector "
               "cartoon aesthetic, flat colors, smooth highlights.")
    return {"scene": scene_number, "prompt": prompt}


def validate_image_prompt(built):
    """Stage 4 rules: base character verbatim, framing and environment
    from the allowed lists, style line identical every time."""
    failures = []
    prompt = built["prompt"]
    if BASE_CHARACTER not in prompt:
        failures.append("fixed character base not present verbatim")
    framing = re.search(r"Camera framing: ([^.]+)\.", prompt)
    if not framing or framing.group(1).strip() not in ALLOWED_FRAMINGS:
        failures.append("camera framing missing or not from the allowed "
                        "list (full-body / mid-shot / side profile / "
                        "top-down / 3/4 angle)")
    env = re.search(r"Environment: ([^.]+)\.", prompt)
    if not env or env.group(1).strip() not in ALLOWED_ENVIRONMENTS:
        failures.append("environment missing or not from the allowed list "
                        "(gym / home / outdoor / minimal digital workspace)")
    if "Lighting: soft neutral light with bold shading." not in prompt:
        failures.append("lighting line missing or changed")
    if ("Style: consistent vector cartoon aesthetic, flat colors, smooth "
            "highlights.") not in prompt:
        failures.append("style line missing or changed")
    return failures


# ---------------------------------------------------------------------------
# Stage 5 — animation prompts (optional)
# ---------------------------------------------------------------------------

def build_animation_prompt(scene_number, camera_type, action, environment,
                           angle, duration_s=6):
    """Stage 5 format: Camera: [type]. Action: [...]. Environment: [...].
    Camera Angle: [angle]. Duration: [5-6 seconds]."""
    return {
        "scene": scene_number,
        "prompt": (f"Camera: {camera_type}. Action: {action}. "
                   f"Environment: {environment}. Camera Angle: {angle}. "
                   f"Duration: {duration_s} seconds."),
    }


def validate_animation_prompt(built):
    """Stage 5 rules: all five slots present, camera type allowed,
    duration 5-6 s."""
    failures = []
    prompt = built["prompt"]
    for slot in ("Camera:", "Action:", "Environment:", "Camera Angle:",
                 "Duration:"):
        if slot not in prompt:
            failures.append(f"animation slot missing: {slot}")
    cam = re.search(r"Camera: ([^.]+)\.", prompt)
    if cam and cam.group(1).strip() not in ALLOWED_CAMERA_TYPES:
        failures.append(f"camera type '{cam.group(1).strip()}' not in the "
                        "allowed list")
    dur = re.search(r"Duration: (\d+) seconds", prompt)
    if not dur or not 5 <= int(dur.group(1)) <= 6:
        failures.append("animation duration must be 5-6 seconds")
    return failures


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def draw_workflow(path):
    """Figure 1: the six stages with their pause gates (Stage 6 flagged
    as not existing in the document)."""
    fig, ax = plt.subplots(figsize=(11.0, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(STAGES))
    ax.axis("off")
    ax.set_title("Faceless fitness video workflow — six stages, two pause "
                 "gates", fontsize=13, weight="bold")
    colors = ["#1f5c3d", "#1f3a5c", "#5c3a1f", "#7a1f2b", "#3a1f5c",
              "#999999"]
    for i, (num, name, note) in enumerate(STAGES):
        y = len(STAGES) - 1 - i
        ax.add_patch(plt.Rectangle((0.5, y + 0.15), 9.0, 0.7,
                                   facecolor=colors[i], edgecolor="none",
                                   alpha=0.9))
        ax.text(0.8, y + 0.5, f"STAGE {num} — {name.upper()}",
                color="white", fontsize=11, weight="bold", va="center")
        ax.text(6.6, y + 0.5, note, color="white", fontsize=10,
                va="center")
    ax.text(5, -0.4, "pause after Stage 1 (pick an idea) and after Stage 2 "
            "(approve the script) — never skip a gate",
            ha="center", fontsize=10, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def draw_scene_timing(path):
    """Figure 2: scene length 5-6 s and script length at 150 wpm."""
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6))
    ax = axes[0]
    ax.bar(["one scene", "too short", "too long"], [5.5, 4, 8],
           color=["#1f5c3d", "#b03a2e", "#b03a2e"], width=0.55)
    ax.axhspan(5, 6, color="#1f5c3d", alpha=0.12)
    ax.text(1.5, 5.5, "allowed: 5-6 s", fontsize=10, color="#1f5c3d",
            ha="center", va="center")
    ax.set_ylabel("seconds per scene")
    ax.set_title("Scene length — one idea, 5-6 seconds", fontsize=11,
                 weight="bold")
    ax.set_ylim(0, 9)
    ax = axes[1]
    ax.bar(["8 min video", "10 min video"], [1200, 1500],
           color=["#1f3a5c", "#7a1f2b"], width=0.5)
    for x, v in ((0, 1200), (1, 1500)):
        ax.text(x, v + 40, f"~{v} words", ha="center", fontsize=11,
                weight="bold")
    ax.set_ylabel("script words at 150 wpm")
    ax.set_title("Script length — 150 words per minute", fontsize=11,
                 weight="bold")
    ax.set_ylim(0, 1750)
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

    # Stage 1 — three ideas, all valid.
    ideas = [
        build_idea("Stop Doing Push-Ups Wrong (Do This Instead)",
                   "Your push-ups are building nothing — here is why.",
                   "beginners do push-ups for months with no visible "
                   "progress", "controversy + a fix people can try today"),
        build_idea("7 Days to Your First Pull-Up",
                   "Seven days from now you could do your first pull-up.",
                   "most men cannot do a single strict pull-up",
                   "a 7-day plan promises a measurable win"),
        build_idea("The 10-Minute Home Workout That Actually Works",
                   "No gym, no equipment, ten minutes — and it works.",
                   "no time and no gym membership stops people training",
                   "relatable constraint + a short daily habit"),
    ]
    for label, idea in (("idea 1", ideas[0]), ("idea 2", ideas[1]),
                        ("idea 3", ideas[2])):
        failures = validate_idea(idea)
        check(f"{label} passes Stage 1 rules", not failures,
              "; ".join(failures) or f"title {len(idea['title'])} chars")

    # Stage 2 — an 8-minute script in the six-part structure (~1200 words).
    filler = ("word " * 195).strip()
    script = build_script(8, [
        {"name": "Hook", "text": filler},
        {"name": "Value Promise", "text": filler},
        {"name": "Step-by-Step Content", "text": filler},
        {"name": "Common Mistakes", "text": filler},
        {"name": "7-Day Action Plan", "text": filler},
        {"name": "Call To Action", "text": filler},
    ])
    failures = validate_script(script)
    check("8-minute script passes Stage 2 rules", not failures,
          "; ".join(failures) or "six parts in order, ~1170 words")
    lo, hi = scene_count_for(8)
    check("8-minute video needs 80-96 scenes", lo == 80 and hi == 96,
          f"{lo}-{hi} scenes at 5-6 s each")

    # Stage 3 — three scenes, all 5-6 s.
    scenes = [
        build_scene(1, "Your push-ups are building nothing — here is why.",
                    "character faces the camera, arms crossed", 6),
        build_scene(2, "The mistake is in your elbows, not your chest.",
                    "character demonstrates elbow flare, side profile", 5),
        build_scene(3, "Do this instead: slow controlled push-ups.",
                    "character performs push-ups with a weighted backpack",
                    6),
    ]
    for scene in scenes:
        failures = validate_scene(scene)
        check(f"scene {scene['number']} passes Stage 3 rules",
              not failures, "; ".join(failures)
              or f"{scene['duration_s']} s, one idea")

    # Stage 4 — image prompts from the fixed base (scene 3 = the doc's
    # own example).
    img1 = build_image_prompt(1, "standing with arms crossed, facing the "
                              "camera", "home", "full-body")
    img2 = build_image_prompt(2, "demonstrating elbow flare during a "
                              "push-up", "gym", "side profile")
    img3 = build_image_prompt(3, "performing push-ups with a weighted "
                              "backpack", "gym", "3/4 angle")
    for label, built in (("image 1", img1), ("image 2", img2),
                         ("image 3", img3)):
        failures = validate_image_prompt(built)
        check(f"{label} passes Stage 4 rules", not failures,
              "; ".join(failures) or "base verbatim, framing + environment "
              "allowed")
    check("base character identical in all three image prompts",
          img1["prompt"].count(BASE_CHARACTER) == 1
          and img2["prompt"].count(BASE_CHARACTER) == 1
          and img3["prompt"].count(BASE_CHARACTER) == 1,
          "one verbatim base per prompt")

    # Stage 5 — animation prompts, five slots each.
    anim3 = build_animation_prompt(3, "dolly in",
                                   "character performs controlled push-ups",
                                   "minimal gradient background with gym "
                                   "floor shadow", "3/4 side", 6)
    failures = validate_animation_prompt(anim3)
    check("animation prompt passes Stage 5 rules", not failures,
          "; ".join(failures) or "five slots, 6 seconds")

    # Rejections — each broken artefact must fail with a named reason.
    broken = []

    long_title = build_idea("A" * 85, "hook", "pain", "reason")
    broken.append(("title over 80 chars rejected",
                   validate_idea(long_title)))

    bad_script = build_script(8, [
        {"name": "Hook", "text": filler},
        {"name": "Value Promise", "text": filler},
        {"name": "Step-by-Step Content", "text": filler},
        {"name": "Common Mistakes", "text": filler},
        {"name": "Call To Action", "text": filler},
    ])
    broken.append(("script missing 7-Day Action Plan rejected",
                   validate_script(bad_script)))

    long_scene = build_scene(9, "narration", "visual", 12)
    broken.append(("12-second scene rejected",
                   validate_scene(long_scene)))

    changed_base = build_image_prompt(4, "doing squats", "gym", "full-body")
    changed_base["prompt"] = changed_base["prompt"].replace(
        "bright orange", "bright blue")
    broken.append(("changed character base rejected",
                   validate_image_prompt(changed_base)))

    bad_framing = build_image_prompt(5, "doing squats", "gym", "full-body")
    bad_framing["prompt"] = bad_framing["prompt"].replace(
        "Camera framing: full-body.", "Camera framing: bird's eye.")
    broken.append(("unlisted camera framing rejected",
                   validate_image_prompt(bad_framing)))

    no_duration = build_animation_prompt(3, "dolly in", "push-ups",
                                         "gym floor shadow", "3/4 side", 6)
    no_duration["prompt"] = no_duration["prompt"].replace(
        " Duration: 6 seconds.", "")
    broken.append(("animation prompt without duration rejected",
                   validate_animation_prompt(no_duration)))

    for name, failures in broken:
        check(name, len(failures) > 0, "; ".join(failures[:2]))

    # Figures.
    fig1 = draw_workflow(os.path.join(HERE, "workflow_stages.png"))
    fig2 = draw_scene_timing(os.path.join(HERE, "scene_timing.png"))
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
