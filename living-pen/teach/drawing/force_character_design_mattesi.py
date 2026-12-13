# -*- coding: utf-8 -*-
"""FORCE: Character Design from Life Drawing — executable demo.

Rebuilds the book's core drawing tools as figures (original code, no
tracing of the book's artwork):
  fig1: directional force vs applied force (weak vs strong 45-degree push)
  fig2: spatial bounding box — size equals depth (near/far hand boxes)
  fig3: forceful shape (straight-to-curve "D") and the forceful triangle
  fig4: law of thirds grid + facial ratios (eye line at centre / top / bottom)
  fig5: silhouette readability + tonal contrast at the focal point

Run:  python3 force_character_design_mattesi.py
Exit 0 and prints a verification block. Figures land next to this file.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import (Arc, Circle, FancyArrowPatch, Polygon,
                                Rectangle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    OUT.append(path)
    return path


# ---------------------------------------------------------------- fig 1
def fig_force_curves():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    for ax, title, angle_deg in [
        (axes[0], "Weak applied force: shallow rhythm", 15),
        (axes[1], "Strong applied force (45 deg): dramatic rhythm", 45),
    ]:
        t = np.linspace(0, 1, 200)
        # directional force: a long curve down the page
        x = 0.5 + 0.35 * np.sin(t * np.pi * 0.9)
        y = 1 - t
        ax.plot(x, y, color="#1f3864", lw=3, label="directional force")
        # applied force arrow pushing the curve sideways
        rad = np.radians(angle_deg)
        ax.add_patch(FancyArrowPatch(
            (0.15, 0.75), (0.15 + 0.55 * np.cos(rad), 0.75 - 0.55 * np.sin(rad)),
            arrowstyle="-|>", mutation_scale=22, color="#e67e00", lw=3))
        ax.add_patch(FancyArrowPatch(
            (0.15, 0.40), (0.15 + 0.45 * np.cos(rad), 0.40 - 0.45 * np.sin(rad)),
            arrowstyle="-|>", mutation_scale=22, color="#e67e00", lw=3))
        ax.text(0.5, 1.04, title, ha="center", fontsize=11, fontweight="bold")
        ax.text(0.5, -0.06, "orange = applied force  |  blue = directional force",
                ha="center", fontsize=9)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1.1)
        ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle("Fig 1 — Force: applied force bends directional force",
                 fontsize=13, fontweight="bold")
    return save(fig, "force_character_fig1_force_curves.png")


# ---------------------------------------------------------------- fig 2
def fig_spatial_box():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 2 — Spatial bounding box: size equals depth",
                 fontsize=13, fontweight="bold")
    # far hand: small box, high on the page (near the horizon)
    ax.add_patch(Rectangle((1.0, 3.6), 1.2, 1.2, fill=False, ec="#1f3864", lw=2))
    ax.text(1.6, 4.2, "far hand", ha="center", va="center", fontsize=11)
    ax.text(1.6, 3.3, "small box = far", ha="center", fontsize=9, color="#555555")
    # near hand: big box, low on the page (close to the viewer)
    ax.add_patch(Rectangle((5.2, 0.6), 3.4, 3.4, fill=False, ec="#e67e00", lw=3))
    ax.text(6.9, 2.3, "NEAR HAND", ha="center", va="center",
            fontsize=13, fontweight="bold", color="#e67e00")
    ax.text(6.9, 0.25, "big box = close", ha="center", fontsize=9, color="#555555")
    # horizon line
    ax.plot([0.3, 9.7], [4.9, 4.9], color="#999999", lw=1.5, ls="--")
    ax.text(9.7, 5.05, "horizon", ha="right", fontsize=9, color="#777777")
    # connecting rhythm line between the two boxes
    ax.plot([2.2, 5.2], [3.6, 4.0], color="#1f3864", lw=2)
    ax.text(3.7, 4.25, "overlap + size = depth", ha="center",
            fontsize=10, style="italic")
    ax.text(5, -0.45, "Two hands, same body: acreage on the page tells the eye "
            "which one is closer.", ha="center", fontsize=10)
    return save(fig, "force_character_fig2_spatial_box.png")


# ---------------------------------------------------------------- fig 3
def fig_forceful_shape():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    # D-shape: straight = structure, curve = force
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Forceful shape: the 'D'", fontsize=11, fontweight="bold")
    verts = [(3, 2), (3, 8)]
    theta = np.linspace(-90, 90, 100)
    xs = 3 + 3.2 * np.cos(np.radians(theta))
    ys = 5 + 3 * np.sin(np.radians(theta))
    ax.plot([3, 3], [2, 8], color="#1f3864", lw=3)
    ax.plot(xs, ys, color="#e67e00", lw=3)
    ax.plot([3, 3], [2, 8], color="#1f3864", lw=1)
    ax.text(3, 0.8, "straight = structure", ha="center", fontsize=10)
    ax.text(7.6, 5, "curve\n= force", ha="left", va="center",
            fontsize=10, color="#e67e00")
    # forceful triangle from the D's three points
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Forceful triangle", fontsize=11, fontweight="bold")
    tri = Polygon([(2, 2), (8, 2.5), (4.6, 8.4)], closed=True,
                  fill=False, ec="#1f3864", lw=3)
    ax.add_patch(tri)
    ax.plot([2, 8], [2, 2.5], color="#1f3864", lw=1)
    for (x, y, lab) in [(2, 2, "A"), (8, 2.5, "B"), (4.6, 8.4, "peak of curve")]:
        ax.plot([x], [y], "o", color="#e67e00", ms=8)
        ax.text(x + 0.3, y + 0.3, lab, fontsize=10)
    ax.text(5, 0.8, "triangle points like an arrowhead", ha="center", fontsize=10)
    # whole-pose triangle: big idea pyramid
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Whole pose as one triangle", fontsize=11, fontweight="bold")
    ax.add_patch(Polygon([(2, 1.5), (8, 1.5), (6.5, 8.5)], closed=True,
                         fill=False, ec="#1f3864", lw=3))
    ax.plot([2, 8], [1.5, 1.5], color="#1f3864", lw=1)
    ax.plot([6.5, 6.5], [8.5, 1.5], color="#e67e00", lw=1.5, ls="--")
    ax.text(5, 6.5, "top pushes right", fontsize=10, ha="center")
    ax.text(5, 3.5, "base pushes left", fontsize=10, ha="center")
    ax.text(5, 0.5, "one triangle = the whole pyramid", ha="center", fontsize=10)
    fig.suptitle("Fig 3 — Straight-to-curve shape, and the triangle it becomes",
                 fontsize=13, fontweight="bold")
    return save(fig, "force_character_fig3_forceful_shape.png")


# ---------------------------------------------------------------- fig 4
def fig_thirds_face():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Law of thirds: never split in half", fontsize=11,
                 fontweight="bold")
    ax.add_patch(Rectangle((2, 1), 6, 8, fill=False, ec="#1f3864", lw=2))
    for f in (1 / 3, 2 / 3):
        ax.plot([2, 8], [1 + 8 * f, 1 + 8 * f], color="#e67e00", lw=2)
        ax.plot([2 + 6 * f, 2 + 6 * f], [1, 9], color="#e67e00", lw=2)
    ax.add_patch(Rectangle((2, 1), 6, 8 / 3, fc="#e67e00", alpha=0.25, ec="none"))
    ax.text(5, 9.5, "thirds grid: 9 unequal zones", ha="center", fontsize=10)
    ax.text(5, 0.4, "half = symmetry = boredom", ha="center", fontsize=10,
            style="italic")
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Facial ratios: move the eye line", fontsize=11,
                 fontweight="bold")
    variants = [("centre: generic", 5.0, "#1f3864"),
                ("top third: tough / heavy jaw", 6.6, "#e67e00"),
                ("bottom third: smart / baby-like", 3.4, "#2e7d32")]
    for i, (label, ey, color) in enumerate(variants):
        x0 = 0.4 + i * 3.3
        ax.add_patch(Rectangle((x0, 2.5), 2.8, 5.5, fill=False, ec=color, lw=2))
        ax.plot([x0, x0 + 2.8], [ey, ey], color=color, lw=2.5)
        ax.add_patch(Circle((x0 + 0.9, ey), 0.28, fill=False, ec=color, lw=1.5))
        ax.add_patch(Circle((x0 + 1.9, ey), 0.28, fill=False, ec=color, lw=1.5))
        ax.text(x0 + 1.4, 1.7, label, ha="center", fontsize=8.5)
    fig.suptitle("Fig 4 — Thirds grid, and what moving the eye line does",
                 fontsize=13, fontweight="bold")
    return save(fig, "force_character_fig4_thirds_face.png")


# ---------------------------------------------------------------- fig 5
def fig_silhouette_tone():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Silhouette reads character first", fontsize=11,
                 fontweight="bold")
    # open posture vs closed posture silhouettes (simple built figures)
    def figure(cx, open_posture):
        head = Circle((cx, 8.2), 0.9, fc="black", ec="none")
        ax.add_patch(head)
        ax.add_patch(Polygon([(cx - 0.9, 7.3), (cx + 0.9, 7.3),
                              (cx + 0.6, 3.2), (cx - 0.6, 3.2)],
                             closed=True, fc="black", ec="none"))
        if open_posture:  # chest out, arms wide
            ax.plot([cx - 0.9, cx - 2.6], [6.6, 7.6], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx + 0.9, cx + 2.6], [6.6, 7.6], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx - 0.5, cx - 1.0], [3.2, 0.6], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx + 0.5, cx + 1.0], [3.2, 0.6], color="black", lw=7,
                    solid_capstyle="round")
        else:  # bent over, hands in face
            ax.plot([cx - 0.9, cx - 0.4], [6.6, 8.0], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx + 0.9, cx + 0.4], [6.6, 8.0], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx - 0.5, cx - 0.9], [3.2, 0.6], color="black", lw=7,
                    solid_capstyle="round")
            ax.plot([cx + 0.5, cx + 0.9], [3.2, 0.6], color="black", lw=7,
                    solid_capstyle="round")
    figure(2.8, True)
    figure(7.4, False)
    ax.text(2.8, 0.1, "open: confident", ha="center", fontsize=10)
    ax.text(7.4, 0.1, "closed: withdrawn", ha="center", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Tonal contrast points at the focus", fontsize=11,
                 fontweight="bold")
    for i, (gray, lab) in enumerate([(0.5, "50% grey"), (0.75, "25% grey"),
                                     (1.0, "white")]):
        x0 = 0.6 + i * 3.2
        ax.add_patch(Polygon([(x0 + 1.5, 8.6), (x0 + 0.2, 5.4),
                              (x0 + 2.8, 5.4)], closed=True,
                             fc=str(gray), ec="#1f3864", lw=1.5))
        ax.add_patch(Circle((x0 + 1.5, 3.6), 1.1, fc="black", ec="none"))
        ax.text(x0 + 1.5, 1.6, lab, ha="center", fontsize=10)
        ax.text(x0 + 1.5, 0.9, "vs black figure", ha="center", fontsize=9,
                color="#555555")
    ax.text(5, 9.6, "highest contrast = most attention", ha="center",
            fontsize=10, style="italic")
    fig.suptitle("Fig 5 — Silhouette first, then tone at the focal point",
                 fontsize=13, fontweight="bold")
    return save(fig, "force_character_fig5_silhouette_tone.png")


def main():
    fig_force_curves()
    fig_spatial_box()
    fig_forceful_shape()
    fig_thirds_face()
    fig_silhouette_tone()
    print("=== FORCE: Character Design — demo verification ===")
    print("figures produced: %d" % len(OUT))
    for path in OUT:
        print("  OK  %s  (%d bytes)" % (os.path.basename(path),
                                        os.path.getsize(path)))
    print("tools rebuilt: applied-vs-directional force, spatial bounding box,")
    print("  forceful shape + triangle, law of thirds + facial ratios,")
    print("  silhouette + tonal contrast")
    print("exit: 0")


if __name__ == "__main__":
    main()
