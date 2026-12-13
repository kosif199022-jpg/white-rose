#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد رسمي درس ستيلويل: متسلسلة أرخميدس + ندفة كوخ، وقرص بوانكاريه + مقاربات الجذر."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT1 = "stillwell_fig_archimedes_koch.png"
OUT2 = "stillwell_fig_poincare_sqrt2.png"


def koch_points(n):
    pts = np.array([[0.0, 0.0], [1.0, 0.0]])
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            v = (b - a) / 3.0
            p1 = a + v
            p3 = a + 2 * v
            # rotate by -60 degrees: bump points outward (right of CCW travel)
            rot = np.array([[0.5, math.sqrt(3) / 2],
                            [-math.sqrt(3) / 2, 0.5]])
            p2 = p1 + rot @ v
            new += [p1, p2, p3, b]
        pts = np.array(new)
    return pts


def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    # (a) Archimedes: partial sums of 1 + 1/4 + 1/16 + ... -> 4/3
    n = np.arange(0, 11)
    s = np.array([sum(0.25 ** k for k in range(int(i) + 1)) for i in n])
    ax = axes[0]
    ax.plot(n, s, "o-", label="partial sum")
    ax.axhline(4 / 3, color="r", ls="--", label="4/3")
    ax.set_xlabel("n")
    ax.set_ylabel("sum")
    ax.set_title("Archimedes: 1 + 1/4 + 1/16 + ... -> 4/3")
    ax.legend()
    ax.grid(True, alpha=0.3)
    # (b) Koch snowflake, iterations 0..3 (closed triangle)
    ax = axes[1]
    base = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3) / 2], [0.0, 0.0]])
    for it, color in zip(range(4), ["#1f77b4", "#2ca02c", "#d62728", "#9467bd"]):
        pts = koch_points(it)
        # close the snowflake: three sides, each a rotated Koch segment
        sides = []
        for a, b in [(base[0], base[1]), (base[1], base[2]), (base[2], base[0])]:
            d = b - a
            ang = math.atan2(d[1], d[0])
            rot = np.array([[math.cos(ang), -math.sin(ang)],
                            [math.sin(ang), math.cos(ang)]])
            L = math.hypot(*d)
            side = a + (rot @ pts.T).T * L
            sides.append(side)
        poly = np.vstack(sides)
        ax.plot(poly[:, 0], poly[:, 1], color=color, lw=1.0,
                label=f"iteration {it}: perimeter {3 * (4 / 3) ** it:.2f}")
    ax.set_aspect("equal")
    ax.set_title("Koch snowflake: perimeter x(4/3) each step")
    ax.legend(fontsize=8)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT1, dpi=150)
    plt.close(fig)


def poincare_geodesic(p, q):
    """Return points of the geodesic through p,q in the disc (diameter or
    circular arc orthogonal to the unit circle)."""
    p = np.asarray(p, dtype=float)
    q = np.asarray(q, dtype=float)
    # 2-D cross product (np.cross rejects 2-D vectors since NumPy 2.0)
    if abs(p[0] * q[1] - p[1] * q[0]) < 1e-9:
        # diameter: straight line through the origin in direction of p
        d = p / max(np.linalg.norm(p), 1e-9)
        t = np.linspace(-0.99, 0.99, 200)
        return np.outer(t, d)
    # circle through p, q orthogonal to unit circle: centre c with |c|^2 = 1 + r^2
    # solve for centre on perpendicular bisector with |c-p| = |c| ... use linear algebra:
    # centre c satisfies c.p = (1+|p|^2)/2 and c.q = (1+|q|^2)/2
    A = np.vstack([p, q])
    b = np.array([(1 + p @ p) / 2, (1 + q @ q) / 2])
    try:
        c = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        return np.array([p, q])
    r = math.sqrt(max(c @ c - 1, 0))
    a0 = math.atan2(p[1] - c[1], p[0] - c[0])
    a1 = math.atan2(q[1] - c[1], q[0] - c[0])
    # choose the short way through the disc
    while a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    while a1 - a0 < -math.pi:
        a1 += 2 * math.pi
    # extend to the boundary
    t0 = a0 - 0.9 * abs(a1 - a0) * np.sign(a1 - a0 or 1)
    t1 = a1 + 0.9 * abs(a1 - a0) * np.sign(a1 - a0 or 1)
    th = np.linspace(t0, t1, 200)
    pts = c + r * np.vstack([np.cos(th), np.sin(th)]).T
    return pts[np.linalg.norm(pts, axis=1) < 0.999]


def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    ax = axes[0]
    th = np.linspace(0, 2 * math.pi, 400)
    ax.plot(np.cos(th), np.sin(th), "k", lw=1.5)
    pairs = [((-0.6, -0.3), (0.6, 0.3)), ((-0.7, 0.4), (0.5, -0.6)),
             ((0.0, -0.8), (0.0, 0.8)), ((-0.8, 0.0), (0.7, 0.5)),
             ((-0.4, 0.7), (0.6, -0.2))]
    for p, q in pairs:
        g = poincare_geodesic(p, q)
        ax.plot(g[:, 0], g[:, 1], lw=1.4)
        ax.plot([p[0], q[0]], [p[1], q[1]], "o", ms=3)
    ax.set_aspect("equal")
    ax.set_title("Poincare disc: geodesics, angle sum < 180 deg")
    ax.axis("off")
    # (b) Dedekind cut for sqrt(2): rationals below/above, gap at sqrt(2)
    ax = axes[1]
    xs = np.linspace(1.2, 1.6, 400)
    ax.axvline(math.sqrt(2), color="r", ls="--", label="sqrt(2) (the gap)")
    below = [p / q for q in range(1, 60) for p in range(1, 100)
             if (p / q) ** 2 < 2 and 1.2 < p / q < 1.6]
    above = [p / q for q in range(1, 60) for p in range(1, 100)
             if (p / q) ** 2 > 2 and 1.2 < p / q < 1.6]
    ax.plot(below, [1] * len(below), "b|", ms=12, label="rationals with square < 2")
    ax.plot(above, [2] * len(above), "g|", ms=12, label="rationals with square > 2")
    ax.plot([math.sqrt(2)], [1.5], "ro", ms=7)
    ax.set_yticks([1, 1.5, 2])
    ax.set_yticklabels(["lower set", "the cut", "upper set"])
    ax.set_xlabel("rational number")
    ax.set_title("Dedekind cut at sqrt(2): no greatest lower, no least upper")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT2, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("wrote", OUT1, "and", OUT2)
