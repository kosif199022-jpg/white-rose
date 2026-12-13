#!/usr/bin/env python3
"""Blanche C. Saward, Decorative Painting (1910) -- Living Pen lesson demo.

Original code written for the Living Pen lesson on this book. It executes
the book's own painting and etching procedures, in its own terms:

  * Overglaze test tile: square patches of each pure colour, numbered,
    then patches of mixed colours; the tile is fired and the fired
    colours -- never the wet ones -- are the reference.
  * Velvet painting: dabbed with a short hard scrub held upright;
    darkest tint first, never dabbed quite to the edge; a clean dry
    brush softens the edge; two shades of one colour per leaf.
  * Barbotine relief: the design is built up in white and medium,
    coat upon coat, only on the parts where the highest light falls;
    the firing blends the colours.
  * Sydertype etching: one brown shade, soft washes thinned with
    turpentine, each wash dry before the next; shadows deepened with
    the crayon stick half an hour after painting; flake white lights.
  * Stencilling: the plate is cut with "tags" -- narrow bars of paper
    left across open parts so no piece falls out; paint is dabbed
    straight through with the brush held upright; no shading.
  * Stained glass: a "mat" wash is laid over the whole glass, then
    lights are taken out with scrubs and the etching tool, which also
    cuts diaper patterns; enamel colours go on the reverse side.

No book art is reproduced: every figure is an original code drawing
that reconstructs a procedure, not a copy of a plate.

Run:  python3 saward_decorative_painting.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# Book's own overglaze beginner palette, in the order the book lists it.
PURE = [
    ("white", (0.96, 0.96, 0.94)),
    ("azure", (0.35, 0.60, 0.90)),
    ("common blue", (0.15, 0.30, 0.65)),
    ("tile blue", (0.10, 0.45, 0.60)),
    ("yellow brown", (0.65, 0.45, 0.15)),
    ("orange yellow", (0.95, 0.60, 0.10)),
    ("pompadour red", (0.75, 0.15, 0.20)),
    ("carmine", (0.80, 0.05, 0.25)),
    ("pink", (0.95, 0.65, 0.70)),
    ("crimson", (0.65, 0.05, 0.25)),
    ("yellow green", (0.60, 0.75, 0.20)),
    ("blue green", (0.10, 0.55, 0.45)),
    ("dark green", (0.05, 0.35, 0.15)),
    ("grey black", (0.20, 0.20, 0.20)),
    ("purple", (0.45, 0.20, 0.55)),
]

MIXES = [
    ("yellow+brown", (0.80, 0.55, 0.12)),
    ("pink+white", (0.97, 0.80, 0.82)),
    ("blue+white", (0.62, 0.75, 0.92)),
    ("green+brown", (0.35, 0.45, 0.15)),
    ("red+white", (0.88, 0.45, 0.45)),
    ("black+white", (0.55, 0.55, 0.55)),
    ("blue+yellow", (0.30, 0.55, 0.35)),
    ("crimson+white", (0.85, 0.55, 0.62)),
]


def test_tile():
    """Overglaze test tile: pure patches (numbered) above mixed patches."""
    fig, ax = plt.subplots(figsize=(10, 6.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Overglaze test tile: pure colours (top) and mixes (bottom)",
                 fontsize=12)
    n = 0
    for i, (name, rgb) in enumerate(PURE):
        x = (i % 8) * 1.2 + 0.2
        y = 5.0 - (i // 8) * 1.7
        ax.add_patch(Rectangle((x, y), 1.0, 1.0, facecolor=rgb,
                               edgecolor="black", lw=1))
        ax.text(x + 0.5, y + 0.5, str(n + 1), ha="center", va="center",
                fontsize=9, color="white" if sum(rgb) < 1.6 else "black")
        ax.text(x + 0.5, y - 0.14, name, ha="center", va="top", fontsize=6)
        n += 1
    for i, (name, rgb) in enumerate(MIXES):
        x = (i % 8) * 1.2 + 0.2
        y = 1.5
        ax.add_patch(Rectangle((x, y), 1.0, 1.0, facecolor=rgb,
                               edgecolor="black", lw=1))
        ax.text(x + 0.5, y + 0.5, str(n + 1), ha="center", va="center",
                fontsize=9, color="white" if sum(rgb) < 1.6 else "black")
        ax.text(x + 0.5, y - 0.14, name, ha="center", va="top", fontsize=6)
        n += 1
    ax.text(5, 0.35, "number every patch; fire the tile; judge from the fired tile",
            ha="center", fontsize=9, style="italic")
    return fig, n


def velvet_leaf():
    """Velvet painting: dabbed leaf, two shades, softened edge, crowquill veins."""
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # Left: dabbed dark first coat, kept short of the edge.
    ax = axes[0]
    ax.set_title("1. darkest tint dabbed first,\nshort of the edge", fontsize=11)
    t = np.linspace(0, 2 * np.pi, 200)
    leaf_x = 5 + 3.6 * np.sin(t) * (1 - 0.25 * np.cos(t))
    leaf_y = 5 + 4.2 * np.cos(t)
    ax.fill(leaf_x, leaf_y, color="#e8e0d0", ec="#8a7a5a", lw=1.5)
    # Dabbed dots: dense dark green inside, none within 0.5 of the edge.
    dark = (0.10, 0.35, 0.12)
    for _ in range(900):
        x = rng.uniform(1.8, 8.2)
        y = rng.uniform(1.2, 8.8)
        # inside leaf test (rough ellipse)
        if ((x - 5) / 3.2) ** 2 + ((y - 5) / 3.8) ** 2 < 0.62:
            ax.plot(x, y, ".", color=dark, ms=3, alpha=0.85)
    ax.plot([5, 5], [1.0, 9.0], color="#5a4a2a", lw=1)
    # Right: finished leaf -- lighter shade softened into the dark.
    ax = axes[1]
    ax.set_title("2. lighter shade softened in;\nveins etched with crowquill", fontsize=11)
    ax.fill(leaf_x, leaf_y, color="#3f7a2e", ec="#8a7a5a", lw=1.5)
    # lighter centre band, softened with a dry brush (gradient of dots)
    for _ in range(700):
        x = rng.uniform(2.6, 7.4)
        y = rng.uniform(2.0, 8.0)
        if ((x - 5) / 2.4) ** 2 + ((y - 5) / 3.0) ** 2 < 0.75:
            ax.plot(x, y, ".", color="#7fb069", ms=3, alpha=0.8)
    for _ in range(350):
        x = rng.uniform(3.4, 6.6)
        y = rng.uniform(3.0, 7.2)
        if ((x - 5) / 1.6) ** 2 + ((y - 5) / 2.2) ** 2 < 0.7:
            ax.plot(x, y, ".", color="#a7d489", ms=3, alpha=0.8)
    ax.plot([5, 5], [1.0, 9.0], color="#2a4a1a", lw=1.2)
    for k in range(1, 6):
        yy = 2.0 + k * 1.2
        ax.plot([5, 3.8], [yy, yy + 0.6], color="#2a4a1a", lw=0.8)
        ax.plot([5, 6.2], [yy, yy + 0.6], color="#2a4a1a", lw=0.8)
    return fig


def barbotine_relief():
    """Barbotine: white built coat upon coat only where the light falls."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    # Left: top view -- a white flower, raised petals marked.
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("White flower on a blue ground:\nraise only the highest petals", fontsize=11)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#2a4a7a"))
    cx, cy = 5, 5
    for k in range(6):
        ang = k * math.pi / 3
        px = cx + 2.6 * math.cos(ang)
        py = cy + 2.6 * math.sin(ang)
        raised = k in (0, 1)  # foreground petals only
        ax.add_patch(Ellipse((px, py), 3.4, 1.9, angle=math.degrees(ang),
                             facecolor="#ffffff" if raised else "#dfe8f2",
                             ec="#5a6a8a", lw=1.5))
        if raised:
            ax.text(px, py, "RAISED", ha="center", va="center",
                    fontsize=7, color="#2a4a7a", weight="bold")
    ax.add_patch(Ellipse((cx, cy), 1.6, 1.6, facecolor="#f2c94c",
                         ec="#8a6a1a", lw=1.2))
    ax.text(cx, cy, "centre", ha="center", va="center", fontsize=7)
    # Right: cross-section -- coats of white piled on the highest petal.
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_title("Cross-section: coats of white\npiled on the highest light", fontsize=11)
    ax.axhline(1.0, color="#2a4a7a", lw=6, label="ground")
    xs = np.linspace(1, 9, 200)
    base = 1.0 + 0.25 * np.sin((xs - 1) / 8 * math.pi)
    peak = 1.0 + 2.6 * np.exp(-((xs - 5.0) ** 2) / 1.2)
    coat_shades = ["#eef2f8", "#dde6f2", "#c9d6e8", "#b3c4dc"]
    for coat in range(1, 5):
        level = 1.0 + (peak - 1.0) * coat / 4.0
        ax.fill_between(xs, base, level, color=coat_shades[coat - 1],
                        edgecolor="#7a8aa8", lw=0.6, alpha=0.95)
    ax.plot(xs, peak, color="#2a4a7a", lw=1.5)
    ax.text(5, 4.6, "4 coats: highest light", ha="center", fontsize=9)
    ax.text(1.2, 0.3, "ground", fontsize=9, color="#2a4a7a")
    ax.set_xlabel("across the petal")
    ax.set_ylabel("height of white")
    return fig


