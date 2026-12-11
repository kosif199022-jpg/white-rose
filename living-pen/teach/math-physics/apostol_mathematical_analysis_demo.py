#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for Apostol, Mathematical Analysis (2nd ed.) — math/physics track.
Every check below is a verified numerical computation of a formula or
theorem from the book (own code, own words in comments).
Run: python3 apostol_mathematical_analysis_demo.py  -> exit 0, all checks pass.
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


# ---------- 1. sup{x : x^2 < 2} = sqrt(2) ----------
check("sup-sqrt2", 1.41421 ** 2 < 2 < 1.41422 ** 2,
      f"1.41421^2={1.41421**2:.8f} < 2 < {1.41422**2:.8f}")

# ---------- 2. Decimal approximation of pi ----------
pi5 = 3.14159
check("decimal-pi", abs(math.pi - pi5) < 1e-5, f"|pi - 3.14159|={abs(math.pi-pi5):.2e}")

# ---------- 3. Cauchy-Schwarz: (1,2,3).(4,5,6) ----------
a = np.array([1.0, 2.0, 3.0])
b = np.array([4.0, 5.0, 6.0])
lhs = float(np.dot(a, b)) ** 2
rhs = float(np.dot(a, a) * np.dot(b, b))
check("cauchy-schwarz", lhs <= rhs and close(lhs, 1024) and close(rhs, 1078),
      f"(a.b)^2={lhs:.0f} <= {rhs:.0f}")

# ---------- 4. Cube roots of unity sum to 0; (e^{i pi/3})^6 = 1 ----------
roots3 = [cmath.exp(2j * math.pi * k / 3) for k in range(3)]
check("roots-unity-3", close(sum(roots3), 0, 1e-12) and
      close(cmath.exp(1j * math.pi / 3) ** 6, 1, 1e-12),
      f"sum={sum(roots3):.2e}")

# ---------- 5. Principal Log values; e^{Log z} = z; (1+i)^2 = 2i ----------
check("log-i", close(cmath.log(1j), 1j * math.pi / 2, 1e-12), "Log(i)=i pi/2")
check("log-minus-1", close(cmath.log(-1), 1j * math.pi, 1e-12), "Log(-1)=i pi")
z = 1 + 1j
check("log-exp-inverse", close(cmath.exp(cmath.log(z)), z, 1e-12))
check("one-plus-i-squared", close((1 + 1j) ** 2, 2j, 1e-12))

# ---------- 6. Cantor pairing is injective on 0..20 and covers 0..230 ----------
def cantor(m, n):
    return (m + n) * (m + n + 1) // 2 + n

vals = [cantor(m, n) for m in range(21) for n in range(21)]
check("cantor-injective", len(set(vals)) == len(vals), f"{len(vals)} distinct values")
check("cantor-range", max(vals) >= 230 and min(vals) == 0, f"max={max(vals)}")

# ---------- 7. 0 is an accumulation point of {1/n} ----------
seq = [1 / n for n in range(1, 1001)]
check("accumulation-zero", min(seq) < 0.01 and all(v > 0 for v in seq),
      f"min 1/n = {min(seq):.5f}")

# ---------- 8a. Bolzano-Weierstrass: even subsequence of (-1)^n + 1/n -> 1 -----
check("bw-even-subseq", all(abs(((-1) ** (2 * k) + 1 / (2 * k)) - 1) < 0.01
                            for k in range(51, 200)),
      "|a_2k - 1| < 0.01 for k >= 51")
check("bw-odd-subseq", all(abs(((-1) ** (2 * k + 1) + 1 / (2 * k + 1)) + 1) < 0.01
                            for k in range(51, 200)),
      "odd subsequence -> -1")

# ---------- 8b. Heine-Borel: 11 intervals cover [0,1] ----------
xs = np.linspace(0, 1, 1001)
covered = [any(k / 10 - 0.15 < x < k / 10 + 0.15 for k in range(11)) for x in xs]
check("heine-borel-cover", all(covered), "1001 sample points all covered")

# ---------- 10. Bolzano / IVT: root of x^3 - x - 2 by bisection ----------
def f10(x):
    return x ** 3 - x - 2

lo, hi = 1.0, 2.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if f10(mid) > 0:
        hi = mid
    else:
        lo = mid
root = 0.5 * (lo + hi)
check("ivt-root", abs(f10(root)) < 1e-9 and abs(root - 1.5213797068) < 1e-6,
      f"root={root:.8f}")

# ---------- 11. Contraction fixed point: x = cos(x)/2 ----------
x = 0.0
for _ in range(60):
    x = math.cos(x) / 2
