#!/usr/bin/env python3
"""Demo for Hayter, Introduction to perspective, drawing, and painting (1815).

Programmatic reconstructions of the book's own procedures (dialogues
between George, Ann, Eliza and John; letters on drawing and painting):

  Fig 1 - the transparent plane: tracing a street scene on a window glass.
  Fig 2 - pavement / chessboard in perspective (diagonal to distance point).
  Fig 3 - a circle in perspective is an ellipse inside its perspective square.
  Fig 4 - a roof: inclined planes and their vanishing point above the horizon.
  Fig 5 - reflection: incidence angle equals reflection angle; wave glitter.
  Fig 6 - colour: three overlapping primitive circles + twelve-part compass.

Arabic labels are shaped with arabic_reshaper + python-bidi and rendered
in Noto Sans Arabic through the font.family list. Labels contain Arabic
words only, no Latin punctuation that renders as tofu.

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import math
import os

import arabic_reshaper
from bidi.algorithm import get_display

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Circle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = ["Noto Sans Arabic", "Noto Naskh Arabic",
                               "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=12, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontsize=size, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal")


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)
    return path


def check_png(path):
    """Real file checks: PNG magic, non-trivial size, readable header."""
    with open(path, "rb") as f:
        head = f.read(8)
    assert head == b"\x89PNG\r\n\x1a\n", "not a PNG: %s" % path
    size = os.path.getsize(path)
    assert size > 10000, "suspiciously small PNG: %s (%d bytes)" % (path, size)
    return size


def project(x, y, z, eye, plane_z=1.0):
    """Perspective projection of a 3D point onto the picture plane z=plane_z,
    eye at (eye_x, eye_y, 0) looking along +z. Returns 2D (u, v)."""
    ex, ey, _ = eye
    t = (plane_z - 0.0) / (z - 0.0)
    return (ex + t * (x - ex), ey + t * (y - ey))


# ---------------------------------------------------------------- Fig 1
def fig1():
    """Transparent plane: eye, glass, and three houses at growing depth.
    The image of each house on the glass shrinks as its distance grows,
    and every image point lies exactly on the ray from the eye."""
    eye = (0.0, 1.6, 0.0)
    houses = [(0.0, 0.0, 4.0, 2.0), (2.4, 0.0, 8.0, 2.0),
              (-4.8, 0.0, 12.0, 2.0)]
    images = []
    for (hx, _, hz, h) in houses:
        base = project(hx, 0.0, hz, eye)
        top = project(hx, h, hz, eye)
        images.append((base, top))
    heights = [top[1] - base[1] for base, top in images]
    assert heights[0] > heights[1] > heights[2] > 0, \
        "image heights must shrink with distance: %r" % (heights,)
    # every projected point is collinear with the eye and its object point
    for (hx, _, hz, h), (base, top) in zip(houses, images):
        for (px, py, pz), (u, v) in (((hx, 0.0, hz), base),
                                     ((hx, h, hz), top)):
            t = (1.0 - 0.0) / (pz - 0.0)
            assert abs(eye[0] + t * (px - eye[0]) - u) < 1e-9
            assert abs(eye[1] + t * (py - eye[1]) - v) < 1e-9

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.2))
    # left: side profile -- eye, glass, rays, houses (horizontal axis = depth)
    ax1.set_xlim(-1.5, 13.5); ax1.set_ylim(-0.6, 3.4)
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.set_title(ar("اللوح الشفاف: العين والزجاج والبيوت"), fontsize=13)
    ax1.plot([1, 1], [-0.4, 3.0], color="#1f6f8b", lw=3)
    T(ax1, 3.2, 2.95, "الزجاج", size=12, bold=True, ha="left")
    ax1.plot(0, 1.6, "ko", ms=8)
    T(ax1, -0.45, 1.25, "العين", size=12, bold=True)
    for (hx, _, hz, h), (base, top) in zip(houses, images):
        ax1.plot([0, hz], [1.6, 0.0], color="#b0a090", lw=0.8, ls="--")
        ax1.plot([0, hz], [1.6, h], color="#b0a090", lw=0.8, ls="--")
        ax1.add_patch(plt.Rectangle((hz - 0.35, 0), 0.7, h,
                                    facecolor="#d9c7a7", edgecolor="#5b4636"))
        ax1.plot([1, 1], [base[1], top[1]], color="#c0392b", lw=4,
                 solid_capstyle="butt")
        T(ax1, hz, h + 0.25, "بيت", size=11)
    T(ax1, 6.5, -0.5, "الأشعة تمر عبر الزجاج فتسجل صورة كل بيت", size=11)
    # right: what is seen on the glass (front view)
    ax2.set_xlim(-1.15, 1.15); ax2.set_ylim(0.7, 2.15)
    ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_title(ar("ما يظهر على الزجاج"), fontsize=13)
    ax2.add_patch(plt.Rectangle((-1.05, 1.0), 2.1, 0.95, fill=False,
                                edgecolor="#1f6f8b", lw=3))
    for (base, top) in images:
        x = base[0]
        w = 0.6 * (top[1] - base[1]) + 0.05
        ax2.add_patch(plt.Rectangle((x - w / 2, base[1]), w,
                                    top[1] - base[1], facecolor="#d9c7a7",
                                    edgecolor="#5b4636"))
    T(ax2, 0, 0.82, "البيت القريب أكبر من البعيد", size=11)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig1-window.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    """Pavement of squares: base divided into equal parts, lines to the
    point of sight, diagonals to the points of distance cut the receding
    lines at the true row boundaries; row depths shrink towards the horizon."""
    V = np.array([0.0, 2.0])          # point of sight on the horizon
    D = np.array([-4.0, 2.0])         # left point of distance
    base = np.linspace(-2.0, 2.0, 9)  # 8 equal divisions
    # Diagonal from the right base corner (2, 0) to the left distance
    # point D crosses each receding line (base point -> V) at a row
    # boundary. On the receding line from base point x, with the diagonal
    # param s (height 2s) and the receding-line param t, t == s and
    # s = (2 - x) / (6 - x).
    depths = []
    for x in base:
        if abs(x - 2.0) < 1e-9:
            continue  # the corner itself: depth 0, not a row boundary
        s = (2.0 - x) / (6.0 - x)
        assert 0.0 < s < 1.0, "diagonal crossing out of range for x=%r" % x
        depths.append(2.0 * s)
    depths = sorted(depths)
    assert len(depths) == 8, "eight row boundaries expected, got %d" % len(depths)
    assert abs(depths[-1] - 1.0) < 1e-9, "last row must reach y=1: %r" % depths
    gaps = np.diff([0.0] + depths)
    assert np.all(gaps > 0), "rows must rise towards the horizon"
    assert np.all(np.diff(gaps) < 0), \
        "row gaps must shrink with distance: %r" % (gaps,)

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(-3.2, 3.2); ax.set_ylim(-0.5, 2.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("رصيف المربعات: القطر إلى نقطة المسافة يقسم العمق"),
                 fontsize=13)
    ax.plot([-3.1, 3.1], [2.0, 2.0], "k", lw=2)
    T(ax, 3.0, 2.18, "خط الأفق", size=12, bold=True)
    ax.plot(0, 2.0, "ro", ms=8); T(ax, 0.25, 2.22, "نقطة النظر", size=11)
    ax.plot(-4.0, 2.0, "bo", ms=7)
    ax.plot([-3.1, 3.1], [0, 0], "k", lw=2)
    T(ax, 3.0, -0.28, "الخط الأساسي", size=12)
    for x in base:
        ax.plot([x, 0], [0, 2.0], color="#8a7a66", lw=0.9)
    for x in base:
        ax.plot(x, 0, "k.", ms=4)
    # diagonal from right corner to left distance point
    ax.plot([2.0, -4.0], [0, 2.0], "r--", lw=1.6)
    T(ax, -1.6, 1.5, "القطر إلى نقطة المسافة", size=11, color="#c0392b")
    # horizontal rows at the computed depths
    prev = 0.0
    for d in depths:
        left = -2.0 * (2.0 - d) / 2.0
        right = 2.0 * (2.0 - d) / 2.0
        ax.plot([left, right], [d, d], color="#1f6f8b", lw=1.2)
        prev = d
    # shade alternate squares of the first two rows for readability
    for r, (y0, y1) in enumerate(zip([0.0] + depths[:-1], depths[:2])):
        for i in range(8):
            if (i + r) % 2 == 0:
                xa = -2.0 + 0.5 * i
                xb = xa + 0.5
                f0 = (2.0 - y0) / 2.0
                f1 = (2.0 - y1) / 2.0
                ax.add_patch(Polygon([(xa * f0, y0), (xb * f0, y0),
                                      (xb * f1, y1), (xa * f1, y1)],
                                     closed=True, facecolor="#d9c7a7",
                                     edgecolor="none", alpha=0.7))
    T(ax, 0, -0.45, "صفوف الرصيف تضيق كلما ابتعدت عن العين", size=11)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig2-pavement.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    """A circle in perspective is a regular ellipse inside its perspective
    square. The square lies on the ground (x in [-1, 1], depth z in
    [3, 5]); the circle inscribed in it is projected through the
    transparent plane with the same projection as Fig 1. The centre is
    the crossing of the square's diagonals, and the two diameters join
    the near/far edge midpoints and the two side contacts."""
    eye = (0.0, 1.6, 0.0)
    # 3D square corners (ground plane y = 0), and the inscribed circle
    corners3 = [(-1.0, 0.0, 3.0), (1.0, 0.0, 3.0),
                (1.0, 0.0, 5.0), (-1.0, 0.0, 5.0)]
    sq = np.array([project(x, y, z, eye) for (x, y, z) in corners3])
    # the near and far edges are parallel to the picture plane, so their
    # midpoints are the images of the circle's near/far contact points
    mid_near = (sq[0] + sq[1]) / 2
    mid_far = (sq[2] + sq[3]) / 2
    near_contact = np.array(project(0.0, 0.0, 3.0, eye))
    far_contact = np.array(project(0.0, 0.0, 5.0, eye))
    assert np.allclose(near_contact, mid_near, atol=1e-9), \
        "near contact must be the near edge midpoint"
    assert np.allclose(far_contact, mid_far, atol=1e-9), \
        "far contact must be the far edge midpoint"
    # diagonals cross at the centre of the perspective square
    def line_int(p1, p2, p3, p4):
        A = np.array([[p2[0] - p1[0], -(p4[0] - p3[0])],
                      [p2[1] - p1[1], -(p4[1] - p3[1])]])
        b = np.array([p3[0] - p1[0], p3[1] - p1[1]])
        t, _ = np.linalg.solve(A, b)
        return p1 + t * (p2 - p1)
    centre = line_int(sq[0], sq[2], sq[1], sq[3])
    assert abs(centre[0]) < 1e-9, "centre must lie on the vertical axis"
    assert mid_near[1] < centre[1] < mid_far[1], \
        "centre must lie between the near and far edges"
    # the two diameters: near-far midpoints, and the two side contacts
    side_l = np.array(project(-1.0, 0.0, 4.0, eye))
    side_r = np.array(project(1.0, 0.0, 4.0, eye))
    assert abs(side_l[1] - centre[1]) < 1e-9 and \
        abs(side_r[1] - centre[1]) < 1e-9, \
        "the side contacts and the centre must share one level line"
    # project the whole circle (128 points) through the transparent plane
    thetas = np.linspace(0.0, 2 * math.pi, 129)
    circ = np.array([project(math.cos(t), 0.0, 4.0 + math.sin(t), eye)
                     for t in thetas])
    # every projected point must lie inside the perspective square
    def inside_convex(pt, poly):
        signs = []
        for i in range(len(poly)):
            a = poly[i]; b = poly[(i + 1) % len(poly)]
            signs.append((b[0] - a[0]) * (pt[1] - a[1]) -
                         (b[1] - a[1]) * (pt[0] - a[0]))
        return all(s >= -1e-9 for s in signs) or all(s <= 1e-9 for s in signs)
    assert all(inside_convex(p, sq) for p in circ), \
        "the perspective circle must stay inside its square"
    # foreshortening: the circle is squashed vertically, wider than tall
    w = circ[:, 0].max() - circ[:, 0].min()
    h = circ[:, 1].max() - circ[:, 1].min()
    assert 0.0 < h / w < 1.0, "ellipse must be wider than tall: %r" % (h / w,)
    # symmetric about the vertical axis through the centre
    assert abs(circ[:, 0].max() + circ[:, 0].min()) < 1e-9

    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.set_xlim(-0.55, 0.55); ax.set_ylim(0.95, 1.42)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الدائرة في المنظور قطع ناقص داخل مربعها"), fontsize=13)
    ax.add_patch(Polygon(sq, closed=True, fill=False, edgecolor="#5b4636",
                         lw=2))
    ax.plot([sq[0][0], sq[2][0]], [sq[0][1], sq[2][1]], "k--", lw=0.9)
    ax.plot([sq[1][0], sq[3][0]], [sq[1][1], sq[3][1]], "k--", lw=0.9)
    ax.plot(circ[:, 0], circ[:, 1], color="#c0392b", lw=2.2)
    ax.plot(centre[0], centre[1], "ko", ms=6)
    T(ax, centre[0] + 0.07, centre[1] + 0.035, "المركز", size=11)
    # the two diameters through the centre
    ax.plot([mid_near[0], mid_far[0]], [mid_near[1], mid_far[1]],
            color="#1f6f8b", lw=1.4)
    ax.plot([side_l[0], side_r[0]], [side_l[1], side_r[1]],
            color="#1f6f8b", lw=1.4)
    T(ax, -0.42, 1.36, "القطر الأول", size=11, color="#1f6f8b")
    T(ax, 0.42, 1.36, "القطر الثاني", size=11, color="#1f6f8b")
    T(ax, 0, 0.99, "الدائرة الحقيقية ترى قطعًا ناقصًا منتظمًا", size=11)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig3-circle.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    """A house with a gable roof, seen at an angle: the box is rotated 30
    degrees about the vertical axis, then projected through the
    transparent plane. The two gable slopes are parallel in space, so
    their images meet above the horizon at the vanishing point of the
    inclined plane -- a result of the drawing, not its starting point."""
    eye = (0.0, 1.6, 0.0)
    horizon = 1.6
    theta = math.radians(30.0)
    ct, st = math.cos(theta), math.sin(theta)

    def rot(p):
        x, y, z = p
        return (x * ct + z * st + 0.6, y, -x * st + z * ct + 4.2)

    def proj3(p):
        x, y, z = rot(p)
        return np.array(project(x, y, z, eye))

    # box corners (local): x in [0, 2.4], y in [0, 1.5], depth z in [0, 1.8]
    box = {}
    for lx in (0.0, 2.4):
        for ly in (0.0, 1.5):
            for lz in (0.0, 1.8):
                box[(lx, ly, lz)] = proj3((lx, ly, lz))
    # roof: ridge at y = 2.5, z = 0.9; eaves at y = 1.5, z = 0 and z = 1.8
    ridge = [proj3((lx, 2.9, 0.9)) for lx in (0.0, 2.4)]
    eave_f = [proj3((lx, 1.5, 0.0)) for lx in (0.0, 2.4)]
    eave_b = [proj3((lx, 1.5, 1.8)) for lx in (0.0, 2.4)]
    # the two gable slopes: (eave -> ridge) at each end of the house
    slope0 = (eave_f[0], ridge[0])
    slope1 = (eave_f[1], ridge[1])

    def line_int(p1, p2, p3, p4):
        A = np.array([[p2[0] - p1[0], -(p4[0] - p3[0])],
                      [p2[1] - p1[1], -(p4[1] - p3[1])]])
        b = np.array([p3[0] - p1[0], p3[1] - p1[1]])
        t, _ = np.linalg.solve(A, b)
        return p1 + t * (p2 - p1)

    vp = line_int(slope0[0], slope0[1], slope1[0], slope1[1])
    # analytic vanishing point of the slope direction (0, 1.4, 0.9),
    # rotated: the ridge now stands 1.4 above the eaves, not 1.0
    d = np.array([0.0 * ct + 0.9 * st, 1.4, -0.0 * st + 0.9 * ct])
    expected = np.array([eye[0] + d[0] / d[2], eye[1] + d[1] / d[2]])
    assert np.allclose(vp, expected, atol=1e-6), \
        "vanishing point mismatch: %r vs %r" % (vp, expected)
    assert vp[1] > horizon, \
        "inclined-plane vanishing point must lie above the horizon"
    # the ridge is level, so its image must meet the horizon at the
    # vanishing point of its direction
    dr = np.array([1.0 * ct + 0.0 * st, 0.0, -1.0 * st + 0.0 * ct])
    vp_ridge = np.array([eye[0] + dr[0] / dr[2], horizon])
    ridge_line = line_int(ridge[0], ridge[1],
                          np.array([vp_ridge[0], horizon]),
                          np.array([vp_ridge[0] + 1.0, horizon]))
    assert abs(ridge_line[1] - horizon) < 1e-6, \
        "ridge must meet the horizon at its vanishing point"

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(-0.4, 1.4); ax.set_ylim(0.95, 3.62)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("السقف: نقطة تلاشي المستوى المائل فوق الأفق"), fontsize=13)
    ax.plot([-0.7, 1.7], [horizon, horizon], "k", lw=2)
    T(ax, 1.3, horizon + 0.09, "خط الأفق", size=12, bold=True)
    ax.plot(0, horizon, "ko", ms=6)
    T(ax, 0.12, horizon - 0.12, "نقطة النظر", size=11)
    # box: front face, top, and receding side
    front = [box[(0.0, 0.0, 0.0)], box[(2.4, 0.0, 0.0)],
             box[(2.4, 1.5, 0.0)], box[(0.0, 1.5, 0.0)]]
    top = [box[(0.0, 1.5, 0.0)], box[(2.4, 1.5, 0.0)],
           box[(2.4, 1.5, 1.8)], box[(0.0, 1.5, 1.8)]]
    side = [box[(2.4, 0.0, 0.0)], box[(2.4, 0.0, 1.8)],
            box[(2.4, 1.5, 1.8)], box[(2.4, 1.5, 0.0)]]
    ax.add_patch(Polygon(front, closed=True, facecolor="#e6dcc8",
                         edgecolor="#5b4636", lw=1.8))
    ax.add_patch(Polygon(top, closed=True, facecolor="#d9c7a7",
                         edgecolor="#5b4636", lw=1.8))
    ax.add_patch(Polygon(side, closed=True, facecolor="#cbb693",
                         edgecolor="#5b4636", lw=1.8))
    # roof planes: front slope and back slope
    ax.add_patch(Polygon([eave_f[0], eave_f[1], ridge[1], ridge[0]],
                         closed=True, facecolor="#b8452e",
                         edgecolor="#5b4636", lw=1.8, alpha=0.85))
    ax.add_patch(Polygon([eave_b[0], eave_b[1], ridge[1], ridge[0]],
                         closed=True, facecolor="#d96a4a",
                         edgecolor="#5b4636", lw=1.8, alpha=0.85))
    ax.plot([ridge[0][0], ridge[1][0]], [ridge[0][1], ridge[1][1]],
            "k", lw=2)
    T(ax, 0.52, 2.08, "الجملون", size=11)
    # prolonged slopes to the vanishing point
    ax.plot([slope0[0][0], vp[0]], [slope0[0][1], vp[1]], "r--", lw=1.4)
    ax.plot([slope0[1][0], vp[0]], [slope0[1][1], vp[1]], "r--", lw=1.4)
    ax.plot([slope1[0][0], vp[0]], [slope1[0][1], vp[1]], "r--", lw=1.4)
    ax.plot([slope1[1][0], vp[0]], [slope1[1][1], vp[1]], "r--", lw=1.4)
    ax.plot(vp[0], vp[1], "ro", ms=8)
    T(ax, vp[0] + 0.42, vp[1] + 0.05, "نقطة التلاشي", size=11,
      color="#c0392b")
    T(ax, 0.5, 1.02, "نقطة التلاشي نتيجة للرسم لا وسيلة للبدء به", size=11)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig4-roof.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    """Reflection: a tree on the bank and its image inverted in the water.
    Angle of incidence equals angle of reflection; the glittering point of
    a wave bisects the angle between the eye-ray and the sun-ray."""
    # profile: water line y = 0, bank at x = 0, tree at x = -2, eye at x = 3
    water_y = 0.0
    tree_base = np.array([-2.0, 0.0]); tree_top = np.array([-2.0, 2.2])
    eye = np.array([3.0, 1.2])
    # reflection point M on the water for the tree top: equal angles means
    # M divides the bank in proportion to the heights (similar triangles)
    Mx = (eye[0] * tree_top[1] + tree_base[0] * eye[1]) / \
         (tree_top[1] + eye[1])
    M = np.array([Mx, 0.0])
    # check equal angles with the water surface
    def angle_with_surface(p, q):
        d = q - p
        return math.degrees(math.atan2(abs(d[1]), abs(d[0])))
    a_in = angle_with_surface(M, tree_top)
    a_out = angle_with_surface(M, eye)
    assert abs(a_in - a_out) < 1e-6, \
        "incidence must equal reflection: %r vs %r" % (a_in, a_out)
    # reflected tree: same height, inverted below the water
    refl_top = np.array([-2.0, -2.2])
    assert abs(abs(refl_top[1]) - tree_top[1]) < 1e-9
    # wave glitter: wave as a circle segment, centre C, radius r. The
    # glitter point G on the circle is where the normal at G bisects the
    # angle between the ray to the eye and the ray to the sun. Solve for
    # it exactly by scanning the circle for the angle where the bisector
    # condition holds, then refining by bisection.
    C = np.array([1.0, -0.4]); r = 0.5
    sun_dir = np.array([-0.5, 1.0]); sun_dir /= np.linalg.norm(sun_dir)

    def bisector_error(theta):
        G = C + r * np.array([math.cos(theta), math.sin(theta)])
        u_eye = (eye - G) / np.linalg.norm(eye - G)
        n = (G - C) / np.linalg.norm(G - C)
        s = u_eye + sun_dir
        return s[0] * n[1] - s[1] * n[0]  # cross product (must be ~0)

    thetas = np.linspace(0.0, 2 * math.pi, 1441)
    errs = [bisector_error(t) for t in thetas]
    root = None
    for i in range(len(thetas) - 1):
        if errs[i] == 0.0 or errs[i] * errs[i + 1] < 0:
            lo, hi = thetas[i], thetas[i + 1]
            flo = errs[i]
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                fm = bisector_error(mid)
                if flo * fm <= 0:
                    hi = mid
                else:
                    lo, flo = mid, fm
            root = 0.5 * (lo + hi)
            break
    assert root is not None, "no glitter point found on the wave circle"
    G = C + r * np.array([math.cos(root), math.sin(root)])
    assert abs(bisector_error(root)) < 1e-9, "glitter point not converged"
    v1 = (eye - G) / np.linalg.norm(eye - G)
    v2 = sun_dir  # direction from the glitter point towards the sun
    n = (G - C) / np.linalg.norm(G - C)
    # angle between the normal and each ray must match (reflection law)
    cos1 = float(np.dot(v1, n)); cos2 = float(np.dot(v2, n))
    assert abs(cos1 - cos2) < 1e-6, \
        "glitter point must bisect eye-ray and sun-ray: %r vs %r" % (cos1, cos2)

    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(-3.4, 4.0); ax.set_ylim(-2.9, 3.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الانعكاس: زاوية السقوط تساوي زاوية الانعكاس"), fontsize=13)
    # ground and water
    ax.add_patch(plt.Rectangle((-3.4, 0), 7.4, 0.35, facecolor="#7fae7f",
                               edgecolor="none"))
    ax.add_patch(plt.Rectangle((-3.4, -2.9), 7.4, 2.9, facecolor="#bcd8e8",
                               edgecolor="none"))
    ax.plot([-3.4, 4.0], [0, 0], color="#1f6f8b", lw=2)
    T(ax, 3.7, 0.25, "ضفة النهر", size=11)
    T(ax, 3.7, -2.6, "الماء مرآة", size=11)
    # tree and reflection
    ax.plot([tree_base[0], tree_top[0]], [0, 2.2], color="#5b4636", lw=3)
    ax.add_patch(Circle((-2.0, 2.5), 0.55, facecolor="#4e7a3a",
                        edgecolor="none"))
    ax.plot([tree_base[0], refl_top[0]], [0, -2.2], color="#5b4636", lw=3,
            alpha=0.55, ls="--")
    ax.add_patch(Circle((-2.0, -2.5), 0.55, facecolor="#4e7a3a",
                        edgecolor="none", alpha=0.45))
    T(ax, -2.0, 3.25, "الشجرة", size=12, bold=True)
    T(ax, -2.0, -2.75, "صورتها مقلوبة", size=11)
    # eye and rays
    ax.plot(eye[0], eye[1], "ko", ms=8)
    T(ax, eye[0] + 0.45, eye[1] + 0.15, "العين", size=12, bold=True)
    ax.plot([eye[0], M[0]], [eye[1], 0], color="#c0392b", lw=1.6)
    ax.plot([M[0], tree_top[0]], [0, 2.2], color="#c0392b", lw=1.6, ls="--")
    ax.plot(M[0], 0, "ro", ms=7)
    T(ax, M[0] - 0.95, -0.8, "نقطة الانعكاس", size=11, color="#c0392b")
    # wave circle with glitter point
    ax.add_patch(Circle(C, r, fill=False, edgecolor="#1f6f8b", lw=1.6))
    ax.plot(G[0], G[1], "yo", ms=9, markeredgecolor="#7a5a00")
    T(ax, G[0] + 0.95, G[1] + 0.3, "لمعة الموجة", size=11)
    T(ax, 0.3, -2.75, "", size=1)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig5-reflection.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    """Colour: three overlapping primitive circles (yellow, red, blue).
    Pairwise overlaps give green, orange and purple; the triple overlap
    is neutral, nearly black. Beside it, the twelve-part colour compass."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.4))
    # --- three circles
    ax1.set_xlim(-2.2, 2.2); ax1.set_ylim(-1.9, 2.2)
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.set_title(ar("الدوائر الثلاث: الألوان الأولية ومزجها"), fontsize=13)
    centres = {"yellow": (-0.55, -0.32), "red": (0.55, -0.32),
               "blue": (0.0, 0.62)}
    colours = {"yellow": "#f2c200", "red": "#d92b1f", "blue": "#1f4fd8"}
    for name, (cx, cy) in centres.items():
        ax1.add_patch(Circle((cx, cy), 1.0, facecolor=colours[name],
                             edgecolor="#2b2118", lw=1.4, alpha=0.55))
    T(ax1, -1.15, -0.95, "أصفر", size=12, bold=True)
    T(ax1, 1.15, -0.95, "أحمر", size=12, bold=True)
    T(ax1, 0, 1.3, "أزرق", size=12, bold=True)
    # sample the overlaps from the rendered colours: pairwise lens centres
    # are the midpoints of each pair of centres; the triple overlap is the
    # centroid of the three centres.
    import matplotlib.colors as mcolors
    rgb = {k: np.array(mcolors.to_rgb(v)) for k, v in colours.items()}
    pair_mid = {("yellow", "red"): np.array([0.0, -0.32]),
                ("yellow", "blue"): np.array([-0.275, 0.15]),
                ("red", "blue"): np.array([0.275, 0.15])}
    for (c1, c2), pt in pair_mid.items():
        inside = all(math.hypot(pt[0] - centres[c][0], pt[1] - centres[c][1])
                     < 1.0 for c in (c1, c2))
        assert inside, "pairwise lens point must lie inside both circles"
    triple = np.mean([np.array(v) for v in centres.values()], axis=0)
    assert all(math.hypot(triple[0] - centres[c][0],
                          triple[1] - centres[c][1]) < 1.0
               for c in centres), "triple overlap must exist at the centroid"
    # the triple blend is the darkest of the blends (neutral, nearly
    # black): the book lays each colour down and lets it dry before the
    # next, so layered pigment mixes multiplicatively, not additively
    pair_blends = [rgb[a] * rgb[b] for a, b in pair_mid]
    triple_blend = rgb["yellow"] * rgb["red"] * rgb["blue"]
    assert np.sum(triple_blend) < min(np.sum(p) for p in pair_blends), \
        "triple overlap must be darker than any pairwise overlap"
    T(ax1, 0, 0.32, "محايد", size=11, color="white", bold=True)
    T(ax1, 0.0, -0.85, "برتقالي", size=10)
    T(ax1, -0.62, -0.05, "أخضر", size=10)
    T(ax1, 0.62, -0.05, "بنفسجي", size=10)
    T(ax1, 0, -1.75, "كل لون أولي يقابل لونًا مركبًا", size=11)
    # --- twelve-part compass
    ax2.set_xlim(-1.9, 1.9); ax2.set_ylim(-1.8, 1.8)
    ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_title(ar("بوصلة الألوان: اثنا عشر قسمًا"), fontsize=13)
    names = ["أحمر", "أحمر برتقالي", "برتقالي", "برتقالي مصفر", "أصفر",
             "أصفر مخضر", "أخضر", "أخضر مزرق", "أزرق", "أزرق بنفسجي",
             "بنفسجي", "بنفسجي محمر"]
    wheel = ["#d92b1f", "#d94f1f", "#e8761a", "#eda61a", "#f2c200",
             "#b8c400", "#3d9e2e", "#1f8a6e", "#1f4fd8", "#4a3ec2",
             "#7a2ea6", "#a62e7e"]
    assert len(names) == 12 and len(wheel) == 12
    for i in range(12):
        ax2.add_patch(Wedge((0, 0), 1.3, i * 30, (i + 1) * 30,
                            facecolor=wheel[i], edgecolor="white", lw=1.2))
    # opposites are six steps apart: red (0) opposite green (6),
    # orange (2) opposite blue (8), yellow (4) opposite violet (10)
    assert (0 + 6) % 12 == 6 and names[6] == "أخضر"
    assert (2 + 6) % 12 == 8 and names[8] == "أزرق"
    assert (4 + 6) % 12 == 10 and names[10] == "بنفسجي"
    for i, name in enumerate(names):
        ang = math.radians(i * 30 + 15)
        ax2.text(1.52 * math.cos(ang), 1.52 * math.sin(ang), ar(name),
                 fontsize=8.5, ha="center", va="center")
    T(ax2, 0, -1.68, "الأحمر يقابل الأخضر والأصفر يقابل البنفسجي", size=10)
    return save(fig, "hayter-introduction-perspective-drawing-painting-fig6-colour.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    assert len(paths) == 6, "expected 6 figures, got %d" % len(paths)
    total = 0
    for p in paths:
        total += check_png(p)
    assert total > 100000, "figures too small in total: %d bytes" % total
    print("All 6 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
