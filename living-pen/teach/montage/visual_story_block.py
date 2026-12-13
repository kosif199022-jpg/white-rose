#!/usr/bin/env python3
"""The Visual Story - Bruce Block: executable visual-structure procedures.

Lesson: teach/montage/visual-story-block.md
Source: Bruce Block, The Visual Story, 3rd ed. (Routledge, 2021),
Scribd doc 738192065, full text 11,634 lines (cover to index, pp. 1-339).

Produces 5 figures in teach/montage/:
  fig1 contrast & affinity of tone (gray scale, contrast vs affinity)
  fig2 deep space: one-point convergence + flat space frontal plane
  fig3 line & shape: linear motifs + basic shapes intensity ladder
  fig4 color: subtractive wheel, warm/cool, hue/brightness/saturation
  fig5 story & visual structure graphs (The Meeting: 3 attempts)

Run: python3 visual_story_block.py   (exit 0; prints figure paths + sizes)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Rectangle, Circle, Polygon, FancyArrowPatch,
                                Wedge)
from matplotlib.collections import PatchCollection

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "figure.dpi": 150})


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"{name}: {os.path.getsize(path)} bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_contrast_affinity():
    """Rule 2/17/19: contrast = greater visual intensity; affinity = less.
    Gray scale 0-255; contrast uses black+white only; affinity one third."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))

    # full gray scale
    ax = axes[0]
    grad = np.linspace(0, 1, 256).reshape(1, -1)
    ax.imshow(grad, cmap="gray", aspect="auto", extent=(0, 10, 0, 2))
    ax.set_title("Gray scale: black -> white")
    ax.set_xticks([0, 5, 10]); ax.set_xticklabels(["black", "middle", "white"])
    ax.set_yticks([])

    # contrast of tone: black + white only
    ax = axes[1]
    ax.add_patch(Rectangle((0, 0), 5, 10, color="black"))
    ax.add_patch(Rectangle((5, 0), 5, 10, color="white", ec="black"))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title("CONTRAST of tone\nblack + white only\n= HIGH intensity")
    ax.set_xticks([]); ax.set_yticks([])

    # affinity of tone: lower third only
    ax = axes[2]
    for i, g in enumerate([0.05, 0.12, 0.20, 0.28, 0.33]):
        ax.add_patch(Rectangle((i * 2, 0), 2, 10, color=str(g)))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title("AFFINITY of tone\nlower third only\n= LOW intensity")
    ax.set_xticks([]); ax.set_yticks([])

    fig.tight_layout(rect=[0, 0, 1, 0.82])
    fig.suptitle("Contrast & Affinity: the Principle of Visual Structure", fontsize=13, y=0.98)
    return save(fig, "visual_story_fig1_contrast_affinity.png")


