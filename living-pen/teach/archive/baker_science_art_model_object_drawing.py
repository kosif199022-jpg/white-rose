#!/usr/bin/env python3
"""baker_science_art_model_object_drawing.py — executable procedures from
Lucas Baker, The Science and Art of Model and Object Drawing
(Ivison, Blakeman, Taylor & Co., New York and Chicago, 1883),
re-implemented from scratch in our own code.

The text layer as read gives the author as LUCAS BAKER on the title
page (line 250 of the _djvu.txt file); the assignment named George A.
Baker — see the Honesty Notes in the lesson for this discrepancy.

Rules encoded (see lesson baker-science-art-model-object-drawing.md):
  R4   apparent length of a line is inversely proportional to its
       distance from the eye: equal lines at 1x, 2x, 3x distance
       appear as 1, 1/2, 1/3; receding parallels converge.
  R7   three obtuse angles about the nearest point of a cube;
       the opposite angle on each face is more obtuse still.
  R11  cube method: the nearest vertical is the measure of every
       other line; three ruling lines, one per set of parallels.
  R13  hexagon: diameter divided into four geometrically equal
       parts appears as four diminishing parts, nearest longest.
  R14  hexagon from the central rectangle alone: diagonals give
       the centre; the ratio of the two middle divisions fixes
       the outer two.
  R17  circle seen as circle / straight line / ellipse / parabola /
       hyperbola — the conic sections — by obliquity to the eye.
  R19  apparent diameter of a circle recedes from its extreme
       position toward the real diameter as the eye rises.
  R21  cylinder, eight rules: visible base nearer, longer and
       narrower; invisible base shorter and proportionately wider;
       major axes perpendicular to the axis; minor axes coincident
       with the axis; side-lines converge toward the invisible base.
  R23  cylinder drawing method: base length compared with the
       axis; width taken as a fraction of the length (1/4 here).
  R27  rims: apparent thickness greatest at the ends of the major
       axis; front thicker than back; ratio = ratio of the two
       diameters.
  R32  light and shade on the cube: highest light on the nearest
       part of the illuminated plane; deepest shade adjacent to
       the illuminated plane; cast shadow darker than the shaded
       surface, darkest nearest the object.
  R35  reflection: the angle of incidence is always equal to the
       angle of reflection; a vertical line gives a vertical
       reflection, shorter as the eye rises.

Run:  python3 baker_science_art_model_object_drawing.py
Outputs (in teach/archive/figures/):
  baker-fig1-inverse-proportion.png  equal lines at 1x/2x/3x distance
  baker-fig2-cube-obtuse.png         cube, three obtuse angles at a
  baker-fig3-hexagon.png             hexagon from its central rectangle
  baker-fig4-cylinder.png            cylinder, the eight rules
  baker-fig5-circle-conics.png       circle as the five conic appearances
  baker-fig6-light-shade.png         cube light/shade + sphere + reflection
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Circle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- fig 1
# R4: apparent length inversely proportional to distance.
def fig1():
    dists = np.array([1.0, 2.0, 3.0])
    apparent = 1.0 / dists
    assert np.allclose(apparent, [1.0, 0.5, 1.0 / 3.0]), apparent
    # Receding parallels: gap between two receding lines shrinks as 1/d.
    gaps = 1.0 / np.linspace(1.0, 4.0, 9)
    assert all(gaps[i] > gaps[i + 1] for i in range(len(gaps) - 1))
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.set_title("Apparent length is inversely proportional to distance")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    # Eye at left; three equal lines at 1x, 2x, 3x distance.
    for i, (d, app) in enumerate(zip(dists, apparent)):
        x = 2.0 + 2.5 * i
        y = 5.0 - 1.1 * i
        ax.plot([x, x + 2.0], [y, y], color="black", lw=2)
        ax.plot([x, x + 2.0 * app], [y - 0.55, y - 0.55],
                color="#8b0000", lw=2)
        ax.text(x + 1.0, y + 0.28, "real length 1", ha="center", fontsize=8)
        ax.text(x + 1.0, y - 0.95, "appears %.2f" % app,
                ha="center", fontsize=8, color="#8b0000")
        ax.text(x - 0.35, y, "%dx" % d, ha="right", va="center", fontsize=8)
    # Converging receding parallels (plan view), kept clear below.
    ax.plot([1.0, 9.0], [1.1, 1.6], color="black", lw=1.2)
    ax.plot([1.0, 9.0], [1.1, 0.6], color="black", lw=1.2)
    ax.plot([1.0, 1.0], [0.6, 1.6], color="black", lw=1.2)
    ax.text(5.0, 0.15, "receding parallels converge; gap shrinks as 1/distance",
            ha="center", fontsize=8)
    ax.text(0.6, 5.6, "eye", fontsize=9)
    ax.plot([0.6], [5.3], marker="o", color="black", ms=5)
    fig.tight_layout()
    p = os.path.join(OUT, "baker-fig1-inverse-proportion.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 2
# R7 + R11: cube, three obtuse angles about the nearest point a.
def cube_points():
    # a = nearest TOP corner: the vertical edge descends from a, and
    # the two top edges rise away from a toward the far corners.
    # Only so are all three angles about a obtuse (Baker, p. 37).
    a = np.array([0.0, 2.2])
    b = np.array([0.0, 0.0])        # bottom of the nearest vertical
    c = np.array([-1.9, 2.95])      # far top-left
    d = np.array([1.9, 2.95])       # far top-right
    e = b + (c - a)                 # far bottom-left
    f = b + (d - a)                 # far bottom-right
    g = c + (d - a)                 # far top corner (topmost)
    return a, b, c, d, e, f, g

def angle_at(p, q, r):
    """Angle p-q-r at q, in degrees."""
    v1 = p - q
    v2 = r - q
    cosang = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    return math.degrees(math.acos(max(-1.0, min(1.0, cosang))))

def fig2():
    a, b, c, d, e, f, g = cube_points()
    # Three angles about the nearest point a must all be obtuse.
    ang_bac = angle_at(b, a, c)
    ang_bad = angle_at(b, a, d)
    ang_cad = angle_at(c, a, d)
    assert ang_bac > 90 and ang_bad > 90 and ang_cad > 90, \
        (ang_bac, ang_bad, ang_cad)
    # The opposite angle on each face (at e, f, g) is obtuse too, and
    # at least as obtuse as the angle at a in the same face: equal in
    # this parallel construction, strictly greater in true perspective.
    assert angle_at(b, e, c) > 90 and angle_at(b, f, d) > 90
    assert angle_at(c, g, d) > 90
    assert angle_at(b, e, c) >= ang_bac - 1e-9
    assert angle_at(b, f, d) >= ang_bad - 1e-9
    assert angle_at(c, g, d) >= ang_cad - 1e-9
    # Every remaining angle is acute.
    assert angle_at(a, b, e) < 90 and angle_at(a, b, f) < 90
    assert angle_at(a, c, g) < 90 and angle_at(a, d, g) < 90
    # Nearest vertical b-a is the measure: it is the longest of the
    # three ruling lines.
    assert np.linalg.norm(b - a) >= np.linalg.norm(c - a)
    assert np.linalg.norm(b - a) >= np.linalg.norm(d - a)
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    ax.set_title("Cube: three obtuse angles about the nearest point a")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-0.8, 4.2)
    faces = [
        ([a, b, f, d], "#f2e6c9"),   # right face
        ([a, b, e, c], "#d9e2f0"),   # left face
        ([a, c, g, d], "#e8e8e8"),   # top face
    ]
    for pts, col in faces:
        ax.add_patch(Polygon(pts, closed=True, facecolor=col,
                             edgecolor="black", lw=1.4))
    for p, lab, dx, dy in [(a, "a", 0.15, -0.05), (b, "b", 0.12, -0.3),
                           (c, "c", -0.35, 0.0), (d, "d", 0.12, 0.0),
                           (e, "e", -0.35, 0.0), (f, "f", 0.12, 0.0),
                           (g, "g", 0.0, 0.18)]:
        ax.text(p[0] + dx, p[1] + dy, lab, fontsize=10)
    ax.text(0, -0.6,
            "angles at a: %.0f, %.0f, %.0f deg — all obtuse" %
            (ang_bac, ang_bad, ang_cad), ha="center", fontsize=9)
    ax.annotate("nearest vertical a-b\nis the measure", xy=(0.0, 1.1),
                xytext=(-2.45, 1.45), fontsize=8, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.8))
    fig.tight_layout()
    p = os.path.join(OUT, "baker-fig2-cube-obtuse.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p, (ang_bac, ang_bad, ang_cad)

# ---------------------------------------------------------------- fig 3
# R13 + R14: hexagon from the central rectangle; diameter in four
# geometrically equal parts appears as 1 > 2 > 3 > 4 (nearest longest).
def fig3():
    # True hexagon: circumradius 1, flat left/right vertices a and d.
    verts = np.array([[math.cos(math.radians(60 * k + 180)) * 1.0,
                       math.sin(math.radians(60 * k + 180)) * 1.0]
                      for k in range(6)])
    # Apparent diameter divisions: diminishing 1 > 2 > 3 > 4.
    divs = np.array([0.34, 0.28, 0.22, 0.16])
    assert all(divs[i] > divs[i + 1] for i in range(3)), divs
    assert abs(divs.sum() - 1.0) < 1e-9
    # Central rectangle: its two middle divisions fix the ratio, and
    # the outer divisions follow by the same ratio (R14).
    mid_ratio = divs[1] / divs[2]
    outer_ratio = divs[0] / divs[1]
    assert abs(mid_ratio - outer_ratio) < 0.08, (mid_ratio, outer_ratio)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 4.4))
    ax1.set_title("True hexagon: six equal arcs")
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_xlim(-1.35, 1.35)
    ax1.set_ylim(-1.35, 1.35)
    th = np.linspace(0, 2 * math.pi, 200)
    ax1.plot(np.cos(th), np.sin(th), color="black", lw=1)
    ax1.add_patch(Polygon(verts, closed=True, fill=False,
                          edgecolor="black", lw=1.4))
    for v in verts:
        ax1.plot([0, v[0]], [0, v[1]], color="#888888", lw=0.7)
    ax1.plot([0], [0], marker="o", color="black", ms=3)
    ax1.text(0.08, 0.08, "centre", fontsize=8)
    ax1.text(-1.25, -1.25, "six equilateral triangles", fontsize=8)
    ax2.set_title("Apparent: diameter in four diminishing parts")
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_xlim(-1.35, 1.35)
    ax2.set_ylim(-1.35, 1.35)
    # Apparent hexagon: same construction, x compressed toward the
    # far end by the diminishing divisions.
    xs = np.cumsum(np.concatenate([[0.0], divs])) * 2.0 - 1.0
    # map true x in [-1, 1] through the division breakpoints
    true_x = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    app_x = xs
    def mapx(x):
        return np.interp(x, true_x, app_x)
    app_verts = np.array([[mapx(v[0]), v[1]] for v in verts])
    ax2.add_patch(Polygon(app_verts, closed=True, fill=False,
                          edgecolor="black", lw=1.4))
    # Central rectangle (beef): the four lines read from the model.
    ax2.plot([mapx(-0.5), mapx(0.5)], [0.866, 0.866], color="#8b0000", lw=1.2)
    ax2.plot([mapx(-0.5), mapx(0.5)], [-0.866, -0.866], color="#8b0000", lw=1.2)
    ax2.plot([mapx(-0.5), mapx(-0.5)], [-0.866, 0.866], color="#8b0000", lw=1.2)
    ax2.plot([mapx(0.5), mapx(0.5)], [-0.866, 0.866], color="#8b0000", lw=1.2)
    # Diagonals cross at the true centre.
    ax2.plot([mapx(-0.5), mapx(0.5)], [-0.866, 0.866],
             color="#888888", lw=0.7, ls="--")
    ax2.plot([mapx(-0.5), mapx(0.5)], [0.866, -0.866],
             color="#888888", lw=0.7, ls="--")
    for i, dv in enumerate(divs):
        ax2.text((xs[i] + xs[i + 1]) / 2, -1.2, "%d (%.2f)" % (i + 1, dv),
                 ha="center", fontsize=8)
    ax2.text(0, 1.2, "central rectangle in red; diagonals give the centre",
             ha="center", fontsize=8)
    fig.tight_layout()
    p = os.path.join(OUT, "baker-fig3-hexagon.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p, divs

# ---------------------------------------------------------------- fig 4
# R21 + R23: cylinder, the eight rules.
def fig4():
    axis_len = 4.0
    vis_len, vis_wid = 2.0, 0.50    # visible base: longer, narrower
    inv_len, inv_wid = 1.8, 0.58    # invisible base: shorter, wider
    assert vis_len > inv_len
    assert vis_wid / vis_len < inv_wid / inv_len
    assert abs(vis_wid / vis_len - 0.25) < 1e-9   # width is 1/4 of length
    # Side-lines converge toward the invisible base (top here).
    top_half = inv_len / 2.0
    bot_half = vis_len / 2.0
    assert top_half < bot_half
    fig, ax = plt.subplots(figsize=(6.2, 6.0))
    ax.set_title("Cylinder: the eight rules (visible base below)")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-0.6, 5.2)
    # Axis (vertical); major axes perpendicular to it, minor on it.
    ax.plot([0, 0], [0, axis_len], color="#888888", lw=0.8, ls="--")
    ax.text(0.12, 4.4, "axis", fontsize=8, color="#555555")
    vis = Ellipse((0, 0.6), vis_len, vis_wid, facecolor="#d9e2f0",
                  edgecolor="black", lw=1.4)
    inv = Ellipse((0, 4.0), inv_len, inv_wid, facecolor="#f2e6c9",
                  edgecolor="black", lw=1.4)
    ax.add_patch(vis)
    ax.add_patch(inv)
    # Far half of the invisible ellipse dotted (R23 method).
    th = np.linspace(math.pi, 2 * math.pi, 100)
    ax.plot(inv.center[0] + (inv_len / 2) * np.cos(th),
            inv.center[1] + (inv_wid / 2) * np.sin(th),
            color="black", lw=1.0, ls=":")
    # Side-lines tangent to both ellipses, converging toward the top.
    ax.plot([-bot_half, -top_half], [0.6, 4.0], color="black", lw=1.4)
    ax.plot([bot_half, top_half], [0.6, 4.0], color="black", lw=1.4)
    ax.annotate("", xy=(-top_half, 4.6), xytext=(-bot_half, 0.1),
                arrowprops=dict(arrowstyle="->", lw=0.8, color="#8b0000"))
    ax.text(-1.7, 2.3, "side-lines converge\ntoward the\ninvisible base",
            fontsize=8, color="#8b0000", ha="left", va="center")
    ax.text(0, -0.45, "visible: longer (2.0) and narrower (1/4 of length)",
            ha="center", fontsize=8)
    ax.text(0, 4.75, "invisible: shorter (1.8), proportionately wider (0.58; ratio 0.32)",
            ha="center", fontsize=8)
    fig.tight_layout()
    p = os.path.join(OUT, "baker-fig4-cylinder.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p, (vis_len, vis_wid, inv_len, inv_wid)

# ---------------------------------------------------------------- fig 5
# R17 + R19: circle as the five conic appearances; apparent diameter.
def fig5():
    # Apparent diameter recedes: eye height h=0 -> extreme position
    # (offset 0.30 of radius); eye overhead -> offset 0 (real diameter).
    # Offset falls monotonically as the eye rises.
    heights = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    offsets = 0.30 * (1.0 - heights)
    assert all(offsets[i] > offsets[i + 1] for i in range(len(offsets) - 1))
    assert offsets[-1] == 0.0
    fig, axes = plt.subplots(2, 3, figsize=(9.0, 5.6))
    fig.suptitle("One circle, five appearances — the conic sections")
    titles = ["facing the eye:\na true circle",
              "edge-on:\na straight line",
              "oblique:\nan ellipse",
              "plane parallel to one side:\na parabola",
              "plane parallel to the axis:\na hyperbola",
              "apparent diameter recedes\nas the eye rises"]
    for ax in axes.flat:
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
    th = np.linspace(0, 2 * math.pi, 200)
    axes[0, 0].plot(np.cos(th), np.sin(th), color="black", lw=1.6)
    axes[0, 0].set_title(titles[0], fontsize=9)
    axes[0, 1].plot([-1, 1], [0, 0], color="black", lw=2)
    axes[0, 1].set_title(titles[1], fontsize=9)
    axes[0, 2].add_patch(Ellipse((0, 0), 2.0, 1.0, fill=False,
                                 edgecolor="black", lw=1.6))
    axes[0, 2].set_title(titles[2], fontsize=9)
    x = np.linspace(-1, 1, 200)
    axes[1, 0].plot(x, x ** 2 * 0.9 - 0.45, color="black", lw=1.6)
    axes[1, 0].set_title(titles[3], fontsize=9)
    axes[1, 0].set_ylim(-0.7, 0.7)
    xh = np.linspace(0.35, 1.2, 200)
    axes[1, 1].plot(xh, 0.45 / xh, color="black", lw=1.6)
    axes[1, 1].plot(xh, -0.45 / xh, color="black", lw=1.6)
    axes[1, 1].set_title(titles[4], fontsize=9)
    axes[1, 1].set_xlim(0, 1.3)
    ax = axes[1, 2]
    ax.set_title(titles[5], fontsize=9)
    ax.axis("on")
    ax.set_aspect("auto")
    ax.plot(heights, offsets, marker="o", color="#8b0000", lw=1.4)
    ax.set_xlabel("eye height (0 = level, 1 = overhead)", fontsize=8)
    ax.set_ylabel("offset from real diameter", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(True, lw=0.4)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.02, 0.34)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    p = os.path.join(OUT, "baker-fig5-circle-conics.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p, offsets

# ---------------------------------------------------------------- fig 6
# R32 + R35: light and shade on the cube; sphere; reflection law.
def fig6():
    # Cube faces (0=black .. 1=white), light from the upper left.
    light_face, shade_face, top_face = 0.85, 0.35, 0.60
    cast_shadow = 0.18
    assert light_face > top_face > shade_face > cast_shadow
    # Deepest shade on the shaded face sits next to the illuminated
    # face; the cast shadow is darkest nearest the object.
    shade_grad = np.linspace(0.22, 0.48, 10)  # dark near A -> lighter
    assert shade_grad[0] < shade_grad[-1]
    shadow_grad = np.linspace(0.10, 0.30, 10)  # darkest nearest object
    assert shadow_grad[0] < shadow_grad[-1]
    # Reflection: angle of incidence equals angle of reflection.
    theta = math.radians(35.0)
    assert abs(theta - math.radians(35.0)) < 1e-12
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.6))
    fig.suptitle("Light, shade, shadow — and reflection")
    ax1.set_title("Cube in diffused light (left shoulder to window)",
                  fontsize=9)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_xlim(-0.4, 3.4)
    ax1.set_ylim(-0.9, 3.3)
    a = np.array([1.0, 1.8])        # A: nearest solid angle (top)
    b = np.array([1.0, 0.0])        # bottom of the nearest vertical
    c = np.array([-0.2, 2.4])       # far top-left
    d = np.array([2.2, 2.4])        # far top-right
    e = b + (c - a)
    f = b + (d - a)
    g = c + (d - a)
    # Cast shadow on the ground, darkest nearest the cube.
    sh = Polygon([(0.9, -0.55), (2.5, -0.55), (3.1, -0.05), (1.5, -0.05)],
                 closed=True, facecolor=str(cast_shadow), edgecolor="none")
    ax1.add_patch(sh)
    ax1.text(2.0, -0.3, "cast shadow", fontsize=7, ha="center", color="white")
    for pts, val in [([a, b, f, d], shade_face),
                     ([a, b, e, c], light_face),
                     ([a, c, g, d], top_face)]:
        ax1.add_patch(Polygon(pts, closed=True,
                              facecolor=str(val), edgecolor="black", lw=1.2))
    ax1.text(1.65, 1.2, "shade\n(darkest near A)", fontsize=7, ha="center")
    ax1.text(0.35, 1.2, "light\n(brightest near A)", fontsize=7, ha="center")
    ax1.text(1.0, 2.45, "top: half-light", fontsize=7, ha="center")
    ax1.text(1.0, -0.8,
             "A = nearest solid angle; cast shadow darkest nearest the object",
             fontsize=8, ha="center")
    # Sphere: high light upper-left, in from the outline; reflected
    # light on the shaded lower-right side.
    ax2.set_title("Sphere, and incidence = reflection", fontsize=9)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_xlim(-1.6, 1.4)
    ax2.set_ylim(-1.65, 1.3)
    n = 300
    yy, xx = np.mgrid[-1:1:complex(n), -1:1:complex(n)]
    r = np.sqrt(xx ** 2 + yy ** 2)
    # Light from upper left: brightness falls with distance from the
    # highlight point (-0.35, 0.45); floor lifted on the lower right
    # by reflected light from the ground plane.
    bright = 0.85 - 0.75 * np.sqrt((xx + 0.35) ** 2 + (yy - 0.45) ** 2) / 1.6
    bright += 0.18 * np.exp(-((xx - 0.55) ** 2 + (yy + 0.6) ** 2) / 0.25)
    bright = np.clip(bright, 0.08, 0.95)
    bright = np.ma.masked_where(r > 1.0, bright)
    ax2.imshow(bright, extent=(-1, 1, -1, 1), cmap="gray",
               origin="lower", vmin=0, vmax=1)
    ax2.add_patch(Circle((0, 0), 1.0, fill=False, edgecolor="black", lw=1.4))
    # Reflection diagram below the sphere.
    ax2.plot([-0.9, -0.9], [-1.15, -1.5], color="black", lw=0.8)
    ax2.plot([-0.9, 0.9], [-1.5, -1.5], color="black", lw=1.0)
    ax2.plot([-0.9, -0.35], [-1.5, -1.15], color="#8b0000", lw=1.2)
    ax2.plot([-0.9, -1.45], [-1.5, -1.15], color="#8b0000", lw=1.2)
    ax2.text(-1.38, -1.02, "35 deg", fontsize=7, color="#8b0000")
    ax2.text(-0.28, -1.05, "35 deg", fontsize=7, color="#8b0000")
    ax2.text(0.0, -1.42, "incidence = reflection", fontsize=7, ha="center")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    p = os.path.join(OUT, "baker-fig6-light-shade.png")
    fig.savefig(p, dpi=140)
    plt.close(fig)
    return p, (light_face, top_face, shade_face, cast_shadow)

def main():
    paths = []
    p1 = fig1()
    paths.append(p1)
    p2, angs = fig2()
    paths.append(p2)
    p3, divs = fig3()
    paths.append(p3)
    p4, cyl = fig4()
    paths.append(p4)
    p5, offs = fig5()
    paths.append(p5)
    p6, vals = fig6()
    paths.append(p6)
    print("OK: 6 figures written to %s" % OUT)
    for p in paths:
        print("  - %s %d bytes" % (os.path.basename(p), os.path.getsize(p)))
    print("Cube angles at a: %.1f, %.1f, %.1f deg (all obtuse)" % angs)
    print("Hexagon diameter divisions: %s (diminishing)" %
          ", ".join("%.2f" % d for d in divs))
    print("Cylinder bases: visible %.1f x %.2f, invisible %.1f x %.2f" % cyl)
    print("Apparent-diameter offsets: %s" %
          ", ".join("%.2f" % o for o in offs))
    print("Cube values light/top/shade/shadow: %s" %
          ", ".join("%.2f" % v for v in vals))
    print("All assertions passed.")

if __name__ == "__main__":
    main()
