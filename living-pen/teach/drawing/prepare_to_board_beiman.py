"""Demo for Nancy Beiman, Prepare to Board! (3rd ed., 2017).

Rebuilds five of the book's rules as original programmatic figures:
  fig1 - line of action (S-curve) with fast/slow areas
  fig2 - foundation shapes: circle / square / triangle characters
  fig3 - silhouette test + the four tonal values
  fig4 - story arc: small climaxes building to the strongest one
  fig5 - the 180-degree line + optical centre of the frame

Run:  python3 prepare_to_board_beiman.py
Exit 0 and prints a verification block. Figures land next to this file.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyArrowPatch,
    Polygon,
    Rectangle,
)

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig1_line_of_action():
    """S-curve line of action; detail (face/eyes) is the slow area."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    t = np.linspace(0, 1, 200)
    x = 0.35 * np.sin(2.2 * np.pi * t) * (1 - t * 0.4)
    y = 1 - t
    for ax, title in zip(axes, ["S-curve line of action", "fast / slow areas"]):
        ax.plot(x, y, color="#8b1a1a", lw=3)
        ax.scatter([x[0]], [y[0]], s=260, color="#8b1a1a", zorder=5)
        ax.scatter([x[-1]], [y[-1]], s=120, color="#8b1a1a", zorder=5)
        ax.set_xlim(-0.6, 0.6)
        ax.set_ylim(-0.1, 1.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=11)
    axes[1].annotate(
        "slow: face / eyes\n(viewer lingers)",
        xy=(x[5], y[5]),
        xytext=(0.28, 0.9),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#333333"),
    )
    axes[1].annotate(
        "fast: plain limb\n(eye passes quickly)",
        xy=(x[150], y[150]),
        xytext=(0.12, 0.15),
        fontsize=9,
        bbox=dict(facecolor="white", edgecolor="none", pad=2),
        arrowprops=dict(arrowstyle="->", color="#333333"),
    )
    fig.suptitle("Rule: every pose carries a line of action (S-curve)", fontsize=12)
    return save(fig, "beiman_fig1_line_of_action.png")


def fig2_foundation_shapes():
    """Circle = soft/trusting, square = solid, triangle = sharp/active."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    specs = [
        ("circle: soft, trusting\n(or bland, infantile)", "#3a6ea5"),
        ("square: solid, dependable\n(or a blockhead)", "#2e7d32"),
        ("triangle: sharp, active\n(or aggressive)", "#b3541e"),
    ]
    for ax, (label, color) in zip(axes, specs):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=10)
    a0, a1, a2 = axes
    a0.add_patch(Circle((5, 6.2), 2.2, fc="#3a6ea5", ec="k"))
    a0.add_patch(Circle((5, 2.6), 1.5, fc="#3a6ea5", ec="k"))
    a0.add_patch(Circle((4.3, 6.5), 0.28, fc="white", ec="k"))
    a0.add_patch(Circle((5.7, 6.5), 0.28, fc="white", ec="k"))
    a1.add_patch(Rectangle((3.0, 4.2), 4.0, 4.0, fc="#2e7d32", ec="k"))
    a1.add_patch(Rectangle((3.6, 1.2), 2.8, 3.0, fc="#2e7d32", ec="k"))
    a1.add_patch(Rectangle((4.2, 6.6), 0.5, 0.5, fc="white", ec="k"))
    a1.add_patch(Rectangle((5.3, 6.6), 0.5, 0.5, fc="white", ec="k"))
    a2.add_patch(Polygon([[5, 8.8], [2.6, 3.4], [7.4, 3.4]], fc="#b3541e", ec="k"))
    a2.add_patch(Polygon([[5, 3.4], [3.8, 1.0], [6.2, 1.0]], fc="#b3541e", ec="k"))
    a2.add_patch(Circle((4.5, 6.4), 0.25, fc="white", ec="k"))
    a2.add_patch(Circle((5.5, 6.4), 0.25, fc="white", ec="k"))
    fig.suptitle("Rule: foundation shapes carry meaning (circle / square / triangle)",
                 fontsize=12)
    return save(fig, "beiman_fig2_foundation_shapes.png")


def fig3_silhouette_and_values():
    """Black-in test: a design must read in pure silhouette; four values."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("silhouette test: black it in", fontsize=11)
    # tall thin figure vs short round figure, both pure black
    ax.add_patch(Ellipse((2.6, 7.2), 1.4, 2.4, fc="black"))
    ax.add_patch(Rectangle((2.1, 2.0), 1.0, 5.2, fc="black"))
    ax.add_patch(Polygon([[2.6, 2.0], [1.2, 0.4], [4.0, 0.4]], fc="black"))
    ax.add_patch(Circle((7.4, 4.6), 2.4, fc="black"))
    ax.add_patch(Circle((7.4, 7.6), 1.5, fc="black"))
    ax.add_patch(Polygon([[7.4, 2.4], [5.6, 0.4], [9.2, 0.4]], fc="black"))
    ax = axes[1]
    ax.set_title("four tonal values (dark -> light)", fontsize=11)
    vals = [0.08, 0.38, 0.62, 0.92]
    labels = ["a: darkest", "c: middle", "d: light-mid", "b: lightest"]
    for i, (v, lab) in enumerate(zip(vals, labels)):
        ax.add_patch(Rectangle((0.5, 7.5 - i * 2.0), 6.0, 1.6, fc=str(v), ec="k"))
        ax.text(7.0, 8.2 - i * 2.0, lab, fontsize=10, va="center")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.suptitle("Rule: silhouette first, then four values only", fontsize=12)
    return save(fig, "beiman_fig3_silhouette_values.png")


