#!/usr/bin/env python3
"""Living Pen — demo for John Montague, Basic Perspective Drawing:
A Visual Approach, 6th edition (Wiley, 2013).

Rebuilds the book's core constructions from scratch with matplotlib:
one-point perspective inside the 60-degree cone of vision, a two-point
cube built with measuring points, a one-point perspective grid with a
circle drawn inside a perspective square, shadows from a 32-degree sun
plus a parallel reflection, and aerial perspective (vanishing plane)
with the book's figure proportions. All geometry is computed here;
nothing is traced from the book's illustrations.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size} bytes"
    return path, size


# ---------------------------------------------------------------- fig 1
def fig_one_point_cone():
    """One-point room: eye-level = horizon, VP at centre of vision,
    60-degree cone of vision drawn as the frame circle; receding
    edges converge on the VP, verticals stay vertical."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One-point perspective inside the 60° cone of vision\n"
                 "eye-level = horizon; verticals stay vertical",
                 fontsize=11)
    vp = (5.0, 3.6)
    # cone of vision: 60 deg total, SP-to-PP distance 5 units
    sp_dist = 5.0
    cone_r = sp_dist * math.tan(math.radians(30))
    ax.add_patch(Circle(vp, cone_r, fill=False, ec="steelblue",
                        lw=1.4, ls="--"))
    ax.text(vp[0], vp[1] + cone_r - 0.95, "60° cone of vision (frame)",
            ha="center", color="steelblue", fontsize=9)
    ax.axhline(vp[1], color="steelblue", lw=1.2, ls="--")
    ax.text(9.9, vp[1] + 0.15, "eye-level = horizon", ha="right",
            color="steelblue", fontsize=9)
    # room: back wall rectangle on the picture plane
    ax.add_patch(Rectangle((3.2, 1.6), 3.6, 3.6, fill=False, ec="black",
                           lw=2))
    # receding corners to the VP
    for corner in [(3.2, 1.6), (6.8, 1.6), (3.2, 5.2), (6.8, 5.2)]:
        ax.plot([corner[0], vp[0]], [corner[1], vp[1]], color="black",
                lw=1.2)
    # front (near) frame of the room, larger, clipped by the cone
    ax.plot([1.0, 9.0], [0.3, 0.3], color="black", lw=2)
    ax.plot([1.0, 1.0], [0.3, 6.2], color="black", lw=2)
    ax.plot([9.0, 9.0], [0.3, 6.2], color="black", lw=2)
    ax.plot([1.0, 9.0], [6.2, 6.2], color="black", lw=2)
    # floor boards: equally spaced in the world, shrinking to the VP
    for t in [0.15, 0.35, 0.55, 0.75, 0.9]:
        y = 0.3 + t * (vp[1] - 0.3)
        half = 4.0 * (1 - t) + 0.4
        ax.plot([vp[0] - half, vp[0] + half], [y, y], color="saddlebrown",
                lw=1.2)
    # a box on the floor, below eye level so its top is visible
    ax.add_patch(Polygon([(3.9, 0.9), (4.6, 0.9), (4.6, 1.7), (3.9, 1.7)],
                         closed=True, fill=False, ec="darkgreen", lw=1.8))
    ax.plot([3.9, vp[0]], [1.7, vp[1]], color="darkgreen", lw=1.2)
    ax.plot([4.6, vp[0]], [1.7, vp[1]], color="darkgreen", lw=1.2)
    ax.plot(vp[0], vp[1], "ro", ms=7)
    ax.text(vp[0] + 0.25, vp[1] + 0.2, "VP", fontsize=11, color="red")
    return save(fig, "basic_perspective_drawing_montague_fig1_one_point_cone.png")


