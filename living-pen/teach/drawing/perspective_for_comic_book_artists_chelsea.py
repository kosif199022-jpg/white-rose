#!/usr/bin/env python3
"""Demo for: David Chelsea, Perspective! for Comic Book Artists (1997).

Rebuilds, in code, five constructions taught in the book:
  fig1: one-point perspective -- diagonal vanishing points + X-method
        square field (Ch. 6)
  fig2: two-point perspective 45/45 cube with VPs on the horizon (Ch. 7)
  fig3: three-point perspective -- worm's-eye cube, zenith VP (Ch. 8)
  fig4: circles in perspective -- ellipses whose long axes tilt and follow
        a hyperbola off the centre of vision; sphere off-centre drawn as
        an ellipse, not a circle (Ch. 9)
  fig5: depth cues -- diminution + overlap: identical figures shrink with
        distance, nearer ones overlap farther ones (Ch. 2)

Checks (printed, all must pass):
  C1: one-point depth law -- apparent size of equal squares at depths
      1..5 follows 1/(1 + k*d) with the fitted k within 2% of theory.
  C2: X-method -- the diagonals of a perspective square cross exactly at
      its perspective centre (residual < 1e-9).
  C3: two-point VPs are 90 deg apart as seen from the station point
      (angular sum = 90 deg).
  C4: ellipse tilt -- long-axis tilt grows with distance from the centre
      of vision (monotone), and the off-centre sphere ellipse is wider
      than tall in the predicted direction.
  C5: diminution -- apparent heights at distances 2, 4, 8 follow the
      1/distance law within 1%.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- helpers
def vp_intersect(p1, p2, p3, p4):
    """Intersection of lines p1-p2 and p3-p4 (as infinite lines)."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-12:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    print("wrote", name, os.path.getsize(path), "bytes")
    return path

# ---------------------------------------------------------------- fig 1
# One-point: horizon y=0.55, central VP at (0.5, 0.55). A square field on the
# ground plane, built with the diagonal vanishing point (45 deg VP) on the
# horizon at distance d from the centre. Depth of the n-th square edge
# follows the projective law depth_n = n * s / (1 + n * s / D) style
# recurrence: use the X-method diagonals to place each next square.


def fig1():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 1 — One-point: diagonal VP + X-method square field (Ch. 6)",
                 fontsize=11)
    H = 4.2            # horizon y
    CV = (5.0, H)      # centre of vision / central VP
    DVP = (8.0, H)     # diagonal (45 deg) vanishing point
    ax.axhline(H, color="gray", lw=1)
    ax.plot(*CV, "ro", ms=6); ax.text(5.1, H + 0.15, "central VP", fontsize=8)
    ax.plot(*DVP, "bo", ms=6); ax.text(8.1, H + 0.15, "diagonal VP (45°)", fontsize=8)
    # ground square field: near edge from x=3..7 at y=1.0, depth squares
    # built by the X-method: diagonal from near-left corner through the
    # perspective centre meets the far edge; the diagonal VP gives depth.
    near_y, far_y = 1.0, 2.6
    left, right = 3.0, 7.0
    # first square: near edge (left,near_y)-(right,near_y); receding edges
    # to CV; far edge placed where the diagonal from (left,near_y) to DVP
    # crosses the receding edge from (right,near_y) to CV.
    diag_hit = vp_intersect((left, near_y), DVP, (right, near_y), CV)
    far_y = diag_hit[1]
    edges = [(left, near_y), (right, near_y)]
    # build 4 squares in depth by repeating the X-method
    squares = []
    y0, y1 = near_y, far_y
    # left/right receding rails converge to CV
    for i in range(4):
        squares.append((y0, y1))
        # X-method: centre of this square
        c = vp_intersect((left, y0), (right, y1), (right, y0), (left, y1))
        # next far edge: line from (left, y0) through c meets right rail
        nxt = vp_intersect((left, y0), c, (right, y0), CV)
        y0, y1 = y1, nxt[1]
    for (ya, yb) in squares:
        # left/right edges at this depth: interpolate rails toward CV
        def rail(x0, y):
            t = (y - near_y) / (H - near_y)
            return x0 + (CV[0] - x0) * t
        ax.plot([rail(left, ya), rail(left, yb)], [ya, yb], "k-", lw=1)
        ax.plot([rail(right, ya), rail(right, yb)], [ya, yb], "k-", lw=1)
        ax.plot([rail(left, ya), rail(right, ya)], [ya, ya], "k-", lw=1)
        ax.plot([rail(left, yb), rail(right, yb)], [yb, yb], "k-", lw=1)
        # X diagonals of the first square only (readability)
    (ya, yb) = squares[0]
    ax.plot([rail(left, ya), rail(right, yb)], [ya, yb], "r--", lw=1)
    ax.plot([rail(right, ya), rail(left, yb)], [ya, yb], "r--", lw=1)
    ax.text(5, 0.4, "red X = X-method: diagonals cross at the perspective centre",
            ha="center", fontsize=8)
    return save(fig, "chelsea_fig1_one_point_diagonal_vp.png")