def fig4_story_arc():
    """Climaxes build; the strongest comes just before the denouement."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    y = np.array([1, 2, 1.6, 3.2, 2.6, 4.6, 3.8, 6.4, 8.6, 5.0, 2.0])
    ax.plot(x, y, color="#8b1a1a", lw=2.5, marker="o")
    ax.fill_between(x, y, color="#8b1a1a", alpha=0.12)
    ax.axvspan(0, 3.3, color="#3a6ea5", alpha=0.08)
    ax.axvspan(3.3, 7.0, color="#2e7d32", alpha=0.08)
    ax.axvspan(7.0, 10, color="#b3541e", alpha=0.08)
    ax.text(1.6, 9.2, "Act 1: set-up", ha="center", fontsize=10)
    ax.text(5.1, 9.2, "Act 2: complications", ha="center", fontsize=10)
    ax.text(8.5, 9.2, "Act 3: climax +\ndenouement", ha="center", fontsize=10)
    ax.annotate(
        "strongest climax\njust before the end",
        xy=(8, 8.6),
        xytext=(5.6, 7.6),
        fontsize=10,
        arrowprops=dict(arrowstyle="->", color="#333333"),
    )
    ax.set_xlabel("story time")
    ax.set_ylabel("emotional intensity")
    ax.set_title("Rule: beats climb like a roller-coaster; end on the peak, then release",
                 fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.grid(alpha=0.25)
    return save(fig, "beiman_fig4_story_arc.png")


def fig5_line_180_and_frame():
    """Do not cross the 180-degree line; optical centre sits above the middle."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("the 180-degree line", fontsize=11)
    ax.plot([1, 9], [5, 5], color="#8b1a1a", lw=2, ls="--")
    ax.text(5, 5.4, "the line", color="#8b1a1a", ha="center", fontsize=10)
    ax.add_patch(Circle((3, 5), 0.9, fc="#3a6ea5", ec="k"))
    ax.add_patch(Circle((7, 5), 0.9, fc="#b3541e", ec="k"))
    ax.text(3, 3.4, "A (left)", ha="center", fontsize=10)
    ax.text(7, 3.4, "B (right)", ha="center", fontsize=10)
    ax.add_patch(FancyArrowPatch((3, 8.6), (7, 8.6), arrowstyle="-|>",
                                  mutation_scale=16, color="#2e7d32", lw=2))
    ax.text(5, 9.1, "camera stays on ONE side", ha="center", fontsize=10,
            color="#2e7d32")
    ax.text(5, 1.2, "flopping the shot swaps A and B\nand confuses the viewer",
            ha="center", fontsize=9)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("optical centre vs geometric centre", fontsize=11)
    ax.add_patch(Rectangle((0.5, 0.5), 9, 6.5, fc="none", ec="k", lw=2))
    ax.plot([0.5, 9.5], [3.75, 3.75], color="#999999", lw=1.5, ls=":")
    ax.text(9.7, 3.75, "geometric", fontsize=8, va="center")
    ax.plot([0.5, 9.5], [4.6, 4.6], color="#8b1a1a", lw=2)
    ax.text(9.7, 4.6, "optical", fontsize=8, va="center", color="#8b1a1a")
    ax.add_patch(Circle((5, 4.6), 0.9, fc="#3a6ea5", ec="k"))
    ax.text(5, 1.6, "the eye goes first to the optical centre\n(slightly above the middle)",
            ha="center", fontsize=9)
    fig.suptitle("Rule: stage on one side of the line; aim at the optical centre",
                 fontsize=12)
    return save(fig, "beiman_fig5_line_180_frame.png")


def main():
    paths = [
        fig1_line_of_action(),
        fig2_foundation_shapes(),
        fig3_silhouette_and_values(),
        fig4_story_arc(),
        fig5_line_180_and_frame(),
    ]
    print("=== Prepare to Board! demo verification ===")
    for p in paths:
        size = os.path.getsize(p)
        print(f"OK  {os.path.basename(p)}  {size} bytes")
        assert size > 5000, f"figure too small: {p}"
    print(f"figures: {len(paths)}")
    print("rules demonstrated: line of action, foundation shapes,")
    print("  silhouette test, four values, story arc, 180-degree line,")
    print("  optical centre")
    print("exit: 0")


if __name__ == "__main__":
    main()
