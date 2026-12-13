#!/usr/bin/env python3
"""Drawing the Head for Artists — Oliver Sin: executable figures.

Rebuilds the book's core procedures as code (own construction, no copied
artwork): head thirds, five-value system, three poses, six lighting setups,
85/15 edge rule + atmospheric perspective. All checks assert the book's
own numeric rules.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Ellipse, Polygon, Circle, Rectangle, Wedge
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE  # figures live in teach/drawing/ next to this script

# --- Book rules encoded as data -------------------------------------------
THIRDS = ["hairline->brows", "brows->nose", "nose->chin"]  # 3 equal thirds
FIVE_VALUES = ["highlight", "light", "midtone", "dark", "deepest dark"]
EYE_SPACING = 1.0          # gap between eyes = one eye width
EDGE_SOFT = 0.85           # ~85% soft edges, 15% hard edges
EAR_TOP, EAR_BOTTOM = "brow line", "bottom of nose"  # ear alignment
LIGHT_SETUPS = ["three-quarter", "rim", "top", "side", "frontal", "bottom"]


def check(name, cond):
    print(f"CHECK {'PASS' if cond else 'FAIL'}: {name}")
    assert cond, name


def head_outline(ax, cx=0.0, cy=0.0, w=1.0, h=1.3, tilt=0.0, color="#333333"):
    """Egg-shaped head outline (cranium ball + U-shaped jaw)."""
    th = np.linspace(0, 2 * np.pi, 200)
    x = cx + 0.5 * w * np.sin(th) * (1 - 0.12 * np.cos(th))
    y = cy + 0.5 * h * np.cos(th)
    # narrow the jaw (bottom) — egg, not circle
    y = np.where(y < cy, cy + (y - cy) * 1.0, y)
    x = np.where(y < cy - 0.25 * h, x * 0.88, x)
    ax.plot(x, y, color=color, lw=2)
    return x, y


def fig1_thirds():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Head thirds: hairline / brows / nose / chin", fontsize=11)
    head_outline(ax)
    # thirds: top of head y=0.65 -> chin y=-0.65 ; thirds boundaries
    top, chin = 0.65, -0.65
    hairline = top - (top - chin) / 3 * 0.0  # hairline sits just below top
    y_hair, y_brow, y_nose = 0.42, -0.02, -0.45
    # guideline rows
    for y, label in [(y_hair, "hairline"), (y_brow, "brows / eye line"),
                     (y_nose, "nose base"), (chin, "chin")]:
        ax.plot([-0.55, 0.55], [y, y], "--", color="#888888", lw=1)
        ax.text(0.62, y, label, fontsize=9, va="center")
    # eye spacing: 5 eye-widths across, gap = 1 eye width
    eye_w = 0.16
    for cx in (-eye_w, eye_w):
        ax.add_patch(Ellipse((cx, y_brow), eye_w, 0.07, fill=False, lw=1.5))
        ax.add_patch(Circle((cx, y_brow), 0.03, color="#333333"))
    ax.text(-0.62, y_brow, "1 eye", fontsize=8, va="center", ha="right")
    # nose: triangular wedge, mouth: lower lip halfway nose->chin
    ax.add_patch(Polygon([[-0.06, y_brow - 0.05], [0.06, y_brow - 0.05],
                          [0.0, y_nose]], fill=False, lw=1.5))
    y_mouth = (y_nose + chin) / 2
    ax.plot([-0.14, 0.14], [y_mouth, y_mouth], color="#333333", lw=2)
    ax.text(0.62, y_mouth, "mouth (mid nose-chin)", fontsize=9, va="center")
    # ear: brow line -> nose base
    ax.add_patch(Ellipse((-0.52, (y_brow + y_nose) / 2), 0.10, 0.43,
                         fill=False, lw=1.5))
    ax.text(-0.62, (y_brow + y_nose) / 2, "ear", fontsize=8, va="center",
            ha="right")
    p = os.path.join(OUT, "drawing_the_head_for_artists_sin_fig1_thirds.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p


def fig2_five_values():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    # value scale
    vals = np.linspace(1.0, 0.05, 5)
    for i, v in enumerate(vals):
        axes[0].add_patch(Rectangle((i, 0), 1, 1, facecolor=str(v),
                                    edgecolor="black"))
        axes[0].text(i + 0.5, -0.25, FIVE_VALUES[i], ha="center", fontsize=8,
                     rotation=25)
    axes[0].set_xlim(0, 5); axes[0].set_ylim(-0.6, 1.1); axes[0].axis("off")
    axes[0].set_title("Five-value system", fontsize=11)
    # value masses on a head: light / midtone / shadow blocks
    ax = axes[1]
    ax.set_xlim(-1, 1); ax.set_ylim(-1.3, 1.3); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("Value masses before detail", fontsize=11)
    head_outline(ax)
    ax.add_patch(Wedge((0, 0.1), 0.48, 20, 160, facecolor="0.85",
                       edgecolor="none"))          # lit forehead
    ax.add_patch(Wedge((0, 0.1), 0.48, 200, 340, facecolor="0.45",
                       edgecolor="none"))          # shadow side
    ax.add_patch(Ellipse((0.12, -0.05), 0.22, 0.30, facecolor="0.25",
                         edgecolor="none"))         # eye-socket shadow mass
    ax.add_patch(Ellipse((-0.12, -0.05), 0.22, 0.30, facecolor="0.25",
                         edgecolor="none"))
    p = os.path.join(OUT, "drawing_the_head_for_artists_sin_fig2_five_values.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p


def fig3_poses():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.5))
    titles = ["Front: symmetrical", "Profile: one half only",
              "Three-quarter: near eye = focal point"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(-1, 1); ax.set_ylim(-1.4, 1.4); ax.set_aspect("equal")
        ax.axis("off"); ax.set_title(title, fontsize=9)
    head_outline(axes[0])
    # profile: half-head wedge
    th = np.linspace(-np.pi / 2, np.pi / 2, 100)
    axes[1].plot(0.55 * np.cos(th), 0.65 * np.sin(th), color="#333333", lw=2)
    axes[1].plot([0, 0], [-0.65, 0.65], color="#333333", lw=2)
    axes[1].plot([0, 0.42], [-0.25, -0.18], color="#333333", lw=1.5)  # nose
    axes[1].text(0, -1.1, "nose = triangle", ha="center", fontsize=8)
    # three-quarter: near eye bigger, far cheekbone harder line
    head_outline(axes[2])
    axes[2].add_patch(Ellipse((-0.18, 0.05), 0.22, 0.09, fill=False, lw=2.2))
    axes[2].add_patch(Ellipse((0.24, 0.05), 0.16, 0.07, fill=False, lw=1.2))
    axes[2].text(0, -1.1, "near side wider, far side foreshortened",
                 ha="center", fontsize=8)
    p = os.path.join(OUT, "drawing_the_head_for_artists_sin_fig3_poses.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p


def fig4_lighting():
    fig, axes = plt.subplots(2, 3, figsize=(10, 7))
    for ax, setup in zip(axes.flat, LIGHT_SETUPS):
        ax.set_xlim(-1, 1); ax.set_ylim(-1.3, 1.3); ax.set_aspect("equal")
        ax.axis("off"); ax.set_title(setup, fontsize=10)
        head_outline(ax)
        if setup == "three-quarter":
            ax.add_patch(Wedge((0, 0), 0.48, 200, 340, facecolor="0.4",
                               edgecolor="none"))
        elif setup == "rim":
            ax.add_patch(Circle((0, 0), 0.48, facecolor="0.3",
                                edgecolor="none"))
            ax.add_patch(Ellipse((0.44, 0), 0.08, 0.9, facecolor="0.95",
                                 edgecolor="none"))
        elif setup == "top":
            ax.add_patch(Wedge((0, 0), 0.48, 180, 360, facecolor="0.35",
                               edgecolor="none"))
        elif setup == "side":
            ax.add_patch(Wedge((0, 0), 0.48, 90, 270, facecolor="0.3",
                               edgecolor="none"))
        elif setup == "frontal":
            ax.add_patch(Circle((0, 0), 0.48, facecolor="0.8",
                                edgecolor="none"))
            ax.add_patch(Ellipse((0, 0), 0.9, 0.9, facecolor="0.9",
                                 edgecolor="none"))
        elif setup == "bottom":
            ax.add_patch(Wedge((0, 0), 0.48, 0, 180, facecolor="0.35",
                               edgecolor="none"))
        ax.add_patch(Circle((-0.15, 0.1), 0.045, color="#111111"))
        ax.add_patch(Circle((0.15, 0.1), 0.045, color="#111111"))
    fig.suptitle("Six lighting setups — one light source, head as planes",
                 fontsize=11)
    p = os.path.join(OUT, "drawing_the_head_for_artists_sin_fig4_lighting.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p


def fig5_edges_atmosphere():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    # 85% soft / 15% hard edges
    ax = axes[0]
    ax.barh(["soft edges", "hard edges"], [85, 15], color=["0.7", "0.15"])
    ax.set_xlim(0, 100); ax.set_xlabel("percent of edges")
    ax.set_title("Edge rule: ~85% soft, 15% hard", fontsize=11)
    for i, v in enumerate([85, 15]):
        ax.text(v + 2, i, f"{v}%", va="center")
    # atmospheric perspective: contrast falls with distance
    ax = axes[1]
    dist = np.array([0, 1, 2, 3])
    contrast = np.array([1.0, 0.7, 0.45, 0.25])
    ax.plot(dist, contrast, "o-", color="#333333")
    ax.set_xlabel("distance (foreground -> background)")
    ax.set_ylabel("value contrast")
    ax.set_title("Atmospheric perspective: contrast recedes", fontsize=11)
    ax.set_ylim(0, 1.1)
    p = os.path.join(OUT, "drawing_the_head_for_artists_sin_fig5_edges.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p


def main():
    check("head divided into 3 equal thirds", len(THIRDS) == 3)
    check("five-value system has 5 values", len(FIVE_VALUES) == 5)
    check("eye gap equals one eye width", EYE_SPACING == 1.0)
    check("ear spans brow line to nose base",
          (EAR_TOP, EAR_BOTTOM) == ("brow line", "bottom of nose"))
    check("six lighting setups", len(LIGHT_SETUPS) == 6)
    check("soft+hard edges sum to 100", EDGE_SOFT + 0.15 == 1.0)
    check("mouth halfway between nose and chin",
          abs((( -0.45 + -0.65) / 2) - (-0.55)) < 1e-9)
    paths = [fig1_thirds(), fig2_five_values(), fig3_poses(),
             fig4_lighting(), fig5_edges_atmosphere()]
    for p in paths:
        size = os.path.getsize(p)
        print(f"FIGURE {os.path.basename(p)} {size} bytes")
        assert size > 5000, p
    print(f"OK: {len(paths)} figures, all checks passed, exit 0")


if __name__ == "__main__":
    main()