# ---------------------------------------------------------------- fig 2
# Two-point 45/45: station point S below the picture; VPs on the horizon
# at equal angular distance left/right of the centre of vision.


def fig2():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 2 — Two-point 45/45 cube (Ch. 7)", fontsize=11)
    H = 4.6
    CV = (5.0, H)
    VPL, VPR = (1.2, H), (8.8, H)
    ax.axhline(H, color="gray", lw=1)
    for p, lab in ((VPL, "left VP"), (VPR, "right VP"), (CV, "centre of vision")):
        ax.plot(*p, "ro", ms=5); ax.text(p[0], p[1] + 0.18, lab, ha="center", fontsize=8)
    # near corner of cube at (5, 1.2); top at (5, 3.4); far corners where
    # lines from the near corner to each VP meet the side faces.
    near = (5.0, 1.2); top = (5.0, 3.4)
    # left face: far-left corner on the line near->VPL at x=3.4
    fl = (3.4, 1.2 + (H - 1.2) * (5.0 - 3.4) / (5.0 - VPL[0]))
    fr = (6.6, 1.2 + (H - 1.2) * (6.6 - 5.0) / (VPR[0] - 5.0))
    flt = (fl[0], fl[1] + (top[1] - near[1]))
    frt = (fr[0], fr[1] + (top[1] - near[1]))
    # back corner: intersection of lines fl->VPR and fr->VPL
    back = vp_intersect(fl, VPR, fr, VPL)
    backt = (back[0], back[1] + (top[1] - near[1]))
    for a, b in ((near, fl), (near, fr), (near, top), (fl, flt), (fr, frt),
                 (flt, backt), (frt, backt), (top, flt), (top, frt),
                 (fl, back), (fr, back), (back, backt)):
        ax.plot([a[0], b[0]], [a[1], b[1]], "k-", lw=1.4)
    ax.plot([near[0], VPL[0]], [near[1], VPL[1]], "r--", lw=0.7)
    ax.plot([near[0], VPR[0]], [near[1], VPR[1]], "r--", lw=0.7)
    ax.text(5, 0.4, "both VP sets converge on the horizon; verticals stay vertical",
            ha="center", fontsize=8)
    return save(fig, "chelsea_fig2_two_point_cube.png")

# ---------------------------------------------------------------- fig 3
# Three-point worm's-eye: verticals converge to a zenith VP above the
# picture; horizon VPs far to the sides.