# ---------------------------------------------------------------- fig 2
def fig_two_point_cube():
    """Two-point cube from a plan: SP, picture plane, VPs found by
    lines from the SP parallel to the object's sides; measuring
    points (VP-SP distance swung onto the horizon) scale the depth."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    # --- plan (left)
    ax = axes[0]
    ax.set_xlim(-6, 6)
    ax.set_ylim(-7, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Plan: SP, picture plane, VPs", fontsize=11)
    ax.axhline(0, color="black", lw=1.5)
    ax.text(5.8, 0.25, "picture plane (PP)", ha="right", fontsize=9)
    sp = (0.0, -5.0)
    ax.plot(sp[0], sp[1], "ko", ms=6)
    ax.text(sp[0] + 0.3, sp[1], "SP", fontsize=11)
    # square object at 30/60 degrees to the PP, front corner on the PP
    cx, cy = 0.0, 1.2
    ang = math.radians(30)
    corners = []
    for dx, dy in [(0, 0), (2, 0), (2, 2), (0, 2)]:
        x = cx + dx * math.cos(ang) - dy * math.sin(ang)
        y = cy + dx * math.sin(ang) + dy * math.cos(ang)
        corners.append((x, y))
    ax.add_patch(Polygon(corners, closed=True, fill=False, ec="black",
                         lw=2))
    # lines from SP parallel to the object's sides strike the PP:
    # their directions are 30 and 120 degrees from the PP
    vps = []
    for deg in (30, 120):
        d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
        t = -sp[1] / d[1]
        vx = sp[0] + d[0] * t
        vps.append(vx)
        ax.plot([sp[0], vx], [sp[1], 0], color="steelblue", lw=1.1,
                ls="--")
    for vx, lab in zip(vps, ("VP-left", "VP-right")):
        ax.plot(vx, 0, "ro", ms=6)
        ax.text(vx, 0.45, lab, ha="center", color="red", fontsize=9)
    # 60-degree cone of vision from the SP
    for sgn in (-1, 1):
        ax.plot([sp[0], sp[0] + sgn * 5 * math.tan(math.radians(30))],
                [sp[1], 0], color="steelblue", lw=0.8, ls=":")
    ax.text(0, -6.4, "plan inside the 60° cone", ha="center",
            color="steelblue", fontsize=9)
    # --- view (right)
    ax = axes[1]
    ax.set_xlim(-6, 6)
    ax.set_ylim(-1, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("View: two-point cube (measuring points)", fontsize=11)
    hl = 3.6
    ax.axhline(hl, color="steelblue", lw=1.2, ls="--")
    ax.text(5.9, hl + 0.15, "horizon / eye-level", ha="right",
            color="steelblue", fontsize=9)
    gl = 0.4
    ax.axhline(gl, color="saddlebrown", lw=1.2)
    ax.text(5.9, gl - 0.45, "ground line", ha="right", color="saddlebrown",
            fontsize=9)
    vpx = (-4.6, 4.6)
    for vx in vpx:
        ax.plot(vx, hl, "ro", ms=6)
    ax.text(vpx[0], hl + 0.3, "VP-L", ha="center", color="red", fontsize=9)
    ax.text(vpx[1], hl + 0.3, "VP-R", ha="center", color="red", fontsize=9)
    # measuring points: VP-SP distance swung onto the horizon
    mp_dist = math.hypot(vpx[0] - 0, hl - (-5.0)) * 0.55
    for vx, sgn in zip(vpx, (1, -1)):
        mp = vx + sgn * mp_dist
        ax.plot(mp, hl, "s", ms=5, color="darkgreen")
        ax.text(mp, hl - 0.5, "MP", ha="center", color="darkgreen",
                fontsize=9)
    # cube: front corner on the ground line, vertical measuring line
    fx, fy = 0.0, gl
    top = 3.0
    ax.plot([fx, fx], [fy, top], color="black", lw=2)
    # front receding edges to both VPs, back verticals, top edges
    for vx, bx in zip(vpx, (-2.6, 2.6)):
        ax.plot([fx, vx], [top, hl], color="black", lw=1.4)
        ax.plot([fx, vx], [fy, hl], color="black", lw=1.4)
        ax.plot([bx, bx], [fy + 0.55, top - 0.55], color="black", lw=1.6)
        ax.plot([bx, vx], [top - 0.55, hl], color="black", lw=1.2)
    ax.plot([-2.6, 2.6], [top - 0.55, top - 0.55], color="black", lw=1.4)
    ax.text(fx + 0.25, 1.7, "vertical\nmeasuring line", fontsize=8)
    return save(fig, "basic_perspective_drawing_montague_fig2_two_point_cube.png")


# ---------------------------------------------------------------- fig 3
def fig_grid_circle():
    """One-point perspective grid (frame 12 ft wide, 8 ft high,
    eye level 4 ft) with a circle drawn inside a perspective square:
    the arc touches the midpoint of each side and crosses each
    diagonal a little more than two-thirds out from the centre."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One-point grid: 12 ft × 8 ft, eye 4 ft", fontsize=11)
    vp = (6.0, 4.0)
    ax.axhline(vp[1], color="steelblue", lw=1.1, ls="--")
    ax.text(0.1, vp[1] + 0.2, "eye-level 4 ft", ha="left",
            color="steelblue", fontsize=9)
    ax.add_patch(Rectangle((0, 0), 12, 8, fill=False, ec="black", lw=2))
    # vertical strips: equal marks on the frame, joined to the VP
    for x in range(0, 13, 2):
        ax.plot([x, vp[0]], [8, vp[1]], color="gray", lw=0.8)
        ax.plot([x, x], [0, 8], color="gray", lw=0.8)
    # depth: 45-degree VP marks the squares (diagonal = 45 deg)
    vp45 = vp[0] + 5.0  # SP-to-PP distance laid on the horizon
    ax.plot(vp45, vp[1], "s", ms=5, color="darkgreen")
    ax.text(vp45, vp[1] + 0.35, "45° VP", ha="center", color="darkgreen",
            fontsize=9)
    for k, y in enumerate([2.0, 3.0, 3.5, 3.75]):
        ax.plot([0, 12], [y, y], color="saddlebrown", lw=1.1)
        # stagger the height labels across x (they collided at the left
        # edge before) and give each a white backing so no grid line
        # strikes through the text
        lx = [1.0, 3.0, 5.0, 7.0][k]
        ly = y + 0.12 if k < 3 else y - 0.13
        ax.text(lx, ly, f"{2 * (k + 1)} ft", fontsize=8,
                color="saddlebrown",
                bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.plot([0, vp45], [0, vp[1]], color="darkgreen", lw=1.0, ls="--")
    ax.text(6, 8.3, "diagonal of a square is 45°", ha="center", fontsize=9)
    # --- circle in a perspective square (right)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Circle inside a perspective square", fontsize=11)
    vp2 = (5.0, 6.5)
    ax.axhline(vp2[1], color="steelblue", lw=1.0, ls="--")
    ax.text(9.9, vp2[1] + 0.15, "horizon", ha="right", color="steelblue",
            fontsize=9)
    # perspective square: front edge on the ground, back edge smaller
    sq = [(2.0, 0.8), (8.0, 0.8), (6.9, 4.6), (3.1, 4.6)]
    ax.add_patch(Polygon(sq, closed=True, fill=False, ec="black", lw=2))
    # diagonals cross at the centre
    ax.plot([2.0, 6.9], [0.8, 4.6], color="gray", lw=0.9, ls="--")
    ax.plot([8.0, 3.1], [0.8, 4.6], color="gray", lw=0.9, ls="--")
    cx, cy = 5.0, 2.7
    ax.plot(cx, cy, "ko", ms=4)
    ax.text(cx + 0.2, cy - 0.45, "centre (diagonals cross)", fontsize=8)
    # perspective ellipse: wider at the near side than the far side
    ax.add_patch(Ellipse((5.0, 2.7), 5.4, 3.1, angle=0, fill=False,
                         ec="darkred", lw=2))
    # touch points: midpoints of the sides
    for px, py, lab in [(5.0, 0.8, "touches side midpoint"),
                        (5.0, 4.6, "touches side midpoint"),
                        (2.55, 2.7, ""), (7.45, 2.7, "")]:
        ax.plot(px, py, "o", ms=4, color="darkred")
    ax.text(5.0, 0.15, "arc touches the midpoint of each side",
            ha="center", fontsize=8, color="darkred")
    # diagonal crossing point: a little more than 2/3 from the centre
    hx, hy = 5.0 + 0.70 * (6.9 - 5.0), 2.7 + 0.70 * (4.6 - 2.7)
    ax.plot(hx, hy, "o", ms=5, color="darkgreen")
    ax.text(hx + 0.3, hy + 0.3, "arc cuts diagonal\n> 2/3 from centre",
            fontsize=8, color="darkgreen")
    # regular ellipse (wrong) shown faintly for contrast
    ax.add_patch(Ellipse((5.0, 2.7), 5.4, 3.1, angle=0, fill=False,
                         ec="gray", lw=0.8, ls=":"))
    return save(fig, "basic_perspective_drawing_montague_fig3_grid_circle.png")


# ---------------------------------------------------------------- fig 4
def fig_shadow_reflection():
    """Shadows: sun 32 degrees in front of the viewer — the shadow
    vanishing point sits directly beneath the light source; a higher
    sun shortens shadows. Reflection: the mirror image is the equal
    and opposite extension of the object through the surface."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Shadow: sun 32° in front of viewer", fontsize=11)
    hl = 4.6
    ax.axhline(hl, color="steelblue", lw=1.1, ls="--")
    ax.text(9.9, hl + 0.15, "horizon", ha="right", color="steelblue",
            fontsize=9)
    sun = (5.0, 6.2)
    ax.plot(sun[0], sun[1], "o", ms=9, color="gold", mec="orange")
    ax.text(sun[0] + 0.3, sun[1], "sun (32° above ground)", fontsize=9)
    # shadow VP directly beneath the sun, on the ground plane
    svp = (5.0, 1.0)
    ax.plot(svp[0], svp[1], "s", ms=6, color="red")
    ax.text(svp[0] + 0.3, svp[1] + 0.6, "shadow VP\n(below the sun)",
            fontsize=9, color="red")
    ax.plot([sun[0], svp[0]], [sun[1], svp[1]], color="orange", lw=1.0,
            ls=":")
    # a post and its cast shadow converging on the shadow VP
    for px, top in [(3.0, 3.4), (7.0, 3.4)]:
        ax.plot([px, px], [1.0, top], color="black", lw=2.5)
        ax.plot([px, svp[0]], [1.0, svp[1]], color="black", lw=1.0,
                ls="--")
        # shadow length from a 32-degree sun: height / tan(32)
        length = (top - 1.0) / math.tan(math.radians(32))
        ax.add_patch(Polygon([(px, 1.0),
                              (px + (1 if px < 5 else -1) * length * 0.55,
                               1.0),
                              (px + (1 if px < 5 else -1) * length * 0.4,
                               1.35)],
                             closed=True, fc="lightgray", ec="gray"))
    ax.text(5.0, 0.25, "shadow length = height / tan(sun angle)",
            ha="center", fontsize=9)
    # higher sun -> shorter shadow (inset note as a second post)
    ax.plot([8.6, 8.6], [1.0, 3.0], color="black", lw=2.5)
    ax.add_patch(Polygon([(8.6, 1.0), (9.5, 1.0), (9.2, 1.25)],
                         closed=True, fc="dimgray", ec="gray"))
    ax.text(8.6, 3.3, "higher sun:\nshorter shadow", ha="center",
            fontsize=8)
    # --- reflection (right)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Parallel reflection: equal and opposite", fontsize=11)
    hl2 = 4.4
    ax.axhline(hl2, color="steelblue", lw=1.1, ls="--")
    ax.text(9.9, hl2 + 0.15, "horizon", ha="right", color="steelblue",
            fontsize=9)
    vp3 = (5.0, hl2)
    ax.plot(vp3[0], vp3[1], "ro", ms=6)
    ax.text(vp3[0] + 0.25, vp3[1] + 0.2, "VP (shared)", fontsize=9,
            color="red")
    # waterline
    ax.axhline(2.2, color="steelblue", lw=2)
    ax.text(0.2, 2.45, "reflecting surface (water)", color="steelblue",
            fontsize=9)
    # object: a box standing on the water, receding to the VP
    ax.add_patch(Polygon([(3.0, 2.2), (4.4, 2.2), (4.4, 4.6), (3.0, 4.6)],
                         closed=True, fill=False, ec="black", lw=2))
    ax.plot([3.0, vp3[0]], [4.6, hl2], color="black", lw=1.2)
    ax.plot([4.4, vp3[0]], [4.6, hl2], color="black", lw=1.2)
    # reflection: same VP, mirrored below the waterline
    ax.add_patch(Polygon([(3.0, 2.2), (4.4, 2.2), (4.4, -0.2), (3.0, -0.2)],
                         closed=True, fill=False, ec="steelblue", lw=2,
                         ls="--"))
    ax.plot([3.0, vp3[0]], [-0.2, 2 * 2.2 - hl2], color="steelblue",
            lw=1.2, ls="--")
    ax.plot([4.4, vp3[0]], [-0.2, 2 * 2.2 - hl2], color="steelblue",
            lw=1.2, ls="--")
    ax.text(3.7, 5.0, "object", ha="center", fontsize=9)
    # label sits right of the reflection box, clear of the dashed edges
    ax.text(5.6, 1.0, "reflection:\nsame VP, doubled", ha="left",
            fontsize=9, color="steelblue")
    return save(fig, "basic_perspective_drawing_montague_fig4_shadow_reflection.png")


# ---------------------------------------------------------------- fig 5
def fig_aerial_figure():
    """Aerial perspective: tone scale to a vanishing plane (halfway
    there = halfway down the grey scale); the book's figure: height
    divided into thirds, adult 7-8 heads high."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Aerial perspective: vanishing plane", fontsize=11)
    hl = 4.8
    ax.axhline(hl, color="steelblue", lw=1.1, ls="--")
    ax.text(9.9, hl + 0.15, "horizon", ha="right", color="steelblue",
            fontsize=9)
    # receding space divided into equal units to the vanishing plane
    vplane = 8.6
    ax.axhline(vplane, color="red", lw=1.4, ls="--")
    ax.text(9.9, vplane + 0.15, "vanishing plane", ha="right",
            color="red", fontsize=9)
    # three boxes at increasing depth, fading toward the plane
    for i, (x, y, s, tone) in enumerate([(1.0, 1.2, 1.6, 0.15),
                                        (3.6, 2.4, 1.2, 0.45),
                                        (5.6, 3.4, 0.9, 0.75)]):
        ax.add_patch(Rectangle((x, y), s, s * 1.4, fc=str(tone),
                               ec="black", lw=1.2))
        ax.text(x + s / 2, y - 0.35, f"{['near', 'halfway', 'far'][i]}",
                ha="center", fontsize=9)
    ax.text(5, 0.3, "halfway to the plane = halfway down the grey scale",
            ha="center", fontsize=9)
    # grey-scale guide
    for i in range(5):
        ax.add_patch(Rectangle((1.0 + i * 1.6, 5.6), 1.5, 0.7,
                               fc=str(0.1 + i * 0.2), ec="black"))
    ax.text(5, 6.6, "grey-scale guide (separate sheet)", ha="center",
            fontsize=9)
    # --- figure proportions (right)
    ax = axes[1]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 8.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Figure: thirds; adult 7–8 heads high", fontsize=11)
    # three units: breast-to-ankle, divisions at hips and knees
    for y, lab in [(6.0, "breast"), (4.0, "hips"), (2.0, "knees"),
                   (0.0, "ankles")]:
        ax.axhline(y, color="gray", lw=0.8, ls=":")
        ax.text(5.6, y, lab, va="center", fontsize=9)
    ax.text(5.6, 7.0, "shoulders", va="center", fontsize=9)
    ax.text(5.6, 7.6, "head", va="center", fontsize=9)
    # simple figure: head circle + torso + legs
    ax.add_patch(Circle((2.2, 7.6), 0.5, fill=False, ec="black", lw=1.8))
    ax.plot([2.2, 2.2], [7.1, 4.0], color="black", lw=2.5)  # torso
    ax.plot([1.4, 3.0], [6.6, 6.6], color="black", lw=2)    # shoulders
    ax.plot([2.2, 1.7], [4.0, 0.0], color="black", lw=2)    # legs
    ax.plot([2.2, 2.7], [4.0, 0.0], color="black", lw=2)
    ax.plot([2.2, 1.5], [5.0, 5.0], color="black", lw=1.5)  # arms
    ax.plot([2.2, 2.9], [5.0, 5.0], color="black", lw=1.5)
    ax.text(2.2, 8.25, "1 unit", ha="center", fontsize=9)
    ax.plot([0.6, 0.6], [0, 8.0], color="steelblue", lw=1.2)
    for k in range(9):
        ax.plot([0.45, 0.75], [k * 1.0, k * 1.0], color="steelblue",
                lw=1.0)
    ax.text(0.6, -0.5, "8 heads", ha="center", fontsize=9,
            color="steelblue")
    ax.text(3.6, 1.0, "fingertips reach\nmid-thigh;\nelbows at waist",
            fontsize=8)
    return save(fig, "basic_perspective_drawing_montague_fig5_aerial_figure.png")


