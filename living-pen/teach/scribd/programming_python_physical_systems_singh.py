#!/usr/bin/env python3
"""Verified demos for the Singh lesson (Python 3 rewrites of the book's
Python 2.7 programs, with the book's bugs corrected -- see lesson notes).
Book: M. Shubhakanta Singh, Programming with Python and Its Applications
to Physical Systems, CRC Press 2024. Scribd doc 657663850.
Run: python3 programming_python_physical_systems_singh.py
Every check prints PASS and asserts; exit code 0 means all passed.
Only stdlib + numpy are used (numpy only for the Lorenz check).
"""
import math
import random

PASS = []


def check(name, cond, detail=""):
    assert cond, f"FAIL: {name} {detail}"
    PASS.append(name)
    print(f"PASS {name} {detail}")


# ---------------------------------------------------------------- 1. SHO: Euler vs analytic, energy drift
def sho_euler(k=1.0, m=1.0, x0=0.0, v0=1.0, tmax=10.0, h=0.01):
    x, v, t = x0, v0, 0.0
    xs, ts, es = [], [], []
    while t <= tmax:
        a = -(k * x) / m
        xs.append(x); ts.append(t)
        es.append(0.5 * m * v * v + 0.5 * k * x * x)
        v = v + a * h
        x = x + v * h
        t += h
    return ts, xs, es