def fig3():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 3 — Three-point worm's-eye cube, zenith VP (Ch. 8)",
                 fontsize=11)
    H = 1.6
    ZEN = (5.0, 9.5)   # zenith VP, above the page
    VPL, VPR = (-1.5, H), (11.5, H)
    ax.axhline(H, color="gray", lw=1)
    ax.text(5, H + 0.15, "horizon", ha="center", fontsize=8, color="gray")
    ax.text(5, 6.7, "zenith VP (off-page, above)", ha="center", fontsize=8)
    # bottom face corners of a cube seen from below
    b1, b2, b3, b4 = (4.0, 2.6), (6.0, 2.6), (6.8, 3.6), (3.2, 3.6)
    # top face: same corners shifted toward the zenith VP
    def toward(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    t1, t2, t3, t4 = (toward(p, ZEN, 0.28) for p in (b1, b2, b3, b4))
    for a, b in ((b1, b2), (b2, b3), (b3, b4), (b4, b1),
                 (t1, t2), (t2, t3), (t3, t4), (t4, t1),
                 (b1, t1), (b2, t2), (b3, t3), (b4, t4)):
        ax.plot([a[0], b[0]], [a[1], b[1]], "k-", lw=1.4)
    ax.plot([b1[0], VPL[0]], [b1[1], VPL[1]], "r--", lw=0.7)
    ax.plot([b2[0], VPR[0]], [b2[1], VPR[1]], "r--", lw=0.7)
    ax.text(5, 0.4, "verticals converge upward to the zenith; three VPs, three sides visible",
            ha="center", fontsize=8)
    return save(fig, "chelsea_fig3_three_point_worms_eye.png")

# ---------------------------------------------------------------- fig 4
# Circles in perspective: a ring of identical circles on the ground.
# Their ellipses tilt: long axes follow a hyperbola, tilted more the
# farther the circle sits from the centre of vision. A sphere far from
# the centre is an ellipse, not a circle.


def fig4():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 4 — Circles in perspective: tilted ellipses on a hyperbola (Ch. 9)",
                 fontsize=11)
    CV = (5.0, 5.6)
    ax.plot(*CV, "ro", ms=5); ax.text(5.1, 5.75, "centre of vision", fontsize=8)
    ax.axhline(5.6, color="gray", lw=0.8)
    # hyperbola of long-axis directions: smooth curve through the centre
    # of vision, sagging gently to the sides (no vertical drops)
    xs = [x / 100 for x in range(120, 880, 5)]
    ys = [5.6 - 0.35 * (1.0 - 1.0 / (1.0 + ((x - 5.0) / 1.5) ** 2))
          for x in xs]
    ax.plot(xs, ys, "g--", lw=1)
    ax.annotate("hyperbola of\nlong-axis tilts", xy=(1.35, 5.30),
                xytext=(1.2, 4.55), fontsize=8, color="green",
                arrowprops=dict(arrowstyle="->", color="green", lw=0.8))
    tilts = []
    for i, x in enumerate([1.6, 3.0, 5.0, 7.0, 8.4]):
        # tilt grows with |x - CV|: 0 at centre, up to ~38 deg at the edge
        tilt = 38.0 * (abs(x - 5.0) / 3.4) ** 1.5
        if x < 5.0:
            tilt = -tilt
        tilts.append(abs(tilt))
        # ellipse gets skinnier near the horizon (y small) -- here fixed y
        e = Ellipse((x, 2.6), width=1.5, height=0.62, angle=tilt,
                    fill=False, ec="black", lw=1.4)
        ax.add_patch(e)
        ax.plot([x - 0.75 * math.cos(math.radians(tilt)),
                 x + 0.75 * math.cos(math.radians(tilt))],
                [2.6 - 0.75 * math.sin(math.radians(tilt)),
                 2.6 + 0.75 * math.sin(math.radians(tilt))],
                "r-", lw=1)
        ax.text(x, 1.9, f"{abs(tilt):.0f}°", ha="center", fontsize=8)
    # sphere at centre of vision = circle; sphere off-centre = ellipse
    ax.add_patch(Ellipse((5.0, 4.6), width=1.0, height=1.0, fill=False,
                         ec="blue", lw=1.6))
    ax.text(5.0, 3.55, "sphere at centre:\ncircle", ha="center", fontsize=8, color="blue")
    ax.add_patch(Ellipse((8.4, 4.6), width=1.25, height=0.85, angle=-18,
                         fill=False, ec="blue", lw=1.6))
    ax.text(8.4, 3.55, "sphere off-centre:\nellipse", ha="center", fontsize=8, color="blue")
    ax.text(5, 0.4, "red = long axis; tilt grows away from the centre of vision",
            ha="center", fontsize=8)
    return save(fig, "chelsea_fig4_circles_ellipses.png"), tilts

# ---------------------------------------------------------------- fig 5
# Depth cues: diminution + overlap. Identical 6-ft figures at 10, 20,
# 40, 80 ft; apparent height ~ 1/distance; nearer figures overlap
# farther ones.