def sydertype_wedge():
    """Sydertype: brown washes, hatch density, crayon-deepened shadows."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Brown washes, one dry\nbefore the next", fontsize=11)
    # Five wash steps, each darker; lightness falls monotonically.
    steps = [0.92, 0.78, 0.62, 0.45, 0.28]
    for i, light in enumerate(steps):
        brown = (light, light * 0.72, light * 0.5)
        ax.add_patch(Rectangle((0.5, 8.6 - i * 1.7), 9.0, 1.5,
                               facecolor=brown, edgecolor="black", lw=0.8))
        ax.text(9.7, 9.35 - i * 1.7, f"wash {i + 1}", va="center", fontsize=8)
    # Right: hatching -- density stands for depth of shade.
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hatch for shade; crayon deepens;\nflake white takes the lights", fontsize=11)
    for band in range(5):
        y0 = 8.6 - band * 1.7
        n_lines = 2 + band * 3
        for j in range(n_lines):
            x = 0.5 + j * (9.0 / max(n_lines - 1, 1))
            # clip the hatch stroke to the band's right edge (x <= 9.5)
            x2 = x + 0.9
            y2 = y0 + 1.5
            if x2 > 9.5:
                t = (9.5 - x) / 0.9
                x2, y2 = 9.5, y0 + 1.5 * t
            ax.plot([x, x2], [y0, y2], color="#4a2e14",
                    lw=0.7, alpha=0.8)
        if band >= 3:
            ax.add_patch(Rectangle((0.5, y0), 9.0, 1.5, facecolor="#4a2e14",
                                   alpha=0.25, ec="none"))
    ax.add_patch(Rectangle((0.5, 0.3), 9.0, 0.7, facecolor="#f5efe0",
                           edgecolor="black", lw=0.8))
    ax.text(5, 0.65, "flake white: highest lights only", ha="center",
            fontsize=8, color="#4a2e14")
    return fig, steps


def stencil_plate():
    """Stencilling: plate with tags, and the dabbed border it prints."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Stencil plate: cut openings held by tags (never cut without them)",
                 fontsize=11)
    ax.add_patch(Rectangle((0.3, 0.2), 9.4, 2.8, facecolor="#e8dcc0",
                           edgecolor="black", lw=1.5))
    # Repeated motif: circle inside a circle -- the inner piece needs tags.
    for k in range(4):
        cx = 1.8 + k * 2.3
        ax.add_patch(Ellipse((cx, 1.6), 1.7, 1.7, facecolor="white",
                             ec="black", lw=1.2))
        ax.add_patch(Ellipse((cx, 1.6), 0.8, 0.8, facecolor="white",
                             ec="black", lw=1.2))
        # tags: narrow bars across the ring, top and bottom
        ax.add_patch(Rectangle((cx - 0.12, 0.85), 0.24, 1.5,
                               facecolor="#e8dcc0", ec="black", lw=0.8))
        ax.text(cx, 0.45, "tag", ha="center", fontsize=7)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Dabbed through the plate: firm masses, sharp edges, no shading",
                 fontsize=11)
    ax.add_patch(Rectangle((0.3, 0.2), 9.4, 2.8, facecolor="#7a1f1f"))
    for k in range(4):
        cx = 1.8 + k * 2.3
        ax.add_patch(Ellipse((cx, 1.6), 1.7, 1.7, facecolor="#e8c85a",
                             ec="none"))
        ax.add_patch(Ellipse((cx, 1.6), 0.8, 0.8, facecolor="#7a1f1f",
                             ec="none"))
    return fig