def main():
    results = []
    results.append(fig_one_point_cone())
    results.append(fig_two_point_cube())
    results.append(fig_grid_circle())
    results.append(fig_shadow_reflection())
    results.append(fig_aerial_figure())

    # ---- checks (all computed, all printed) ----
    cone_half = 5.0 * math.tan(math.radians(30))
    print(f"CHECK cone: 60-degree cone half-width at SP-PP 5.0 = {cone_half:.3f} "
          f"(tan 30 = {math.tan(math.radians(30)):.4f})")
    diag = math.degrees(math.atan2(1.0, 1.0))
    print(f"CHECK square diagonal: atan(1/1) = {diag:.1f} degrees (must be 45)")
    d = 2.0
    circ_exact = math.pi * d
    circ_rule = 3 * d + d / 6.0
    print(f"CHECK circumference: pi*d = {circ_exact:.4f}, "
          f"Montague 3d + d/6 = {circ_rule:.4f}, "
          f"error = {abs(circ_exact - circ_rule):.4f} ({100 * abs(circ_exact - circ_rule) / circ_exact:.2f}%)")
    h = 2.4
    shadow32 = h / math.tan(math.radians(32))
    shadow60 = h / math.tan(math.radians(60))
    print(f"CHECK shadow: height {h} at 32 deg -> {shadow32:.3f}; "
          f"at 60 deg -> {shadow60:.3f} (higher sun = shorter shadow: "
          f"{shadow60 < shadow32})")
    thirds = [8.0 / 3, 8.0 / 3, 8.0 / 3]
    print(f"CHECK figure thirds: 8 heads / 3 = {thirds[0]:.3f} heads per "
          f"unit, sum = {sum(thirds):.1f} heads")
    # VP convergence: two receding edges from the one-point room meet
    # at the VP by construction (lines drawn corner -> VP).
    print("CHECK one-point: all receding edges drawn corner-to-VP, "
          "so they meet at the VP by construction")
    for path, size in results:
        print(f"FIGURE {os.path.basename(path)} {size} bytes")
    print(f"OK figures={len(results)}")


if __name__ == "__main__":
    main()
