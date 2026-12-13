"""Demo for the Leonardo AI Prompt Examples Guide lesson.

Builds Leonardo prompts in the two modes the guide's examples use
(keyword-stack vs descriptive paragraph), validates them against the
rules induced from the examples, and rejects the guide's own bad
habits: Midjourney parameters, living-artist style names, trademarked
characters, and negation inside the main text.

Run: teach/.venv-demos/bin/python demo.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Living artists whose names appear as style references in the guide.
# Sample list from the document itself, not an exhaustive registry.
LIVING_ARTISTS = [
    "takashi murakami", "jamie hewlett", "ian davenport",
    "boris vallejo", "alex ross", "ivan reis", "sana takeda",
    "erin hanson", "donato giancola", "pascal campion",
    "shepard fairey", "josh agle", "brandon woelfel",
    "goro fujita", "yoshiyuki tomino", "koge donbo",
    "oliver jeffers", "guillermo del toro", "alfio presotto",
    "christophe vacher", "kinuko y. craft", "igor zenin",
    "tj drysdale",
]

TRADEMARKED = ["pikachu", "eevee", "green lantern", "bowser",
               "barong", "gursky"]
NEGATIONS = ["no ", "don't", "do not", "without ", "never ", "not "]
MOODS = ["serene", "playful", "melancholic", "mysterious", "joyful",
         "tranquil", "dramatic"]


def build_stack_prompt(subject, image_type, style, camera, rendering,
                       background, mood, negative=""):
    """Build a keyword-stack Leonardo prompt in the legal slot order."""
    parts = [subject.strip(), image_type.strip(), style.strip(),
             camera.strip(), rendering.strip(), background.strip(),
             mood.strip()]
    return {"mode": "stack",
            "text": ", ".join(p for p in parts if p),
            "negative": negative.strip()}


def build_paragraph_prompt(setting, subject, lighting, mood,
                           negative=""):
    """Build a descriptive-paragraph Leonardo prompt in scene order."""
    sentences = [s.strip() for s in
                 [setting, subject, lighting, mood] if s.strip()]
    return {"mode": "paragraph",
            "text": " ".join(sentences),
            "negative": negative.strip()}


def validate_prompt(prompt):
    """Return a list of violations; empty means the prompt is valid."""
    errors = []
    text = prompt["text"]
    low = text.lower()
    if "--" in text or "::" in text:
        errors.append("midjourney parameters (--ar/--v/::) in text")
    for artist in LIVING_ARTISTS:
        if artist in low:
            errors.append("living artist as style: %s" % artist)
            break
    for name in TRADEMARKED:
        if name in low:
            errors.append("trademarked subject: %s" % name)
            break
    for neg in NEGATIONS:
        if neg in low:
            errors.append("negation inside main text: '%s'" % neg.strip())
            break
    if prompt["mode"] == "stack":
        slots = [s.strip() for s in text.split(",")]
        if not slots or not slots[0]:
            errors.append("empty subject slot")
        if len(slots) < 5:
            errors.append("stack prompt needs >=5 slots, got %d"
                          % len(slots))
        tail = slots[-1].lower() if slots else ""
        render_keys = ["8k", "16k", "32k", "4k", "uhd", "hdr", "octane",
                       "unreal", "cinematic"]
        # Render keywords must sit in the tail half of the prompt, not
        # at the front; slots themselves may contain commas, so measure
        # by character position instead of splitting on commas.
        last_pos = max((low.rfind(k) for k in render_keys), default=-1)
        if last_pos < 0 or last_pos < len(low) // 2:
            errors.append("no render tail in second half of prompt")
    if prompt["mode"] == "paragraph":
        if text.count(".") < 3:
            errors.append("paragraph needs >=3 sentences")
    # One mood only — counted in the mood slot alone (the last comma
    # segment for stacks, the last sentence for paragraphs), because a
    # style word like "playful" is not the mood slot.
    if prompt["mode"] == "stack":
        mood_slot = text.rsplit(",", 1)[-1].lower()
    else:
        mood_slot = text.rsplit(".", 1)[-2].lower() if text.count(".") else ""
    moods = [m for m in MOODS if m in mood_slot]
    if len(moods) > 1:
        errors.append("two moods in one prompt: %s" % moods)
    if "background" not in low and prompt["mode"] == "stack":
        errors.append("no background named")
    return errors


def figure_two_modes(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(12, 5.2))
    fig.suptitle("Leonardo example prompts — two modes, two legal orders",
                 fontsize=13, fontweight="bold")
    stack = ["1 Subject", "2 Image Type", "3 Style", "4 Camera",
             "5 Render tail", "6 Background"]
    colors = ["#7b2d26", "#a4442c", "#c97b2d", "#e0a458", "#f2d5a0",
              "#d9c7a7"]
    ax = axes[0]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title("A — keyword stack (comma-separated slots)", fontsize=11)
    for i, (label, color) in enumerate(zip(stack, colors)):
        x = 0.2 + i * 1.95
        ax.add_patch(plt.Rectangle((x, 0.4), 1.75, 0.8,
                                   facecolor=color, edgecolor="black"))
        ax.text(x + 0.875, 0.8, label, ha="center", va="center",
                fontsize=9, fontweight="bold", color="white")
    para = ["1 Setting", "2 Subject", "3 Light + color", "4 Mood"]
    ax = axes[1]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title("B — descriptive paragraph (sentences in scene order)",
                 fontsize=11)
    for i, (label, color) in enumerate(zip(para, colors)):
        x = 0.4 + i * 2.9
        ax.add_patch(plt.Rectangle((x, 0.4), 2.6, 0.8,
                                   facecolor=color, edgecolor="black"))
        ax.text(x + 1.3, 0.8, label, ha="center", va="center",
                fontsize=9, fontweight="bold", color="white")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def figure_example_anatomy(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    slots = [("Subject", "a tiny lion with\ndaisy-petal mane"),
             ("Medium", "macro photography"),
             ("Style", "surreal, playful"),
             ("Camera", "macro lens,\nfocus on head"),
             ("Render tail", "ultra-sharp,\n8K, bokeh"),
             ("Background", "soft blue\nbackground")]
    colors = ["#7b2d26", "#a4442c", "#c97b2d", "#e0a458", "#f2d5a0",
              "#d9c7a7"]
    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.set_title("Anatomy of one stack example — slots in legal order",
                 fontsize=13, fontweight="bold")
    for i, ((label, value), color) in enumerate(zip(slots, colors)):
        x = 0.2 + i * 1.95
        ax.add_patch(plt.Rectangle((x, 1.6), 1.75, 1.6,
                                   facecolor=color, edgecolor="black"))
        ax.text(x + 0.875, 2.8, label, ha="center", va="center",
                fontsize=10, fontweight="bold", color="white")
        ax.text(x + 0.875, 1.0, value, ha="center", va="top",
                fontsize=8.5)
        if i < 5:
            ax.annotate("", xy=(x + 1.95, 2.4), xytext=(x + 1.75, 2.4),
                        arrowprops=dict(arrowstyle="->", lw=2))
    ax.text(6.0, 0.35, "subject first — render tail last, background named",
            ha="center", fontsize=10, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def main():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))

    # 1. Full stack prompt passes.
    p1 = build_stack_prompt(
        "a tiny lion with orange daisy petals for his mane",
        "macro photography", "surreal, playful",
        "macro lens, focus on the lion's head",
        "ultra-sharp, high-definition, 8K, bokeh",
        "soft blue background", "joyful",
        negative="no text, no extra limbs")
    check("full stack prompt valid", validate_prompt(p1) == [])

    # 2. Descriptive paragraph passes.
    p2 = build_paragraph_prompt(
        "A small harbor town seen from above at dusk.",
        "A fishing boat rocks gently on calm water, gulls circling.",
        "The light is natural and cool, lamps just lit along the quay.",
        "The mood is serene, a sight to behold.",
        negative="no text")
    check("descriptive paragraph valid", validate_prompt(p2) == [])

    # 3. Midjourney --ar rejected.
    p3 = build_stack_prompt(
        "a wolf with a crown on the plains", "pop art painting",
        "colorful", "wide angle", "8K", "open sky background",
        "dramatic")
    p3["text"] += " --ar 16:9"
    check("midjourney --ar rejected",
          any("midjourney" in e for e in validate_prompt(p3)))

    # 4. Midjourney --V rejected.
    p4 = dict(p3)
    p4["text"] = p3["text"].replace(" --ar 16:9", "") + " --V 4"
    check("midjourney --V rejected",
          any("midjourney" in e for e in validate_prompt(p4)))

    # 5. Living-artist style rejected.
    p5 = build_stack_prompt(
        "a robot looking at its reflection in a puddle",
        "digital painting", "in the style of Takashi Murakami",
        "wide angle", "8K, cinematic lighting",
        "wet forest background", "mysterious")
    check("living-artist style rejected",
          any("living artist" in e for e in validate_prompt(p5)))

    # 6. Trademarked subject rejected.
    p6 = build_stack_prompt(
        "ultra realistic pikachu standing on a rug",
        "photography", "realistic", "50mm, full body",
        "8K, ultra hd", "white background", "joyful")
    check("trademarked subject rejected",
          any("trademarked" in e for e in validate_prompt(p6)))

    # 7. Negation inside main text rejected.
    p7 = build_stack_prompt(
        "a travel poster of a castle, no text",
        "flat vector art", "pastel colors", "wide angle",
        "8K", "clean background", "serene")
    check("negation inside main text rejected",
          any("negation" in e for e in validate_prompt(p7)))

    # 8. Same prompt fixed: negation moved to the negative field.
    p8 = build_stack_prompt(
        "a travel poster of a castle",
        "flat vector art", "pastel colors", "wide angle",
        "8K", "clean background", "serene",
        negative="no text")
    check("negation moved to negative field passes",
          validate_prompt(p8) == [])

    # 9. Coloring-page prompt leads with its medium.
    p9 = build_stack_prompt(
        "coloring page, a dragon head and neck",
        "outline illustration", "fantasy", "close up",
        "clean line work, 4K", "white background for printing",
        "playful", negative="no shading, no color")
    check("coloring-page prompt leads with medium",
          p9["text"].startswith("coloring page")
          and validate_prompt(p9) == [])

    # 10. T-shirt prompt leads with its medium.
    p10 = build_stack_prompt(
        "t-shirt design, a retro jeep, off-road theme",
        "2D vector art", "flat colors", "front view",
        "clean vector, 4K", "plain background", "joyful",
        negative="no mockup, no shirt")
    check("t-shirt prompt leads with medium",
          p10["text"].startswith("t-shirt design")
          and validate_prompt(p10) == [])

    # 11. Two moods rejected.
    p11 = build_stack_prompt(
        "a quiet lake at dawn", "landscape photography",
        "realistic", "wide angle", "8K, hdr",
        "misty background", "serene and dramatic")
    check("two moods rejected",
          any("two moods" in e for e in validate_prompt(p11)))

    # 12. Background missing rejected.
    p12 = build_stack_prompt(
        "a cute ghost riding a bicycle", "illustration",
        "whimsical", "front view", "8K", "", "playful")
    check("missing background rejected",
          any("background" in e for e in validate_prompt(p12)))

    # 13. Paragraph with too few sentences rejected.
    p13 = build_paragraph_prompt(
        "A harbor at dusk.", "A boat rocks.", "", "")
    check("short paragraph rejected",
          any("sentences" in e for e in validate_prompt(p13)))

    # 14. Three example prompts built and validated.
    built = [p1, p2, p8]
    check("three example prompts built, all valid",
          len(built) == 3 and all(validate_prompt(p) == []
                                  for p in built))

    # 15. Figures.
    f1 = figure_two_modes(os.path.join(HERE, "two_modes.png"))
    f2 = figure_example_anatomy(os.path.join(HERE,
                                             "example_anatomy.png"))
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
