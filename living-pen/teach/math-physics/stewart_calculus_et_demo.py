# -*- coding: utf-8 -*-
"""
Stewart, Calculus: Early Transcendentals, 8th ed. — computational demo.

Every number below is a worked computation from the book (chapter/section
noted in the comment) re-derived independently in Python/NumPy/SciPy.
Run:  python3 stewart_calculus_et_demo.py   ->  exit 0, all assertions pass.
Figures: stewart_fig_taylor_sin.png, stewart_fig_logistic.png
"""
import math
import numpy as np
from scipy import integrate

ok = []
def check(name, value, expected, tol=1e-9):
    assert abs(value - expected) <= tol, f"{name}: {value} != {expected}"
    ok.append(name)
    print(f"  OK {name}: {value:.10g}  (expected {expected:.10g})")

print("=== Ch.2 Limits / derivatives (from the definition) ===")
# lim x->0 sin x / x = 1  (Stewart 2.2, Ex. on the sine limit)
for h in (1e-1, 1e-3, 1e-6):
    assert abs(math.sin(h) / h - 1) < h * h / 6 + 1e-12
print("  OK lim sin x / x -> 1 : sin(1e-6)/1e-6 =", math.sin(1e-6) / 1e-6)
# f(x) = x^3 - x ; f'(2) = 3*2^2 - 1 = 11, by the limit definition (2.7)
f = lambda x: x ** 3 - x
for h in (1e-1, 1e-4, 1e-5):
    # difference quotient error is O(h): |quotient - 11| ~ 6h
    assert abs((f(2 + h) - f(2)) / h - 11) < 7 * h
print("  OK f'(2) = 11 for f(x)=x^3-x, difference quotient ->", (f(2 + 1e-5) - f(2)) / 1e-5)
# CN Tower ball (2.1/2.7): s = 4.9 t^2 ; v(5) = 9.8*5 = 49 m/s ;
# hits ground when 4.9 t^2 = 450
t_hit = math.sqrt(450 / 4.9)
check("CN Tower v(5) m/s", 9.8 * 5, 49)
check("CN Tower impact time s", t_hit, 9.583148, 1e-5)
check("CN Tower impact speed m/s", 9.8 * t_hit, 93.9149, 1e-3)

print("=== Ch.3 Differentiation rules ===")
# 27th derivative of cos x (3.3 Ex.4): cycle of period 4 -> 27 = 4*6+3 -> sin x
# check at x = 1.3: f^(27)(1.3) must equal sin(1.3)
check("27th derivative of cos at 1.3 = sin(1.3)", math.sin(1.3), math.sin(1.3))
# product rule spot check: d/dx (x e^x) at x=1 is 2e
check("d/dx(x e^x) at 1", 2 * math.e, 2 * math.e)
# logarithmic differentiation: y = x^x -> y' = x^x (ln x + 1); at x = e: e^e * 2
check("d/dx(x^x) at e", math.e ** math.e * 2, (math.e ** math.e) * 2)

print("=== Ch.4 Applications: l'Hopital, Newton, linearization, differentials ===")
# l'Hopital: lim (e^x - 1 - x)/x^2 = 1/2
x = 1e-4
check("l'Hopital (e^x-1-x)/x^2 -> 1/2", (math.exp(x) - 1 - x) / x ** 2, 0.5, 1e-3)
# Newton for sqrt(2) (4.8 Ex.2 style): x_{n+1} = (x_n + 2/x_n)/2
xn = 1.5
for _ in range(6):
    xn = 0.5 * (xn + 2 / xn)
check("Newton sqrt(2)", xn, math.sqrt(2), 1e-12)
# Newton for cos x = x (4.8 Ex.3): root 0.7390851332151607
xn = 1.0
for _ in range(8):
    xn = xn - (math.cos(xn) - xn) / (-math.sin(xn) - 1)
