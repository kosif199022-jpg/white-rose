#!/usr/bin/env python3
"""Framed Ink 2 — demo figures (original code-drawn diagrams).

Draws 5 original schematic figures for the lesson
framed-ink-2-mateu-mestre.md, illustrating the book's core ideas:
pressure/release, tension lines, 1.85 vs 2.35 reframing, grid
divisions, and flow lines. No book art is reproduced.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a1a"
GREY = "#9a9a9a"
LIGHT = "#e8e8e8"
RED = "#c0392b"
BLUE = "#2471a3"
ORANGE = "#e67e22"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig1_pressure_release():
    """Fig 1: one square subject in a 2:1 frame — centred (balanced)
    vs pushed to the edge (compression / pressure vs release)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax in axes:
        ax.set_xlim(0, 8.5)
        ax.set_ylim(0, 4.25)
        ax.set_aspect("equal")
        ax.axis("off")
    # centred: balanced air all around
    ax = axes[0]
    ax.add_patch(Rectangle((0, 0), 8.5, 4.25, fill=False, ec=INK, lw=2))
    ax.add_patch(Rectangle((3.75, 1.625), 1.0, 1.0, fc=INK))
    ax.text(4.25, 3.9, "balanced: equal air all around", ha="center",
            fontsize=9, color=INK)
    ax.text(4.25, 0.25, "centred subject = resolved", ha="center",
            fontsize=9, color=GREY)
    # pushed right: compression on the right, release on the left
    # (fills first, frame border re-stroked on top so it stays whole)
    ax = axes[1]
    ax.add_patch(Rectangle((0, 0), 5.6, 4.25, fc=LIGHT, ec="none"))
    ax.add_patch(Rectangle((6.9, 0), 1.6, 4.25, fc="#f5c6c6", ec="none"))
    ax.add_patch(Rectangle((0, 0), 8.5, 4.25, fill=False, ec=INK, lw=2))
    ax.add_patch(Rectangle((7.0, 1.625), 1.0, 1.0, fc=INK))
    ax.text(2.8, 3.9, "RELEASE", ha="center", fontsize=9, color=GREY)
    ax.text(7.5, 3.9, "PRESSURE", ha="center", fontsize=9, color=RED)
    ax.text(4.25, 0.25, "pushed to the edge = drama", ha="center",
            fontsize=9, color=GREY)
    fig.suptitle("Fig 1 — Pressure vs release: moving one square in a 2:1 frame",
                 fontsize=11)
    return save(fig, "framed_ink_2_fig1_pressure_release.png")


