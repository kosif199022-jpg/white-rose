#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Malton 1800 - perspective treatise, executable demo
for the Living Pen lesson (archive track, W10-396).

Rebuilds the book's own procedures in code; all figures are original
programmatic reconstructions, never copied images.

Rules encoded (see lesson malton-young-painters-maulstick.md):
  R5   visual rays are right lines (two-heights experiment)
  R6   apparent size falls inversely as the squares of the distances
  R8   a perspective is a section of the pyramid of visual rays (glass plate)
  R28  prepare the picture: ground line, horizon, centre, vanishing points
  R29  the angle touching the picture keeps its true height (Example I)
  R33  gable roof: transfer heights through the face, then to the middle
  R36  circle by eight points from its circumscribed and inscribed squares
  R40  angle of view: 45 to 60 degrees, 45 best; bisect it, picture square to it

Run:  python3 malton-young-painters-maulstick.py
Outputs (in this directory):
  malton-young-painters-maulstick-fig1-glass-plate.png
  malton-young-painters-maulstick-fig2-inclined-cube.png
  malton-young-painters-maulstick-fig3-inverse-squares.png
  malton-young-painters-maulstick-fig4-circle-eight-points.png
  malton-young-painters-maulstick-fig5-gable-house.png
  malton-young-painters-maulstick-fig6-angle-of-view.png
"""
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def project(point, eye, plane_z=1.0):
    """Perspective projection of a 3D point onto the picture plane z=plane_z,
    eye at (ex, ey, 0) looking along +z. Returns 2D (x, y)."""
    x, y, z = point
    ex, ey, ez = eye
    t = (plane_z - ez) / (z - ez)
    return (ex + t * (x - ex), ey + t * (y - ey))


def intersect(p1, p2, p3, p4):
    """Intersection point of lines p1-p2 and p3-p4 (as (x, y) tuples)."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    assert abs(den) > 1e-12, "lines are parallel, no intersection"
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