def sho_rk4(k=1.0, m=1.0, x0=0.0, v0=1.0, tmax=10.0, h=0.01):
    def acc(x):
        return -(k / m) * x
    x, v, t = x0, v0, 0.0
    xs, es = [], []
    while t <= tmax:
        xs.append(x)
        es.append(0.5 * m * v * v + 0.5 * k * x * x)
        # RK4 on the system x' = v, v' = a(x)
        k1x, k1v = v, acc(x)
        k2x, k2v = v + 0.5 * h * k1v, acc(x + 0.5 * h * k1x)
        k3x, k3v = v + 0.5 * h * k2v, acc(x + 0.5 * h * k2x)
        k4x, k4v = v + h * k3v, acc(x + h * k3x)
        x += h * (k1x + 2 * k2x + 2 * k3x + k4x) / 6.0
        v += h * (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
        t += h
    return xs, es


ts, xs, es = sho_euler()
w0 = 1.0
exact = [math.sin(w0 * t) for t in ts]  # x0=0, v0=1 -> x = sin(t)
err_euler = max(abs(a - b) for a, b in zip(xs, exact))
check("SHO Euler tracks sin(t)", err_euler < 0.05, f"max_err={err_euler:.4f}")
drift_euler = (max(es) - min(es)) / es[0]
check("SHO Euler energy DRIFTS (book's warning)", drift_euler > 0.01,
      f"relative drift={drift_euler:.3f}")
xs4, es4 = sho_rk4()
err_rk4 = max(abs(a - b) for a, b in zip(xs4, exact))
drift_rk4 = (max(es4) - min(es4)) / es4[0]
check("SHO RK4 far more accurate than Euler", err_rk4 < 1e-6,
      f"max_err={err_rk4:.2e}")
check("SHO RK4 energy conserved", drift_rk4 < 1e-6,
      f"relative drift={drift_rk4:.2e}")

# ---------------------------------------------------------------- 2. Damped oscillator regimes
# Book's code has a bug: a = -(k*x)/m - (c*v)  (damping term missing /m).
# Correct: a = -(k*x + c*v)/m


def damped(k=1.0, m=1.0, c=0.5, x0=0.0, v0=1.0, tmax=20.0, h=0.01):
    x, v, t = x0, v0, 0.0
    amp = []
    while t <= tmax:
        a = -(k * x + c * v) / m
        amp.append(abs(x))
        v = v + a * h
        x = x + v * h
        t += h
    return amp


def regime(k, m, c):
    # book: compare c^2/(4m) with k/m
    if c == 0:
        return "undamped"
    if c * c / (4 * m) > k / m:
        return "over-damped"
    if abs(c * c / (4 * m) - k / m) < 1e-12:
        return "critically damped"
    return "under-damped"


check("damping regimes", regime(1, 1, 0) == "undamped"
      and regime(1, 1, 0.5) == "under-damped"
      and regime(1, 1, 2.0) == "critically damped"
      and regime(1, 1, 3.0) == "over-damped")
amp = damped(c=0.5)
check("damped amplitude decays", amp[-1] < 0.05 * max(amp),
      f"final/max={amp[-1] / max(amp):.4f}")
amp0 = damped(c=0.0)
check("undamped amplitude persists", amp0[-1] > 0.9 * max(amp0))

# ---------------------------------------------------------------- 3. Schrodinger shooting (RK4, harmonic oscillator)
# Atomic units: phi'' = -2[E - V(x)] phi, V = x^2/2. Odd parity:
# phi(0)=0, phi'(0)=1. First odd state is n=1, E = 1.5 (book: bracket 1.47-1.48).


def shoot(E, xmax=5.0, h=0.05):
    # xmax=5, NOT 10: outward shooting is unstable -- any tiny error
    # excites the growing mode, so by x=10 even the exact E=1.5 blows
    # up to ~1e13 (the book's own Table 12.1 shows the same 1e17
    # blow-up). The sign flip is read at moderate x, where it is clean.
    def V(x):
        return 0.5 * x * x
    x, phi, dphi = 0.0, 0.0, 1.0
    while x < xmax - 1e-12:
        p1 = -2.0 * (E - V(x)) * phi
        k1 = dphi
        k2 = dphi + 0.5 * h * p1
        p2 = -2.0 * (E - V(x + 0.5 * h)) * (phi + 0.5 * h * k1)
        k3 = dphi + 0.5 * h * p2
        p3 = -2.0 * (E - V(x + 0.5 * h)) * (phi + 0.5 * h * k2)
        k4 = dphi + h * p3
        p4 = -2.0 * (E - V(x + h)) * (phi + h * k3)
        phi += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        dphi += h * (p1 + 2 * p2 + 2 * p3 + p4) / 6.0
        x += h
    return phi


tail_low, tail_high = shoot(1.47), shoot(1.51)
check("shooting: tail flips sign across bracket [1.47, 1.51]",
      tail_low * tail_high < 0, f"phi(5): E=1.47 -> {tail_low:.3g}, "
      f"E=1.51 -> {tail_high:.3g}")
lo, hi = 1.47, 1.51  # bisection on the sign flip
for _ in range(40):
    mid = 0.5 * (lo + hi)
    if shoot(lo) * shoot(mid) <= 0:
        hi = mid
    else:
        lo = mid
E_found = 0.5 * (lo + hi)
check("shooting finds E = 1.5 (n=1 odd state)", abs(E_found - 1.5) < 0.01,
      f"E={E_found:.7f}")
# analytic cross-check: at E=1.5, phi(x) = x*exp(-x^2/2) (phi'(0)=1)
check("shooting matches analytic psi_1 at E=1.5",
      abs(shoot(1.5, xmax=2.0) - 2.0 * math.exp(-2.0)) < 1e-5,
      f"phi(2)={shoot(1.5, xmax=2.0):.6f} vs {2.0 * math.exp(-2.0):.6f}")


def shoot_even(E, xmax=5.0, h=0.02):
    def V(x):
        return 0.5 * x * x
    x, phi, dphi = 0.0, 1.0, 0.0
    while x < xmax - 1e-12:
        p1 = -2.0 * (E - V(x)) * phi
        k1 = dphi
        k2 = dphi + 0.5 * h * p1
        p2 = -2.0 * (E - V(x + 0.5 * h)) * (phi + 0.5 * h * k1)
        k3 = dphi + 0.5 * h * p2
        p3 = -2.0 * (E - V(x + 0.5 * h)) * (phi + 0.5 * h * k2)
        k4 = dphi + h * p3
        p4 = -2.0 * (E - V(x + h)) * (phi + h * k3)
        phi += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        dphi += h * (p1 + 2 * p2 + 2 * p3 + p4) / 6.0
        x += h
    return phi


lo, hi = 0.4, 0.6
for _ in range(40):
    mid = 0.5 * (lo + hi)
    if shoot_even(lo) * shoot_even(mid) <= 0:
        hi = mid
    else:
        lo = mid
check("shooting even parity finds ground state E = 0.5",
      abs(0.5 * (lo + hi) - 0.5) < 0.01, f"E={0.5 * (lo + hi):.7f}")

# ---------------------------------------------------------------- 4. Fractals: Sierpinski chaos game
random.seed(7)
verts = [(20.0, 20.0), (320.0, 20.0), (170.0, 280.0)]
x, y = 180.0, 150.0
pts = []
for _ in range(30000):
    vx, vy = random.choice(verts)
    x, y = 0.5 * (x + vx), 0.5 * (y + vy)
    pts.append((x, y))
# the central inverted triangle (the big hole) must stay empty:
# centroid region: points near (170, 106.7) within radius 20 should be ~absent
hole = [p for p in pts if (p[0] - 170) ** 2 + (p[1] - 106.7) ** 2 < 20 ** 2]
check("Sierpinski chaos game leaves the central hole empty",
      len(hole) < 5, f"points in hole={len(hole)} / 30000")
df = math.log(3) / math.log(2)
check("Sierpinski dimension log3/log2 = 1.585", abs(df - 1.58496) < 1e-4,
      f"df={df:.5f}")

# Barnsley fern (book's affine maps, probabilities 2/15/13/70%)
random.seed(11)
x, y = 0.5, 0.0
fern = []
for _ in range(30000):
    r = random.random()
    if r < 0.02:
        x, y = 0.0, 0.27 * y
    elif r < 0.17:
        x, y = -0.139 * x + 0.263 * y + 0.57, 0.246 * x + 0.224 * y - 0.036
    elif r < 0.30:
        x, y = 0.17 * x - 0.215 * y + 0.408, 0.222 * x + 0.176 * y + 0.0893
    else:
        x, y = 0.781 * x + 0.034 * y + 0.1075, -0.032 * x + 0.739 * y + 0.27
    fern.append((x, y))
xs_f = [p[0] for p in fern]; ys_f = [p[1] for p in fern]
check("Barnsley fern stays in its bounding box",
      -0.2 < min(xs_f) and max(xs_f) < 1.1 and -0.1 <= min(ys_f)
      and max(ys_f) < 1.05,
      f"x:[{min(xs_f):.2f},{max(xs_f):.2f}] y:[{min(ys_f):.2f},{max(ys_f):.2f}]")
check("Barnsley fern is taller than wide (stem + fronds)",
      (max(ys_f) - min(ys_f)) > (max(xs_f) - min(xs_f)),
      f"height={max(ys_f) - min(ys_f):.2f} width={max(xs_f) - min(xs_f):.2f}")

# ---------------------------------------------------------------- 5. RNGs: mid-square (book: seed 6998) and mixed LCG
def mid_square(seed, n):
    out, sd = [], seed
    for _ in range(n):
        sq = sd * sd
        sq //= 100            # chop last two digits
        s = str(sq)
        # chop first two digits; if <=2 digits remain, nothing is left -> 0
        sq = sq % (10 ** (len(s) - 2)) if len(s) > 2 else 0
        out.append(sq / 10000.0)
        sd = sq
    return out


ms = mid_square(6998, 10)
check("mid-square reproduces book output (seed 6998)",
      abs(ms[0] - 0.972) < 1e-9 and abs(ms[1] - 0.4784) < 1e-9
      and abs(ms[3] - 0.6059) < 1e-9,
      f"first 4: {ms[:4]}")
check("mid-square collapses to zero (its fatal flaw)",
      ms[-1] == 0.0 and ms[-2] == 0.0, f"last 2: {ms[-2:]}")


def lcg(seed, a=1317, c=3917, m=713, n=100):
    out, x = [], seed
    for _ in range(n):
        x = (a * x + c) % m
        out.append(x / m)
    return out


lc = lcg(7361)
check("mixed LCG reproduces book output (a=1317,c=3917,m=713,seed=7361)",
      abs(lc[0] - 0.179523141655) < 1e-9
      and abs(lc[1] - 0.925666199158) < 1e-9,
      f"first 2: {lc[:2]}")
check("LCG period cannot exceed m", len(set(lcg(7361, n=713))) <= 713)

# chi-square uniformity test (book 12.6.9), 10 classes, 10000 draws.
# NOTE: the book's toy LCG (m=713) FAILS this test at scale -- its period
# is at most 712, so 10000 draws just cycle the same <=712 values and
# chi2 comes out ~199 (the book's table used only 100 draws, where the
# flaw hides). Use the book's own large magic numbers instead:
# m = 2^31 - 1, a = 16807 (its list, item iii).
draws = lcg(7361, a=16807, c=0, m=2 ** 31 - 1, n=10000)
classes = 10
expected = len(draws) / classes
counts = [0] * classes
for d in draws:
    counts[min(int(d * classes), classes - 1)] += 1
chi2 = sum((o - expected) ** 2 / expected for o in counts)
check("large-m LCG passes chi-square uniformity (chi2 < 16.9, df=9, 95%)",
      chi2 < 16.9, f"chi2={chi2:.2f} counts={counts}")
# and record the toy generator's failure honestly:
toy = lcg(7361, n=10000)
tc = [0] * 10
for d in toy:
    tc[min(int(d * 10), 9)] += 1
toy_chi2 = sum((o - 1000) ** 2 / 1000 for o in tc)
check("toy m=713 LCG FAILS uniformity at 10000 draws (period <= 712)",
      toy_chi2 > 100, f"chi2={toy_chi2:.1f} -- the book's 100-draw table hides this")

# ---------------------------------------------------------------- 6. Monte Carlo pi (book 12.7.4)
random.seed(42)
for N, tol in ((1000, 0.25), (100000, 0.02)):
    m = 0
    for _ in range(N):
        x, y = random.random(), random.random()
        if x * x + y * y <= 1:
            m += 1
    pi_est = 4.0 * m / N
    check(f"Monte Carlo pi N={N}", abs(pi_est - math.pi) < tol,
          f"pi~{pi_est:.4f} (true {math.pi:.4f})")

# ---------------------------------------------------------------- 7. Lorenz RK4 (book 12.8; book's listing has an
# index slip in k2 -- y+k1/2 should be y+l1/2 -- corrected here)
import numpy as np

SIGMA, R, B = 10.0, 28.0, 8.0 / 3.0


def lorenz(state, dt=0.005, steps=20000):
    x, y, z = state
    traj = []
    for _ in range(steps):
        def f(x, y, z):
            return SIGMA * (y - x)
        def g(x, y, z):
            return R * x - y - x * z
        def h(x, y, z):
            return x * y - B * z
        k1, l1, m1 = dt * f(x, y, z), dt * g(x, y, z), dt * h(x, y, z)
        k2, l2, m2 = (dt * f(x + k1 / 2, y + l1 / 2, z + m1 / 2),
                      dt * g(x + k1 / 2, y + l1 / 2, z + m1 / 2),
                      dt * h(x + k1 / 2, y + l1 / 2, z + m1 / 2))
        k3, l3, m3 = (dt * f(x + k2 / 2, y + l2 / 2, z + m2 / 2),
                      dt * g(x + k2 / 2, y + l2 / 2, z + m2 / 2),
                      dt * h(x + k2 / 2, y + l2 / 2, z + m2 / 2))
        k4, l4, m4 = (dt * f(x + k3, y + l3, z + m3),
                      dt * g(x + k3, y + l3, z + m3),
                      dt * h(x + k3, y + l3, z + m3))
        x += (k1 + 2 * k2 + 2 * k3 + k4) / 6
        y += (l1 + 2 * l2 + 2 * l3 + l4) / 6
        z += (m1 + 2 * m2 + 2 * m3 + m4) / 6
        traj.append((x, y, z))
    return traj


tr = lorenz((0.0, 1.0, 0.0))
arr = np.array(tr[500:])  # skip transient
check("Lorenz attractor is bounded", bool(np.all(np.abs(arr) < 60)),
      f"max|x|={np.abs(arr).max():.1f}")
check("Lorenz z stays positive on the attractor", bool((arr[:, 2] > 0).all()),
      f"min z={arr[:, 2].min():.2f}")
tr2 = lorenz((0.0, 1.0 + 1e-8, 0.0))
sep0 = 1e-8
sep_end = math.dist(tr[-1], tr2[-1])
check("Lorenz: nearby trajectories diverge (sensitive dependence)",
      sep_end > 1.0, f"separation 1e-8 -> {sep_end:.2f} after t=100")

# ---------------------------------------------------------------- 8. Book Ch.7: incremental development + Boolean guard
from math import sqrt


def distance(x1, y1, x2, y2):
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def circle_area(xc, yc, xp, yp):
    return math.pi * distance(xc, yc, xp, yp) ** 2


def is_between(x, y, z):
    # every path returns -- the book's first draft returned None for x>y
    if z >= y:
        if y >= x:
            return True
        return False
    return False


check("incremental dev: distance(1,2,4,6)=5",
      abs(distance(1, 2, 4, 6) - 5.0) < 1e-12)
check("composition: circle_area(1,2,4,6)=78.5398...",
      abs(circle_area(1, 2, 4, 6) - 78.5398163397) < 1e-6)
check("Boolean guard: is_between never returns None",
      is_between(12, 3, 6) is False and is_between(2, 3, 16) is True
      and is_between(2, 12, 6) is False)


def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)


check("recursion: factorial(5)=120", factorial(5) == 120)

# logistic map (book exercise 12.1): r=2.8 settles, r=4 is chaotic
def logistic(r, x0=0.2, n=200):
    x = x0
    for _ in range(n):
        x = r * x * (1 - x)
    return x


seq28 = [logistic(2.8, 0.2, n) for n in range(190, 200)]
check("logistic map r=2.8 converges to a fixed point",
      max(seq28) - min(seq28) < 1e-6, f"fixed point~{seq28[-1]:.4f}")
seq4 = [logistic(4.0, 0.2, n) for n in range(190, 200)]
check("logistic map r=4 stays chaotic (no fixed point)",
      max(seq4) - min(seq4) > 0.5, f"range={max(seq4) - min(seq4):.3f}")

print(f"\nALL {len(PASS)} CHECKS PASSED")