def fig2_tension_lines():
    """Fig 2: key points A, B, C joined by elastic-band tension lines;
    stretching the band raises the tension."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6, fill=False, ec=INK, lw=2))
    pts = {"A": (2.0, 1.5), "B": (8.0, 2.0), "C": (5.0, 5.2)}
    for a, b in [("A", "B"), ("B", "C"), ("C", "A")]:
        x1, y1 = pts[a]
        x2, y2 = pts[b]
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                     arrowstyle="-", color=RED, lw=2,
                                     linestyle="--"))
    for name, (x, y) in pts.items():
        ax.add_patch(Circle((x, y), 0.28, fc=RED, ec="white", lw=1.5))
        ax.text(x, y + 0.55, name, ha="center", fontsize=12,
                color=RED, weight="bold")
    ax.text(5.0, 6.6, "tension lines between key points (elastic band)",
            ha="center", fontsize=10)
    ax.text(5.0, 0.9, "further apart / closer to the edge = more tension",
            ha="center", fontsize=9, color=GREY)
    return save(fig, "framed_ink_2_fig2_tension_lines.png")


def fig3_aspect_reframe():
    """Fig 3: same scene reframed — 2.35:1 wide vs 1.85:1 (width kept,
    sides cropped). The ball stays on the same relative spot."""
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.2))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # 2.35:1 wide
    ax = axes[0]
    ax.set_xlim(0, 11.75)
    ax.set_ylim(0, 5)
    ax.add_patch(Rectangle((0, 0), 11.75, 5, fill=False, ec=INK, lw=2))
    ax.plot([0.5, 11.25], [1.2, 1.2], color=GREY, lw=1)
    ax.add_patch(Circle((4.0, 1.6), 0.45, fc=RED))
    ax.text(4.0, 2.6, "ball", ha="center", fontsize=9, color=RED)
    ax.add_patch(Rectangle((1.0, 1.6), 0.9, 2.2, fc=BLUE))
    ax.add_patch(Rectangle((9.5, 1.6), 0.9, 2.2, fc=INK))
    ax.text(5.9, 4.5, "2.35 : 1 — wide, epic, environment in play",
            ha="center", fontsize=10)
    # 1.85:1 same height, sides cropped
    ax = axes[1]
    ax.set_xlim(0, 9.25)
    ax.set_ylim(0, 5)
    ax.add_patch(Rectangle((0, 0), 9.25, 5, fill=False, ec=INK, lw=2))
    ax.plot([0.5, 8.75], [1.2, 1.2], color=GREY, lw=1)
    ax.add_patch(Circle((3.15, 1.6), 0.45, fc=RED))
    ax.text(3.15, 2.6, "ball", ha="center", fontsize=9, color=RED)
    ax.add_patch(Rectangle((0.8, 1.6), 0.9, 2.2, fc=BLUE))
    ax.add_patch(Rectangle((7.5, 1.6), 0.9, 2.2, fc=INK))
    ax.text(4.625, 4.5, "1.85 : 1 — same height, sides cropped",
            ha="center", fontsize=10)
    fig.suptitle("Fig 3 — The subtle step: 1.85:1 vs 2.35:1", fontsize=11)
    return save(fig, "framed_ink_2_fig3_aspect_reframe.png")


def fig4_grids():
    """Fig 4: the same focal point placed by thirds, halves, fourths."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    titles = ["by thirds", "by halves", "by fourths"]
    divs = [3, 2, 4]
    for ax, title, n in zip(axes, titles, divs):
        ax.set_xlim(0, 6)
        ax.set_ylim(0, 4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Rectangle((0, 0), 6, 4, fill=False, ec=INK, lw=2))
        for i in range(1, n):
            ax.plot([6 * i / n, 6 * i / n], [0, 4], color=ORANGE, lw=1,
                    linestyle="--")
            ax.plot([0, 6], [4 * i / n, 4 * i / n], color=ORANGE, lw=1,
                    linestyle="--")
        # focal point on an intersection
        fx = 6 * (n - 1) / n if n > 2 else 3.0
        fy = 4 * 2 / n if n > 2 else 2.0
        if n == 3:
            fx, fy = 4.0, 8 / 3
        if n == 4:
            fx, fy = 4.5, 3.0
        ax.add_patch(Circle((fx, fy), 0.32, fc=RED))
        ax.text(fx, fy + 0.55, "focus", ha="center", fontsize=9, color=RED)
        ax.set_title(title, fontsize=10)
    fig.suptitle("Fig 4 — Splitting the screen: thirds, halves, fourths",
                 fontsize=11)
    return save(fig, "framed_ink_2_fig4_grids.png")


def fig5_flow_lines():
    """Fig 5: flow lines — the '2' of catching/throwing a baseball,
    and the zig-zag of jumps from tree to tree."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    # the "2" flow
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, ec=INK, lw=2))
    t = np.linspace(0, np.pi, 60)
    ax.plot(5 + 3 * np.cos(t), 7.5 + 1.8 * np.sin(t), color=RED, lw=2.5)
    ax.plot([7.6, 3.2], [6.0, 2.6], color=RED, lw=2.5)
    ax.plot([3.2, 7.8], [2.6, 2.6], color=RED, lw=2.5)
    ax.annotate("", xy=(7.8, 2.6), xytext=(3.4, 2.6),
                arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    ax.add_patch(Circle((5.0, 9.3), 0.22, fc=INK))
    ax.text(5.0, 8.6, "catch", ha="center", fontsize=9)
    ax.text(5.0, 1.55, "throw — the shape of a 2", ha="center", fontsize=10)
    ax.text(5.0, 0.95, "point of inflection in the middle",
            ha="center", fontsize=9, color=GREY)
    # zig-zag jumps
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, ec=INK, lw=2))
    xs = [1.5, 3.5, 5.0, 7.0, 8.5]
    ys = [8.0, 5.5, 6.5, 4.0, 8.5]
    ax.plot(xs, ys, color=BLUE, lw=2.5, marker="o", ms=6)
    for x, y in zip(xs, ys):
        ax.add_patch(Circle((x, y), 0.22, fc=RED, ec="white"))
    ax.annotate("", xy=(8.5, 8.5), xytext=(7.0, 4.0),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=2))
    ax.text(5.0, 1.55, "zig-zag jumps, rising at the end", ha="center",
            fontsize=10)
    ax.text(5.0, 0.95, "each turn pulled down, then a final burst up",
            ha="center", fontsize=9, color=GREY)
    fig.suptitle("Fig 5 — Flow lines from real movement", fontsize=11)
    return save(fig, "framed_ink_2_fig5_flow_lines.png")


def main():
    paths = [
        fig1_pressure_release(),
        fig2_tension_lines(),
        fig3_aspect_reframe(),
        fig4_grids(),
        fig5_flow_lines(),
    ]
    checks = []
    for p in paths:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} ({size})"
        checks.append(f"check: {os.path.basename(p)}: {size} bytes")
    for c in checks:
        print(c)
    print(f"figures: {len(paths)}")
    print("exit: 0")


if __name__ == "__main__":
    main()
