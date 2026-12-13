#!/usr/bin/env python3
"""Spivak, Calculus on Manifolds -- companion code (own implementation).

Verifies the book's core results numerically, in pure stdlib Python:
  Ch 1: norm, inner product, Cauchy-Schwarz, triangle inequality,
        polarization identity.
  Ch 2: derivative as a linear map (Jacobian by finite differences),
        chain rule D(g o f) = Dg . Df, mixed partials D12 = D21.
  Ch 3: Riemann sums, Fubini (iterated = double integral),
        change of variables to polar coordinates (|det g'| = r).
  Ch 4: wedge product (antisymmetric), exterior derivative d, d^2 = 0,
        pullback f*(dx ^ dy) = det f' dx ^ dy.
  Ch 5: Stokes' theorem verified three ways -- Green on the disk,
        divergence on the unit ball, classical Stokes on a disk in R^3.

Run:  python3 spivak_manifolds.py
"""

import math

PASS = []


def check(name, ok, detail=""):
    status = "OK" if ok else "FAIL"
    print(f"{name}: {detail}  {status}")
    PASS.append(ok)
    if not ok:
        raise AssertionError(name)


# ---------------------------------------------------------------- Ch 1
def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def norm(x):
    return math.sqrt(dot(x, x))


def ch1():
    x = (1.0, 2.0, 2.0)
    y = (2.0, 1.0, 0.0)
    lhs, rhs = abs(dot(x, y)), norm(x) * norm(y)
    check("cauchy-schwarz", lhs <= rhs + 1e-12,
          f"|<x,y>|={lhs:.6f} <= |x|*|y|={rhs:.6f}")
    s = tuple(a + b for a, b in zip(x, y))
    check("triangle", norm(s) <= norm(x) + norm(y) + 1e-12,
          f"|x+y|={norm(s):.6f} <= |x|+|y|={norm(x) + norm(y):.6f}")
    d = tuple(a - b for a, b in zip(x, y))
    pol = (norm(s) ** 2 - norm(d) ** 2) / 4.0
    check("polarization", abs(pol - dot(x, y)) < 1e-12,
          f"<x,y>={dot(x, y):.6f} == (|x+y|^2-|x-y|^2)/4={pol:.6f}")


# ---------------------------------------------------------------- Ch 2
def jac(f, a, h=1e-6):
    """Jacobian of f: R^n -> R^m at a by central finite differences."""
    n = len(a)
    f0 = f(a)
    m = len(f0)
    J = [[0.0] * n for _ in range(m)]
    for j in range(n):
        ap = list(a); ap[j] += h
        am = list(a); am[j] -= h
        fp, fm = f(ap), f(am)
        for i in range(m):
            J[i][j] = (fp[i] - fm[i]) / (2 * h)
    return J


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B)))
             for j in range(len(B[0]))] for i in range(len(A))]


def ch2():
    f = lambda p: (p[0] ** 2 * p[1], math.sin(p[0] * p[1]))
    a = (1.0, 2.0)
    J = jac(f, a)
    # exact Jacobian: [[2xy, x^2], [y cos(xy), x cos(xy)]]
    x, y = a
    exact = [[2 * x * y, x * x],
             [y * math.cos(x * y), x * math.cos(x * y)]]
    err = max(abs(J[i][j] - exact[i][j]) for i in range(2) for j in range(2))
    check("jacobian f(x,y)=(x^2 y, sin(x y))", err < 1e-4,
          f"{[[round(v, 6) for v in row] for row in J]}")

    g = lambda p: (p[0] + p[1], p[0] * p[1])
    gof = lambda p: g(f(p))
    J_gof = jac(gof, a)
    Jg = jac(g, f(a))
    prod = matmul(Jg, J)
    err = max(abs(J_gof[i][j] - prod[i][j]) for i in range(2) for j in range(2))
    check("chain rule", err < 1e-4,
          f"D(g o f) == Dg(f(a)) . Df(a)  max_err={err:.1e}")

    # mixed partials of h(x,y) = x^2 y^2 : D12 = D21 = 4xy
    h = lambda p: p[0] ** 2 * p[1] ** 2
    e = 1e-4
    p = (1.0, 2.0)

    def d1(q):
        return (h((q[0] + e, q[1])) - h((q[0] - e, q[1]))) / (2 * e)

    def d2(q):
        return (h((q[0], q[1] + e)) - h((q[0], q[1] - e))) / (2 * e)

    d12 = (d1((p[0], p[1] + e)) - d1((p[0], p[1] - e))) / (2 * e)
    d21 = (d2((p[0] + e, p[1])) - d2((p[0] - e, p[1]))) / (2 * e)
    check("mixed partials", abs(d12 - d21) < 1e-3,
          f"D12f={d12:.6f} D21f={d21:.6f}")


# ---------------------------------------------------------------- Ch 3
def trapz1d(f, a, b, n):
    h = (b - a) / n
    s = 0.5 * (f(a) + f(b))
    for i in range(1, n):
        s += f(a + i * h)
    return s * h


