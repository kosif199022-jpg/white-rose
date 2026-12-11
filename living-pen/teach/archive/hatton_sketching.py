#!/usr/bin/env python3
"""
Hatton 1853 — "Hints for Sketching in Water-colours from Nature"
Executable demos for the lesson. Four figures, all generated with
matplotlib / numpy / Pillow (no external assets).

Figure 1: atmospheric veil — the same green hill seen through
           increasing atmosphere: local colour -> blue-grey distance.
Figure 2: neutral-tint system — distance in pale blue-grey, graduated
           through yellow-brown to a warm foreground (Turner's ladder).
Figure 3: contrast — the three principal oppositions
           (blue/orange, red/green, yellow/purple) + the half-tint rule:
           light "pales" the colour, shade "dulls" it.
Figure 4: variety + foliage anatomy — layered tree masses
           (horizontal layers, light-tipped, shadow-based) over a
           varied foreground bank, with dark accent points.

Run: python3 hatton_sketching.py
Output: hatton_fig1_atmosphere.png ... hatton_fig4_variety.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")
    return path


# ---------------------------------------------------------------- fig 1
def fig_atmosphere():
    """The atmosphere as a veil: identical green, four distances."""
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.2), sharey=True)
    local = np.array([0.18, 0.45, 0.16])          # local green of a hill
    sky_blue = np.array([0.62, 0.72, 0.85])       # colour of the veil
    for ax, (label, veil) in zip(axes, [
            ("foreground\nno veil", 0.00),
            ("near distance", 0.35),
            ("middle distance", 0.65),
            ("far distance", 0.88)]):
        colour = (1 - veil) * local + veil * sky_blue
        ax.set_facecolor(tuple(colour))
        x = np.linspace(0, 10, 200)
        y = 2.2 + 0.9 * np.sin(x / 2.2) + 0.4 * np.sin(x / 0.9)
        ax.fill_between(x, 0, y, color=tuple(colour * 0.82))
        ax.fill_between(x, y, 4.5, color=tuple(colour * 1.05))
        ax.set_title(label, fontsize=10)
        ax.set_xlim(0, 10); ax.set_ylim(0, 4.5)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#888888")
    fig.suptitle("Figure 1 — The atmosphere as a veil (Hatton, Ch. II)",
                 fontsize=12)
    fig.text(0.5, -0.02,
             "The same local green, seen through more and more air: "
             "it grows bluer, paler and less distinct with distance.",
             ha="center", fontsize=9, style="italic")
    return save(fig, "hatton_fig1_atmosphere.png")


# ---------------------------------------------------------------- fig 2
def fig_neutral_tint():
    """Neutral-tint ladder: pale blue-grey distance -> warm foreground."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    # sky: pale blue warming to the horizon
    sky = LinearSegmentedColormap.from_list(
        "sky", ["#bcd2e8", "#dfe8ee", "#f2e6c8"])
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    ax.imshow(grad, extent=(0, 10, 3.4, 6), aspect="auto",
              cmap=sky, origin="lower")
    # distance hills: pale grey-blue
    ax.add_patch(Polygon([(0, 3.4), (2.5, 4.3), (5, 3.7), (7.5, 4.4),
                          (10, 3.6), (10, 3.4)], closed=True,
                         facecolor="#9db4c6", edgecolor="none"))
    # middle distance: grey-brown, deeper tone (principal shade)
    ax.add_patch(Polygon([(0, 3.4), (3, 3.0), (6, 3.3), (10, 2.9),
                          (10, 2.2), (0, 2.2)], closed=True,
                         facecolor="#7d7468", edgecolor="none"))
    # foreground: warm yellow-brown, strongest tint, white paper lights
    ax.add_patch(Polygon([(0, 2.2), (10, 2.2), (10, 0), (0, 0)],
                         closed=True, facecolor="#a97e4e", edgecolor="none"))
    ax.add_patch(Polygon([(0, 1.1), (4, 1.6), (7, 0.9), (10, 1.3),
                          (10, 0), (0, 0)], closed=True,
                         facecolor="#8a6238", edgecolor="none"))
    # raw white-paper highlights in the foreground
    for (x, y, w, h) in [(1.2, 0.5, 1.6, 0.35), (5.6, 0.9, 1.2, 0.3),
                         (8.2, 0.4, 1.4, 0.35)]:
        ax.add_patch(Rectangle((x, y), w, h, facecolor="white",
                               edgecolor="none", alpha=0.95))
    # dark accent points (relief) in the middle distance
    for (x, y) in [(3.1, 2.55), (6.8, 2.45)]:
        ax.add_patch(Ellipse((x, y), 0.35, 0.55, facecolor="#2e2620",
                             edgecolor="none"))
    ax.text(5, 5.6, "SKY — palest blue, warmed toward the horizon",
            ha="center", fontsize=9, color="#33475c")
    ax.text(5, 4.0, "DISTANCE — pale grey-blue", ha="center",
            fontsize=9, color="#33475c")
    ax.text(5, 2.75, "MIDDLE DISTANCE — deeper grey-brown (principal shade)",
            ha="center", fontsize=9, color="#efe6d8")
    ax.text(5, 1.55, "FOREGROUND — warm brown, strongest; white paper = light",
            ha="center", fontsize=9, color="#fff3e0")
    ax.set_title("Figure 2 — The neutral-tint system (Hatton, Ch. III)",
                 fontsize=12, pad=10)
    return save(fig, "hatton_fig2_neutral_tint.png")


