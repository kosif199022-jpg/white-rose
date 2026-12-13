#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo: the SREF method from 'Faces of Midjourney SREF Pack 01'
(Scribd doc 1042211502, AI Model Talent, Oct 2025, Midjourney v7).

This module implements the book's METHOD in code. It does NOT reproduce
the book's 20-code table: no numeric SREF codes from the book are listed
here. The style profiles below are archetype families distilled from the
book's classifier framework (purpose / medium / visual traits / colour
schema / feel / applications); their palettes are small illustrative
examples of the dominant-vs-accent anatomy the book teaches. Real numeric
codes live in the reader's own mined library and are supplied as
parameters to the builder functions.

What the demo proves (all assertions must pass):
  1. build_prompt() assembles a correct Midjourney v7 editorial prompt.
  2. weight_ladder() classifies any --sw value into its influence band.
  3. validate_blend() accepts 1-3 numeric codes and rejects the rest.
  4. palette_balance() checks the 3-dominant + up-to-3-accent anatomy.
  5. mining_prompt() reproduces the book's mining base prompt.
  6. Two figures are generated: the weight ladder and palette anatomy.

Run:  python3 demo.py        (exit 0, prints ALL CHECKS PASSED)
"""

import math
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Style archetypes (method distillation, NOT the book's code list).
#    Each archetype carries the book's six classifier fields. Palettes are
#    illustrative examples of the dominant/accent anatomy, not the book's
#    per-code tables.
# ---------------------------------------------------------------------------
ARCHETYPES = {
    "warm-chromatic-editorial": {
        "purpose": "Editorial / Fashion / Advertising",
        "medium": "Digital illustration / photoreal composite",
        "traits": "Stylized realism, graphic contour, modern",
        "dominant": ["#CBAE89", "#4C3F35", "#3A4E64"],
        "accents": ["#C4302B", "#E0B03B", "#E9D9B3"],
        "feel": "Polished, high-contrast, warm with a cool modern edge",
        "applications": "Editorial spreads, campaign portraits, magazine covers",
    },
    "noir-duotone": {
        "purpose": "Editorial / Cinematic / Branding",
        "medium": "Digital photography / studio lighting / gradient overlay",
        "traits": "High-contrast realism, futuristic, minimal",
        "dominant": ["#0071B8", "#D32E28", "#0A0A12"],
        "accents": ["#63C7E6", "#B14058"],
        "feel": "Cool, luminous, sharply modern",
        "applications": "High-concept lookbooks, tech brands, sci-fi editorials",
    },
    "golden-grain": {
        "purpose": "Editorial / Portrait / Fine art",
        "medium": "Digital painting / photoreal texture / layered light",
        "traits": "Textured realism, warm-toned, illustrative depth",
        "dominant": ["#C79B5B", "#3B2A1E", "#8B5A2B"],
        "accents": ["#D6A77E", "#A89C7D", "#B23A3A"],
        "feel": "Rich and sunlit with a vintage cinematic undertone",
        "applications": "Natural beauty campaigns, lifestyle editorials, portrait series",
    },
    "monochrome-modernist": {
        "purpose": "Editorial / Fashion / Branding",
        "medium": "Black & white photography",
        "traits": "Minimalist, structural, contemporary",
        "dominant": ["#FFFFFF", "#000000", "#3B3B3B"],
        "accents": ["#CFCFCF"],
        "feel": "Stark, balanced, high-contrast, tonal purity",
        "applications": "Luxury minimalist campaigns, design magazines, fine-art portraiture",
    },
    "retro-pop": {
        "purpose": "Editorial / Fashion / Lifestyle",
        "medium": "Digital illustration / hyperreal portrait",
        "traits": "Retro-futurist, high-gloss, pop-realism",
        "dominant": ["#F5F2E8", "#1C6562", "#3D2924"],
        "accents": ["#A23A32", "#C5A364", "#6FB7A6"],
        "feel": "Fresh, confident, richly nostalgic",
        "applications": "Retro revival campaigns, eyewear branding, cover illustrations",
    },
    "pastel-botanical": {
        "purpose": "Editorial / Lifestyle / Interior-fashion fusion",
        "medium": "Digital photography with painterly soft rendering",
        "traits": "Minimalist, serene, modern organic",
        "dominant": ["#A7D6C3", "#6CB6A5", "#F8F8F3"],
        "accents": ["#C2E2D4", "#9BAFA9"],
        "feel": "Cool, natural luminosity, tranquil ethereal glow",
        "applications": "Resort editorials, eco-luxury campaigns, botanical spreads",
    },
}

# The book's mining base prompt (paraphrased structure, same parameters).
MINING_SUBJECT = (
    "full color fashion editorial portrait of a model in a modern studio, "
    "shot with high-end editorial lighting, luxury magazine photography "
    "style, Vogue fashion shoot aesthetic, crisp focus, professional "
    "retouch, studio backdrop, sharp shadows and bold colors"
)


# ---------------------------------------------------------------------------
# 2. Prompt builder: subject + style code + weight + ratio + realism flags.
# ---------------------------------------------------------------------------
def build_prompt(subject, sref_codes, weight=None, aspect="2:3",
                 stylize=0, raw=True):
    """Assemble a Midjourney v7 prompt with an SREF style lock.

    sref_codes: list of 1-3 numeric code strings (from the reader's own
    mined library). weight: --sw value 0-1000 (None = default 100, omitted).
    """
    ok, problems = validate_blend(sref_codes)
    if not ok:
        raise ValueError("invalid SREF blend: " + "; ".join(problems))
    parts = [subject.strip()]
    parts.append("--ar " + aspect)
    if raw:
        parts.append("--raw")
    parts.append("--stylize %d" % stylize)
    parts.append("--sref " + " ".join(str(c) for c in sref_codes))
    if weight is not None:
        if not (0 <= weight <= 1000):
            raise ValueError("--sw weight must be 0-1000, got %r" % weight)
        parts.append("--sw %d" % weight)
    return " ".join(parts)


def mining_prompt(subject=MINING_SUBJECT, repeats=10):
    """The book's mining prompt: fixed subject, random code, --r repeats."""
    return "%s, --ar 2:3 --raw --stylize 0 --sref random --r %d" % (
        subject, repeats)


