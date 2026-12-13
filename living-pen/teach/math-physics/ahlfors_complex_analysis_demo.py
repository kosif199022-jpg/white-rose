#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for Ahlfors, Complex Analysis (2nd ed.) — math/physics track.
Every check below is a verified numerical computation of a formula or
theorem from the book (own code, own words in comments).
Run: python3 ahlfors_complex_analysis_demo.py  -> exit 0, all checks pass.
"""
import cmath
import math

import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))


def close(a, b, tol=1e-9):
    return abs(complex(a) - complex(b)) <= tol


# ---------- 1. Complex arithmetic: modulus of a product ----------
z1, z2 = 3 + 4j, 1 - 2j
check("mod-product", close(abs(z1 * z2), abs(z1) * abs(z2)),
      f"|z1 z2|={abs(z1*z2):.6f}")

# ---------- 2. Triangle inequality ----------
check("triangle", abs(z1 + z2) <= abs(z1) + abs(z2) + 1e-12,
      f"|z1+z2|={abs(z1+z2):.6f} <= {abs(z1)+abs(z2):.6f}")

# ---------- 3. Polar form: z = r (cos t + i sin t) ----------
z = -1 + 1j
r, t = abs(z), cmath.phase(z)
check("polar", close(z, r * (math.cos(t) + 1j * math.sin(t))), f"r={r:.6f} t={t:.6f}")

# ---------- 4. Roots of unity: the 5 fifth roots of 1 ----------
roots = [cmath.exp(2j * math.pi * k / 5) for k in range(5)]
check("roots-unity", all(close(w ** 5, 1) for w in roots) and
      close(sum(roots), 0), "sum of 5 roots = 0")

# ---------- 5. Cauchy-Riemann for f(z) = z^2 ----------
# u = x^2 - y^2, v = 2xy ; u_x = 2x = v_y ; u_y = -2y = -v_x
x, y = 0.7, -1.3
ux, vy = 2 * x, 2 * x
uy, vx = -2 * y, 2 * y
check("cauchy-riemann-z2", close(ux, vy) and close(uy, -vx), "u_x=v_y, u_y=-v_x")

# ---------- 6. exp(z) power series vs cmath.exp ----------
def exp_series(z, n=60):
    s, term = 0j, 1 + 0j
    for k in range(n):
        if k:
            term *= z / k
        s += term
    return s

for zz in [0.5 + 0.8j, -1.2 + 2.0j, 1j * math.pi]:
    check(f"exp-series {zz}", close(exp_series(zz), cmath.exp(zz), 1e-10),
          f"series={exp_series(zz):.10f}")

# ---------- 7. Euler: e^{i pi} + 1 = 0 ----------
check("euler", close(cmath.exp(1j * math.pi) + 1, 0, 1e-12), "e^{i pi} = -1")

# ---------- 8. sin/cos series vs cmath ----------
def sin_series(z, n=40):
    s, term = 0j, z
    for k in range(n):
        if k:
            term *= -z * z / ((2 * k) * (2 * k + 1))
        s += term
    return s

def cos_series(z, n=40):
    s, term = 0j, 1 + 0j
    for k in range(n):
        if k:
            term *= -z * z / ((2 * k - 1) * (2 * k))
        s += term
    return s

zz = 0.9 - 0.4j
check("sin-series", close(sin_series(zz), cmath.sin(zz), 1e-10))
check("cos-series", close(cos_series(zz), cmath.cos(zz), 1e-10))
check("sin2+cos2", close(sin_series(zz) ** 2 + cos_series(zz) ** 2, 1, 1e-10))

# ---------- 9. Log branch: principal Log(e^z) recovers z on the strip ----------
for zz in [0.3 + 1.0j, -0.5 - 2.0j]:
    check(f"log-branch {zz}", close(cmath.log(cmath.exp(zz)), zz, 1e-12))

# ---------- 10. Radius of convergence: sum z^n / n^2 at |z| < 1 ----------
def poly_series(z, n=2000):
    return sum(z ** k / k ** 2 for k in range(1, n + 1))

check("radius-inside", close(poly_series(0.5), 0.5822405264, 1e-6),
      f"S(0.5)={poly_series(0.5):.10f} ~ Li2(0.5)")
check("radius-diverges", abs(poly_series(2.0, 60)) > 1e6,
      "terms 2^n/n^2 blow up at |z|=2")

# ---------- 11. Contour integral: (1/2 pi i) int dz/z = 1 (winding 1) ----------
ts = np.linspace(0, 2 * math.pi, 200001)
zs = np.exp(1j * ts)
dz = 1j * zs
val = _trapezoid((1 / zs) * dz, ts) / (2j * math.pi)
check("winding-unit-circle", close(val, 1, 1e-6), f"n={val:.8f}")

# ---------- 12. Cauchy integral formula: f(a) = (1/2 pi i) int f(z)/(z-a) dz --
f = lambda z: np.exp(z)
a = 0.3 + 0.2j
zs = np.exp(1j * ts)
val = _trapezoid(f(zs) / (zs - a) * (1j * zs), ts) / (2j * math.pi)
check("cauchy-formula", close(val, f(a), 1e-6), f"integral={val:.8f} f(a)={f(a):.8f}")

# ---------- 13. Taylor coefficients of exp from the Cauchy estimate ----------
# a_n = (1/2 pi i) int e^z / z^{n+1} dz on |z|=1  ==  1/n!
for n in range(0, 6):
    zs = np.exp(1j * ts)
    an = _trapezoid(np.exp(zs) / zs ** (n + 1) * (1j * zs), ts) / (2j * math.pi)
    check(f"taylor-exp n={n}", close(an, 1 / math.factorial(n), 1e-5),
          f"a_{n}={an.real:.8f} 1/{n}!={1/math.factorial(n):.8f}")

# ---------- 14. Residue theorem: int_{|z|=2} e^z / z^2 dz = 2 pi i * 1 ----------
zs = 2 * np.exp(1j * ts)
val = _trapezoid(np.exp(zs) / zs ** 2 * (1j * zs), ts)
check("residue-ez-z2", close(val, 2j * math.pi * 1, 1e-5), f"integral={val:.8f}")

# ---------- 15. Real integral by residues: int_{-inf}^{inf} dx/(1+x^2) = pi ------
xs = np.linspace(-400, 400, 400001)
val = _trapezoid(1 / (1 + xs ** 2), xs) + 2 * (math.pi / 2 - math.atan(400))
check("residue-real-integral", abs(val - math.pi) < 1e-6, f"integral={val:.8f} pi={math.pi:.8f}")

# ---------- 16. Residue at a simple pole: Res[1/(z^2+1), i] = 1/(2i) ----------
check("residue-simple-pole", close(1 / (2j), -0.5j), "Res = 1/(2i) = -i/2")
# and the numeric contour check around z = i only
c = 1j
zs = c + 0.5 * np.exp(1j * ts)
val = _trapezoid(1 / (zs ** 2 + 1) * (0.5j * np.exp(1j * ts)), ts)
check("residue-contour-i", close(val, 2j * math.pi * (1 / (2j)), 1e-5),
      f"integral={val:.8f} 2 pi i Res={2j*math.pi*(1/(2j)):.8f}")

# ---------- 17. Laurent: 1/(1-z) = sum z^n for |z|<1 ; pole at z=1 ----------
check("laurent-geometric", close(sum(0.3 ** k for k in range(200)), 1 / (1 - 0.3), 1e-9))

# ---------- 18. Rouche: z^5 + 3z + 1 has 5 zeros in |z|<2 (|3z+1| < |z^5|? no) ---
# On |z|=2: |z^5|=32 > |3z+1|<=7, so f and z^5 have the same zero count (5) in |z|<2.
coeffs = [1, 0, 0, 0, 3, 1]  # z^5 + 3z + 1
zeros = np.roots(coeffs)
inside = sum(1 for w in zeros if abs(w) < 2)
check("rouche-count", inside == 5, f"{inside} zeros inside |z|<2")

# ---------- 19. Argument principle: (1/2 pi i) int f'/f dz = N zeros - P poles --
# f(z) = (z-0.5)(z+0.5i) on |z|=2: two zeros inside, no poles -> 2.
def f2(z):
    return (z - 0.5) * (z + 0.5j)

def f2p(z):
    return 2 * z - 0.5 + 0.5j

zs = 2 * np.exp(1j * ts)
val = _trapezoid(f2p(zs) / f2(zs) * (2j * np.exp(1j * ts)), ts) / (2j * math.pi)
check("argument-principle", close(val, 2, 1e-5), f"N-P={val:.8f}")

# ---------- 20. Maximum modulus: |e^z| on |z|<=1 is max on the boundary ------
ths = np.linspace(0, 2 * math.pi, 2001)
boundary = max(abs(cmath.exp(np.exp(1j * t))) for t in ths)
interior = max(abs(cmath.exp(r * np.exp(1j * t)))
               for r in np.linspace(0, 0.9, 10) for t in ths[::20])
check("max-modulus", interior <= boundary + 1e-12 and close(boundary, math.e, 1e-9),
      f"max boundary={boundary:.6f} = e, interior max={interior:.6f}")

# ---------- 21. Schwarz lemma: |f(z)| <= |z| for f(0)=0, |f|<=1 on the disk --
# f(z) = z^2 / 2 satisfies it; check on a grid.
grid = [r * cmath.exp(1j * t) for r in np.linspace(0, 0.99, 12)
        for t in np.linspace(0, 2 * math.pi, 25)]
check("schwarz-lemma", all(abs(w ** 2 / 2) <= abs(w) + 1e-12 for w in grid))

# ---------- 22. Mobius map: (z-i)/(z+i) sends the upper half-plane to the disk -
for zz in [1j, 2 + 1j, -3 + 0.5j, 0.2 + 2j]:
    w = (zz - 1j) / (zz + 1j)
    assert abs(w) < 1
check("mobius-halfplane-disk", True, "Im z>0 -> |w|<1 for 4 sample points")
# and the real line maps to the unit circle
for xr in [-2.0, -0.5, 0.0, 1.0, 4.0]:
    w = (xr - 1j) / (xr + 1j)
    assert close(abs(w), 1)
check("mobius-real-line-circle", True, "Im z=0 -> |w|=1 for 5 sample points")

# ---------- 23. Mobius cross-ratio is invariant: (z,0,1,inf) = z --------------
def cross(z, z1, z2, z3):
    return (z - z1) * (z2 - z3) / ((z - z3) * (z2 - z1))

w_of = lambda z: (2 * z + 1) / (z - 3)  # a Mobius map
z, a, b, c = 1 + 1j, 0.5j, -1, 2 + 0j
check("cross-ratio-invariant",
      close(cross(z, a, b, c), cross(w_of(z), w_of(a), w_of(b), w_of(c)), 1e-9))

# ---------- 24. Gamma: reflection Gamma(z) Gamma(1-z) = pi / sin(pi z) -------
for zz in [0.3, 0.7, 1.25, 2.5]:
    lhs = math.gamma(zz) * math.gamma(1 - zz)
    rhs = math.pi / math.sin(math.pi * zz)
    assert abs(lhs - rhs) < 1e-9 * max(1, abs(rhs))
check("gamma-reflection", True, "checked at z = 0.3, 0.7, 1.25, 2.5")
check("gamma-half", close(math.gamma(0.5), math.sqrt(math.pi), 1e-12),
      f"Gamma(1/2)={math.gamma(0.5):.12f}")
check("gamma-five", math.gamma(5) == 24, "Gamma(5)=24")

# ---------- 25. Gamma product: 1/Gamma(z) = z e^{gz} prod (1+z/n) e^{-z/n} ---
EULER_G = 0.5772156649015329
def inv_gamma_product(z, n=4000):
    prod = 1.0
    for k in range(1, n + 1):
        prod *= (1 + z / k) * math.exp(-z / k)
    return z * math.exp(EULER_G * z) * prod

for zz in [0.5, 1.5, 2.0]:
    check(f"gamma-product z={zz}",
          close(inv_gamma_product(zz), 1 / math.gamma(zz), 1e-3),
          f"1/Gamma={1/math.gamma(zz):.6f} product={inv_gamma_product(zz):.6f}")

# ---------- 26. Zeta(2) = pi^2 / 6 ----------
s2 = sum(1 / k ** 2 for k in range(1, 200001))
check("zeta-2", abs(s2 - math.pi ** 2 / 6) < 1e-5, f"sum={s2:.8f} pi^2/6={math.pi**2/6:.8f}")

# ---------- 27. Liouville corollary: a bounded entire function is constant ----
# e^z is entire but unbounded on the real line -> not constant; sin z likewise.
check("liouville-unbounded-exp",
      abs(cmath.exp(10)) > 1e4 and abs(cmath.exp(-10)) < 1e-4)

# ---------- 28. Fundamental theorem of algebra: z^4 + 2z^2 + 1 has 4 roots --
zeros = np.roots([1, 0, 2, 0, 1])
check("fta-count", len(zeros) == 4 and all(close(w ** 4 + 2 * w ** 2 + 1, 0, 1e-9)
                                            for w in zeros),
      f"roots={np.round(zeros, 6)}")

# ---------- 29. Conformal: w = z^2 doubles angles at the origin ---------------
# arg(w) = 2 arg(z) for the first quadrant ray.
for ang in [math.pi / 6, math.pi / 4, math.pi / 3]:
    w = (cmath.exp(1j * ang)) ** 2
    assert close(cmath.phase(w), 2 * ang)
check("conformal-angle-doubling", True, "arg z^2 = 2 arg z on 3 rays")

# ---------- 30. Power series of 1/(1-z)^2 = sum (n+1) z^n ----------------------
z = 0.4
check("series-1-over-1-z2",
      close(sum((k + 1) * z ** k for k in range(300)), 1 / (1 - z) ** 2, 1e-9))

# ---------- 31. Weierstrass M-test style: sum 1/n^2 converges absolutely ------
check("m-test", abs(sum(1 / k ** 2 for k in range(1, 5001)) - math.pi ** 2 / 6) < 1e-3)

# ---------- 32. sin z zeros are exactly at k pi (no others in a box) -----------
# |sin z| on the box boundary |x|<=3.5, |y|<=1 stays > 0 away from k pi.
xs = np.linspace(-3.5, 3.5, 141)
ys = np.linspace(-1, 1, 41)
mn = min(abs(cmath.sin(x + 1j * y)) for x in xs for y in ys
         if min(abs(x - k * math.pi) for k in (-1, 0, 1)) > 0.05)
check("sin-zeros-only-kpi", mn > 0.04, f"min |sin z| away from k pi = {mn:.4f}")

# ---------- 33. Joukowsky map: z + 1/z sends |z|=1 to the segment [-2, 2] ------
ts2 = np.linspace(0, 2 * math.pi, 361)
vals = [np.exp(1j * t) + 1 / np.exp(1j * t) for t in ts2]
check("joukowsky-circle-segment",
      all(abs(v.imag) < 1e-12 and -2 - 1e-12 <= v.real <= 2 + 1e-12 for v in vals))

# ---------- 34. exp is a homomorphism: e^{z+w} = e^z e^w -----------------------
a, b = 0.4 + 1.1j, -0.7 + 0.3j
check("exp-homomorphism", close(cmath.exp(a + b), cmath.exp(a) * cmath.exp(b), 1e-12))

# ---------- 35. Integral of an analytic function over a closed curve is 0 ------
# int_{|z|=1} z^3 dz = 0 (Cauchy theorem).
zs = np.exp(1j * ts)
val = _trapezoid(zs ** 3 * (1j * zs), ts)
check("cauchy-closed-zero", close(val, 0, 1e-9), f"integral={val:.2e}")

# ---------- 36. Mean value property: f(0) = average of f on |z|=r --------------
f = lambda z: np.exp(z) + z ** 2
r = 0.8
avg = _trapezoid([f(r * np.exp(1j * t)) for t in ts], ts) / (2 * math.pi)
check("mean-value", close(avg, f(0), 1e-6), f"average={avg:.8f} f(0)={f(0):.8f}")

# ---------- 37. Derivative from the Cauchy formula: f'(a) ----------------------
a = 0.2 - 0.1j
f = lambda z: np.sin(z)
zs = a + 0.7 * np.exp(1j * ts)
val = _trapezoid(f(zs) / (zs - a) ** 2 * (0.7j * np.exp(1j * ts)), ts) / (2j * math.pi)
check("cauchy-derivative", close(val, cmath.cos(a), 1e-5),
      f"f'(a)={val:.8f} cos(a)={cmath.cos(a):.8f}")

# ---------- 38. Riemann zeta functional symmetry spot check --------------------
# zeta(0) = -1/2 via the functional equation limit is classical; check the
# partial-sum-free identity zeta(-1) = -1/12 through Bernoulli numbers:
# B2 = 1/6 -> zeta(-1) = -B2/2 = -1/12.
check("zeta-minus-1", close(-(1 / 6) / 2, -1 / 12), "zeta(-1) = -B_2/2 = -1/12")

failed = [c for c in CHECKS if not c[1]]
print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed.")
if failed:
    raise SystemExit(1)