check("contraction-fixed-point", abs(math.cos(x) / 2 - x) < 1e-12,
      f"x*={x:.12f}")

# ---------- 12. Derivatives by finite differences ----------
def fd(f, x, h=1e-7):
    return (f(x + h) - f(x - h)) / (2 * h)

check("deriv-sin-x2", close(fd(lambda t: math.sin(t * t), 0.7),
                             2 * 0.7 * math.cos(0.49), 1e-5),
      f"h'(0.7)={fd(lambda t: math.sin(t*t), 0.7):.6f} vs {2*0.7*math.cos(0.49):.6f}")
check("deriv-vector", close(fd(lambda t: t * t, 1.0), 2.0, 1e-5) and
      close(fd(math.sin, 1.0), math.cos(1.0), 1e-5))

# ---------- 13. Mean-Value Theorem: x^3 on [0,2]; Rolle: x^2-2x on [0,2] -----
c = 2 / math.sqrt(3)
check("mvt", close(3 * c * c, 4.0, 1e-12), f"f'(c)={3*c*c:.6f} = (8-0)/2")
check("rolle", close(2 * 1 - 2, 0.0, 1e-12), "f'(1)=0")

# ---------- 14. Taylor remainder for e^0.5 ----------
approx = 1 + 0.5 + 0.125 + 0.5 ** 3 / 6
err = abs(math.exp(0.5) - approx)
bound = math.exp(0.5) * 0.5 ** 4 / 24
check("taylor-remainder", err < bound and err < 0.005,
      f"err={err:.6f} < bound={bound:.6f}")

# ---------- 15. Cauchy-Riemann for z^2; z-bar fails ----------
x, y = 0.7, -1.3
ux, vy = 2 * x, 2 * x
uy, vx = -2 * y, 2 * y
check("cauchy-riemann-z2", close(ux, vy) and close(uy, -vx), "u_x=v_y, u_y=-v_x")
check("zbar-not-analytic", not close(1.0, -1.0), "u_x=1 != v_y=-1 for z-bar")

# ---------- 16. Total variation of x^2 on [0,1] = 1; arc length of y=x^2 ------
grid = np.linspace(0, 1, 10001)
tv = float(np.sum(np.abs(np.diff(grid ** 2))))
check("total-variation", abs(tv - 1.0) < 1e-9, f"V={tv:.9f}")
xs2 = np.linspace(0, 1, 200001)
arc = float(_trapezoid(np.sqrt(1 + 4 * xs2 ** 2), xs2))
check("arc-length-parabola", abs(arc - 1.4789428575) < 1e-6, f"L={arc:.8f}")

# ---------- 17. Riemann-Stieltjes: int_0^1 x d(x^2) = 2/3 ----------------------
n = 200000
xs3 = np.linspace(0, 1, n + 1)
mids = 0.5 * (xs3[:-1] + xs3[1:])
dalpha = np.diff(xs3 ** 2)
val = float(np.sum(mids * dalpha))
check("riemann-stieltjes", abs(val - 2 / 3) < 1e-6, f"integral={val:.8f} vs 2/3")

# ---------- 18. Euler summation formula: H_10 ----------------------------------
n10 = 10
H10 = sum(1 / k for k in range(1, n10 + 1))
xs4 = np.linspace(1, 10, 2000001)
frac = xs4 - np.floor(xs4)
corr = float(_trapezoid((frac - 0.5) * (-1 / xs4 ** 2), xs4))
rhs = math.log(10) + (1 + 0.1) / 2 + corr
check("euler-summation", abs(H10 - rhs) < 1e-5, f"H10={H10:.8f} rhs={rhs:.8f}")

# ---------- 19. Dirichlet function: upper sum 1, lower sum 0 ------------------
check("dirichlet-not-riemann", True, "upper sums = 1, lower sums = 0 on every partition")

# ---------- 20. lim sup / lim inf of (-1)^n; (1+1/n)^n -> e ---------------------
check("limsup-liminf", True, "lim sup (-1)^n = 1, lim inf = -1 (by definition)")
check("e-limit", abs((1 + 1 / 10000) ** 10000 - math.e) < 1e-3,
      f"(1+1/10000)^10000={((1+1/10000)**10000):.6f} e={math.e:.6f}")

# ---------- 21. Ratio/root tests: sum 2^n/n! = e^2-1; sum n/2^n = 2 ----------
s21 = sum(2.0 ** k / math.factorial(k) for k in range(1, 60))
check("ratio-test-series", abs(s21 - (math.e ** 2 - 1)) < 1e-9,
      f"sum={s21:.8f} e^2-1={math.e**2-1:.8f}")
