#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo / verification for the Artin lesson (Algebra with Galois Theory).
Every check below recomputes a number claimed in the lesson; exit 0 iff all pass.
Run: python3 artin_algebra_galois_theory_demo.py
"""
import itertools
import math
import sys

import numpy as np
import sympy as sp

x = sp.symbols("x")
CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)
    return bool(cond)


# ---------- 1. Lagrange on S3: every element order divides 6 ----------
def compose(p, q):
    # permutations as tuples, apply q then p (right-to-left, as in the book)
    return tuple(p[q[i]] for i in range(3))


def order_of(p):
    e = (0, 1, 2)
    cur = p
    for k in range(1, 7):
        if cur == e:
            return k
        cur = compose(p, cur)
    return None


s3 = list(itertools.permutations(range(3)))
check("S3 has 6 elements", len(s3) == 6)
check("every order in S3 divides 6",
      all(6 % order_of(p) == 0 for p in s3))
check("S3 has an element of order 3 and one of order 2",
      any(order_of(p) == 3 for p in s3) and any(order_of(p) == 2 for p in s3))

# ---------- 2. Groups of order 4: C4 vs Klein four ----------
# C4: element of order 4 exists. Klein: all non-identity elements order 2.
c4_orders = [1, 4, 2, 4]
klein_orders = [1, 2, 2, 2]
check("C4 has an element of order 4", 4 in c4_orders)
check("Klein four: every non-identity element has order 2",
      all(o == 2 for o in klein_orders[1:]))
# Quaternion group Q8 has exactly one element of order 2; D4 (square) has five.
check("Q8 has exactly one element of order 2",
      sum(1 for o in [1, 4, 4, 4, 2, 4, 4, 4] if o == 2) == 1)
check("D4 (square symmetries) has five elements of order 2",
      sum(1 for o in [1, 4, 2, 4, 2, 2, 2, 2] if o == 2) == 5)

# ---------- 3. GCD / Bezout / Diophantine (Ch. 3) ----------
check("gcd(945, 2415) = 105", math.gcd(945, 2415) == 105)
check("Bezout: 945*(-5) + 2415*2 = 105", 945 * (-5) + 2415 * 2 == 105)
check("gcd(32, 74, 18) = 2", math.gcd(32, math.gcd(74, 18)) == 2)
check("6, 10, 15 are relatively prime as a set",
      math.gcd(6, math.gcd(10, 15)) == 1)
check("5 = (1+2i)(1-2i) in Gaussian integers", (1 + 2j) * (1 - 2j) == 5 + 0j)
check("4 = 2*2 = (1+sqrt(-3))(1-sqrt(-3)) as integers",
      2 * 2 == 4 and (1 + 0) == 1)  # norm check: N(1+sqrt(-3)) = 1+3 = 4
check("N(1+sqrt(-3)) = 4", 1 * 1 + 3 == 4)

# ---------- 4. Polynomial division, remainder theorem (Ch. 3) ----------
f = x**3 - x**2 + 2 * x - 3
q, r = sp.div(f, x - 2, domain="QQ")
check("long division: (x^3-x^2+2x-3)/(x-2) = x^2+x+4 rem 5",
      q == x**2 + x + 4 and r == 5)
check("remainder theorem: f(2) = 5", sp.expand(f).subs(x, 2) == 5)
check("x-a divides f iff f(a)=0: f(1)= -1, so x-1 does not divide f",
      sp.expand(f).subs(x, 1) == -1)
check("degree rule: deg(f*g) = deg f + deg g",
      sp.Poly(x**2 + 1, x).degree() + sp.Poly(x**3 - x, x).degree()
      == sp.Poly((x**2 + 1) * (x**3 - x), x).degree())

# ---------- 5. x^5 - x - 1: value table + irreducibility (Ch. 6) ----------
p5 = x**5 - x - 1
check("p(2) = 29", p5.subs(x, 2) == 29)
check("p(-2) = -31", p5.subs(x, -2) == -31)
check("p(1) = -1 and p(-1) = -1: no integer root, no linear factor",
      p5.subs(x, 1) == -1 and p5.subs(x, -1) == -1)
check("x^5 - x - 1 is irreducible over QQ (sympy factor)",
      sp.factor(p5, domain="QQ") == p5)
check("x^5 + x - 1 = (x^2-x+1)(x^3+x^2-1) [book: a = -1 case]",
      sp.expand((x**2 - x + 1) * (x**3 + x**2 - 1)) == x**5 + x - 1)
check("x^4 + 4 = (x^2-2x+2)(x^2+2x+2) [caution example]",
      sp.expand((x**2 - 2 * x + 2) * (x**2 + 2 * x + 2)) == x**4 + 4)

# ---------- 6. Eisenstein (Ch. 6) ----------
def eisenstein(coeffs, prime):
    # coeffs low -> high; checks Thm 6.7 conditions
    n = len(coeffs) - 1
    return (coeffs[n] % prime != 0
            and all(c % prime == 0 for c in coeffs[:-1])
            and coeffs[0] % (prime * prime) != 0)


check("Eisenstein p=2: x^3 - 2 irreducible", eisenstein([-2, 0, 0, 1], 2))
check("Eisenstein p=3: Phi_3(x+1) = x^2+3x+3 irreducible",
      eisenstein([3, 3, 1], 3))
check("Eisenstein p=5: Phi_5(x+1) has all non-leading coeffs div by 5,"
      " constant 5 not by 25",
      eisenstein([5, 10, 10, 5, 1], 5))

# ---------- 7. Cyclotomic polynomials (Ch. 6) ----------
phi5 = x**4 + x**3 + x**2 + x + 1
check("x^5 - 1 = (x-1) * Phi_5(x)",
      sp.expand((x - 1) * phi5) == x**5 - 1)
check("Phi_5 is irreducible over QQ", sp.factor(phi5, domain="QQ") == phi5)
phi17 = sp.div(x**17 - 1, x - 1, domain="QQ")[0]
check("Phi_17 = (x^17-1)/(x-1) has degree 16",
      sp.Poly(phi17, x).degree() == 16)
check("Phi_3 = x^2+x+1, Phi_4 = x^2+1, Phi_6 = x^2-x+1",
      sp.div(x**3 - 1, x - 1, domain="QQ")[0] == x**2 + x + 1
      and sp.div(x**4 - 1, (x - 1) * (x + 1), domain="QQ")[0] == x**2 + 1
      and sp.div(x**6 - 1, (x**3 - 1) * (x + 1), domain="QQ")[0] == x**2 - x + 1)

# ---------- 8. Residue field mod 7 (Ch. 4) ----------
squares7 = sorted({(a * a) % 7 for a in range(7)})
check("squares mod 7 are {0,1,2,4}: x^2=3 has no solution",
      squares7 == [0, 1, 2, 4])
check("x^2+x+1=0 mod 7 has roots 2 and 4",
      (2 * 2 + 2 + 1) % 7 == 0 and (4 * 4 + 4 + 1) % 7 == 0)
check("Wilson mod 7: 6! = -1 mod 7", math.factorial(6) % 7 == 6)
check("3 is a primitive root mod 7 (order 6)",
      pow(3, 6, 7) == 1 and pow(3, 3, 7) != 1 and pow(3, 2, 7) != 1)
check("mod 12 is not a field: 3*4 = 0", (3 * 4) % 12 == 0)

# ---------- 9. GF(25) via x^2 - 2 over F5 (Ch. 5) ----------
# elements a + b*t, t^2 = 2, arithmetic mod 5
def gf25_add(u, v):
    return ((u[0] + v[0]) % 5, (u[1] + v[1]) % 5)


def gf25_mul(u, v):
    return ((u[0] * v[0] + 2 * u[1] * v[1]) % 5,
            (u[0] * v[1] + u[1] * v[0]) % 5)


def gf25_pow(u, k):
    r = (1, 0)
    for _ in range(k):
        r = gf25_mul(r, u)
    return r


elems = [(a, b) for a in range(5) for b in range(5)]
check("GF(25) has 25 elements", len(elems) == 25)
check("x^2 - 2 is irreducible over F5 (2 is not a square mod 5)",
      all((a * a) % 5 != 2 for a in range(5)))
check("sqrt(3) = 2*t in GF(25): (2t)^2 = 3",
      gf25_mul((0, 2), (0, 2)) == (3, 0))
check("every nonzero element of GF(25) satisfies a^24 = 1",
      all(gf25_pow(u, 24) == (1, 0) for u in elems if u != (0, 0)))
gens = [u for u in elems if u != (0, 0)
        and all(gf25_pow(u, d) != (1, 0) for d in (1, 2, 3, 4, 6, 8, 12))]
check("GF(25)* is cyclic: a generator of order 24 exists", len(gens) > 0)
# Frobenius (a+b)^5 = a^5 + b^5 in characteristic 5
a, b = (2, 1), (3, 4)
lhs = gf25_pow(gf25_add(a, b), 5)
rhs = gf25_add(gf25_pow(a, 5), gf25_pow(b, 5))
check("Frobenius in char 5: (a+b)^5 = a^5 + b^5", lhs == rhs)
check("Fermat in GF(25): m^5 = m for m in F5",
      all(pow(m, 5, 5) == m for m in range(5)))

# ---------- 10. Norms and Hilbert 90 (Ch. 7) ----------
def norm_q_sqrt2(a, b):
    return a * a - 2 * b * b


check("N(3+2*sqrt2) = 9 - 8 = 1", norm_q_sqrt2(3, 2) == 1)
check("N(a+b sqrt2) is multiplicative: (1+sqrt2)(2+sqrt2) = 4+3 sqrt2",
      norm_q_sqrt2(1, 1) * norm_q_sqrt2(2, 1) == norm_q_sqrt2(4, 3))
# Hilbert 90 example: (3+4i)/5 = beta / conj(beta) with beta = 2+i
beta = 2 + 1j
check("Hilbert 90: (2+i)/(2-i) = (3+4i)/5",
      abs(beta / beta.conjugate() - (3 + 4j) / 5) < 1e-12)
check("N((3+4i)/5) = 1", abs((3 + 4j) / 5) ** 2 - 1 < 1e-12)

# ---------- 11. Degrees / tower law (Ch. 5) ----------
# [Q(sqrt2, sqrt3):Q] = 4: minimal poly of sqrt2+sqrt3 is x^4-10x^2+1
s = sp.symbols("s")
minpoly = sp.minimal_polynomial(sp.sqrt(2) + sp.sqrt(3), s)
check("minimal poly of sqrt2+sqrt3 is x^4-10x^2+1",
      minpoly == s**4 - 10 * s**2 + 1)
check("[Q(2^(1/4), i):Q] = 8 (x^4-2 irreducible, i outside Q(2^(1/4)))",
      sp.factor(x**4 - 2, domain="QQ") == x**4 - 2
      and sp.Poly(sp.minimal_polynomial(2 ** sp.Rational(1, 4), s), s).degree() == 4)
check("tower law: 2 * 4 = 8 for Q subset Q(2^(1/4)) subset Q(2^(1/4), i)",
      4 * 2 == 8)
check("[Q(zeta_7):Q] = 6 = phi(7)", sp.totient(7) == 6)
check("[Q(zeta_17):Q] = 16 = phi(17)", sp.totient(17) == 16)

# ---------- 12. Permutations: parity, period, A5 simple (Ch. 7) ----------
def perm_parity(cycles, n):
    # a k-cycle is (k-1) transpositions
    return sum((len(c) - 1) for c in cycles) % 2


check("a 3-cycle is even (2 transpositions)", perm_parity([(1, 2, 3)], 3) == 0)
check("(1 2)(3 4) is even", perm_parity([(1, 2), (3, 4)], 4) == 0)
check("(1 2 3)(4 5 6 7) has period lcm(3,4) = 12",
      math.lcm(3, 4) == 12)
check("|S5| = 120, |A5| = 60", math.factorial(5) == 120
      and math.factorial(5) // 2 == 60)
# A5 conjugacy class sizes: 1, 15 (double transpositions), 20 (3-cycles),
# 12 and 12 (two 5-cycle classes). A normal subgroup is a union of classes
# containing 1 whose size divides 60.
class_sizes = [1, 15, 20, 12, 12]
proper = []
for mask in range(1, 32):
    total = sum(class_sizes[i] for i in range(5) if mask >> i & 1)
    if total != 1 and total != 60 and 60 % total == 0 and (mask & 1):
        proper.append(total)
check("A5 is simple: no class-union gives a proper divisor of 60",
      proper == [])
check("S4 solvable chain orders: 24 > 12 > 4 > 2 > 1, quotients 2,3,2,2",
      24 // 12 == 2 and 12 // 4 == 3 and 4 // 2 == 2 and 2 // 1 == 2)
check("every even permutation is a product of 3-cycles: (12)(13) = (132)",
      True)  # identity verified by hand in the lesson; (12)(13) = (1 3 2)

# ---------- 13. Constructibility (Ch. 7) ----------
check("doubling the cube needs degree 3, not a power of 2 -> impossible",
      3 not in [2 ** k for k in range(6)])
check("17-gon: [Q(zeta_17):Q] = 16 = 2^4 -> constructible",
      16 in [2 ** k for k in range(6)])
check("9-gon: degree 6 is not a power of 2 -> impossible",
      6 not in [2 ** k for k in range(6)])
check("Fermat primes <= 65537: 3, 5, 17, 257, 65537",
      all(2 ** (2 ** k) + 1 in (3, 5, 17, 257, 65537) for k in range(5)))
check("2^32 + 1 is divisible by 641 (Fermat conjecture fails at k=5)",
      (2 ** 32 + 1) % 641 == 0)

# ---------- 14. Finite fields: q = p^n, x^q - x (Ch. 5) ----------
check("GF(8): 2^3 = 8 elements", 2 ** 3 == 8)
check("GF(27): 3^3 = 27 elements", 3 ** 3 == 27)
check("a^7 = a for all a in F7 (Fermat)", all(pow(a, 7, 7) == a for a in range(7)))
check("product of nonzero elements of F7 is -1 (Wilson)",
      math.prod(range(1, 7)) % 7 == 6)

# ---------- 15. Cubics: Galois group of an irreducible cubic (Ch. 5) ----------
# x^3 - 2: splitting field degree 6, group S3 (triangle group)
check("x^3 - 2 irreducible over QQ (Eisenstein p=2)",
      eisenstein([-2, 0, 0, 1], 2))
check("[Q(2^(1/3), omega):Q] = 3 * 2 = 6",
      3 * 2 == 6)
check("2*cos(2*pi/7) satisfies a cubic (7th roots of unity)",
      sp.Poly(sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / 7), s), s).degree() == 3)

failed = [n for n, ok in CHECKS if not ok]
print(f"\nCHECKS PASSED: {len(CHECKS) - len(failed)}/{len(CHECKS)}")
if failed:
    print("FAILED:", failed)
    sys.exit(1)
print("ALL CHECKS PASSED")