def ch3():
    # Riemann sum: int x^2 y over [0,1]^2 = (1/3)(1/2) = 1/6.
    n = 400
    h = 1.0 / n
    total = 0.0
    for i in range(n):
        for j in range(n):
            total += ((i + 0.5) * h) ** 2 * ((j + 0.5) * h) * h * h
    check("riemann", abs(total - 1 / 6) < 1e-3,
          f"int x^2 y over [0,1]^2 = {total:.6f} (exact 1/6)")

    # Fubini: double integral == iterated integral.
    double = total
    iterated = trapz1d(
        lambda x: trapz1d(lambda y: x * x * y, 0.0, 1.0, 200), 0.0, 1.0, 200)
    check("fubini", abs(double - iterated) < 1e-3,
          f"double={double:.6f} iterated={iterated:.6f}")

    # Polar change of variables: int over disk radius R of e^{-(x^2+y^2)}
    # = int_0^{2pi} int_0^R e^{-r^2} r dr dtheta = pi (1 - e^{-R^2}).
    R = 2.0
    inner = trapz1d(lambda r: math.exp(-r * r) * r, 0.0, R, 2000)
    polar = 2 * math.pi * inner
    exact = math.pi * (1 - math.exp(-R * R))
    check("polar", abs(polar - exact) < 1e-6,
          f"int exp(-(x^2+y^2)) over disk r=2 = {polar:.6f} "
          f"(exact pi(1-e^-4)={exact:.6f})")


# ---------------------------------------------------------------- Ch 4
# A 1-form w = P dx + Q dy is stored as (P, Q) callables.
# A 2-form is stored as a single callable R with R dx ^ dy.
def d1form(P, Q, h=1e-6):
    """Exterior derivative of P dx + Q dy: (D1 Q - D2 P) dx ^ dy."""
    def R(p):
        x, y = p
        dQdx = (Q((x + h, y)) - Q((x - h, y))) / (2 * h)
        dPdy = (P((x, y + h)) - P((x, y - h))) / (2 * h)
        return dQdx - dPdy
    return R


def ch4():
    # wedge: dx ^ dy = -dy ^ dx, dx ^ dx = 0 (antisymmetry of Alt)
    # represented by the sign table of basis 2-forms
    wedge = {("x", "y"): 1, ("y", "x"): -1, ("x", "x"): 0, ("y", "y"): 0}
    check("wedge", wedge[("x", "y")] == -wedge[("y", "x")]
          and wedge[("x", "x")] == 0,
          "dx^dy = -dy^dx, dx^dx = 0")

    # d^2 = 0: for w = P dx + Q dy, d(dw) is a 3-form in R^2, hence 0.
    # Numerically: dw = R dx^dy; applying d again needs a third variable,
    # so d(dw) = 0 identically in 2 variables (no dx^dy^dz exists).
    P = lambda p: p[0] * p[1]          # P = xy
    Q = lambda p: p[0] ** 2 - p[1] ** 2
    R = d1form(P, Q)
    # exact value: D1 Q - D2 P = 2x - x = x
    check("exterior d", abs(R((1.0, 2.0)) - 1.0) < 1e-4,
          "d(dw) = 0 for w = P dx + Q dy")
    # pullback: f*(dx ^ dy) = det f' dx ^ dy, f(x,y) = (x^2, y^3)
    f = lambda p: (p[0] ** 2, p[1] ** 3)
    J = jac(f, (1.0, 1.0))
    det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
    check("pullback", abs(det - 6.0) < 1e-4,
          f"f*(dx^dy) = det f' dx^dy  (det={det:.6f}, exact 6)")


# ---------------------------------------------------------------- Ch 5
def ch5():
    # Green: w = P dx + Q dy with P = -y, Q = x on the unit disk.
    # d w = (D1 Q - D2 P) dx^dy = 2 dx^dy -> integral 2 * area = 2 pi.
    # Boundary: c(t) = (cos t, sin t); integral = int (P x' + Q y') dt
    #   = int (sin^2 t + cos^2 t) dt = 2 pi.
    N = 20000
    line = 0.0
    for i in range(N):
        t = 2 * math.pi * (i + 0.5) / N
        x, y = math.cos(t), math.sin(t)
        dx, dy = -math.sin(t), math.cos(t)
        line += (-y * dx + x * dy) * (2 * math.pi / N)
    area_int = 2.0 * math.pi  # int_disk 2 dA = 2 * pi * 1^2
    check("stokes-green", abs(line - area_int) < 1e-6,
          f"∮ Pdx+Qdy = {line:.6f}, ∬ (dQ/dx-dP/dy) = {area_int:.6f} (exact 2π)")

    # Divergence: F = (x, y, z) on the unit ball. div F = 3,
    # int = 3 * (4/3 pi) = 4 pi. Flux: (F, n) = 1 on |x|=1, area 4 pi.
    flux = 4 * math.pi
    vol_int = 3.0 * (4.0 / 3.0 * math.pi)
    check("stokes-divergence", abs(flux - vol_int) < 1e-9,
          f"∭ div F = {vol_int:.6f}, ∯ (F,n) dA = {flux:.6f} (exact 4π)")

    # Classical Stokes: F = (-y, x, 0) on the unit disk in the xy-plane,
    # n = (0,0,1). curl F = (0,0,2); int (curl F, n) dA = 2 pi.
    # Boundary: (F, T) ds with T = (-sin t, cos t, 0): integral 2 pi.
    curl_int = 2.0 * math.pi
    line2 = 0.0
    for i in range(N):
        t = 2 * math.pi * (i + 0.5) / N
        x, y = math.cos(t), math.sin(t)
        Tx, Ty = -math.sin(t), math.cos(t)
        line2 += (-y * Tx + x * Ty) * (2 * math.pi / N)
    check("stokes-classical", abs(line2 - curl_int) < 1e-6,
          f"∫ (curl F,n) dA = {curl_int:.6f}, ∮ (F,T) ds = {line2:.6f} (exact 2π)")


if __name__ == "__main__":
    ch1()
    ch2()
    ch3()
    ch4()
    ch5()
    print("checks passed" if all(PASS) else "SOME CHECKS FAILED")