# ---------------------------------------------------------------- fig 3
def fig_contrast():
    """Three principal contrasts + the half-tint rule."""
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.4))
    pairs = [("blue  /  orange", "#2f5fa8", "#e07b1f"),
             ("red  /  green", "#b03a2e", "#3d7a3a"),
             ("yellow  /  purple", "#d9a91f", "#6a4a8f")]
    for ax, (label, c1, c2) in zip(axes[0], pairs):
        ax.add_patch(Rectangle((0, 0), 0.5, 1, facecolor=c1, edgecolor="none"))
        ax.add_patch(Rectangle((0.5, 0), 0.5, 1, facecolor=c2, edgecolor="none"))
        ax.set_title(label, fontsize=10)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_xticks([]); ax.set_yticks([])
    # half-tint chart for one colour (scarlet): light pales, shade dulls
    ax = axes[1][0]
    scarlet = np.array([0.78, 0.12, 0.10])
    steps = [("high light\n(paled)", 0.55), ("half-tint\n(true colour)", 0.0),
             ("deep shade\n(dulled)", -0.55)]
    for i, (label, shift) in enumerate(steps):
        if shift >= 0:
            col = (1 - shift) * scarlet + shift * np.ones(3)
        else:
            col = (1 + shift) * scarlet
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=tuple(col),
                               edgecolor="white", linewidth=2))
        ax.text(i + 0.5, -0.18, label, ha="center", fontsize=9)
    ax.set_title("scarlet: light pales it, shade dulls it", fontsize=10)
    ax.set_xlim(0, 3); ax.set_ylim(0, 1); ax.axis("off")
    # warm light / cool shadow, cool light / warm shadow
    ax = axes[1][1]
    ax.add_patch(Rectangle((0, 0.55), 1, 0.45, facecolor="#f2c14e",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 1, 0.55, facecolor="#5a5a8f",
                           edgecolor="none"))
    ax.text(0.5, 0.78, "warm light", ha="center", fontsize=10,
            color="#5c4300")
    ax.text(0.5, 0.27, "cool (purple) shadow", ha="center", fontsize=10,
            color="white")
    ax.set_title("sunset: yellow light, purple shadow", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax = axes[1][2]
    ax.add_patch(Rectangle((0, 0.55), 1, 0.45, facecolor="#9db8d6",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 1, 0.55, facecolor="#a06a3a",
                           edgecolor="none"))
    ax.text(0.5, 0.78, "cool light", ha="center", fontsize=10,
            color="#1f3247")
    ax.text(0.5, 0.27, "warm (brown) shadow", ha="center", fontsize=10,
            color="white")
    ax.set_title("morning: cool light, warm shadow", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.suptitle("Figure 3 — Contrast of colour (Hatton, Ch. IV)",
                 fontsize=12)
    return save(fig, "hatton_fig3_contrast.png")


# ---------------------------------------------------------------- fig 4
def fig_variety():
    """Foliage anatomy: horizontal layers, light-tipped, shadow-based;
    varied foreground bank; one cool dash in a warm foreground."""
    rng = np.random.default_rng(7)
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_facecolor("#dfe9ef")
    # distant hills + middle-distance field masses (damp-paper accidents)
    ax.add_patch(Polygon([(0, 3.6), (3, 4.4), (6, 3.9), (10, 4.3), (10, 3.6)],
                         closed=True, facecolor="#a8bdd0", edgecolor="none"))
    for i, (x, w, col) in enumerate([(0.3, 2.2, "#b9c4a4"), (2.6, 2.4, "#a9b98d"),
                                     (5.2, 2.2, "#c2b48a"), (7.6, 2.2, "#9fb08a")]):
        ax.add_patch(Polygon([(x, 2.6), (x + w, 2.6), (x + w, 3.6),
                              (x, 3.6)], closed=True, facecolor=col,
                             edgecolor="none", alpha=0.85))
    # foreground bank: strata of varied colour
    strata = ["#8a6a48", "#7d5a3a", "#9c7a52", "#6f5138", "#a8835a"]
    for i, col in enumerate(strata):
        y0 = 2.6 - (i + 1) * 0.52
        ax.add_patch(Polygon([(0, y0 + 0.52), (10, y0 + 0.52),
                              (10, y0), (0, y0)], closed=True,
                             facecolor=col, edgecolor="none"))
    # road ruts breaking the tint
    for x0 in [2.0, 5.0, 8.0]:
        ax.plot([x0, x0 + 0.6], [2.5, 0.1], color="#e8dcc0",
                linewidth=3, solid_capstyle="round")
    # tree: layered masses, each tipped with light, based with shadow
    cx, base = 7.6, 2.6
    layers = [(2.6, 1.5, "#5d7a3a"), (3.3, 2.0, "#6d8a42"),
              (4.0, 2.3, "#7d9a4a"), (4.7, 1.9, "#8aa854"),
              (5.3, 1.3, "#9ab860")]
    for y, w, col in layers:
        ax.add_patch(Ellipse((cx, y), w, 0.85, facecolor=col,
                             edgecolor="none"))
        ax.add_patch(Ellipse((cx, y + 0.28), w * 0.9, 0.3,
                             facecolor="#c8d98a", edgecolor="none",
                             alpha=0.85))  # light tip
        ax.add_patch(Ellipse((cx, y - 0.28), w * 0.9, 0.3,
                             facecolor="#2f4423", edgecolor="none",
                             alpha=0.8))   # shadow base
    ax.plot([cx, cx], [2.4, 3.1], color="#4a3826", linewidth=5)
    # one cool dash in the warm foreground (the "discord" that freshens)
    ax.add_patch(Ellipse((2.2, 1.0), 0.9, 0.45, facecolor="#4f7fa8",
                         edgecolor="none", alpha=0.9))
    ax.text(2.2, 0.35, "cool dash", ha="center", fontsize=9,
            color="#2c4a66")
    ax.text(7.6, 5.75, "foliage in horizontal layers: light tip, shadow base",
            ha="center", fontsize=10, color="#33475c")
    ax.set_title("Figure 4 — Variety and the anatomy of foliage "
                 "(Hatton, Ch. V)", fontsize=12, pad=8)
    return save(fig, "hatton_fig4_variety.png")


def main():
    print("Hatton 1853 sketching demos")
    fig_atmosphere()
    fig_neutral_tint()
    fig_contrast()
    fig_variety()
    print("All 4 figures generated OK.")


if __name__ == "__main__":
    main()