# ---------------------------------------------------------------- fig 2
def fig2_deep_space():
    """Rules 5-8: deep space via convergence (VP); flat space via frontal planes."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))

    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.set_title("DEEP space: 1-point convergence\nlongitudinal planes -> VP")
    vp = (5, 3.5)
    # floor / ceiling / walls converging to VP
    for (x0, y0) in [(0, 0), (0, 7), (10, 0), (10, 7)]:
        ax.plot([x0, vp[0]], [y0, vp[1]], color="black", lw=1.2)
    # receding rectangles (door frames)
    for s in [0.0, 0.25, 0.45, 0.6]:
        w = 5 - s * 4.2
        h = 3.5 - s * 2.9
        ax.add_patch(Rectangle((5 - w, 3.5 - h), 2 * w, 2 * h,
                               fill=False, ec="black", lw=1))
    ax.plot([vp[0]], [vp[1]], "ro", ms=7)
    ax.text(vp[0] + 0.3, vp[1] + 0.3, "VP", fontsize=11, color="red")
    ax.text(5, 0.3, "FG  ->  MG  ->  BG  (size change)", ha="center")
    ax.set_xticks([]); ax.set_yticks([])

    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.set_title("FLAT space: frontal planes\nparallel lines, size constancy")
    for y in [1, 3, 5]:
        ax.plot([0.5, 9.5], [y, y], color="black", lw=1.2)
    for x in [2, 5, 8]:
        ax.plot([x, x], [0.5, 6.5], color="black", lw=1.2)
    # same-size figures on one plane
    for x in [2, 5, 8]:
        ax.add_patch(Circle((x, 4.2), 0.55, fill=False, ec="black", lw=1.5))
        ax.plot([x, x], [3.6, 2.2], color="black", lw=1.5)
    ax.text(5, 0.3, "same size, same detail, one plane", ha="center")
    ax.set_xticks([]); ax.set_yticks([])

    fig.suptitle("Space: Deep vs Flat (Block Ch. 3)", fontsize=13)
    return save(fig, "visual_story_fig2_deep_vs_flat.png")


# ---------------------------------------------------------------- fig 3
def fig3_line_shape():
    """Rules 13-16: linear motif intensity (H < V < diagonal; straight vs
    circular) and basic-shape intensity (circle < square < triangle)."""
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4))

    motifs = [("HORIZONTAL\nleast intense", [(0.5, 2), (9.5, 2), (0.5, 4), (9.5, 4), (0.5, 6), (9.5, 6)]),
              ("VERTICAL\nmore intense", [(2, 0.5), (2, 6.5), (5, 0.5), (5, 6.5), (8, 0.5), (8, 6.5)]),
              ("DIAGONAL\nmost intense", [(0.5, 0.5), (9.5, 6.5), (0.5, 6.5), (9.5, 0.5), (0.5, 3.5), (9.5, 3.5)])]
    for ax, (title, segs) in zip(axes[0], motifs):
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
        ax.set_title(title)
        for i in range(0, len(segs), 2):
            ax.plot([segs[i][0], segs[i + 1][0]], [segs[i][1], segs[i + 1][1]],
                    color="black", lw=2)
        ax.set_xticks([]); ax.set_yticks([])

    shapes = [("CIRCLE\nlow intensity\nsoft, romantic", "circle"),
              ("SQUARE\nmedium intensity\nstable, rigid", "square"),
              ("TRIANGLE\nHIGH intensity\npoints = diagonal", "triangle")]
    for ax, (title, kind) in zip(axes[1], shapes):
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
        ax.set_title(title)
        if kind == "circle":
            ax.add_patch(Circle((5, 3.5), 2.4, fill=False, ec="black", lw=2))
        elif kind == "square":
            ax.add_patch(Rectangle((2.6, 1.1), 4.8, 4.8, fill=False, ec="black", lw=2))
        else:
            ax.add_patch(Polygon([(5, 6.2), (1.8, 1.0), (8.2, 1.0)],
                                 closed=True, fill=False, ec="black", lw=2))
        ax.set_xticks([]); ax.set_yticks([])

    fig.tight_layout(rect=[0, 0, 1, 0.90], h_pad=2.5)
    fig.suptitle("Line & Shape: Linear Motif and Basic Shapes (Block Ch. 4)", fontsize=13, y=0.98)
    return save(fig, "visual_story_fig3_line_shape.png")


# ---------------------------------------------------------------- fig 4
def fig4_color():
    """Rules 20-24: subtractive wheel (M/Y/C primaries), warm/cool split,
    hue/brightness/saturation as the only three descriptors."""
    fig = plt.figure(figsize=(10, 4.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.1, 1.0, 1.2])

    # subtractive wheel: primaries M, Y, C; secondaries R, G, B
    ax = fig.add_subplot(gs[0], aspect="equal")
    order = [("magenta", "#FF00FF"), ("red", "#FF0000"), ("yellow", "#FFFF00"),
             ("green", "#00C000"), ("cyan", "#00BFFF"), ("blue", "#0000FF")]
    for i, (name, col) in enumerate(order):
        ax.add_patch(Wedge((0, 0), 1.0, i * 60, (i + 1) * 60,
                           facecolor=col, ec="white", lw=1))
        ang = np.deg2rad(i * 60 + 30)
        ax.text(0.68 * np.cos(ang), 0.68 * np.sin(ang), name,
                ha="center", va="center", fontsize=8,
                color="white" if name in ("blue", "red") else "black")
    ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.15, 1.15)
    ax.set_title("Subtractive wheel\nprimaries M-Y-C")
    ax.set_xticks([]); ax.set_yticks([])

    # warm / cool
    ax = fig.add_subplot(gs[1])
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    ax.add_patch(Rectangle((0, 0), 5, 7, color="#FF6B35"))
    ax.add_patch(Rectangle((5, 0), 5, 7, color="#2E86AB"))
    ax.text(2.5, 3.5, "WARM\nred orange\nyellow\n(advance)", ha="center", va="center",
            color="white", fontsize=10, weight="bold")
    ax.text(7.5, 3.5, "COOL\nblue cyan\ngreen\n(recede)", ha="center", va="center",
            color="white", fontsize=10, weight="bold")
    ax.set_title("Warm / Cool split")
    ax.set_xticks([]); ax.set_yticks([])

    # saturation gradient + brightness ladder
    ax = fig.add_subplot(gs[2])
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    n = 60
    for i in range(n):
        # red desaturating to gray left->right
        t = i / (n - 1)
        r = 1.0
        g = b = t
        ax.add_patch(Rectangle((i * 10 / n, 4.2), 10 / n + 0.01, 2.2,
                               color=(r, g, b), ec="none"))
    ax.text(5, 6.6, "SATURATION: red -> gray (add complement)", ha="center", va="center", fontsize=9)
    for i, g in enumerate(np.linspace(0.05, 0.95, 8)):
        ax.add_patch(Rectangle((i * 1.25 + 0.1, 0.6), 1.1, 2.2, color=str(g)))
    ax.text(5, 0.30, "BRIGHTNESS: black -> white (add black/white)", ha="center", va="center", fontsize=9)
    ax.set_title("Hue + Brightness + Saturation")
    ax.set_xticks([]); ax.set_yticks([])

    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.suptitle("Color: Describe Every Color with Hue, Brightness, Saturation (Block Ch. 6)",
                 fontsize=12, y=0.98)
    return save(fig, "visual_story_fig4_color.png")


# ---------------------------------------------------------------- fig 5
def fig5_story_visual_graphs():
    """Rules 35-38: story structure graph (The Meeting: 3 attempts, climax
    on attempt 3) with a visual-component graph stacked below it."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True)

    # story graph: The Meeting, 30 min, 9 sequences
    t = [0, 5, 8, 11, 14, 17, 20, 24, 27, 30]
    inten = [0, 0, 25, 10, 45, 20, 65, 100, 0, 0]
    ax = axes[0]
    ax.plot(t, inten, color="red", lw=2)
    ax.fill_between(t, inten, color="red", alpha=0.12)
    for x, y, lab in [(5, 0, "EX"), (8, 25, "try 1"), (14, 45, "try 2"),
                      (24, 100, "CLIMAX\ntry 3"), (27, 0, "RES")]:
        ax.plot([x], [y], "ro", ms=5)
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=9)
    ax.set_ylim(-8, 135); ax.set_ylabel("story conflict\nintensity 0-100")
    ax.set_title("STORY graph: 'The Meeting' - exposition, 3 attempts, climax, resolution")
    ax.grid(True, alpha=0.3)

    # visual graph: space progression flat -> deep, spikes at each attempt
    ax = axes[1]
    ax.plot([0, 5, 8, 11, 14, 17, 20, 24, 27, 30],
            [0, 0, 0, 1, 0, 1, 0, 2, 0, 0], color="blue", lw=2)
    ax.fill_between([0, 5, 8, 11, 14, 17, 20, 24, 27, 30],
                    [0, 0, 0, 1, 0, 1, 0, 2, 0, 0], color="blue", alpha=0.12)
    ax.set_ylim(-0.3, 2.6); ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["FLAT", "DEEP", "DEEP+FLAT\ncontrast"])
    ax.set_ylabel("SPACE plan")
    ax.set_xlabel("time (minutes)")
    ax.set_title("VISUAL graph: space as contrast & affinity - spikes at each attempt, "
                 "max contrast at climax")
    ax.grid(True, alpha=0.3)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.suptitle("Story & Visual Structure Graphs, Stacked (Block Ch. 9)", fontsize=13, y=0.98)
    return save(fig, "visual_story_fig5_story_visual_graphs.png")


if __name__ == "__main__":
    fig1_contrast_affinity()
    fig2_deep_space()
    fig3_line_shape()
    fig4_color()
    fig5_story_visual_graphs()
    print("OK: 5 figures written")