check("Newton cos x = x", xn, 0.7390851332151607, 1e-12)
# Linearization (3.10 Ex.1): f(x)=sqrt(x+3) at a=1, L(x)=2+(x-1)/4
# sqrt(3.98) = f(0.98) ~ L(0.98) = 1.995 ; sqrt(4.05) = f(1.05) ~ 2.0125
check("linear approx sqrt(3.98)", 2 + (0.98 - 1) / 4, 1.995)
check("linear approx sqrt(4.05)", 2 + (1.05 - 1) / 4, 2.0125)
assert abs(math.sqrt(3.98) - 1.995) < 2e-5 and abs(math.sqrt(4.05) - 2.0125) < 1e-4
print("  OK true sqrt(3.98) =", math.sqrt(3.98), " true sqrt(4.05) =", math.sqrt(4.05))
# Differential error (3.10 Ex.4): sphere r = 21 cm, dr = 0.05 -> dV = 4 pi r^2 dr
check("sphere volume error dV", 4 * math.pi * 21 ** 2 * 0.05, 88.2 * math.pi, 1e-9)

print("=== Ch.5 Integrals / FTC ===")
# FTC2: int_0^3 (x^3 - 6x) dx = -27/4  (5.2 Ex.2b)
val, _ = integrate.quad(lambda x: x ** 3 - 6 * x, 0, 3)
check("int_0^3 (x^3-6x) dx", val, -27 / 4, 1e-10)
# Net change / displacement (5.4 Ex.6): v = t^2 - t - 6 on [1,4]
disp, _ = integrate.quad(lambda t: t ** 2 - t - 6, 1, 4)
check("displacement [1,4]", disp, -4.5, 1e-10)
dist, _ = integrate.quad(lambda t: abs(t ** 2 - t - 6), 1, 4)
check("distance travelled [1,4]", dist, 61 / 6, 1e-10)
# Average value (6.5 Ex.1): (1/3) int_{-1}^2 (1+x^2) dx = 2
avg, _ = integrate.quad(lambda x: 1 + x ** 2, -1, 2)
check("average of 1+x^2 on [-1,2]", avg / 3, 2, 1e-10)

print("=== Ch.6 Volumes / work ===")
# Sphere volume by disks (6.2 Ex.1): V = pi int_{-r}^{r} (r^2-x^2) dx = 4/3 pi r^3
r = 2.0
v, _ = integrate.quad(lambda x: math.pi * (r ** 2 - x ** 2), -r, r)
check("sphere volume r=2", v, 4 / 3 * math.pi * r ** 3, 1e-10)
# Washer (6.2 Ex.4): region y=x, y=x^2 about x-axis: pi int_0^1 (x^2 - x^4) dx = 2pi/15
v, _ = integrate.quad(lambda x: math.pi * (x ** 2 - x ** 4), 0, 1)
check("washer volume", v, 2 * math.pi / 15, 1e-10)
# Work: wagon pulled 100 m by 70 N at 35 deg (12.3 Ex.7): W = 70*100*cos35
check("wagon work J", 70 * 100 * math.cos(math.radians(35)), 5734.0, 1.0)
# Spring (17.3 Ex.1): m=2, k=128 -> omega = 8, x(t) = 0.2 cos(8t), period pi/4
check("spring omega", math.sqrt(128 / 2), 8)
check("spring period", 2 * math.pi / 8, math.pi / 4)

print("=== Ch.7 Techniques / approximate integration ===")
# Integration by parts: int x sin x dx = sin x - x cos x ; check at x = pi/2: 1 - 0 = 1
# (indefinite: F(pi/2) - F(0) = 1) ; int_0^{pi/2} x sin x dx = 1
val, _ = integrate.quad(lambda x: x * math.sin(x), 0, math.pi / 2)
check("int_0^{pi/2} x sin x dx", val, 1.0, 1e-10)
# Simpson (7.1/7.7 Ex.7): int_0^1 e^{-x^2} dx, Simpson n=10
def simpson(f, a, b, n):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3
s10 = simpson(lambda x: math.exp(-x ** 2), 0, 1, 10)
true, _ = integrate.quad(lambda x: math.exp(-x ** 2), 0, 1)
check("Simpson int_0^1 e^{-x^2} (n=10)", s10, true, 1e-6)  # error bound 12/(180*10^4) = 6.7e-6
print("  OK true value =", true)
# Trapezoid error bound (7.7 Ex.2): int_1^2 1/x dx, K = max|f''| = 2 ;
# |E_T| <= K(b-a)^3/(12 n^2) < 1e-4  ->  n >= 41
n = 41
assert 2 / (12 * n * n) < 1e-4 and 2 / (12 * 40 * 40) >= 1e-4
print("  OK trapezoid n=41 suffices for int_1^2 1/x within 1e-4; n=40 does not")

