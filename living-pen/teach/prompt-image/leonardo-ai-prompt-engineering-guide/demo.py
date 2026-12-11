"""Demo for the Leonardo AI Prompt Engineering Guide lesson.

Builds Leonardo prompts with the five-slot legal formula
(subject -> image type -> image style -> camera viewpoint ->
additional rendering details), validates them, and keeps all
negation in a separate negative field.

Run: teach/.venv-demos/bin/python demo.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

TEXTURES = ["rough", "smooth", "feathery", "polished", "matte",
            "scaly", "velvet", "metallic", "glossy"]
LIGHTINGS = ["dramatic", "volumetric", "cinematic", "studio",
             "neon", "chiaroscuro", "bioluminescent", "spotlight",
             "rim light", "backlit", "mood lighting"]
MOODS = ["awe", "serenity", "thrill", "nostalgia", "wonder",
         "mystery", "joy"]
NEGATIONS = ["no ", "don't", "do not", "without ", "never ", "not "]


def build_leonardo_prompt(subject, image_type, style, camera,
                          rendering, texture, lighting, mood):
    """Build a Leonardo prompt in the legal five-slot order."""
    parts = [
        subject.strip(),
        image_type.strip(),
        style.strip(),
        camera.strip(),
        rendering.strip(),
    ]
    text = ", ".join(p for p in parts if p)
    return {
        "text": text,
        "texture": texture,
        "lighting": lighting,
        "mood": mood,
    }


def build_negative_field(*terms):
    """Negative prompt lives in its own field, never in main text."""
    return ", ".join(t.strip() for t in terms if t.strip())


def validate_prompt(prompt):
    """Return a list of violations; empty list means the prompt passes."""
    problems = []
    text = prompt["text"]
    slots = [s.strip() for s in text.split(",")]
    if len(slots) < 5:
        problems.append("missing slot: need 5 slots, got %d" % len(slots))
    first = slots[0].lower() if slots else ""
    if any(first == lg or first.startswith(lg + " ")
           for lg in LIGHTINGS):
        problems.append("subject not first: prompt starts with lighting")
    low = text.lower()
    for neg in NEGATIONS:
        if neg in low:
            problems.append("negation inside main text: %r" % neg.strip())
            break
    if prompt.get("texture", "").lower() not in TEXTURES:
        problems.append("texture not named from the guide list")
    if prompt.get("lighting", "").lower() not in LIGHTINGS:
        problems.append("lighting not named from the guide list")
    if prompt.get("mood", "").lower() not in MOODS:
        problems.append("mood not named")
    return problems


def figure_formula_slots(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    slots = ["1 Subject", "2 Image Type", "3 Image Style",
             "4 Camera View", "5 Rendering Details"]
    colors = ["#7b2d26", "#a4442c", "#c97b2d", "#e0a458", "#f2d5a0"]
    fig, ax = plt.subplots(figsize=(13, 4.2))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("Leonardo prompt formula — five slots in legal order",
                 fontsize=14, fontweight="bold")
    for i, (label, color) in enumerate(zip(slots, colors)):
        x = 0.4 + i * 2.5
        ax.add_patch(plt.Rectangle((x, 1.2), 2.2, 1.6,
                                   facecolor=color, edgecolor="black"))
        ax.text(x + 1.1, 2.0, label, ha="center", va="center",
                fontsize=11, fontweight="bold", color="white")
        if i < 4:
            ax.annotate("", xy=(x + 2.5, 2.0), xytext=(x + 2.2, 2.0),
                        arrowprops=dict(arrowstyle="->", lw=2))
    ax.text(6.5, 0.6, "subject first — most important element always leads",
            ha="center", fontsize=11, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def figure_negative_field(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cats = ["Anatomy\ndefects", "Quality\ndefects", "Composition\ndefects",
            "Color\ndefects"]
    counts = [14, 9, 6, 5]
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.bar(cats, counts, color=["#7b2d26", "#a4442c",
                                       "#c97b2d", "#e0a458"],
                  edgecolor="black")
    ax.set_ylabel("terms in the guide's negative list")
    ax.set_title("Negative field — defect terms by category "
                 "(34 terms total, separate field only)")
    for bar, n in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, n + 0.4, str(n),
                ha="center", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 17)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)

    # 1. A complete five-slot prompt passes.
    p1 = build_leonardo_prompt(
        "a vibrant flower glowing under moonlight in a serene garden",
        "oil painting", "impressionism",
        "wide-angle perspective",
        "soft moonlight, highly detailed, sharp focus",
        "smooth", "bioluminescent", "serenity")
    check("complete five-slot prompt passes",
          validate_prompt(p1) == [])

    # 2. Prompt starting with lighting (subject not first) is rejected.
    p2 = build_leonardo_prompt(
        "dramatic lighting", "oil painting", "impressionism",
        "wide-angle perspective", "soft moonlight",
        "smooth", "dramatic", "awe")
    check("lighting-first prompt is rejected",
          any("subject not first" in pr for pr in validate_prompt(p2)))

    # 3. Negation inside main text is rejected.
    p3 = build_leonardo_prompt(
        "a tranquil lakeside at dawn with no greenery",
        "landscape photography", "realism",
        "eye-level view", "soft dawn light",
        "smooth", "cinematic", "serenity")
    check("negation inside main text is rejected",
          any("negation" in pr for pr in validate_prompt(p3)))

    # 4. Negation moved to the negative field passes.
    neg = build_negative_field("no greenery", "blurry parts",
                               "extra fingers")
    p4 = build_leonardo_prompt(
        "a tranquil lakeside at dawn",
        "landscape photography", "realism",
        "eye-level view", "soft dawn light",
        "smooth", "cinematic", "serenity")
    check("negative field holds the negation, main text clean",
          validate_prompt(p4) == [] and "greenery" in neg)

    # 5. Missing texture is rejected.
    p5 = dict(p1)
    p5["texture"] = "sparkly-unknown"
    check("unknown texture is rejected",
          any("texture" in pr for pr in validate_prompt(p5)))

    # 6. Missing named lighting is rejected.
    p6 = dict(p1)
    p6["lighting"] = "nice light"
    check("unnamed lighting is rejected",
          any("lighting" in pr for pr in validate_prompt(p6)))

    # 7. Missing mood is rejected.
    p7 = dict(p1)
    p7["mood"] = ""
    check("missing mood is rejected",
          any("mood" in pr for pr in validate_prompt(p7)))

    # 8. Missing slot is rejected.
    p8 = build_leonardo_prompt(
        "a rose", "photography", "", "", "",
        "velvet", "golden hour", "wonder")
    check("fewer than five slots is rejected",
          any("missing slot" in pr for pr in validate_prompt(p8)))

    # 9. T-shirt prompt starts with its medium.
    p9 = build_leonardo_prompt(
        "T-shirt design featuring a futuristic cityscape",
        "vector art", "neon cyberpunk",
        "front view", "illuminated with neon lights",
        "glossy", "neon", "thrill")
    check("t-shirt prompt leads with its medium",
          p9["text"].startswith("T-shirt design featuring")
          and validate_prompt(p9) == [])

    # 10. Coloring-book prompt starts with line art.
    p10 = build_leonardo_prompt(
        "intricate line art for a coloring book, a mystical forest",
        "outline illustration", "fantasy",
        "wide view", "complex patterns, elaborate details",
        "matte", "studio", "wonder")
    check("coloring-book prompt leads with line art",
          "line art" in p10["text"] and validate_prompt(p10) == [])

    # 11. Three example prompts built and validated.
    built = [p1, p9, p10]
    check("three example prompts built, all valid",
          len(built) == 3 and all(validate_prompt(p) == []
                                  for p in built))

    # 12. Figures.
    f1 = figure_formula_slots(os.path.join(HERE, "formula_slots.png"))
    f2 = figure_negative_field(os.path.join(HERE, "negative_field.png"))
    check("figures written",
          os.path.exists(f1) and os.path.exists(f2))

    failed = [n for n, ok in checks if not ok]
    print("CHECKS: %d passed, %d failed" % (len(checks) - len(failed),
                                            len(failed)))
    if failed:
        print("FAILED:", failed)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
