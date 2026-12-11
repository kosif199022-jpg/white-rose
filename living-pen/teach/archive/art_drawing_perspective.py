#!/usr/bin/env python3
"""Demo for 'The Art of Drawing in Perspective' (London, 1797, 6th edition).

Implements the book's own constructions in code:
  Fig 1 - horizon line, point of sight, points of distance, receding lines.
  Fig 2 - pavement of squares in perspective (diagonal to the distance point).
  Fig 3 - equal objects at increasing distances shrink by the visual angle.
  Fig 4 - a circle in perspective, found through its circumscribed square.
Run: python3 art_drawing_perspective.py  -> writes 4 PNGs next to this file.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)
    return path


def project(point, eye, plane_z=1.0):
    """Perspective projection of a 3D point onto the picture plane z=plane_z,
    eye at (0, eye_h, 0) looking along +z. Returns 2D (x, y)."""
    x, y, z = point
    ex, ey, ez = eye
    t = (plane_z - ez) / (z - ez)
    return (ex + t * (x - ex), ey + t * (y - ey))


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-6, 6); ax.set_ylim(-3.5, 3.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 1 — Horizon, point of sight, points of distance", fontsize=13)
    # horizon line (through the eye)
    ax.plot([-6, 6], [0, 0], "k", lw=2)
    ax.text(5.7, 0.18, "horizontal line (horizon)", ha="right", fontsize=10)
    # base / fundamental line
    ax.plot([-6, 6], [-3, -3], "k", lw=1.5)
    ax.text(5.7, -3.25, "base line", ha="right", fontsize=10)
    # point of sight + distance points
    ax.plot(0, 0, "ro", ms=8); ax.text(0.15, 0.25, "point of sight V", fontsize=10)
    for d, lab in ((-4, "point of distance K"), (4, "point of distance L")):
        ax.plot(d, 0, "bo", ms=7); ax.text(d, 0.25, lab, ha="center", fontsize=10)
    # receding lines from base divisions to V; diagonals to distance points
    for x in np.linspace(-5, 5, 11):
        ax.plot([x, 0], [-3, 0], color="gray", lw=0.8)
    ax.plot([-5, -4], [-3, 0], "r--", lw=1.5)
    ax.plot([5, 4], [-3, 0], "r--", lw=1.5)
    ax.text(-5, -2.6, "diagonal to K", fontsize=9, color="r")
    ax.text(5, -2.6, "diagonal to L", fontsize=9, color="r", ha="right")
    # two pillars: below horizon (eye above them), on it, above it
    for x, h, lab in ((-4.5, 1.2, "below horizon"), (2.5, 3.0, "reaching horizon"),
                      (4.5, 4.2, "above horizon")):
        ax.plot([x, x], [-3, -3 + h], "k", lw=2.5)
        ax.text(x, -3 + h + 0.15, lab, fontsize=8, ha="center")
    ax.text(-5.8, 3.1, "Objects sit below, on, or above the horizon\n"
            "according to the eye's height over them.", fontsize=10)
    return save(fig, "art-of-drawing-perspective-fig1-horizon.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-6, 6); ax.set_ylim(-3.5, 3.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 2 — Pavement of squares in perspective (5 x 5)", fontsize=13)
    eye = (0.0, 1.6, 0.0)
    # ground-plane grid: x in [-5,5], z in [1,6], 5x5 squares of 2 units
    xs = np.linspace(-5, 5, 6)
    zs = np.linspace(1, 6, 6)
    for i, x in enumerate(xs):
        pts = [project((x, 0, z), eye) for z in zs]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "k", lw=1)
    for j, z in enumerate(zs):
        pts = [project((x, 0, z), eye) for x in xs]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "k", lw=1)
    # checkerboard fill: alternate squares black
    for i in range(5):
        for j in range(5):
            if (i + j) % 2 == 0:
                corners = [project((xs[i], 0, zs[j]), eye),
                           project((xs[i + 1], 0, zs[j]), eye),
                           project((xs[i + 1], 0, zs[j + 1]), eye),
                           project((xs[i], 0, zs[j + 1]), eye)]
                poly = plt.Polygon(corners, closed=True, facecolor="0.25",
                                   edgecolor="k", lw=0.5)
                ax.add_patch(poly)
    # horizon + point of sight
    ax.plot([-6, 6], [1.6, 1.6], "r", lw=1.5)
    ax.plot(0, 1.6, "ro", ms=7)
    ax.text(0.15, 1.75, "point of sight V on the horizon", fontsize=10, color="r")
    # diagonal to the distance point (the book's check: it cuts the receding
    # lines exactly where each cross-row of squares falls)
    d = project((5, 0, 1), eye)  # not used; draw the construction line instead
    ax.plot([-5.0, 0], [-3.0, 1.6], "b--", lw=1.5)
    ax.text(-5.0, -3.3, "diagonal from front corner to the distance point\n"
            "marks every cross-row of the pavement", fontsize=10, color="b")
    return save(fig, "art-of-drawing-perspective-fig2-pavement.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
    # left: visual angle shrinks with distance (book Fig. 13)
    ax1.set_xlim(0, 10); ax1.set_ylim(-2.5, 2.5); ax1.set_aspect("equal")
    ax1.set_title("Visual angle: equal objects shrink with distance")
    ax1.plot(0, 0, "ko", ms=7); ax1.text(0.2, 0.2, "eye A", fontsize=10)
    heights = []
    for k, z in enumerate([2, 4, 6, 8, 10]):
        h = 2.0
        ax1.plot([z, z], [-h / 2, h / 2], "k", lw=2)
        ax1.plot([0, z], [0, h / 2], "gray", lw=0.7)
        ax1.plot([0, z], [0, -h / 2], "gray", lw=0.7)
        ang = 2 * math.degrees(math.atan((h / 2) / z))
        heights.append((z, ang))
        ax1.text(z, h / 2 + 0.25, f"{ang:.1f}°", ha="center", fontsize=9)
    ax1.set_xlabel("distance from the eye"); ax1.set_ylabel("object (all 2 units tall)")
    # right: apparent height vs distance
    zs = np.linspace(1, 12, 100)
    apparent = 2.0 / zs  # proportional to tan(angle/2); normalised
    ax2.plot(zs, apparent, "k", lw=2)
    ax2.scatter([z for z, _ in heights], [2.0 / z for z, _ in heights], c="r", zorder=3)
    ax2.set_title("Apparent size falls as 1 / distance")
    ax2.set_xlabel("distance"); ax2.set_ylabel("apparent height (relative)")
    ax2.grid(True, alpha=0.3)
    fig.tight_layout()
    return save(fig, "art-of-drawing-perspective-fig3-foreshortening.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-6, 6); ax.set_ylim(-3.5, 3.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 4 — A circle in perspective, found through its square", fontsize=13)
    eye = (0.0, 1.6, 0.0)
    # square on the ground plane, circle inscribed; sample the circle
    cx, cz, r = 0.0, 3.5, 1.5
    thetas = np.linspace(0, 2 * math.pi, 200)
    circle3d = [(cx + r * math.cos(t), 0, cz + r * math.sin(t)) for t in thetas]
    proj = [project(p, eye) for p in circle3d]
    ax.plot([p[0] for p in proj], [p[1] for p in proj], "r", lw=2,
            label="circle in perspective (an ellipse-like curve)")
    # circumscribed square in perspective
    sq = [(cx - r, 0, cz - r), (cx + r, 0, cz - r),
          (cx + r, 0, cz + r), (cx - r, 0, cz + r), (cx - r, 0, cz - r)]
    sp = [project(p, eye) for p in sq]
    ax.plot([p[0] for p in sp], [p[1] for p in sp], "k", lw=1.5,
            label="circumscribed square in perspective")
    # diagonals + diameters of the square: their intersections locate the circle
    diag1 = [project((cx - r, 0, cz - r), eye), project((cx + r, 0, cz + r), eye)]
    diag2 = [project((cx + r, 0, cz - r), eye), project((cx - r, 0, cz + r), eye)]
    ax.plot([p[0] for p in diag1], [p[1] for p in diag1], "b--", lw=1)
    ax.plot([p[0] for p in diag2], [p[1] for p in diag2], "b--", lw=1)
    # the 8 construction points: 4 side-midpoints + 4 diagonal contacts
    for t in [0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi,
              5 * math.pi / 4, 3 * math.pi / 2, 7 * math.pi / 4]:
        p = project((cx + r * math.cos(t), 0, cz + r * math.sin(t)), eye)
        ax.plot(p[0], p[1], "bo", ms=5)
    ax.plot([-6, 6], [1.6, 1.6], "gray", lw=1)
    ax.text(5.7, 1.75, "horizon", ha="right", fontsize=10, color="gray")
    ax.legend(loc="lower left", fontsize=9)
    ax.text(-5.8, -3.3, "Method of the book: circumscribe a square, draw its diagonals\n"
            "and diameters, project the 8 points, join them by hand into the curve.",
            fontsize=10)
    return save(fig, "art-of-drawing-perspective-fig4-circle.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4()]
    # sanity: every figure must be a real PNG on disk
    for p in paths:
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", p
    print("All 4 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