# ---------------------------------------------------------------- Fig 1
def fig1():
    """Visual rays are right lines; the glass plate cuts them (R5, R8)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-0.5, 5.2); ax.set_ylim(-0.3, 3.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 1 — الأشعة البصرية واللوح الزجاجي"), fontsize=14)
    eye = (0.0, 1.6)
    glass_x = 2.2
    obj_x = 4.5
    bot, top = 0.4, 2.6
    # ground line
    ax.plot([-0.5, 5.2], [0, 0], "k", lw=1.5)
    ax.text(5.1, -0.25, ar("خط الأرض"), ha="right", fontsize=10)
    # eye
    ax.plot(eye[0], eye[1], "ko", ms=9)
    ax.text(eye[0] + 0.12, eye[1] + 0.15, ar("العين"), fontsize=11)
    # glass plate (vertical)
    ax.plot([glass_x, glass_x], [0, 3.1], "b", lw=2.5)
    ax.text(glass_x + 0.15, 2.75, ar("لوح زجاجي"), ha="left", fontsize=11, color="b")
    # object (vertical segment)
    ax.plot([obj_x, obj_x], [bot, top], "k", lw=3)
    ax.text(obj_x + 0.12, (bot + top) / 2, ar("الجسم"), fontsize=11)
    # visual rays eye -> object ends, piercing the glass
    for y_end, lab, dy in ((bot, ar("أسفل الجسم"), 0.12), (top, ar("أعلى الجسم"), 0.32)):
        t = (glass_x - eye[0]) / (obj_x - eye[0])
        pierce_y = eye[1] + t * (y_end - eye[1])
        ax.plot([eye[0], obj_x], [eye[1], y_end], "r", lw=1.2)
        ax.plot(glass_x, pierce_y, "ro", ms=8)
        ax.text(glass_x + 0.12, pierce_y + dy, lab, fontsize=9, color="r")
        # the piercing point must lie between eye and object on the same ray
        assert 0.0 < t < 1.0
        assert min(eye[1], y_end) <= pierce_y <= max(eye[1], y_end)
    # the section on the glass is the picture of the object
    ax.annotate("", xy=(glass_x, 2.09), xytext=(glass_x, 1.01),
                arrowprops=dict(arrowstyle="<->", color="b", lw=1.5))
    ax.text(glass_x - 0.35, 1.55, ar("الصورة على الزجاج"), fontsize=10,
            color="b", ha="right")
    ax.text(-0.4, 3.15, ar("الشعاع خط مستقيم: حيث يخترق الزجاج تقع نقطة الصورة."),
            fontsize=10)
    return save(fig, "malton-young-painters-maulstick-fig1-glass-plate.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    """Example I: an inclined cube by the mechanical process (R28, R29)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-5.2, 5.2); ax.set_ylim(-0.7, 3.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 2 — مكعب مائل بالطريقة الميكانيكية"), fontsize=14)
    horizon_y = 2.6
    V = (-3.5, horizon_y)
    Z = (3.5, horizon_y)
    A = (0.0, 0.0)          # near angle, touches the picture: true height
    B = (0.0, 1.6)          # top of the near angle
    # horizon + ground line
    ax.plot([-5.2, 5.2], [horizon_y, horizon_y], "r", lw=1.5)
    ax.text(5.1, horizon_y + 0.12, ar("خط الأفق"), ha="right", fontsize=10, color="r")
    ax.plot([-5.2, 5.2], [0, 0], "k", lw=1.5)
    ax.text(5.1, -0.3, ar("خط الأرض"), ha="right", fontsize=10)
    ax.plot(V[0], V[1], "ro", ms=7); ax.text(V[0], V[1] + 0.18, "V", ha="center", fontsize=11, color="r")
    ax.plot(Z[0], Z[1], "ro", ms=7); ax.text(Z[0], Z[1] + 0.18, "Z", ha="center", fontsize=11, color="r")
    ax.plot(0, horizon_y, "ko", ms=7); ax.text(0.2, horizon_y + 0.15, ar("مركز الصورة"), fontsize=10)
    # visual lines (vertical, dashed) through the far angles
    for xv in (-1.5, 1.5):
        ax.plot([xv, xv], [-0.1, 2.6], "gray", lw=0.9, ls="--")
    # near angle at true height
    ax.plot([A[0], B[0]], [A[1], B[1]], "k", lw=2.5)
    ax.text(-0.25, 0.8, ar("الزاوية القريبة بطولها الحقيقي"), ha="right", fontsize=9)
    # receding lines to the vanishing points, cut by the visual lines
    e = intersect(A, V, (-1.5, -1), (-1.5, 3))
    f = intersect(B, V, (-1.5, -1), (-1.5, 3))
    h = intersect(B, Z, (1.5, -1), (1.5, 3))
    i = intersect(A, Z, (1.5, -1), (1.5, 3))
    for p, q in ((A, V), (B, V), (A, Z), (B, Z)):
        ax.plot([p[0], q[0]], [p[1], q[1]], "k", lw=1.1)
    # far vertical sides are shorter than the near one (diminution)
    assert abs(f[1] - e[1]) < abs(B[1] - A[1]) - 0.05
    assert abs(i[1] - h[1]) < abs(B[1] - A[1]) - 0.05
    # top: lines h->V and f->Z meet at g
    g = intersect(h, V, f, Z)
    ax.plot([h[0], g[0]], [h[1], g[1]], "k", lw=1.5)
    ax.plot([f[0], g[0]], [f[1], g[1]], "k", lw=1.5)
    # the far top corner must lie above both f and h, and on both lines
    assert g[1] > f[1] and g[1] > h[1]
    assert abs((g[1] - h[1]) * (V[0] - h[0]) - (V[1] - h[1]) * (g[0] - h[0])) < 1e-6
    # faces
    ax.plot([A[0], e[0]], [A[1], e[1]], "k", lw=2)
    ax.plot([e[0], f[0]], [e[1], f[1]], "k", lw=2)
    ax.plot([f[0], B[0]], [f[1], B[1]], "k", lw=2)
    ax.plot([A[0], i[0]], [A[1], i[1]], "k", lw=2)
    ax.plot([i[0], h[0]], [i[1], h[1]], "k", lw=2)
    ax.plot([h[0], B[0]], [h[1], B[1]], "k", lw=2)
    ax.plot([B[0], g[0]], [B[1], g[1]], "k", lw=1.5, ls="--")
    for p, lab, dx, dy in ((e, "e", 0.12, 0.08), (f, "f", 0.12, 0.08), (g, "g", 0.12, 0.08), (h, "h", 0.12, 0.08), (i, "i", 0.14, -0.28)):
        ax.plot(p[0], p[1], "bo", ms=5)
        ax.text(p[0] + dx, p[1] + dy, lab, fontsize=9, color="b")
    ax.text(-5.0, -0.55, ar("الخطوط الراجعة تلتقي في نقطتي التلاشي على الأفق، "
                         "والزاويتان البعيدتان أقصر من القريبة."),
            fontsize=10)
    return save(fig, "malton-young-painters-maulstick-fig2-inclined-cube.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    """Apparent size falls inversely as the squares of the distances (R6)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.8))
    eye = (0.0, 0.0)
    ax1.set_xlim(-0.5, 4.8); ax1.set_ylim(-1.6, 1.9)
    ax1.set_aspect("equal")
    ax1.set_title(ar("أجسام متساوية على مسافات متزايدة"))
    ax1.plot(eye[0], eye[1], "ko", ms=8)
    ax1.text(0.15, 0.45, ar("العين"), fontsize=10)
    ratios = []
    for d in (1, 2, 3, 4):
        ax1.plot([d, d], [-1, 1], "k", lw=2.5)
        ax1.plot([eye[0], d], [eye[1], 1], "gray", lw=0.7)
        ax1.plot([eye[0], d], [eye[1], -1], "gray", lw=0.7)
        ax1.text(d, 1.25, f"{d}", ha="center", fontsize=10)
        # area ratio: an equal square at distance d covers 1/d^2 of the first
        ratios.append(1.0 / (d * d))
        ax1.text(d, -1.45, f"1/{d * d}", ha="center", fontsize=10)
    ax1.set_xlabel(ar("المسافة من العين"))
    ax1.set_ylabel(ar("الجسم (طوله واحدتان)"))
    assert ratios == [1.0, 0.25, 1.0 / 9.0, 0.0625]
    ax2.set_title(ar("الحجم الظاهر يتناقص مع مربع المسافة"))
    bars = ax2.bar(["1", "2", "3", "4"], ratios, color="0.35")
    for b, r in zip(bars, ratios):
        ax2.text(b.get_x() + b.get_width() / 2, r + 0.02, f"{r:.3f}",
                 ha="center", fontsize=10)
    ax2.set_xlabel(ar("المسافة (أضعاف)"))
    ax2.set_ylabel(ar("المساحة الظاهرة (نسبة)"))
    ax2.set_ylim(0, 1.15)
    ax2.grid(True, alpha=0.3, axis="y")
    # the second bar is exactly a quarter of the first, the third a ninth
    assert abs(ratios[1] - ratios[0] / 4.0) < 1e-12
    assert abs(ratios[2] - ratios[0] / 9.0) < 1e-12
    assert abs(ratios[3] - ratios[0] / 16.0) < 1e-12
    fig.tight_layout()
    return save(fig, "malton-young-painters-maulstick-fig3-inverse-squares.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    """A circle in perspective through its circumscribed square: 8 points."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5.2))
    # left: geometrical square + circle + 8 points
    ax1.set_xlim(-1.4, 1.4); ax1.set_ylim(-1.4, 1.4); ax1.set_aspect("equal")
    ax1.set_title(ar("هندسيًا: مربع ودائرة"))
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
    ax1.plot([p[0] for p in sq], [p[1] for p in sq], "k", lw=1.5)
    th = np.linspace(0, 2 * math.pi, 200)
    ax1.plot(np.cos(th), np.sin(th), "r", lw=2)
    ax1.plot([-1, 1], [-1, 1], "b--", lw=0.9)
    ax1.plot([-1, 1], [1, -1], "b--", lw=0.9)
    ax1.plot([-1, 1], [0, 0], "b--", lw=0.9)
    ax1.plot([0, 0], [-1, 1], "b--", lw=0.9)
    pts8 = [(math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)) for k in range(8)]
    for p in pts8:
        ax1.plot(p[0], p[1], "bo", ms=5)
    ax1.text(0, -1.25, ar("ثماني نقاط: تماس الأضلاع وزوايا المربع المحاط"), ha="center", fontsize=9)
    assert len(pts8) == 8
    # right: the same square and circle projected onto the picture plane
    ax2.set_xlim(-2.2, 2.2); ax2.set_ylim(-0.6, 2.6); ax2.set_aspect("equal")
    ax2.set_title(ar("منظوريًا: النقاط الثماني نفسها"))
    eye = (0.0, 1.8, 0.0)
    cx, cz, r = 0.0, 3.5, 1.5
    corners = [(cx - r, 0, cz - r), (cx + r, 0, cz - r),
               (cx + r, 0, cz + r), (cx - r, 0, cz + r), (cx - r, 0, cz - r)]
    sp = [project(p, eye) for p in corners]
    ax2.plot([p[0] for p in sp], [p[1] for p in sp], "k", lw=1.5)
    circle3d = [(cx + r * math.cos(t), 0, cz + r * math.sin(t)) for t in th]
    proj = [project(p, eye) for p in circle3d]
    ax2.plot([p[0] for p in proj], [p[1] for p in proj], "r", lw=2)
    # projected diagonals cross at the projected centre of the square
    d1 = [sp[0], sp[2]]
    d2 = [sp[1], sp[3]]
    ax2.plot([p[0] for p in d1], [p[1] for p in d1], "b--", lw=0.9)
    ax2.plot([p[0] for p in d2], [p[1] for p in d2], "b--", lw=0.9)
    centre = intersect(d1[0], d1[1], d2[0], d2[1])
    ax2.plot(centre[0], centre[1], "go", ms=6)
    proj8 = [project((cx + r * math.cos(k * math.pi / 4), 0,
                      cz + r * math.sin(k * math.pi / 4)), eye) for k in range(8)]
    for p in proj8:
        ax2.plot(p[0], p[1], "bo", ms=5)
    ax2.plot([-2.2, 2.2], [1.8, 1.8], "gray", lw=1)
    ax2.text(2.1, 1.9, ar("الأفق"), ha="right", fontsize=9, color="gray")
    assert len(proj8) == 8
    assert all(math.isfinite(p[0]) and math.isfinite(p[1]) for p in proj)
    # the projected curve is closed: first and last points coincide
    assert abs(proj[0][0] - proj[-1][0]) < 1e-9
    assert abs(proj[0][1] - proj[-1][1]) < 1e-9
    # the projected centre lies inside the projected square
    assert sp[0][0] < centre[0] < sp[2][0]
    fig.tight_layout()
    return save(fig, "malton-young-painters-maulstick-fig4-circle-eight-points.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    """Gable-end house: walls, gable, ridge (Examples VIII-IX)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-2.6, 2.6); ax.set_ylim(-0.55, 3.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 5 — بيت بسقف جملوني"), fontsize=14)
    eye = (0.0, 2.4, 0.0)
    # house: base rectangle x in [-2, 2], z in [2, 5]; walls 1.5 high;
    # ridge along z at x=0, height 2.6
    def P(x, y, z):
        return project((x, y, z), eye)
    A = P(-2, 0, 2); B = P(2, 0, 2); C = P(2, 0, 5); D = P(-2, 0, 5)
    A2 = P(-2, 1.5, 2); B2 = P(2, 1.5, 2); C2 = P(2, 1.5, 5); D2 = P(-2, 1.5, 5)
    R1 = P(0, 2.6, 2); R2 = P(0, 2.6, 5)   # ridge ends (gable apexes)
    G1 = P(-2, 1.5, 2); G2 = P(2, 1.5, 2)  # gable base corners (front)
    # ground line of the house
    ax.plot([A[0], B[0]], [A[1], B[1]], "k", lw=1.2)
    ax.plot([B[0], C[0]], [B[1], C[1]], "k", lw=1.2)
    # walls: front face and side face
    for p, q in ((A, A2), (B, B2), (C, C2), (D, D2),
                 (A2, B2), (B2, C2), (C2, D2), (D2, A2)):
        ax.plot([p[0], q[0]], [p[1], q[1]], "k", lw=1.8)
    # gable ends (triangles) and ridge
    ax.plot([G1[0], R1[0]], [G1[1], R1[1]], "k", lw=2)
    ax.plot([G2[0], R1[0]], [G2[1], R1[1]], "k", lw=2)
    ax.plot([R1[0], R2[0]], [R1[1], R2[1]], "r", lw=2.5)
    ax.plot([D2[0], R2[0]], [D2[1], R2[1]], "k", lw=2)
    ax.plot([C2[0], R2[0]], [C2[1], R2[1]], "k", lw=2)
    # roof slopes (front slope shown shaded)
    ax.plot([A2[0], R1[0]], [A2[1], R1[1]], "gray", lw=1)
    # the ridge apex stands above the eaves on both gable ends
    assert R1[1] > A2[1] and R1[1] > B2[1]
    assert R2[1] > C2[1] and R2[1] > D2[1]
    # the ridge runs away from the eye: its far end sinks toward eye level
    assert R2[1] < R1[1] and R2[1] > 2.4
    ax.text(R1[0], R1[1] + 0.15, ar("قمة الجملون"), ha="center", fontsize=10)
    ax.text(0.32, 2.47, ar("الردج"), fontsize=10, color="r", ha="left")
    ax.text(A2[0] - 0.1, A2[1] + 0.05, ar("الجدار"), fontsize=10, ha="right")
    ax.text(B2[0] + 0.1, B2[1] - 0.35, ar("الواجهة"), fontsize=10)
    ax.text(-2.5, -0.32, ar("ارتفاع السقف يُنقل عبر الوجه أولًا، ثم إلى وسط البيت ليقع الردج في مكانه الصحيح."),
            fontsize=10)
    return save(fig, "malton-young-painters-maulstick-fig5-gable-house.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    """Angle of view: 45, 53 and 60 degrees (R40)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(-4.2, 4.2); ax.set_ylim(-8.7, 1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 6 — زاوية النظر: 45 و53 و60 درجة"), fontsize=14)
    half_w = 3.0
    # picture extent (top edge)
    ax.plot([-half_w, half_w], [0, 0], "k", lw=2.5)
    ax.text(half_w + 0.15, 0.1, ar("عرض الصورة"), fontsize=10)
    ax.text(-half_w - 0.15, 0.1, ar("الصورة"), fontsize=10, ha="right")
    dists = {}
    for angle, color in ((45, "g"), (53, "b"), (60, "r")):
        d = half_w / math.tan(math.radians(angle) / 2.0)
        dists[angle] = d
        ax.plot(0, -d, color + "o", ms=8)
        ax.plot([-half_w, 0], [0, -d], color, lw=1.2)
        ax.plot([half_w, 0], [0, -d], color, lw=1.2)
        if angle == 45:
            ax.text(-0.3, -d + 0.1, ar(f"زاوية {angle} درجة — بعد {d:.2f}"),
                    fontsize=10, color=color, ha="right")
        else:
            ax.text(0.25, -d + 0.15, ar(f"زاوية {angle} درجة — بعد {d:.2f}"),
                    fontsize=10, color=color)
        # the angle recomputed from the distance must match the target
        back = 2 * math.degrees(math.atan(half_w / d))
        assert abs(back - angle) < 0.01
    # a wider angle needs a nearer eye; the 45-degree eye is farthest
    assert dists[45] > dists[53] > dists[60]
    # the book's advice: keep between 45 and 60, 45 best
    assert dists[45] > half_w * 2.0
    ax.text(0, -8.45, ar("زاوية واسعة جدًا تشوّه، وزاوية ضيقة جدًا تُخمد المشهد؛ "
                       "والأفضل خمس وأربعون درجة."),
            ha="center", fontsize=11)
    return save(fig, "malton-young-painters-maulstick-fig6-angle-of-view.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", p
    print("All 6 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
