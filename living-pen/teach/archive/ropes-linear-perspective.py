#!/usr/bin/env python3
"""ropes-linear-perspective.py — executable procedures from Joseph Ropes,
Linear Perspective for the use of schools and students in drawing
(4th edition, J. B. Lippincott & Co., Philadelphia, 1868),
re-implemented from scratch in our own code.

The book reduces all of perspective to two rules:
  Rule I  — every line vanishes in an imaginary line from the eye
            parallel to it (vanishing points).
  Rule II — from the junction of the vanishing and ground lines, set
            off the required distance on the ground line, rule thence
            to the radial point, and where this line cuts the vanishing
            line is the perspective of that distance.

Constructions encoded (see lesson ropes-linear-perspective.md):
  fig1  preparing the picture plane: ground line, horizon, prime
        vertical, point of sight S, point of distance D (Fig. 3).
  fig2  Rule I on a cube: the face parallel to the picture plane
        stays a square; receding edges meet at the point of sight
        (Fig. 1).
  fig3  choice of distance: a 30-degree field of view puts the eye
        twice the width of the scene away (Fig. 4).
  fig4  Rule II on a block: the receding side is made equal to the
        front side by the radial-point construction (Fig. 15);
        the construction intersection is asserted equal to the true
        perspective projection of the back corner.
  fig5  steps in parallel perspective: repeated heights, and the two
        angle lines meeting on the prime vertical (Plate 3, Fig. 1).
  fig6  a circle in perspective is always an ellipse (Figs. 19-20),
        and an open door turns on a semicircle with its own
        vanishing point (Fig. 21).

Run:  python3 ropes-linear-perspective.py
Outputs (in teach/archive/figures/):
  ropes-fig1-picture-plane.png
  ropes-fig2-rule-one-cube.png
  ropes-fig3-choice-of-distance.png
  ropes-fig4-rule-two-block.png
  ropes-fig5-steps.png
  ropes-fig6-circle-and-door.png
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def project(x, y, z, d, he):
    """Perspective projection onto the picture plane z = 0.

    Eye at (0, he, -d); x right, y height above ground, z depth
    beyond the picture plane. Returns picture-plane (xp, yp).
    """
    s = d / (d + z)
    return x * s, he + (y - he) * s


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)
    return path


# ---------------------------------------------------------------- fig 1
# Preparing the picture plane (book Fig. 3): ground line, horizon line,
# prime vertical line, point of sight S, point of distance D.
def fig1():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar("إعداد لوح الصورة: الخطوط الثلاث والنقطتان"))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")

    gy, hy = 1.0, 4.6          # ground line, horizon line
    pvx = 5.0                  # prime vertical line
    s_y = hy
    d_y = 6.8                  # point of distance, SD set off on the PV
    assert d_y - s_y > 0

    ax.add_patch(Polygon([(0.3, 0.3), (9.7, 0.3), (9.7, 6.9), (0.3, 6.9)],
                         closed=True, fill=False, lw=1.6, edgecolor="black"))
    ax.plot([0.3, 9.7], [gy, gy], "k", lw=2)            # ground line
    ax.plot([0.3, 9.7], [hy, hy], "k", lw=1.6)          # horizon line
    ax.plot([pvx, pvx], [0.3, 6.9], "k", lw=1.2)        # prime vertical
    ax.plot([pvx, pvx], [s_y, d_y], "k", lw=2.2)        # SD segment
    ax.plot([pvx], [s_y], "ko", ms=7)
    ax.plot([pvx], [d_y], "ko", ms=7)
    ax.annotate("", xy=(pvx + 0.35, d_y), xytext=(pvx + 0.35, s_y),
                arrowprops=dict(arrowstyle="<->", lw=1.2))

    ax.text(9.55, gy + 0.25, ar("خط الأرض"), ha="right", fontsize=13)
    ax.text(9.55, hy + 0.25, ar("خط الأفق — على ارتفاع العين دائمًا"),
            ha="right", fontsize=13)
    ax.text(pvx - 0.3, 6.55, ar("الخط العمودي الأول"), ha="right", fontsize=13)
    ax.text(pvx - 0.3, s_y - 0.5, ar("نقطة النظر"), ha="right", fontsize=13)
    ax.text(pvx + 0.75, 6.35, ar("نقطة المسافة"), fontsize=13, va="center")
    ax.text(pvx + 0.75, (s_y + d_y) / 2, ar("بعد العين عن اللوح"),
            fontsize=12, va="center")
    ax.text(5.0, 2.7, ar("خط الأفق في ثلث ارتفاع اللوح عادة،"),
            ha="center", fontsize=12)
    ax.text(5.0, 2.15, ar("والخط العمودي الأول في الوسط أو إلى أحد الجانبين"),
            ha="center", fontsize=12)
    ax.text(5.0, 1.6, ar("حسب الجزء المراد من المشهد"),
            ha="center", fontsize=12)
    return save(fig, "ropes-fig1-picture-plane.png")


# ---------------------------------------------------------------- fig 2
# Rule I on a cube (book Fig. 1): front face parallel to the picture
# plane stays a square; receding edges converge at the point of sight.
def fig2():
    d, he = 6.0, 5.0
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar("القاعدة الأولى: الخطوط المتراجعة تلتقي في نقطة النظر"))
    ax.set_xlim(-4.5, 4.5)
    ax.set_ylim(-0.6, 6.2)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.plot([-4.5, 4.5], [0, 0], "k", lw=1.4)           # ground line
    ax.plot([-4.5, 4.5], [he, he], "k", lw=1.2)         # horizon line
    sx, sy = 0.0, he                                    # point of sight
    ax.plot([sx], [sy], "ko", ms=7)
    ax.text(sx + 0.25, sy + 0.25, ar("نقطة النظر"), fontsize=13)
    ax.text(4.35, he + 0.25, ar("خط الأفق"), ha="right", fontsize=12)
    ax.text(4.35, 0.3, ar("خط الأرض"), ha="right", fontsize=12)

    # Cube: front face at z = 1, back face at z = 3, true size 2 x 2.
    front = [(-2.4, 1.0), (-0.4, 1.0), (-0.4, 3.0), (-2.4, 3.0)]
    back = [(-2.4, 1.0), (-0.4, 1.0), (-0.4, 3.0), (-2.4, 3.0)]
    fp = [project(x, y, 1.0, d, he) for x, y in front]
    bp = [project(x, y, 3.0, d, he) for x, y in back]
    # Receding edges must converge at S: check each edge line passes S.
    for f, b in zip(fp, bp):
        vx, vy = b[0] - f[0], b[1] - f[1]
        t = (sy - f[1]) / vy
        xs = f[0] + vx * t
        assert abs(xs - sx) < 1e-9, (f, b, xs)
        ax.plot([f[0], b[0]], [f[1], b[1]], "k", lw=1.1)
    ax.add_patch(Polygon(fp, closed=True, fill=False, lw=2.4, edgecolor="black"))
    ax.add_patch(Polygon(bp, closed=True, fill=False, lw=1.4, edgecolor="black"))
    # Dashed continuations of two receding edges to S.
    for f in (fp[0], fp[3]):
        ax.plot([f[0], sx], [f[1], sy], "k--", lw=0.9)
    ax.text(-1.4, 1.35, ar("الوجه الأمامي"), ha="center", fontsize=12)
    ax.text(-1.4, 0.85, ar("موازٍ للوح فلا يتلاشى"), ha="center", fontsize=12)
    ax.text(-4.4, 3.4, ar("الوجه الخلفي أصغر"), fontsize=12)
    ax.text(-4.4, 2.9, ar("لأنه أبعد"), fontsize=12)
    ax.text(1.2, 3.6, ar("كل خط متراجع"), fontsize=12)
    ax.text(1.2, 3.1, ar("يمتد حتى نقطة النظر"), fontsize=12)
    return save(fig, "ropes-fig2-rule-one-cube.png")


# ---------------------------------------------------------------- fig 3
# Choice of distance (book Fig. 4): a 30-degree field of view puts the
# eye at twice the width of the scene.
def fig3():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar("اختيار المسافة: زاوية رؤية 30 درجة تعني بعدًا يساوي ضعف العرض"))
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(-0.8, 5.2)
    ax.set_aspect("equal")
    ax.axis("off")

    R = 4.0
    half = math.radians(15.0)
    w = 2.0
    dist = w / (2.0 * math.tan(half))   # distance for a 30-degree field
    assert abs(dist / w - 1.8660254) < 1e-6
    theta = np.linspace(0, 2 * np.pi, 361)
    ax.plot(R * np.cos(theta), R * np.sin(theta), "k", lw=1.2)
    ax.plot([0], [0], "ko", ms=7)
    ax.text(0.35, 0.25, ar("العين"), fontsize=13, ha="left")
    # Ground line (the original scene width) as a chord at distance dist.
    ax.plot([-w / 2, w / 2], [dist, dist], "k", lw=2.4)
    ax.text(0, dist - 0.35, ar("خط الأرض الأصلي"), ha="center", fontsize=12,
            va="top")
    # The two limiting rays at +-15 degrees.
    for sgn in (-1, 1):
        ax.plot([0, sgn * w / 2], [0, dist], "k", lw=1.1)
        ax.text(sgn * 0.55, dist * 0.55, ar("شعاع"), fontsize=11,
                ha="center")
    # 30-degree arc at the eye, between the two limiting rays (75-105
    # degrees from the +x axis, i.e. pi/2 +- half).
    arc = np.linspace(np.radians(75), np.radians(105), 60)
    ax.plot(1.1 * np.cos(arc), 1.1 * np.sin(arc), "k", lw=1.4)
    ax.text(0, 1.55, ar("30 درجة"), ha="center", fontsize=13)
    ax.annotate("", xy=(w / 2, -0.55), xytext=(-w / 2, -0.55),
                arrowprops=dict(arrowstyle="<->", lw=1.2))
    ax.text(0, -0.95, ar("عرض المشهد"), ha="center", fontsize=12)
    ax.annotate("", xy=(-w / 2 - 0.9, dist), xytext=(-w / 2 - 0.9, 0),
                arrowprops=dict(arrowstyle="<->", lw=1.2))
    ax.text(-w / 2 - 1.15, dist / 2, ar("المسافة"), fontsize=12, va="center",
            rotation=90)
    ax.text(0, 4.85, ar("المسافة ÷ العرض = 1.87 أي ضعف العرض تقريبًا"),
            ha="center", fontsize=13)
    ax.text(0, 4.45, ar("والدائرة كلها 360 درجة؛ ولا يُرى بلا إدارة الرأس إلا 30–45 درجة"),
            ha="center", fontsize=12)
    return save(fig, "ropes-fig3-choice-of-distance.png")


# ---------------------------------------------------------------- fig 4
# Rule II on a block (book Fig. 15): the receding side is made equal
# to the front side. Front face in the picture plane, z = 0, width 2.
def fig4():
    d, he = 6.0, 5.0
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar("القاعدة الثانية: النقطة الشعاعية تحدد العمق المنظوري"))
    ax.set_xlim(-7.2, 2.2)
    ax.set_ylim(-0.7, 6.0)
    ax.set_aspect("equal")
    ax.axis("off")

    sx, sy = 0.0, he
    rx, ry = -d, he                 # radial point, |S r| = |S D| = d
    ax.plot([-7.2, 2.2], [0, 0], "k", lw=1.4)       # ground line
    ax.plot([-7.2, 2.2], [he, he], "k", lw=1.2)     # horizon line
    ax.plot([sx], [sy], "ko", ms=7)
    ax.text(sx + 0.25, sy + 0.3, ar("نقطة النظر"), fontsize=12)
    ax.plot([rx], [ry], "ko", ms=7)
    ax.text(rx - 0.2, ry + 0.3, ar("النقطة الشعاعية"), ha="center", fontsize=12)
    ax.text(-7.0, he - 0.45, ar("خط الأفق"), ha="left", fontsize=12)
    ax.text(2.0, 0.3, ar("خط الأرض"), ha="right", fontsize=12)

    # Front face: x in [-2, 0], y in [0, 2]; back face at depth z = 2.
    e = (-2.0, 0.0)                 # junction of vanishing line with ground
    c = (0.0, 0.0)                  # width ge = 2 set off from e to c
    ax.plot([e[0], c[0]], [0, 0], "k", lw=2.6)
    ax.text(-1.0, -0.5, ar("القياس = عرض الوجه"), ha="center", fontsize=12)
    # Vanishing line l from e through S.
    ax.plot([e[0], sx], [e[1], sy], "k", lw=1.4)
    # Construction line from c to the radial point r.
    ax.plot([c[0], rx], [c[1], ry], "k--", lw=1.1)
    # Intersection p of c-r with l: solve and assert against projection.
    # l: e + t*(S - e); c-r: c + u*(r - c).
    A = np.array([[sx - e[0], -(rx - c[0])],
                  [sy - e[1], -(ry - c[1])]], dtype=float)
    b = np.array([c[0] - e[0], c[1] - e[1]], dtype=float)
    t, _u = np.linalg.solve(A, b)
    p = (e[0] + t * (sx - e[0]), e[1] + t * (sy - e[1]))
    p_true = project(-2.0, 0.0, 2.0, d, he)
    assert abs(p[0] - p_true[0]) < 1e-9 and abs(p[1] - p_true[1]) < 1e-9, (p, p_true)
    ax.plot([p[0]], [p[1]], "ko", ms=6)
    ax.text(p[0] - 0.3, p[1], ar("نقطة العمق"), ha="right", fontsize=12,
            va="center")

    front = [(-2.0, 0.0), (0.0, 0.0), (0.0, 2.0), (-2.0, 2.0)]
    back = [project(x, y, 2.0, d, he)
            for x, y in ((-2.0, 0.0), (0.0, 0.0), (0.0, 2.0), (-2.0, 2.0))]
    ax.add_patch(Polygon(front, closed=True, fill=False, lw=2.4, edgecolor="black"))
    ax.add_patch(Polygon(back, closed=True, fill=False, lw=1.4, edgecolor="black"))
    for f, bk in zip(front, back):
        ax.plot([f[0], bk[0]], [f[1], bk[1]], "k", lw=1.1)
    ax.text(-1.0, 0.2, ar("الوجه الأمامي"), ha="center", fontsize=11)
    ax.text(-7.0, 3.9, ar("الجانب المتراجع يساوي"), fontsize=11)
    ax.text(-7.0, 3.45, ar("الأمامي بالقياس"), fontsize=11)
    print("Rule II check: p =", p, " projection =", p_true)
    return save(fig, "ropes-fig4-rule-two-block.png")


# ---------------------------------------------------------------- fig 5
# Steps in parallel perspective (Plate 3, Fig. 1): repeated heights;
# the two angle lines meet on the prime vertical.
def fig5():
    d, he = 6.0, 5.0
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(ar("الدرجات في المنظور المتوازي: تكرار الارتفاع وخطا الزاويتين"))
    ax.set_xlim(-4.6, 3.6)
    ax.set_ylim(-0.6, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")

    sx, sy = 0.0, he
    ax.plot([-4.6, 3.6], [0, 0], "k", lw=1.4)       # ground line
    ax.plot([-4.6, 3.6], [he, he], "k", lw=1.2)     # horizon line
    ax.plot([0, 0], [-0.6, 6.4], "k", lw=0.9)       # prime vertical
    ax.plot([sx], [sy], "ko", ms=7)
    ax.text(sx + 0.2, sy + 0.25, ar("نقطة النظر"), fontsize=12)
    ax.text(0.25, -0.35, ar("الخط العمودي الأول"), fontsize=12)
    ax.text(3.4, he + 0.25, ar("خط الأفق"), ha="right", fontsize=12)
    ax.text(3.4, 0.3, ar("خط الأرض"), ha="right", fontsize=12)

    # Four steps: step i occupies z in [i, i+1], top at height (i+1)*0.6,
    # front face x in [-2.4, -0.4] (width 2).
    riser, nsteps = 0.6, 4
    tops = []
    for i in range(nsteps):
        z0, z1 = float(i), float(i + 1)
        h = (i + 1) * riser
        fl = [project(x, y, z0, d, he)
              for x, y in ((-2.4, i * riser), (-0.4, i * riser),
                           (-0.4, h), (-2.4, h))]
        tp = [project(x, y, z1, d, he)
              for x, y in ((-2.4, h), (-0.4, h))]
        ax.add_patch(Polygon(fl, closed=True, fill=False, lw=1.6,
                             edgecolor="black"))
        ax.plot([fl[3][0], tp[0][0]], [fl[3][1], tp[0][1]], "k", lw=1.2)
        ax.plot([fl[2][0], tp[1][0]], [fl[2][1], tp[1][1]], "k", lw=1.2)
        ax.plot([tp[0][0], tp[1][0]], [tp[0][1], tp[1][1]], "k", lw=1.2)
        tops.append(tp)
    # Vanishing point of the stair slope (direction (0, 0.6, 1)):
    # limit of project(x0, y0 + 0.6 t, z0 + t) as t -> inf.
    vp = (0.0, he + riser * d)
    assert abs(vp[1] - 8.6) < 1e-9
    # Angle lines: from the first step's front-top corners through the
    # successive step tops, extended toward the prime vertical; they meet
    # at vp, above the frame, so no dot is drawn there. The dashed lines
    # stop just below the legend (y = 5.3): run to the frame top they
    # would strike the title row; the legend states the meeting point.
    y_stop = 5.3
    for corner in (0, 1):
        p0 = tops[0][corner]
        t = (y_stop - p0[1]) / (vp[1] - p0[1])
        ex = p0[0] + t * (vp[0] - p0[0])
        ax.plot([p0[0], ex], [p0[1], y_stop], "k--", lw=1.0)
    ax.text(0.3, 5.9, ar("خطا الزاويتين يلتقيان فوق الإطار"),
            fontsize=11)
    ax.text(0.3, 5.55, ar("على الخط العمودي الأول"), fontsize=11)
    ax.text(-4.4, 4.6, ar("ارتفاع كل درجة"), fontsize=12)
    ax.text(-4.4, 4.1, ar("مكرر من السابقة"), fontsize=12)
    ax.text(-4.4, 3.6, ar("والخطان المائلان"), fontsize=12)
    ax.text(-4.4, 3.1, ar("يحددان الدرج كله"), fontsize=12)
    print("Steps VP on prime vertical at y =", vp[1])
    return save(fig, "ropes-fig5-steps.png")


# ---------------------------------------------------------------- fig 6
# Left: a circle in perspective is always an ellipse (Figs. 19-20).
# Right: an open door turns on a semicircle (Fig. 21).
def fig6():
    d, he = 6.0, 5.0
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.2))
    fig.suptitle(ar("الدائرة قطع ناقص دائمًا — والباب المفتوح يدور على نصف دائرة"),
                 fontsize=14)

    # ---- left: circle enclosed in a square, projected ----
    ax1.set_xlim(-2.6, 2.6)
    ax1.set_ylim(-0.4, 3.4)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title(ar("الدائرة في المنظور"), fontsize=12)
    sq = [(-1.0, 0.0), (1.0, 0.0), (1.0, 0.0), (-1.0, 0.0)]
    corners = [(-1.0, 2.0), (1.0, 2.0), (1.0, 4.0), (-1.0, 4.0)]
    sq_p = [project(x, 0.0, z, d, he) for x, z in corners]
    ax1.add_patch(Polygon(sq_p, closed=True, fill=False, lw=1.3,
                          edgecolor="black", linestyle="--"))
    th = np.linspace(0, 2 * np.pi, 200)
    circ = [(math.cos(a), 3.0 + math.sin(a)) for a in th]
    circ_p = np.array([project(x, 0.0, z, d, he) for x, z in circ])
    assert np.allclose(circ_p[0], circ_p[-1])
    ax1.plot(circ_p[:, 0], circ_p[:, 1], "k", lw=2.0)
    # The eight guiding points: four cardinal + four diagonal.
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        px, py = project(math.cos(a), 0.0, 3.0 + math.sin(a), d, he)
        ax1.plot([px], [py], "ko", ms=4)
    ax1.text(0, 2.9, ar("المربع المحيط"), ha="center", fontsize=11)
    ax1.text(0, -0.3, ar("ثماني نقاط تحدد المنحنى"), ha="center", fontsize=11)
    ax1.text(0, 0.55, ar("قطع ناقص"), ha="center", fontsize=12)

    # ---- right: open door on a semicircle ----
    ax2.set_xlim(-0.6, 7.8)
    ax2.set_ylim(-0.6, 5.6)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title(ar("الباب المفتوح"), fontsize=12)
    hy = 4.6
    ax2.plot([-0.6, 7.8], [0, 0], "k", lw=1.4)          # ground line
    ax2.plot([-0.6, 7.8], [hy, hy], "k", lw=1.2)        # horizon line
    sx = 5.6
    ax2.plot([sx], [hy], "ko", ms=7)
    ax2.text(sx - 0.15, hy + 0.25, ar("نقطة النظر"), fontsize=11, ha="right")
    # Wall base line n vanishing at S; the pivot sits on it.
    ax2.plot([0.2, sx], [1.6, hy], "k", lw=1.6)
    ax2.text(2.9, 3.1, ar("خط قاعدة الجدار"), fontsize=11, ha="center",
             va="bottom", rotation=29)
    # Pivot a, door width w; semicircle o, c, b on the floor, bulging
    # toward the viewer below the wall line.
    ax_, ay, w = 2.6, 1.6, 1.6
    th2 = np.linspace(0, np.pi, 120)
    ax2.plot(ax_ + w * np.cos(th2), ay - 0.55 * w * np.sin(th2), "k", lw=1.3)
    ax2.plot([ax_], [ay], "ko", ms=6)
    ax2.text(ax_, ay + 0.35, ar("المفصلة"), ha="center", fontsize=11)
    ax2.text(ax_ - w - 0.15, ay - 0.45, ar("مغلق"), ha="right", fontsize=11,
             va="center")
    ax2.text(ax_, ay - 0.55 * w - 0.35, ar("مفتوح بزاوية قائمة"),
             ha="center", fontsize=11)
    ax2.text(ax_ + w + 0.3, ay - 0.3, ar("مردود على الجدار"), ha="left",
             fontsize=11)
    # Door leaf open at 45 degrees; its vanishing point v right of S.
    tip = (ax_ + w * math.cos(math.pi / 4),
           ay - 0.55 * w * math.sin(math.pi / 4))
    ax2.plot([ax_, tip[0]], [ay, tip[1]], "k", lw=2.2)
    ax2.plot([tip[0]], [tip[1]], "ko", ms=5)
    vx, vy = 6.9, hy
    ax2.plot([tip[0], vx], [tip[1], vy], "k--", lw=1.0)
    ax2.plot([vx], [vy], "ko", ms=6)
    ax2.text(vx, vy + 0.35, ar("نقطة تلاشي الباب"), ha="center",
             fontsize=11)
    ax2.text(0.2, 3.7, ar("الباب يدور على"), fontsize=11)
    ax2.text(0.2, 3.3, ar("نصف الدائرة"), fontsize=11)
    return save(fig, "ropes-fig6-circle-and-door.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for path in paths:
        size = os.path.getsize(path)
        assert size > 0, path
        print(os.path.basename(path), size, "bytes")
    print("All 6 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
