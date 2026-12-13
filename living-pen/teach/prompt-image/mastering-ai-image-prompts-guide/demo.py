#!/usr/bin/env python3
"""Demo: Mastering AI Image Prompts Guide (LetsEnhance 2024) — lesson demo.

Builds image prompts from the canonical three parts (subject -> description ->
style), validates them against the lesson rules, and draws the two figures:
  1. prompt_length_ladder.png — the short/medium/long length ladder.
  2. platform_routing.png — which platform fits which prompt style.

Run: teach/.venv-demos/bin/python mastering-ai-image-prompts/demo.py
Exit 0 + "ALL CHECKS PASSED" on success.
"""

import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Rule 2: abstract concepts must never be the subject -------------------
ABSTRACT_CONCEPTS = {
    "love", "hate", "justice", "infinity", "joy", "freedom", "truth",
    "الحب", "العدالة", "اللانهاية", "الفرح", "الحرية",
}

# --- Rule 27: upscaler choice by image type -------------------------------
UPSCALERS = {
    "photo": "Smart Enhance",
    "illustration": "Digital Art",
    "text": "Image with Text",
    "old_photo": "Old Photo",
    "creative": "Magic",
}

# --- Rule 12/21: platform features -----------------------------------------
VALID_AR = {"1:1", "16:9", "9:16", "4:5", "3:4", "2:3", "3:2", "4:3", "5:4"}
FLUX_TOKEN_CEILING = 500
CAMERA_JARGON = {"f/1.4", "f/2.8", "shallow depth of field", "f-stop", "ISO 320"}


def build_prompt(subject, description, style, platform="midjourney",
                 aspect_ratio=None, negative=None):
    """Build a prompt in canonical order: subject, description, style.

    Rule 1: three parts in fixed order. Rule 2: subject must be concrete.
    Rule 6: natural language, not a keyword list.
    """
    if not subject or not subject.strip():
        raise ValueError("subject is required (Rule 1: three parts)")
    if subject.strip().lower() in ABSTRACT_CONCEPTS:
        raise ValueError(f"abstract subject rejected: {subject!r} (Rule 2)")
    if not description or not description.strip():
        raise ValueError("description is required (Rule 1: three parts)")
    if not style or not style.strip():
        raise ValueError("style is required (Rule 1: three parts)")
    text = f"{subject.strip()}, {description.strip()}, {style.strip()}"
    if platform == "midjourney" and aspect_ratio:
        if aspect_ratio not in VALID_AR:
            raise ValueError(f"invalid --ar {aspect_ratio!r} (Rule 12)")
        text += f" --ar {aspect_ratio}"
    if platform == "stable_diffusion" and negative:
        # Rule 10: the negative prompt is separate, never inside the text.
        if negative.strip() in text:
            raise ValueError("negative prompt must be separate (Rule 10)")
    return text


def length_band(prompt):
    """Rule 7: classify the prompt into the length ladder."""
    words = len(prompt.split())
    if words < 10:
        return "too-short"
    if words <= 20:
        return "short"
    if words <= 50:
        return "medium"
    return "long"


def is_keyword_list(prompt):
    """Rule 6: a keyword list has no complete sentence (no verb phrase)."""
    verbs = re.findall(
        r"\b(exploring|stalking|reading|standing|flying|drinking|weaving|"
        r"pierce|navigate|casting|standing|running|digging|flowing|"
        r"filters|stands|walks|looks|sits|perched)\b",
        prompt, flags=re.IGNORECASE)
    return len(verbs) == 0 and "," in prompt


def validate_prompt(prompt, platform):
    """Rule 12/21/31: platform-feature validation. Returns list of issues."""
    issues = []
    if is_keyword_list(prompt):
        issues.append("keyword list without a sentence (Rule 6)")
    if "--ar" in prompt and platform != "midjourney":
        issues.append("--ar used on a non-Midjourney platform (Rule 12)")
    if platform == "flux" and len(prompt.split()) > FLUX_TOKEN_CEILING:
        issues.append("over Flux 500-token ceiling (Rule 21)")
    if platform == "letsenhance":
        for jargon in CAMERA_JARGON:
            if jargon.lower() in prompt.lower():
                issues.append(f"camera jargon {jargon!r} ignored on LetsEnhance (Rule 31)")
    if re.search(r"\b(no|don't|do not|without)\b", prompt, flags=re.IGNORECASE):
        issues.append("negation inside the prompt text — move it to the negative prompt (Rule 10)")
    return issues


def choose_upscaler(image_type):
    """Rule 27: pick the upscaler by image type."""
    if image_type not in UPSCALERS:
        raise ValueError(f"unknown image type {image_type!r}")
    return UPSCALERS[image_type]