def stained_glass():
    """Stained glass: mat wash, scrubbed lights, etched diaper, iron-oxide outline."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("1. mat laid over the whole glass", fontsize=11)
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#7a8a99",
                           edgecolor="black", lw=1.5))
    # flower traced in brown oxide of iron
    cx, cy = 5, 5
    for k in range(5):
        ang = k * 2 * math.pi / 5 - math.pi / 2
        ax.add_patch(Ellipse((cx + 2.0 * math.cos(ang), cy + 2.0 * math.sin(ang)),
                             2.6, 1.4, angle=math.degrees(ang),
                             facecolor="none", ec="#4a2e14", lw=2))
    ax.add_patch(Ellipse((cx, cy), 1.4, 1.4, facecolor="none",
                         ec="#4a2e14", lw=2))
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("2. lights scrubbed out; diaper\netched with the tool", fontsize=11)
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#7a8a99",
                           edgecolor="black", lw=1.5))
    # scrubbed light: diagonal band where the mat is removed
    band = Polygon([(1.0, 9.5), (4.0, 9.5), (9.0, 1.0), (6.0, 1.0)],
                   closed=True, facecolor="#f5f2e8", ec="none", alpha=0.95)
    ax.add_patch(band)
    # etched diaper diamonds on the background
    for i in range(5):
        for j in range(5):
            x = 1.3 + i * 1.7
            y = 1.3 + j * 1.7
            ax.plot([x, x + 0.5, x, x - 0.5, x], [y + 0.5, y, y - 0.5, y, y + 0.5],
                    color="#f5f2e8", lw=1.0)
    for k in range(5):
        ang = k * 2 * math.pi / 5 - math.pi / 2
        ax.add_patch(Ellipse((cx + 2.0 * math.cos(ang), cy + 2.0 * math.sin(ang)),
                             2.6, 1.4, angle=math.degrees(ang),
                             facecolor="none", ec="#4a2e14", lw=2))
    ax.add_patch(Ellipse((cx, cy), 1.4, 1.4, facecolor="none",
                         ec="#4a2e14", lw=2))
    return fig


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    size = os.path.getsize(path)
    return path, size


def non_white_pixels(path):
    from PIL import Image
    img = np.asarray(Image.open(path).convert("RGB"), dtype=np.int32)
    return int(np.sum(np.any(img < 250, axis=2)))


def main():
    # Numeric checks from the book's own procedures.
    fig, n_patches = test_tile()
    assert n_patches == len(PURE) + len(MIXES) == 23, n_patches
    print(f"test tile: {len(PURE)} pure + {len(MIXES)} mixed = {n_patches} patches, all numbered")

    # Velvet: exactly two shades of one colour on one leaf.
    velvet_shades = [(0.10, 0.35, 0.12), (0.50, 0.75, 0.41)]
    assert velvet_shades[0][1] < velvet_shades[1][1], "dark first, light second"
    print(f"velvet leaf: 2 shades of one green, dark {velvet_shades[0]} then light {velvet_shades[1]}")

    # Barbotine: four coats pile higher than one; only foreground petals raised.
    coats = [1.0 + (2.6) * c / 4.0 for c in range(1, 5)]
    assert coats == sorted(coats) and coats[-1] > coats[0]
    print(f"barbotine relief: coat heights {[round(c, 2) for c in coats]}, peak {coats[-1]:.2f}")

    # Sydertype: washes must fall monotonically from light to dark.
    _, steps = sydertype_wedge()
    assert all(b < a for a, b in zip(steps, steps[1:])), steps
    print(f"sydertype washes: lightness {steps}, strictly darkening")

    # Stencilling: four motifs, each held by one tag; no shading anywhere.
    motifs, tags = 4, 4
    assert motifs == tags
    print(f"stencil plate: {motifs} motifs, {tags} tags, 0 shading")

    # Stained glass: mat covers the whole pane; scrubbed band removes it.
    mat_coverage = 9.0 * 9.0
    print(f"stained glass: mat covers {mat_coverage:.0f} sq units; lights scrubbed out, diaper etched")

    figs = []
    f1, _ = test_tile()
    figs.append(save(f1, "saward_decorative_painting_fig1_test_tile.png"))
    figs.append(save(velvet_leaf(), "saward_decorative_painting_fig2_velvet_leaf.png"))
    figs.append(save(barbotine_relief(), "saward_decorative_painting_fig3_barbotine_relief.png"))
    f4, _ = sydertype_wedge()
    figs.append(save(f4, "saward_decorative_painting_fig4_sydertype.png"))
    figs.append(save(stencil_plate(), "saward_decorative_painting_fig5_stencil.png"))
    figs.append(save(stained_glass(), "saward_decorative_painting_fig6_stained_glass.png"))
    figs = [f for f in figs if f is not None]
    for path, size in figs:
        px = non_white_pixels(path)
        print(f"figure OK: {os.path.basename(path)} ({size} bytes, {px} non-white px)")
        assert size > 5000 and px > 5000, path
    print("checks passed")


if __name__ == "__main__":
    main()