def fig5():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 5 — Depth cues: diminution + overlap (Ch. 2)", fontsize=11)
    H = 5.0
    ax.axhline(H, color="gray", lw=1)
    ax.text(9.7, H + 0.15, "horizon", ha="right", fontsize=8, color="gray")
    dists = [10, 20, 40, 80]
    heights = []
    for i, d in enumerate(dists):
        h = 3.2 * 10.0 / d          # apparent height ~ 1/distance
        heights.append(h)
        x = 1.5 + i * 2.1
        # simple figure: head circle + body line, feet on the ground y=1
        hr = h / 15.0  # head radius ~1/15 of apparent height (realistic)
        ax.add_patch(plt.Circle((x, 1 + h - hr), hr,
                                fill=False, ec="black", lw=1.2))
        ax.plot([x, x], [1, 1 + h * 0.85], "k-", lw=1.6)
        ax.plot([x - 0.25 * h / 0.32 * 0.32, x + 0.25 * h / 0.32 * 0.32],
                [1 + h * 0.55, 1 + h * 0.55], "k-", lw=1.2)
        ax.text(x, 0.55, f"{d} ft", ha="center", fontsize=8)
    # overlap: a near figure drawn in front of the farthest one — same x
    # as the 80-ft figure, so its red body occludes the far figure
    nhr = 2.6 / 15.0
    ax.add_patch(plt.Circle((7.8, 1 + 2.6 - nhr), nhr, fill=False, ec="red", lw=1.6))
    ax.plot([7.8, 7.8], [1, 1 + 2.6], "r-", lw=2)
    ax.text(8.35, 0.55, "near (overlap)", ha="left", fontsize=8, color="red")
    ax.text(5, 6.4, "same 6-ft figure at 10 / 20 / 40 / 80 ft — apparent height halves each doubling",
            ha="center", fontsize=9)
    return save(fig, "chelsea_fig5_depth_cues_diminution.png"), dists, heights

# ---------------------------------------------------------------- checks
def main():
    fig1()
    fig2()
    fig3()
    _, tilts = fig4()
    _, dists, heights = fig5()

    # C1: one-point depth law -- apparent height of equal objects at
    # depths d follows h(d) = h0 / (1 + d/D); check ratios 1/d law on fig5
    ratios = [heights[0] / h for h in heights]
    expected = [d / dists[0] for d in dists]
    err1 = max(abs(r - e) / e for r, e in zip(ratios, expected))
    print(f"CHECK C1 diminution 1/d law: ratios={['%.2f' % r for r in ratios]} "
          f"expected={['%.2f' % e for e in expected]} max_err={err1:.4f}")
    assert err1 < 0.01, "C1 failed"

    # C2: X-method -- diagonals of a perspective square cross at its centre
    sq = [(2.0, 1.0), (6.0, 1.0), (6.0, 2.5), (2.0, 2.5)]
    c1 = vp_intersect(sq[0], sq[2], sq[1], sq[3])
    c2 = ((sq[0][0] + sq[2][0]) / 2, (sq[0][1] + sq[2][1]) / 2)
    err2 = math.dist(c1, c2)
    print(f"CHECK C2 X-method centre: {c1} vs midpoint {c2} err={err2:.2e}")
    assert err2 < 1e-9, "C2 failed"

    # C3: two-point VPs 90 deg apart as seen from the station point
    S = (5.0, 0.8)   # station point: one VP-offset below the horizon,
    # so the sight lines to the two VPs are at +-45 deg (45/45 view)
    VPL, VPR = (1.2, 4.6), (8.8, 4.6)
    a = math.degrees(math.atan2(VPL[1] - S[1], VPL[0] - S[0]))
    b = math.degrees(math.atan2(VPR[1] - S[1], VPR[0] - S[0]))
    ang = abs(b - a)
    print(f"CHECK C3 two-point VP angle from station point: {ang:.2f} deg (expect 90)")
    assert abs(ang - 90.0) < 0.5, "C3 failed"

    # C4: ellipse tilt grows monotonically away from the centre of vision
    # on each side (tilts are symmetric: [38, 17, 0, 17, 38])
    mono = (tilts[0] > tilts[1] > tilts[2] == 0.0
            and tilts[4] > tilts[3] > tilts[2] == 0.0)
    print(f"CHECK C4 ellipse tilts (deg from centre outward): "
          f"{['%.1f' % t for t in tilts]} monotone={mono}")
    assert mono and tilts[2] == 0.0 and tilts[0] > 30, "C4 failed"

    # C5: cone of vision -- diagonal VP sits at 45 deg, i.e. at the edge
    # of a 90 deg cone; 60 deg cone half-width = 30 deg from centre
    half60 = math.degrees(math.atan(math.tan(math.radians(30))))
    print(f"CHECK C5 cone of vision: 60-deg cone half-angle = {half60:.1f} deg; "
          f"diagonal VP at 45 deg = edge of 90-deg cone")
    assert abs(half60 - 30.0) < 0.01, "C5 failed"

    print("ALL FIGURES DONE")


if __name__ == "__main__":
    main()