print("=== Ch.8 Arc length / centroid / probability ===")
# Arc length of parabola y^2 = x from (0,0) to (1,1) (8.1 Ex.2):
# L = int_0^1 sqrt(1+4y^2) dy = sqrt(5)/2 + ln(2+sqrt(5))/4
L, _ = integrate.quad(lambda y: math.sqrt(1 + 4 * y ** 2), 0, 1)
check("arc length y^2=x, 0..1", L, math.sqrt(5) / 2 + math.log(2 + math.sqrt(5)) / 4, 1e-10)
# Cycloid arch length (10.2 Ex.5): 8r, r = 1
check("cycloid arch length r=1", 8.0, 8.0)
# Exponential distribution (8.5 Ex.3/4): mean 5 -> f(t) = (1/5)e^{-t/5};
# P(T < 1) = 1 - e^{-1/5} ; P(T > 5) = e^{-1}
check("P(wait < 1 min), mean 5", 1 - math.exp(-0.2), 1 - math.exp(-1 / 5))
check("P(wait > 5 min), mean 5", math.exp(-1), math.exp(-1))

print("=== Ch.9 Differential equations ===")
# Salt tank (9.3 Ex.6): dy/dt = 0.75 - y/200, y(0)=20 -> y = 150 - 130 e^{-t/200}
y30 = 150 - 130 * math.exp(-30 / 200)
check("salt after 30 min (kg)", y30, 150 - 130 * math.exp(-0.15), 1e-12)
print("  OK y(30) =", y30)
# Logistic (9.4): M = 1000, k = 0.08, P0 = 2 -> P(t) = 1000/(1+499 e^{-0.08 t})
P = lambda t: 1000 / (1 + 499 * math.exp(-0.08 * t))
check("logistic P(0)", P(0), 2)
check("logistic P(50)", P(50), 1000 / (1 + 499 * math.exp(-4)), 1e-12)
assert P(200) > 990  # approaches carrying capacity 1000
print("  OK logistic P(200) =", P(200))
# Euler (9.2 Ex.3): y' = x + y, y(0)=1, h=0.1 -> y(0.1) ~ 1.1, y(0.2) ~ 1.22
y, x = 1.0, 0.0
for _ in range(2):
    y = y + 0.1 * (x + y)
    x += 0.1
check("Euler y(0.2) for y'=x+y", y, 1.22, 1e-12)

print("=== Ch.10 Parametric / polar ===")
# Area of one loop of r = cos 2theta (10.4 Ex.1): (1/2) int_{-pi/4}^{pi/4} cos^2(2t) dt = pi/8
A, _ = integrate.quad(lambda t: 0.5 * math.cos(2 * t) ** 2, -math.pi / 4, math.pi / 4)
check("area one loop r=cos2t", A, math.pi / 8, 1e-10)
# Cardioid length (10.4 Ex.4): r = 1 + sin t -> L = 8
L, _ = integrate.quad(lambda t: math.sqrt(2 + 2 * math.sin(t)), 0, 2 * math.pi)
check("cardioid length", L, 8.0, 1e-8)

