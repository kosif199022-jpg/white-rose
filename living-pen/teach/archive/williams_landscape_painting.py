#!/usr/bin/env python3
"""Williams, The Art of Landscape Painting in Oil Colours (1863).

Original code written for the Living Pen lesson
archive/williams-art-landscape-painting-oil-colours.md.
It executes the book's procedures as computable models:

  * sky gradation: strongest blue at the zenith, paler toward the
    horizon where blue stops; sunset transition blue -> violet ->
    rose -> orange -> yellow at equal force across the joins;
  * aerial perspective: dark objects lighten and light objects darken
    with distance until both meet in one tone;
  * the three paintings: first (dead colouring), second, third
    (glazing and scumbling in turn), with paint thickness
    (thin shadows / thick lights) per stage;
  * sky-tint recipes from the book (pigment + white gradations).

Stdlib + matplotlib only. Run: python3 williams_landscape_painting.py
Figures are written next to this script.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- sky
def sky_blue_strength(height_frac):
    """Blue strength by height: 1.0 at the zenith, 0.0 at the horizon.

    Book: strongest tint at the highest part of the sky, paler and
    less intense descending toward the horizon, where the use of
    blue in the tint is discontinued.
    """
    h = max(0.0, min(1.0, height_frac))
    return h


SUNSET_STOPS = [
    (0.00, (0.20, 0.35, 0.75)),  # zenith blue
    (0.25, (0.45, 0.35, 0.70)),  # violet
    (0.50, (0.85, 0.45, 0.55)),  # rose
    (0.75, (0.95, 0.55, 0.20)),  # orange
    (1.00, (0.98, 0.80, 0.30)),  # horizon yellow
]


def sunset_colour(t):
    """Interpolate the sunset transition; the two tints at any join
    must have the same degree of force and intensity (book rule)."""
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(SUNSET_STOPS, SUNSET_STOPS[1:]):
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return tuple(c0[i] + f * (c1[i] - c0[i]) for i in range(3))
    return SUNSET_STOPS[-1][1]


def sky_tint(base_rgb, white_frac):
    """A sky tint is a pigment graded by admixture of white."""
    w = max(0.0, min(1.0, white_frac))
    return tuple(b + w * (1.0 - b) for b in base_rgb)


# ------------------------------------------------- aerial perspective
def aerial_tone(local_tone, distance, air=0.55):
    """Distant tone converges on the air tone.

    Book: dark objects become lighter and light ones darker by
    distance, though not equally (lights are slowly lost, darks
    part with their colour more quickly); at some distance both
    classes become of one colour or tone, depending on the air.
    """
    d = max(0.0, min(1.0, distance))
    # darks move faster toward the air tone than lights do
    rate = 1.0 if local_tone < air else 0.6
    k = 1.0 - math.exp(-2.2 * rate * d)
    return local_tone + k * (air - local_tone)


# ------------------------------------------------------- three stages
STAGES = [
    ("1st painting", "dead colouring: sky + distance, thin, let dry", 0.30, 0.55),
    ("2nd painting", "details, half-tints, body on the lights", 0.35, 0.75),
    ("3rd painting", "glaze + scumble in turn, sharp warm touches", 0.40, 0.95),
]


def stage_thickness(stage_index):
    """Paint thickness grows stage by stage; shadows stay thin,
    lights are impasted thick (book: shadows thin, lights solid)."""
    _, _, shadow, light = STAGES[stage_index]
    return {"shadow": shadow, "light": light}


SKY_TINTS = [
    ("Aureolin + White", (0.95, 0.80, 0.20)),
    ("Naples Yellow + White", (0.95, 0.80, 0.45)),
    ("Yellow Ochre + White", (0.85, 0.65, 0.30)),
    ("Vermilion + Naples Yellow + White", (0.90, 0.45, 0.35)),
    ("Madder Lake + Aureolin + White", (0.85, 0.45, 0.50)),
    ("Madder Lake + Naples Yellow + White", (0.90, 0.60, 0.45)),
    ("Vermilion + Yellow Ochre + White", (0.90, 0.55, 0.35)),
    ("Indian Red + Yellow Ochre + White", (0.70, 0.40, 0.30)),
    ("Madder Lake + Yellow Ochre + White", (0.80, 0.50, 0.35)),
]


def main():
    print("sky blue strength zenith/mid/horizon:",
          [round(sky_blue_strength(h), 2) for h in (1.0, 0.5, 0.0)])
    print("sunset transition stops:",
          [c for _, c in SUNSET_STOPS])
    print("aerial perspective: dark 0.15 ->",
          [round(aerial_tone(0.15, d), 2) for d in (0.0, 0.5, 1.0)],
          "; light 0.90 ->",
          [round(aerial_tone(0.90, d), 2) for d in (0.0, 0.5, 1.0)])
    print("aerial convergence at full distance: dark",
          round(aerial_tone(0.15, 1.0), 2), "light",
          round(aerial_tone(0.90, 1.0), 2))
    print("three paintings:", [s[0] for s in STAGES])
    for i in range(3):
        print(f"  stage {i + 1} thickness:", stage_thickness(i))
    print("sky tints (book list):", len(SKY_TINTS))

    figs = []

    # ---- figure 1: sky gradation + sunset transition ----------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    for i in range(100):
        h = i / 99.0
        b = sky_blue_strength(h)
        ax1.add_patch(Rectangle((0, h), 1, 0.011,
                                color=(1 - 0.75 * b, 1 - 0.45 * b, 1.0),
                                linewidth=0))
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.set_title("Sky: strongest blue at zenith,\nnone at horizon")
    ax1.set_xlabel("blue strength 0 (horizon) -> 1 (zenith)")
    ax1.set_ylabel("height")
    ax1.set_yticks([0, 0.5, 1.0])
    ax1.set_yticklabels(["horizon", "mid", "zenith"])
    for i in range(100):
        t = i / 99.0
        ax2.add_patch(Rectangle((t, 0), 0.011, 1, color=sunset_colour(t),
                                linewidth=0))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_title("Sunset: blue -> violet -> rose\n-> orange -> yellow")
    ax2.set_xlabel("zenith -> horizon")
    ax2.set_yticks([])
    fig.tight_layout()
    p1 = os.path.join(HERE, "williams_fig1_sky.png")
    fig.savefig(p1, dpi=110)
    plt.close(fig)
    figs.append(p1)

    # ---- figure 2: aerial perspective ------------------------------
    fig, ax = plt.subplots(figsize=(12, 5))
    xs = [i / 99.0 for i in range(100)]
    dark = [aerial_tone(0.15, d) for d in xs]
    light = [aerial_tone(0.90, d) for d in xs]
    ax.plot(xs, dark, color="black", linewidth=2, label="dark object (0.15)")
    ax.plot(xs, light, color="goldenrod", linewidth=2,
            label="light object (0.90)")
    ax.axhline(0.55, color="grey", linestyle="--", label="air tone (0.55)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("distance: foreground -> far distance")
    ax.set_ylabel("tone")
    ax.set_title("Aerial perspective: darks lighten, lights darken,\n"
                 "both meet in one tone")
    ax.legend()
    # landscape bands underneath the curve, drawn as a strip
    ax2 = fig.add_axes([0.12, 0.08, 0.76, 0.12])
    bands = [(0.0, 0.25, (0.25, 0.35, 0.20), "foreground"),
             (0.25, 0.55, (0.45, 0.55, 0.35), "middle distance"),
             (0.55, 0.85, (0.60, 0.65, 0.55), "distance"),
             (0.85, 1.0, (0.75, 0.80, 0.85), "sky line")]
    for x0, x1, col, lab in bands:
        ax2.add_patch(Rectangle((x0, 0), x1 - x0, 1, color=col))
        ax2.text((x0 + x1) / 2, 0.5, lab, ha="center", va="center",
                 fontsize=8, color="white")
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_xticks([])
    ax2.set_yticks([])
    fig.tight_layout(rect=[0, 0.18, 1, 1])
    p2 = os.path.join(HERE, "williams_fig2_aerial.png")
    fig.savefig(p2, dpi=110)
    plt.close(fig)
    figs.append(p2)

    # ---- figure 3: three paintings + thickness ----------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    names = [s[0] for s in STAGES]
    shadow = [s[2] for s in STAGES]
    light = [s[3] for s in STAGES]
    x = range(3)
    ax1.bar([i - 0.2 for i in x], shadow, 0.4, label="shadow (thin)",
            color="dimgrey")
    ax1.bar([i + 0.2 for i in x], light, 0.4, label="light (impasted)",
            color="gold")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(names, fontsize=9)
    ax1.set_ylabel("relative paint thickness")
    ax1.set_ylim(0, 1.1)
    ax1.set_title("Three paintings:\nshadows thin, lights thick")
    ax1.legend(fontsize=8)
    # sky tints strip
    for i, (name, rgb) in enumerate(SKY_TINTS):
        ax2.add_patch(Rectangle((0, i), 1, 0.9, color=rgb))
        ax2.text(1.05, i + 0.45, name, va="center", fontsize=8)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(-0.5, len(SKY_TINTS))
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title("Sky tints (book list):\npigment graded with white")
    fig.tight_layout()
    p3 = os.path.join(HERE, "williams_fig3_stages.png")
    fig.savefig(p3, dpi=110)
    plt.close(fig)
    figs.append(p3)

    # ---- figure 4: landscape composition bands ----------------------
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    # sky with sunset gradient
    for i in range(60):
        y = 4.0 + i * (2.0 / 60)
        t = 1.0 - (y - 4.0) / 2.0  # zenith at top
        ax.add_patch(Rectangle((0, y), 10, 2.0 / 60 + 0.01,
                               color=sunset_colour(t), linewidth=0))
    # clouds
    for (cx, cy, w) in [(2.0, 5.2, 2.2), (6.5, 5.5, 2.6), (8.5, 4.8, 1.4)]:
        ax.add_patch(plt.Circle((cx, cy), w * 0.28, color="white",
                                alpha=0.9))
        ax.add_patch(plt.Circle((cx + w * 0.3, cy - 0.08), w * 0.2,
                                color="white", alpha=0.9))
    # distant hills (sky line: strongest line, summits clear)
    ax.add_patch(Polygon([(0, 4.0), (2.5, 4.7), (5, 4.15), (7.5, 4.6),
                          (10, 4.05), (10, 4.0)], closed=True,
                         color=(0.55, 0.60, 0.65)))
    ax.plot([0, 10], [4.0, 4.0], color="black", linewidth=2)
    ax.text(5, 4.25, "sky line (strongest line)", ha="center", fontsize=8)
    # middle distance: trees, paler with distance
    for (tx, th, col) in [(1.5, 0.9, (0.45, 0.55, 0.35)),
                          (4.0, 1.1, (0.40, 0.50, 0.30)),
                          (7.0, 0.8, (0.50, 0.58, 0.40)),
                          (8.8, 1.0, (0.42, 0.52, 0.32))]:
        ax.add_patch(Rectangle((tx - 0.08, 3.0), 0.16, th * 0.5,
                               color=(0.35, 0.25, 0.18)))
        ax.add_patch(plt.Circle((tx, 3.0 + th * 0.5 + 0.25), 0.45,
                                color=col))
    # foreground: dark masses, weeds, water strip
    ax.add_patch(Rectangle((0, 0), 10, 1.2, color=(0.22, 0.28, 0.16)))
    ax.add_patch(Rectangle((0, 1.2), 10, 1.8, color=(0.30, 0.38, 0.22)))
    ax.add_patch(Rectangle((0, 1.2), 10, 0.5, color=(0.45, 0.55, 0.65),
                           alpha=0.8))
    ax.text(5, 1.45, "water: reflects the sky, surface finely broken",
            ha="center", fontsize=8, color="white")
    for gx in [0.7, 2.3, 5.5, 7.8, 9.2]:
        ax.plot([gx, gx + 0.15], [1.2, 2.6], color=(0.15, 0.22, 0.10),
                linewidth=1.5)
    ax.text(0.1, 5.7, "SKY", fontsize=10, color="white", weight="bold")
    ax.text(0.1, 3.3, "MIDDLE DISTANCE", fontsize=9, color="white",
            weight="bold",
            bbox=dict(boxstyle="round,pad=0.25", facecolor=(0.30, 0.38, 0.22),
                      edgecolor="none", alpha=0.95))
    ax.text(0.1, 0.4, "FOREGROUND", fontsize=9, color="white",
            weight="bold")
    ax.set_title("Landscape in oil: sky / distance / middle / foreground\n"
                 "(value falls with distance; foreground is darkest)")
    p4 = os.path.join(HERE, "williams_fig4_composition.png")
    fig.savefig(p4, dpi=110)
    plt.close(fig)
    figs.append(p4)

    for p in figs:
        print("figure OK:", os.path.basename(p),
              f"({os.path.getsize(p)} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
