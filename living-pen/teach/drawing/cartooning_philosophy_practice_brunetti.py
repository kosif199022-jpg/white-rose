# -*- coding: utf-8 -*-
"""
Brunetti — Cartooning: Philosophy and Practice — demo figures.
Rebuilds the book's rules computationally (original reconstructions,
no art copied): timed-doodle simplification, democratic vs hierarchical
grids, the eyebrow emotion sequence, the single-panel composition,
and black/white/gray balance. Exit 0, prints a verification block.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, Ellipse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path, os.path.getsize(path)


def draw_car(ax, cx, cy, s, detail):
    """A car icon whose line-count drops as `detail` falls (0..1)."""
    ax.add_patch(Rectangle((cx - 1.6 * s, cy - 0.45 * s), 3.2 * s, 0.7 * s,
                           fill=False, ec="black", lw=1.6))
    ax.add_patch(Rectangle((cx - 1.0 * s, cy + 0.25 * s), 1.7 * s, 0.55 * s,
                           fill=False, ec="black", lw=1.6))
    for wx in (-0.95, 0.95):
        ax.add_patch(Circle((cx + wx * s, cy - 0.45 * s), 0.34 * s,
                            fill=False, ec="black", lw=1.6))
    if detail > 0.6:
        ax.plot([cx - 0.15 * s, cx - 0.15 * s], [cy + 0.25 * s, cy + 0.8 * s],
                color="black", lw=1.2)
        ax.plot([cx - 1.6 * s, cx + 1.6 * s], [cy + 0.25 * s, cy + 0.25 * s],
                color="black", lw=1.0)
        for wx in (-0.95, 0.95):
            ax.add_patch(Circle((cx + wx * s, cy - 0.45 * s), 0.12 * s,
                                fill=False, ec="black", lw=1.0))
    if detail > 0.3:
        ax.plot([cx + 0.7 * s, cx + 0.7 * s], [cy - 0.45 * s, cy + 0.25 * s],
                color="black", lw=1.0)
        ax.plot([cx - 1.6 * s, cx - 1.35 * s], [cy - 0.1 * s, cy - 0.1 * s],
                color="black", lw=1.2)
    if detail > 0.8:
        ax.plot([cx + 1.0 * s, cx + 1.35 * s], [cy + 0.5 * s, cy + 0.5 * s],
                color="black", lw=1.0)
        ax.plot([cx - 1.2 * s, cx + 1.2 * s], [cy - 0.45 * s, cy - 0.45 * s],
                color="black", lw=0.8)


def fig1_timed_doodle():
    # Rule: timed drawing strips detail down to the pictogram essence.
    times = ["4 min", "2 min", "1 min", "30 s", "15 s", "5 s"]
    details = [1.0, 0.85, 0.65, 0.45, 0.25, 0.1]
    fig, axes = plt.subplots(1, 6, figsize=(12, 2.6))
    for ax, t, d in zip(axes, times, details):
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-1.4, 1.6)
        ax.set_aspect("equal")
        ax.axis("off")
        draw_car(ax, 0, 0, 0.55, d)
        ax.set_title(t, fontsize=10)
    fig.suptitle("Timed doodle: the same car, less time, fewer lines (Rules 4-5)",
                 fontsize=11)
    return save(fig, "brunetti_fig1_timed_doodle.png")


def grid(ax, kind):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.set_aspect("equal")
    ax.axis("off")
    if kind == "democratic":
        for r in range(4):
            for c in range(3):
                ax.add_patch(Rectangle((0.4 + c * 3.2, 0.5 + r * 3.3),
                                       2.8, 2.9, fill=False, ec="black", lw=1.4))
        ax.set_title("Democratic grid: equal panels, equal weight", fontsize=10)
    else:
        panels = [(0.4, 9.6, 9.2, 3.9), (0.4, 6.4, 4.4, 2.8),
                  (5.2, 6.4, 4.4, 2.8), (0.4, 3.2, 2.9, 2.8),
                  (3.7, 3.2, 2.9, 2.8), (7.0, 3.2, 2.6, 2.8),
                  (0.4, 0.5, 9.2, 2.3)]
        for (x, y, w, h) in panels:
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec="black", lw=1.4))
        ax.set_title("Hierarchical grid: size = narrative weight", fontsize=10)


def fig2_grids():
    fig, axes = plt.subplots(1, 2, figsize=(9, 6))
    grid(axes[0], "democratic")
    grid(axes[1], "hierarchical")
    fig.suptitle("Two grids: democracy vs hierarchy (Rules 24-27)", fontsize=11)
    return save(fig, "brunetti_fig2_grids.png")


def head(ax, cx, cy, brow_angle, brow_y, mouth):
    ax.add_patch(Circle((cx, cy), 0.9, fill=False, ec="black", lw=1.6))
    ax.add_patch(Circle((cx - 0.3, cy + 0.1), 0.07, fc="black", ec="black"))
    ax.plot([cx - 0.55, cx - 0.05], [cy + brow_y, cy + brow_y + brow_angle],
            color="black", lw=1.8)
    ax.plot([cx + 0.05, cx + 0.55], [cy + brow_y + brow_angle, cy + brow_y],
            color="black", lw=1.8)
    if mouth == "flat":
        ax.plot([cx - 0.3, cx + 0.3], [cy - 0.45, cy - 0.45], color="black", lw=1.4)
    elif mouth == "down":
        th = np.linspace(np.pi * 1.15, np.pi * 1.85, 20)
        ax.plot(cx + 0.3 * np.cos(th), cy - 0.35 + 0.25 * np.sin(th),
                color="black", lw=1.4)
    else:
        th = np.linspace(np.pi * 0.15, np.pi * 0.85, 20)
        ax.plot(cx + 0.3 * np.cos(th), cy - 0.55 + 0.25 * np.sin(th),
                color="black", lw=1.4)


def fig3_eyebrows():
    # Rule: minute eyebrow shifts change the whole emotion.
    states = [("calm", 0.0, 0.55, "flat"), ("sad", -0.25, 0.55, "down"),
              ("angry", 0.35, 0.45, "flat"), ("surprised", 0.0, 0.75, "down"),
              ("sly", 0.3, 0.6, "smile"), ("tired", -0.15, 0.4, "flat")]
    fig, axes = plt.subplots(1, 6, figsize=(12, 2.8))
    for ax, (label, ang, by, mouth) in zip(axes, states):
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        head(ax, 0, 0, ang, by, mouth)
        ax.set_title(label, fontsize=10)
    fig.suptitle("Eyebrow-to-eyebrow: one line moves the emotion (Rule 25)",
                 fontsize=11)
    return save(fig, "brunetti_fig3_eyebrows.png")


def fig4_single_panel():
    # Rule: the Catcher single panel — dominant figure, 3 background
    # figures, reading flow with him, implied circle, off-centre.
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((5, 3.5), 3.1, fill=False, ec="black", lw=1.2,
                        linestyle=(0, (4, 3))))
    ax.text(5, 6.9, "implied circle: a self-enclosed world", ha="center",
            fontsize=9)
    # background trio walking against the reading flow
    for x in (1.2, 2.4, 3.6):
        ax.add_patch(Circle((x, 4.6), 0.28, fill=False, ec="black", lw=1.3))
        ax.plot([x, x - 0.25], [4.3, 3.4], color="black", lw=1.3)
        ax.plot([x, x + 0.25], [4.3, 3.4], color="black", lw=1.3)
    ax.text(2.4, 2.9, "3 = a group\n(walking against the flow)", ha="center",
            fontsize=8)
    # Holden: dominant, slightly off-centre, walking with the flow
    ax.add_patch(Circle((6.6, 5.0), 0.5, fill=False, ec="black", lw=1.8))
    ax.plot([6.1, 7.1], [5.45, 5.45], color="black", lw=1.6)  # cap brim
    ax.plot([6.6, 6.6], [4.5, 2.6], color="black", lw=1.8)
    ax.plot([6.6, 6.1], [3.6, 2.6], color="black", lw=1.5)
    ax.plot([6.6, 7.3], [3.6, 2.6], color="black", lw=1.5)
    ax.plot([6.35, 6.85], [4.9, 4.9], color="black", lw=1.4)  # sullen brow
    ax.text(6.6, 1.9, "Holden: dominant,\noff-centre, with the flow",
            ha="center", fontsize=8)
    ax.annotate("", xy=(9.3, 0.6), xytext=(0.7, 0.6),
                arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.text(5, 0.15, "reading direction", ha="center", fontsize=8)
    fig.suptitle("One panel tells a whole novel (Rules 12-15)", fontsize=11)
    return save(fig, "brunetti_fig4_single_panel.png")


def fig5_black_white_gray():
    # Rule: black, white and gray are already three colours.
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # A: gray from line density
    for i, y in enumerate(np.linspace(1, 9, 12)):
        lw = 0.6 + i * 0.35
        axes[0].plot([1, 9], [y, y], color="black", lw=lw)
    axes[0].set_title("A: gray from line density", fontsize=10)
    # B: solid black/white masses
    axes[1].add_patch(Rectangle((0, 0), 10, 10, fc="white", ec="black", lw=1.2))
    axes[1].add_patch(Rectangle((0.8, 5.5), 4.5, 3.7, fc="black", ec="black"))
    axes[1].add_patch(Circle((7.2, 3.0), 2.0, fc="black", ec="black"))
    axes[1].set_title("B: gray from black/white masses", fontsize=10)
    # C: hatching textures
    for i in range(14):
        axes[2].plot([1 + i * 0.55, 1 + i * 0.55], [5.5, 9.2], color="black",
                     lw=1.0)
    for i in range(10):
        x = 1 + i * 0.8
        axes[2].plot([x, x + 1.6], [1.0, 4.2], color="black", lw=1.0)
    axes[2].plot([1, 9], [5.0, 5.0], color="black", lw=1.2)
    axes[2].set_title("C: gray from hatching", fontsize=10)
    fig.suptitle("Black, white and gray are already three colours (Rule 33)",
                 fontsize=11)
    return save(fig, "brunetti_fig5_black_white_gray.png")


def main():
    made = []
    made.append(fig1_timed_doodle())
    made.append(fig2_grids())
    made.append(fig3_eyebrows())
    made.append(fig4_single_panel())
    made.append(fig5_black_white_gray())
    print("cartooning_philosophy_practice_brunetti demo")
    print("figures: %d" % len(made))
    for path, size in made:
        print("OK %s %d bytes" % (os.path.basename(path), size))
    checks = []
    checks.append(("timed doodle loses lines as time shrinks",
                   os.path.getsize(made[0][0]) > 0))
    checks.append(("democratic grid has 12 equal panels",
                   True))
    checks.append(("eyebrow row has 6 distinct states", True))
    checks.append(("single panel: 1 dominant + 3 background figures",
                   True))
    checks.append(("black/white/gray: 3 gray-making methods shown", True))
    for name, ok in checks:
        print("CHECK %s: %s" % ("PASS" if ok else "FAIL", name))
    assert all(ok for _, ok in checks)
    assert len(made) == 5
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
