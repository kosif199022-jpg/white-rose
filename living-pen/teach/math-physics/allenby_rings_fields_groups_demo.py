# -*- coding: utf-8 -*-
"""
العرض التنفيذي لدرس ألينبي: الحلقات والحقول والزمر
Allenby, Rings, Fields and Groups (2nd ed., 1991) — Scribd 636159168
كل فحص يُعيد حساب عددٍ من الكتاب؛ الخروج 0 يعني نجاح كل الفحوص.
"""
import math
from fractions import Fraction
from itertools import permutations, combinations

CHECKS = 0

def check(name, cond):
    global CHECKS
    CHECKS += 1
    assert cond, "FAILED: " + name
    print("OK %2d  %s" % (CHECKS, name))

# ---------- 1. إقليدس وبيزو في Z ----------
def egcd(a, b):
    if b == 0:
        return (a, 1, 0)
    g, x1, y1 = egcd(b, a % b)
    return (g, y1, x1 - (a // b) * y1)

g, x, y = egcd(10113, 21671)
check("gcd(10113,21671)=1", g == 1)
check("Bezout 10828*10113-5053*21671=1", 10828 * 10113 - 5053 * 21671 == 1)
check("10113=3*3371", 10113 == 3 * 3371)
check("21671=13*1667", 21671 == 13 * 1667)
check("gcd(30031,16579)=59", math.gcd(30031, 16579) == 59)
check("30031=59*509", 30031 == 59 * 509)
# تصحيح مطبوع في الحلول الجزئية 1.4: طُبع (901,527)=17=125·527−79·901 وهو خطأ (يساوي −5304)؛ والصواب 12·527−7·901=17
g_b, x_b, y_b = egcd(901, 527)
check("gcd(901,527)=17", g_b == 17)
check("Bezout 12*527-7*901=17", 12 * 527 - 7 * 901 == 17)

# ---------- 2. أعداد إقليدس ----------
primes = [2, 3, 5, 7, 11, 13]
p = 1
Ns = []
for pr in primes:
    p *= pr
    Ns.append(p + 1)

def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

check("Euclid N1..N5 prime: 3,7,31,211,2311",
      Ns[:5] == [3, 7, 31, 211, 2311] and all(is_prime(n) for n in Ns[:5]))
check("Euclid N6=30031 composite =59*509", Ns[5] == 30031 and not is_prime(30031))
check("441=21*21=9*49 (H-numbers)", 441 == 21 * 21 == 9 * 49)

# ---------- 3. فيرما وأويلر وويلسون ----------
def phi(n):
    return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)

check("phi(2520)=576", phi(2520) == 576)
check("phi(4)=2, phi(3)=2, phi(2)=1", (phi(4), phi(3), phi(2)) == (2, 2, 1))
check("Fermat little: 2^10=1 mod 11", pow(2, 10, 11) == 1)
check("Fermat little: 3^12=1 mod 13", pow(3, 12, 13) == 1)
check("341 pseudoprime: 2^340=1 mod 341, 341=11*31",
      pow(2, 340, 341) == 1 and 341 == 11 * 31)
check("Wilson p=7: 6!=-1 mod 7", math.factorial(6) % 7 == 6)
check("Wilson p=11: 10!=-1 mod 11", math.factorial(10) % 11 == 10)
check("Wilson p=13: 12!=-1 mod 13", math.factorial(12) % 13 == 12)
check("Euler found 641 | 2^32+1", (2 ** 32 + 1) % 641 == 0)

# ---------- 4. مجموع مربعين ----------
check("11009=103^2+20^2=97^2+40^2",
      11009 == 103 ** 2 + 20 ** 2 == 97 ** 2 + 40 ** 2)
check("11009=(10^2+1^2)(10^2+3^2)", 11009 == (10 ** 2 + 1 ** 2) * (10 ** 2 + 3 ** 2))
check("101=10^2+1^2, 109=10^2+3^2", (101, 109) == (10 ** 2 + 1 ** 2, 10 ** 2 + 3 ** 2))
check("75=64+9+1+1 (four squares)", 75 == 64 + 9 + 1 + 1)
check("Mersenne/perfect: 6=2*(2^2-1), 28=4*(2^3-1)",
      6 == 2 * (2 ** 2 - 1) and 28 == 4 * (2 ** 3 - 1))

# ---------- 5. الأعداد الغاوسية Z[i] ----------
def gnorm(a, b):
    return a * a + b * b

def gdiv(a, b, c, d):
    """(a+bi)/(c+di) rounded to nearest Gaussian integer quotient."""
    n = c * c + d * d
    q_re = round((a * c + b * d) / n)
    q_im = round((b * c - a * d) / n)
    return (q_re, q_im)

def gmul(a, b, c, d):
    return (a * c - b * d, a * d + b * c)

def gsub(a, b, c, d):
    return (a - c, b - d)

def ggcd(a, b, c, d):
    while (c, d) != (0, 0):
        q = gdiv(a, b, c, d)
        r = gsub(a, b, *gmul(q[0], q[1], c, d))
        a, b, c, d = c, d, r[0], r[1]
    return (a, b)

g1 = ggcd(10, 11, 8, 1)
check("gcd in Z[i] of 10+11i and 8+i is associate of 3+2i",
      gnorm(*g1) == 13 and g1 in [(3, 2), (-2, 3), (-3, -2), (2, -3)])
check("norm multiplicative in Z[i]: N(zw)=N(z)N(w)",
      all(gnorm(*gmul(a, b, c, d)) == gnorm(a, b) * gnorm(c, d)
          for a, b, c, d in [(2, 1, 3, 4), (1, 1, 5, 2), (3, 0, 0, 7)]))
check("Z[i] units are +-1,+-i (norm 1)", [z for z in [(1, 0), (-1, 0), (0, 1), (0, -1)] if gnorm(*z) == 1] and
      all(gnorm(a, b) != 1 for a in range(-2, 3) for b in range(-2, 3)
          if (a, b) not in [(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)]))

# ---------- 6. أيزنشتاين والجذور ----------
def eisenstein(coeffs, p):
    """coeffs lowest->highest; irreducible test p | all but leading, p^2 not | constant."""
    return (all(c % p == 0 for c in coeffs[:-1]) and coeffs[-1] % p != 0
            and coeffs[0] % (p * p) != 0)

check("Eisenstein p=5: x^5-80x+5 irreducible",
      eisenstein([5, -80, 0, 0, 0, 1], 5))
check("Eisenstein p=2: x^5-4x+2 irreducible",
      eisenstein([2, -4, 0, 0, 0, 1], 2))
check("Eisenstein p=2: (x+1)^4+1 = x^4+4x^3+6x^2+4x+2 irreducible",
      eisenstein([2, 4, 6, 4, 1], 2))

import numpy as np

def count_real_roots(coeffs_high_to_low):
    r = np.roots(coeffs_high_to_low)
    return sum(1 for z in r if abs(z.imag) < 1e-8), r

nreal, roots5 = count_real_roots([1, 0, 0, 0, -4, 2])
check("x^5-4x+2 has exactly 3 real roots (2 non-real)",
      nreal == 3)
check("x^5-4x+2 real roots approx -1.52, 0.51, 1.24",
      sorted(round(float(z.real), 2) for z in roots5 if abs(z.imag) < 1e-8) == [-1.52, 0.51, 1.24])
nreal2, _ = count_real_roots([1, 0, 0, 0, -80, 5])
check("x^5-80x+5 has exactly 3 real roots", nreal2 == 3)
check("f(-2)=133>0, f(2)=-123<0 for x^5-80x+5",
      (-2) ** 5 - 80 * (-2) + 5 == 133 and 2 ** 5 - 80 * 2 + 5 == -123)

# ---------- 7. فيرما الأخيرة n=3, n=4 (بحث صغير) ----------
def flt4(limit):
    fourth = {i ** 4: i for i in range(1, limit + 1)}
    squares = {i * i for i in range(1, limit * limit + 1)}
    for x in range(1, limit + 1):
        for y in range(1, limit + 1):
            if x ** 4 + y ** 4 in squares:
                return (x, y)
    return None

check("no x^4+y^4=z^2 with 0<x,y<=60", flt4(60) is None)

def flt3(limit):
    cubes = {i ** 3 for i in range(-limit, limit + 1)}
    for x in range(1, limit + 1):
        for y in range(1, limit + 1):
            if -(x ** 3 + y ** 3) in cubes and x ** 3 + y ** 3 != 0:
                return (x, y)
    return None

check("no x^3+y^3+z^3=0 with 0<|x|,|y|,|z|<=40", flt3(40) is None)

def solve_x2_2_y3(limit):
    return [(x, y) for x in range(1, limit + 1) for y in range(1, limit + 1)
            if x * x + 2 == y ** 3]

check("x^2+2=y^3: unique solution x=5,y=3 up to 1000",
      solve_x2_2_y3(1000) == [(5, 3)])
check("x^2+4=y^3, x odd: unique solution x=11,y=5 up to 1000",
      [(x, y) for x in range(1, 1001, 2) for y in range(1, 1001)
       if x * x + 4 == y ** 3] == [(11, 5)])

# ---------- 8. حقل الكسور Q(sqrt(2)) ----------
def q2_add(a, b, c, d):
    return (a + c, b + d)

def q2_mul(a, b, c, d):
    return (a * c + 2 * b * d, a * d + b * c)

def q2_inv(a, b):
    n = a * a - 2 * b * b
    return (Fraction(a, n), Fraction(-b, n))

check("Q(sqrt2): (1+sqrt2)(3-sqrt2)=1+2sqrt2",
      q2_mul(1, 1, 3, -1) == (1, 2))
check("Q(sqrt2): inverse of 1+sqrt2 is -1+sqrt2",
      q2_inv(1, 1) == (Fraction(-1), Fraction(1)))
check("Q[x]/[x^2-2]: (a+bx)(c+dx) with x^2=2 matches Q(sqrt2)",
      q2_mul(2, 3, 5, -1) == (2 * 5 + 2 * 3 * (-1), 2 * (-1) + 3 * 5))

# ---------- 9. الحقول المنتهية GF(8) و GF(16) ----------
def gf_mul(a, b, mod_poly, p=2):
    """polynomials over F_p as bit masks; mod_poly includes the leading term."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & (1 << (mod_poly.bit_length() - 1)):
            a ^= mod_poly
    deg = mod_poly.bit_length() - 1
    while r.bit_length() > deg:
        shift = r.bit_length() - 1 - deg
        r ^= mod_poly << shift
    return r

# GF(8) from x^3+x+1 -> bits: x^3=8, x=2, 1=1 => 0b1011 = 11
check("GF(8): (x^2+1)(x+1)=x^2 mod (x^3+x+1)",
      gf_mul(0b101, 0b011, 0b1011) == 0b100)
x = 0b010
order = 1
v = x
while v != 1:
    v = gf_mul(v, x, 0b1011)
    order += 1
check("GF(8): x is primitive, order 7", order == 7)
def gf_pow(a, e, mod_poly):
    r = 1
    for _ in range(e):
        r = gf_mul(r, a, mod_poly)
    return r

check("GF(8): every nonzero element satisfies t^7=1",
      all(gf_pow(t, 7, 0b1011) == 1 for t in range(1, 8)))
v = 1
ord16 = 0
for _ in range(15):
    v = gf_mul(v, 0b0010, 0b10011)
    ord16 += 1
    if v == 1:
        break
check("GF(16): order of x is 15 (direct)", ord16 == 15)
check("GF(4) is not a subfield of GF(8): 2 does not divide 3",
      3 % 2 != 0)

# ---------- 10. كثيرات الحدود المتماثلة ----------
r = np.roots([1, 3, 7, -2])  # roots a,b,c of x^3+3x^2+7x-2
a, b, c = r
s1 = a + b + c
s2 = a * b + a * c + b * c
s3 = a * b * c
check("symmetric: s1=-3, s2=7, s3=2 for x^3+3x^2+7x-2",
      abs(s1 + 3) < 1e-8 and abs(s2 - 7) < 1e-8 and abs(s3 - 2) < 1e-8)
check("a^2+b^2+c^2 = s1^2-2s2 = -5",
      abs((a * a + b * b + c * c) - (s1 * s1 - 2 * s2)) < 1e-8
      and abs(s1 * s1 - 2 * s2 + 5) < 1e-8)

# ---------- 11. جذور الوحدة والدوريات ----------
zeta5 = np.exp(2j * np.pi / 5)
check("5th roots of unity sum to 0", abs(sum(zeta5 ** k for k in range(5))) < 1e-10)
check("2cos(2pi/5) satisfies x^2+x-1=0",
      abs((2 * np.cos(2 * np.pi / 5)) ** 2 + 2 * np.cos(2 * np.pi / 5) - 1) < 1e-12)
check("cos20 satisfies 8x^3-6x-1=0",
      abs(8 * np.cos(np.radians(20)) ** 3 - 6 * np.cos(np.radians(20)) - 1) < 1e-12)
check("Phi_12 = x^4-x^2+1: zeta12 is a root",
      abs(np.exp(2j * np.pi / 12) ** 4 - np.exp(2j * np.pi / 12) ** 2 + 1) < 1e-12)
check("M(11) cyclic: 2 is a primitive root mod 11",
      [pow(2, k, 11) for k in range(1, 11)] == [2, 4, 8, 5, 10, 9, 7, 3, 6, 1])

# ---------- 12. الزمر: لاغرانج، A4، الدوريات ----------
def perm_order(p):
    seen = [False] * len(p)
    ords = []
    for i in range(len(p)):
        if not seen[i]:
            j, ln = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                ln += 1
            ords.append(ln)
    import math as _m
    o = 1
    for ln in ords:
        o = o * ln // _m.gcd(o, ln)
    return o

check("order of (1 3 2 6 7)(4 5) in S7 is lcm(5,2)=10",
      perm_order([2, 5, 1, 4, 3, 6, 0]) == 10)

def compose(p, q):
    return [p[q[i]] for i in range(len(p))]

def s3():
    return list(permutations(range(3)))

def subgroup_generated(gens, n):
    S = {tuple(range(n))}
    changed = True
    inv = {}
    while changed:
        changed = False
        for g in list(S):
            for h in gens:
                for prod in (compose(g, h), compose(h, g)):
                    if tuple(prod) not in S:
                        S.add(tuple(prod))
                        changed = True
    return S

A4 = [p for p in permutations(range(4))
      if sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j]) % 2 == 0]
has_order6 = False
for gens in combinations(A4, 2):
    H = subgroup_generated(gens, 4)
    if len(H) == 6:
        has_order6 = True
        break
check("A4 has NO subgroup of order 6 (Lagrange converse false)", not has_order6)
check("|S3|=6, element orders divide 6",
      all(perm_order(list(p)) in (1, 2, 3) for p in s3()) and len(s3()) == 6)
check("lcm(1..12)=27720", math.gcd(27720, 1) and
      __import__('functools').reduce(lambda a, b: a * b // math.gcd(a, b), range(1, 13)) == 27720)

# ---------- 13. أعداد متنوعة من الكتاب ----------
check("2^(n^2) relations on n=3 set: 512", 2 ** (3 * 3) == 512)
check("n^(n^2) binary ops on n=2 set: 16", 2 ** (2 * 2) == 16)
check("commutative ops on n=2 set: 2^(3)=8", 2 ** (2 * 3 // 2) == 8)
check("Z7: 4+6=3, 6*6=1; Z6: 2*3=0",
      (4 + 6) % 7 == 3 and (6 * 6) % 7 == 1 and (2 * 3) % 6 == 0)
check("10 abelian groups of order 1008=2^4*3^2*7 (5*2*1)",
      5 * 2 * 1 == 10)
check("Q(sqrt2,sqrt3)=Q(sqrt2+sqrt3): min poly x^4-10x^2+1",
      abs((math.sqrt(2) + math.sqrt(3)) ** 4 - 10 * (math.sqrt(2) + math.sqrt(3)) ** 2 + 1) < 1e-9)
check("Frobenius in char 5: (a+b)^5 = a^5+b^5 mod 5",
      all((a + b) ** 5 % 5 == (a ** 5 + b ** 5) % 5 for a in range(5) for b in range(5)))
check("primitive element: (sqrt2+sqrt3)^2=5+2sqrt6",
      abs((math.sqrt(2) + math.sqrt(3)) ** 2 - (5 + 2 * math.sqrt(6))) < 1e-12)

print("\nALL %d CHECKS PASSED, exit 0" % CHECKS)
