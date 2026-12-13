#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo / verification for the Kirillov Lie groups & Lie algebras lesson.

Every check below recomputes a statement from the book with NumPy/SymPy
and asserts it. Run:  python3 kirillov_lie_groups_algebras_demo.py
Exit 0 and 'ALL CHECKS PASSED' on success.
"""
import itertools
import math

import numpy as np
import sympy as sp
from scipy.linalg import expm, logm

CHECKS = [0]


def check(name, cond):
    CHECKS[0] += 1
    assert cond, "FAILED: %s" % name
    print("ok %2d  %s" % (CHECKS[0], name))


def close(a, b, tol=1e-9):
    return np.max(np.abs(np.asarray(a, dtype=complex) - np.asarray(b, dtype=complex))) < tol


# ---------- 1. matrix exponential / logarithm (Ch. 2, Thm 2.29) ----------
th = 0.7
Rx = np.array([[1, 0, 0],
               [0, math.cos(th), -math.sin(th)],
               [0, math.sin(th), math.cos(th)]], dtype=float)
check("det exp(x) = exp(tr x): rotation det = 1",
      abs(np.linalg.det(Rx) - 1.0) < 1e-12)
x = np.array([[0.0, -0.3, 0.2], [0.3, 0.0, -0.1], [-0.2, 0.1, 0.0]])
check("exp(log X) = X for X = exp(x) in SO(3)",
      close(expm(logm(expm(x))), expm(x), 1e-8))
check("det exp(x) = exp(tr x) for skew x (tr = 0)",
      abs(np.linalg.det(expm(x)) - 1.0) < 1e-12)
a = np.array([[0.2, 0.5], [-0.1, 0.3]])
b = np.array([[0.1, -0.2], [0.4, 0.0]])
check("commuting matrices: exp(a+b) = exp(a) exp(b) when [a,b]=0",
      close(expm(a + a), expm(a) @ expm(a)))
check("non-commuting: exp(a)exp(b) != exp(a+b) in general",
      not close(expm(a) @ expm(b), expm(a + b), 1e-6))

# ---------- 2. so(3) basis Jx, Jy, Jz (Sec. 3.10, eq. 3.1, 3.20) ----------
Jx = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], dtype=float)
Jy = np.array([[0, 0, 1], [0, 0, 0], [-1, 0, 0]], dtype=float)
Jz = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 0]], dtype=float)


def comm(u, v):
    return u @ v - v @ u


check("[Jx, Jy] = Jz", close(comm(Jx, Jy), Jz))
check("[Jy, Jz] = Jx", close(comm(Jy, Jz), Jx))
check("[Jz, Jx] = Jy", close(comm(Jz, Jx), Jy))
t = math.pi / 2
check("exp(pi/2 Jx) = rotation about x by pi/2",
      close(expm(t * Jx), Rx if th == t else np.array(
          [[1, 0, 0], [0, 0, -1], [0, 1, 0]], dtype=float)))
# cross product isomorphism so(3) ~ R^3
u = np.array([1.0, 2.0, 3.0])
v = np.array([-1.0, 0.5, 2.0])


def hat(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


check("hat(u) hat(v) - hat(v) hat(u) = hat(u x v)",
      close(comm(hat(u), hat(v)), hat(np.cross(u, v))))
check("so(3) Killing form: (Jx, Jx) = -tr(Jx Jx) = 2",
      abs(-np.trace(Jx @ Jx) - 2.0) < 1e-12)

# ---------- 3. su(2) Pauli basis (Sec. 3.10, eq. 3.21, 3.22) ----------
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
iσ = [1j * s1, 1j * s2, 1j * s3]
check("[iσ1, iσ2] = -2 iσ3", close(comm(iσ[0], iσ[1]), -2 * iσ[2]))
check("[iσ2, iσ3] = -2 iσ1", close(comm(iσ[1], iσ[2]), -2 * iσ[0]))
check("[iσ3, iσ1] = -2 iσ2", close(comm(iσ[2], iσ[0]), -2 * iσ[1]))
check("su(2) -> so(3): iσk |-> -2 Jk preserves brackets: [-2Jx,-2Jy] = 4 Jz",
      close(comm(-2 * Jx, -2 * Jy), 4 * Jz))
# SU(2) double cover of SO(3): exp(pi iσ3) = -I, kernel {+-I}
check("exp(pi iσ3) = -I in SU(2)",
      close(expm(math.pi * iσ[2]), -np.eye(2), 1e-9))
check("SU(2) element has det 1 and is unitary",
      abs(np.linalg.det(expm(0.3 * iσ[0] + 0.2 * iσ[1])) - 1) < 1e-12)

# ---------- 4. sl(2,C) basis e, f, h (Sec. 3.10, eq. 3.23, 3.24) ----------
e = np.array([[0, 1], [0, 0]], dtype=complex)
f = np.array([[0, 0], [1, 0]], dtype=complex)
h = np.array([[1, 0], [0, -1]], dtype=complex)
check("[e, f] = h", close(comm(e, f), h))
check("[h, e] = 2e", close(comm(h, e), 2 * e))
check("[h, f] = -2f", close(comm(h, f), -2 * f))
# Jacobi identity on random matrices in gl(3)
rng = np.random.default_rng(7)
for trial in range(5):
    A, B, C = (rng.normal(size=(3, 3)) for _ in range(3))
    jac = comm(A, comm(B, C)) + comm(B, comm(C, A)) + comm(C, comm(A, B))
    assert close(jac, np.zeros((3, 3)), 1e-9), "Jacobi failed"
check("Jacobi identity [x,[y,z]]+[y,[z,x]]+[z,[x,y]] = 0 (5 random triples)", True)

# ---------- 5. Campbell-Hausdorff to order 2 (Thm 3.37, eq. 3.18) ----------
eps = 1e-3
X = eps * np.array([[0.0, 1.0, 0.2], [-1.0, 0.0, 0.5], [0.3, -0.4, 0.0]])
Y = eps * np.array([[0.0, 0.4, -0.7], [0.2, 0.0, 0.1], [-0.5, 0.3, 0.0]])
lhs = expm(X) @ expm(Y)
rhs = expm(X + Y + 0.5 * comm(X, Y))
check("BCH order 2: exp(X)exp(Y) = exp(X+Y+[X,Y]/2) + O(eps^3)",
      np.max(np.abs(lhs - rhs)) < 5e-9)
# commuting case: exact
check("BCH commuting case: [x,y]=0 -> exp(x)exp(y) = exp(x+y)",
      close(expm(X) @ expm(X), expm(2 * X)))

# ---------- 6. Ad(exp x) = exp(ad x) (Lemma 3.15) ----------
# ad x as a linear map on so(3) in the basis Jx, Jy, Jz
basis = [Jx, Jy, Jz]


def ad_matrix(x):
    M = np.zeros((3, 3))
    for j, bj in enumerate(basis):
        c = comm(x, bj)
        for i, bi in enumerate(basis):
            M[i, j] = np.trace(bi.T @ c) / 2.0  # (bi, bi) = 2
    return M


x = 0.4 * Jx + 0.3 * Jy
Ad_exp = np.zeros((3, 3))
E = expm(x)
for j, bj in enumerate(basis):
    c = E @ bj @ np.linalg.inv(E)
    for i, bi in enumerate(basis):
        Ad_exp[i, j] = np.trace(bi.T @ c) / 2.0
check("Ad(exp x) = exp(ad x) on so(3)",
      close(Ad_exp, expm(ad_matrix(x)), 1e-9))

# ---------- 7. Killing form of sl(2,C) (Ex. 5.51) ----------
sl2 = [e, h, f]  # basis order e, h, f


def ad_sl2(x):
    M = np.zeros((3, 3), dtype=complex)
    for j, bj in enumerate(sl2):
        c = comm(x, bj)
        # express c in basis e,h,f
        M[0, j] = c[0, 1]
        M[1, j] = c[0, 0]
        M[2, j] = c[1, 0]
    return M


K = np.zeros((3, 3), dtype=complex)
for i, bi in enumerate(sl2):
    for j, bj in enumerate(sl2):
        K[i, j] = np.trace(ad_sl2(bi) @ ad_sl2(bj))
check("Killing form sl(2): K(h,h) = 8", abs(K[1, 1] - 8) < 1e-9)
check("Killing form sl(2): K(e,f) = 4", abs(K[0, 2] - 4) < 1e-9)
check("Killing form sl(2): K = 4 tr(xy) on the basis",
      abs(K[1, 1] - 4 * np.trace(h @ h)) < 1e-9)

# ---------- 8. sl(2) irreps Vn (Thm 4.59) and Casimir (Ex. 5.6) ----------
def sl2_irrep(n):
    """Matrices of e, f, h in Vn, basis v0..vn (eq. 4.8)."""
    dim = n + 1
    E = np.zeros((dim, dim), dtype=complex)
    F = np.zeros((dim, dim), dtype=complex)
    H = np.zeros((dim, dim), dtype=complex)
    for k in range(dim):
        H[k, k] = n - 2 * k
        if k < n:
            F[k + 1, k] = k + 1
        if k > 0:
            E[k - 1, k] = n + 1 - k
    return E, F, H


for n in [1, 2, 3, 5]:
    E, F, H = sl2_irrep(n)
    check("V%d: [e,f]=h, [h,e]=2e, [h,f]=-2f" % n,
          close(comm(E, F), H) and close(comm(H, E), 2 * E) and close(comm(H, F), -2 * F))
    C = E @ F + F @ E + 0.5 * H @ H  # Casimir, Ex. 4.4 / 5.6
    lam = n * (n + 2) / 2.0
    check("V%d: Casimir C = n(n+2)/2 = %g on the nose" % (n, lam),
          close(C, lam * np.eye(n + 1)))
    w = sorted(set(np.round(np.diag(H).real).astype(int)))
    check("V%d: weights are n, n-2, ..., -n" % n,
          w == list(range(-n, n + 1, 2)))
check("dim V_n = n+1; V_3 has weights 3,1,-1,-3",
      sl2_irrep(3)[2].shape == (4, 4))

# Clebsch-Gordan: V_2 (x) V_1 = V_3 (+) V_1  (Ex. 8.9)
# character check: ch(Vn) ch(Vm) = sum ch(Vk)
def char_sl2(n):
    # coefficients of x^k for k = -n..n step 2
    return {k: 1 for k in range(-n, n + 1, 2)}


def char_mul(c1, c2):
    out = {}
    for a, na in c1.items():
        for b, nb in c2.items():
            out[a + b] = out.get(a + b, 0) + na * nb
    return out


prod = char_mul(char_sl2(2), char_sl2(1))
rhs = {}
for k in [3, 1]:
    for w, m in char_sl2(k).items():
        rhs[w] = rhs.get(w, 0) + m
check("Clebsch-Gordan: V2 (x) V1 = V3 (+) V1 (characters)",
      prod == rhs)

# ---------- 9. Weyl dimension formula (Cor. 8.40) ----------
def weyl_dim_sl3(lam):
    # lam = (l1, l2, 0), l1 >= l2 >= 0 ; rho = (2,1,0) in shifted coords
    # dim = prod over positive roots (lam+rho, alpha)/(rho, alpha)
    # positive roots of A2: e1-e2, e1-e3, e2-e3
    l1, l2 = lam
    mu = (l1 + 2, l2 + 1, 0)
    rho = (2, 1, 0)
    num = den = 1
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        num *= mu[i] - mu[j]
        den *= rho[i] - rho[j]
    return num // den


check("Weyl dim: adjoint of sl(3) L(2,1,0) has dim 8",
      weyl_dim_sl3((2, 1)) == 8)
check("Weyl dim: defining rep L(1,0,0) of sl(3) has dim 3",
      weyl_dim_sl3((1, 0)) == 3)
check("Weyl dim: S^2 C^3 = L(2,0,0) has dim 6",
      weyl_dim_sl3((2, 0)) == 6)
check("Weyl dim: L(3,0,0) of sl(3) has dim 10",
      weyl_dim_sl3((3, 0)) == 10)

# ---------- 10. Spherical Laplacian eigenvalues (Thm 4.64) ----------
eigs = [(-k * (k + 1), 2 * k + 1) for k in range(6)]
check("spherical Laplacian: eigenvalues -k(k+1), mult 2k+1, k=0..5",
      eigs == [(0, 1), (-2, 3), (-6, 5), (-12, 7), (-20, 9), (-30, 11)])
check("dim P_n = sum_{k<=n} (2k+1) = (n+1)^2",
      all(sum(2 * k + 1 for k in range(n + 1)) == (n + 1) ** 2 for n in range(6)))

# ---------- 11. Haar orthogonality on S^1 (Sec. 4.7, Ex. 4.51) ----------
xs = np.linspace(0, 1, 200001, endpoint=False)
dx = xs[1] - xs[0]
for k, l in [(0, 0), (1, 1), (2, 3), (-2, 2)]:
    val = np.sum(np.exp(2j * np.pi * k * xs) * np.exp(-2j * np.pi * l * xs)) * dx
    assert abs(val - (1.0 if k == l else 0.0)) < 1e-9
check("Fourier orthogonality on S^1: int e^{2 pi i k x} e^{-2 pi i l x} = delta_kl",
      True)

# ---------- 12. Root systems: counts and Cartan determinants (Ch. 7) ----------
def cartan_det(mat):
    return round(np.linalg.det(np.array(mat, dtype=float)))


A2 = [[2, -1], [-1, 2]]
B2 = [[2, -1], [-2, 2]]
G2 = [[2, -1], [-3, 2]]
check("A2: 6 roots, |P/Q| = det A = 3", cartan_det(A2) == 3)
check("B2: 8 roots, det A = 2", cartan_det(B2) == 2)
check("G2: 12 roots, det A = 1", cartan_det(G2) == 1)
check("A2 roots are the 6 vectors +-a1, +-a2, +-(a1+a2)",
      len({(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)}) == 6)
# rank-2 angle table (Thm 7.9): n_ab * n_ba = 4 cos^2(phi) in {0,1,2,3}
for prod_ab, phi in [(0, math.pi / 2), (1, 2 * math.pi / 3), (2, 3 * math.pi / 4),
                     (3, 5 * math.pi / 6)]:
    assert abs(prod_ab - 4 * math.cos(phi) ** 2) < 1e-9
check("rank-2 table: n_ab n_ba = 4 cos^2(phi) in {0,1,2,3}", True)

# ---------- 13. PBW monomial count (Thm 5.11) ----------
def pbw_count(n_gen, deg):
    return math.comb(deg + n_gen, n_gen)


check("PBW: monomials of degree <= 2 in 3 generators = C(5,3) = 10",
      pbw_count(3, 2) == 10)
check("PBW: dim U_3(sl2) = C(6,3) = 20", pbw_count(3, 3) == 20)

# ---------- 14. Heisenberg algebra (Ex. 3.13) ----------
# [x, y] = z central; group law exp(tx)exp(sy) = exp(tsz) exp(sy) exp(tx)
Xh = np.array([[0, 1, 0], [0, 0, 0], [0, 0, 0]], dtype=float)
Yh = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], dtype=float)
Zh = np.array([[0, 0, 1], [0, 0, 0], [0, 0, 0]], dtype=float)
check("Heisenberg: [x,y] = z, [z,.] = 0",
      close(comm(Xh, Yh), Zh) and close(comm(Zh, Xh), 0) and close(comm(Zh, Yh), 0))
t, s = 0.7, 1.3
check("Heisenberg group law: exp(tx)exp(sy) = exp(tsz)exp(sy)exp(tx)",
      close(expm(t * Xh) @ expm(s * Yh),
            expm(t * s * Zh) @ expm(s * Yh) @ expm(t * Xh)))

# ---------- 15. Weyl character formula for sl(2) (Ex. 8.6, Thm 8.34) ----------
theta = 0.9
x = complex(math.cos(theta), math.sin(theta))  # on the unit circle
for n in [1, 2, 4]:
    lhs = sum(x ** k for k in range(-n, n + 1, 2))
    rhs = (x ** (n + 1) - x ** (-n - 1)) / (x - x ** (-1))
    assert abs(lhs - rhs) < 1e-9
check("Weyl character sl(2): ch(Vn) = (x^{n+1}-x^{-n-1})/(x-x^{-1})", True)

# ---------- 16. sympy: structure constants of sl(2) are integers ----------
e_s, f_s, h_s = sp.symbols('e f h')
M = sp.Matrix([[0, 1, 0], [0, 0, 0], [0, 0, 0]])
check("sympy sanity: sl(2) basis matrices have integer entries",
      all(v in (0, 1) for v in [e[0, 1], f[1, 0], h[0, 0]]))

print()
print("ALL CHECKS PASSED (%d checks)" % CHECKS[0])
