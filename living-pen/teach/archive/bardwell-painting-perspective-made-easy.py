#!/usr/bin/env python3
"""Demo for Thomas Bardwell, 'The practice of painting and perspective
made easy' (London, 1756), archive.org item practiceofpainti00bard.

Implements the book's own perspective constructions in code:
  Fig 1 - Plate I, Fig 1: the transparent plane, base-line, horizontal
          line, point of sight S, eye-point O, and the projection of a
          point A (the seat of the pine-tree) as a.
  Fig 2 - Plate I, Fig 3: dividing the visual line ES into equal parts
          (the seats of a row of trees) with the distance point D.
  Fig 3 - Plate II, Fig 4: direct lines vanish in the point of sight
          (walk, green walls, buildings).
  Fig 4 - Plate IV, Fig 9: the cube, double projection on the horizontal
          and the vertical plane.
  Fig 5 - Fig 13: a circle in perspective through its circumscribed
          square (eight points from diameters and diagonals).
  Fig 6 - Fig 15: the diagonal scale for transferring designs.
Arabic labels are shaped with arabic_reshaper + python-bidi and rendered
in Noto Sans Arabic through the font.family list. Labels contain Arabic
only; Latin letters (S, O, D, ZY, HI) are the book's own point names.
Run: python3 bardwell-painting-perspective-made-easy.py -> 6 PNGs.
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

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=12, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontsize=size, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal")


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=130, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)
    return path


def inter(p1, p2, p3, p4):
    """Intersection of lines p1-p2 and p3-p4 (as (x, y) tuples)."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def tree(ax, x, y, h, color="#2e5d33"):
    """Small pine tree standing on (x, y) with height h."""
    ax.plot([x, x], [y, y + h * 0.25], color="#5a3a22", lw=2)
    for k, w in ((0.25, 0.55), (0.5, 0.4), (0.75, 0.25)):
        ax.add_patch(Polygon([(x, y + h * k + h * 0.28),
                              (x - w * h, y + h * k),
                              (x + w * h, y + h * k)],
                             closed=True, facecolor=color, edgecolor="none"))


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-6.5, 6.5); ax.set_ylim(-3.6, 5.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 1 — اللوح الشفاف: خط القاعدة وخط الأفق ونقطة النظر"), fontsize=15, pad=14)
    S = (0, 4.0); O = (0, 2.0)
    A = (-3.4, -2.4); B = (-1.0, 0.0)
    a = inter(A, O, B, S)
    # ground plane (below base line) and picture plane (above it)
    ax.axhspan(-3.6, 0, color="#f3e9d2", alpha=0.7, zorder=0)
    ax.axhspan(0, 5.6, color="#dcebf5", alpha=0.55, zorder=0)
    ax.plot([-6, 6], [0, 0], "k", lw=2)
    ax.plot([-6, 6], [4, 4], "k", lw=2)
    T(ax, 5.6, 0.45, "خط القاعدة", size=12)
    T(ax, 5.6, 4.45, "خط الأفق", size=12)
    T(ax, -4.4, -3.2, "مستوى الأرض", size=12, color="#7a6a45")
    T(ax, -5.9, 5.2, "الصورة", size=12, color="#33566e")
    # distance SO (eye-point below S)
    ax.plot([S[0], O[0]], [S[1], O[1]], color="#8a5a00", lw=2)
    ax.plot(S[0], S[1], "ro", ms=8)
    ax.plot(O[0], O[1], "bo", ms=8)
    T(ax, 0.45, 4.45, "نقطة النظر", size=12, ha="left", va="bottom")
    T(ax, 0.45, 2.0, "نقطة العين", size=12, ha="left", va="center")
    T(ax, -0.45, 3.0, "مسافة الصورة", size=11, ha="right", color="#8a5a00")
    # original point A, line AB, rays BS and AO meeting at a
    ax.plot([A[0], B[0]], [A[1], B[1]], color="#555555", lw=1.5)
    ax.plot([B[0], S[0]], [B[1], S[1]], color="#1f6f8b", lw=1.5)
    ax.plot([A[0], O[0]], [A[1], O[1]], color="#1f6f8b", lw=1.5)
    ax.plot(A[0], A[1], "ko", ms=7)
    ax.plot(B[0], B[1], "ko", ms=7)
    ax.plot(a[0], a[1], "ro", ms=8)
    T(ax, A[0] - 0.3, A[1] - 0.3, "النقطة الأصلية", size=12, ha="right")
    T(ax, B[0], B[1] - 0.45, "قاعدة الشجرة", size=11)
    T(ax, 0.55, 0.75, "صورة النقطة", size=12, ha="left")
    tree(ax, a[0], a[1], 1.7)
    save(fig, "bardwell-painting-perspective-made-easy-fig1-transparent-plane.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-6.5, 6.5); ax.set_ylim(-1.6, 5.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 2 — تقسيم الخط البصري إلى أشجار متساوية"), fontsize=15, pad=14)
    S = (0, 4.5); D = (-5.5, 4.5); E = (-4.5, 0.0)
    ax.plot([-6, 6], [0, 0], "k", lw=2)
    ax.plot([-6, 6], [4.5, 4.5], "k", lw=2)
    T(ax, 5.6, 0.45, "خط القاعدة", size=12)
    T(ax, 5.6, 4.95, "خط الأفق", size=12)
    ax.plot(S[0], S[1], "ro", ms=8)
    T(ax, 0.45, 4.95, "نقطة النظر", size=12, ha="left", va="bottom")
    ax.plot(D[0], D[1], "bo", ms=8)
    T(ax, D[0], 4.95, "نقطة المسافة", size=12)
    # visual line ES
    ax.plot([E[0], S[0]], [E[1], S[1]], color="#1f6f8b", lw=2)
    T(ax, E[0] - 0.35, E[1] + 0.55, "الخط البصري", size=12, ha="right", color="#1f6f8b")
    # base divisions b1..b3 and the construction, iterated
    b = [(-3.0, 0.0), (-1.5, 0.0), (0.0, 0.0)]
    seats = []
    q = None
    for k in range(3):
        if k == 0:
            seat = inter(b[0], D, E, S)
            ax.plot([b[0][0], D[0]], [b[0][1], D[1]], "r--", lw=1.2)
        else:
            seat = inter(q, D, E, S)
            ax.plot([q[0], D[0]], [q[1], D[1]], "r--", lw=1.2)
        seats.append(seat)
        # line from base division to S, and the new scale parallel to base
        ax.plot([b[k][0], S[0]], [b[k][1], S[1]], color="#8a5a00", lw=1.2)
        q = inter((seat[0], seat[1]), (seat[0] + 2, seat[1]),
                  b[k], S)
        ax.plot([seat[0], q[0]], [seat[1], q[1]], color="#8a5a00", lw=1.2)
    for i, s in enumerate(seats):
        ax.plot(s[0], s[1], "go", ms=7)
        h = 1.5 * (1 - 0.22 * i)
        tree(ax, s[0], s[1], h)
        T(ax, s[0], s[1] - 0.55, "١٢٣"[i], size=13, ha="center", color="#1e3d22", bold=True)
    T(ax, -3.0, -0.55, "المسافة الأولى", size=11, color="#8a5a00")
    T(ax, 3.4, 2.2, "كل تقسيم جديد\nمقياس للمسافة نفسها", size=12, ha="center")
    save(fig, "bardwell-painting-perspective-made-easy-fig2-dividing-visual-line.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-6.5, 6.5); ax.set_ylim(-1.2, 5.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 3 — الخطوط المباشرة تتلاشى في نقطة النظر"), fontsize=15, pad=14)
    S = (0, 4.2)
    ax.plot([-6, 6], [4.2, 4.2], "k", lw=2)
    T(ax, 5.6, 4.65, "خط الأفق", size=12)
    ax.plot(S[0], S[1], "ro", ms=8)
    T(ax, 0.45, 4.65, "نقطة النظر", size=12, ha="left", va="bottom")
    # walk: two direct lines converging on S
    ax.add_patch(Polygon([(-3.2, -1.0), (3.2, -1.0), S], closed=True,
                         facecolor="#e8dcc0", edgecolor="#8a7a55", lw=1.2))
    ax.plot([-3.2, S[0]], [-1.0, S[1]], "k", lw=1.5)
    ax.plot([3.2, S[0]], [-1.0, S[1]], "k", lw=1.5)
    T(ax, 0, -0.55, "الممشى", size=13, bold=True)
    # green walls on both sides
    ax.add_patch(Polygon([(-6.2, -1.0), (-3.2, -1.0), S, (-6.2, 2.6)],
                         closed=True, facecolor="#7fae7a", edgecolor="#2e5d33", lw=1.2))
    ax.add_patch(Polygon([(6.2, -1.0), (3.2, -1.0), S, (6.2, 2.6)],
                         closed=True, facecolor="#7fae7a", edgecolor="#2e5d33", lw=1.2))
    T(ax, -5.2, 0.6, "الجدار الأخضر", size=12, color="#1e3d22")
    T(ax, 5.2, 0.6, "الجدار الأخضر", size=12, color="#1e3d22")
    # buildings: front faces parallel to base line, sides vanishing in S
    ax.add_patch(Polygon([(-6.2, 2.6), (-4.6, 2.6), (-4.6, 4.0), (-6.2, 4.0)],
                         closed=True, facecolor="#d9c9a8", edgecolor="#5a4a28", lw=1.2))
    ax.add_patch(Polygon([(-4.6, 2.6), S, (-4.6, 4.0)], closed=True,
                         facecolor="#c4b28a", edgecolor="#5a4a28", lw=1.2))
    ax.add_patch(Polygon([(6.2, 2.6), (4.6, 2.6), (4.6, 4.0), (6.2, 4.0)],
                         closed=True, facecolor="#d9c9a8", edgecolor="#5a4a28", lw=1.2))
    ax.add_patch(Polygon([(4.6, 2.6), S, (4.6, 4.0)], closed=True,
                         facecolor="#c4b28a", edgecolor="#5a4a28", lw=1.2))
    T(ax, -5.4, 3.3, "المبنى", size=12)
    T(ax, 5.4, 3.3, "المبنى", size=12)
    # row of trees along the left wall edge
    for x, y, h in ((-5.6, 1.4, 0.9), (-4.9, 1.9, 0.75), (-4.3, 2.35, 0.6)):
        tree(ax, x, y, h)
    T(ax, -6.1, -0.35, "صف الأشجار يضيق مع البعد", size=11, color="#1e3d22", ha="left")
    save(fig, "bardwell-painting-perspective-made-easy-fig3-direct-lines.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-1.0, 11.0); ax.set_ylim(-1.2, 7.0)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 4 — المكعب: إسقاط مزدوج على المستويين الأفقي والعمودي"), fontsize=15, pad=14)
    S = (9.5, 6.0)
    # front square (in the plane of the picture) and back square toward S
    f = [(1.0, 0.5), (5.0, 0.5), (5.0, 4.5), (1.0, 4.5)]
    def toward(p, t):
        return (p[0] + t * (S[0] - p[0]), p[1] + t * (S[1] - p[1]))
    b = [toward(p, 0.32) for p in f]
    ax.add_patch(Polygon(f, closed=True, facecolor="#e8dcc0", edgecolor="#5a4a28", lw=2))
    ax.add_patch(Polygon(b, closed=True, facecolor="#c4b28a", edgecolor="#5a4a28", lw=1.5))
    for p, q in zip(f, b):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#5a4a28", lw=1.2)
    ax.plot(S[0], S[1], "ro", ms=8)
    T(ax, S[0] + 0.4, S[1], "نقطة التلاشي", size=12, ha="left")
    T(ax, 2.2, 2.5, "الوجه الأمامي", size=13, bold=True)
    T(ax, 3.0, 5.6, "الوجه العلوي", size=12)
    T(ax, 6.6, 2.5, "الوجه الجانبي", size=12, ha="left")
    # diagonals of the top face: the two vanishing directions meet at S
    ax.plot([f[3][0], b[3][0]], [f[3][1], b[3][1]], "r--", lw=1.2)
    ax.plot([f[2][0], b[2][0]], [f[2][1], b[2][1]], "r--", lw=1.2)
    T(ax, 3.0, -0.6, "المبادئ نفسها تحكم المستوى الأفقي والمستوى العمودي", size=12)
    save(fig, "bardwell-painting-perspective-made-easy-fig4-cube.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-1.0, 11.0); ax.set_ylim(-1.2, 7.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 5 — الدائرة في المنظور: مربعها المحيط ونقاطها الثماني"), fontsize=15, pad=14)
    # perspective square (trapezoid): front edge wide, back edge narrow
    sq = [(1.5, 0.8), (8.5, 0.8), (7.3, 5.6), (2.7, 5.6)]
    ax.add_patch(Polygon(sq, closed=True, fill=False, edgecolor="#5a4a28", lw=2))
    T(ax, 5.0, 0.15, "المربع المحيط", size=12)
    # centre = intersection of diagonals
    c = inter(sq[0], sq[2], sq[1], sq[3])
    ax.plot([sq[0][0], sq[2][0]], [sq[0][1], sq[2][1]], "k--", lw=1)
    ax.plot([sq[1][0], sq[3][0]], [sq[1][1], sq[3][1]], "k--", lw=1)
    T(ax, sq[0][0] - 0.5, sq[0][1] - 0.4, "القطر", size=11, ha="left")
    # eight points: 4 corners + 4 edge midpoints (diameters through centre)
    mids = []
    for i in range(4):
        p, q = sq[i], sq[(i + 1) % 4]
        mids.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    pts = [sq[0], mids[0], sq[1], mids[1], sq[2], mids[2], sq[3], mids[3]]
    # diameters through the centre, parallel to the square's sides
    ax.plot([mids[3][0], mids[1][0]], [mids[3][1], mids[1][1]], "b--", lw=1)
    ax.plot([mids[0][0], mids[2][0]], [mids[0][1], mids[2][1]], "b--", lw=1)
    # the circle itself: the true perspective image of a circle inscribed
    # in the unit square, mapped through the homography that sends the
    # unit square onto the perspective trapezoid (no overshoot).
    src = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], dtype=float)
    dst = np.array(sq, dtype=float)
    rows, rhs = [], []
    for (x, y), (X, Y) in zip(src, dst):
        rows.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); rhs.append(X)
        rows.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); rhs.append(Y)
    H = np.linalg.solve(np.array(rows), np.array(rhs))
    H = np.append(H, 1.0).reshape(3, 3)
    th = np.linspace(0, 2 * math.pi, 200)
    circ = np.stack([0.5 + 0.5 * np.cos(th), 0.5 + 0.5 * np.sin(th),
                     np.ones_like(th)])
    mapped = H @ circ
    xs, ys = mapped[0] / mapped[2], mapped[1] / mapped[2]
    ax.plot(xs, ys, color="#a31621", lw=2.5)
    for p in pts:
        ax.plot(p[0], p[1], "ro", ms=7)
    ax.plot(c[0], c[1], "ko", ms=6)
    T(ax, 9.4, 3.2, "النقاط الثماني", size=12, ha="left", color="#a31621")
    T(ax, 5.0, 6.5, "أحط الدائرة بمربع، ثم ارسم القطرين والقطرين المتعامدين", size=12)
    T(ax, 5.0, -0.6, "صِل النقاط الثماني بيدك فيكون لديك منحنى الدائرة", size=12)
    save(fig, "bardwell-painting-perspective-made-easy-fig5-circle-in-perspective.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(-1.0, 12.5); ax.set_ylim(-1.4, 6.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الشكل 6 — المقياس القطري لنقل التصاميم بأي نسبة"), fontsize=15, pad=14)
    D = (0.5, 0.5); A = (11.0, 0.5); B = (0.5, 5.5); C = (11.0, 5.5)
    # rectangle D-A-C-B with diagonal D-C
    ax.add_patch(Polygon([D, A, C, B], closed=True, fill=False,
                         edgecolor="#5a4a28", lw=2))
    ax.plot([D[0], C[0]], [D[1], C[1]], color="#a31621", lw=2)
    # base DA divided into 12 parts (feet and inches)
    for i in range(13):
        x = D[0] + i * (A[0] - D[0]) / 12.0
        ax.plot([x, x], [D[1], D[1] - 0.25], "k", lw=1)
        if i % 3 == 0:
            ax.text(x, D[1] - 0.6, str(i), ha="center", fontsize=10)
    T(ax, 5.75, -1.1, "القاعدة: اثنا عشر جزءًا", size=12)
    # horizontal lines at each third, meeting the diagonal
    for j in (1, 2):
        y = D[1] + j * (B[1] - D[1]) / 3.0
        x_on_diag = D[0] + (y - D[1]) / (C[1] - D[1]) * (C[0] - D[0])
        ax.plot([D[0], x_on_diag], [y, y], "b--", lw=1)
    # one measurement transferred: length on DB read, opened to DC
    y1 = D[1] + (B[1] - D[1]) / 3.0
    x1 = D[0] + (y1 - D[1]) / (C[1] - D[1]) * (C[0] - D[0])
    ax.plot([D[0], x1], [y1, y1], "b", lw=3)
    T(ax, (D[0] + x1) / 2, y1 + 0.45, "قس هنا", size=12, color="#1f4e79")
    ax.plot([x1, x1], [y1, C[1]], "b--", lw=1)
    T(ax, x1 + 0.3, 5.0, "ثم افتح الفرجار إلى هنا", size=12, color="#1f4e79", ha="left")
    T(ax, D[0] - 0.3, 3.0, "القدم الأصلية", size=12, ha="right")
    T(ax, C[0] + 0.3, 3.0, "القدم المقصودة", size=12, ha="left")
    T(ax, 5.75, 6.1, "الخط القطري", size=12, color="#a31621")
    save(fig, "bardwell-painting-perspective-made-easy-fig6-diagonal-scale.png")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    print("All 6 figures written.")