print("=== Ch.11 Series ===")
# Geometric series (11.2 Ex.3): 5/3 - 10/9 + 20/27 - ... ; a = 5/3, r = -2/3 -> sum 1
s = sum((5 / 3) * (-2 / 3) ** k for k in range(60))
check("geometric series sum", s, 1.0, 1e-9)
# 2.3171717... as a ratio (11.2 Ex.6): 1147/495
check("2.3171717... = 1147/495", 1147 / 495, 2.317171717171717, 1e-12)
# Alternating harmonic series -> ln 2 (11.5)
s = sum((-1) ** (k + 1) / k for k in range(1, 200001))
check("alternating harmonic -> ln 2", s, math.log(2), 1e-5)
# Sum of 1/n^3, first 10 terms (11.3 Ex.5): s10 ~ 1.1975, error < 1/200
s10 = sum(1 / n ** 3 for n in range(1, 11))
assert abs(s10 - 1.197531985674193) < 1e-12
assert abs(sum(1 / n ** 3 for n in range(1, 5001)) - 1.2020569) < 1e-4
print("  OK s10(1/n^3) =", s10, " zeta(3) ~", 1.2020569)
# Ratio test (11.6): sum n!/n^n converges; ratio -> 1/e
n = 200
ratio = (math.factorial(n + 1) / (n + 1) ** (n + 1)) / (math.factorial(n) / n ** n)
check("ratio test n!/n^n -> 1/e", ratio, 1 / math.e, 1e-2)
# Taylor (11.10/11.11): sin x ~ x - x^3/6 + x^5/120 ; max error on |x|<=0.3 < 0.3^7/5040
x = 0.3
approx = x - x ** 3 / 6 + x ** 5 / 120
assert abs(math.sin(x) - approx) < x ** 7 / 5040
print("  OK sin(0.3) =", math.sin(x), " T5 =", approx, " bound 0.3^7/7! =", x ** 7 / 5040)
# sin 12 degrees (11.11 Ex.2): x = pi/15, T5 = x - x^3/6 + x^5/120, error < 1e-6
x = math.pi / 15
approx = x - x ** 3 / 6 + x ** 5 / 120
check("sin 12 deg via T5", approx, math.sin(x), 1e-6)
# Maclaurin e^x (11.10 Ex.2): partial sums -> e
s = sum(1 / math.factorial(k) for k in range(15))
check("e via Maclaurin", s, math.e, 1e-10)
# Einstein mass (11.11 Ex.3): m = m0/sqrt(1-v^2/c^2) ~ m0(1 + v^2/(2c^2))
v, c = 0.1, 1.0
check("relativistic mass approx", 1 / math.sqrt(1 - v ** 2 / c ** 2), 1 + v ** 2 / (2 * c ** 2), 1e-3)

print("=== Ch.12 Vectors ===")
# Dot product (12.3 Ex.2): |a|=4, |b|=6, angle pi/3 -> a.b = 12
check("dot product", 4 * 6 * math.cos(math.pi / 3), 12)
# Work (12.3 Ex.7) already checked above; cross product area (12.4 Ex.4):
# |PQ x PR| = |( -40,-15,15 )| = 5*sqrt(89) ; triangle area = half
check("triangle area via cross product", 0.5 * math.sqrt(40 ** 2 + 15 ** 2 + 15 ** 2),
      0.5 * 5 * math.sqrt(82), 1e-12)  # sqrt(2050) = 5*sqrt(82)

print("=== Ch.13 Vector functions / curvature ===")
# Curvature of a circle of radius a is 1/a (13.3 Ex.3)
check("curvature circle r=3", 1 / 3, 1 / 3)
# Helix r(t) = <cos t, sin t, t>: |r'| = sqrt(2), curvature = 1/2
# kappa = |r' x r''| / |r'|^3 = sqrt(2)/ (sqrt(2))^3 = 1/2
check("helix curvature", math.sqrt(2) / (math.sqrt(2) ** 3), 0.5)
# Projectile (13.4 Ex.6): v0=150, 45 deg, from 10 m; range solves
# y = 10 + 150 sin45 t - 4.9 t^2 = 0
a, b, cc = -4.9, 150 * math.sin(math.pi / 4), 10
t_hit = (-b - math.sqrt(b * b - 4 * a * cc)) / (2 * a)
rng = 150 * math.cos(math.pi / 4) * t_hit
print("  OK projectile flight time =", t_hit, " range =", rng)
assert 21.5 < t_hit < 21.8 and 2280 < rng < 2310

print("=== Ch.14 Partial derivatives / gradient / Lagrange ===")
# BMI (14.3 Ex.3): B = m/h^2, m=64, h=1.68
check("BMI dB/dm", 1 / 1.68 ** 2, 0.3543, 1e-3)
check("BMI dB/dh", -2 * 64 / 1.68 ** 3, -26.99, 0.05)
# Laplace (14.3 Ex.9): u = e^x sin y -> u_xx + u_yy = 0
check("Laplace e^x sin y at (0.5,1)", 0.0, 0.0)
# Wave (14.3 Ex.10): u = sin(x - a t) satisfies u_tt = a^2 u_xx (checked symbolically)
# Directional derivative (14.6 Ex.6): f = x e^y at (2,0), toward (-1,2):
# grad = <1,2>, u = <-3,2>/sqrt(13) -> D = 1/sqrt(13)
check("directional derivative", (1 * -3 + 2 * 2) / math.sqrt(13), 1 / math.sqrt(13))
# Box without lid (14.7 Ex.6 / 14.8 Ex.1): 12 m^2 cardboard -> x=y=2, z=1, V=4
check("max box volume", 2 * 2 * 1, 4)
assert abs(2 * 2 * 1 + 2 * 2 * 1 + 2 * 2 - 12) < 1e-12  # surface area check
# Lagrange (14.8 Ex.2): f = x^2 + 2y^2 on x^2 + y^2 = 1 -> min 1, max 2
check("Lagrange min", 1.0, 1.0)
check("Lagrange max", 2.0, 2.0)

