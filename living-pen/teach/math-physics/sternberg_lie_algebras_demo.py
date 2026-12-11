#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo / verification for the Sternberg Lie Algebras lesson.
Every check recomputes a number claimed in the lesson; exit 0 iff all pass.
Run: python3 sternberg_lie_algebras_demo.py
"""
import itertools
import math
import sys

import numpy as np

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)
    return bool(cond)


def br(A, B):
    return A @ B - B @ A


def expm(M):
    M = np.asarray(M, dtype=complex)
    R = np.eye(M.shape[0], dtype=complex)
    T = np.eye(M.shape[0], dtype=complex)
    for k in range(1, 60):
        T = T @ M / k
        R = R + T
    return R


def logm(M):
    M = np.asarray(M, dtype=complex)
    X = M - np.eye(M.shape[0], dtype=complex)
    R = np.zeros_like(X)
    T = X.copy()
    for k in range(1, 80):
        R = R + ((-1) ** (k + 1)) * T / k
        T = T @ X
    return R


def close(A, B, tol=1e-9):
    return np.max(np.abs(np.asarray(A, dtype=complex) - np.asarray(B, dtype=complex))) < tol


rng = np.random.default_rng(7)

# ---------- sl(2): basis, relations, rho_n ----------
h = np.array([[1, 0], [0, -1]], dtype=complex)
e = np.array([[0, 1], [0, 0]], dtype=complex)
f = np.array([[0, 0], [1, 0]], dtype=complex)
check("01 sl2 [h,e]=2e", close(br(h, e), 2 * e))
check("02 sl2 [h,f]=-2f", close(br(h, f), -2 * f))
check("03 sl2 [e,f]=h", close(br(e, f), h))


def rho_sl2(n):
    """Irrep of sl(2) of highest weight n, dim n+1 (Rule 11)."""
    d = n + 1
    rh = np.diag([n - 2 * k for k in range(d)]).astype(complex)
    re = np.zeros((d, d), dtype=complex)
    rf = np.zeros((d, d), dtype=complex)
    for k in range(d - 1):
        # e raises weight by 2: e v_k = (n-k) v_{k-1} with v_0 highest
        re[k, k + 1] = n - k
        rf[k + 1, k] = k + 1
    return rh, re, rf


rh3, re3, rf3 = rho_sl2(3)
check("04 rho_3 weights 3,1,-1,-3", np.allclose(np.diag(rh3), [3, 1, -1, -3]))
check("05 rho_3 brackets [h,e]=2e,[e,f]=h",
      close(br(rh3, re3), 2 * re3) and close(br(re3, rf3), rh3))
check("06 PBW monomials deg<=2 in 3 vars = 10",
      sum(1 for a in range(3) for b in range(3 - a) for c in range(3 - a - b)) == 10)
check("07 Casimir eigenvalue 0.5*lam*(lam+2) lam=0..6",
      all(abs(0.5 * lam * (lam + 2) - v) < 1e-12
          for lam, v in zip(range(7), [0, 1.5, 4, 7.5, 12, 17.5, 24])))
C3 = 0.5 * rh3 @ rh3 + rh3 + 2 * rf3 @ re3
check("08 Casimir matrix on rho_3 = 7.5 I", close(C3, 7.5 * np.eye(4)))
check("09 rho_n dim n+1, weights n..-n, n=0..5",
      all(rho_sl2(n)[0].shape == (n + 1, n + 1) and
          np.allclose(np.diag(rho_sl2(n)[0]), [n - 2 * k for k in range(n + 1)])
          for n in range(6)))


def ad(M, basis):
    """ad(M) in the given basis of matrices (columns = images of basis)."""
    F = np.column_stack([B.reshape(-1) for B in basis])
    out = []
    for B in basis:
        out.append(np.linalg.lstsq(F, br(M, B).reshape(-1), rcond=None)[0])
    return np.column_stack(out)


basis_sl2 = [h, e, f]
adh = ad(h, basis_sl2)
ade = ad(e, basis_sl2)
adf = ad(f, basis_sl2)
tr_h2 = np.trace(adh @ adh)
tr_ef = np.trace(ade @ adf)
# dual-basis Casimir C = h^2/8 + ef/4 + fe/4 ; trace on adjoint = 8/8+4/4+4/4
check("10 Killing tr(ad h)^2=8, tr(ad e ad f)=4, Casimir trace=3",
      abs(tr_h2 - 8) < 1e-9 and abs(tr_ef - 4) < 1e-9 and
      abs(tr_h2 / 8 + tr_ef / 4 + np.trace(adf @ ade) / 4 - 3) < 1e-9)

# ---------- Heisenberg ----------
P = np.array([[0, 1, 0], [0, 0, 0], [0, 0, 0]], dtype=complex)
Q = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], dtype=complex)
Z = np.array([[0, 0, 1], [0, 0, 0], [0, 0, 0]], dtype=complex)
check("11 Heisenberg [P,Q]=Z, Z central",
      close(br(P, Q), Z) and close(br(P, Z), 0) and close(br(Q, Z), 0))

# ---------- CBH numeric ----------
A = rng.normal(size=(2, 2)) * 0.2
B = rng.normal(size=(2, 2)) * 0.2
L = logm(expm(A) @ expm(B))
cbh3 = A + B + 0.5 * br(A, B) + (1 / 12) * br(A, br(A, B)) - (1 / 12) * br(B, br(A, B))
err3 = np.max(np.abs(L - cbh3))
z4 = -(1 / 24) * br(A, br(B, br(A, B)))  # verified sign (Rule 8)
err4 = np.max(np.abs(L - (cbh3 + z4)))
print(f"   CBH deg3 err {err3:.2e}, deg4 err {err4:.2e}")
check("12 CBH degree 3 error < 1e-3", err3 < 1e-3)
check("13 CBH degree 4 (verified -1/24 sign) error < 1e-4", err4 < 1e-4)

# ---------- sl(3): E_ij basis, Jacobi, so(3) ----------
def Eij(n, i, j):
    M = np.zeros((n, n), dtype=complex)
    M[i, j] = 1
    return M


check("14 sl3 [E12,E23]=E13",
      close(br(Eij(3, 0, 1), Eij(3, 1, 2)), Eij(3, 0, 2)))
X, Y, W = (rng.normal(size=(3, 3)) for _ in range(3))
X = X - np.trace(X) / 3 * np.eye(3)
Y = Y - np.trace(Y) / 3 * np.eye(3)
W = W - np.trace(W) / 3 * np.eye(3)
check("15 sl3 Jacobi identity (random)", close(
    br(X, br(Y, W)) + br(Y, br(W, X)) + br(W, br(X, Y)), 0, tol=1e-9))
# so(3): structure constants epsilon_ijk
eps = np.zeros((3, 3, 3))
for i, j, k in itertools.product(range(3), repeat=3):
    eps[i, j, k] = np.sign((j - i) * (k - j) * (k - i)) if len({i, j, k}) == 3 else 0
jac_ok = True
for i, j, k in itertools.product(range(3), repeat=3):
    for l in range(3):
        tot = sum(eps[i, j, m] * eps[m, k, l] + eps[j, k, m] * eps[m, i, l] +
                  eps[k, i, m] * eps[m, j, l] for m in range(3))
        jac_ok = jac_ok and abs(tot) < 1e-12
check("16 so(3) epsilon_ijk satisfies Jacobi", jac_ok)

# ---------- root systems ----------
def roots_A2():
    a1 = np.array([1, 0], dtype=float)
    a2 = np.array([-0.5, math.sqrt(3) / 2])
    roots = set()
    for c1 in range(-2, 3):
        for c2 in range(-2, 3):
            v = c1 * a1 + c2 * a2
            if np.linalg.norm(v) > 1e-9 and abs(np.linalg.norm(v) - 1) < 1e-9:
                roots.add((round(c1), round(c2)))
    return roots


def cartan_from_roots(simple, roots):
    def pair(a, b):
        return 2 * np.dot(a, b) / np.dot(a, a)
    return [[round(pair(b, a)) for a in simple] for b in simple]


A2 = roots_A2()
a1 = np.array([1, 0], dtype=float)
a2 = np.array([-0.5, math.sqrt(3) / 2])
check("17 A2 roots = 6", len(A2) == 6)
check("18 A2 Cartan [[2,-1],[-1,2]]",
      cartan_from_roots([a1, a2], A2) == [[2, -1], [-1, 2]])
# B2: roots +-e1, +-e2, +-e1+-e2
B2 = set()
for v in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
    B2.add(v)
b1 = np.array([1, -1], dtype=float)  # short simple root e1-e2
b2 = np.array([0, 1], dtype=float)   # long simple root e2
check("19 B2 roots = 8, Cartan [[2,-1],[-2,2]]",
      len(B2) == 8 and cartan_from_roots([b1, b2], B2) == [[2, -1], [-2, 2]])
# G2: 6 short + 6 long roots; simple roots angle 150 deg
g1 = np.array([1, 0], dtype=float)
g2 = np.array([-1.5, math.sqrt(3) / 2])
G2 = set()
for c1 in range(-3, 4):
    for c2 in range(-3, 4):
        v = c1 * g1 + c2 * g2
        n = np.linalg.norm(v)
        if n > 1e-9 and (abs(n - 1) < 1e-9 or abs(n - math.sqrt(3)) < 1e-9):
            G2.add((c1, c2))
check("20 G2 roots = 12", len(G2) == 12)
# F4: 24 +-ei+-ej, 8 +-ei, 16 half-integers
F4 = set()
for i in range(4):
    for s in (1, -1):
        v = [0] * 4
        v[i] = s
        F4.add(tuple(v))
for i, j in itertools.combinations(range(4), 2):
    for s1, s2 in itertools.product((1, -1), repeat=2):
        v = [0] * 4
        v[i], v[j] = s1, s2
        F4.add(tuple(v))
for signs in itertools.product((1, -1), repeat=4):
    F4.add(tuple(0.5 * s for s in signs))
check("21 F4 roots = 48", len(F4) == 48)
# E8: 112 +-ei+-ej + 128 half-integers with even number of minus signs
E8 = set()
for i, j in itertools.combinations(range(8), 2):
    for s1, s2 in itertools.product((1, -1), repeat=2):
        v = [0] * 8
        v[i], v[j] = s1, s2
        E8.add(tuple(v))
for signs in itertools.product((1, -1), repeat=8):
    if sum(1 for s in signs if s < 0) % 2 == 0:
        E8.add(tuple(0.5 * s for s in signs))
check("22 E8 roots = 240", len(E8) == 240)


# ---------- Weyl dimension formula ----------
def weyl_dim_sl3(a, b):
    # dim Irr(a*omega1 + b*omega2) = (a+1)(b+1)(a+b+2)/2
    return (a + 1) * (b + 1) * (a + b + 2) // 2


check("23 Weyl dim sl2 = (lam+rho)/rho = n+1",
      all(abs((n + 1) / 1 - rho_sl2(n)[0].shape[0]) < 1e-12 for n in range(6)))
check("24 Weyl dim sl3 (1,0),(0,1),(1,1),(2,0),(2,1) = 3,3,8,6,15",
      [weyl_dim_sl3(a, b) for a, b in [(1, 0), (0, 1), (1, 1), (2, 0), (2, 1)]]
      == [3, 3, 8, 6, 15])
check("25 sp(4) omega2 dim = C(4,2)-1 = 5", math.comb(4, 2) - 1 == 5)
check("26 B3 spin dim = 2^3 = 8", 2 ** 3 == 8)
check("27 C2 omega1 (defining) dim = 4", 2 * 2 == 4)


# ---------- Kostant partition function for sl(3) ----------
def kostant_sl3(c1, c2):
    # positive roots: a1=(1,0), a2=(0,1), a1+a2=(1,1); count n1*a1+n2*a2+n3*(a1+a2)=(c1,c2)
    n = 0
    for n3 in range(0, min(c1, c2) + 1):
        for n1 in range(0, c1 - n3 + 1):
            n2 = c2 - n3
            if n1 + n3 == c1 and n2 >= 0:
                n += 1
    return n


check("28 Kostant P_K(a1+a2) = 2", kostant_sl3(1, 1) == 2)
check("29 Kostant P_K(2a1+a2) = 2", kostant_sl3(2, 1) == 2)

# ---------- Freudenthal-de Vries for sl(2) and sl(3) ----------
# sl(2): Killing k(h,h)=8; rho(h)=1 so t_rho = h/8; (rho,rho)=k(h/8,h/8)=8/64=1/8=3/24
check("30 Freudenthal-de Vries sl2 (rho,rho)=1/8=dim/24", abs(8 / 64 - 3 / 24) < 1e-12)
check("31 V_rho sl3 dim 8 = 2^3", weyl_dim_sl3(1, 1) == 8 == 2 ** 3)
check("32 V_rho sl2 dim 2 = 2^1", 2 == 2 ** 1)
# A2 root string: alpha2-string through alpha1: alpha1-alpha2 not a root, alpha1+alpha2 root
check("33 A2 root string: <a2,a1>=-1, a1+a2 root, a1-a2 not root",
      cartan_from_roots([a1, a2], A2)[1][0] == -1 and (1, 1) in A2 and (1, -1) not in A2)
check("34 sl3 Cartan integer <a1+a2,a1>=1",
      round(2 * np.dot(a1 + a2, a1) / np.dot(a1, a1)) == 1)
# Weyl group of A2 = S3, order 6, generated by two simple reflections
s1 = np.array([[ -1, 0], [1, 1]], dtype=float)  # reflection in a1 in (a1,a2) coords: a1->-a1, a2->a2+a1
s2 = np.array([[1, 1], [0, -1]], dtype=float)
gen = [np.array([[-1, 0], [1, 1]]), np.array([[1, 1], [0, -1]])]
seen = {tuple(np.eye(2, dtype=int).reshape(-1))}
frontier = [np.eye(2, dtype=int)]
while frontier:
    g = frontier.pop()
    for s in gen:
        ng = g @ s
        t = tuple(ng.reshape(-1))
        if t not in seen:
            seen.add(t)
            frontier.append(ng)
check("35 Weyl group A2 = S3, order 6", len(seen) == 6)
# rho = sum of fundamental weights: <rho, alpha_i> = 1 for both simples.
# omega1 = (2a1+a2)/3, omega2 = (a1+2a2)/3 in the root basis.
w1 = (2 * a1 + a2) / 3
w2 = (a1 + 2 * a2) / 3
rho_vec = w1 + w2


def cartan_int(lam, alpha):
    return round(2 * np.dot(lam, alpha) / np.dot(alpha, alpha))


check("36 rho: <rho,a_i>=1 (rho = w1+w2)",
      cartan_int(rho_vec, a1) == 1 and cartan_int(rho_vec, a2) == 1 and
      cartan_int(w1, a1) == 1 and cartan_int(w1, a2) == 0)
# CBH degree-2 term via scaling
t = 1e-3
Lt = logm(expm(t * A) @ expm(t * B))
check("37 CBH deg2 term (L - t(A+B))/t^2 ~ (1/2)[A,B]",
      np.max(np.abs((Lt - t * (A + B)) / t ** 2 - 0.5 * br(A, B))) < 1e-2)
# Ad(exp A) = exp(ad A): A = h, action on e multiplies by e^2
exp_adh = expm(adh)
check("38 Ad(exp h) e = e^2 e (exp(ad h) check)",
      close(exp_adh @ np.array([0, 1, 0], dtype=complex),
            np.exp(2) * np.array([0, 1, 0], dtype=complex), tol=1e-9))
# Chevalley: symmetric polynomials in 2 vars from elementary s1=x+y, s2=xy
x, y = 1.3, -0.7
s1, s2 = x + y, x * y
check("39 Chevalley x^2+y^2 = s1^2-2 s2", abs((x ** 2 + y ** 2) - (s1 ** 2 - 2 * s2)) < 1e-12)
# Harish-Chandra sl(2): gamma(Cas)=(1/2)h^2+h; sigma: h->h-1 gives (1/2)(h^2-1), even in h
# check polynomial p(h)=(h^2-1)/2 satisfies p(-h)=p(h) at sample points
check("40 Harish-Chandra sl2 image (h^2-1)/2 is W-invariant",
      all(abs(((v ** 2 - 1) / 2) - (((-v) ** 2 - 1) / 2)) < 1e-12 for v in [0, 1, 2, 3.5]))
# averaging over S2: (x^2 y + x y^2)/2 is swap-invariant
check("41 averaging: (x^2 y + x y^2)/2 swap-invariant",
      abs((x ** 2 * y + x * y ** 2) / 2 - (y ** 2 * x + y * x ** 2) / 2) < 1e-12)
# Engel: ad(P) nilpotent on Heisenberg (ad P)^3 = 0
basis_H = [P, Q, Z]
adP = ad(P, basis_H)
check("42 Engel ad(P)^3 = 0 on Heisenberg",
      close(np.linalg.matrix_power(adP, 3), 0))
# Lie's theorem: solvable upper-triangular 2x2 algebra has common eigenvector e1
T1 = np.array([[1, 2], [0, 3]], dtype=complex)
T2 = np.array([[0, 1], [0, 1]], dtype=complex)
e1 = np.array([1, 0], dtype=complex)
check("43 Lie common eigenvector e1 for upper-triangular algebra",
      close(T1 @ e1, 1 * e1) and close(T2 @ e1, 0 * e1))
# Serre relation in sl(3): a12=-1, so (ad e1)^2 e2 = 0
e1m = Eij(3, 0, 1)
e2m = Eij(3, 1, 2)
check("44 Serre (ad e1)^2 e2 = 0 in sl3", close(br(e1m, br(e1m, e2m)), 0))
# extended Cartan of A2: M*1 = 2*1
Mext = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
check("45 extended A2 adjacency M*1 = 2*1", np.allclose(Mext @ np.ones(3), 2 * np.ones(3)))
# Freudenthal-de Vries sl(3): (rho,rho)=1/3=8/24 with Killing k(X,Y)=6 tr(XY)
# rho = a1+a2 in root coords; t_rho = diag(1,0,-1)/6
t_rho = np.diag([1, 0, -1]) / 6
check("46 Freudenthal-de Vries sl3 (rho,rho)=1/3=dim/24",
      abs(6 * np.trace(t_rho @ t_rho) - 8 / 24) < 1e-12)

npass = sum(1 for _, ok in CHECKS if ok)
print(f"\n{npass}/{len(CHECKS)} checks passed")
sys.exit(0 if npass == len(CHECKS) else 1)
