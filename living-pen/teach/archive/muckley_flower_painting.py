#!/usr/bin/env python3
"""Muckley, A Manual on Flower Painting in Oil Colours from Nature (1880s).

Original code written for the Living Pen lesson
archive/muckley-manual-flower-painting.md. It executes the book's
procedures as computable models:

* palette order (warm at top, cold and dark at bottom, white in the middle)
* the white rose's ten tints (three + three + three + one brightest)
* glazing over a white ground vs mixing white into the pigment
  (blue loses its richness when white is mixed in)
* white vs dark grounds and the reflecting power of the ground
* flower-form construction: daffodil (six outer petals + trumpet),
  primula (five petals), rose (concentric petal arcs)
* the working clock: a rose takes 7-9 hours in one sitting;
  a daffodil stays still 12-15 hours; the three plates took 2+2+4 days.

Stdlib + matplotlib only. No book text is reproduced.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
# Ch. "How to Set the Palette": brightest and warmest at the top,
# descending gradually to the colder and darkest; white in the middle.
PALETTE_ORDER = [
    ("Yellows (bright & dull)", "#E8C832"),
    ("Oranges (bright & dull)", "#E07B28"),
    ("Reds incl. Madders", "#B03030"),
    ("Blues (light & dark)", "#2F5FB0"),
    ("Browns", "#6B4A2A"),
    ("Blacks", "#1A1A1A"),
]
WHITE_SLOT = "White (middle)"


def palette_order():
    """Return the palette order, warm at top to dark at bottom."""
    return [name for name, _ in PALETTE_ORDER]


# ------------------------------------------------------------- white rose
# Ch. "White Roses": three tints Raw Umber + Blue Black + White;
# three Yellow Ochre + Blue Black + White; three very light
# Ivory Black + Cadmium Yellow + White; one brightest lights
# Zinc White slightly tinted with Cadmium Yellow.
def white_rose_tints():
    def mix(base, white, depth):
        # depth 0..1: 0 = lightest, 1 = deepest of its family
        return tuple(round(b + (w - b) * (1.0 - depth) * 0.85) for b, w in zip(base, white))

    white = (245, 244, 238)
    families = [
        ("Raw Umber + Blue Black", (74, 58, 44)),
        ("Yellow Ochre + Blue Black", (146, 108, 52)),
        ("Ivory Black + Cadmium Yellow", (96, 92, 70)),
    ]
    tints = []
    for name, base in families:
        for depth, tag in ((0.85, "deep"), (0.55, "mid"), (0.25, "light")):
            tints.append((f"{name} ({tag})", mix(base, white, depth)))
    tints.append(("Brightest lights: Zinc White + Cadmium Yellow",
                  (250, 246, 214)))
    return tints


# ------------------------------------------------------------------ glaze
# Ch. "Blue Flowers": white mixed with blue changes the quality of the
# blue entirely; to keep a full bright blue, glaze the pure pigment
# over a very white ground. Model: chroma falls as white is mixed in.
def blue_chroma(white_fraction):
    """Chroma of a blue as white is mixed in (1.0 = pure pigment)."""
    return max(0.0, 1.0 - 0.85 * white_fraction)


def glaze_value(pigment_value, ground_value):
    """Light returned by a transparent glaze over a ground.

    A transparent layer lets the ground shine through, so the
    returned value is roughly pigment * ground.
    """
    return pigment_value * ground_value


# ----------------------------------------------------------------- flower
def daffodil_petals(n=6):
    """Six outer petals of a daffodil, evenly spaced around the trumpet."""
    return [i * 360.0 / n for i in range(n)]


def primula_petals(n=5):
    """Five petals of a primula, evenly spaced."""
    return [i * 360.0 / n for i in range(n)]


def rose_petal_rings(rings=4, petals_per_ring=(5, 6, 7, 8)):
    """A rose built as concentric rings of overlapping petals."""
    return list(petals_per_ring[:rings])


def working_clock():
    """The book's working clock, in hours / days."""
    return {
        "rose_one_sitting_hours": (7, 9),
        "daffodil_still_hours": (12, 15),
        "plate_days": [2, 2, 4],  # plates 1, 2, 3
    }


