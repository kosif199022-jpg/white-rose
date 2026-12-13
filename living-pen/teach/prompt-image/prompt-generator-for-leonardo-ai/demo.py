"""Demo for the Prompt Generator for Leonardo AI lesson.

Builds Leonardo prompts in the two legal structures from Scribd doc
729630363 (photorealistic: subject first; artistic: image type
first), validates them (braces, tech at the end, one weight only,
no 'real' words for unreal concepts, photo variant with a named lens
and no artist), and formats three variants per keyword as separate
vbnet code blocks separated by two blank lines.

Run: teach/.venv-demos/bin/python demo.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

SHOT_TYPES = ["long shot", "close-up", "POV", "medium shot",
              "extreme close-up", "panoramic"]
LENSES = ["35mm", "70mm", "135mm", "300mm", "800mm",
          "short telephoto", "super telephoto", "medium telephoto",
          "macro", "wide angle", "fish-eye"]
VIEWS = ["front", "side", "back", "high angle", "low angle", "overhead"]
LIGHTINGS = ["studio lighting", "soft light", "neon lighting",
             "purple neon lighting", "ambient light", "ring light",
             "volumetric light", "natural light", "sun light",
             "sunrays", "nostalgic lighting"]
COLORS = ["fantasy vivid colors", "vivid colors", "bright colors",
          "sepia", "dark colors", "pastel colors", "monochromatic",
          "black & white", "color splash"]
RENDERS = ["Octane render", "cinematic", "low poly",
           "isometric assets", "Unreal Engine", "Unity Engine",
           "quantum wavetracing", "polarizing filter"]
IMAGE_TYPES = ["digital illustration", "comic book cover",
               "photograph", "sketch"]
ART_STYLES = ["steampunk", "surrealism", "abstract expressionism"]
REAL_WORDS = ["real", "realistic", "photo", "photograph"]

PHOTO_SLOTS = ["subject", "image_type", "styles", "inspirations",
               "camera", "shot", "render"]
ARTISTIC_SLOTS = ["image_type", "subject", "styles", "inspirations",
                  "camera", "shot", "render"]


def build_prompt(kind, subject, image_type, styles, inspirations,
                 camera, shot, render, weight=None):
    """Build a Leonardo prompt in the legal slot order for its kind.

    kind: 'photorealistic' (subject first) or 'artistic' (type first).
    subject must carry its key details inside curly braces {}.
    """
    slots = {
        "subject": subject.strip(),
        "image_type": image_type.strip(),
        "styles": ", ".join(styles),
        "inspirations": ", ".join(inspirations),
        "camera": camera.strip(),
        "shot": shot.strip(),
        "render": render.strip(),
    }
    order = PHOTO_SLOTS if kind == "photorealistic" else ARTISTIC_SLOTS
    text = ", ".join(slots[s] for s in order if slots[s])
    if weight:
        text = text.replace(weight, "(((%s)))" % weight, 1)
    return {"kind": kind, "text": text, "weight": weight}


def validate_prompt(prompt, concept_real=True):
    """Return a list of violations; empty list means the prompt passes."""
    problems = []
    text = prompt["text"]
    low = text.lower()
    # (a) slot order: subject first for photorealistic, type first for artistic.
    slots = [s.strip() for s in text.split(",")]
    first = slots[0].lower() if slots else ""
    if prompt["kind"] in ("photorealistic", "photo"):
        if any(first == t.lower() for t in IMAGE_TYPES):
            problems.append("photorealistic prompt starts with image type")
    elif prompt["kind"] == "artistic":
        if not any(first == t.lower() for t in IMAGE_TYPES):
            problems.append("artistic prompt must start with image type")
    # (b) subject/action details inside curly braces.
    if "{" not in text or "}" not in text:
        problems.append("subject/action details missing curly braces {}")
    elif text.count("{") != text.count("}"):
        problems.append("unbalanced curly braces")
    # (c) tech (lighting/render) at the end, not the start.
    tech_words = [w.lower() for w in LIGHTINGS + RENDERS]
    if any(first.startswith(w) for w in tech_words):
        problems.append("prompt starts with lighting/render, not subject/type")
    # (d) weight ((( ))) on at most one keyword.
    weights = re.findall(r"\(\(\(([^)]+)\)\)\)", text)
    if len(weights) > 1:
        problems.append("more than one weighted keyword: %s" % weights)
    # (e) unreal concepts never called real / realistic / photo.
    if not concept_real:
        for w in REAL_WORDS:
            if re.search(r"\b%s\b" % re.escape(w), low):
                problems.append("unreal concept called %r" % w)
                break
    # (f) photo variant: named lens, no artist.
    if prompt["kind"] == "photo":
        if not any(lens.lower() in low for lens in LENSES):
            problems.append("photo variant has no named lens")
        if "inspired by" in low or "style of" in low:
            problems.append("photo variant names an artist")
    return problems


def build_photo_variant(subject, shot, lens, view, lighting, render,
                        color):
    """The realistic photographic variant: lens named, no artist."""
    text = ("%s, photograph, %s, %s lens, %s view, %s, %s, %s"
            % (subject, shot, lens, view, lighting, render, color))
    return {"kind": "photo", "text": text, "weight": None}


def format_three_variants(variants):
    """Three prompts, each in its own vbnet block, two blank lines apart."""
    blocks = ["```vbnet\n%s\n```" % v["text"] for v in variants]
    return "\n\n\n".join(blocks)


def figure_structure_two_paths(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(12, 4.2))
    photo = ["1 Subject\nin detail", "2 Image\nType", "3 Art\nStyles",
             "4 Art\nInspirations", "5 Camera", "6 Shot",
             "7 Render\nInfo"]
    artistic = ["1 Image\nType", "2 Subject\nin detail", "3 Art\nStyles",
                "4 Art\nInspirations", "5 Camera", "6 Shot",
                "7 Render\nInfo"]
    colors = ["#7b2d26", "#a4442c", "#c97b2d", "#e0a458", "#f2d5a0",
              "#8fa98f", "#5b7a6f"]
    for ax, slots, title in [
            (axes[0], photo, "Photorealistic structure — subject first"),
            (axes[1], artistic, "Artistic structure — image type first")]:
        ax.set_xlim(0, 7)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.set_title(title, fontsize=12, loc="left", fontweight="bold")
        for i, (slot, color) in enumerate(zip(slots, colors)):
            ax.add_patch(plt.Rectangle((i + 0.05, 0.15), 0.9, 0.7,
                                       facecolor=color, edgecolor="white"))
            ax.text(i + 0.5, 0.5, slot, ha="center", va="center",
                    fontsize=8, color="white" if i < 2 else "#222222")
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()
    return path


def figure_shot_lens_map(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6))
    groups = [("Shot types", SHOT_TYPES, "#7b2d26"),
              ("Lenses", LENSES, "#a4442c"),
              ("Views", VIEWS, "#c97b2d")]
    for ax, (title, items, color) in zip(axes, groups):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, len(items) + 1)
        ax.axis("off")
        ax.set_title(title, fontsize=12, fontweight="bold", color=color)
        for i, item in enumerate(items):
            y = len(items) - i
            ax.add_patch(plt.Rectangle((0.05, y - 0.7), 0.9, 0.6,
                                       facecolor=color, edgecolor="white",
                                       alpha=0.85))
            ax.text(0.5, y - 0.4, item, ha="center", va="center",
                    fontsize=9, color="white")
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()
    return path


def main():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print(("PASS " if ok else "FAIL ") + name)

    subject = ("a medieval knight {standing on a cliff, raising a "
               "broadsword toward storm clouds}")
    p1 = build_prompt(
        "photorealistic", subject, "photograph",
        ["steampunk"], ["ArtStation"], "35mm lens",
        "long shot",
        "volumetric light, Octane render, 8K, hyper detailed",
        weight="broadsword")
    check("photorealistic prompt valid",
          validate_prompt(p1, concept_real=True) == [])
    check("photorealistic starts with subject",
          p1["text"].lower().startswith("a medieval knight"))
    check("weight on one keyword only",
          p1["text"].count("(((") == 1 and "(((broadsword)))" in p1["text"])

    p2 = build_prompt(
        "artistic", subject, "digital illustration",
        ["surrealism"], ["Behance"], "wide angle lens",
        "panoramic",
        "pastel colors, cinematic, golden ratio")
    check("artistic prompt valid",
          validate_prompt(p2, concept_real=True) == [])
    check("artistic starts with image type",
          p2["text"].lower().startswith("digital illustration"))

    # Wrong order: photorealistic starting with the image type.
    bad_order = build_prompt(
        "photorealistic", subject, "photograph",
        ["steampunk"], ["ArtStation"], "35mm lens",
        "long shot", "volumetric light, 8K")
    bad_order["text"] = "photograph, " + bad_order["text"]
    check("photorealistic starting with type is rejected",
          len(validate_prompt(bad_order, concept_real=True)) > 0)

    # Unreal concept called realistic.
    paper_city = ("a paper city {folded towers, paper lanterns, "
                  "tiny paper people}")
    bad_real = build_prompt(
        "photorealistic", paper_city, "photograph",
        ["surrealism"], ["DeviantArt"], "macro lens",
        "close-up", "soft light, pastel colors, 4K")
    bad_real["text"] = ("realistic photo of " + bad_real["text"])
    check("unreal concept called realistic is rejected",
          any("unreal concept" in v
              for v in validate_prompt(bad_real, concept_real=False)))
    good_paper = build_prompt(
        "photorealistic", paper_city, "digital illustration",
        ["surrealism"], ["DeviantArt"], "macro lens",
        "close-up", "soft light, pastel colors, 4K")
    check("paper city without real-words passes",
          validate_prompt(good_paper, concept_real=False) == [])

    # No braces.
    no_braces = build_prompt(
        "photorealistic",
        "a medieval knight standing on a cliff", "photograph",
        ["steampunk"], ["ArtStation"], "35mm lens",
        "long shot", "volumetric light, 8K")
    check("details outside braces are rejected",
          any("braces" in v
              for v in validate_prompt(no_braces, concept_real=True)))

    # Two weighted keywords.
    two_weights = build_prompt(
        "photorealistic", subject, "photograph",
        ["steampunk"], ["ArtStation"], "35mm lens",
        "long shot", "volumetric light, 8K", weight="broadsword")
    two_weights["text"] = two_weights["text"].replace(
        "storm clouds", "(((storm clouds)))")
    check("two weighted keywords are rejected",
          any("more than one weighted" in v
              for v in validate_prompt(two_weights, concept_real=True)))

    # Photo variant: lens named, no artist.
    photo = build_photo_variant(
        "a lighthouse keeper {holding a lantern on wet rocks}",
        "medium shot", "135mm", "low angle",
        "nostalgic lighting", "cinematic", "sepia")
    check("photo variant valid",
          validate_prompt(photo, concept_real=True) == [])
    bad_photo = dict(photo)
    bad_photo["text"] = photo["text"] + ", inspired by Studio Ghibli"
    check("photo variant with an artist is rejected",
          any("artist" in v
              for v in validate_prompt(bad_photo, concept_real=True)))
    no_lens = dict(photo)
    no_lens["text"] = photo["text"].replace("135mm lens, ", "")
    check("photo variant without a lens is rejected",
          any("lens" in v
              for v in validate_prompt(no_lens, concept_real=True)))

    # Three variants formatted as separate vbnet blocks.
    variants = [p1, p2, photo]
    out = format_three_variants(variants)
    check("three vbnet blocks, two blank lines apart",
          out.count("```vbnet") == 3 and "\n\n\n" in out)
    check("three variants all valid",
          all(validate_prompt(v, concept_real=True) == []
              for v in variants))

    # Figures.
    f1 = figure_structure_two_paths(
        os.path.join(HERE, "structure_two_paths.png"))
    f2 = figure_shot_lens_map(os.path.join(HERE, "shot_lens_map.png"))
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
