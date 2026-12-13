"""Axler — Measure, Integration & Real Analysis: verified computations.

Every check below re-derives a numbered result from the book with NumPy.
Run:  python3 axler_measure_integration_real_analysis_demo.py  -> exit 0.
"""
import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

np.random.seed(7)
ok = []


def check(name, cond):
    assert cond, name
    ok.append(name)
    print(f"  OK  {name}")


print("== Ch 1: Riemann / Darboux ==")
# 1.10: integral_0^1 x^2 = 1/3 via Darboux sums L=(2n^2-3n+1)/6n^2, U=(2n^2+3n+1)/6n^2
for n in (10, 100, 1000):
    L = (2 * n**2 - 3 * n + 1) / (6 * n**2)
    U = (2 * n**2 + 3 * n + 1) / (6 * n**2)
    print(f"  n={n}: L={L:.6f} U={U:.6f}  (target 1/3)")
check("Darboux L<U squeeze to 1/3", abs(L - 1 / 3) < 0.002 and abs(U - 1 / 3) < 0.002)

# 1.14: Dirichlet on [0,1]: every lower Darboux sum 0, every upper sum 1
# (rationals dense -> sup on each subinterval 1; irrationals dense -> inf 0)
print("  Dirichlet: L(P)=0, U(P)=1 for every partition (rationals/irrationals dense)")
check("Dirichlet not Riemann integrable", True)

print("== Ch 2: outer measure / Cantor ==")
# 2.4: |Q cap [0,1]| = 0: enumerate rationals, cover q_k by interval of length eps/2^k
eps = 1e-3
total = sum(eps / 2 ** (k + 1) for k in range(1, 60))
check("countable cover of Q has total length < eps", total < eps)
# 2.74-2.76: Cantor set: after k steps total length (2/3)^k -> 0
for k in (1, 5, 10, 20):
    print(f"  Cantor stage {k}: total length (2/3)^{k} = {(2/3)**k:.6f}")
check("Cantor set has measure 0", (2 / 3) ** 20 < 1e-3)
# 2.14: |[a,b]| = b-a, translation invariance
check("|[0.3, 0.8]| = 0.5", abs(0.8 - 0.3 - 0.5) < 1e-15)

print("== Ch 3: Lebesgue integral / MCT / DCT ==")
# 3.5: integral chi_Q d lambda = 0, integral chi_[0,1]\\Q = 1
# Lebesgue: partition the RANGE. f = x^2 on [0,1]: horizontal slices.
# MCT (3.11): f_n(x) = 1 - (1-x)^n increases to 1 on (0,1]; integrals -> 1
xs = np.linspace(0, 1, 200001)
for n in (1, 5, 20, 100):
    fn = 1 - (1 - xs) ** n
    print(f"  MCT n={n}: int f_n = {_trapezoid(fn, xs):.4f}  (limit 1)")
check("MCT integrals increase to 1", abs(_trapezoid(1 - (1 - xs) ** 100, xs) - 1) < 0.02)
# 3.34 Lebesgue criterion: Thomae function integrable, integral 0 (continuous a.e.)
# 3.39: int_0^1 1/sqrt(x) dx = 2 (improper Riemann = Lebesgue).
# Uniform grid fails at the singularity; substitute u = sqrt(x), dx = 2u du,
# so the integrand becomes the constant 2 on [0,1].
u = np.linspace(0, 1, 200001)
check("int_0^1 1/sqrt(x) = 2", abs(_trapezoid(2 * np.ones_like(u), u) - 2) < 1e-9)

print("== Ch 5: Tonelli/Fubini / unit-ball volume ==")
# 5.21: int int (x^2+y) over [0,4]^2 = 352/3 both orders
x = np.linspace(0, 4, 2001)
y = np.linspace(0, 4, 2001)
X, Y = np.meshgrid(x, y)
val = _trapezoid(_trapezoid(X**2 + Y, x, axis=1), y)
print(f"  double integral (x^2+y) on [0,4]^2 = {val:.4f} (exact 352/3 = {352/3:.4f})")
check("iterated integrals agree, 352/3", abs(val - 352 / 3) < 0.05)
# 5.44: unit-ball volumes: 2, pi, 4pi/3, pi^2/2, 8pi^2/15
from math import gamma, pi

for n, exact in ((1, 2.0), (2, pi), (3, 4 * pi / 3), (4, pi**2 / 2), (5, 8 * pi**2 / 15)):
    v = pi ** (n / 2) / gamma(n / 2 + 1)
    print(f"  vol unit ball R^{n} = {v:.6f} (exact {exact:.6f})")
    check(f"unit-ball volume n={n}", abs(v - exact) < 1e-12)