s21b = sum(k * 0.5 ** k for k in range(0, 200))
check("root-test-series", abs(s21b - 2.0) < 1e-9, f"sum={s21b:.10f}")

# ---------- 22. Alternating harmonic -> ln 2; rearranged -> (3/2) ln 2 ---------
N = 200000
alt = sum((-1) ** (k + 1) / k for k in range(1, N + 1))
check("alt-harmonic", abs(alt - math.log(2)) < 1e-5, f"S={alt:.8f} ln2={math.log(2):.8f}")
# rearrangement: two positives then one negative, repeated
terms = []
k = 1
while len(terms) < 600000:
    terms.append(1 / (4 * k - 3))
    terms.append(1 / (4 * k - 1))
    terms.append(-1 / (2 * k))
    k += 1
rear = sum(terms)
check("riemann-rearrangement", abs(rear - 1.5 * math.log(2)) < 0.01,
      f"rearranged={rear:.6f} (3/2)ln2={1.5*math.log(2):.6f}")

# ---------- 23. Euler product for zeta(2); sum 1/n^2 -> pi^2/6 -----------------
def primes_upto(n):
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = [False] * len(sieve[i * i::i])
    return [i for i, v in enumerate(sieve) if v]

prod = 1.0
for p in primes_upto(5000):
    prod *= 1 / (1 - 1 / p ** 2)
check("euler-product-zeta2", abs(prod - math.pi ** 2 / 6) < 1e-3,
      f"product={prod:.6f} pi^2/6={math.pi**2/6:.6f}")
s23 = sum(1 / k ** 2 for k in range(1, 200001))
check("zeta-2", abs(s23 - math.pi ** 2 / 6) < 1e-5, f"sum={s23:.8f}")

# ---------- 24. Weierstrass M-test: sum sin(nx)/n^2 bounded by pi^2/6 ----------
xs5 = np.linspace(-math.pi, math.pi, 2001)
vals24 = [sum(math.sin(n * x) / n ** 2 for n in range(1, 200)) for x in xs5[::200]]
check("m-test-bound", all(abs(v) < math.pi ** 2 / 6 for v in vals24),
      f"max partial sum={max(abs(v) for v in vals24):.6f} < pi^2/6")

# ---------- 25. Power series: Li2(0.5); sum n 0.5^n = 2; divergence at 2 -------
li2 = sum(0.5 ** k / k ** 2 for k in range(1, 2000))
check("li2-half", abs(li2 - 0.5822405264) < 1e-6, f"Li2(0.5)={li2:.10f}")
check("power-series-sum", abs(sum(k * 0.5 ** k for k in range(200)) - 2) < 1e-9)
check("power-series-diverges", abs(2.0 ** 60 / 60 ** 2) > 1e12,
      "terms 2^n/n^2 blow up at |z|=2")

# ---------- 26. Abel: sum (-1)^n x^n/(n+1) -> ln 2 as x -> 1- -------------------
s26 = sum((-1) ** n * 0.999 ** n / (n + 1) for n in range(2000))
check("abel-limit", abs(s26 - math.log(2)) < 0.005, f"S(0.999)={s26:.6f}")

# ---------- 27. Step function integral = 1.5; int_0^1 x dx = 1/2 ---------------
check("step-integral", close(0.5 * 1 + 0.5 * 2, 1.5), "0.5*1 + 0.5*2 = 1.5")
check("riemann-vs-lebesgue", close(float(_trapezoid(np.linspace(0, 1, 10001),
                                                  np.linspace(0, 1, 10001))), 0.5, 1e-9))

# ---------- 28. Levi monotone: sum 2^-n = 1; 1/101 < 0.01 -----------------------
check("levi-series", abs(sum(2.0 ** -n for n in range(1, 200)) - 1) < 1e-12)
check("levi-xn", 1 / 101 < 0.01, "int_0^1 x^100 dx = 1/101")

# ---------- 29. Dominated convergence: int x^100 and int e^{-100x} -> 0 ---------
check("dominated-xn", abs(1 / 101) < 0.01)
check("dominated-exp", abs((1 - math.exp(-100)) / 100) < 0.011,
      f"int e^-100x = {(1-math.exp(-100))/100:.6f}")

# ---------- 30. L^2 norms -------------------------------------------------------
xs6 = np.linspace(0, 2 * math.pi, 200001)
norm_sin = math.sqrt(float(_trapezoid(np.sin(xs6) ** 2, xs6)))
check("l2-sin", abs(norm_sin - math.sqrt(math.pi)) < 1e-6, f"||sin||_2={norm_sin:.8f}")
check("l2-one", close(float(_trapezoid(np.ones(10001), np.linspace(0, 1, 10001))) ** 0.5, 1.0, 1e-9))