# ---------------------------------------------------------------------------
# 3. Weight ladder: --sw 0-1000 in four influence bands (method rule).
# ---------------------------------------------------------------------------
def weight_ladder(weight):
    """Classify an --sw weight into its influence band + guidance."""
    if not (0 <= weight <= 1000):
        raise ValueError("--sw weight must be 0-1000, got %r" % weight)
    if weight <= 50:
        return ("whisper", "style barely present; subject leads entirely")
    if weight <= 150:
        return ("nominal", "code leads the styling, subject stays intact "
                "(default 100 lives here)")
    if weight <= 400:
        return ("strong", "style dominates; the subject bends toward the code")
    return ("dominant", "style overwhelms; use only deliberately, log the result")


def style_influence(weight):
    """Saturating influence curve 0-100 (illustrative model of the ladder)."""
    return 100.0 * (1.0 - math.exp(-weight / 180.0))


# ---------------------------------------------------------------------------
# 4. Blend validation: 1-3 numeric codes, no duplicates, no junk.
# ---------------------------------------------------------------------------
def validate_blend(codes):
    """Return (ok, [problems]) for a list of SREF codes."""
    problems = []
    if not codes:
        problems.append("no --sref code given")
        return False, problems
    if len(codes) > 3:
        problems.append("at most 3 codes per prompt, got %d" % len(codes))
    seen = set()
    for c in codes:
        s = str(c)
        if not re.fullmatch(r"\d+", s):
            problems.append("code %r is not numeric" % s)
        elif s in seen:
            problems.append("duplicate code %s" % s)
        seen.add(s)
    return (not problems), problems