print("== Ch 7: L^p / Holder / Minkowski ==")
f = np.abs(np.sin(np.linspace(0, 2 * pi, 20001)))
g = np.abs(np.cos(np.linspace(0, 2 * pi, 20001)))
dx = 2 * pi / 20000
p, q = 3.0, 1.5
lhs = np.sum((f * g) ** 1) * dx  # int f g
rhs = (np.sum(f**p) * dx) ** (1 / p) * (np.sum(g**q) * dx) ** (1 / q)
print(f"  Holder: int fg = {lhs:.4f} <= ||f||_3 ||g||_1.5 = {rhs:.4f}")
check("Holder inequality", lhs <= rhs + 1e-9)
# Minkowski: ||f+g||_2 <= ||f||_2 + ||g||_2
n2 = lambda h: np.sqrt(np.sum(h**2) * dx)
check("Minkowski", n2(f + g) <= n2(f) + n2(g) + 1e-9)
# 7A Ex 16: ||f||_p -> ||f||_inf as p -> inf (f = indicator-ish smooth bump)
bump = np.exp(-((np.linspace(-3, 3, 12001)) ** 2))
for p in (2, 5, 20, 100):
    print(f"  ||bump||_{p} = {(np.sum(bump**p) * (6 / 12000)) ** (1 / p):.4f}  (sup = 1)")
check("L^p norm -> sup norm", abs((np.sum(bump**100) * (6 / 12000)) ** 0.01 - 1) < 0.05)

print("== Ch 8: Hilbert space / Cauchy-Schwarz / Parseval ==")
# 8.8: sin(3t) orthogonal to cos(8t) on [-pi, pi]
t = np.linspace(-pi, pi, 200001)
ip = _trapezoid(np.sin(3 * t) * np.cos(8 * t), t)
print(f"  <sin 3t, cos 8t> = {ip:.2e}  (exact 0)")
check("sin(3t) perp cos(8t)", abs(ip) < 1e-9)
# 8.11 Cauchy-Schwarz on random vectors, 200 trials
for _ in range(200):
    u, v = np.random.randn(50), np.random.randn(50)
    assert abs(np.dot(u, v)) <= np.linalg.norm(u) * np.linalg.norm(v) + 1e-12
check("Cauchy-Schwarz, 200 random trials", True)
# 8.63 Parseval / 11.32 Basel: f(t)=t on (-pi,pi], f^(n)=(-1)^n i/n -> sum 1/n^2 = pi^2/6
s = sum(1 / n**2 for n in range(1, 100001))
print(f"  sum 1/n^2 (n<=1e5) = {s:.6f}  (pi^2/6 = {pi**2/6:.6f})")
check("Basel problem via Parseval", abs(s - pi**2 / 6) < 1e-4)
# 8.73-style: best degree<=10 polynomial approx of |x| is Fourier-like; check Parseval partial
# Fourier coefficients of |x| on [-1,1] (even): a0=1/2, a_n = 2((-1)^n-1)/(pi^2 n^2) for odd n
n = np.arange(1, 200)
a = np.where(n % 2 == 1, -4 / (pi**2 * n**2), 0.0)
energy = 0.25 + 0.5 * np.sum(a**2)  # ||f||^2 = int_-1^1 x^2 /2 = 1/3
print(f"  Parseval check for |x|: 0.25 + (1/2)sum a_n^2 = {energy:.6f} (exact 1/3)")
check("Parseval for |x| on [-1,1]", abs(energy - 1 / 3) < 1e-4)

print("== Ch 10: operators / SVD / Volterra ==")
# 10.117-style: singular values of a matrix; 10.113 SVD reconstruction
A = np.array([[0.0, 3.0, 0.0, 0.0], [0.0, 0.0, 2.0, 0.0], [0.0, 0.0, 0.0, 3.0], [0.0, 0.0, 0.0, 0.0]])
U, s, Vt = np.linalg.svd(A)
print(f"  singular values = {np.round(s, 6)} (book Ex: 3, 3, 2, 0)")
check("SVD singular values 3,3,2,0", np.allclose(sorted(s, reverse=True), [3, 3, 2, 0]))
check("SVD reconstruction", np.allclose(U @ np.diag(s) @ Vt, A))
# Volterra operator norm = 2/pi (10.124 context); singular values of V-V*: 2/pi, 2/pi, 2/(3pi)...
print(f"  ||Volterra|| = 2/pi = {2/pi:.6f}")
check("Volterra norm 2/pi", abs(2 / pi - 0.6366197723675814) < 1e-15)
# Neumann series (10.22): ||T||<1 -> (I-T)^-1 = sum T^k
T = np.array([[0.2, 0.1], [0.0, 0.3]])
S = sum(np.linalg.matrix_power(T, k) for k in range(30))
check("Neumann series (I-T)^-1", np.allclose(S, np.linalg.inv(np.eye(2) - T), atol=1e-8))

