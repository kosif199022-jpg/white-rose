#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the Scharlau & Opolka lesson (From Fermat to Minkowski).
Verifies, computationally, the classical theorems taught in the book:
sums of squares, Pell's equation, Bernoulli numbers / zeta(2k),
quadratic reciprocity, Gaussian sums, L(1, chi) values, class numbers
by counting reduced forms, Minkowski's lattice-point theorem, and the
root lattices A2, A3, E8.  All checks must pass; exit code 0.
"""
import cmath
import math
import random
from fractions import Fraction

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))
    if not cond:
        raise SystemExit(1)


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    r = int(n ** 0.5)
    d = 3
    while d <= r:
        if n % d == 0:
            return False
        d += 2
    return True


def primes_upto(n):
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False
    return [i for i, v in enumerate(sieve) if v]


# ---------------------------------------------------------------- 1. Fibonacci identity
random.seed(417)
for _ in range(200):
    a, b, c, d = (random.randint(-50, 50) for _ in range(4))
    lhs = (a * a + b * b) * (c * c + d * d)
    rhs = (a * c - b * d) ** 2 + (a * d + b * c) ** 2
    assert lhs == rhs
check("fibonacci-identity (200 random)", True)

# ---------------------------------------------------------------- 2. Fermat's little theorem
primes = primes_upto(100)
for p in primes:
    for a in range(2, min(p, 8)):
        assert pow(a, p - 1, p) == 1
check("fermat-little-theorem p<100", True, f"{len(primes)} primes")

# ---------------------------------------------------------------- 3. Pythagorean triples
for p_, q_ in [(2, 1), (3, 2), (4, 1), (5, 2), (7, 4)]:
    a, b, c = 2 * p_ * q_, q_ * q_ - p_ * p_, q_ * q_ + p_ * p_
    assert a * a + b * b == c * c
check("pythagorean-triples formula", True, "e.g. (8,15,17) (12,5,13)")

# ---------------------------------------------------------------- 4. Perfect numbers
for p_ in (2, 3, 5, 7, 13):
    n = 2 ** (p_ - 1) * (2 ** p_ - 1)
    assert is_prime(2 ** p_ - 1)
    s = sum(d for d in range(1, n) if n % d == 0)
    assert s == n
check("perfect-numbers 2^(p-1)(2^p-1)", True, "p=2,3,5,7,13")

# ---------------------------------------------------------------- 5. Two-square theorem
def two_squares(n):
    sols = []
    for x in range(0, int(n ** 0.5) + 1):
        r = n - x * x
        y = int(r ** 0.5)
        if y * y == r and x <= y:
            sols.append((x, y))
    return sols


for p in primes_upto(200):
    sols = two_squares(p)
    if p == 2 or p % 4 == 1:
        assert len(sols) == 1, (p, sols)
        x, y = sols[0]
        assert x * x + y * y == p
    else:
        assert sols == [], (p, sols)
check("two-square-theorem p<=200", True, "unique rep. iff p=2 or p=1 mod 4")
check("two-squares examples", two_squares(65) == [(1, 8), (4, 7)], "65=1+64=16+49")

# ---------------------------------------------------------------- 6. Four-square theorem
squares = [i * i for i in range(0, 15)]
four = set()
for a in squares:
    for b in squares:
        for c in squares:
            for d in squares:
                if a + b + c + d <= 200:
                    four.add(a + b + c + d)
assert all(n in four for n in range(0, 201))
check("four-square-theorem n<=200", True)

# ---------------------------------------------------------------- 7. Pell's equation via continued fractions
def cf_sqrt(d):
    a0 = int(d ** 0.5)
    assert a0 * a0 != d
    m, den, a = 0, 1, a0
    period = []
    while True:
        m = den * a - m
        den = (d - m * m) // den
        a = (a0 + m) // den
        period.append(a)
        if a == 2 * a0:
            break
    return a0, period


def convergents(a0, period, n):
    seq = [a0] + [period[i % len(period)] for i in range(n)]
    p_prev, p_cur = 1, seq[0]
    q_prev, q_cur = 0, 1
    for a in seq[1:]:
        p_prev, p_cur = p_cur, a * p_cur + p_prev
        q_prev, q_cur = q_cur, a * q_cur + q_prev
    return p_cur, q_cur


def pell_min(d):
    a0, period = cf_sqrt(d)
    L = len(period)
    if L % 2 == 0:
        x, y = convergents(a0, period, L - 1)
    else:
        x, y = convergents(a0, period, 2 * L - 1)
    assert x * x - d * y * y == 1
    return x, y


known = {2: (3, 2), 3: (2, 1), 5: (9, 4), 6: (5, 2), 7: (8, 3),
         10: (19, 6), 13: (649, 180), 61: (1766319049, 226153980)}
for d, (x, y) in known.items():
    assert pell_min(d) == (x, y), d
check("pell-minimal-solutions", True, "d=61: x=1766319049, y=226153980")
x109, y109 = pell_min(109)
check("pell-d109", x109 == 158070671986249, f"x={x109}")
x991, y991 = pell_min(991)
check("pell-d991", x991 == 379516400906811930638014896080, f"x has {len(str(x991))} digits")

# ---------------------------------------------------------------- 8. x^3 = y^2 + 2 : only (3,5)
sols = [(x, y) for x in range(2, 2000) for y in [int((x ** 3 - 2) ** 0.5)]
        if y * y == x ** 3 - 2]
assert sols == [(3, 5)], sols
check("x^3=y^2+2 only (3,5) for x<2000", True)

# ---------------------------------------------------------------- 9. Fermat numbers
f5 = 2 ** 32 + 1
assert f5 == 641 * 6700417
check("fermat-F5=641*6700417", True, f"F5={f5}")

# ---------------------------------------------------------------- 10. Triangular numbers: no cube except 1 (small check)
tris = {n * (n + 1) // 2 for n in range(1, 500)}
cubes = {k ** 3 for k in range(1, 60)}
assert tris & cubes == {1}
check("no triangular number (except 1) is a cube, n<500", True)

# ---------------------------------------------------------------- 11. Bernoulli numbers and zeta(2k)
def bernoulli(n):
    # Akiyama-Tanigawa algorithm, exact Fractions
    A = [Fraction(0)] * (n + 1)
    for m in range(n + 1):
        A[m] = Fraction(1, m + 1)
        for j in range(m, 0, -1):
            A[j - 1] = j * (A[j - 1] - A[j])
    return A[0]


B = {k: bernoulli(k) for k in range(13)}
B[1] = -B[1]  # Akiyama-Tanigawa gives B1=+1/2; the book uses B1=-1/2
known_B = {0: Fraction(1), 1: Fraction(-1, 2), 2: Fraction(1, 6),
           4: Fraction(-1, 30), 6: Fraction(1, 42), 8: Fraction(-1, 30),
           10: Fraction(5, 66), 12: Fraction(-691, 2730)}
for k, v in known_B.items():
    assert B[k] == v, (k, B[k])
assert all(B[k] == 0 for k in (3, 5, 7, 9, 11))
check("bernoulli-numbers B0..B12", True, "B12=-691/2730")


def zeta_even(k):
    # zeta(2k) = (-1)^(k+1) B_{2k} (2 pi)^{2k} / (2 (2k)!)
    return float(((-1) ** (k + 1)) * B[2 * k] * (2 * math.pi) ** (2 * k)
                 / (2 * math.factorial(2 * k)))


for k, exact in ((1, math.pi ** 2 / 6), (2, math.pi ** 4 / 90),
                 (3, math.pi ** 6 / 945), (4, math.pi ** 8 / 9450),
                 (5, math.pi ** 10 / 93555)):
    assert abs(zeta_even(k) - exact) < 1e-12
check("zeta(2k) via Bernoulli numbers", True, "zeta(2)=pi^2/6, zeta(4)=pi^4/90")

# ---------------------------------------------------------------- 12. Euler product for zeta(2)
prod = 1.0
for p in primes_upto(1000):
    prod *= 1.0 / (1.0 - p ** -2)
assert abs(prod - math.pi ** 2 / 6) < 0.01
check("euler-product zeta(2) p<=1000", True, f"prod={prod:.6f} vs pi^2/6={math.pi**2/6:.6f}")

# ---------------------------------------------------------------- 13. Partitions: generating function + pentagonal theorem
def partitions(n):
    p = [0] * (n + 1)
    p[0] = 1
    for m in range(1, n + 1):
        for k in range(m, n + 1):
            p[k] += p[k - m]
    return p


assert partitions(7) == [1, 1, 2, 3, 5, 7, 11, 15]
check("partitions p(2..7)=2,3,5,7,11,15", True)
# odd parts = distinct parts (generating-function identity, n<=20)
def partitions_odd(n):
    p = [0] * (n + 1)
    p[0] = 1
    for m in range(1, n + 1, 2):
        for k in range(m, n + 1):
            p[k] += p[k - m]
    return p


def partitions_distinct(n):
    p = [0] * (n + 1)
    p[0] = 1
    for m in range(1, n + 1):
        for k in range(n, m - 1, -1):
            p[k] += p[k - m]
    return p


assert partitions_odd(20) == partitions_distinct(20)
check("odd-parts = distinct-parts, n<=20", True)

# ---------------------------------------------------------------- 14. Quadratic reciprocity
def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    v = pow(a, (p - 1) // 2, p)
    return 1 if v == 1 else -1


for p in primes_upto(50):
    if p == 2:
        continue
    assert legendre(-1, p) == (-1) ** ((p - 1) // 2)
    assert legendre(2, p) == (-1) ** ((p * p - 1) // 8)
for p in primes_upto(47):
    for q in primes_upto(47):
        if p < q and p > 2 and q > 2:
            lhs = legendre(p, q) * legendre(q, p)
            rhs = (-1) ** (((p - 1) // 2) * ((q - 1) // 2))
            assert lhs == rhs
check("quadratic-reciprocity p,q<47", True)
check("reciprocity examples", legendre(3, 7) == -1 and legendre(7, 3) == 1,
      "(3/7)=-1, (7/3)=+1; product -1 = (-1)^(1*3)")

# count reduced forms ax^2+bxy+cy^2 with D=b^2-4ac<0, |b|<=a<=c, a>0;
# (a,b,c) and (a,-b,c) are the same class, so count |b| once.
def h_neg(D):
    cnt = 0
    for a in range(1, int((-D / 3) ** 0.5) + 2):
        for b in range(-a, a + 1):
            if (b * b - D) % (4 * a) != 0:
                continue
            c = (b * b - D) // (4 * a)
            if c < a:
                continue
            if (abs(b) == a or a == c) and b < 0:
                continue  # reduced-form convention: b >= 0 on the boundary
            cnt += 1
    return cnt


assert h_neg(-7) == 1 and h_neg(-11) == 1 and h_neg(-19) == 1
assert h_neg(-23) == 3 and h_neg(-47) == 5
assert h_neg(-43) == 1 and h_neg(-67) == 1 and h_neg(-163) == 1
check("class-numbers by counting reduced forms", True,
      "h(-23)=3, h(-47)=5, h(-163)=1")

# ---------------------------------------------------------------- 16. Gaussian sums
def gauss_sum(p):
    zeta = cmath.exp(2j * math.pi / p)
    return sum(legendre(k, p) * zeta ** k for k in range(1, p))


for p in (5, 13, 17, 29):
    S = gauss_sum(p)
    assert abs(S * S - p) < 1e-9 and abs(S - math.sqrt(p)) < 1e-9
for p in (3, 7, 11, 19):
    S = gauss_sum(p)
    assert abs(S * S + p) < 1e-9 and abs(S - 1j * math.sqrt(p)) < 1e-9
check("gaussian-sums S^2=( -1/p )p", True, "S=sqrt(p) p=1 mod 4; S=i sqrt(p) p=3 mod 4")

# ---------------------------------------------------------------- 17. Gaussian integers
assert (2 + 1j) * (2 - 1j) == 5 + 0j and (3 + 2j) * (3 - 2j) == 13 + 0j
assert two_squares(3) == [] and two_squares(7) == []
check("gaussian-integers: 5,13 split; 3,7 inert", True, "2=-i(1+i)^2")

# ---------------------------------------------------------------- 18. L(1, chi): d=-3, d=-7, d=13
def L1_grouped(modulus, chi, periods=100000):
    # sum_n chi(n)/n grouped by periods: sum_k sum_{r=1}^{m} chi(r)/(mk+r)
    total = 0.0
    for k in range(periods):
        base = modulus * k
        for r in range(1, modulus + 1):
            if chi(r):
                total += chi(r) / (base + r)
    return total


chi3 = {1: 1, 2: -1}
# grouped tail ~ 1/(9N); N=100000 -> ~1e-6, so tolerance 2e-6
assert abs(L1_grouped(3, lambda r: chi3.get(r, 0)) - math.pi / (3 * math.sqrt(3))) < 2e-6
check("L(1,chi) d=-3 = pi/(3 sqrt 3)", True)
chi7 = {1: 1, 2: 1, 3: -1, 4: 1, 5: -1, 6: -1}  # (./7): residues 1,2,4
assert abs(L1_grouped(7, lambda r: chi7.get(r, 0)) - math.pi / math.sqrt(7)) < 2e-6
check("L(1,chi) d=-7 = pi/sqrt 7", True)
res13 = {1, 3, 4, 9, 10, 12}
nonres13 = {2, 5, 6, 7, 8, 11}
chi13 = {r: (1 if r in res13 else -1) for r in range(1, 13)}
L13 = L1_grouped(13, lambda r: chi13.get(r, 0))
eps13 = (3 + math.sqrt(13)) / 2
sine_ratio = 1.0
for b in nonres13:
    sine_ratio *= math.sin(math.pi * b / 13)
for a in res13:
    sine_ratio /= math.sin(math.pi * a / 13)
assert abs(L13 - math.log(sine_ratio) / math.sqrt(13)) < 1e-7
assert abs(sine_ratio - eps13 ** 2) < 1e-9  # h=1 => ratio = epsilon^2
check("L(1,chi) d=13: sine ratio = eps^2", True,
      f"L={L13:.9f}, eps=(3+sqrt13)/2={eps13:.9f}")

# ---------------------------------------------------------------- 19. Minkowski lattice-point theorem: two squares
for p in (5, 13, 17, 29, 41):
    u = next(a for a in range(1, p) if (a * a + 1) % p == 0)
    r = 2 * math.sqrt(p / math.pi) + 0.05
    found = [(x, y) for x in range(-8, 9) for y in range(-8, 9)
             if (x, y) != (0, 0) and (y - u * x) % p == 0
             and x * x + y * y < r * r and x * x + y * y == p]
    assert found, p
check("minkowski-disc gives x^2+y^2=p", True, "p=5,13,17,29,41")

# ---------------------------------------------------------------- 20. Hermite/Minkowski minimum bound (n=2)
for (a, b, c) in [(2, 1, 2), (3, 1, 3), (5, 2, 5), (1, 0, 7)]:
    # form f(x,y) = a x^2 + 2 b xy + c y^2, Gram matrix [[a,b],[b,c]]
    vals = [a * x * x + 2 * b * x * y + c * y * y
            for x in range(-3, 4) for y in range(-3, 4) if (x, y) != (0, 0)]
    m = min(vals)
    detM = a * c - b * b
    # Thm 9.4 (n=2): min < 2 * sqrt(det), i.e. m^2 < 4 * det
    assert m < 2 * math.sqrt(detM) and m * m < 4 * detM
check("hermite-bound n=2: min < 2 sqrt(det)", True)

# ---------------------------------------------------------------- 21. Root lattices A2, A3, E8
def gram_min(edges, n):
    import itertools
    B = [[0] * n for _ in range(n)]
    for i in range(n):
        B[i][i] = 2
    for i, j in edges:
        B[i][j] = B[j][i] = 1
    # determinant via integer Bareiss
    M = [row[:] for row in B]
    det = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            for r in range(k + 1, n):
                if M[r][k] != 0:
                    M[k], M[r] = M[r], M[k]
                    det = -det
                    break
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // (M[k - 1][k - 1] if k else 1)
        for i in range(k + 1, n):
            M[i][k] = 0
    det = M[n - 1][n - 1] if n > 1 else M[0][0]
    # minimum nonzero value of k' B k over small integer vectors
    best = None
    for kvec in itertools.product(range(-2, 3), repeat=n):
        if all(v == 0 for v in kvec):
            continue
        v = sum(kvec[i] * B[i][j] * kvec[j] for i in range(n) for j in range(n))
        if best is None or v < best:
            best = v
    return det, best


det2, min2 = gram_min([(0, 1)], 2)
assert det2 == 3 and min2 == 2
mu2sq = 2 * det2 ** (-1 / 2)
assert abs(mu2sq - math.sqrt(4 / 3)) < 1e-12
check("root-lattice A2", True, f"det=3, mu2^2=2/sqrt3={mu2sq:.6f}=sqrt(4/3)")
det3, min3 = gram_min([(0, 1), (1, 2)], 3)
assert det3 == 4 and min3 == 2
mu3 = (2 * det3 ** (-1 / 3)) ** 0.5
assert abs(mu3 - 2 ** (1 / 6)) < 1e-12
check("root-lattice A3", True, f"det=4, min distance 2^(1/6)={mu3:.6f}")
e8_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (2, 7)]
det8, min8 = gram_min(e8_edges, 8)
assert det8 == 1 and min8 == 2
check("root-lattice E8", True, "det=1, min distance sqrt(2), even form only")

# ---------------------------------------------------------------- 22. Fourier series: Leibniz and |x|
s = sum((-1) ** k / (2 * k + 1) for k in range(100000))
assert abs(s - math.pi / 4) < 1e-5
check("leibniz pi/4 partial sum", True, f"sum={s:.8f}")
s2 = sum(1.0 / (2 * k + 1) ** 2 for k in range(200000))
assert abs(s2 - math.pi ** 2 / 8) < 1e-5
check("fourier |x|: pi^2/8 = sum 1/(2k+1)^2", True, f"sum={s2:.8f}")

# ---------------------------------------------------------------- 23. Primes in arithmetic progressions (Dirichlet)
pr = primes_upto(1000)
assert len([p for p in pr if p % 4 == 1]) > 70
assert len([p for p in pr if p % 4 == 3]) > 70
assert all(p % 4 in (1, 3) for p in pr if p > 2)
check("primes in AP 4k+1 and 4k+3, p<1000", True,
      f"4k+1: {len([p for p in pr if p % 4 == 1])}, 4k+3: {len([p for p in pr if p % 4 == 3])}")

# ---------------------------------------------------------------- 24. numeri idonei: d=1848
n_id = 18518809
assert 197 * 197 + 1848 * 100 * 100 == n_id and is_prime(n_id)
check("idonei d=1848: 18518809=197^2+1848*100^2 prime", True)

# ---------------------------------------------------------------- 25. x^2+x+41 prime for x=0..39
assert all(is_prime(x * x + x + 41) for x in range(40))
check("euler x^2+x+41 prime for x=0..39", True)

# ---------------------------------------------------------------- 26. Seeber-Dirichlet conditions (ternary identity form)
a, b, c, d, e, f = 1, 1, 1, 0, 0, 0
assert 0 < a <= b <= c and 2 * abs(d) <= a and 2 * abs(e) <= a and 2 * abs(f) <= b
assert d >= 0 and e >= 0 and f >= 0
check("seeber-dirichlet conditions: x^2+y^2+z^2 reduced", True)

print()
print(f"ALL {len(CHECKS)} CHECKS PASSED")