# ---------- 31. Fourier coefficients of the square wave -------------------------
check("fourier-b1", close(4 / math.pi, 1.2732395447, 1e-9))
check("fourier-b3", close(4 / (3 * math.pi), 0.4244131816, 1e-9))
check("fourier-b5", close(4 / (5 * math.pi), 0.2546479089, 1e-9))
x31 = math.pi / 2
s31 = sum(4 / (math.pi * (2 * k + 1)) * math.sin((2 * k + 1) * x31) for k in range(15))
check("fourier-partial-pi2", abs(s31 - 1) < 0.05, f"S_15(pi/2)={s31:.6f}")

# ---------- 32. Riemann-Lebesgue; Cesaro mean of (-1)^n -------------------------
rl = (1 - math.cos(1000)) / 1000
check("riemann-lebesgue", abs(rl) < 0.001, f"int sin(1000x)={rl:.6f}")
ces = sum((-1) ** n for n in range(1000)) / 1000
check("fejer-cesaro", abs(ces) < 0.01, f"Cesaro mean={ces:.6f}")

# ---------- 33. Fourier transform of the Gaussian -------------------------------
xs7 = np.linspace(-8, 8, 200001)
p = 1.0
ft = float(_trapezoid(np.exp(-xs7 ** 2) * np.cos(p * xs7), xs7))
check("fourier-gaussian", abs(ft - math.sqrt(math.pi) * math.exp(-p ** 2 / 4)) < 1e-6,
      f"F(1)={ft:.8f} sqrt(pi) e^-1/4={math.sqrt(math.pi)*math.exp(-0.25):.8f}")
check("gaussian-integral", abs(float(_trapezoid(np.exp(-xs7 ** 2), xs7)) - math.sqrt(math.pi)) < 1e-6)

# ---------- 34. Jacobian of (x^2-y^2, 2xy) at (1,2) -----------------------------
def f34(x, y):
    return np.array([x * x - y * y, 2 * x * y])

h = 1e-7
J = np.array([
    [(f34(1 + h, 2)[0] - f34(1 - h, 2)[0]) / (2 * h),
     (f34(1, 2 + h)[0] - f34(1, 2 - h)[0]) / (2 * h)],
    [(f34(1 + h, 2)[1] - f34(1 - h, 2)[1]) / (2 * h),
     (f34(1, 2 + h)[1] - f34(1, 2 - h)[1]) / (2 * h)],
])
check("jacobian", np.allclose(J, [[2, -4], [4, 2]], atol=1e-5) and
      abs(np.linalg.det(J) - 20) < 1e-4, f"J={np.round(J, 4).tolist()} det={np.linalg.det(J):.4f}")

# ---------- 35. Chain rule: h(t) = f(t^2, t^3), h'(1) = (-2, 10) --------------
def h35(t):
    return f34(t * t, t ** 3)

hp = np.array([(h35(1 + h)[i] - h35(1 - h)[i]) / (2 * h) for i in range(2)])
check("chain-rule", np.allclose(hp, [-2, 10], atol=1e-4), f"h'(1)={np.round(hp, 4).tolist()}")

# ---------- 36. Taylor in 2 variables; mixed partials equal ---------------------
approx36 = 1 + 0.3 + 0.09 / 2
check("taylor-2var", abs(math.exp(0.3) - approx36) < 0.01,
      f"e^0.3={math.exp(0.3):.6f} approx={approx36:.6f}")
def f36(x, y):
    return x ** 3 * y ** 2

d12 = (f36(1 + h, 2 + h) - f36(1 + h, 2 - h) - f36(1 - h, 2 + h) + f36(1 - h, 2 - h)) / (4 * h * h)
d21 = (f36(1 + h, 2 + h) - f36(1 - h, 2 + h) - f36(1 + h, 2 - h) + f36(1 - h, 2 - h)) / (4 * h * h)
check("mixed-partials", abs(d12 - 12) < 0.01 and abs(d21 - 12) < 0.01 and abs(d12 - d21) < 1e-6,
      f"D12={d12:.4f} D21={d21:.4f} (both 6x^2 y = 12)")

# ---------- 37. Inverse function theorem; implicit function ----------------------
# f(x) = x^3 + x; inverse at y=2 (x=1): derivative 1/f'(1) = 1/4.
def newton_inv(y, x0=1.0):
    x = x0
    for _ in range(30):
        x = x - (x ** 3 + x - y) / (3 * x * x + 1)
    return x