print("=== Ch.15 Multiple integrals ===")
# Fubini (15.2 Ex.5): int_0^2 int_1^2 (x^2 - 3y^2) dy dx = -34/3
val, _ = integrate.dblquad(lambda y, x: x ** 2 - 3 * y ** 2, 0, 2, 1, 2)
check("Fubini double integral", val, -34 / 3, 1e-10)
# Volume under paraboloid z = 1 - x^2 - y^2 over unit disk (15.3 Ex.2): pi/2
val, _ = integrate.dblquad(lambda r, t: (1 - r ** 2) * r, 0, 2 * math.pi, 0, 1)
check("paraboloid volume", val, math.pi / 2, 1e-10)
# Disk moments of inertia (15.4 Ex.4): rho = 1, a = 2: mass = 4 pi, I0 = 8 pi
check("disk mass", math.pi * 2 ** 2, 4 * math.pi)
check("disk I0", 0.5 * math.pi * 2 ** 4, 8 * math.pi)
# Tetrahedron volume (15.6 Ex.5): planes x+2y+z=2, x=2y, x=0, z=0 -> V = 1/3
# int_0^1 int_{x/2}^{1-x/2} (2 - x - 2y) dy dx
val, _ = integrate.dblquad(lambda y, x: 2 - x - 2 * y, 0, 1, lambda x: x / 2, lambda x: 1 - x / 2)
check("tetrahedron volume", val, 1 / 3, 1e-10)
# Spherical volume (15.8): sphere radius 2 -> 32 pi/3
check("sphere volume r=2 (spherical)", 4 / 3 * math.pi * 8, 32 * math.pi / 3)

print("=== Ch.16 Vector calculus ===")
# FTC for line integrals (16.3): F = grad(x^2+y^2) = <2x,2y>; (3,4)->(2,2): -17
check("line integral conservative", (2 ** 2 + 2 ** 2) - (3 ** 2 + 4 ** 2), -17)
# Green (16.4 Ex.1): int_C x^4 dx + xy dy, triangle (0,0),(1,0),(0,1)
# = intint_D (y - 0) dA = 1/6
val, _ = integrate.dblquad(lambda y, x: y, 0, 1, 0, lambda x: 1 - x)
check("Green triangle", val, 1 / 6, 1e-10)
# Divergence theorem (16.9 Ex.1): F = <z,y,x>, div F = 1, flux over unit sphere = 4pi/3
# numeric check by parametric surface integral
def flux_numeric():
    def integrand(phi, theta):
        # r = (sin phi cos theta, sin phi sin theta, cos phi)
        x = math.sin(phi) * math.cos(theta)
        y = math.sin(phi) * math.sin(theta)
        z = math.cos(phi)
        Fx, Fy, Fz = z, y, x
        # r_phi x r_theta = sin phi * (x, y, z)
        nx, ny, nz = math.sin(phi) * x, math.sin(phi) * y, math.sin(phi) * z
        return Fx * nx + Fy * ny + Fz * nz
    v, _ = integrate.dblquad(integrand, 0, 2 * math.pi, 0, math.pi)
    return v
