#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Coxeter Projective Geometry lesson (own plots).

Fig 1: Desargues — two triangles perspective from a point O, with the
three side-meets D, E, F on one axis line (book 2.32). Verified numerically
before drawing: the three meets are collinear (det ~ 0).
Fig 2: Steiner conic — the parabola y^2 = x drawn as the locus of the
common point of two projectively related pencils from P = (0,0) and
Q = (1,1) (book 8.32/8.51, 12.6 Ex. 3): points (1,-mu,mu^2).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def cross(a, b):
    return np.cross(np.asarray(a, dtype=float), np.asarray(b, dtype=float))


def hpt(x, y):
    return np.array([x, y, 1.0])


def aff(p):
    return p[0] / p[2], p[1] / p[2]


# ---- Fig 1: Desargues -----------------------------------------------
O = np.array([0.0, 0.0])
P = np.array([-3.0, 1.0]); Q = np.array([2.0, 2.0]); R = np.array([-1.0, 4.0])
k = 1.8
Pp, Qq, Rr = 1.8 * P, 0.7 * Q, 1.3 * R  # distinct ratios: sides not parallel
D = aff(cross(cross(hpt(*Q), hpt(*R)), cross(hpt(*Qq), hpt(*Rr))))
E = aff(cross(cross(hpt(*R), hpt(*P)), cross(hpt(*Rr), hpt(*Pp))))
F = aff(cross(cross(hpt(*P), hpt(*Q)), cross(hpt(*Pp), hpt(*Qq))))
det = float(np.linalg.det(np.array([[D[0], D[1], 1.0],
                                    [E[0], E[1], 1.0],
                                    [F[0], F[1], 1.0]])))
assert abs(det) < 1e-9, f"Desargues axis not collinear, det={det}"
print(f"Desargues: D={D}, E={E}, F={F}, collinearity det={det:.2e}")

fig, ax = plt.subplots(figsize=(9, 7))
for tri, col, lab in [((P, Q, R), "#2c6e91", "PQR"),
                      ((Pp, Qq, Rr), "#c0392b", "P'Q'R'")]:
    xs = [t[0] for t in tri] + [tri[0][0]]
    ys = [t[1] for t in tri] + [tri[0][1]]
    ax.plot(xs, ys, color=col, lw=1.6, label=f"triangle {lab}")
    for t, name in zip(tri, lab.replace("'", "") if "'" not in lab else ["P'", "Q'", "R'"]):
        ax.plot(t[0], t[1], "o", color=col, ms=6)
        ax.annotate(name, t + np.array([0.12, 0.12]), fontsize=12, color=col)
for X, Xp in [(P, Pp), (Q, Qq), (R, Rr)]:
    ax.plot([O[0], X[0], Xp[0]], [O[1], X[1], Xp[1]], "k--", lw=0.9)
ax.plot(O[0], O[1], "ko", ms=7)
ax.annotate("O (centre)", O + np.array([0.12, -0.35]), fontsize=12)
xs = [D[0], E[0], F[0]]; ys = [D[1], E[1], F[1]]
m = (ys[1] - ys[0]) / (xs[1] - xs[0])
xx = np.array([min(xs) - 1.5, max(xs) + 1.5])
ax.plot(xx, ys[0] + m * (xx - xs[0]), "#27ae60", lw=1.8, label="axis DEF")
for pt, name in [(D, "D"), (E, "E"), (F, "F")]:
    ax.plot(pt[0], pt[1], "s", color="#27ae60", ms=7)
    ax.annotate(name, pt + np.array([0.12, 0.12]), fontsize=12, color="#27ae60")
ax.set_aspect("equal"); ax.grid(True, alpha=0.3)
ax.set_title("Desargues: triangles perspective from O, side-meets on one axis")
ax.legend(loc="upper left", fontsize=10)
fig.tight_layout()
fig.savefig("coxeter_fig_desargues.png", dpi=150)
print("saved coxeter_fig_desargues.png")

# ---- Fig 2: Steiner conic y^2 = x ------------------------------------
mus = np.array([-2.0, -1.5, -1.0, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0])
pts = np.array([(1.0 / mu**2, -1.0 / mu) for mu in mus])  # affine (x1/x3, x2/x3)
assert np.allclose(pts[:, 1] ** 2, pts[:, 0]), "Steiner points off conic"
t = np.linspace(-2.5, 2.5, 400)
fig2, ax2 = plt.subplots(figsize=(9, 6))
ax2.plot(t ** 2, t, "k", lw=1.8, label="conic $y^2 = x$ (Steiner locus)")
P0 = np.array([0.0, 0.0]); Q0 = np.array([1.0, 1.0])
for pt, mu in zip(pts, mus):
    ax2.plot([P0[0], pt[0]], [P0[1], pt[1]], "#2c6e91", lw=0.8, alpha=0.7)
    ax2.plot([Q0[0], pt[0]], [Q0[1], pt[1]], "#c0392b", lw=0.8, alpha=0.7)
ax2.plot(pts[:, 0], pts[:, 1], "o", color="#8e44ad", ms=6,
         label="points $(1,-\\mu,\\mu^2)$")
ax2.plot(P0[0], P0[1], "s", color="#2c6e91", ms=8); ax2.annotate("P (0,0)", P0 + np.array([0.1, 0.12]), fontsize=12, color="#2c6e91")
ax2.plot(Q0[0], Q0[1], "s", color="#c0392b", ms=8); ax2.annotate("Q (1,1)", Q0 + np.array([0.1, 0.12]), fontsize=12, color="#c0392b")
ax2.set_xlim(-0.5, 9.5); ax2.set_ylim(-2.6, 2.6)
ax2.set_aspect("equal"); ax2.grid(True, alpha=0.3)
ax2.set_xlabel("x"); ax2.set_ylabel("y")
ax2.set_title("Steiner conic: two projective pencils from P and Q meet on $y^2=x$")
ax2.legend(loc="upper left", fontsize=10)
fig2.tight_layout()
fig2.savefig("coxeter_fig_steiner_conic.png", dpi=150)
print("saved coxeter_fig_steiner_conic.png")
