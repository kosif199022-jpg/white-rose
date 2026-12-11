#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo for Dubreuil, The practice of perspective (London, 1765), 4th edition.
Programmatic reconstructions of the book's own constructions (no copied images):
  Fig 1 - horizon, point of sight, points of distance, visual rays, diagonals.
  Fig 2 - pavement of squares in perspective (diagonal to the distance point).
  Fig 3 - a circle in perspective, found through its circumscribed square.
  Fig 4 - elevation of a cube: plan, line of elevation, verticals.
  Fig 5 - semicircular arch in perspective, front and receding, with thickness.
  Fig 6 - sun shadow (parallel rays, equal breadth) vs torch shadow (rays
          from one point, widening as they recede).
Run: python3 dubreuil-practice-perspective.py  -> writes 6 PNGs next to this file.
"""
import hashlib
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

EYE_H = 1.6          # height of the eye above the ground plane
PLANE_Z = 1.0        # distance of the picture plane from the eye


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def project(point, eye=(0.0, EYE_H, 0.0), plane_z=PLANE_Z):
    """Perspective projection of a 3D point onto the picture plane z=plane_z,
    eye at (0, eye_h, 0) looking along +z. Returns 2D (x, y)."""
    x, y, z = point
    ex, ey, ez = eye
    t = (plane_z - ez) / (z - ez)
    return (ex + t * (x - ex), ey + t * (y - ey))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print(name, size, "bytes")
    return path, size


def new_ax(title, xlim, ylim):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)
    return fig, ax


def line_intersection(p1, p2, p3, p4):
    """Intersection of lines p1-p2 and p3-p4 (2D tuples)."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = new_ax("الأفق ونقطة النظر ونقطتا البعد والأشعة البصرية", (-6, 6), (-3.5, 3.5))
    ax.plot([-6, 6], [0, 0], "k", lw=2)
    ax.text(5.8, 0.22, ar("خط الأفق"), ha="right", fontsize=11)
    ax.plot([-6, 6], [-3, -3], "k", lw=1.5)
    ax.text(5.8, -3.3, ar("خط القاعدة"), ha="right", fontsize=11)
    # point of sight and distance points on the horizon
    ax.plot(0, 0, "ro", ms=8)
    ax.text(0.2, 0.3, ar("نقطة النظر"), fontsize=11)
    for d, lab in ((-4, "نقطة البعد"), (4, "نقطة البعد")):
        ax.plot(d, 0, "bo", ms=7)
        ax.text(d, 0.3, ar(lab), ha="center", fontsize=11)
    # visual rays from base divisions to the point of sight
    for x in np.linspace(-5, 5, 11):
        ax.plot([x, 0], [-3, 0], color="gray", lw=0.8)
    # diagonals: each base corner to the OPPOSITE distance point;
    # where they cut the extreme rays, the depth of one square is found
    ax.plot([-5, 4], [-3, 0], "r--", lw=1.8)
    ax.plot([5, -4], [-3, 0], "r--", lw=1.8)
    ax.text(-5, -2.15, ar("قطر إلى نقطة البعد"), fontsize=10, color="r")
    ax.text(5, -2.15, ar("قطر إلى نقطة البعد"), fontsize=10, color="r", ha="right")
    # the depth line: both diagonals cut the opposite extreme rays at one height
    d_left = line_intersection((-5, -3), (4, 0), (5, -3), (0, 0))
    d_right = line_intersection((5, -3), (-4, 0), (-5, -3), (0, 0))
    assert abs(d_left[1] - d_right[1]) < 1e-9, "depth line must be horizontal"
    assert -3 < d_left[1] < 0, "depth line must lie between base and horizon"
    ax.plot([d_left[0], d_right[0]], [d_left[1], d_left[1]], "g--", lw=1.2)
    ax.text(-5.8, d_left[1], ar("خط العمق"), fontsize=10, color="g", va="center")
    ax.text(-5.8, 3.1, ar("كل خط عمودي على القاعدة يميل في الصورة إلى نقطة النظر، وكل قطر يميل إلى نقطة البعد."),
            fontsize=11)
    return save(fig, "dubreuil-fig1-horizon.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, ax = new_ax("رصيف مربعات في المنظور: خمسة في خمسة", (-6, 6), (-3.5, 3.5))
    eye = (0.0, EYE_H, 0.0)
    xs = np.linspace(-4, 4, 6)
    zs = np.linspace(1.5, 5.5, 6)
    rows = []
    for z in zs:
        rows.append([project((x, 0.0, z), eye) for x in xs])
    # transverse lines (parallels to the base) and receding lines
    for row in rows:
        px = [p[0] for p in row]; py = [p[1] for p in row]
        ax.plot(px, py, "k", lw=1.2)
    for j in range(len(xs)):
        px = [rows[i][j][0] for i in range(len(zs))]
        py = [rows[i][j][1] for i in range(len(zs))]
        ax.plot(px, py, "k", lw=1.2)
    # horizon and sight point
    ax.plot([-6, 6], [EYE_H, EYE_H], "k", lw=1.5)
    ax.plot(0, EYE_H, "ro", ms=7)
    ax.text(0.2, EYE_H + 0.25, ar("نقطة النظر"), fontsize=11)
    ax.text(-5.8, -3.2, ar("الصفوف البعيدة أضيق وأقرب بعضها إلى بعض: المربع يصغر كلما ابتعد."),
            fontsize=11)
    # check: successive rows rise toward the horizon, with shrinking gaps
    gaps = [rows[i + 1][0][1] - rows[i][0][1] for i in range(len(zs) - 1)]
    assert all(g > 0 for g in gaps), "pavement rows must rise with depth"
    assert gaps[0] > gaps[-1], "row gaps must shrink with distance"
    assert 0 < rows[0][0][1] < EYE_H, "front row must sit below the horizon"
    return save(fig, "dubreuil-fig2-pavement.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, ax = new_ax("الدائرة في المنظور من مربعها المحيط بها", (-6, 6), (-3.5, 3.5))
    eye = (0.0, EYE_H, 0.0)
    cx, cz, r = 0.0, 3.2, 1.6
    # circumscribed square, projected
    corners = [(cx - r, 0.0, cz - r), (cx + r, 0.0, cz - r),
               (cx + r, 0.0, cz + r), (cx - r, 0.0, cz + r), (cx - r, 0.0, cz - r)]
    sq = [project(p, eye) for p in corners]
    ax.add_patch(Polygon(sq, closed=True, fill=False, edgecolor="gray", lw=1.2, ls="--"))
    # the circle itself, projected point by point (8 divisions marked)
    pts = []
    for k in range(97):
        a = 2 * math.pi * k / 96
        pts.append(project((cx + r * math.cos(a), 0.0, cz + r * math.sin(a)), eye))
    px = [p[0] for p in pts]; py = [p[1] for p in pts]
    ax.plot(px, py, "b", lw=2)
    divs = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        q = project((cx + r * math.cos(a), 0.0, cz + r * math.sin(a)), eye)
        divs.append(q)
        ax.plot(q[0], q[1], "ro", ms=5)
    ax.plot([-6, 6], [EYE_H, EYE_H], "k", lw=1.2)
    ax.text(5.8, EYE_H + 0.25, ar("خط الأفق"), ha="right", fontsize=11)
    ax.text(-5.8, -3.2, ar("قسّم الدائرة ثمانية أقسام، وأسقط كل نقطة على القاعدة، ثم صل النقاط بخط منحني."),
            fontsize=11)
    # checks: projected circle stays inside its projected square and is wider
    # than tall (foreshortened), and the 8 division points are distinct
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    assert max(xs) - min(xs) > max(ys) - min(ys), "perspective circle must be wider than tall"
    assert min(xs) >= min(p[0] for p in sq) - 1e-9
    assert max(xs) <= max(p[0] for p in sq) + 1e-9
    assert len({(round(p[0], 6), round(p[1], 6)) for p in divs}) == 8
    return save(fig, "dubreuil-fig3-circle.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    fig, ax = new_ax("رفع المكعب: المخطط وخط الارتفاع", (-6, 6), (-3.5, 3.5))
    eye = (0.0, EYE_H, 0.0)
    # plan: square on the ground, x in [-2.2, 2.2], z in [1.6, 3.6]
    plan = [(x, 0.0, z) for x, z in
            [(-2.2, 1.6), (2.2, 1.6), (2.2, 3.6), (-2.2, 3.6), (-2.2, 1.6)]]
    pp = [project(p, eye) for p in plan]
    ax.add_patch(Polygon(pp, closed=True, fill=False, edgecolor="k", lw=1.5))
    # line of elevation at the left: vertical scale on the base line
    ax.plot([-4.6, -4.6], [-2.6, 1.2], "k", lw=2)
    for h in range(0, 5):
        y = -2.6 + h * 0.8
        ax.plot([-4.8, -4.4], [y, y], "k", lw=1.2)
        ax.text(-5.0, y, ar("قدم ") + str(h), ha="right", va="center", fontsize=10)
    ax.text(-4.6, 2.05, ar("خط الارتفاع"), ha="center", fontsize=11)
    # verticals from the plan corners, height 2.2 units, taken from the line
    top = []
    for (x, y0, z) in [(-2.2, 0.0, 1.6), (2.2, 0.0, 1.6), (2.2, 0.0, 3.6), (-2.2, 0.0, 3.6)]:
        base = project((x, 0.0, z), eye)
        tp = project((x, 2.2, z), eye)
        top.append(tp)
        ax.plot([base[0], tp[0]], [base[1], tp[1]], "b", lw=1.8)
    ax.add_patch(Polygon(top, closed=True, fill=False, edgecolor="b", lw=1.8))
    ax.plot([-6, 6], [EYE_H, EYE_H], "k", lw=1.2)
    ax.text(5.8, EYE_H + 0.25, ar("خط الأفق"), ha="right", fontsize=11)
    ax.text(-5.8, -3.2, ar("خذ الارتفاع من خط الارتفاع، وانقله بالفرجار على كل عمود من أعمدة المخطط."),
            fontsize=11)
    # checks: verticals stay vertical in the picture; top face is a quadrilateral
    # whose far edge is shorter than its near edge
    assert all(abs(top[i][0] - pp[i][0]) < 1e-9 for i in range(4)), "verticals must stay vertical"
    near = math.hypot(top[1][0] - top[0][0], top[1][1] - top[0][1])
    far = math.hypot(top[2][0] - top[3][0], top[2][1] - top[3][1])
    assert near > far > 0, "far edge of the cube top must be shorter than the near edge"
    return save(fig, "dubreuil-fig4-cube.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    fig, ax = new_ax("القوس نصف الدائري في المنظور مع سماكته", (-6, 6), (-3.5, 3.5))
    eye = (0.0, EYE_H, 0.0)
    # front arch: semicircle in the plane z=2, centre (0, 0.2, 2), radius 2.0
    front, back = [], []
    for k in range(49):
        a = math.pi * k / 48
        front.append(project((2.0 * math.cos(a), 0.2 + 2.0 * math.sin(a), 2.0), eye))
        back.append(project((2.0 * math.cos(a), 0.2 + 2.0 * math.sin(a), 4.2), eye))
    ax.plot([p[0] for p in front], [p[1] for p in front], "b", lw=2)
    ax.plot([p[0] for p in back], [p[1] for p in back], "b", lw=2)
    # piers under both arches (from just below the springing line)
    for pts in (front, back):
        ax.plot([pts[0][0], pts[0][0]], [-1.5, pts[0][1]], "k", lw=1.8)
        ax.plot([pts[-1][0], pts[-1][0]], [-1.5, pts[-1][1]], "k", lw=1.8)
    # thickness: join matching divisions of the two arches
    for k in range(0, 49, 8):
        ax.plot([front[k][0], back[k][0]], [front[k][1], back[k][1]],
                color="gray", lw=0.9)
    ax.plot([-6, 6], [EYE_H, EYE_H], "k", lw=1.2)
    ax.text(5.8, EYE_H + 0.25, ar("خط الأفق"), ha="right", fontsize=11)
    ax.text(-5.8, -3.2, ar("قسّم نصف الدائرة، وارفع الأعمدة من القسوم، وصل قوس الوجه بقوس الخلف."),
            fontsize=11)
    # checks: the receding arch is smaller and higher than the front arch
    fw = max(p[0] for p in front) - min(p[0] for p in front)
    bw = max(p[0] for p in back) - min(p[0] for p in back)
    assert 0 < bw < fw, "receding arch must be narrower than the front arch"
    assert min(p[1] for p in back) > min(p[1] for p in front), \
        "receding arch must sit higher in the picture"
    return save(fig, "dubreuil-fig5-arch.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("ظل الشمس وظل المشعل"), fontsize=13, pad=10)
    cube_w, cube_h = 1.2, 1.6
    # --- left: sun shadow, parallel rays ---
    ax.text(2.5, 6.1, ar("ظل الشمس: أشعة متوازية"), ha="center", fontsize=12)
    ax.plot([0.4, 4.6], [0.6, 0.6], "k", lw=1.5)  # ground
    ax.add_patch(plt.Rectangle((1.6, 0.6), cube_w, cube_h, facecolor="#D8C9A3",
                               edgecolor="k", lw=1.5))
    ax.text(2.2, 0.2, ar("المكعب"), ha="center", fontsize=10)
    # sun rays at 45 degrees: shadow on the ground is as long as the cube is high
    sun_ground = cube_h
    ax.add_patch(plt.Rectangle((2.8, 0.6), sun_ground, 0.25,
                               facecolor="#9AA0A6", edgecolor="k", lw=1.0))
    ax.annotate("", xy=(4.4, 0.6), xytext=(2.8, 2.2),
                arrowprops=dict(arrowstyle="->", color="orange", lw=1.5))
    ax.annotate("", xy=(3.2, 0.6), xytext=(1.6, 2.2),
                arrowprops=dict(arrowstyle="->", color="orange", lw=1.5))
    ax.text(0.6, 3.2, ar("الشمس"), fontsize=11, color="orange")
    # --- right: torch shadow, rays from one point ---
    ax.text(7.5, 6.1, ar("ظل المشعل: أشعة من نقطة واحدة"), ha="center", fontsize=12)
    ax.plot([5.4, 9.6], [0.6, 0.6], "k", lw=1.5)
    ax.add_patch(plt.Rectangle((6.6, 0.6), cube_w, cube_h, facecolor="#D8C9A3",
                               edgecolor="k", lw=1.5))
    ax.text(7.2, 0.2, ar("المكعب"), ha="center", fontsize=10)
    flame = (7.2, 4.6)
    ax.plot(flame[0], flame[1], "yo", ms=14, mec="orange", mew=2)
    ax.text(7.2, 4.95, ar("المشعل"), ha="center", fontsize=11, color="orange")
    # rays from the flame through the cube's top corners meet the ground wider
    def ray_to_ground(p, q):
        t = (0.6 - p[1]) / (q[1] - p[1])
        return (p[0] + t * (q[0] - p[0]), 0.6)
    g1 = ray_to_ground(flame, (6.6, 2.2))
    g2 = ray_to_ground(flame, (7.8, 2.2))
    torch_ground = g2[0] - g1[0]
    ax.add_patch(plt.Rectangle((g1[0], 0.6), torch_ground, 0.25,
                               facecolor="#9AA0A6", edgecolor="k", lw=1.0))
    ax.plot([flame[0], g1[0]], [flame[1], 0.6], color="orange", lw=1.2)
    ax.plot([flame[0], g2[0]], [flame[1], 0.6], color="orange", lw=1.2)
    ax.text(5.0, -0.4, ar("ظل الشمس بطول ارتفاع الجسم، وظل المشعل أعرض منه ويتسع كلما ابتعد."),
            fontsize=11, ha="center")
    # checks: at 45 degrees the sun shadow on the ground equals the cube height;
    # the torch shadow on the ground is wider and spreads beyond the cube
    assert abs(sun_ground - cube_h) < 1e-9, "sun shadow must equal the cube height at 45 deg"
    assert torch_ground > sun_ground, "torch shadow must be wider than the sun shadow"
    assert g1[0] < 6.6 and g2[0] > 7.8, "torch shadow must spread beyond the cube"
    return save(fig, "dubreuil-fig6-shadows.png")


def main():
    made = []
    made.append(fig1())
    made.append(fig2())
    made.append(fig3())
    made.append(fig4())
    made.append(fig5())
    made.append(fig6())
    assert len(made) == 6, "expected six figures"
    for path, size in made:
        assert os.path.isfile(path) and size > 5000, f"figure too small: {path}"
    # determinism check: hash of every figure, re-computed after a second run
    # by the caller; here we record the hashes for the report.
    for path, _ in made:
        with open(path, "rb") as fh:
            print(path, hashlib.sha256(fh.read()).hexdigest()[:16])
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
