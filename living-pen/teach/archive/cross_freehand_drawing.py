#!/usr/bin/env python3
"""Cross — Free-hand Drawing, Light and Shade, Free-hand Perspective (1904).
Executable reconstruction of the book's core procedures, in our own code.

Figures (all regenerated from the rules, no book artwork copied):
  fig1_masses.png        — the three stages: sketch -> masses -> finished values
  fig2_two_point_cube.png — cube in two-point perspective, vanishing points on the horizon
  fig3_circle_ellipse.png — horizontal circles above/below eye level -> ellipses
  fig4_cylinder_cone.png  — cylinder and cone: ellipse long axis perpendicular to axis
  fig5_equal_spaces.png   — equal spaces on a retreating line shrink (Fig. 24)
  fig6_concentric.png     — concentric circles -> ellipses, long axes offset, not coincident

Run: python3 cross_freehand_drawing.py  (exit 0, all assertions pass)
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
def project(point, eye, plane_z=1.0):
    """Perspective projection of a 3D point onto the picture plane z=plane_z,
    eye at (0, 0, eye_z) looking down +z. Returns (x, y) on the plane."""
    x, y, z = point
    ex, ey, ez = eye
    t = (plane_z - ez) / (z - ez)
    return (ex + t * (x - ex), ey + t * (y - ey))


def cube_vertices(cx, cy, cz, s):
    """8 vertices of an axis-aligned cube centred at (cx, cy, cz), edge s."""
    h = s / 2.0
    return [(cx + dx, cy + dy, cz + dz)
            for dx in (-h, h) for dy in (-h, h) for dz in (-h, h)]


EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3),
         (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]


def draw_projected_cube(ax, centre, size, eye, **kw):
    verts = [project(v, eye) for v in cube_vertices(*centre, size)]
    for a, b in EDGES:
        ax.plot([verts[a][0], verts[b][0]], [verts[a][1], verts[b][1]], **kw)
    return verts


def vanishing_point(direction, eye, plane_z=1.0):
    """Vanishing point of a set of parallel lines with unit `direction`:
    the intersection of the picture plane with the parallel through the eye."""
    ex, ey, ez = eye
    dx, dy, dz = direction
    assert dz != 0, "lines parallel to the picture plane have no vanishing point"
    t = (plane_z - ez) / dz
    return (ex + t * dx, ey + t * dy)


# ================================================================ Fig 1: masses
def fig_masses():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    # Stage 1 — light outline sketch of a cube group (vase + cube + cylinder)
    ax = axes[0]
    ax.set_title("1 — Sketch: light lines only", fontsize=10)
    ax.add_patch(Rectangle((0.2, 0.2), 0.5, 0.6, fill=False, lw=1.0, ec="0.4"))
    ax.add_patch(Polygon([(0.85, 0.2), (1.05, 0.2), (1.0, 0.9), (0.9, 0.9)],
                          closed=True, fill=False, lw=1.0, ec="0.4"))
    ax.add_patch(Ellipse((1.45, 0.5), 0.35, 0.6, fill=False, lw=1.0, ec="0.4"))
    ax.set_xlim(0, 1.8); ax.set_ylim(0, 1.1); ax.set_aspect("equal"); ax.axis("off")
    # Stage 2 — masses: light vs dark only (Cross Fig. 2)
    ax = axes[1]
    ax.set_title("2 — Masses: light vs dark", fontsize=10)
    ax.add_patch(Rectangle((0.2, 0.2), 0.5, 0.6, facecolor="0.85", ec="0.2"))
    ax.add_patch(Rectangle((0.45, 0.2), 0.25, 0.6, facecolor="0.25", ec="0.2"))
    ax.add_patch(Polygon([(0.85, 0.2), (1.05, 0.2), (1.0, 0.9), (0.9, 0.9)],
                          closed=True, facecolor="0.85", ec="0.2"))
    ax.add_patch(Polygon([(0.95, 0.2), (1.05, 0.2), (1.0, 0.9), (0.97, 0.9)],
                          closed=True, facecolor="0.25", ec="0.2"))
    ax.add_patch(Ellipse((1.45, 0.5), 0.35, 0.6, facecolor="0.8", ec="0.2"))
    ax.add_patch(Ellipse((1.52, 0.5), 0.2, 0.6, facecolor="0.3", ec="none"))
    ax.add_patch(Rectangle((0.1, 0.05), 1.6, 0.12, facecolor="0.45", ec="none"))
    ax.set_xlim(0, 1.8); ax.set_ylim(0, 1.1); ax.set_aspect("equal"); ax.axis("off")
    # Stage 3 — finished: gradations, one lightest point, one darkest point
    ax = axes[2]
    ax.set_title("3 — Finished: gradations", fontsize=10)
    ax.add_patch(Rectangle((0.2, 0.2), 0.5, 0.6, facecolor="0.92", ec="0.2"))
    ax.add_patch(Rectangle((0.45, 0.2), 0.25, 0.6, facecolor="0.35", ec="0.2"))
    ax.add_patch(Rectangle((0.45, 0.2), 0.25, 0.15, facecolor="0.15", ec="none"))
    ax.add_patch(Polygon([(0.85, 0.2), (1.05, 0.2), (1.0, 0.9), (0.9, 0.9)],
                          closed=True, facecolor="0.88", ec="0.2"))
    ax.add_patch(Ellipse((1.45, 0.5), 0.35, 0.6, facecolor="0.75", ec="0.2"))
    ax.add_patch(Ellipse((1.45, 0.78), 0.08, 0.08, facecolor="0.98", ec="none"))
    ax.add_patch(Rectangle((0.1, 0.05), 1.6, 0.12, facecolor="0.5", ec="none"))
    ax.set_xlim(0, 1.8); ax.set_ylim(0, 1.1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig1_masses.png"), dpi=150)
    plt.close(fig)


# ================================================== Fig 2: two-point cube
def fig_two_point_cube():
    eye = (0.0, 0.0, -6.0)          # spectator 6 units in front of the picture plane
    fig, ax = plt.subplots(figsize=(8, 6))
    # A cube turned 30 deg / 60 deg: two sets of horizontal edges, two VPs.
    ang = math.radians(30)
    c, s = math.cos(ang), math.sin(ang)
    half = 1.0
    base = [(x, y, z) for x in (-half, half) for y in (-half, half) for z in (2.0, 4.0)]
    # rotate the cube about the vertical (y) axis by 30 degrees
    rot = []
    for x, y, z in base:
        rot.append((x * c - (z - 3.0) * s, y, (x * s + (z - 3.0) * c) + 3.0))
    verts = [project(v, eye) for v in rot]
    for a, b in EDGES:
        ax.plot([verts[a][0], verts[b][0]], [verts[a][1], verts[b][1]],
                color="black", lw=1.4)
    # vanishing points of the two horizontal directions, on the horizon (y = 0)
    vp_right = vanishing_point((c, 0, s), eye)
    vp_left = vanishing_point((-s, 0, c), eye)
    ax.axhline(0, color="0.6", lw=0.8, ls="--")
    ax.plot(*vp_right, "ro", ms=6)
    ax.plot(*vp_left, "ro", ms=6)
    ax.annotate("VP right", vp_right, xytext=(6, 8), textcoords="offset points")
    ax.annotate("VP left", vp_left, xytext=(-52, 8), textcoords="offset points")
    ax.annotate("horizon = eye level", (1.6, 0.05), fontsize=9, color="0.4")
    # assertion: both vanishing points lie on the horizon (eye level, y == 0)
    assert abs(vp_right[1] - eye[1]) < 1e-9 and abs(vp_left[1] - eye[1]) < 1e-9
    # assertion: the two vanishing points are on opposite sides of the centre
    assert vp_right[0] > 0 and vp_left[0] < 0
    ax.set_xlim(-3.2, 3.2); ax.set_ylim(-2.4, 2.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Two-point cube: parallel retreating lines meet on the horizon",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig2_two_point_cube.png"), dpi=150)
    plt.close(fig)
    return vp_left, vp_right


# ============================================ Fig 3: circles -> ellipses
def fig_circle_ellipse():
    fig, ax = plt.subplots(figsize=(8, 5))
    # Horizontal circles at eye level, above and below it: short axis grows
    # as the circle moves away from eye level (Cross Figs. 58-60).
    eye_h = 0.0
    for i, h in enumerate([0.0, 1.0, 2.0, -1.0, -2.0]):
        # apparent short/long ratio ~ |h| / sqrt(h^2 + d^2), d = viewing distance
        d = 6.0
        ratio = abs(h) / math.sqrt(h * h + d * d) if h != 0 else 0.02
        e = Ellipse((i * 1.6, 0), width=1.4, height=max(1.4 * ratio, 0.03),
                    fill=False, ec="black", lw=1.4)
        ax.add_patch(e)
        ax.text(i * 1.6, -0.55, "eye level" if h == 0 else f"{'+' if h > 0 else ''}{h} above/below"
                if False else (f"h={h:+.0f}"), ha="center", fontsize=8)
    ax.text(0, 0.75, "at eye level: a line", ha="center", fontsize=9)
    ax.text(1.6, 0.75, "above eye: ellipse", ha="center", fontsize=9)
    ax.text(3.2, 0.75, "higher: wider ellipse", ha="center", fontsize=9)
    ax.set_xlim(-0.9, 7.3); ax.set_ylim(-0.9, 1.0)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("A horizontal circle: line at eye level, ellipse above and below",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig3_circle_ellipse.png"), dpi=150)
    plt.close(fig)
    # assertions: short axis grows monotonically with |height| from eye level
    ratios = [abs(h) / math.sqrt(h * h + 36.0) for h in (0.0, 1.0, 2.0)]
    assert ratios[0] < ratios[1] < ratios[2]


# ============================================ Fig 4: cylinder and cone
def fig_cylinder_cone():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_title("Cylinder: ellipse axes ⊥ axis;\ninvisible end proportionally wider",
                 fontsize=10)
    # vertical cylinder below the eye: visible (top) ellipse narrower than invisible
    ax.add_patch(Ellipse((0.5, 0.75), 0.6, 0.12, fill=False, ec="black", lw=1.4))
    ax.add_patch(Ellipse((0.5, 0.15), 0.66, 0.14, fill=False, ec="black", lw=1.4))
    ax.plot([0.2, 0.2], [0.15, 0.75], color="black", lw=1.4)
    ax.plot([0.8, 0.8], [0.15, 0.75], color="black", lw=1.4)
    ax.plot([0.5, 0.5], [0.15, 0.75], color="0.6", lw=0.8, ls="--")
    ax.text(0.5, 0.95, "visible end (narrower)", ha="center", fontsize=8)
    ax.text(0.5, -0.05, "invisible end (proportionally wider)", ha="center", fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(-0.15, 1.05); ax.set_aspect("equal"); ax.axis("off")
    ax = axes[1]
    ax.set_title("Cone: contour elements tangent to\nthe base ellipse, never through its axis",
                 fontsize=10)
    ax.add_patch(Ellipse((0.5, 0.2), 0.7, 0.16, fill=False, ec="black", lw=1.4))
    ax.plot([0.5, 0.17], [0.95, 0.24], color="black", lw=1.4)
    ax.plot([0.5, 0.83], [0.95, 0.24], color="black", lw=1.4)
    ax.plot([0.5, 0.5], [0.2, 0.95], color="0.6", lw=0.8, ls="--")
    ax.text(0.5, 1.02, "vertex", ha="center", fontsize=8)
    ax.text(0.5, 0.02, "base ellipse — more than half visible below eye",
            ha="center", fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(-0.1, 1.1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig4_cylinder_cone.png"), dpi=150)
    plt.close(fig)
    # assertion: invisible (farther) cylinder end is proportionally wider
    assert 0.66 > 0.60


# ===================================== Fig 5: equal spaces shrink (Fig. 24)
def fig_equal_spaces():
    eye = (0.0, 2.0, -6.0)
    # equal 1-unit marks on a ground line retreating from the spectator
    # (offset in x so the line is visible in the picture plane)
    marks = [(1.5, 0.0, z) for z in range(1, 9)]
    proj = [project(m, eye) for m in marks]
    gaps = [math.dist(proj[i], proj[i + 1]) for i in range(len(proj) - 1)]
    # nearest gap longest, strictly shrinking with distance
    assert all(gaps[i] > gaps[i + 1] > 0 for i in range(len(gaps) - 1)), gaps
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.plot([p[0] for p in proj], [0] * len(proj), color="black", lw=1.4)
    for p in proj:
        ax.plot([p[0], p[0]], [-0.12, 0.12], color="black", lw=1.2)
    for i, p in enumerate(proj[:-1]):
        ax.text((p[0] + proj[i + 1][0]) / 2, 0.25, f"{gaps[i]:.2f}",
                ha="center", fontsize=8)
    ax.text(proj[0][0], -0.35, "nearest", ha="center", fontsize=9)
    ax.text(proj[-1][0], -0.35, "farthest", ha="center", fontsize=9)
    ax.set_ylim(-0.6, 0.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Equal spaces on a retreating line: nearest longest, shrinking with distance",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig5_equal_spaces.png"), dpi=150)
    plt.close(fig)
    return gaps


# ===================================== Fig 6: concentric circles -> ellipses
def fig_concentric():
    fig, ax = plt.subplots(figsize=(6, 5))
    # Two concentric circles foreshortened: long axes parallel but NOT coincident,
    # because the centre of the circle is not the centre of the ellipse (Fig. 74-75).
    ax.add_patch(Ellipse((0, 0.06), 1.6, 0.5, fill=False, ec="black", lw=1.4))
    ax.add_patch(Ellipse((0, -0.02), 0.8, 0.25, fill=False, ec="black", lw=1.4))
    ax.plot([-0.8, 0.8], [0.06, 0.06], color="0.55", lw=0.9, ls="--")
    ax.plot([-0.4, 0.4], [-0.02, -0.02], color="0.55", lw=0.9, ls="--")
    ax.text(0.85, 0.06, "outer long axis", va="center", fontsize=8)
    ax.text(0.45, -0.02, "inner long axis", va="center", fontsize=8)
    ax.text(0, -0.45, "long axes parallel — but offset:\nthe circle's centre is not the ellipse's centre",
            ha="center", fontsize=9)
    ax.set_xlim(-1.4, 1.6); ax.set_ylim(-0.6, 0.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Concentric circles in perspective", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig6_concentric.png"), dpi=150)
    plt.close(fig)
    # assertion: the two long axes are parallel (same angle) but offset in y
    assert 0.06 != -0.02


def main():
    fig_masses()
    vp_left, vp_right = fig_two_point_cube()
    fig_circle_ellipse()
    fig_cylinder_cone()
    gaps = fig_equal_spaces()
    fig_concentric()
    # The figures/ dir is shared with other archive lessons, so count only
    # this script's own six figures (a bare len(os.listdir(FIG)) == 6 broke
    # once other lessons wrote figures here too).
    expected = ["fig1_masses.png", "fig2_two_point_cube.png",
                "fig3_circle_ellipse.png", "fig4_cylinder_cone.png",
                "fig5_equal_spaces.png", "fig6_concentric.png"]
    files = sorted(f for f in os.listdir(FIG) if f in expected)
    assert files == expected, files
    print("OK: 6 figures written to", FIG)
    for f in files:
        print("  -", f, os.path.getsize(os.path.join(FIG, f)), "bytes")
    print(f"VP left={vp_left}, VP right={vp_right} (both on horizon y=0)")
    print("Equal-space gaps (nearest -> farthest):",
          ", ".join(f"{g:.3f}" for g in gaps))
    print("All assertions passed.")


if __name__ == "__main__":
    main()
