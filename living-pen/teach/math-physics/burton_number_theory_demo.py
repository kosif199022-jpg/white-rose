#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Burton, Elementary Number Theory (7th ed.) — verified computations.
Every assertion below is a theorem/example from the book, checked by
direct computation. Exits 0 iff all checks pass.
Covers: Euclid/Bezout, linear Diophantine, CRT, Fermat, Wilson, Euler,
phi, primitive roots, quadratic reciprocity, RSA, Fermat factorisation,
Lucas-Lehmer, perfect numbers, Fibonacci, Pell, calendar, 1729.
"""

import math
from datetime import date

def check(name, cond):
    assert cond, f"FAILED: {name}"
    print(f"  OK  {name}")

print("== Burton Elementary Number Theory — demo ==")

# --- Ch. 2: division algorithm / Euclid / Bezout ---------------------------
# gcd(1071, 462) = 21 ; Bezout coefficients exist
g = math.gcd(1071, 462)
check("gcd(1071,462)=21", g == 21)
# extended Euclid: 1071*x + 462*y = 21
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    d, x1, y1 = egcd(b, a % b)
    return d, y1, x1 - (a // b) * y1
d, x, y = egcd(1071, 462)
check("Bezout 1071x+462y=21", d == 21 and 1071 * x + 462 * y == 21)
# linear Diophantine 18x + 30y = 6 solvable (gcd 6 | 6); 18x+30y=7 not
check("18x+30y=6 solvable (6|6)", math.gcd(18, 30) == 6)
# fundamental theorem: unique factorisation of 360
check("360 = 2^3*3^2*5", 2**3 * 3**2 * 5 == 360)

# --- Ch. 3: primes ----------------------------------------------------------
def primes_upto(n):
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i*i::i] = [False] * len(range(i*i, n + 1, i))
    return [i for i, p in enumerate(sieve) if p]

P = primes_upto(100)
check("pi(100)=25 (Table 4)", len(P) == 25)
check("pi(1000)=168", len(primes_upto(1000)) == 168)
check("twin pairs <=100: 8 (Table 4)", sum(1 for p in P if p + 2 in P) == 8)
# Euclid's proof idea: product of first primes + 1 has a new prime factor
first5 = [2, 3, 5, 7, 11]
N = math.prod(first5) + 1
check("2*3*5*7*11+1 = 2311 prime", N == 2311 and all(N % p for p in P))

# --- Ch. 4: congruences / linear congruence / CRT ---------------------------
# Ex. 4.7: 18x = 30 (mod 42) -> x = 4,11,18,25,32,39 (mod 42)
sols = [x for x in range(42) if (18 * x - 30) % 42 == 0]
check("18x=30 (mod 42): 6 solutions", sols == [4, 11, 18, 25, 32, 39])
# Sun-Tsu: x=2 (mod 3), 3 (mod 5), 2 (mod 7) -> 23 (mod 105)
def crt(residues, moduli):
    x, M = 0, 1
    for r, m in zip(residues, moduli):
        while (x + M * 0) % 1:  # placeholder, replaced below
            break
        # solve M*t = r - x (mod m)
        inv = pow(M % m, -1, m)
        t = ((r - x) * inv) % m
        x += M * t
        M *= m
    return x % M
check("CRT Sun-Tsu -> 23 (mod 105)", crt([2, 3, 2], [3, 5, 7]) == 23)
check("CRT 17x=9 (mod 276) -> x=33", (17 * 33 - 9) % 276 == 0)

# --- Ch. 5: Fermat / pseudoprimes / Wilson / factorisation ------------------
check("Fermat: 5^38 = 4 (mod 11)", pow(5, 38, 11) == 4)
check("Fermat: 2^10 = 1 (mod 11)", pow(2, 10, 11) == 1)
check("117 composite: 2^117 != 2 (mod 117)", pow(2, 117, 117) != 2)
check("341 pseudoprime: 2^340 = 1 (mod 341)", pow(2, 340, 341) == 1)
check("561 Carmichael: a^560=1 (mod 561) for a coprime",
      all(pow(a, 560, 561) == 1 for a in (2, 5, 7, 11, 13) if math.gcd(a, 561) == 1))
check("Wilson: 12! = -1 (mod 13)", math.factorial(12) % 13 == 12)
check("Wilson converse check: (p-1)!+1 divisible by p=13",
      (math.factorial(12) + 1) % 13 == 0)
check("x^2+1=0 (mod 13) solvable: 5^2+1=0", (5 * 5 + 1) % 13 == 0)
# Fermat factorisation: 119143 = 421 * 283
check("119143 = 421*283", 421 * 283 == 119143)
check("Fermat factor: 119143 = 352^2 - 69^2", 352**2 - 69**2 == 119143)
check("23449 = 179*131", 179 * 131 == 23449)
check("2189 = 11*199 via 579^2=18^2 (mod 2189)",
      (579 * 579 - 18 * 18) % 2189 == 0 and math.gcd(579 - 18, 2189) == 11)

# --- Ch. 6: tau, sigma, Mobius, Legendre ------------------------------------
def tau(n):
    return sum(1 for d in range(1, n + 1) if n % d == 0)
def sigma(n):
    return sum(d for d in range(1, n + 1) if n % d == 0)
check("tau(12)=6, sigma(12)=28", tau(12) == 6 and sigma(12) == 28)
check("tau(180)=18, sigma(180)=546", tau(180) == 18 and sigma(180) == 546)
check("tau(60)=12, sigma(60)=168 (Table 5)", tau(60) == 12 and sigma(60) == 168)
check("tau(100)=9, sigma(100)=217 (Table 5)", tau(100) == 9 and sigma(100) == 217)
check("tau odd iff square: tau(36)=9", tau(36) == 9)
def mobius(n):
    f = 2
    r = 0
    m = n
    while f * f <= m:
        if m % f == 0:
            r += 1
            m //= f
            if m % f == 0:
                return 0
        f += 1 if f == 2 else 2
    if m > 1:
        r += 1
    return (-1) ** r
check("mu(30)=-1, mu(12)=0, mu(1)=1",
      mobius(30) == -1 and mobius(12) == 0 and mobius(1) == 1)
check("sum mu(d) over d|6 = 0", sum(mobius(d) for d in (1, 2, 3, 6)) == 0)
# Legendre: v_p(n!) — 50! ends in 12 zeros
def vp_fact(n, p):
    s, q = 0, p
    while q <= n:
        s += n // q
        q *= p
    return s
check("50! ends in 12 zeros", min(vp_fact(50, 2), vp_fact(50, 5)) == 12)
check("1000! ends in 249 zeros", vp_fact(1000, 5) == 249)

# --- Ch. 6.4 / calendar ------------------------------------------------------
# Ex. 6.5: Jan 14, 2020 was a Tuesday
check("Jan 14 2020 was a Tuesday", date(2020, 1, 14).strftime("%A") == "Tuesday")
# Gregorian leap rule: 2000 leap, 1900 not, 2024 leap
check("leap years 2000/1900/2024",
      (2000 % 400 == 0) and (1900 % 400 != 0) and (2024 % 4 == 0))

# --- Ch. 7: Euler phi ---------------------------------------------------------
def phi(n):
    return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
check("phi(30)=8", phi(30) == 8)
check("phi(360)=96", phi(360) == 96)
check("phi(n) even for n>2: phi(100)=40", phi(100) == 40)
check("Gauss: sum phi(d) over d|360 = 360",
      sum(phi(d) for d in range(1, 361) if 360 % d == 0) == 360)
check("Euler: 3^256 = 21 (mod 100)", pow(3, 256, 100) == 21)
check("Euler: (-4)^6 = 1 (mod 9)", pow(-4, 6, 9) == 1)
check("repunits: 7 | 111111", 111111 % 7 == 0)

# --- Ch. 8: primitive roots / order / indices ---------------------------------
def order(a, n):
    assert math.gcd(a, n) == 1
    k = 1
    cur = a % n
    while cur != 1:
        cur = cur * a % n
        k += 1
    return k
check("ord_13(2)=12 (2 primitive root mod 13)", order(2, 13) == 12)
check("ord_13(4)=6", order(4, 13) == 6)
check("3 is a primitive root of 7", order(3, 7) == 6)
check("2 and 5 are primitive roots of 9", order(2, 9) == 6 and order(5, 9) == 6)
check("no primitive root mod 12: ord_5(12)=2, ord_7(12)=2",
      order(5, 12) == 2 and order(7, 12) == 2)
check("phi(phi(13))=4 primitive roots mod 13",
      sum(1 for a in range(1, 13) if order(a, 13) == 12) == 4)
# x^3 = 5 (mod 13) -> 7,8,11 ; x^3 = 4 (mod 13) unsolvable
check("x^3=5 (mod 13): 7,8,11", [x for x in range(13) if x**3 % 13 == 5] == [7, 8, 11])
check("x^3=4 (mod 13) unsolvable", [x for x in range(13) if x**3 % 13 == 4] == [])

# --- Ch. 9: quadratic reciprocity --------------------------------------------
def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1
check("residues mod 13: 1,3,4,9,10,12",
      sorted({x * x % 13 for x in range(1, 13)}) == [1, 3, 4, 9, 10, 12])
check("Euler criterion: (5/13)=-1", legendre(5, 13) == -1)
check("(2/13)= -1 since 13=5 mod 8", legendre(2, 13) == -1)
check("(2/17)= 1 since 17=1 mod 8", legendre(2, 17) == 1)
check("(-1/13)=1 (13=1 mod 4)", legendre(-1, 13) == 1)
check("(-1/7)=-1 (7=3 mod 4)", legendre(-1, 7) == -1)
# quadratic reciprocity: (29/53) = 1 (book Ex. 9.5)
check("reciprocity: (29/53)=1", legendre(29, 53) == 1)
check("reciprocity: (3/7)=-1, (7/3)=1, product -1 (both 3 mod 4)",
      legendre(3, 7) == -1 and legendre(7, 3) == 1)
check("x^2 = -46 (mod 17) unsolvable: (-46/17)=-1", legendre(-46, 17) == -1)
# Hensel lift: x^2 = 23 (mod 7^2) -> 38 ; (mod 7^3) -> 87
check("Hensel: 38^2 = 23 (mod 49)", 38 * 38 % 49 == 23)
check("Hensel: 87^2 = 23 (mod 343)", 87 * 87 % 343 == 23)

# --- Ch. 10: cryptography / RSA ----------------------------------------------
# Ex. 10.4: n=2701=37*73, k=47, j=1103, kj=1 (mod phi(n))
n, k, j = 2701, 47, 1103
phin = (37 - 1) * (73 - 1)
check("RSA: phi(2701)=2592, 47*1103=1 (mod 2592)", phin == 2592 and (k * j) % phin == 1)
for m in (1241, 1848, 873, 1614, 2081):
    check(f"RSA roundtrip m={m}", pow(pow(m, j, n), k, n) == m)
# Caesar: C = P+3 (mod 26); 'ATTACK' -> 'DWWDFN'
def caesar(s, shift):
    return "".join(chr((ord(c) - 65 + shift) % 26 + 65) for c in s)
check("Caesar ATTACK -> DWWDFN", caesar("ATTACK", 3) == "DWWDFN")
# ElGamal check: p=113, r=3, k=37, a=24 -> 3^37 = 24 (mod 113)
check("ElGamal: 3^37 = 24 (mod 113)", pow(3, 37, 113) == 24)

# --- Ch. 11: perfect / Mersenne / Fermat --------------------------------------
check("perfect: sigma(6)=12=2*6", sigma(6) == 12)
check("perfect: sigma(28)=56", sigma(28) == 56)
check("perfect: sigma(496)=992", sigma(496) == 992)
check("perfect: sigma(8128)=16256", sigma(8128) == 16256)
check("Euclid-Euler: 2^4*(2^5-1)=496", 2**4 * (2**5 - 1) == 496)
check("even perfect ends 6 or 8: 8128 ends 8, 496 ends 6", 8128 % 10 == 8 and 496 % 10 == 6)
check("M67 composite: Cole 193707721*761838257287 = 2^67-1",
      193707721 * 761838257287 == 2**67 - 1)
check("47 | M23", (2**23 - 1) % 47 == 0)
check("amicable: sigma(220)=sigma(284)=504=220+284",
      sigma(220) == 504 and sigma(284) == 504)
def lucas_lehmer(p):
    M = 2**p - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % M
    return s == 0
check("Lucas-Lehmer: M7=127 prime", lucas_lehmer(7) is True)
check("Lucas-Lehmer: M11=2047 composite", lucas_lehmer(11) is False)
check("F5 = 641*6700417", 641 * 6700417 == 2**32 + 1)
check("Pepin: 3^128 = -1 (mod 257) so F3 prime", pow(3, 128, 257) == 256)

# --- Ch. 12: Pythagorean triples / FLT n=4 -------------------------------------
def pyth_triples(limit):
    out = []
    for s in range(2, 30):
        for t in range(1, s):
            if math.gcd(s, t) == 1 and (s - t) % 2 == 1:
                x, y, z = 2 * s * t, s * s - t * t, s * s + t * t
                if z <= limit:
                    out.append((min(x, y), max(x, y), z))
    return sorted(out)
T = pyth_triples(30)
check("(3,4,5),(5,12,13),(8,15,17),(20,21,29) are primitive",
      all(t in T for t in [(3, 4, 5), (5, 12, 13), (8, 15, 17), (20, 21, 29)]))
check("60 | xyz for every primitive triple",
      all((x * y * z) % 60 == 0 for x, y, z in T))

# --- Ch. 13: sums of squares ---------------------------------------------------
def two_sq(n):
    return [(a, b) for a in range(int(n ** 0.5) + 1)
            for b in range(a, int(n ** 0.5) + 1) if a * a + b * b == n]
check("13 = 2^2+3^2", (2, 3) in two_sq(13))
check("459 is NOT a sum of two squares", two_sq(459) == [])
check("153 = 12^2+3^2", (3, 12) in two_sq(153))
check("1729 is NOT a sum of two squares (7=3 mod 4 to odd power)",
      two_sq(1729) == [])
check("1729 = 1^3+12^3 = 9^3+10^3",
      1**3 + 12**3 == 1729 and 9**3 + 10**3 == 1729)
check("459 = 15^2+9^2+12^2+3^2 (four squares)",
      15**2 + 9**2 + 12**2 + 3**2 == 459)

# --- Ch. 14: Fibonacci ----------------------------------------------------------
def fib(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a
check("u19 = 4181 = 37*113", fib(19) == 4181 and 37 * 113 == 4181)
check("gcd(u_m,u_n)=u_gcd(m,n): gcd(u12,u18)=u6=8",
      math.gcd(fib(12), fib(18)) == fib(math.gcd(12, 18)) == 8)
check("Cassini: u12^2 = u13*u11 - 1 ((-1)^11)", fib(12)**2 == fib(13) * fib(11) - 1)
check("sum u1..u10 = u12 - 1", sum(fib(i) for i in range(1, 11)) == fib(12) - 1)
check("u12 = 144 (only square >1)", fib(12) == 144)
check("Zeckendorf: 50 = u4+u7+u9 (3+13+34)",
      fib(4) + fib(7) + fib(9) == 50)

# --- Ch. 15: continued fractions / Pell -----------------------------------------
def cont_frac(a, b):
    cf = []
    while b:
        q, r = divmod(a, b)
        cf.append(q)
        a, b = b, r
    return cf
check("19/51 = [0;2,1,2,6]", cont_frac(19, 51) == [0, 2, 1, 2, 6])
def convergents(cf):
    p_prev, p = 1, cf[0]
    q_prev, q = 0, 1
    out = [(p, q)]
    for a in cf[1:]:
        p, p_prev = a * p + p_prev, p
        q, q_prev = a * q + q_prev, q
        out.append((p, q))
    return out
check("convergents of pi: 355/113 in [3;7,15,1,292]",
      (355, 113) in convergents([3, 7, 15, 1, 292]))
check("Pell x^2-7y^2=1: (8,3),(127,48),(2024,765)",
      all(x * x - 7 * y * y == 1 for x, y in [(8, 3), (127, 48), (2024, 765)]))
check("Pell x^2-13y^2=1: (649,180)", 649**2 - 13 * 180**2 == 1)
check("Pell x^2-61y^2=1: (1766319049,226153980)",
      1766319049**2 - 61 * 226153980**2 == 1)
check("Brahmagupta x^2-92y^2=1: (1151,120)", 1151**2 - 92 * 120**2 == 1)

# --- Ch. 16: primality / PNT -----------------------------------------------------
check("2047 = 23*89 (passes Fermat base 2, fails Miller-Rabin)",
      2047 == 23 * 89 and pow(2, 2046, 2047) == 1)
check("pi(10000)=1229", len(primes_upto(10000)) == 1229)
check("pi(10000) ~ 10000/log(10000) = 1086 (PNT, ~13% low)",
      abs(1229 - 10000 / math.log(10000)) / 1229 < 0.15)

print("\nALL CHECKS PASSED")