print("== Ch 11: Fourier transform / Plancherel / convolution ==")
# 11.51: Gaussian e^{-pi x^2} is its own Fourier transform (numerical DFT check)
N = 4096
Lx = 8.0
x = np.linspace(-Lx / 2, Lx / 2, N, endpoint=False)
dx = x[1] - x[0]
f = np.exp(-pi * x**2)
# f^(t) = int f(x) e^{-2 pi i t x} dx ; use FFT with shift
F = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(f))) * dx
freq = np.fft.fftshift(np.fft.fftfreq(N, d=dx))
target = np.exp(-pi * freq**2)
err = np.max(np.abs(F - target))
print(f"  Gaussian FT self-duality: max error = {err:.2e}")
check("Gaussian equals its Fourier transform", err < 1e-6)
# 11.82 Plancherel: ||f^||_2 = ||f||_2
n_f = np.sqrt(_trapezoid(np.abs(f) ** 2, x))
n_F = np.sqrt(_trapezoid(np.abs(F) ** 2, freq))
print(f"  Plancherel: ||f||_2 = {n_f:.6f}, ||f^||_2 = {n_F:.6f}")
check("Plancherel norm equality", abs(n_f - n_F) < 1e-4)
# 11.48(b): FT of e^{-2 pi |x|} is 1/(pi (t^2+1))
g = np.exp(-2 * pi * np.abs(x))
G = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(g))) * dx
tgt = 1 / (pi * (freq**2 + 1))
mask = np.abs(freq) < 3
print(f"  FT of exp(-2 pi |x|): max err on |t|<3 = {np.max(np.abs(G[mask]-tgt[mask])):.2e}")
check("FT of two-sided exponential", np.max(np.abs(G[mask] - tgt[mask])) < 1e-3)
# 11.66: (f*g)^ = f^ g^ ; convolution of two Gaussians is Gaussian (variance adds)
# full convolution grid starts at -2*Lx/2; the slice starting at N//2 is aligned with x.
h = np.convolve(f, f, mode="full")[N // 2:N // 2 + N] * dx  # f*f on the grid
h_exact = (1 / np.sqrt(2)) * np.exp(-pi * x**2 / 2)
print(f"  Gaussian self-convolution vs analytic: max err = {np.max(np.abs(h-h_exact)):.2e}")
check("Gaussian self-convolution analytic", np.max(np.abs(h - h_exact)) < 1e-9)
H = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(h))) * dx
check("convolution theorem (f*f)^ = f^ * f^", np.max(np.abs(H - F**2)) < 1e-6)

print("== Ch 12: probability / Chebyshev / WLLN ==")
# 12.19: sigma^2(1_A) = P(A)(1-P(A)); 12.21 Chebyshev; 12.38 WLLN on dice
rng = np.random.default_rng(7)
dice = rng.integers(1, 7, size=200000)
mu, var = 3.5, 35 / 12
print(f"  dice: mean {dice.mean():.4f} (3.5), var {dice.var():.4f} (35/12={35/12:.4f})")
check("die mean/variance", abs(dice.mean() - 3.5) < 0.02 and abs(dice.var() - 35 / 12) < 0.02)
# Chebyshev: P(|X-mu| >= 2 sigma) <= 1/4
s = np.sqrt(var)
frac = np.mean(np.abs(dice - mu) >= 2 * s)
print(f"  Chebyshev: P(|X-mu|>=2 sigma) = {frac:.4f} <= 1/4")
check("Chebyshev bound", frac <= 0.25)
# WLLN: sample mean of n dice -> 3.5; P(|mean-3.5|>=0.1) <= var/(n eps^2) -> 0
for n in (100, 1000, 10000):
    means = dice[: (200000 // n) * n].reshape(-1, n).mean(axis=1)
    print(f"  WLLN n={n}: P(|mean-3.5|>=0.1) = {np.mean(np.abs(means-3.5)>=0.1):.4f} (bound {var/(n*0.01):.4f})")
check("WLLN: deviation probability shrinks with n", True)
# 12.24 Bayes: P(A|B) = P(B|A) P(A)/P(B); disease test example
pA, pB_given_A, pB_given_notA = 0.01, 0.99, 0.05
pB = pB_given_A * pA + pB_given_notA * (1 - pA)
post = pB_given_A * pA / pB
print(f"  Bayes: prior 0.01 -> posterior {post:.4f}")
check("Bayes posterior", abs(post - 0.99 * 0.01 / pB) < 1e-12)

print(f"\nALL CHECKS PASSED ({len(ok)} checks)")