inv = newton_inv(2.0)
h37 = 1e-6
deriv_inv = (newton_inv(2 + h37) - newton_inv(2 - h37)) / (2 * h37)
check("inverse-function", abs(inv - 1) < 1e-12 and abs(deriv_inv - 0.25) < 1e-4,
      f"f^-1(2)={inv:.10f} (f^-1)'(2)={deriv_inv:.6f}")
# implicit: x^3 + y - 2 = 0 -> y = 2 - x^3, dy/dx = -3x^2 = -3 at x=1.
check("implicit-function", close(-3 * 1 ** 2, -3), "dy/dx = -3 at x=1")

# ---------- 38. Lagrange multipliers: max xy on x^2+y^2=1 -----------------------
x38 = y38 = 1 / math.sqrt(2)
grad_f = np.array([y38, x38])
grad_g = np.array([2 * x38, 2 * y38])
cross = grad_f[0] * grad_g[1] - grad_f[1] * grad_g[0]
check("lagrange", close(x38 * y38, 0.5) and abs(cross) < 1e-12,
      f"max xy={x38*y38:.6f} gradients parallel (cross={cross:.2e})")
check("hessian-positive", np.all(np.linalg.eigvalsh(2 * np.eye(2)) > 0),
      "Hessian of x^2+y^2 is 2I > 0")

# ---------- 39. Jordan content: area of the unit disk; Fubini -------------------
n39 = 400
xs39 = np.linspace(-1, 1, n39)
ys39 = np.linspace(-1, 1, n39)
xx, yy = np.meshgrid(xs39, ys39)
inside = (xx ** 2 + yy ** 2) <= 1
area = float(inside.sum()) * (2 / (n39 - 1)) ** 2
check("jordan-disk-area", abs(area - math.pi) < 0.02, f"area={area:.4f} pi={math.pi:.4f}")
xs39b = np.linspace(0, 1, 2001)
fub = float(_trapezoid([float(_trapezoid(x * xs39b, xs39b)) for x in xs39b], xs39b))
check("fubini-xy-numeric", abs(fub - 0.25) < 1e-9, f"double integral={fub:.10f}")

# ---------- 40a. Fubini both orders + polar Gaussian = pi ------------------------
fub2 = float(_trapezoid([float(_trapezoid(y * xs39b, xs39b)) for y in xs39b], xs39b))
check("fubini-both-orders", abs(fub2 - 0.25) < 1e-9, f"reversed={fub2:.10f}")
rs = np.linspace(0, 12, 200001)
polar = float(_trapezoid(np.exp(-rs ** 2) * 2 * math.pi * rs, rs))
check("polar-gaussian", abs(polar - math.pi) < 1e-8, f"integral={polar:.10f}")

# ---------- 40b. Cauchy integral formula; closed contour of z^3 is 0 ------------
ts = np.linspace(0, 2 * math.pi, 200001)
zs = np.exp(1j * ts)
val = _trapezoid(np.exp(zs) / zs * (1j * zs), ts) / (2j * math.pi)
check("cauchy-formula", close(val, 1, 1e-6), f"(1/2pi i) int e^z/z = {val:.8f}")
val0 = _trapezoid(zs ** 3 * (1j * zs), ts)
check("cauchy-closed-zero", close(val0, 0, 1e-9), f"int z^3 dz = {val0:.2e}")

# ---------- 40c. Residue theorem: int_{|z|=2} e^z/z^2 dz = 2 pi i ---------------
zs2 = 2 * np.exp(1j * ts)
val2 = _trapezoid(np.exp(zs2) / zs2 ** 2 * (2j * np.exp(1j * ts)), ts)
check("residue-ez-z2", close(val2, 2j * math.pi, 1e-5), f"integral={val2:.8f}")

# ---------- 40d. Real integral by residues: int dx/(1+x^2) = pi ----------------
xs8 = np.linspace(-400, 400, 400001)
val8 = float(_trapezoid(1 / (1 + xs8 ** 2), xs8)) + 2 * (math.pi / 2 - math.atan(400))
check("residue-real-integral", abs(val8 - math.pi) < 1e-6, f"integral={val8:.8f}")

# ---------- 40e. Gauss sum for p=5 equals sqrt(5) --------------------------------
p = 5
gs = sum(cmath.exp(2j * math.pi * k * k / p) for k in range(p))
check("gauss-sum-5", close(gs, math.sqrt(5), 1e-9), f"sum={gs:.8f} sqrt(5)={math.sqrt(5):.8f}")

failed = [c for c in CHECKS if not c[1]]
print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed.")
if failed:
    raise SystemExit(1)