# ---------------------------------------------------------------- figures
def fig_palette(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    ax = axes[0]
    ax.set_title("Palette order: warm top -> cold/dark bottom")
    for i, (name, colour) in enumerate(PALETTE_ORDER):
        y = len(PALETTE_ORDER) - i
        ax.add_patch(plt.Rectangle((0, y - 0.8), 1.0, 0.7, color=colour))
        ax.text(1.15, y - 0.45, name, va="center", fontsize=9)
    ax.text(0.5, 0.15, WHITE_SLOT, ha="center", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.3", fc="#F5F4EE", ec="grey"))
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0, len(PALETTE_ORDER) + 1)
    ax.axis("off")

    ax = axes[1]
    ax.set_title("White rose: the ten tints")
    for i, (name, rgb) in enumerate(white_rose_tints()):
        y = len(white_rose_tints()) - i
        ax.add_patch(plt.Rectangle((0, y - 0.8), 1.0, 0.7,
                                   color=[c / 255.0 for c in rgb],
                                   ec="grey", lw=0.5))
        ax.text(1.15, y - 0.45, name, va="center", fontsize=8)
    ax.set_xlim(0, 5.2)
    ax.set_ylim(0, len(white_rose_tints()) + 1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def _petal(ax, cx, cy, angle_deg, length, width, colour, ec="#333333"):
    t = math.radians(angle_deg)
    dx, dy = math.cos(t), math.sin(t)
    px, py = -dy, dx  # perpendicular
    tip = (cx + dx * length, cy + dy * length)
    base_l = (cx + px * width * 0.5, cy + py * width * 0.5)
    base_r = (cx - px * width * 0.5, cy - py * width * 0.5)
    mid_l = (cx + dx * length * 0.55 + px * width * 0.62,
             cy + dy * length * 0.55 + py * width * 0.62)
    mid_r = (cx + dx * length * 0.55 - px * width * 0.62,
             cy + dy * length * 0.55 - py * width * 0.62)
    ax.add_patch(Polygon([(cx, cy), base_l, mid_l, tip, mid_r, base_r],
                         closed=True, fc=colour, ec=ec, lw=0.8))


def fig_daffodil(path):
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.0))
    # Daffodil: six outer petals + trumpet
    ax = axes[0]
    ax.set_title("Daffodil: 6 outer petals + trumpet")
    for a in daffodil_petals():
        _petal(ax, 0, 0, a + 90, 1.0, 0.42, "#F2D13D")
    ax.add_patch(Ellipse((0, 0), 0.55, 0.62, fc="#E8960F",
                         ec="#8A5A00", lw=1.2))
    ax.add_patch(Ellipse((0, 0), 0.28, 0.34, fc="#C97A06", ec="none"))
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    # Primula: five petals
    ax = axes[1]
    ax.set_title("Primula: 5 petals, glazed pink")
    for a in primula_petals():
        _petal(ax, 0, 0, a + 90, 1.0, 0.55, "#E58AA8")
    ax.add_patch(Ellipse((0, 0), 0.30, 0.30, fc="#F2D13D", ec="#8A6D00"))
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    # Rose: concentric rings of petals
    ax = axes[2]
    ax.set_title("Rose: concentric petal rings 5-6-7-8")
    rings = rose_petal_rings()
    colours = ["#C22E4E", "#D14A68", "#DE6B85", "#EA93A6"]
    for r, (count, colour) in enumerate(zip(rings, colours)):
        radius = 0.30 + 0.22 * r
        for k in range(count):
            a = 360.0 * k / count + 18 * r
            _petal(ax, radius * math.cos(math.radians(a + 90)) * 0.25,
                   radius * math.sin(math.radians(a + 90)) * 0.25,
                   a + 90, radius, 0.34, colour)
    ax.add_patch(Ellipse((0, 0), 0.30, 0.30, fc="#8E1F38", ec="none"))
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_glaze(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    ax = axes[0]
    ax.set_title("Blue: glaze over white keeps chroma;\nwhite mixed in kills it")
    xs = [0.0, 0.25, 0.5, 0.75, 1.0]
    ax.plot(xs, [blue_chroma(x) for x in xs], "o-", color="#2F5FB0", lw=2)
    for x in xs:
        ax.text(x, blue_chroma(x) + 0.05, f"{blue_chroma(x):.2f}",
                ha="center", fontsize=9)
    ax.set_xlabel("white mixed into the blue (fraction)")
    ax.set_ylabel("chroma (1.0 = pure pigment)")
    ax.set_ylim(0, 1.15)
    ax.grid(True, alpha=0.3)

    ax = axes[1]
    ax.set_title("Ground: white ground reflects;\ndark ground swallows colour")
    grounds = [("white ground", 0.95), ("dark ground", 0.25)]
    pigment = 0.8
    vals = [glaze_value(pigment, g) for _, g in grounds]
    bars = ax.bar([n for n, _ in grounds], vals, color=["#F5F4EE", "#3A3A3A"],
                  edgecolor="grey")
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.03, f"{v:.2f}",
                ha="center", fontsize=10)
    ax.set_ylabel("light returned (pigment 0.80)")
    ax.set_ylim(0, 1.0)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_composition(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    ax = axes[0]
    ax.set_title("Sky background: triangular composition")
    ax.add_patch(Polygon([(0.1, 0.1), (0.9, 0.1), (0.5, 0.95)],
                         closed=True, fc="#CFE3F2", ec="#2F5FB0", lw=1.5))
    ax.add_patch(Polygon([(0.1, 0.1), (0.9, 0.1), (0.5, 0.45)],
                         closed=True, fc="#5A4632", ec="none", alpha=0.85))
    ax.text(0.5, 0.72, "sky = general light", ha="center", fontsize=9)
    ax.text(0.5, 0.28, "lower part = dark / middle tint", ha="center",
            fontsize=9)
    ax.text(0.5, 0.06, "darkest parts near the bottom", ha="center",
            fontsize=8, style="italic")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Opposition: brightest light against greatest dark")
    ax.add_patch(plt.Rectangle((0.05, 0.1), 0.9, 0.8, fc="#2E2A26", ec="none"))
    ax.add_patch(Wedge((0.5, 0.5), 0.30, 0, 360, fc="#F5F4EE", ec="none"))
    ax.add_patch(Wedge((0.5, 0.5), 0.30, 0, 360, fc="none", ec="#2E2A26"))
    ax.text(0.5, 0.5, "chief\nlight", ha="center", va="center", fontsize=9)
    ax.text(0.5, 0.93, "small dark beside the light only —\nelse the effect is a spot",
            ha="center", fontsize=8, style="italic")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    print("palette order (warm -> dark):", " > ".join(palette_order()))
    print("white in the middle:", WHITE_SLOT)
    tints = white_rose_tints()
    print(f"white rose tints: {len(tints)}")
    for name, rgb in tints:
        print(f"  {name}: rgb{rgb}")
    print("blue chroma, white mixed 0/0.25/0.5/0.75/1.0:",
          [round(blue_chroma(x), 2) for x in (0, 0.25, 0.5, 0.75, 1.0)])
    print("glaze over white ground (pigment 0.80):",
          round(glaze_value(0.80, 0.95), 2))
    print("glaze over dark ground (pigment 0.80):",
          round(glaze_value(0.80, 0.25), 2))
    print("daffodil petals:", daffodil_petals())
    print("primula petals:", primula_petals())
    print("rose petal rings:", rose_petal_rings(),
          "total petals:", sum(rose_petal_rings()))
    clock = working_clock()
    print("rose, one sitting (hours):",
          f"{clock['rose_one_sitting_hours'][0]}-"
          f"{clock['rose_one_sitting_hours'][1]}")
    print("daffodil stays still (hours):",
          f"{clock['daffodil_still_hours'][0]}-"
          f"{clock['daffodil_still_hours'][1]}")
    print("plate schedule (days):", clock["plate_days"],
          "total:", sum(clock["plate_days"]))

    figs = [
        ("muckley_fig1_palette.png", fig_palette),
        ("muckley_fig2_flowers.png", fig_daffodil),
        ("muckley_fig3_glaze.png", fig_glaze),
        ("muckley_fig4_composition.png", fig_composition),
    ]
    for name, fn in figs:
        path = os.path.join(HERE, name)
        fn(path)
        size = os.path.getsize(path)
        assert size > 5000, f"{name} too small: {size}"
        print(f"figure OK: {name} ({size} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