def draw_length_ladder(path):
    """Figure 1: the short/medium/long ladder with the lesson's own examples."""
    labels = ["Short\nband 10-20 words\n(6-word example)", "Medium\nband 30-50 words\n(30-word example)",
              "Long\nband 50+ words\n(78-word example)"]
    counts = [6, 30, 78]  # cyberpunk city examples from the guide
    colors = ["#7fb069", "#f4a259", "#bc4b51"]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(labels, counts, color=colors, width=0.55)
    for bar, n in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                f"{n} words", ha="center", fontsize=11)
    ax.set_ylabel("Words in the cyberpunk-city example")
    ax.set_title("Prompt length ladder (Rule 7)")
    ax.set_ylim(0, 90)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_platform_routing(path):
    """Figure 2: platform routing matrix (Rule 12)."""
    platforms = ["Midjourney", "Stable Diffusion", "DALL-E", "Flux", "LetsEnhance"]
    features = ["Natural\nlanguage", "Long prompts", "Negative\nprompt", "--ar ratio",
                "Text in\nimage", "500-token\nceiling"]
    # 1 = strength / supported, 0.5 = partial, 0 = not the platform's way
    grid = [
        [1, 0.5, 0, 1, 0, 0],
        [1, 1, 1, 0, 0, 0],
        [1, 0.5, 0, 0, 1, 0],
        [1, 1, 0, 0, 0, 1],
        [1, 1, 0, 0, 0, 0],
    ]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(grid, cmap="YlGn", vmin=0, vmax=1)
    ax.set_xticks(range(len(features)))
    ax.set_xticklabels(features, fontsize=10)
    ax.set_yticks(range(len(platforms)))
    ax.set_yticklabels(platforms, fontsize=10)
    for i in range(len(platforms)):
        for j in range(len(features)):
            mark = {1: "yes", 0.5: "partly", 0: "no"}[grid[i][j]]
            ax.text(j, i, mark, ha="center", va="center", fontsize=10)
    ax.set_title("Platform routing: which platform fits which prompt style (Rule 12)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            raise SystemExit(1)

    # --- Build three prompts in canonical order (Rule 1) -------------------
    fox = build_prompt(
        "A curious red fox",
        "exploring a misty autumn forest at dawn, golden sunlight filtering "
        "through colorful leaves, breath visible in the cool air",
        "photorealistic, cinematic lighting",
        platform="midjourney", aspect_ratio="16:9")
    check("fox prompt built in canonical order", fox.startswith("A curious red fox"))
    check("fox prompt length band is medium", length_band(fox) == "medium")

    tiger = build_prompt(
        "A majestic Bengal tiger with vibrant orange fur and black stripes",
        "stalking through a lush tropical rainforest, dappled sunlight "
        "filtering through the canopy, a sense of tension and anticipation",
        "photorealistic, positioned in the lower left third, gazing right",
        platform="stable_diffusion",
        negative="blurry, low quality, distorted proportions")
    check("tiger prompt built with separate negative", "--ar" not in tiger)
    check("tiger prompt length band is medium", length_band(tiger) == "medium")

    city = build_prompt(
        "A sprawling cyberpunk cityscape",
        "massive skyscrapers pierce the smog-filled sky, neon-lit marketplaces "
        "below, flying cars and delivery drones zip between buildings, hovering "
        "advertisements cast their glow on the rain-slicked streets, a group "
        "of diverse characters in futuristic attire stand on a rooftop "
        "overlooking the chaotic beauty of the city",
        "cinematic, neon blues and pinks, rain-slicked streets",
        platform="flux")
    check("city prompt length band is long", length_band(city) == "long")

    # --- Rule 2: abstract subject rejected ----------------------------------
    try:
        build_prompt("love", "in a forest", "photorealistic")
        check("abstract subject rejected", False)
    except ValueError:
        check("abstract subject rejected", True)

    # --- Rule 6: keyword list detected --------------------------------------
    check("keyword list detected",
          is_keyword_list("Fox, forest, autumn, misty, sunlight, 8k, best quality"))
    check("natural sentence is not a keyword list",
          not is_keyword_list(fox))

    # --- Rule 12: platform features -----------------------------------------
    check("invalid --ar rejected", (lambda: (
        _raises(lambda: build_prompt("A fox", "in a forest", "photo",
                                     platform="midjourney", aspect_ratio="21:9"))))())
    issues = validate_prompt("A fox, forest, autumn, misty, sunlight",
                             "midjourney")
    check("keyword-list prompt flagged", any("keyword list" in i for i in issues))
    issues = validate_prompt("A bulldog on a beach " + "word " * 600, "flux")
    check("Flux 500-token ceiling flagged",
          any("500-token" in i for i in issues))
    issues = validate_prompt("A portrait, shallow depth of field, f/1.4",
                             "letsenhance")
    check("camera jargon flagged on LetsEnhance",
          any("jargon" in i for i in issues))
    issues = validate_prompt("A cat without any shadow in the room", "midjourney")
    check("negation inside prompt flagged",
          any("negation" in i for i in issues))
    check("clean prompt has no issues", validate_prompt(fox, "midjourney") == [])

    # --- Rule 27: upscaler choice -------------------------------------------
    check("upscaler for photo is Smart Enhance",
          choose_upscaler("photo") == "Smart Enhance")
    check("upscaler for text image is Image with Text",
          choose_upscaler("text") == "Image with Text")
    check("upscaler for old photo is Old Photo",
          choose_upscaler("old_photo") == "Old Photo")

    # --- Figures -------------------------------------------------------------
    fig1 = os.path.join(HERE, "prompt_length_ladder.png")
    fig2 = os.path.join(HERE, "platform_routing.png")
    draw_length_ladder(fig1)
    draw_platform_routing(fig2)
    check("figures written",
          os.path.exists(fig1) and os.path.exists(fig2)
          and os.path.getsize(fig1) > 1000 and os.path.getsize(fig2) > 1000)

    print(f"\nCHECKS: {len(checks)} passed, 0 failed")
    print("ALL CHECKS PASSED")
    return 0


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    sys.exit(main())
