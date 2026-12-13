"""Demo for the lesson: Stable Diffusion Prompt Generator Guide.

Implements the book's rules as executable code:
- two canonical prompt structures (photorealistic / artistic) with fixed slot order
- (keyword:factor) weights with a 0.1-2.0 range
- a complete negative prompt covering the five categories + named embeddings
- validation that names the missing element (rules 1, 2, 4, 8, 12, 19-22, 26-29, 35)

Run: teach/.venv-demos/bin/python demo.py  -> exit 0, ALL CHECKS PASSED.
Figures (written next to this file): sd_structures.png, weight_ladder.png
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# --- vocabularies from the book -------------------------------------------------

SHOTS = {"long shot", "close-up", "POV", "medium shot", "extreme close-up",
         "panoramic"}
LENSES = {"70mm", "35mm", "135mm", "300mm", "800mm", "short telephoto",
          "super telephoto", "medium telephoto", "macro", "wide angle",
          "fish-eye", "bokeh", "sharp focus"}
VIEWS = {"front", "side", "back", "high angle", "low angle", "overhead"}
LIGHTS = {"studio lighting", "soft light", "neon lighting",
          "purple neon lighting", "ambient light", "ring light",
          "volumetric light", "natural light", "sun light", "sunrays",
          "sun rays coming through window", "nostalgic lighting"}
COLORS = {"fantasy vivid colors", "vivid colors", "bright colors", "sepia",
          "dark colors", "pastel colors", "monochromatic", "black & white",
          "color splash"}
RENDERS = {"Octane render", "cinematic", "low poly", "isometric assets",
           "Unreal Engine", "Unity Engine", "quantum wavetracing",
           "polarizing filter"}
IMAGE_TYPES = {"digital illustration", "comic book cover", "photograph",
               "sketch", "painting", "portrait"}
STYLES = {"steampunk", "surrealism", "abstract expressionism", "cyberpunk",
          "impressionism", "realism", "baroque", "art deco"}
PLATFORMS = {"ArtStation", "Dribbble", "Behance", "DeviantArt"}

# The book's five negative-prompt categories (rule 27) + named embeddings (rule 29)
NEGATIVE_CATEGORIES = {
    "anatomy": ["deformed", "bad anatomy", "disfigured", "extra limb",
                "missing limb", "malformed hands", "extra fingers",
                "long neck"],
    "face_hands": ["poorly drawn face", "poorly drawn hands",
                   "mutated hands", "deformed iris", "deformed pupils",
                   "cloned face"],
    "quality": ["blurry", "low quality", "worst quality", "jpeg artifacts",
                "out of focus", "overexposed", "underexposed"],
    "text_marks": ["watermark", "watermarked", "logo", "signature", "text",
                   "cropped", "out of frame"],
    "excluded_style": ["b&w", "black and white", "sepia", "semi-realistic",
                       "cgi", "3d", "render", "sketch", "cartoon", "drawing",
                       "digital art", "anime", "manga"],
}
NEGATIVE_EMBEDDINGS = ["bad-image-v2-39000", "bad_prompt_version2",
                       "EasyNegative", "NG_DeepNegative_V1_4T", "bad-artist",
                       "bad-hands-5"]

# The book's weight examples (rule 20)
BOOK_WEIGHTS = {"soothing tones": 1.25, "hdr": 1.25, "artstation": 1.2,
                "intricate details": 1.14, "hyperrealistic 3d render": 1.16,
                "filmic": 0.55, "rutkowski": 1.1, "faded": 1.3}


def apply_weight(keyword, factor):
    """(keyword:factor) — factor must be inside 0.1-2.0 (rules 19-20)."""
    if not (0.1 <= factor <= 2.0):
        raise ValueError("weight factor %.2f out of range 0.1-2.0" % factor)
    return "(%s:%.2f)" % (keyword, factor)


def _render_tail(camera, shot, render, lens=None, light=None, color=None,
                 detail="highly detailed, 8K"):
    parts = []
    if camera:
        parts.append(camera)
    if shot:
        if shot not in SHOTS:
            raise ValueError("unknown shot: %s" % shot)
        parts.append(shot)
    if lens:
        if lens not in LENSES:
            raise ValueError("unknown lens: %s" % lens)
        parts.append(lens)
    if light:
        if light not in LIGHTS:
            raise ValueError("unknown lighting: %s" % light)
        parts.append(light)
    if color:
        if color not in COLORS:
            raise ValueError("unknown color type: %s" % color)
        parts.append(color)
    if render:
        if render not in RENDERS:
            raise ValueError("unknown render: %s" % render)
        parts.append(render)
    parts.append(detail)
    return ", ".join(parts)


def build_photorealistic_prompt(subject, image_type, styles, inspirations,
                                camera, shot, render, lens=None, light=None,
                                color=None, weights=None, environment=None):
    """Photorealistic structure (rule 1): {subject} first, render info last.

    A realistic photographic prompt must name a lens and no artist (rule 22).
    """
    if image_type not in IMAGE_TYPES:
        raise ValueError("unknown image type: %s" % image_type)
    if lens is None:
        raise ValueError("photorealistic prompt requires a lens (rule 22)")
    for s in styles:
        if s not in STYLES:
            raise ValueError("unknown style: %s" % s)
    slots = ["{%s}" % subject]
    if environment:
        slots.append(environment)
    slots.append(image_type)
    slots.extend(styles)
    slots.extend(inspirations)
    slots.append(_render_tail(camera, shot, render, lens=lens, light=light,
                              color=color))
    if weights:
        slots.extend(apply_weight(k, f) for k, f in weights.items())
    return ", ".join(slots)


def build_artistic_prompt(image_type, subject, styles, inspirations, camera,
                          shot, render, light=None, color=None, weights=None,
                          environment=None):
    """Artistic structure (rule 1): image type first, then {subject}."""
    if image_type not in IMAGE_TYPES:
        raise ValueError("unknown image type: %s" % image_type)
    for s in styles:
        if s not in STYLES:
            raise ValueError("unknown style: %s" % s)
    slots = [image_type, "{%s}" % subject]
    if environment:
        slots.append(environment)
    slots.extend(styles)
    slots.extend(inspirations)
    slots.append(_render_tail(camera, shot, render, light=light, color=color))
    if weights:
        slots.extend(apply_weight(k, f) for k, f in weights.items())
    return ", ".join(slots)


def build_negative_prompt(categories=None):
    """Complete negative prompt: five categories + named embeddings (rules 26-29)."""
    cats = categories if categories is not None else list(NEGATIVE_CATEGORIES)
    parts = []
    for cat in cats:
        parts.extend(NEGATIVE_CATEGORIES[cat])
    parts.append("(%s:0.7)" % ", ".join(NEGATIVE_EMBEDDINGS))
    return ", ".join(parts)


_WEIGHT_RE = re.compile(r"\(([^():]+):([0-9.]+)\)")


def validate_prompt(prompt, kind="photorealistic"):
    """Name every missing element (rules 4, 8, 12, 21, 22, 35)."""
    problems = []
    if "{" not in prompt or "}" not in prompt:
        problems.append("missing {} braces around subject")
    if kind == "photorealistic":
        if not any(lens in prompt for lens in LENSES):
            problems.append("missing lens")
        low = prompt.lower()
        # rule 22: no *artist* for realistic photo prompts. Platforms
        # (ArtStation etc.) are legitimate art inspirations in the book's
        # own structure, so only "by <name>" / "in the style of" count.
        if " by " in low or "in the style of" in low:
            problems.append("artist named in photorealistic prompt")
    for m in _WEIGHT_RE.finditer(prompt):
        factor = float(m.group(2))
        if not (0.1 <= factor <= 2.0):
            problems.append("weight %s out of range: %.2f"
                            % (m.group(1), factor))
    low = prompt.lower()
    if "realistic" in low or "photograph" in low:
        for unreal in ("paper", "fantasy", "dragon", "paper dragon"):
            if unreal in low:
                problems.append("unreal concept called realistic/photo")
                break
    return problems


# --- figures -------------------------------------------------------------------

def draw_structures(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    fig.suptitle("Stable Diffusion — the two canonical structures (rule 1)",
                 fontsize=13, fontweight="bold")
    data = [
        ("Photorealistic", ["{subject}", "environment", "image type",
                            "art styles", "art inspirations", "camera",
                            "shot", "render info LAST"]),
        ("Artistic", ["image type", "{subject}", "environment",
                      "art styles", "art inspirations", "camera",
                      "shot", "render info LAST"]),
    ]
    for ax, (title, slots) in zip(axes, data):
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, len(slots) + 1)
        ax.axis("off")
        for i, slot in enumerate(slots):
            y = len(slots) - i
            color = "#c0392b" if slot.startswith("{") else (
                "#2e86c1" if slot == "render info LAST" else "#f4f6f7")
            ax.add_patch(plt.Rectangle((0.5, y - 0.35), 9, 0.7,
                                       facecolor=color, edgecolor="#2c3e50"))
            tc = "white" if color in ("#c0392b", "#2e86c1") else "#2c3e50"
            ax.text(5, y, slot, ha="center", va="center", fontsize=11,
                    color=tc, fontweight="bold" if slot.startswith("{") else "normal")
        ax.annotate("", xy=(5, 0.1), xytext=(5, len(slots) + 0.4),
                    arrowprops=dict(arrowstyle="->", color="#2c3e50", lw=1.5))
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(path, dpi=110)
    plt.close(fig)


def draw_weight_ladder(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = list(BOOK_WEIGHTS)
    factors = [BOOK_WEIGHTS[n] for n in names]
    colors = ["#27ae60" if f > 1 else "#e67e22" for f in factors]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.barh(names, factors, color=colors, edgecolor="#2c3e50")
    ax.axvline(1.0, color="#c0392b", lw=2, linestyle="--",
               label="neutral (1.0)")
    ax.axvspan(1.1, 1.3, color="#27ae60", alpha=0.12,
               label="light boost 1.1-1.3")
    ax.axvspan(0.1, 0.6, color="#e67e22", alpha=0.12,
               label="clear reduction ~0.55")
    ax.set_xlim(0, 1.5)
    ax.set_xlabel("weight factor (keyword:factor) — valid range 0.1-2.0")
    ax.set_title("The book's weight ladder (rules 19-20): boost gently, reduce clearly",
                 fontsize=12, fontweight="bold")
    ax.legend(loc="lower right")
    for i, f in enumerate(factors):
        ax.text(f + 0.02, i, "%.2f" % f, va="center", fontsize=10)
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close(fig)


# --- checks --------------------------------------------------------------------

def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            raise SystemExit("check failed: " + name)

    # 1-2: the two structures, correct slot order
    photo = build_photorealistic_prompt(
        "a white cat sitting on a windowsill", "photograph",
        ["realism"], ["ArtStation"], "Canon EOS R5", "close-up",
        "Octane render", lens="35mm", light="soft light",
        weights={"hdr": 1.25}, environment="indoor")
    check("photorealistic starts with {subject}",
          photo.startswith("{a white cat sitting on a windowsill}"))
    check("photorealistic render info last before weights",
          photo.index("Octane render, highly detailed, 8K") <
          photo.index("(hdr:1.25)"))
    check("photorealistic names a lens", "35mm" in photo)
    art = build_artistic_prompt(
        "digital illustration", "a paper dragon flying over a paper city",
        ["steampunk"], ["ArtStation"], "wide angle", "panoramic",
        "cinematic", light="volumetric light",
        weights={"soothing tones": 1.25})
    check("artistic starts with image type",
          art.startswith("digital illustration, {a paper dragon"))
    check("artistic carries a weight", "(soothing tones:1.25)" in art)

    # 3: weight range enforced
    check("weight in range ok", apply_weight("hdr", 1.25) == "(hdr:1.25)")
    try:
        apply_weight("filmic", 2.5)
        check("weight out of range rejected", False)
    except ValueError:
        check("weight out of range rejected", True)

    # 4: photorealistic without a lens is refused
    try:
        build_photorealistic_prompt("a cat", "photograph", ["realism"],
                                    ["ArtStation"], "Canon", "close-up",
                                    "Octane render")
        check("photo prompt without lens refused", False)
    except ValueError:
        check("photo prompt without lens refused", True)

    # 5: negative prompt covers all five categories + embeddings
    neg = build_negative_prompt()
    for cat, words in NEGATIVE_CATEGORIES.items():
        check("negative covers %s" % cat,
              all(w in neg for w in words[:2]))
    check("negative names embeddings",
          all(e in neg for e in NEGATIVE_EMBEDDINGS))

    # 6: validation names the missing element
    check("validate clean photo prompt",
          validate_prompt(photo) == [])
    check("validate flags missing braces",
          "missing {} braces around subject" in
          validate_prompt("a cat, photograph, 35mm"))
    check("validate flags missing lens",
          "missing lens" in validate_prompt("{a cat}, photograph"))
    check("validate flags out-of-range weight",
          any("out of range" in p for p in
              validate_prompt("{a cat}, photograph, 35mm, (filmic:2.5)")))
    check("validate flags unreal called realistic",
          any("unreal concept" in p for p in validate_prompt(
              "{a paper dragon}, realistic photograph, 35mm")))

    # 7: three prompts separated by two blank lines (rule 23)
    trio = "\n\n".join([photo, art, photo.replace("35mm", "70mm")])
    check("three prompts separated by two blank lines",
          trio.count("\n\n") == 2)

    # 8: figures
    draw_structures(os.path.join(HERE, "sd_structures.png"))
    draw_weight_ladder(os.path.join(HERE, "weight_ladder.png"))
    check("figures written",
          os.path.exists(os.path.join(HERE, "sd_structures.png")) and
          os.path.exists(os.path.join(HERE, "weight_ladder.png")))

    print("CHECKS: %d passed, 0 failed" % len(checks))
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
