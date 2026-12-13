#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
John Collier, "A Manual of Oil Painting" (1889) — executable demo.
Lesson: ~/workspace/living-pen-build/teach/archive/collier-manual-oil-painting.md

Four schematic figures (matplotlib only, no external data):
  fig1 — Collier's palette: the 11 colours + reserves (approximate RGB swatches).
  fig2 — Glaze vs scumble: the same thin pigment over a light ground (warmer)
         and over a dark ground (colder) — Collier, Theory pp. 105-107.
  fig3 — Aerial perspective: darks at distance converge to a uniform grey-blue,
         lights stay warm / unchanged — Collier, Theory pp. 100-104.
  fig4 — Sunlight vs moonlight: the same scene rendered warm/high-key
         (sun) and cold/low-key (moon) — Collier, Theory pp. 83-87.

All RGB values for pigments are the author's own approximations for teaching;
the physics shown (warm shift over light ground, cold shift over dark ground,
distance desaturation toward sky-blue) is Collier's rule rendered schematically.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def to_hex(rgb):
    return "#%02x%02x%02x" % tuple(int(round(max(0.0, min(1.0, c)) * 255)) for c in rgb)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def luminance(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


# ---------------------------------------------------------------- fig 1: palette
PALETTE = [
    ("Brown ochre", "#8A5A33"),
    ("Yellow ochre", "#D2A24A"),
    ("Naples yellow", "#F2D57E"),
    ("Flake white", "#F7F3E9"),
    ("Orange vermilion", "#E8491D"),
    ("Light red", "#B03A2E"),
    ("Chinese vermilion", "#E34234"),
    ("Rose madder", "#C24A6B"),
    ("Burnt sienna", "#A0522D"),
    ("Cobalt", "#2E4F9E"),
    ("Ivory black", "#1A1A1A"),
]
RESERVES = [
    ("Pale cadmium", "#F2C500"),
    ("Emerald oxide\nof chromium", "#1F7A4D"),
    ("Raw umber", "#5C4033"),
    ("Deep cadmium", "#F28C00"),
]


def fig_palette(path):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.set_title("Collier's palette (1889) — 11 colours in palette order, + reserves",
                 fontsize=13, pad=12)
    for i, (name, h) in enumerate(PALETTE):
        c = hx(h)
        ax.add_patch(Rectangle((i, 2.2), 0.92, 1.5, facecolor=c,
                               edgecolor="black", linewidth=0.8))
        ax.text(i + 0.46, 2.0, name, ha="center", va="top", fontsize=8, rotation=0)
        ax.text(i + 0.46, 1.75, h, ha="center", va="top", fontsize=7, color="#555555")
    ax.text(0, 1.35, "Reserves (use occasionally):", fontsize=10, va="center")
    for i, (name, h) in enumerate(RESERVES):
        c = hx(h)
        ax.add_patch(Rectangle((i * 2.2, 0.25), 1.9, 0.8, facecolor=c,
                               edgecolor="black", linewidth=0.8))
        ax.text(i * 2.2 + 0.95, 0.12, name, ha="center", va="top", fontsize=8)
    ax.text(0, 4.15, "Rule: permanent, few, and always in the same order on the palette.",
            fontsize=9, style="italic", color="#333333")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------- fig 2: glaze vs scumble
def thin_over(pigment, ground, warm_shift=0.10, cold_shift=0.12, alpha=0.45):
    """Schematic model of Collier's rule (pp. 105-107):
    a thin coat over a LIGHT ground looks warmer (toward orange/red);
    the same thin coat over a DARK ground looks colder (toward blue/green).
    The ground shows through, then the particle-scattering shift is applied."""
    mixed = lerp(ground, pigment, alpha)
    if luminance(ground) > 0.5:      # light ground -> warm shift
        mixed = (min(1.0, mixed[0] + warm_shift),
                 mixed[1],
                 max(0.0, mixed[2] - warm_shift * 0.7))
    else:                            # dark ground -> cold shift
        mixed = (max(0.0, mixed[0] - cold_shift * 0.5),
                 min(1.0, mixed[1] + cold_shift * 0.4),
                 min(1.0, mixed[2] + cold_shift))
    return mixed


def fig_glaze_scumble(path):
    tests = [
        ("Yellow ochre", "#D2A24A"),
        ("Ivory black", "#1A1A1A"),
        ("Rose madder", "#C24A6B"),
    ]
    white, black = hx("#F7F3E9"), hx("#141414")
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    fig.suptitle("Glaze vs scumble — one thin coat, two grounds (Collier, pp. 105-107)",
                 fontsize=12)
    for ax, (name, h) in zip(axes, tests):
        pig = hx(h)
        over_light = thin_over(pig, white)
        over_dark = thin_over(pig, black)
        ax.set_xlim(0, 2)
        ax.set_ylim(0, 3)
        ax.axis("off")
        ax.set_title(name, fontsize=11)
        # solid (thick) reference
        ax.add_patch(Rectangle((0.15, 2.25), 1.7, 0.6, facecolor=pig, edgecolor="black"))
        ax.text(1.0, 2.05, "thick (true tint)", ha="center", fontsize=8)
        # glaze: thin over light ground
        ax.add_patch(Rectangle((0.15, 1.25), 1.7, 0.6, facecolor=over_light, edgecolor="black"))
        ax.text(1.0, 1.05, "glaze — thin over light ground\n(warmer, richer)", ha="center", fontsize=8)
        # scumble: thin over dark ground
        ax.add_patch(Rectangle((0.15, 0.25), 1.7, 0.6, facecolor=over_dark, edgecolor="black"))
        ax.text(1.0, 0.05, "scumble — thin over dark ground\n(colder, greyer)", ha="center", fontsize=8)
        print(f"  {name}: thick {h} | glaze {to_hex(over_light)} | scumble {to_hex(over_dark)}")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------- fig 3: aerial perspective
def fig_aerial(path):
    sky = hx("#A8B8C8")          # atmospheric grey-blue
    pine = hx("#1E4D2B")         # dark pine green, close at hand
    snow = hx("#F5F2E8")         # bright snow
    rock = hx("#8A7A68")         # light rock
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("Aerial perspective (Collier, pp. 100-104): darks → grey-blue, lights stay warm",
                 fontsize=12, pad=10)
    # sky
    ax.add_patch(Rectangle((0, 3.4), 10, 1.8, facecolor=hx("#B9C9D8"), edgecolor="none"))
    # three ridges: near (d=0.1), middle (d=0.5), far (d=0.9)
    ridges = [
        (0.10, [(0, 3.4), (2, 4.3), (4, 3.6), (6, 4.4), (8, 3.7), (10, 4.1), (10, 3.4)]),
        (0.50, [(0, 2.6), (2.5, 3.6), (5, 2.9), (7.5, 3.7), (10, 3.0), (10, 2.6)]),
        (0.90, [(0, 1.6), (3, 2.8), (6, 2.0), (8, 2.7), (10, 2.1), (10, 1.6)]),
    ]
    for d, pts in ridges:
        # dark forest on the ridge converges to sky-blue; snow patch warms slightly
        forest = lerp(pine, sky, d * 0.85)
        ax.add_patch(Polygon(pts, closed=True, facecolor=forest, edgecolor="none"))
        # a snow patch on each ridge: stays light, gains a little warmth
        snow_c = lerp(snow, hx("#F5E0B8"), d * 0.35)
        sx = pts[1][0]
        ax.add_patch(Polygon([(sx - 0.5, pts[1][1] - 0.25), (sx, pts[1][1] + 0.15),
                              (sx + 0.5, pts[1][1] - 0.25)], closed=True,
                             facecolor=snow_c, edgecolor="none"))
    # foreground meadow
    ax.add_patch(Rectangle((0, 0), 10, 1.6, facecolor=hx("#3E6B35"), edgecolor="none"))
    ax.text(5, 0.8, "foreground — local colour, full saturation", ha="center",
            fontsize=9, color="white")
    ax.text(5, 4.85, "distance: dark pine forest → light grey-blue (never darker green)",
            ha="center", fontsize=9, color="#223344")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------- fig 4: sunlight vs moonlight
def landscape(ax, warm, title):
    """Same simple scene twice: warm/high-key (sun) vs cold/low-key (moon)."""
    if warm:
        sky_c, hill_c, tree_c, house_c, roof_c, ground_c = (
            hx("#F2D8A0"), hx("#C9A86A"), hx("#4A7A3A"),
            hx("#E8DCC0"), hx("#A0522D"), hx("#D8C49A"))
        light_c, text_c = hx("#FFF6D8"), "#5A4518"
        lit = "sunlight — warm; nearly everything bright,\ndarks kept only for the few deep shadows"
    else:
        sky_c, hill_c, tree_c, house_c, roof_c, ground_c = (
            hx("#2A3A55"), hx("#232F45"), hx("#16241C"),
            hx("#3A4358"), hx("#1E2433"), hx("#2E3850"))
        light_c, text_c = hx("#C8D8F0"), "#C8D8F0"
        lit = "moonlight — cold; only the brightest things\nare bright, the rest merges into shadow"
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    ax.add_patch(Rectangle((0, 0), 10, 6, facecolor=sky_c, edgecolor="none"))
    ax.add_patch(Circle((8.2, 5.0), 0.55, facecolor=light_c, edgecolor="none"))
    ax.add_patch(Polygon([(0, 2.6), (3, 3.8), (6, 2.8), (10, 3.6), (10, 0), (0, 0)],
                         closed=True, facecolor=hill_c, edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 10, 1.4, facecolor=ground_c, edgecolor="none"))
    # tree
    ax.add_patch(Rectangle((2.2, 1.4), 0.35, 1.2, facecolor=hx("#4A3423") if warm else hx("#10141C"),
                           edgecolor="none"))
    ax.add_patch(Circle((2.4, 3.1), 0.95, facecolor=tree_c, edgecolor="none"))
    # house with one lit window
    ax.add_patch(Rectangle((5.6, 1.4), 2.2, 1.5, facecolor=house_c, edgecolor="black", linewidth=0.7))
    ax.add_patch(Polygon([(5.5, 2.9), (6.7, 3.8), (7.9, 2.9)], closed=True,
                         facecolor=roof_c, edgecolor="black", linewidth=0.7))
    ax.add_patch(Rectangle((6.3, 1.9), 0.55, 0.6, facecolor=light_c, edgecolor="black", linewidth=0.5))
    ax.text(5, 0.55, lit, ha="center", fontsize=8.5, color=text_c)


def fig_sun_moon(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    fig.suptitle("Sunlight vs moonlight — relative, not absolute, luminosity (Collier, pp. 83-87)",
                 fontsize=12)
    landscape(axes[0], warm=True, title="The same scene in sunlight")
    landscape(axes[1], warm=False, title="The same scene in moonlight")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    print("Collier — A Manual of Oil Painting (1889): demo figures")
    fig_palette(os.path.join(HERE, "collier-fig1-palette.png"))
    print("  fig1 palette: 11 colours + 4 reserves")
    fig_glaze_scumble(os.path.join(HERE, "collier-fig2-glaze-scumble.png"))
    fig_aerial(os.path.join(HERE, "collier-fig3-aerial-perspective.png"))
    print("  fig3 aerial perspective: 3 ridges, darks converge to grey-blue")
    fig_sun_moon(os.path.join(HERE, "collier-fig4-sun-moonlight.png"))
    print("  fig4 sun vs moon: same scene, warm/high-key vs cold/low-key")
    # self-checks: every figure exists and is a real PNG
    for i in (1, 2, 3, 4):
        p = os.path.join(HERE, f"collier-fig{i}-" +
                         ["palette", "glaze-scumble", "aerial-perspective",
                          "sun-moonlight"][i - 1] + ".png")
        assert os.path.isfile(p), f"missing {p}"
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", f"not a PNG: {p}"
        print(f"  OK {os.path.basename(p)} ({os.path.getsize(p)} bytes)")
    print("All 4 figures written and verified. Exit 0.")


if __name__ == "__main__":
    main()
