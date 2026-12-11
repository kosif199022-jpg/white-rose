#!/usr/bin/env python3
"""Rosenberg, A Guide to Flower Painting in Water Colours (1867).

Original code written for the Living Pen lesson
archive/rosenberg-guide-flower-painting.md. It executes the book's
procedures as computable models:

* flower structure: calyx piece counts (Eschscholtzia 1, Poppy 2,
  Lily 3, Rose 5), corolla petal counts (3, 4 cruciform, 5), and the
  stalk rule (constant thickness, tapering only at junctions)
* the leaf: central rib with side veins branching alternately or in
  pairs, leaflets vs lobes vs serrated edge, veins sunken above and
  projecting below
* the wash: start left and uppermost, work down to the right, keep
  the brush supplied, convex advancing edge, never work back;
  an empty brush mid-wash leaves a ragged dark line
* colour theory: three primaries, secondaries from pairs, the third
  primary as antagonist (red subdues green, yellow subdues purple,
  blue subdues orange); chrome yellows 1/2/3 give falling green
  brilliancy with Antwerp blue
* worked examples: the Cabbage Rose in extract of madder carmine
  (flat touches, never retouch wet) and the White Lily with its
  light-and-shade scale compressed because the highlights are
  brighter than the paper
* composition: greatest light in the centre against the deepest
  shade, warm masses opposed to cool, greatest contrast as
  greatest harmony, foreshortening of a leaflet by viewing angle

Stdlib + matplotlib only. No book text is reproduced.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- structure
# Ch. I: calyx of one piece (Eschscholtzia), two (Poppy), three (Lily),
# five (Rose); corolla of three petals (Lily), four cruciform (Stocks),
# five (Pelargonium, Nasturtium, Sweet Pea).
CALYX_PIECES = [
    ("Eschscholtzia", 1),
    ("Poppy", 2),
    ("Lily", 3),
    ("Rose", 5),
]
COROLLA_PETALS = [
    ("Lily", 3),
    ("Stocks (cruciform)", 4),
    ("Pelargonium", 5),
    ("Nasturtium", 5),
    ("Sweet Pea", 5),
]


def stalk_thickness(position, junctions=(0.0, 1.0)):
    """Stalk thickness along its length: constant except at junctions.

    The book's rule: a stalk never tapers like a snake; it keeps the
    same thickness throughout, except just at its junction with the
    main stem or with the blossom itself.
    """
    if position in junctions:
        return 0.55
    return 1.0


# -------------------------------------------------------------------- leaf
# Ch. I, "The Leaf": a central rib, side veins branching alternately
# or in pairs, supplementary veins crossing until the whole leaf is
# one mass of network; veins projecting below, sunken like grooves
# above; leaves of one piece, of leaflets, lobed, or serrated.
def leaf_veins(n_side=6):
    """Side-vein angles (degrees from the central rib), alternating."""
    return [28.0 + 4.0 * i for i in range(n_side)]


def foreshortened_width(true_width, angle_deg):
    """Apparent width of a leaflet seen lengthways at an angle.

    The book's illustration: looked at lengthways, edge toward the
    eye, a rose leaflet appears much narrower than it really is.
    """
    return true_width * math.cos(math.radians(angle_deg))


# -------------------------------------------------------------------- wash
# Ch. II: fill the brush moderately full, start at the left and
# uppermost extremity, work downwards to the right, keep the brush
# supplied, keep a convex advancing edge, never work back.
WASH_STEPS = ["top-left", "top-right", "middle", "bottom-right"]


def brush_level_after(steps, start=1.0, use_per_step=0.26, refill=True):
    """Brush colour level across a wash; refills keep it above zero."""
    level = start
    levels = [level]
    for _ in steps:
        level = max(0.0, level - use_per_step)
        if refill and level < 0.45:
            level = 1.0
        levels.append(round(level, 2))
    return levels


def ragged_line_risk(level):
    """True when the brush runs dry mid-wash: fresh colour then runs
    into the nearly dry part and leaves a ragged dark line."""
    return level <= 0.05


# ------------------------------------------------------------------- colour
# Ch. II: three primaries only; orange = red + yellow, green = blue +
# yellow, purple = red + blue. The third primary is the antagonist:
# red subdues green, yellow subdues purple, blue subdues orange.
PRIMARIES = ["red", "yellow", "blue"]
SECONDARIES = {
    "orange": ("red", "yellow", "blue"),
    "green": ("blue", "yellow", "red"),
    "purple": ("red", "blue", "yellow"),
}
# Chrome yellows 1, 2, 3 with Antwerp blue: brilliancy falls as the
# red content of the chrome rises (1 resplendent, 2 less, 3 dull).
CHROME_GREEN_BRILLIANCY = {"chrome 1": 1.00, "chrome 2": 0.62, "chrome 3": 0.28}


def antagonist_of(secondary):
    """The primary that subdues a secondary colour."""
    return SECONDARIES[secondary][2]


def green_brilliancy(chrome):
    return CHROME_GREEN_BRILLIANCY[chrome]


# ------------------------------------------------------- rose and white lily
# Ch. III: the Cabbage Rose in extract of madder carmine -- wash on at
# once to the required depth, or flat touches close together, never
# retouch whilst wet. Shadows: cobalt + gamboge or chrome 1/2.
# The White Lily: highlights brighter than the paper, so the scale
# is compressed -- highlights indicated by a pale grey wash.
ROSE_SHADOW_RECIPE = ["cobalt", "gamboge or chrome 1/2", "madder carmine"]
LILY_GREY_WASH = ["cobalt", "madder pink", "gamboge"]


def compressed_scale(natural_contrast, paper_limit=1.0):
    """Compress the natural light/shade scale to what the paper allows.

    The lily's highlights exceed the paper's white, so the painter
    indicates rather than develops them and keeps the shadows at
    their real depth -- a smaller sacrifice of truth than deepening
    every shadow to match.
    """
    if natural_contrast <= paper_limit:
        return natural_contrast
    return paper_limit + 0.25 * (natural_contrast - paper_limit)


# -------------------------------------------------------------- composition
# Ch. IV: greatest light in the centre of the group, brought into
# contrast with the deepest shade; warm masses opposed to cool ones;
# the colours that most subdue each other when mixed give the
# greatest contrast -- greatest contrast is greatest harmony.
def contrast_gain(light, shade):
    """Pictorial force from centre light set against deepest shade."""
    return round(light * shade, 2)


# ------------------------------------------------------------------- figures
def fig_structure(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    ax = axes[0]
    names = [n for n, _ in CALYX_PIECES]
    counts = [c for _, c in CALYX_PIECES]
    ax.bar(names, counts, color="#7A9A5B")
    ax.set_title("Calyx pieces")
    ax.set_ylabel("pieces")
    ax.set_ylim(0, 6)
    for i, c in enumerate(counts):
        ax.text(i, c + 0.15, str(c), ha="center")
    ax = axes[1]
    names = [n for n, _ in COROLLA_PETALS]
    petals = [p for _, p in COROLLA_PETALS]
    ax.bar(names, petals, color="#C65D7B")
    ax.set_title("Corolla petals")
    ax.set_ylabel("petals")
    ax.set_ylim(0, 6)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    for i, p in enumerate(petals):
        ax.text(i, p + 0.15, str(p), ha="center")
    ax = axes[2]
    xs = [i / 20.0 for i in range(21)]
    th = [stalk_thickness(round(x, 2)) for x in xs]
    ax.plot(xs, th, color="#4A6B2F", lw=3)
    ax.fill_between(xs, 0, th, color="#8FBF6A", alpha=0.5)
    ax.set_title("Stalk: no snake taper")
    ax.set_xlabel("position along stalk")
    ax.set_ylabel("thickness")
    ax.set_ylim(0, 1.3)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_leaf(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    ax = axes[0]
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Leaf: rib + veins")
    t = [i / 40.0 for i in range(41)]
    outline_x = [0.9 * math.sin(math.pi * v) for v in t]
    outline_y = [-1.5 + 3.0 * v for v in t]
    ax.plot(outline_x, outline_y, color="#2F6B2F", lw=2)
    ax.plot([-x for x in outline_x], outline_y, color="#2F6B2F", lw=2)
    ax.plot([0, 0], [-1.5, 1.5], color="#2F6B2F", lw=2.5)
    for i, ang in enumerate(leaf_veins()):
        y = -1.1 + i * 0.42
        reach = 0.9 * math.sin(math.pi * (y + 1.5) / 3.0)
        dx = reach * math.cos(math.radians(ang))
        dy = reach * math.sin(math.radians(ang)) * 0.45
        ax.plot([0, dx], [y, y + dy], color="#5B8C4A", lw=1.2)
        ax.plot([0, -dx], [y, y + dy], color="#5B8C4A", lw=1.2)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("One piece / leaflets / lobes")
    for cx, label, kind in [(2, "single", 0), (5, "leaflets", 1), (8, "lobed", 2)]:
        if kind == 0:
            ax.add_patch(Ellipse((cx, 6), 2.2, 4.5, fc="#7FB069", ec="#2F6B2F"))
        elif kind == 1:
            for k, off in enumerate([-1.1, 0, 1.1]):
                ax.add_patch(Ellipse((cx + off, 6), 1.0, 3.6,
                                     angle=-18 * off, fc="#7FB069", ec="#2F6B2F"))
        else:
            for k in range(3):
                ax.add_patch(Wedge((cx, 4 + k * 1.6), 1.3, 20, 160,
                                   fc="#7FB069", ec="#2F6B2F"))
        ax.text(cx, 2.2, label, ha="center")
    ax = axes[2]
    xs = [a for a in range(0, 91, 15)]
    ws = [foreshortened_width(1.0, a) for a in xs]
    ax.plot(xs, ws, marker="o", color="#2F6B2F")
    ax.set_title("Leaflet foreshortened")
    ax.set_xlabel("viewing angle (deg)")
    ax.set_ylabel("apparent width")
    ax.set_ylim(0, 1.1)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_wash(path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Wash: left-top to bottom-right")
    ax.add_patch(Rectangle((1, 1), 8, 5, fc="#FDF6E3", ec="#8A7B52"))
    pts = [(1.5, 5.5), (8.5, 5.5), (8.5, 3.5), (1.5, 3.5), (1.5, 1.5), (8.5, 1.5)]
    for a, b in zip(pts[:-1], pts[1:]):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="->",
                                     mutation_scale=14, color="#2F5FB0", lw=2))
    ax.text(1.5, 6.3, "start: left, uppermost", fontsize=9, color="#2F5FB0")
    ax.text(5.0, 0.35, "convex edge, never work back", ha="center", fontsize=9)
    ax = axes[1]
    steps = list(range(len(WASH_STEPS) + 1))
    kept = brush_level_after(WASH_STEPS, refill=True)
    dry = brush_level_after(WASH_STEPS, refill=False)
    ax.plot(steps, kept, marker="o", label="refilled brush", color="#2F5FB0")
    ax.plot(steps, dry, marker="x", label="no refill: runs dry", color="#B03030")
    ax.axhline(0.05, color="#B03030", ls="--", lw=1)
    ax.text(0.1, 0.09, "ragged dark line below this", color="#B03030", fontsize=8)
    ax.set_title("Brush level across a wash")
    ax.set_xlabel("wash step")
    ax.set_ylabel("colour in brush")
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_colour(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Three primaries")
    prim = {"red": (5, 7.5, "#C03028"), "yellow": (2.5, 3.0, "#E8C832"),
            "blue": (7.5, 3.0, "#2F5FB0")}
    for name, (x, y, c) in prim.items():
        ax.add_patch(plt.Circle((x, y), 1.3, fc=c, ec="white", lw=2))
        ax.text(x, y, name, ha="center", va="center", color="white", fontsize=9)
    ax.text(5, 5.2, "orange", ha="center", fontsize=8)
    ax.text(3.4, 4.6, "green", ha="center", fontsize=8)
    ax.text(6.6, 4.6, "purple", ha="center", fontsize=8)
    ax = axes[1]
    pairs = ["green\n(red kills it)", "purple\n(yellow kills it)", "orange\n(blue kills it)"]
    vals = [1.0, 1.0, 1.0]
    ax.bar(pairs, vals, color=["#5B8C4A", "#7B5BA6", "#E07B28"])
    ax.set_title("Antagonist subdues the secondary")
    ax.set_ylim(0, 1.25)
    ax = axes[2]
    names = list(CHROME_GREEN_BRILLIANCY.keys())
    vals = [CHROME_GREEN_BRILLIANCY[n] for n in names]
    ax.bar(names, vals, color=["#3E7A2E", "#6B9A4A", "#A8B88A"])
    ax.set_title("Green brilliancy: chrome 1/2/3")
    ax.set_ylabel("brilliancy")
    ax.set_ylim(0, 1.15)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.05, f"{v:.2f}", ha="center")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_rose_lily(path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Cabbage Rose: madder carmine")
    for ring, (r, col) in enumerate([(3.1, "#8E1F2F"), (2.3, "#A92A3C"),
                                     (1.5, "#C04556"), (0.8, "#D96A78")]):
        ax.add_patch(Wedge((5, 5), r, 0, 360, width=0.75, fc=col, ec="white"))
    ax.text(5, 5, "centre:\nlake after\nmadder depth", ha="center",
            va="center", fontsize=8, color="white")
    ax.text(5, 0.4, "flat touches, never retouch wet", ha="center", fontsize=9)
    ax = axes[1]
    labels = ["natural\nscale", "compressed\nscale (lily)"]
    natural = [1.6, 0.0]
    compressed = [compressed_scale(1.6), 0.0]
    x = [0, 1]
    ax.bar([i - 0.2 for i in x], [1.6, compressed_scale(1.6)],
           width=0.4, label="highlight contrast", color="#D9D9D9",
           edgecolor="#555555")
    ax.bar([i + 0.2 for i in x], [0.9, 0.9], width=0.4,
           label="shadow depth (real)", color="#5B5B7A")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title("White Lily: scale compressed")
    ax.set_ylabel("contrast vs paper")
    ax.set_ylim(0, 1.9)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_composition(path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Centre light vs deepest shade")
    ax.add_patch(Rectangle((0, 0), 10, 10, fc="#3A3A55"))
    ax.add_patch(plt.Circle((5, 5), 3.2, fc="#FFF6D8", ec="#E8C832", lw=2))
    ax.add_patch(plt.Circle((5, 5), 1.6, fc="#FFFFFF", ec="none"))
    ax.text(5, 9.2, "greatest light in the centre", ha="center", color="white")
    ax.text(5, 0.6, "deepest shade around it", ha="center", color="white")
    ax = axes[1]
    cats = ["warm\nmass", "cool\nmass", "mingled\nbrilliancy"]
    vals = [0.8, 0.8, 1.0]
    ax.bar(cats, vals, color=["#E07B28", "#2F5FB0", "#C65D7B"])
    ax.set_title("Warm opposed to cool")
    ax.set_ylabel("pictorial force")
    ax.set_ylim(0, 1.2)
    ax.text(1, 1.08, "greatest contrast = greatest harmony",
            ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    print("calyx pieces:", CALYX_PIECES)
    print("corolla petals:", COROLLA_PETALS)
    print("stalk thickness mid / at junction:",
          stalk_thickness(0.5), stalk_thickness(0.0))
    print("leaf side-vein angles:", leaf_veins())
    print("foreshortened width at 0/45/75 deg:",
          [round(foreshortened_width(1.0, a), 2) for a in (0, 45, 75)])
    print("wash steps:", WASH_STEPS)
    print("brush level, refilled:", brush_level_after(WASH_STEPS, refill=True))
    print("brush level, no refill:", brush_level_after(WASH_STEPS, refill=False))
    print("ragged line risk at level 0.0:", ragged_line_risk(0.0))
    print("primaries:", PRIMARIES)
    for sec in ("orange", "green", "purple"):
        print(f"antagonist of {sec}:", antagonist_of(sec))
    print("chrome green brilliancy:",
          {k: green_brilliancy(k) for k in CHROME_GREEN_BRILLIANCY})
    print("rose shadow recipe:", ROSE_SHADOW_RECIPE)
    print("lily grey wash:", LILY_GREY_WASH)
    print("compressed lily scale (natural 1.6):",
          round(compressed_scale(1.6), 2))
    print("contrast gain (light 1.0, shade 0.9):", contrast_gain(1.0, 0.9))

    figures = [
        ("rosenberg_fig1_structure.png", fig_structure),
        ("rosenberg_fig2_leaf.png", fig_leaf),
        ("rosenberg_fig3_wash.png", fig_wash),
        ("rosenberg_fig4_colour.png", fig_colour),
        ("rosenberg_fig5_rose_lily.png", fig_rose_lily),
        ("rosenberg_fig6_composition.png", fig_composition),
    ]
    for name, func in figures:
        path = os.path.join(HERE, name)
        func(path)
        size = os.path.getsize(path)
        assert size > 0, name
        print(f"figure OK: {name} ({size} bytes)")

    # checks: the book's own numbers must come out of the models
    assert [c for _, c in CALYX_PIECES] == [1, 2, 3, 5]
    assert sorted({p for _, p in COROLLA_PETALS}) == [3, 4, 5]
    assert stalk_thickness(0.5) == 1.0 and stalk_thickness(0.0) == 0.55
    assert ragged_line_risk(0.0) is True
    assert ragged_line_risk(0.5) is False
    assert min(brush_level_after(WASH_STEPS, refill=True)) > 0.05
    assert min(brush_level_after(WASH_STEPS, refill=False)) <= 0.05
    assert antagonist_of("green") == "red"
    assert antagonist_of("purple") == "yellow"
    assert antagonist_of("orange") == "blue"
    assert green_brilliancy("chrome 1") > green_brilliancy("chrome 2") > green_brilliancy("chrome 3")
    assert compressed_scale(1.6) < 1.6
    assert compressed_scale(0.8) == 0.8
    print("checks passed")


if __name__ == "__main__":
    main()