# ---------------------------------------------------------------------------
# 5. Palette anatomy: 3 dominant tones + up to 3 accents; temperature check.
# ---------------------------------------------------------------------------
def _is_hex(value):
    return isinstance(value, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", value)


def _warm(hexcode):
    r, g, b = (int(hexcode[i:i + 2], 16) for i in (1, 3, 5))
    return r > b  # crude warm/cool split on the red-blue axis


def palette_balance(dominant, accents):
    """Check the book's palette anatomy: exactly 3 dominant tones,
    1-3 accents, all valid hex; report the warm/cool balance."""
    problems = []
    if len(dominant) != 3:
        problems.append("need exactly 3 dominant tones, got %d" % len(dominant))
    if not (1 <= len(accents) <= 3):
        problems.append("need 1-3 accent colors, got %d" % len(accents))
    for h in list(dominant) + list(accents):
        if not _is_hex(h):
            problems.append("not a hex color: %r" % h)
    if problems:
        return False, problems, None
    warm_dom = sum(1 for h in dominant if _warm(h))
    warm_acc = sum(1 for h in accents if _warm(h))
    if warm_dom == 3 and warm_acc == 3:
        note = "all-warm: flat; add one cool accent for edge"
    elif warm_dom == 0 and warm_acc == 0:
        note = "all-cool: cold; add one warm accent for life"
    else:
        note = "temperature contrast present (warm %d/3 dominant, %d/%d accents)" % (
            warm_dom, warm_acc, len(accents))
    return True, [], note


def classifier_card(archetype):
    """The book's six-field evaluation card; returns missing fields."""
    required = ("purpose", "medium", "traits", "dominant",
                "accents", "feel", "applications")
    profile = ARCHETYPES.get(archetype)
    if profile is None:
        return ["unknown archetype %r" % archetype]
    return [f for f in required if f not in profile or not profile[f]]


# ---------------------------------------------------------------------------
# 6. Figures.
# ---------------------------------------------------------------------------
def figure_weight_ladder(path):
    """Figure 1: --sw weight ladder 0-1000 with the four bands."""
    xs = list(range(0, 1001, 10))
    ys = [style_influence(x) for x in xs]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    bands = [(0, 50, "#E8F4E8", "whisper\n0-50", 112),
             (50, 150, "#FFF3CD", "nominal\n51-150 (default 100)", 88),
             (150, 400, "#FDEBD0", "strong\n151-400", 112),
             (400, 1000, "#FADBD8", "dominant\n401-1000", 112)]
    for lo, hi, color, label, ylab in bands:
        ax.axvspan(lo, hi, color=color, alpha=0.9)
        ax.text((lo + hi) / 2, ylab, label, ha="center", va="top",
                fontsize=9, fontweight="bold")
    ax.plot(xs, ys, color="#1A5276", linewidth=2.5)
    ax.scatter([100], [style_influence(100)], color="#C0392B", s=60, zorder=5)
    ax.annotate("default --sw 100", (100, style_influence(100)),
                xytext=(170, 30), fontsize=10,
                arrowprops=dict(arrowstyle="->", color="#C0392B"))
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 118)
    ax.set_xlabel("--sw  (style weight, 0-1000)")
    ax.set_ylabel("style influence (0-100, illustrative curve)")
    ax.set_title("SREF weight ladder: how --sw moves the style's grip",
                 fontsize=13, fontweight="bold")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_palette_anatomy(path):
    """Figure 2: dominant (3) + accent (up to 3) anatomy per archetype."""
    names = list(ARCHETYPES)
    fig, ax = plt.subplots(figsize=(10, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(names) * 2 + 1)
    ax.axis("off")
    ax.set_title("Palette anatomy: 3 dominant tones + up to 3 accents",
                 fontsize=13, fontweight="bold", pad=14)
    for i, name in enumerate(names):
        y = len(names) * 2 - i * 2
        prof = ARCHETYPES[name]
        ax.text(0.1, y + 0.55, name.replace("-", " "), fontsize=10,
                fontweight="bold", va="center")
        ax.text(0.1, y - 0.05, prof["feel"][:58], fontsize=8,
                color="#555555", va="center")
        x = 3.6
        for h in prof["dominant"]:
            ax.add_patch(Rectangle((x, y - 0.15), 0.85, 1.0,
                                   facecolor=h, edgecolor="#333333"))
            ax.text(x + 0.42, y - 0.45, h, ha="center", fontsize=7)
            x += 0.95
        x += 0.25
        for h in prof["accents"]:
            ax.add_patch(Rectangle((x, y - 0.15), 0.85, 1.0,
                                   facecolor=h, edgecolor="#999999",
                                   linestyle=(0, (2, 2))))
            ax.text(x + 0.42, y - 0.45, h, ha="center", fontsize=7)
            x += 0.95
        ax.text(3.6, y + 0.95, "dominant", fontsize=8, color="#333333")
        ax.text(6.7, y + 0.95, "accents", fontsize=8, color="#777777")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 7. Self-checks.
# ---------------------------------------------------------------------------
def main():
    checks = []

    # (1) prompt builder: exact expected string for a known input.
    # The example code is the one the book itself uses in its how-to
    # section (not a catalogue entry).
    p = build_prompt("editorial portrait of a model in a studio",
                     ["4017318755"], weight=250)
    assert p == ("editorial portrait of a model in a studio --ar 2:3 "
                 "--raw --stylize 0 --sref 4017318755 --sw 250"), p
    checks.append("build_prompt exact string")

    # default weight is omitted (Midjourney default 100 applies).
    p2 = build_prompt("portrait", ["4017318755"])
    assert "--sw" not in p2 and p2.endswith("--sref 4017318755"), p2
    checks.append("build_prompt default weight omitted")

    # bad weight rejected.
    try:
        build_prompt("portrait", ["246877675"], weight=1200)
        raise AssertionError("weight 1200 should have been rejected")
    except ValueError:
        checks.append("build_prompt rejects --sw > 1000")

    # (2) weight ladder bands + boundaries.
    assert weight_ladder(0)[0] == "whisper"
    assert weight_ladder(100)[0] == "nominal"
    assert weight_ladder(150)[0] == "nominal"
    assert weight_ladder(151)[0] == "strong"
    assert weight_ladder(1000)[0] == "dominant"
    assert 40.0 < style_influence(100) < 50.0
    assert style_influence(1000) > 99.0
    checks.append("weight ladder bands + curve")

    # (3) blend validation.
    assert validate_blend(["111", "222"])[0] is True
    assert validate_blend(["111"])[0] is True
    assert validate_blend([])[0] is False
    assert validate_blend(["1", "2", "3", "4"])[0] is False
    assert validate_blend(["111", "111"])[0] is False
    assert validate_blend(["abc"])[0] is False
    checks.append("blend validation (1-3 numeric, no dupes)")

    # (4) palette anatomy for every archetype in the registry.
    for name, prof in ARCHETYPES.items():
        ok, problems, note = palette_balance(prof["dominant"], prof["accents"])
        assert ok, (name, problems)
        assert classifier_card(name) == [], name
    ok, _, note = palette_balance(["#FFFFFF", "#000000"], ["#FF0000"])
    assert not ok  # only 2 dominant tones
    checks.append("palette anatomy + classifier cards for 6 archetypes")

    # (5) mining prompt reproduces the book's mining parameters.
    mp = mining_prompt()
    assert "--sref random" in mp and "--r 10" in mp
    assert "--ar 2:3" in mp and "--raw" in mp and "--stylize 0" in mp
    checks.append("mining prompt parameters")

    # (6) figures.
    fig1 = os.path.join(HERE, "sref_weight_ladder.png")
    fig2 = os.path.join(HERE, "palette_anatomy.png")
    figure_weight_ladder(fig1)
    figure_palette_anatomy(fig2)
    for f in (fig1, fig2):
        assert os.path.isfile(f) and os.path.getsize(f) > 10000, f
    checks.append("figures generated (%s, %s)"
                  % (os.path.basename(fig1), os.path.basename(fig2)))

    print("CHECKS PASSED: %d" % len(checks))
    for c in checks:
        print("  OK - " + c)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
