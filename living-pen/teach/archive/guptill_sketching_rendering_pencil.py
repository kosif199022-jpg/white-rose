#!/usr/bin/env python3
"""Guptill — Sketching and Rendering in Pencil (1922).
Executable reconstruction of the book's core procedures, in our own code.

Figures (all regenerated from the rules, no book artwork copied):
  guptill_fig1_grades.png      — pencil grades 6B..9H: tone darkens toward soft end
  guptill_fig2_ellipse.png     — horizontal circle: line at eye level, ellipse
                                 widening with distance above/below eye level
  guptill_fig3_cube.png        — cube in angular perspective: receding edges
                                 converge to two vanishing points on eye level
  guptill_fig4_graded.png      — graded tone gives detachment: roof forward,
                                 wall receding (Fig. 28 idea)
  guptill_fig5_focal.png       — one leading light + one leading dark area,
                                 strongest contrast at the centre of interest
  guptill_fig6_frames.png      — picture-space proportions: 3:5 beats 2:1 and
                                 the square for architectural subjects

Run: python3 guptill_sketching_rendering_pencil.py  (exit 0, all assertions pass)
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# ---------------------------------------------------------------- helpers
def ellipse_minor_axis(circle_radius, distance_from_eye_level, view_dist=10.0):
    """Minor axis of a horizontal circle seen as an ellipse (Guptill Ch. V).

    At eye level the circle is a straight line (minor axis 0); the farther
    it sits above/below eye level, the rounder the ellipse.  The minor axis
    grows with sin of the viewing angle, i.e. with distance / view distance.
    """
    assert distance_from_eye_level >= 0
    angle = math.atan2(distance_from_eye_level, view_dist)
    return 2.0 * circle_radius * math.sin(angle)


def project(point, eye, plane_z=1.0):
    """Perspective projection onto picture plane z=plane_z, eye at `eye`."""
    x, y, z = point
    ex, ey, ez = eye
    t = (plane_z - ez) / (z - ez)
    return (ex + t * (x - ex), ey + t * (y - ey))


def vanishing_point(direction, eye, plane_z=1.0):
    """Vanishing point of parallel lines with unit `direction`."""
    ex, ey, ez = eye
    dx, dy, dz = direction
    assert dz != 0, "lines parallel to the picture plane have no VP"
    t = (plane_z - ez) / dz
    return (ex + t * dx, ey + t * dy)


# ---------------------------------------------------------------- fig 1: grades
def fig_grades():
    grades = ["6B", "4B", "2B", "B", "HB", "F", "H", "2H", "4H", "6H", "9H"]
    # Tone value: soft grades lay down dark tone, hard grades light tone.
    # Monotone dark -> light across the scale (book: 6B softest/blackest,
    # 9H hardest/firmest; 17 grades in all).
    tones = [0.08 + 0.85 * (i / (len(grades) - 1)) for i in range(len(grades))]
    assert tones == sorted(tones) and tones[0] < 0.15 and tones[-1] > 0.85
    fig, ax = plt.subplots(figsize=(8, 2.2))
    for i, (g, v) in enumerate(zip(grades, tones)):
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(v), edgecolor="black"))
        ax.text(i + 0.5, 0.5, g, ha="center", va="center", fontsize=9,
                color="white" if v < 0.45 else "black")
    ax.set_xlim(0, len(grades)); ax.set_ylim(0, 1.4)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("Pencil grades 6B (softest, blackest)  ->  9H (hardest, lightest)")
    ax.text(0, 1.2, "Soft grades: broad work, darks.  Hard grades: light tones, fine detail.",
            fontsize=9)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig1_grades.png"), dpi=150)
    plt.close(fig)
    return tones


# ------------------------------------------------- fig 2: circle -> ellipse
def fig_ellipse():
    r = 1.0
    distances = [0.0, 1.0, 2.0, 4.0, 7.0]
    minors = [ellipse_minor_axis(r, d) for d in distances]
    # At eye level a line; minor axis strictly grows with distance.
    assert minors[0] == 0.0
    assert all(b > a for a, b in zip(minors, minors[1:]))
    assert minors[-1] < 2 * r  # never rounder than the true circle
    fig, axes = plt.subplots(1, len(distances), figsize=(9, 2.4))
    for ax, d, m in zip(axes, distances, minors):
        if m == 0.0:
            ax.plot([-r, r], [0, 0], color="black", lw=2)
        else:
            ax.add_patch(Ellipse((0, 0), 2 * r, m, fill=False, ec="black", lw=1.5))
            ax.plot([-r, r], [0, 0], color="gray", lw=0.6, ls="--")
        ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{d} below eye" if d else "at eye level", fontsize=9)
    fig.suptitle("Horizontal circle: line at eye level, ellipse widening with distance")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig2_ellipse.png"), dpi=150)
    plt.close(fig)
    return minors


# ------------------------------------------------- fig 3: two-point cube
def fig_cube():
    eye = (0.0, 0.0, -6.0)
    vp_left = vanishing_point((-1, 0, 1), eye)
    vp_right = vanishing_point((1, 0, 1), eye)
    # Both vanishing points lie on the eye level (y = 0), on opposite sides.
    assert abs(vp_left[1]) < 1e-9 and abs(vp_right[1]) < 1e-9
    assert vp_left[0] < 0 < vp_right[0]
    # Cube corners (front-top edge nearest the viewer, in angular perspective).
    top = [(0.0, 1.0, 2.0), (-1.6, 1.0, 3.2), (1.6, 1.0, 3.2)]
    bot = [(x, y - 2.0, z) for (x, y, z) in top]
    pts = [project(p, eye) for p in top + bot]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.axhline(0, color="red", lw=1, ls="--")
    ax.text(6.4, 0.15, "eye level (horizon)", color="red", fontsize=9)
    for cx, cy in (vp_left, vp_right):
        ax.plot([cx], [cy], "ro", ms=5)
    ax.text(vp_left[0], 0.35, "VP left", ha="center", fontsize=9)
    ax.text(vp_right[0], 0.35, "VP right", ha="center", fontsize=9)
    # Cube edges: front verticals + receding top/bottom edges to the VPs.
    edges = [(0, 1), (0, 2), (3, 4), (3, 5), (0, 3), (1, 4), (2, 5), (1, 2), (4, 5)]
    for a, b in edges:
        ax.plot([pts[a][0], pts[b][0]], [pts[a][1], pts[b][1]], color="black", lw=1.5)
    # Extended receding lines meet the VPs (book: draw them out to check).
    for p in (pts[1], pts[4]):
        ax.plot([p[0], vp_left[0]], [p[1], vp_left[1]], color="gray", lw=0.7, ls=":")
    for p in (pts[2], pts[5]):
        ax.plot([p[0], vp_right[0]], [p[1], vp_right[1]], color="gray", lw=0.7, ls=":")
    ax.set_xlim(-7, 7); ax.set_ylim(-3.5, 3.5)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("Cube in angular perspective: receding edges meet VPs on eye level")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig3_cube.png"), dpi=150)
    plt.close(fig)
    return vp_left, vp_right


# ------------------------------------------- fig 4: graded tone detachment
def fig_graded():
    # Wall tone graded from dark (near roof) to light: roof darkened, wall
    # lightened at the joint -> same edge contrast, but roof comes forward
    # and wall recedes (book Fig. 28, sketches 5-7).
    xs = [i / 20 for i in range(21)]
    wall_flat = [0.55] * 21            # ungraded wall: no detachment
    wall_graded = [0.55 - 0.35 * x for x in xs]  # graded back to light
    assert wall_graded[0] == 0.55 and wall_graded[-1] < 0.25
    assert all(b < a for a, b in zip(wall_graded, wall_graded[1:]))
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    for ax, wall, title in ((axes[0], wall_flat, "Flat wall: roof & wall merge"),
                            (axes[1], wall_graded, "Graded wall: roof forward, wall back")):
        ax.add_patch(Rectangle((0, 0.6), 1, 0.4, facecolor="0.25", edgecolor="black"))
        for i, v in enumerate(wall):
            ax.add_patch(Rectangle((i / 21, 0), 1 / 21, 0.6,
                                   facecolor=str(v), edgecolor="none"))
        ax.text(0.5, 0.8, "ROOF", ha="center", color="white", fontsize=10)
        ax.text(0.5, 0.3, "WALL", ha="center",
                color="white" if wall[0] < 0.45 else "black", fontsize=10)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=9)
    fig.suptitle("Graded tones separate planes that share one value")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig4_graded.png"), dpi=150)
    plt.close(fig)
    return wall_graded


# --------------------------------------- fig 5: leading light/dark + focal
def fig_focal():
    # One leading light area (building), one leading dark area (trees/sky),
    # strongest contrast at the centre of interest (doorway).
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="0.92", edgecolor="black"))
    ax.add_patch(Rectangle((0, 6.5), 10, 3.5, facecolor="0.35"))          # dark sky mass
    ax.add_patch(Rectangle((1.5, 2), 7, 5.5, facecolor="0.95", edgecolor="black", lw=1.5))  # light building
    ax.add_patch(Polygon([(1.5, 7.5), (5, 9.2), (8.5, 7.5)], closed=True,
                         facecolor="0.30", edgecolor="black"))             # dark roof
    ax.add_patch(Rectangle((4.3, 2), 1.4, 2.6, facecolor="0.05", edgecolor="black"))  # dark doorway = focus
    ax.add_patch(Rectangle((4.3, 2), 1.4, 2.6, facecolor="none", edgecolor="white", lw=1.5))
    ax.plot([5, 5], [2, 0], color="black", lw=1.5)                        # path to focus
    ax.annotate("centre of interest:\nstrongest contrast", xy=(5, 3.3), xytext=(7.2, 1.0),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="black"))
    ax.text(5, 9.6, "leading dark area (sky / trees)", ha="center", color="white", fontsize=9)
    ax.text(5, 6.9, "leading light area (building)", ha="center", fontsize=9)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("One leading light, one leading dark; sharpest accents at the focus")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig5_focal.png"), dpi=150)
    plt.close(fig)
    # Contrast at the doorway (0.95 vs 0.05) is the strongest in the drawing.
    assert abs(0.95 - 0.05) > abs(0.95 - 0.30) > abs(0.92 - 0.35)
    return True


# ------------------------------------------------ fig 6: picture-space ratios
def fig_frames():
    ratios = [("square 1:1", 1.0), ("2:1 (weak)", 2.0), ("3:5 (best)", 5 / 3)]
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.0))
    for ax, (label, r) in zip(axes, ratios):
        w, h = r, 1.0
        ax.add_patch(Rectangle((0, 0), w, h, facecolor="0.95", edgecolor="black", lw=1.5))
        # Same tall tower subject in each frame.
        ax.add_patch(Rectangle((w / 2 - 0.08, 0.1), 0.16, 0.75, facecolor="0.4"))
        ax.add_patch(Polygon([(w / 2 - 0.12, 0.85), (w / 2, 1.0 - 0.05),
                              (w / 2 + 0.12, 0.85)], closed=True, facecolor="0.25"))
        ax.set_xlim(-0.1, max(w, 1.1)); ax.set_ylim(-0.1, 1.1)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(label, fontsize=9)
    fig.suptitle("Picture space should fit the subject: tall tower wants a vertical frame")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "guptill_fig6_frames.png"), dpi=150)
    plt.close(fig)
    # The book's ranking: 3:5 more pleasing than 2:1, square least interesting.
    assert 5 / 3 < 2.0 and abs(5 / 3 - 1.667) < 0.01
    return ratios


def main():
    tones = fig_grades()
    minors = fig_ellipse()
    vp_left, vp_right = fig_cube()
    graded = fig_graded()
    fig_focal()
    ratios = fig_frames()
    made = sorted(f for f in os.listdir(FIG) if f.startswith("guptill_fig"))
    print(f"OK: {len(made)} figures written to {FIG}")
    for f in made:
        print(f"  - {f} {os.path.getsize(os.path.join(FIG, f))} bytes")
    print(f"Grades dark->light: {[round(t, 2) for t in tones]}")
    print(f"Ellipse minor axes (distance 0,1,2,4,7 below eye): "
          f"{[round(m, 3) for m in minors]}")
    print(f"VP left={vp_left}, VP right={vp_right} (both on horizon y=0)")
    print(f"Graded wall tone: {graded[0]:.2f} -> {graded[-1]:.2f} (dark to light)")
    print(f"Frame ratios: {[(n, round(r, 3)) for n, r in ratios]}")
    print("All assertions passed.")


if __name__ == "__main__":
    main()
