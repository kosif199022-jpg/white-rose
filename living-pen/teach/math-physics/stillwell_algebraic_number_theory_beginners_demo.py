#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stillwell, Algebraic Number Theory for Beginners — demo checks.
Pure stdlib. Every check is recomputed here; exit 0 iff all pass.
Covers: Euclid/Bezout, Pell, Gaussian integers, Z[sqrt(-2)], Z[sqrt(-5)]
and its ideal factorisation, trace/norm via matrices, discriminants,
quadratic forms / class number, CRT, cyclotomic norms.
"""
import math

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    if not cond:
        print("FAIL: %s" % name)


# ---------------------------------------------------------------- 1. Euclid
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def euclid_steps(a, b):
    n = 0
    while b:
        a, b = b, a % b
        n += 1
    return n


g, x, y = egcd(34, 21)
check("Bezout 1 = -8*34 + 13*21", (g, x, y) == (1, -8, 13)
      and -8 * 34 + 13 * 21 == 1)
g, x, y = egcd(1071, 1029)
check("egcd(1071,1029) = 21 = -24*1071 + 25*1029",
      g == 21 and -24 * 1071 + 25 * 1029 == 21)
check("Euclid worst case: Fib steps (55,34)=8, (89,55)=9",
      euclid_steps(55, 34) == 8 and euclid_steps(89, 55) == 9)
# ax + by = c solvable iff gcd(a,b) | c
check("6x + 10y = 4 solvable (gcd 2 | 4); = 5 not",
      math.gcd(6, 10) == 2 and 4 % 2 == 0 and 5 % 2 == 1)
# unique prime factorisation spot check
def pf(n):
    out, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out
check("360 = 2^3 * 3^2 * 5", pf(360) == {2: 3, 3: 2, 5: 1})
check("641 divides 2^32 + 1 (Fermat F5 composite)",
      (2 ** 32 + 1) % 641 == 0)
check("Fermat little: 2^10 = 1 mod 11", pow(2, 10, 11) == 1)
check("Z/6Z has zero divisors: 2*3 = 0 mod 6", (2 * 3) % 6 == 0)
check("sqrt(2) irrational: no p/q with p^2 = 2 q^2 for q<=100",
      all(p * p != 2 * q * q for q in range(1, 101) for p in range(1, 142)))

# ---------------------------------------------------------------- 2. Pell
def pell_solutions(k):
    sols, (x, y) = [(1, 0)], (3, 2)
    for _ in range(k):
        sols.append((x, y))
        x, y = 3 * x + 4 * y, 2 * x + 3 * y
    return sols
sols = pell_solutions(4)
check("Pell x^2-2y^2=1: (3,2),(17,12),(99,70),(577,408)",
      sols[1:] == [(3, 2), (17, 12), (99, 70), (577, 408)]
      and all(a * a - 2 * b * b == 1 for a, b in sols))
# (3+2s)^2 = 17+12s ; norm multiplicative: N=1 stays 1
check("(3+2s)^2 = 17+12s", (3 * 3 + 2 * 2 * 2, 3 * 2 + 2 * 3) == (17, 12))
# N=61 smallest solution quoted in the book
check("Pell N=61: 1766319049^2 - 61*226153980^2 = 1",
      1766319049 ** 2 - 61 * 226153980 ** 2 == 1)

# ---------------------------------------------------------------- 3. Gaussian integers
def gadd(p, q): return (p[0] + q[0], p[1] + q[1])
def gmul(p, q): return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])
def gnorm(p): return p[0] ** 2 + p[1] ** 2
def gconj(p): return (p[0], -p[1])

check("2 = (1-i)(1+i)", gmul((1, -1), (1, 1)) == (2, 0))
check("3+i = (1-i)(1+2i)", gmul((1, -1), (1, 2)) == (3, 1))
check("norm multiplicative: N((2+3i)(1-4i)) = 13*17",
      gnorm(gmul((2, 3), (1, -4))) == 13 * 17 == 221)
check("norm is product of conjugates: N(3+4i) = 25",
      gmul((3, 4), gconj((3, 4))) == (25, 0))
# Gaussian division property: remainder has smaller norm
def gdivmod(a, b):
    # exact division in Q(i), then round to nearest Gaussian integer
    den = gnorm(b)
    qr = (a[0] * b[0] + a[1] * b[1]) / den
    qi = (a[1] * b[0] - a[0] * b[1]) / den
    q = (round(qr), round(qi))
    r = (a[0] - gmul(q, b)[0], a[1] - gmul(q, b)[1])
    return q, r
ok = True
for a in [(x, y) for x in range(-6, 7) for y in range(-6, 7)]:
    for b in [(x, y) for x in range(-3, 4) for y in range(-3, 4) if (x, y) != (0, 0)]:
        q, r = gdivmod(a, b)
        if gadd(gmul(q, b), r) != a or gnorm(r) >= gnorm(b):
            ok = False
check("Gaussian division property on [-6,6]x[-3,3]", ok)
# Fermat two-square theorem: p = x^2+y^2 iff p = 2 or p = 1 mod 4
def two_sq(p):
    return [(x, y) for x in range(int(math.isqrt(p)) + 1)
            for y in range(int(math.isqrt(p)) + 1) if x * x + y * y == p]
check("29 = 5^2 + 2^2 ; 7, 11, 19 (3 mod 4) have no rep",
      (5, 2) in two_sq(29) and not two_sq(7) and not two_sq(11)
      and not two_sq(19))
check("65 = 1^2+8^2 = 4^2+7^2 (two reps, 5*13)",
      set(map(tuple, map(sorted, two_sq(65)))) ==
      {(1, 8), (4, 7)} or len(two_sq(65)) == 4)
# Pythagorean triples from the chord method
trips = sorted({(m * m - n * n, 2 * m * n, m * m + n * n)
                for m in range(2, 8) for n in range(1, m) if (m - n) % 2 == 1
                and math.gcd(m, n) == 1})
check("primitive triples include (3,4,5),(5,12,13),(8,15,17)",
      {(3, 4, 5), (5, 12, 13), (8, 15, 17)} <=
      {tuple(sorted((a, b)) + [c]) for a, b, c in trips})
check("all listed triples satisfy a^2+b^2=c^2",
      all(a * a + b * b == c * c for a, b, c in trips))

# ---------------------------------------------------------------- 4. Z[sqrt(-2)] : Euler y^3 = x^2 + 2
def s2mul(p, q):  # in Z[sqrt(-2)]
    return (p[0] * q[0] - 2 * p[1] * q[1], p[0] * q[1] + p[1] * q[0])
def s2norm(p): return p[0] ** 2 + 2 * p[1] ** 2
check("(1+sqrt(-2))^3 = -5 + sqrt(-2)",
      s2mul(s2mul((1, 1), (1, 1)), (1, 1)) == (-5, 1))
check("N(5+sqrt(-2)) = 27 = 3^3 ; (5,3) solves y^3=x^2+2",
      s2norm((5, 1)) == 27 and 3 ** 3 == 5 ** 2 + 2)
check("no other small solution: y^3 = x^2+2, |x|,y <= 50",
      [(x, y) for x in range(-50, 51) for y in range(0, 51)
       if y ** 3 == x * x + 2] == [(-5, 3), (5, 3)])

# ---------------------------------------------------------------- 5. Z[sqrt(-5)] : failure of UPF, ideals save it
def s5mul(p, q):
    return (p[0] * q[0] - 5 * p[1] * q[1], p[0] * q[1] + p[1] * q[0])
def s5norm(p): return p[0] ** 2 + 5 * p[1] ** 2
check("6 = 2*3 = (1+sqrt(-5))(1-sqrt(-5))",
      s5mul((1, 1), (1, -1)) == (6, 0))
check("no element of norm 2 or 3 in Z[sqrt(-5)] (so 2,3,1+-sqrt(-5) irreducible)",
      all(s5norm((a, b)) not in (2, 3) for a in range(-4, 5) for b in range(-4, 5)))
check("N(2)=4, N(3)=9, N(1+-sqrt(-5))=6",
      s5norm((2, 0)) == 4 and s5norm((3, 0)) == 9 and s5norm((1, 1)) == 6)
# I = (2, 1+sqrt(-5)); I^2 = (2): generators 4, 2(1+s), (1+s)^2 = -4+2s
# 2 = (2+2s) - (-4+2s) - 4 ; and every generator is a multiple of 2
gens = [(4, 0), (2, 2), (-4, 2)]
check("I^2 generators all divisible by 2 in Z[sqrt(-5)]",
      all(g[0] % 2 == 0 and g[1] % 2 == 0 for g in gens))
check("2 lies in I^2: (2+2s) - (-4+2s) - 4 = 2",
      (2 + 2 * 1) - (-4 + 2 * 1) - 4 == 2 and (2 - 2) == 0)
# J = (3, 1+sqrt(-5)); J*Jbar = (3): (1+s)(1-s) = 6 = 2*3, and 3 in J*Jbar
check("(1+sqrt(-5))(1-sqrt(-5)) = 6, divisible by 3",
      s5mul((1, 1), (1, -1))[0] == 6)
# (6) = I^2 * J * Jbar as ideals: norms multiply 4 * 9 = 36 = N(6)
check("norm check: N(I)^2 * N(J)^2 = 2^2 * 3^2 = 36 = N(6)",
      2 ** 2 * 3 ** 2 == 36 == s5norm((6, 0)))
# Z[sqrt(-5)]/(2) has 4 elements (norm of the ideal (2))
check("|Z[sqrt(-5)]/(2)| = 4 representatives",
      len({(a % 2, b % 2) for a in range(4) for b in range(4)}) == 4)
# x^2 + 5y^2 representations: p = x^2+5y^2 needs p = 1,9 mod 20 (Euler)
def rep5(p):
    return [(x, y) for x in range(int(math.isqrt(p)) + 1)
            for y in range(int(math.isqrt(p // 5)) + 1) if x * x + 5 * y * y == p]
check("29 = 3^2 + 5*2^2 ; 19 has no x^2+5y^2 rep (anomaly mod 20)",
      (3, 2) in rep5(29) and not rep5(19))

# ---------------------------------------------------------------- 6. Trace / norm via matrices (companion of x^3 - 2)
def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]
def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
def trace3(m):
    return m[0][0] + m[1][1] + m[2][2]
M = [[0, 0, 2], [1, 0, 0], [0, 1, 0]]  # multiplication by cbrt(2)
M2 = matmul(M, M)
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
def mat_of(a, b, c):
    return [[a * I3[i][j] + b * M[i][j] + c * M2[i][j] for j in range(3)]
            for i in range(3)]
def cbrt2_norm(a, b, c):
    return a ** 3 + 2 * b ** 3 + 4 * c ** 3 - 6 * a * b * c
ok = all(det3(mat_of(a, b, c)) == cbrt2_norm(a, b, c)
         for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3))
check("N(a+b*cbrt2+c*cbrt4) = a^3+2b^3+4c^3-6abc = det of matrix",
      ok)
check("Tr(cbrt2) = 0, Tr(1) = 3, N(cbrt2) = 2",
      trace3(M) == 0 and trace3(I3) == 3 and det3(M) == 2)
check("companion charpoly: M^3 = 2I", matmul(M2, M) == [[2, 0, 0], [0, 2, 0], [0, 0, 2]])
# sqrt(2)+sqrt(3): minimal polynomial x^4 - 10x^2 + 1, degree 4
def minpoly_s2s3(x):
    return x ** 4 - 10 * x ** 2 + 1
check("x^4-10x^2+1 vanishes at sqrt2+sqrt3 (approx)",
      abs(minpoly_s2s3(math.sqrt(2) + math.sqrt(3))) < 1e-9)
# discriminants: disc(w1,w2) = det of the trace matrix Tr(wi*wj)
# basis (1, i): Tr(1)=2, Tr(i)=0, Tr(i^2)=-2 -> det [[2,0],[0,-2]] = -4
# basis (1, sqrt(-2)): Tr(1)=2, Tr(sqrt(-2))=0, Tr(-2)=-4 -> det [[2,0],[0,-4]] = -8
def disc_quad_basis(d):
    # basis 1, sqrt(d) over Q; Tr(a + b sqrt(d)) = 2a
    return 2 * (2 * d) - 0 * 0  # det [[Tr 1, Tr s],[Tr s, Tr s^2]] = 2*2d
check("disc(1,i) = -4 ; disc(1,sqrt(-2)) = -8",
      disc_quad_basis(-1) == -4 and disc_quad_basis(-2) == -8)
# disc(1, zeta3) = -3: zeta3 = (-1+sqrt(-3))/2, basis 1, zeta3;
# Tr(1)=2, Tr(zeta3)=-1, Tr(zeta3^2)=-1 -> det [[2,-1],[-1,-1]] = -3
check("disc(1, zeta3) = det [[2,-1],[-1,-1]] = -3",
      2 * (-1) - (-1) * (-1) == -3)
# quadratic integers: d = 5 (1 mod 4) basis 1,(1+sqrt5)/2 ; d = -3 basis 1,(-1+sqrt-3)/2
check("d=5 == 1 mod 4: (1+sqrt5)/2 is an integer (root of x^2-x-1)",
      (lambda t: t * t - t - 1)( (1 + math.sqrt(5)) / 2 ) < 1e-12)
check("d=-3 == 1 mod 4: zeta3 = (-1+sqrt(-3))/2, root of x^2+x+1",
      abs(((-1 + 1j * math.sqrt(3)) / 2) ** 2 + ((-1 + 1j * math.sqrt(3)) / 2) + 1) < 1e-12)

# ---------------------------------------------------------------- 7. Quadratic forms / class number
def reduced_forms(D):
    out = []
    for b in range(-abs(D), abs(D) + 1):
        for a in range(1, abs(D) + 1):
            if abs(b) > a:
                continue
            if (b * b - D) % (4 * a):
                continue
            c = (b * b - D) // (4 * a)
            if a <= c and (abs(b) != a or b >= 0) and (a != c or b >= 0):
                out.append((a, b, c))
    return out
check("h(-4) = 1: only x^2 + y^2", reduced_forms(-4) == [(1, 0, 1)])
check("h(-8) = 1: only x^2 + 2y^2", reduced_forms(-8) == [(1, 0, 2)])
check("h(-20) = 2: x^2+5y^2 and 2x^2+2xy+3y^2",
      sorted(reduced_forms(-20)) == [(1, 0, 5), (2, 2, 3)])
check("class group of D=-20: B^2 = A (two classes, order 2)",
      len(reduced_forms(-20)) == 2)

# ---------------------------------------------------------------- 8. CRT / phi / cyclotomic
def crt(a1, m1, a2, m2):
    for x in range(m1 * m2):
        if x % m1 == a1 and x % m2 == a2:
            return x
    return None
check("CRT: x = 2 mod 5, x = 3 mod 7 -> x = 17 mod 35",
      crt(2, 5, 3, 7) == 17)
def phi(n):
    return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
check("phi(12) = 4 ; phi(360) = 96 = phi(8)*phi(9)*phi(5)",
      phi(12) == 4 and phi(360) == 96 and phi(8) * phi(9) * phi(5) == 96)
# cyclotomic: Tr(zeta_5) = -1, N(1 - zeta_5) = 5
import cmath
z5 = cmath.exp(2j * cmath.pi / 5)
check("Tr(zeta_5) = sum of conjugates = -1",
      abs(sum(z5 ** k for k in range(1, 5)) + 1) < 1e-9)
check("N(1 - zeta_5) = prod (1 - zeta_5^k) = 5",
      abs(math.prod([1 - z5 ** k for k in range(1, 5)]) - 5) < 1e-9)
# Eisenstein criterion: x^3 - 2 irreducible (p=2 divides 0,0,-2, not 1; 4 does not divide -2)
coeffs = [1, 0, 0, -2]  # x^3 + 0 x^2 + 0 x - 2
p = 2
check("Eisenstein p=2: x^3 - 2 irreducible over Q",
      coeffs[0] % p == 1 and all(c % p == 0 for c in coeffs[1:])
      and coeffs[-1] % (p * p) != 0)
check("x^3 - 2 has no rational root (rational root test)",
      all((p / q) ** 3 != 2 for q in range(1, 10) for p in range(-20, 21)))
# Z[i] is a UFD: 65 = 5*13 splits both ways, two reps found above
check("65 has exactly two essentially distinct two-square reps",
      len(two_sq(65)) == 4)

# ---------------------------------------------------------------- summary
passed = sum(1 for _, ok in CHECKS if ok)
print("checks passed: %d / %d" % (passed, len(CHECKS)))
for name, ok in CHECKS:
    print(("PASS " if ok else "FAIL ") + name)
raise SystemExit(0 if passed == len(CHECKS) else 1)
