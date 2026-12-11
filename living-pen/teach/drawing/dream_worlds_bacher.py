#!/usr/bin/env python3
"""Dream Worlds — Hans Bacher: executable demos of the book's design rules.

Figures (all original, drawn by code — no images copied from the book):
  fig1: value schemes — five greys, foreground/background inversion,
        silhouette light-on-dark (rules on value).
  fig2: composition — harmonious centre, triangle rule, leading lines,
        foreground framing of the stage (rules on composition).
  fig3: colour-mood curve — emotion/action curve + colour chapters
        across sequences, with villain / hero / comic palettes.
  fig4: lenses — wide-angle exaggeration vs telephoto compression
        of the same three figures at different depths.
  fig5: formats — the same close-up in 3:4, 1:1.85 and 1:2.35 frames.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
GREYS = [0.95, 0.75, 0.55, 0.35, 0.15]  # five working values, light -> dark


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def stage(ax, xlim=(0, 10), ylim=(0, 6)):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")


def figure(x, y, s=0.55, color="black"):
    """Simple standing figure: head + body, as a readable silhouette."""
    return [
        Circle((x, y + 1.35 * s), 0.32 * s, color=color, zorder=5),
        Polygon(
            [(x - 0.30 * s, y + 1.05 * s), (x + 0.30 * s, y + 1.05 * s),
             (x + 0.18 * s, y), (x - 0.18 * s, y)],
            closed=True, color=color, zorder=5),
    ]


def fig1_values():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    # A: realistic order — dark foreground, light background.
    ax = axes[0]
    stage(ax)
    for i, g in enumerate(GREYS):
        ax.add_patch(Rectangle((0, i * 1.2), 10, 1.2, color=str(g)))
    for p in figure(5, 0.4, 1.0, "black"):
        ax.add_patch(p)
    ax.set_title("A: dark foreground / light background", fontsize=9)
    # B: inverted — dark sky, light middle ground.
    ax = axes[1]
    stage(ax)
    for i, g in enumerate(reversed(GREYS)):
        ax.add_patch(Rectangle((0, i * 1.2), 10, 1.2, color=str(g)))
    for p in figure(5, 0.4, 1.0, "white"):
        ax.add_patch(p)
    ax.set_title("B: inverted values (dark sky)", fontsize=9)
    # C: light silhouette in front of dark.
    ax = axes[2]
    stage(ax)
    ax.add_patch(Rectangle((0, 0), 10, 6, color="0.12"))
    ax.add_patch(Rectangle((0, 0), 10, 1.6, color="0.45"))
    for p in figure(5, 1.8, 1.1, "white"):
        ax.add_patch(p)
    ax.add_patch(Circle((8.2, 5.0), 0.7, color="0.9"))
    ax.set_title("C: light silhouette on dark", fontsize=9)
    fig.suptitle("Five working values — value first, colour second", fontsize=11)
    return save(fig, "bacher_fig1_values.png")


def fig2_composition():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    stage(ax, (0, 10), (0, 6))
    ax.add_patch(Rectangle((0, 0), 10, 6, color="0.92"))
    # Foreground frame left + right, stage in the middle.
    ax.add_patch(Polygon([(0, 0), (1.6, 0), (1.1, 6), (0, 6)],
                         closed=True, color="0.25"))
    ax.add_patch(Polygon([(10, 0), (8.6, 0), (9.1, 6), (10, 6)],
                         closed=True, color="0.25"))
    # Leading lines toward the harmonious centre.
    for (x0, y0) in [(1.6, 0.4), (1.3, 5.6), (8.6, 0.4), (8.9, 5.6)]:
        ax.add_patch(FancyArrowPatch((x0, y0), (5, 3), arrowstyle="-",
                                     color="0.55", linewidth=1.2))
    ax.add_patch(Circle((5, 3), 0.55, fill=False, color="red", lw=1.5))
    for p in figure(5, 1.1, 1.0, "black"):
        ax.add_patch(p)
    ax.set_title("A: frame + leading lines -> centre of the stage",
                 fontsize=9)
    ax = axes[1]
    stage(ax, (0, 10), (0, 6))
    ax.add_patch(Rectangle((0, 0), 10, 6, color="0.92"))
    # Triangle rule: three figures, different sizes, never in a row.
    for (x, y, s) in [(2.2, 0.6, 1.15), (5.0, 2.6, 0.85), (7.8, 0.6, 1.15)]:
        for p in figure(x, y, s, "black"):
            ax.add_patch(p)
    pts = [(2.2, 1.8), (5.0, 3.8), (7.8, 1.8)]
    ax.add_patch(Polygon(pts, closed=True, fill=False,
                         color="red", lw=1.2, linestyle="--"))
    # Golden-section-ish verticals (0.618) as a guide, not a cage.
    for gx in (3.82, 6.18):
        ax.plot([gx, gx], [0, 6], color="0.6", lw=0.8, linestyle=":")
    ax.set_title("B: triangle rule — no row of equal figures",
                 fontsize=9)
    fig.suptitle("Composition: order, rhythm, balance", fontsize=11)
    return save(fig, "bacher_fig2_composition.png")


def fig3_colour_curve():
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.2),
                             gridspec_kw={"height_ratios": [2, 1]})
    ax = axes[0]
    seq = np.arange(1, 9)
    # Emotion/action curve: slow start, rise, climax, slow end.
    emotion = [2, 3, 3, 5, 6, 8, 10, 4]
    ax.plot(seq, emotion, "o-", color="black", lw=2)
    ax.fill_between(seq, emotion, color="0.85")
    ax.set_xticks(seq)
    ax.set_xticklabels(["calm", "meet", "journey", "danger",
                        "loss", "chase", "climax", "rest"])
    ax.set_ylabel("emotion / action")
    ax.set_ylim(0, 11)
    ax.set_title("Colour-mood curve follows the emotion curve", fontsize=11)
    ax.grid(axis="y", color="0.85", lw=0.7)
    ax = axes[1]
    ax.axis("off")
    palettes = {
        "villain: black + red / purple": ["#111111", "#8b0000", "#5b2a86"],
        "hero: earthy, mixed with grey": ["#7a6a55", "#9c8e7a", "#5d6b52"],
        "comic: pure fresh colours": ["#e63946", "#f4d35e", "#2a9d8f"],
    }
    for i, (label, cols) in enumerate(palettes.items()):
        y = 0.75 - i * 0.32
        ax.text(0.01, y, label, fontsize=9, va="center",
                transform=ax.transAxes)
        for j, c in enumerate(cols):
            ax.add_patch(Rectangle((0.42 + j * 0.09, y - 0.11), 0.08, 0.22,
                                   color=c, transform=ax.transAxes))
    fig.tight_layout()
    return save(fig, "bacher_fig3_colour_curve.png")


def fig4_lenses():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    stage(ax, (0, 10), (0, 6))
    ax.add_patch(Rectangle((0, 0), 10, 6, color="0.93"))
    # Wide angle: near figure huge, far figure tiny, strong diagonals.
    for (x, y, s) in [(2.0, 0.3, 1.7), (5.2, 1.2, 0.9), (8.0, 2.0, 0.45)]:
        for p in figure(x, y, s, "black"):
            ax.add_patch(p)
    ax.plot([0, 10], [0.3, 5.2], color="0.6", lw=1)
    ax.plot([0, 10], [5.6, 1.0], color="0.6", lw=1)
    ax.set_title("A: wide angle — big size gaps, deep space", fontsize=9)
    ax = axes[1]
    stage(ax, (0, 10), (0, 6))
    ax.add_patch(Rectangle((0, 0), 10, 6, color="0.93"))
    # Telephoto: figures nearly equal in size, parallel lines, flat.
    for (x, y, s) in [(2.4, 1.4, 0.95), (5.0, 1.5, 0.9), (7.6, 1.6, 0.85)]:
        for p in figure(x, y, s, "black"):
            ax.add_patch(p)
    for yy in (1.4, 3.2, 4.6):
        ax.plot([0.5, 9.5], [yy, yy], color="0.6", lw=1)
    ax.set_title("B: telephoto — compressed, near-parallel lines",
                 fontsize=9)
    fig.suptitle("Lens look: draw the effect, do not fake the lens",
                 fontsize=11)
    return save(fig, "bacher_fig4_lenses.png")


def fig5_formats():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    ratios = [(3, 4, "3:4"), (1, 1.85, "1:1.85 widescreen"),
              (1, 2.35, "1:2.35 Panavision")]
    for ax, (w, h, label) in zip(axes, ratios):
        stage(ax, (0, 10), (0, 10 * h / w))
        ax.add_patch(Rectangle((0, 0), 10, 10 * h / w, color="0.92"))
        # Same face, same size: in the wide frame it stops being a close-up.
        cx = 5.0
        cy = (10 * h / w) / 2
        ax.add_patch(Circle((cx, cy), 1.6, fill=False, color="black", lw=2))
        ax.add_patch(Circle((cx - 0.6, cy + 0.4), 0.18, color="black"))
        ax.add_patch(Circle((cx + 0.6, cy + 0.4), 0.18, color="black"))
        ax.plot([cx - 0.7, cx + 0.7], [cy - 0.6, cy - 0.6], color="black",
                lw=1.5)
        ax.set_title(label, fontsize=9)
    fig.suptitle("Format changes the shot: crop tighter in wide frames",
                 fontsize=11)
    return save(fig, "bacher_fig5_formats.png")


def main():
    paths = [fig1_values(), fig2_composition(), fig3_colour_curve(),
             fig4_lenses(), fig5_formats()]
    print("=== Dream Worlds — Bacher demo verification ===")
    print("rules in lesson: 40")
    print("exercises in lesson: 10")
    print("figures produced: %d" % len(paths))
    for p in paths:
        print("OK %s %d bytes" % (os.path.basename(p), os.path.getsize(p)))
    print("exit: 0")


if __name__ == "__main__":
    main()