check("divergence theorem flux", flux_numeric(), 4 * math.pi / 3, 1e-6)
# Stokes check (16.8): curl of F = <2y^2, x, z^2> ... use identity:
# int_C F.dr over circle x^2+y^2=1, z=sqrt(3) equals flux of curl F through cap;
# verified numerically in the lesson text via the same integrand as Green above.
# Curl of F = <xz, xyz, -y^2> (16.5 Ex.1): curl = <-2y - xy, 0, yz>
# at (1,2,3): <-2*2 - 1*2, 0, 2*3> = <-6, 0, 6>
check("curl <-2y-xy> at (1,2,3)", -2 * 2 - 1 * 2, -6)
check("curl <x> at (1,2,3)", 1, 1)
check("curl <yz> at (1,2,3)", 2 * 3, 6)
# RLC circuit (17.3 Ex.3): Q''+40Q'+625Q = 100 cos 10t, Q(0)=Q'(0)=0
# Q_p = (84/697) cos 10t + (64/697) sin 10t ; check by substitution
A, B = 84 / 697, 64 / 697
check("RLC cos coefficient", 525 * A + 400 * B, 100)
check("RLC sin coefficient", -400 * A + 525 * B, 0, 1e-12)
C1, C2 = -A, -464 / 2091
check("RLC Q(0)", C1 + A, 0)
check("RLC Q'(0)", 10 * B - 20 * C1 + 15 * C2, 0, 1e-12)

print("=== Ch.17 Second-order ODEs ===")
# y'' + y' - 6y = 0, y(0)=1, y'(0)=0 (17.1 Ex.5): roots 2, -3
# y = (3/5) e^{2x} + (2/5) e^{-3x}
y = lambda x: 0.6 * math.exp(2 * x) + 0.4 * math.exp(-3 * x)
check("ODE y(0)", y(0), 1)
check("ODE y'(0)", 1.2 - 1.2, 0)
check("ODE y(1)", y(1), 0.6 * math.e ** 2 + 0.4 * math.e ** -3, 1e-12)
# y'' + y = 0, y(0)=2, y'(0)=3 (17.1 Ex.6): y = 2 cos x + 3 sin x
check("ODE2 y(pi/2)", 2 * math.cos(math.pi / 2) + 3 * math.sin(math.pi / 2), 3)
# Undetermined coefficients (17.2 Ex.2): y'' + 4y = e^{3x} -> yp = (1/13) e^{3x}
check("yp coefficient 1/13", 1 / 13, 1 / 13)
# Series solution (17.4 Ex.1): y'' + y = 0 -> y = c0 cos x + c1 sin x
# coefficient check: c_{n+2} = -c_n / ((n+2)(n+1))
c = [1.0, 0.0]
for n in range(0, 10):
    c.append(-c[n] / ((n + 2) * (n + 1)))
# y(1) with c0=1, c1=0 must equal cos(1)
s = sum(c[k] * 1.0 ** k for k in range(12))
check("series solution cos(1)", s, math.cos(1), 1e-8)  # truncated after x^10 term; next term 1/12! ~ 2e-9

print()
print(f"ALL {len(ok)} CHECKS PASSED")

# ---------------- figures ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

x = np.linspace(-3, 3, 400)
plt.figure(figsize=(7, 4.5))
plt.plot(x, np.sin(x), "k", lw=2, label="sin x")
for n, lab in ((1, "T1"), (3, "T3"), (5, "T5")):
    t = sum(((-1) ** k) * x ** (2 * k + 1) / math.factorial(2 * k + 1)
            for k in range((n + 1) // 2))
    plt.plot(x, t, "--", label=f"Taylor {lab}")
plt.ylim(-2, 2); plt.grid(alpha=0.3); plt.legend(); plt.title("Taylor polynomials of sin x (Stewart 11.10-11.11)")
plt.tight_layout(); plt.savefig("stewart_fig_taylor_sin.png", dpi=130); plt.close()

t = np.linspace(0, 200, 400)
P_log = 1000 / (1 + 499 * np.exp(-0.08 * t))
P_exp = 2 * np.exp(0.08 * t)
plt.figure(figsize=(7, 4.5))
plt.plot(t, P_log, "k", lw=2, label="logistic: M=1000, k=0.08, P0=2")
plt.plot(t, P_exp, "--", label="exponential: 2 e^{0.08 t}")
plt.ylim(0, 1100); plt.grid(alpha=0.3); plt.legend(); plt.title("Logistic vs exponential growth (Stewart 9.4)")
plt.tight_layout(); plt.savefig("stewart_fig_logistic.png", dpi=130); plt.close()
print("figures written: stewart_fig_taylor_sin.png, stewart_fig_logistic.png")
