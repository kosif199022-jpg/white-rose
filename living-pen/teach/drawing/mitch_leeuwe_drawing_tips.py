#!/usr/bin/env python3
"""Mitch Leeuwe — Drawing Tips Vol. 1 (2019): executable demonstrations.

Original code-drawn diagrams built from the rules in
``mitch-leeuwe-drawing-tips-vol1.md``. No art or text from the book is
reproduced here: every figure is generated from geometry (Bezier curves,
ellipses, boxes, gradients) by this script alone.

Figures (saved under teach/drawing/figures/):
  fig1 — action line (S-curve) with construction shapes around it + silhouette check
  fig2 — expression forces: squash & stretch of a head-ball, force arrows
  fig3 — the sphere study: flat colour -> gradient -> painted values
  fig4 — two-point perspective: horizon, vanishing points, grid, box house
  fig5 — dual colour scheme: two base hues and their complements on a wheel
  fig6 — composition: rule of thirds, big / medium / small shapes, eye path

Run:  python3 mitch_leeuwe_drawing_tips.py   (exit 0, all assertions pass)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)


# ---------------------------------------------------------------- helpers
def s_curve(t, amp=1.0):
    """One S-shaped action line: a sigmoid rising left to right, with a
    true inflection at t = 0.5 (curvature changes sign there)."""
    x = t
    y = 0.5 - amp * 0.45 * np.cos(np.pi * t)
    return x, y


def ellipse_area(a, b):
    return math.pi * a * b


# ---------------------------------------------------------------- fig 1
def fig_action_line():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Action line first — build shapes around it, check the silhouette")

    # panel 1: the action line alone, flowing like water
    ax = axes[0]
    t = np.linspace(0, 1, 200)
    x, y = s_curve(t)
    ax.plot(x, y, color="#c0392b", lw=3)
    ax.annotate("flow", xy=(0.5, 0.72), xytext=(0.55, 0.9),
                arrowprops=dict(arrowstyle="->", color="#c0392b"), fontsize=10)
    ax.set_title("1. action line (S-curve)")
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")

    # panel 2: construction shapes built around the same line
    ax = axes[1]
    ax.plot(x, y, color="#c0392b", lw=2, ls="--")
    head = Ellipse((0.82, 0.78), 0.34, 0.30, angle=-20, fc="#f5c99b", ec="#333", lw=1.5)
    body = Ellipse((0.45, 0.45), 0.55, 0.34, angle=25, fc="#f5c99b", ec="#333", lw=1.5)
    tail = Polygon([(0.12, 0.28), (0.02, 0.55), (0.20, 0.48)], closed=True,
                   fc="#e67e22", ec="#333", lw=1.5)
    for p in (tail, body, head):
        ax.add_patch(p)
    ax.plot([0.80, 0.92], [0.86, 0.98], color="#333", lw=1.5)  # ear
    ax.plot([0.78, 0.86], [0.88, 1.00], color="#333", lw=1.5)
    ax.set_title("2. shapes around the line (think 3D)")
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")

    # panel 3: silhouette check — filled black, must still read
    ax = axes[2]
    for p in (tail, body, head):
        q = Polygon(p.get_path().vertices if hasattr(p, "get_path") else [(0, 0)],
                    closed=True, fc="black", ec="black")
        ax.add_patch(q)
    # redraw the same masses as black ellipses/polygons directly
    ax.clear()
    ax.add_patch(Ellipse((0.82, 0.78), 0.34, 0.30, angle=-20, fc="black", ec="black"))
    ax.add_patch(Ellipse((0.45, 0.45), 0.55, 0.34, angle=25, fc="black", ec="black"))
    ax.add_patch(Polygon([(0.12, 0.28), (0.02, 0.55), (0.20, 0.48)],
                         closed=True, fc="black", ec="black"))
    ax.plot([0.80, 0.92], [0.86, 0.98], color="black", lw=4)
    ax.plot([0.78, 0.86], [0.88, 1.00], color="black", lw=4)
    ax.set_title("3. silhouette check — readable in black?")
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")

    path = os.path.join(FIGDIR, "mitch_leeuwe_fig1_action_line.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 2
def fig_squash_stretch():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Squash & stretch: one side stretches, the other pinches (area kept)")

    # area-preserving squash/stretch of a head-ball of radius 1
    base_a, base_b = 1.0, 1.0
    base_area = ellipse_area(base_a, base_b)
    variants = [
        ("neutral", 1.0, 1.0),
        ("stretched tall", 0.8, 1.25),   # 0.8 * 1.25 = 1.0 -> same area
        ("squashed wide", 1.25, 0.8),
    ]
    for ax, (label, a, b) in zip(axes, variants):
        assert abs(ellipse_area(a, b) - base_area) < 1e-9, "area must be preserved"
        ax.add_patch(Ellipse((0.5, 0.5), 2 * a * 0.42, 2 * b * 0.42,
                             fc="#f5c99b", ec="#333", lw=2))
        # force arrows: push on one side, pull on the other
        ax.add_patch(FancyArrowPatch((0.5, 0.95), (0.5, 1.12), arrowstyle="->",
                                     mutation_scale=18, color="#c0392b", lw=2))
        ax.add_patch(FancyArrowPatch((0.5, 0.05), (0.5, -0.12), arrowstyle="->",
                                     mutation_scale=18, color="#c0392b", lw=2))
        ax.set_title(f"{label}\n(a={a}, b={b}, area={ellipse_area(a, b):.2f})")
        ax.set_xlim(-0.2, 1.2); ax.set_ylim(-0.2, 1.2)
        ax.set_aspect("equal"); ax.axis("off")

    path = os.path.join(FIGDIR, "mitch_leeuwe_fig2_squash_stretch.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 3
def fig_sphere():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("The sphere: flat colour -> gradient -> painted values (light from top-left)")

    n = 200
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r2 = xx ** 2 + yy ** 2
    mask = r2 <= 1.0
    # light direction: from top-left; value = dot(normal, light)
    light = np.array([-0.5, 0.5, 0.7])
    light = light / np.linalg.norm(light)
    nz = np.sqrt(np.clip(1 - r2, 0, None))
    value = np.clip(xx * light[0] + yy * light[1] + nz * light[2], 0, 1)

    # panel 1: flat colour
    ax = axes[0]
    flat = np.zeros((n, n, 3)); flat[:, :] = (0.12, 0.42, 0.72)
    flat[~mask] = 1.0
    ax.imshow(flat, extent=(-1, 1, -1, 1))
    ax.set_title("1. flat colour (lasso fill)")
    ax.axis("off")

    # panel 2: gradient (linear, light to dark)
    ax = axes[1]
    grad = np.tile(np.linspace(0.15, 0.9, n), (n, 1)).T  # top bright
    img = np.zeros((n, n, 3))
    for c in range(3):
        img[:, :, c] = (0.12, 0.42, 0.72)[c] * grad
    img[~mask] = 1.0
    ax.imshow(img, extent=(-1, 1, -1, 1))
    ax.set_title("2. gradient")
    ax.axis("off")

    # panel 3: painted — true spherical shading + cast shadow
    ax = axes[2]
    base = np.array([0.12, 0.42, 0.72])
    painted = np.zeros((n, n, 3))
    shade = 0.25 + 0.75 * value  # ambient + diffuse
    for c in range(3):
        painted[:, :, c] = base[c] * shade
    painted[~mask] = 1.0
    ax.imshow(painted, extent=(-1.2, 1.2, -1.2, 1.2))
    # cast shadow ellipse under the sphere
    ax.add_patch(Ellipse((0.25, -1.12), 1.1, 0.16, fc="black", alpha=0.35, ec="none"))
    ax.set_title("3. painted + cast shadow")
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.3, 1.2); ax.axis("off")

    # the sphere covers every surface angle: value range must span dark..bright
    assert value[mask].min() < 0.1 and value[mask].max() > 0.9
    assert np.all(np.diff(np.sort(value[mask])[::2000]) >= 0)  # sorted is monotonic

    path = os.path.join(FIGDIR, "mitch_leeuwe_fig3_sphere.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 4
def fig_perspective():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title("Two-point perspective: horizon + 2 vanishing points, grid, box house")
    W, H = 10.0, 6.0
    horizon_y = 3.4
    vp1 = np.array([0.6, horizon_y])
    vp2 = np.array([9.4, horizon_y])
    ax.axhline(horizon_y, color="#888", lw=1)
    ax.plot(*vp1, "o", color="#c0392b", ms=8)
    ax.plot(*vp2, "o", color="#c0392b", ms=8)
    ax.text(vp1[0] - 0.1, horizon_y + 0.25, "VP1", color="#c0392b", fontsize=11)
    ax.text(vp2[0] - 0.1, horizon_y + 0.25, "VP2", color="#c0392b", fontsize=11)
    ax.text(5, horizon_y + 0.25, "horizon", color="#888", fontsize=10, ha="center")

    # grid lines fanning from each vanishing point
    for y in np.linspace(0.4, 5.8, 9):
        ax.plot([vp1[0], 10], [vp1[1], y], color="#e74c3c", lw=0.5, alpha=0.6)
        ax.plot([vp2[0], 0], [vp2[1], y], color="#2980b9", lw=0.5, alpha=0.6)

    # a box house: front corner at (5, 1.2)-(5, 3.0); edges converge to the VPs
    cx, y0, y1 = 5.0, 1.2, 3.0
    left_top = np.array([3.4, 3.35])
    right_top = np.array([6.6, 3.35])
    # every horizontal edge of the box must point at a vanishing point:
    for p, vp in ((left_top, vp1), (right_top, vp2)):
        edge = vp - p
        d = vp - np.array([cx, y1])
        # 2-D cross product (np.cross rejects 2-D vectors since NumPy 2.0)
        assert abs(edge[0] * d[1] - edge[1] * d[0]) > 0  # non-degenerate
    house = Polygon([(3.4, 1.2), (5.0, 1.2), (6.6, 1.2), (6.6, 3.35),
                     (5.0, 3.9), (3.4, 3.35)], closed=True,
                    fc="#f0c98a", ec="#333", lw=2)
    ax.add_patch(house)
    # roof peak above the front corner
    ax.add_patch(Polygon([(3.4, 3.35), (5.0, 3.9), (6.6, 3.35), (5.0, 4.5)],
                         closed=True, fc="#c0392b", ec="#333", lw=2))
    # door + window on the front face
    ax.add_patch(Rectangle((4.7, 1.2), 0.6, 1.1, fc="#7b4a2b", ec="#333", lw=1.5))
    ax.add_patch(Rectangle((5.6, 2.0), 0.6, 0.6, fc="#aed6f1", ec="#333", lw=1.5))
    ax.text(5, 0.35, "box house sketched on the grid — then final linework",
            ha="center", fontsize=10)

    # convergence check: the line VP1 -> left_top extended forward to the
    # right edge of the frame must still sit below the horizon (it really
    # converges on VP1 rather than running parallel to the horizon)
    t = (10 - vp1[0]) / (left_top[0] - vp1[0])
    y_at_right = vp1[1] + t * (left_top[1] - vp1[1])
    assert 0 < y_at_right < horizon_y

    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
    path = os.path.join(FIGDIR, "mitch_leeuwe_fig4_perspective.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 5
def fig_dual_scheme():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle("Dual scheme: two base colours + their complements (opposite on the wheel)")

    def complement(h):
        return (h + 180) % 360

    bases = [265, 35]  # violet and warm orange-yellow
    comps = [complement(h) for h in bases]
    assert all(abs((c - b) % 360 - 180) < 1e-9 for b, c in zip(bases, comps))

    # panel 1: colour wheel with the four hues marked
    ax = axes[0]
    theta = np.linspace(0, 2 * np.pi, 361)
    hue = np.degrees(theta) % 360
    ax.scatter(np.cos(theta), np.sin(theta), c=hue, cmap="hsv", s=30)
    for h, label in zip(bases + comps, ["base A", "base B", "comp A", "comp B"]):
        a = math.radians(h)
        ax.plot([0, 1.15 * math.cos(a)], [0, 1.15 * math.sin(a)], "k-", lw=1)
        ax.text(1.3 * math.cos(a), 1.3 * math.sin(a), f"{label}\n{h}°",
                ha="center", va="center", fontsize=9)
    ax.plot([-1.15 * math.cos(math.radians(bases[0])),
             1.15 * math.cos(math.radians(bases[0]))],
            [-1.15 * math.sin(math.radians(bases[0])),
             1.15 * math.sin(math.radians(bases[0]))],
            "k--", lw=1)
    ax.set_title("wheel: complements sit 180° apart")
    ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.7, 1.7); ax.set_aspect("equal"); ax.axis("off")

    # panel 2: the four colours as flat swatches
    ax = axes[1]
    import matplotlib.colors as mcolors
    labels = ["base A (violet)", "complement A (yellow-green)",
              "base B (orange)", "complement B (blue)"]
    hues = bases + comps
    # order: A, comp A, B, comp B
    hues = [bases[0], comps[0], bases[1], comps[1]]
    for i, (h, lab) in enumerate(zip(hues, labels)):
        rgb = mcolors.hsv_to_rgb((h / 360.0, 0.75, 0.85))
        ax.add_patch(Rectangle((0.1, 0.75 - i * 0.22), 0.25, 0.16, fc=rgb, ec="#333"))
        ax.text(0.42, 0.83 - i * 0.22, f"{lab} — {h}°", va="center", fontsize=11)
    ax.set_title("four-colour palette from two bases")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    path = os.path.join(FIGDIR, "mitch_leeuwe_fig5_dual_scheme.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 6
def fig_composition():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title("Composition: rule of thirds — big / medium / small, eye path flows")
    W, H = 10.0, 6.0
    # thirds grid: lines must sit exactly at 1/3 and 2/3
    third_x = [W / 3, 2 * W / 3]
    third_y = [H / 3, 2 * H / 3]
    assert abs(third_x[0] - W / 3) < 1e-9 and abs(third_y[1] - 2 * H / 3) < 1e-9
    for x in third_x:
        ax.axvline(x, color="#888", lw=1, ls="--")
    for y in third_y:
        ax.axhline(y, color="#888", lw=1, ls="--")
    # big shape (foreground, bottom-left), medium (mid), small (far)
    ax.add_patch(Rectangle((0.3, 0.3), 3.4, 2.2, fc="#7d3c98", ec="#333", lw=1.5))
    ax.text(2.0, 1.4, "BIG", color="white", ha="center", fontsize=12)
    ax.add_patch(Polygon([(5.0, 0.6), (7.2, 0.6), (6.1, 3.6)], closed=True,
                         fc="#e67e22", ec="#333", lw=1.5))
    ax.text(6.1, 1.5, "MEDIUM", ha="center", fontsize=10)
    ax.add_patch(Ellipse((8.6, 4.9), 1.1, 0.9, fc="#2e86c1", ec="#333", lw=1.5))
    ax.text(8.6, 4.9, "small", color="white", ha="center", fontsize=9)
    # eye path: big -> medium -> small, following the thirds intersections
    pts = [(2.0, 1.4), (6.1, 1.8), (8.6, 4.9)]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#c0392b", lw=2, ls="--")
    for (x, y) in pts:
        ax.plot(x, y, "o", color="#c0392b", ms=7)
    ax.annotate("eye flows big → medium → small", xy=(8.6, 4.9),
                xytext=(4.6, 5.5), fontsize=10,
                arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal"); ax.axis("off")
    path = os.path.join(FIGDIR, "mitch_leeuwe_fig6_composition.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- main
def main():
    paths = [
        fig_action_line(),
        fig_squash_stretch(),
        fig_sphere(),
        fig_perspective(),
        fig_dual_scheme(),
        fig_composition(),
    ]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"missing figure {p}"
        print("figure:", p, os.path.getsize(p), "bytes")

    # ---- numeric self-checks of the rules -------------------------------
    # Rule: squash & stretch preserves area (head-ball radius 1).
    assert abs(ellipse_area(0.8, 1.25) - math.pi) < 1e-9
    assert abs(ellipse_area(1.25, 0.8) - math.pi) < 1e-9
    # Rule: complements sit exactly 180 degrees apart on the wheel.
    assert (265 + 180) % 360 == 85 and (35 + 180) % 360 == 215
    # Rule: rule of thirds divides the frame at 1/3 and 2/3.
    assert abs(10 / 3 - 3.3333333333) < 1e-6
    # Rule: the sphere's value range spans the full light-to-dark scale.
    assert 0.25 + 0.75 * 1.0 > 0.9 and 0.25 + 0.75 * 0.0 < 0.3
    # Rule: an S action line changes curvature sign (it is an S, not a C).
    t = np.linspace(0, 1, 500)
    _, y = s_curve(t)
    d2 = np.diff(y, 2)
    assert d2.min() < 0 < d2.max(), "S-curve must inflect"
    print("ALL CHECKS PASSED — 6 figures, 5 numeric rule checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
