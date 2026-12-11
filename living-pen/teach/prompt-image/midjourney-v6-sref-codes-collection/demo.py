#!/usr/bin/env python3
"""Demo: Midjourney --sref style-code prompt builder + validator.

Lesson: Midjourney v6 SREF Codes Collection (Tatiana Tsiguleva, Scribd doc 806973708).
Teaches the METHOD of using style codes, not the catalog itself: choose a code by
its three-part label (medium family / treatment / color scheme), build the prompt
in canonical order, and validate the parameters before generating.

The three codes used below are WORKED EXAMPLES cited in the lesson (one per
family), not a reproduction of the book's ~140-code collection.

Run:  python3 demo.py        (from this folder)
Exit 0 + "ALL CHECKS PASSED" means every assertion below held.
Figures: sw_stylize_grid.png, sref_anatomy.png (written next to this file).
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- families
# label -> (default --sw, default --stylize, use --style raw?, notes)
# Defaults derived from the book's most repeated parameter patterns per family.
FAMILIES = {
    "3d-cute-vivid": (100, 300, False,
                      "3D / Cute / Vivid Color Scheme"),
    "photorealism-cinematic": (100, 300, True,
                              "Photorealism / Movie Stills / Dark Green"),
    "illustration-linear": (100, 300, False,
                           "Illustration / Linear / Black and White"),
    "painting-retro": (100, 300, False,
                       "Painting & Photography / Retro / Olive & Beige"),
    "abstract-photography": (100, 300, True,
                             "Abstract Photography / Double Exposure"),
}

# Worked example codes from the book (examples only, not the catalog).
EXAMPLE_CODES = {
    "3d-cute-vivid": "1107378590",
    "photorealism-cinematic": "3795908053",
    "illustration-linear": "31011247",
}

SW_STEPS = (50, 100, 200, 300, 500, 1000)
STYLIZE_STEPS = (0, 50, 100, 120, 200, 300, 500, 700, 1000)
SAFE_SW = (50, 500)          # rule 13/17: 1000 shouts over the subject
SAFE_STYLIZE = (0, 500)      # rule 15: 700-1000 improvises heavily
DEFAULT_AR = "2:3"            # the book's near-universal portrait ratio
PINNED_VERSION = 6


# ---------------------------------------------------------------- builder
def build_prompt(subject, family, code=None, sw=None, stylize=None,
                 ar=DEFAULT_AR, version=PINNED_VERSION,
                 chaos=None, tile=False):
    """Assemble a Midjourney prompt in canonical order (rule 31):
    subject, --sref, --sw, --stylize, --v, --ar, then --style raw /
    --chaos / --tile last."""
    if family not in FAMILIES:
        raise ValueError("unknown family: %s" % family)
    code = code or EXAMPLE_CODES.get(family)
    if code is None:
        raise ValueError("no code known for family %s; never invent one "
                         "(rule 33)" % family)
    d_sw, d_st, use_raw, _label = FAMILIES[family]
    sw = d_sw if sw is None else sw
    stylize = d_st if stylize is None else stylize
    parts = [subject, "--sref %s" % code, "--sw %d" % sw,
             "--stylize %d" % stylize, "--v %d" % version, "--ar %s" % ar]
    if use_raw:
        parts.append("--style raw")
    if chaos is not None:
        parts.append("--chaos %d" % chaos)
    if tile:
        parts.append("--tile")
    return " ".join(parts)


def validate_prompt(prompt):
    """Check a built prompt against the lesson's rules. Returns a list of
    issue strings (empty == clean)."""
    issues = []
    if "--sref" not in prompt:
        issues.append("missing --sref code (rule 1)")
    if "--v 6" not in prompt:
        issues.append("version not pinned to --v 6 (rule 3/22)")
    if "--ar" not in prompt:
        issues.append("aspect ratio not stated (rule 21)")
    import re
    m = re.search(r"--sw (\d+)", prompt)
    if m:
        sw = int(m.group(1))
        if not (0 <= sw <= 1000):
            issues.append("--sw %d out of range 0-1000" % sw)
        elif sw == 1000:
            issues.append("--sw 1000 is extreme: style shouts over subject "
                          "(rule 17)")
    m = re.search(r"--stylize (\d+)", prompt)
    if m:
        st = int(m.group(1))
        if not (0 <= st <= 1000):
            issues.append("--stylize %d out of range 0-1000" % st)
        elif st >= 700:
            issues.append("--stylize %d improvises heavily (rule 15)" % st)
    m = re.search(r"--chaos (\d+)", prompt)
    if m and not (0 <= int(m.group(1)) <= 100):
        issues.append("--chaos out of range 0-100")
    if "--tile" in prompt and "pattern" not in prompt.lower():
        issues.append("--tile without a pattern subject (rule 24)")
    return issues


def consistency_test(subject, families):
    """Rule 25/26: the same subject through several codes, same parameters.
    Returns one prompt per family, all sharing subject/--sw/--stylize/--ar."""
    return [build_prompt(subject, fam) for fam in families]


# ---------------------------------------------------------------- figures
def figure_sw_stylize_grid(path):
    """Recommended --sw x --stylize zones: the safe band, the extreme corner,
    and the one point where every family starts (the book's modal pair).
    All five families share the same default (100, 300); the legend lists
    each family and whether it uses --style raw — no fake spread is drawn."""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.add_patch(Rectangle((SAFE_SW[0], SAFE_STYLIZE[0]),
                           SAFE_SW[1] - SAFE_SW[0],
                           SAFE_STYLIZE[1] - SAFE_STYLIZE[0],
                           facecolor="#e8f5e9", edgecolor="#2e7d32",
                           linestyle="--", linewidth=1.5, zorder=0))
    ax.text(275, 470, "SAFE BAND  (sw 50-500, stylize 0-500)",
            ha="center", fontsize=10, color="#2e7d32", weight="bold")
    ax.scatter([1000], [1000], marker="X", s=160, color="#c62828", zorder=5)
    ax.annotate("EXTREME CORNER\nsw 1000 + stylize 1000\n(erases the subject)",
                (1000, 1000), xytext=(620, 880), fontsize=9, color="#c62828",
                arrowprops=dict(arrowstyle="->", color="#c62828"))
    ax.scatter([100], [300], s=220, color="#f9a825", zorder=4,
               edgecolor="#e65100", linewidth=2)
    ax.annotate("BOOK DEFAULT — all five families start here\n"
                "sw 100 / stylize 300 (the most repeated pair)",
                (100, 300), xytext=(230, 330), fontsize=10,
                color="#e65100", weight="bold",
                arrowprops=dict(arrowstyle="->", color="#e65100"))
    legend_lines = [
        "3D cute vivid .......... no --style raw",
        "Photorealism cinematic . --style raw",
        "Illustration linear .... no --style raw",
        "Painting retro ......... no --style raw",
        "Abstract photography ... --style raw",
    ]
    ax.text(60, 120, "\n".join(legend_lines), fontsize=9.5,
            family="monospace", color="#263238",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="white",
                      edgecolor="#90a4ae", alpha=0.95))
    ax.set_xlim(0, 1050)
    ax.set_ylim(0, 1050)
    ax.set_xlabel("--sw  (style weight: how loud the style speaks)", fontsize=11)
    ax.set_ylabel("--stylize  (how much the model improvises)", fontsize=11)
    ax.set_title("SREF parameter map: the safe band and the book default", fontsize=13)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def figure_sref_anatomy(path):
    """Anatomy of one full prompt, slot by slot, in canonical order."""
    prompt = ("a glass dinosaur on a white podium, studio light "
              "--sref 1107378590 --sw 100 --stylize 300 --v 6 "
              "--ar 2:3 --style raw")
    slots = [
        ("SUBJECT\n(words only)", "#eceff1", "#37474f"),
        ("--sref 1107378590\n(style code)", "#e1bee7", "#6a1b9a"),
        ("--sw 100\n(style volume)", "#bbdefb", "#1565c0"),
        ("--stylize 300\n(interpretation)", "#ffe0b2", "#e65100"),
        ("--v 6\n(version pin)", "#c8e6c9", "#2e7d32"),
        ("--ar 2:3\n(frame first)", "#fff9c4", "#f9a825"),
        ("--style raw\n(photo only)", "#ffcdd2", "#c62828"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("Anatomy of a Midjourney prompt with --sref (canonical order, rule 31)",
                 fontsize=12, pad=14)
    x = 0.15
    widths = [2.3, 1.7, 1.25, 1.5, 1.0, 1.0, 1.35]
    for (label, face, edge), w in zip(slots, widths):
        ax.add_patch(FancyBboxPatch((x, 1.7), w, 1.5,
                                    boxstyle="round,pad=0.06,rounding_size=0.12",
                                    facecolor=face, edgecolor=edge, linewidth=1.8))
        ax.text(x + w / 2, 2.45, label, ha="center", va="center",
                fontsize=9, weight="bold", color=edge)
        x += w + 0.12
    ax.text(5.5, 1.15, "subject words  ->  code  ->  knobs  ->  pin  ->  frame  ->  modifiers",
            ha="center", fontsize=10, style="italic", color="#37474f")
    ax.text(5.5, 0.55, prompt, ha="center", fontsize=9,
            family="monospace", color="#263238",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#eceff1",
                      edgecolor="#90a4ae"))
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- self-test
def main():
    subject = "a glass dinosaur on a white podium, studio light"

    # 1. Defaults: the book's modal pair, version pinned, ratio stated.
    p = build_prompt(subject, "3d-cute-vivid")
    assert "--sref 1107378590" in p
    assert "--sw 100" in p and "--stylize 300" in p
    assert "--v 6" in p and "--ar 2:3" in p
    assert validate_prompt(p) == [], validate_prompt(p)

    # 2. Photorealism family adds --style raw; 3D family does not.
    p_photo = build_prompt(subject, "photorealism-cinematic")
    assert "--style raw" in p_photo and "--sref 3795908053" in p_photo
    assert "--style raw" not in p

    # 3. Lowering --sw is the first fix when style overwhelms subject.
    p_quiet = build_prompt(subject, "3d-cute-vivid", sw=50)
    assert "--sw 50" in p_quiet and validate_prompt(p_quiet) == []

    # 4. Extreme corner is flagged, not silently accepted.
    p_max = build_prompt(subject, "illustration-linear", sw=1000, stylize=1000)
    issues = validate_prompt(p_max)
    assert any("extreme" in i for i in issues), issues

    # 5. Missing version pin and missing ratio are flagged.
    assert validate_prompt("a cat --sref 1107378590 --sw 100") != []
    assert any("version" in i for i in
               validate_prompt("a cat --sref 1107378590 --sw 100 --ar 2:3"))

    # 6. --tile without a pattern subject is flagged; with one it passes.
    p_tile_bad = build_prompt(subject, "illustration-linear", tile=True)
    assert any("--tile" in i for i in validate_prompt(p_tile_bad))
    p_tile_ok = build_prompt("a pattern of colorful cartoon cats",
                             "illustration-linear", tile=True)
    assert validate_prompt(p_tile_ok) == [], validate_prompt(p_tile_ok)

    # 7. Consistency test: one subject, three families, identical knobs.
    tests = consistency_test(subject, ["3d-cute-vivid",
                                       "photorealism-cinematic",
                                       "illustration-linear"])
    assert len(tests) == 3
    assert all("--sw 100 --stylize 300 --v 6 --ar 2:3" in t for t in tests)
    assert len({t.split("--sref ")[1].split(" ")[0] for t in tests}) == 3

    # 8. Unknown family / invented code is refused.
    try:
        build_prompt(subject, "no-such-family")
        raise AssertionError("unknown family was accepted")
    except ValueError:
        pass

    figure_sw_stylize_grid(os.path.join(HERE, "sw_stylize_grid.png"))
    figure_sref_anatomy(os.path.join(HERE, "sref_anatomy.png"))
    for name in ("sw_stylize_grid.png", "sref_anatomy.png"):
        assert os.path.getsize(os.path.join(HERE, name)) > 10000, name

    print("Example prompt (3D cute vivid):")
    print("  " + p)
    print("Example prompt (photorealism cinematic):")
    print("  " + p_photo)
    print("Consistency test — same subject, 3 families:")
    for t in tests:
        print("  " + t)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
