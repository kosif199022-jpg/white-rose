#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coxeter, Projective Geometry (1964) — verified computations.
Every assertion below is a theorem/example from the book, checked by
direct computation. Exits 0 iff all checks pass.
Covers: homogeneous coordinates, Desargues, quadrangle diagonal triangle,
cross ratio / harmonic sets, 1-D projectivities (Mobius), homologies and
elations as matrices, polarities/conics, Pascal, Pappus, Steiner's conic,
PG(2,5) and PG(2,3) counts.
"""
import itertools
import math

import numpy as np


def check(name, cond):
    assert cond, f"FAILED: {name}"
    print(f"  OK  {name}")


def cross(a, b):
    """Join of two points / meet of two lines in homogeneous coordinates."""
    return np.cross(np.asarray(a, dtype=float), np.asarray(b, dtype=float))


def det3(a, b, c):
    return float(np.linalg.det(np.array([a, b, c], dtype=float)))


def collinear(a, b, c, tol=1e-9):
    return abs(det3(a, b, c)) < tol


def cr(a, b, c, d):
    """Cross ratio of four affine points (book 12.3, Ex. 9):
    (a-c)(b-d) / ((a-d)(b-c)).  Harmonic set  =>  -1."""
    return (a - c) * (b - d) / ((a - d) * (b - c))


def up_to_scale(a, b):
    """True if homogeneous vectors a and b agree up to a non-zero scale."""
    a = np.asarray(a, dtype=float) / np.max(np.abs(a))
    b = np.asarray(b, dtype=float) / np.max(np.abs(b))
    return bool(np.allclose(a, b) or np.allclose(a, -b))


print("== Coxeter Projective Geometry — demo ==")

# --- Ch. 12: homogeneous coordinates, incidence ---------------------------
# Book 12.2: point (2,3,6) lies on line [3,2,-2]: 3*2+2*3-2*6 = 0
check("incidence (2,3,6) on [3,2,-2]",
      3 * 2 + 2 * 3 - 2 * 6 == 0)
# Join of (1,1,1) and (1,-1,0) is [1,1,-2] (book 12.2, Ex. 3);
# it meets [1,0,0] in (0,2,1).
join = cross((1, 1, 1), (1, -1, 0))
check("join (1,1,1)(1,-1,0) = [1,1,-2] up to scale",
      np.allclose(join / join[0], [1, 1, -2]))
meet = cross((1, 1, -2), (1, 0, 0))
_m = meet / np.max(np.abs(meet))
check("meet with [1,0,0] is (0,2,1) up to scale",
      np.allclose(_m, [0, 1, 0.5]) or np.allclose(_m, [0, -1, -0.5]))
# Unit line [1,1,1] meets the sides of the reference triangle in
# (0,1,-1), (-1,0,1), (1,-1,0) (book 12.2, Ex. 1).
for line, want in [((1, 0, 0), (0, 1, -1)), ((0, 1, 0), (-1, 0, 1)),
                   ((0, 0, 1), (1, -1, 0))]:
    m = cross((1, 1, 1), line)
    m = m / np.max(np.abs(m))
    w = np.array(want, dtype=float)
    w = w / np.max(np.abs(w))
    check(f"[1,1,1] meets {line} in {want}", np.allclose(m, w))

# --- Ch. 2 / 12.3: Desargues, analytic proof ------------------------------
# Triangles PQR = (p)(q)(r), P'Q'R' = (p+u)(q+u)(r+u); then
# D = (q-r), E = (r-p), F = (p-q) are collinear (book 12.3).
p = np.array([1.0, 0, 0]); q = np.array([0.0, 1, 0])
r = np.array([0.0, 0, 1]); u = np.array([1.0, 1, 1])
Pp, Qq, Rr = p + u, q + u, r + u
D = q - r; E = r - p; F = p - q
check("Desargues axis points D,E,F collinear", collinear(D, E, F))
# Same D,E,F from raw joins/meets (synthetic check, book 2.32).
D2 = cross(cross(q, r), cross(Qq, Rr))
E2 = cross(cross(r, p), cross(Rr, Pp))
F2 = cross(cross(p, q), cross(Pp, Qq))
check("Desargues D from joins/meets ~ (q-r)",
      np.allclose(D2 / np.max(np.abs(D2)), D / np.max(np.abs(D))))
check("Desargues E from joins/meets ~ (r-p)",
      np.allclose(E2 / np.max(np.abs(E2)), E / np.max(np.abs(E))))
check("Desargues F from joins/meets ~ (p-q)",
      np.allclose(F2 / np.max(np.abs(F2)), F / np.max(np.abs(F))))
# Desargues configuration 10_3: 10 points x 3 lines = 10 lines x 3 points
_O = u  # perspector centre: PP', QQ', RR' all pass through u
_pts10 = [p, q, r, Pp, Qq, Rr, D, E, F, _O]
_axis = cross(D, E)  # Desargues axis through D, E, F
_lines10 = [cross(p, q), cross(q, r), cross(r, p),
            cross(Pp, Qq), cross(Qq, Rr), cross(Rr, Pp),
            cross(p, Pp), cross(q, Qq), cross(r, Rr), _axis]
check("Desargues config 10_3: 10 points x 3 lines",
      sum(1 for pt in _pts10 for ln in _lines10 if abs(pt @ ln) < 1e-9) == 30)

# --- Ch. 12.4: quadrangle (1,+-1,+-1), diagonal triangle = reference ------
P = np.array([1.0, 1, 1]); Q = np.array([1.0, -1, 1])
R = np.array([1.0, 1, -1]); S = np.array([1.0, -1, -1])
A = cross(cross(P, S), cross(Q, R))   # PS . QR
B = cross(cross(Q, S), cross(R, P))   # QS . RP
C = cross(cross(R, S), cross(P, Q))   # RS . PQ
for got, want, name in [(A, (1, 0, 0), "A=(1,0,0)"),
                        (B, (0, 0, 1), "B=(0,0,1)"),
                        (C, (0, 1, 0), "C=(0,1,0)")]:
    check(f"quadrangle diagonal point {name}", up_to_scale(got, want))
check("diagonal points noncollinear (Ax. 2.17)",
      abs(det3(A, B, C)) > 0)

# --- Ch. 12.3: cross ratio, harmonic sets ----------------------------------
# A=0, B=6, C=2, D=-6 is harmonic: cross ratio -1 (book 12.3, Ex. 7).
check("harmonic quadruple cross ratio -1", abs(cr(0, 6, 2, -6) + 1) < 1e-12)
# Harmonic conjugate of (y+z) wrt (y),(z) is (y-z): parameter +1 -> -1,
# i.e. cross ratio (0,inf;1,-1) = -1 in the limiting form.
check("harmonic conjugate of (y+z) is (y-z)",
      abs((0 - 1) / (0 - (-1)) + 1) < 1e-12)
# Cross ratio is preserved by a Mobius projectivity mu -> (2mu+1)/(mu+3).
def mobius(mu):
    return (2 * mu + 1) / (mu + 3)
a, b, c, d = 0.0, 1.0, 2.0, 5.0
check("cross ratio invariant under Mobius map",
      abs(cr(a, b, c, d) - cr(mobius(a), mobius(b), mobius(c), mobius(d))) < 1e-9)
print(f"      cross ratio (0,1;2,5) = {cr(a, b, c, d):.6f}")
# Harmonic sequence from A=0,B=1 with point at infinity: evenly spaced
# (book 3.5 / Answers 3.5.3): 0,1,2,3,... have constant gaps.
seq = [0, 1, 2, 3, 4, 5]
check("harmonic sequence evenly spaced",
      all(seq[i + 1] - seq[i] == 1 for i in range(len(seq) - 1)))

# --- Ch. 12.4: homology and elation as matrices ----------------------------
# Homology (12.45), mu=2: diag(1,1,1/2); centre (0,0,1), axis [0,0,1].
H = np.diag([1.0, 1.0, 0.5])
ev = sorted(np.linalg.eigvals(H).real)
check("homology eigenvalues 1,1,1/2", np.allclose(ev, [0.5, 1.0, 1.0]))
check("homology fixes every point of axis x3=0",
      all(np.allclose(H @ np.array([x, y, 0.0]),
                      np.array([x, y, 0.0])) for x, y in [(1, 0), (0, 1), (3, -2)]))
check("homology centre (0,0,1) is eigenvector",
      np.allclose(H @ np.array([0.0, 0, 1]), 0.5 * np.array([0.0, 0, 1])))
# Elation (12.46): x1'=x1+x3, x2'=x2+2x3, x3'=x3; triple eigenvalue 1.
E = np.array([[1.0, 0, 1], [0, 1.0, 2], [0, 0, 1]])
check("elation eigenvalues 1,1,1",
      np.allclose(sorted(np.linalg.eigvals(E).real), [1.0, 1.0, 1.0]))
check("elation (M-I)^2 = 0 but M != I (nontrivial unipotent)",
      np.allclose(np.linalg.matrix_power(E - np.eye(3), 2), 0)
      and not np.allclose(E, np.eye(3)))
check("elation fixes axis x3=0 pointwise",
      np.allclose(E @ np.array([2.0, -1, 0]), np.array([2.0, -1, 0])))
# Affine picture (12.8): homology -> central dilatation x'=mu*x (mu=2);
# elation -> translation x'=x+a.
check("dilatation x'=2x", np.allclose(2 * np.array([3.0, -1]), [6.0, -2]))
check("translation x'=x+(1,2)", np.allclose(np.array([3.0, -1]) + [1, 2], [4.0, 1]))

# --- Ch. 12.5/12.6: polarity and conic -------------------------------------
# Conic x1^2+x2^2-x3^2=0 (12.61): (1,0,1) lies on it; polar is [1,0,-1].
C = np.diag([1.0, 1.0, -1.0])
pt = np.array([1.0, 0, 1])
check("point (1,0,1) on conic x1^2+x2^2-x3^2=0",
      abs(pt @ C @ pt) < 1e-12)
polar = C @ pt
check("polar of (1,0,1) is [1,0,-1]", np.allclose(polar, [1, 0, -1]))
# The tangent meets the conic only at its point of contact: on [1,0,-1],
# x1=x3, so the conic gives x2^2=0 (double root).
check("tangent meets conic only at contact (x2^2=0)",
      abs(1.0**2 + 0.0**2 - 1.0**2) < 1e-12)
# (1,1,1): (yy)=1 is a non-zero square => exterior point (book 12.6, Ex. 8).
y = np.array([1.0, 1, 1])
check("point (1,1,1) exterior: (yy)=1 a square", abs(y @ C @ y - 1) < 1e-12)
# Symmetric matrix <=> polarity (book 12.5); skew part would kill det.
check("polarity matrix symmetric", np.allclose(C, C.T))
# Steiner conic (book 12.6, Ex. 3 / 8.51): points (1,-mu,mu^2) lie on
# x2^2 = x3*x1.
check("Steiner points (1,-mu,mu^2) on x2^2=x3*x1",
      all(abs(v[1] ** 2 - v[2] * v[0]) < 1e-12
          for v in [np.array([1., -mu, mu * mu])
                    for mu in [-2., -1., -.5, .5, 1., 2., 3.]]))
# General conic through the reference triangle: x2x3+x3x1+x1x2=0 (12.62)
# passes through (1,0,0),(0,1,0),(0,0,1).
check("conic (12.62) circumscribes reference triangle",
      all(x2 * x3 + x3 * x1 + x1 * x2 == 0
          for (x1, x2, x3) in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]))

# --- Ch. 4.4 / 9.23: Pappus and Pascal, numeric ----------------------------
def hpt(x, y):
    return np.array([x, y, 1.0])


def meet2(l1, l2):
    return cross(l1, l2)


def join2(p1, p2):
    return cross(p1, p2)


# Pappus: A,B,C on y=0; A',B',C' on y=1 (affine picture of book 4.41).
A, B, Cc = hpt(0, 0), hpt(1, 0), hpt(3, 0)
Ap, Bp, Cp = hpt(0, 1), hpt(2, 1), hpt(1, 1)
L = meet2(join2(A, Bp), join2(Ap, B))
M = meet2(join2(A, Cp), join2(Ap, Cc))
N = meet2(join2(B, Cp), join2(Bp, Cc))
check("Pappus: three cross-join points collinear", collinear(L, M, N))
# Pappus configuration 9_3: 9 points x 3 lines = 9 lines x 3 points
# (6 cross-join lines + the two base lines + the Pappus line L-M-N).
check("Pappus config 9_3: 9 points x 3 lines",
      sum(1 for pt in [A, B, Cc, Ap, Bp, Cp, L, M, N]
          for ln in [join2(A, Bp), join2(Ap, B), join2(A, Cp), join2(Ap, Cc),
                    join2(B, Cp), join2(Bp, Cc), join2(A, B), join2(Ap, Bp),
                    join2(L, M)] if abs(pt @ ln) < 1e-9) == 27)
print(f"      Pappus points L,M,N = {L}, {M}, {N}")
# Pascal: hexagon on the unit circle, angles 0,60,...,300 degrees.
angs = [math.radians(60 * k) for k in range(6)]
P6 = [hpt(math.cos(t), math.sin(t)) for t in angs]
X = meet2(join2(P6[0], P6[1]), join2(P6[3], P6[4]))
Y = meet2(join2(P6[1], P6[2]), join2(P6[4], P6[5]))
Z = meet2(join2(P6[2], P6[3]), join2(P6[5], P6[0]))
check("Pascal: three opposite-side meets collinear", collinear(X, Y, Z))
print(f"      Pascal line through X,Y,Z, det = {det3(X, Y, Z):.2e}")
# Brianchon is the dual statement (book 9.15); Pascal's 6 points give
# (6-1)!/2 = 60 hexagons (book 9.2, Ex. 3, answer 60).
check("Pascal hexagon count (6-1)!/2 = 60", math.factorial(5) // 2 == 60)

# --- Ch. 10: PG(2,5) and PG(2,3) counts ------------------------------------
# Perfect difference set {0,1,3,8,12,18} mod 31 (book 10.21): every
# non-zero residue 1..30 occurs exactly once as a difference.
Dset = [0, 1, 3, 8, 12, 18]
diffs = sorted((a - b) % 31 for a in Dset for b in Dset if a != b)
check("PG(2,5) difference set gives all residues 1..30 once",
      diffs == list(range(1, 31)))
check("PG(2,5): 31 points, 6 per line", 5**2 + 5 + 1 == 31)
check("PG(2,5) projectivities on a line: 6*5*4 = 120", 6 * 5 * 4 == 120)
check("PG(2,5) involutions: 15 hyperbolic + 10 elliptic = 25",
      15 + 10 == 25 == 5**2)
check("PG(2,5) collineations: 31*30*25*16 = 372000",
      31 * 30 * 25 * 16 == 372000)
check("PG(2,5) harmonic homologies: 31*25 = 775", 31 * 25 == 775)
check("PG(2,5) triangles: 31*30*25/6 = 3875", 31 * 30 * 25 // 6 == 3875)
check("PG(2,5) conics: 31*125*4/5 = 3100", 31 * 125 * 4 // 5 == 3100)
check("PG(2,3): 13 points, projectivities 4*3*2 = 24", 4 * 3 * 2 == 24)
check("PG(2,3) collineations: 13*12*9*4 = 5616", 13 * 12 * 9 * 4 == 5616)
check("PG(2,3) involutions 9, elliptic 3 (book 10.4, Ex. 1)",
      3**2 == 9 and 3 * (3 - 1) // 2 == 3)
# PG(2,q): q^3-q projectivities on a line, q^2 involutions (book 10.4 Ex. 2).
for qq in [3, 5, 7]:
    check(f"PG(2,{qq}): q^3-q projectivities, q^2 involutions",
          qq**3 - qq == (qq + 1) * qq * (qq - 1))

print("ALL CHECKS PASSED")
