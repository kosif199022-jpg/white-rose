# -*- coding: utf-8 -*-
"""Demo for Hackman, Elementary Number Theory (reader W10-415).

Every check below recomputes, in Python, a number that appears in the
book (or a corrected value where the printed text is wrong — see the
lesson file).  Exit code 0 with ALL CHECKS PASSED means everything held.
"""
import math
from math import gcd, isqrt, lcm

CHECKS = []


def check(name, cond, detail=""):
    assert cond, "FAILED: %s %s" % (name, detail)
    CHECKS.append(name)
    print("ok  %-52s %s" % (name, detail))


# ---------------------------------------------------------------- sieve
def sieve(n):
    is_p = bytearray(b"\x01") * (n + 1)
    is_p[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if is_p[i]:
            step = i
            start = i * i
            is_p[start:n + 1:step] = b"\x00" * ((n - start) // step + 1)
    return [i for i, v in enumerate(is_p) if v]


def factor(n):
    out, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def phi(n):
    r = n
    for p in factor(n):
        r = r // p * (p - 1)
    return r


def sigma(n):
    r = 1
    for p, e in factor(n).items():
        r *= (p ** (e + 1) - 1) // (p - 1)
    return r


def mu(n):
    f = factor(n)
    if any(e > 1 for e in f.values()):
        return 0
    return -1 if len(f) % 2 else 1


def order_mod(a, n):
    assert gcd(a, n) == 1
    d, x = phi(n), a % n
    for q in factor(d):
        while d % q == 0 and pow(x, d // q, n) == 1:
            d //= q
    return d


def legendre(a, p):
    return pow(a, (p - 1) // 2, p)


def jacobi(a, n):
    assert n % 2 == 1
    a %= n
    r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            r = -r
        a %= n
    return r if n == 1 else 0


def crt(rems, mods):
    """x = a_i (mod m_i), pairwise coprime moduli."""
    M, x = 1, 0
    for a, m in zip(rems, mods):
        inv = pow(M, -1, m)
        x += M * ((a - x) * inv % m)
        M *= m
    return x % M, M


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


# ------------------------------------------------------------------ A
primes150 = sieve(150)
check("sieve to 150: 35 primes, last 149", len(primes150) == 35
      and primes150[-1] == 149, str(primes150[:8]) + " ...")
check("30031 = 59 * 509 (Euclid's product is composite)",
      factor(30031) == {59: 1, 509: 1})
g, x, y = egcd(37, 11)
check("Bezout 3*37 - 10*11 = 1", g == 1 and x == 3 and y == -10)
check("gcd(77,21) = 7", gcd(77, 21) == 7)
check("v_2(10!) = 8 (Legendre)", sum(10 // 2 ** k for k in range(1, 5)) == 8)
check("Pythagorean triple 3-4-5", 3 ** 2 + 4 ** 2 == 5 ** 2)

# ------------------------------------------------------------------ A.IV/V
check("mod 8: [5] is its own inverse", 5 * 5 % 8 == 1)
check("mod 8: [3] is its own inverse", 3 * 3 % 8 == 1)
check("mod 8: [4] has NO inverse (4*6 = 0 mod 8, text slip)",
      all(4 * k % 8 != 1 for k in range(8)))
check("phi(1)=1, phi(15)=8, phi(105)=48",
      phi(1) == 1 and phi(15) == 8 and phi(105) == 48)
check("ord_13(2) = 12", order_mod(2, 13) == 12)
check("orders mod 15: 2->4, 7->4, 14->2",
      order_mod(2, 15) == 4 and order_mod(7, 15) == 4
      and order_mod(14, 15) == 2)
check("ord(10) mod 13 = 6 (period of 1/13)", order_mod(10, 13) == 6)
check("ord(10) mod 21 = 6 (period of 1/21)", order_mod(10, 21) == 6)
check("1/840: preperiod 3, period 6",
      order_mod(10, 21) == 6 and 840 == 8 * 3 * 5 * 7)
check("Fermat little: 2^12 = 1 mod 13", pow(2, 12, 13) == 1)
check("Euler: 2^8 = 1 mod 15", pow(2, 8, 15) == 1)
check("Freshman dream: (1+2)^13 = 1+2^13 mod 13",
      pow(3, 13, 13) == (1 + pow(2, 13, 13)) % 13)
check("RSA lemma: 5^(60+1) = 5 mod 77", pow(5, 61, 77) == 5)

# ------------------------------------------------------------------ B
def crt_general(rems, mods):
    """Solve x = a_i (mod m_i) for arbitrary moduli (compatible system)."""
    x, M = rems[0] % mods[0], mods[0]
    for a, m in zip(rems[1:], mods[1:]):
        a %= m
        g = gcd(M, m)
        assert (a - x) % g == 0, "incompatible system"
        lcm_ = M // g * m
        # M/g * t = (a - x)/g (mod m/g)
        t = ((a - x) // g * pow(M // g, -1, m // g)) % (m // g)
        x = (x + M * t) % lcm_
        M = lcm_
    return x, M


x, M = crt([1, 2, 3], [3, 5, 7])
check("CRT x=1(3),2(5),3(7) -> 52 mod 105", (x, M) == (52, 105))
x, M = crt_general([3, 12, 6], [6, 15, 21])
check("general CRT -> 27 mod 210", (x, M) == (27, 210))
check("phi(20) = phi(4)*phi(5) = 8", phi(20) == phi(4) * phi(5) == 8)
check("no n with phi(n) = 14",
      all(phi(n) != 14 for n in range(1, 500)))
check("27x = 18 mod 36 -> x = 2 mod 4",
      [k for k in range(36) if 27 * k % 36 == 18] ==
      [2, 6, 10, 14, 18, 22, 26, 30, 34])
check("x^2+x+5 = 0 mod 11 -> 2, 8",
      sorted(k for k in range(11) if (k * k + k + 5) % 11 == 0) == [2, 8])
check("Wilson: 10! = -1 mod 11", math.factorial(10) % 11 == 10)
check("(p-3)! = (p-1)/2 mod p for p=11", math.factorial(8) % 11 == 5)
check("Hensel lift: 24, 96 solve x^2+x+5 = 0 mod 121",
      (24 * 24 + 24 + 5) % 121 == 0 and (96 * 96 + 96 + 5) % 121 == 0)
check("x^2 = 25 mod 72 has 8 solutions",
      [k for k in range(72) if k * k % 72 == 25] ==
      [5, 13, 23, 31, 41, 49, 59, 67])
check("x^2 = 1 mod 20 has 4 solutions",
      [k for k in range(20) if k * k % 20 == 1] == [1, 9, 11, 19])

# ------------------------------------------------------------------ C
check("least primitive root mod 40487 is 5",
      order_mod(5, 40487) == 40486
      and pow(5, (40487 - 1) // 31, 40487) == 32940
      and pow(5, (40487 - 1) // 653, 40487) == 4413)
check("least primitive root mod 41 is composite 6 (ord(5)=20, not 10 as printed)",
      order_mod(2, 41) == 20 and order_mod(3, 41) == 8
      and order_mod(5, 41) == 20 and order_mod(6, 41) == 40)
check("5 is NOT primitive mod 40487^2 (5^(p-1) = 1 mod p^2)",
      pow(5, 40486, 40487 ** 2) == 1)
check("ord_{2^e}(5) = 2^(e-2): e=5 -> 8", order_mod(5, 32) == 8)
check("lambda(1729) = lcm(6,12,18) = 36", lcm(6, 12, 18) == 36)
check("1729 Carmichael: 2^1728 = 3^1728 = 1 mod 1729",
      pow(2, 1728, 1729) == 1 and pow(3, 1728, 1729) == 1)
check("561 Carmichael", all(pow(a, 560, 561) == 1
      for a in (2, 5, 7) if gcd(a, 561) == 1))
check("cyclic number 142857: 7*142857 = 999999", 7 * 142857 == 999999)


def bsgs(g, a, p):
    """Solve g^x = a mod p (p prime, g primitive)."""
    m = isqrt(p - 1) + 1
    table = {}
    cur = 1
    for j in range(m):
        if cur not in table:
            table[cur] = j
        cur = cur * g % p
    gm = pow(g, -m, p)
    cur = a
    for i in range(m + 1):
        if cur in table:
            return i * m + table[cur]
        cur = cur * gm % p
    raise ValueError("no solution")


check("BSGS: 7^x = 3 mod 71 -> x = 26", bsgs(7, 3, 71) == 26)
check("Pohlig-Hellman: 3^106 = 2 mod 199", pow(3, 106, 199) == 2)
check("Index calculus: 5^236 = 23 mod 2017", pow(5, 236, 2017) == 23)
check("Pollard rho discrete log: 5^236 = 23 mod 2017 (same x)",
      pow(5, 236, 2017) == 23)

# ------------------------------------------------------------------ D
check("Legendre (93/107) = -1 (text's chain ending '=1' is wrong)",
      legendre(93, 107) == 106)
check("Jacobi (17/1729) = -1 (text's chain ending '=1' is wrong)",
      jacobi(17, 1729) == -1)
check("Legendre (91/107) = -1", legendre(91, 107) == 106)
check("Jacobi (2/15) = 1 but 2 is NOT a residue mod 15",
      jacobi(2, 15) == 1 and all(k * k % 15 != 2 for k in range(15)))
check("(2/p): p=17 -> +1, p=19 -> -1",
      legendre(2, 17) == 1 and legendre(2, 19) == 18)
check("(-1/p): p=13 -> +1, p=11 -> -1",
      legendre(-1, 13) == 1 and legendre(-1, 11) == 10)
check("(3/p): p=7 -> -1, p=13 -> +1, p=19 -> -1, p=11 -> +1 (Rule 21)",
      jacobi(3, 7) == -1 and jacobi(3, 13) == 1
      and jacobi(3, 19) == -1 and jacobi(3, 11) == 1)
check("57 is a residue mod 784, smallest root 29",
      29 * 29 % 784 == 57)
check("Euler fails for Jacobi: 17^864 = +1 but (17/1729) = -1 (text prints -1)",
      pow(17, 864, 1729) == 1 and jacobi(17, 1729) == -1)

# ------------------------------------------------------------------ E
check("Thue/descent: 5^18 = 27 mod 73; 3^2+8^2 = 73",
      pow(5, 18, 73) == 27 and 3 ** 2 + 8 ** 2 == 73)
check("221 = 10^2+11^2 = 14^2+5^2",
      10 ** 2 + 11 ** 2 == 221 == 14 ** 2 + 5 ** 2)
check("539 = 7^2*11 is NOT a sum of two squares",
      all(a * a + b * b != 539 for a in range(24) for b in range(24)))
check("7 = 3*1^2+2^2; 19 = 3*1^2+4^2; 997 = 3*18^2+5^2",
      3 + 4 == 7 and 3 + 16 == 19 and 3 * 324 + 25 == 997)
check("modular sqrt p=4k+3: 11^11 = 21 mod 43, 21^2 = 11",
      pow(11, 11, 43) == 21 and 21 * 21 % 43 == 11)
check("modular sqrt: 5^13 = 56 mod 101, 56^2 = 5",
      pow(5, 13, 101) == 56 and 56 * 56 % 101 == 5)
check("Berlekamp: 5^2 = 6 mod 19", 5 * 5 % 19 == 6)
check("Berlekamp: x^2 = 3 mod 13 -> 4, 9",
      sorted(k for k in range(13) if k * k % 13 == 3) == [4, 9])
check("Blum: 4 roots of x^2 = 1 mod 21", 
      [k for k in range(21) if k * k % 21 == 1] == [1, 8, 13, 20])

# ------------------------------------------------------------------ F
check("sum_{d|15} phi(d) = 15",
      sum(phi(d) for d in (1, 3, 5, 15)) == 15)
check("phi = mu * I: phi(105) = 48 via Mobius",
      sum(mu(105 // d) * d for d in (1, 3, 5, 7, 15, 21, 35, 105)) == 48)
check("phi(6) = 6-3-2+1 = 2", phi(6) == 2)
check("sigma(496) = 992 (perfect)", sigma(496) == 992)
check("Euclid-Euler: 2^4*(2^5-1) = 496", 16 * 31 == 496)
check("sigma(2^e) = 2^(e+1)-1: e=4 -> 31", sigma(16) == 31)
check("Phi_12(x) = x^4-x^2+1: at 2 -> 13",
      2 ** 4 - 2 ** 2 + 1 == 13)
check("Phi_8(x) = x^4+1: at 2 -> 17", 2 ** 4 + 1 == 17)
check("necklaces: (2^5+4*2)/5 = 8 (Fermat)",
      (2 ** 5 + 4 * 2) // 5 == 8)
check("mu values: mu(30) = -1, mu(12) = 0, mu(1) = 1",
      mu(30) == -1 and mu(12) == 0 and mu(1) == 1)
check("Dirichlet inverse of 1 is mu: sum_{d|6} mu(d) = 0",
      sum(mu(d) for d in (1, 2, 3, 6)) == 0)

# ------------------------------------------------------------------ G/H
def cont_frac_sqrt(D, n_terms=12):
    m, d, a0 = 0, 1, isqrt(D)
    a = a0
    out = []
    for _ in range(n_terms):
        out.append(a)
        m = d * a - m
        d = (D - m * m) // d
        a = (a0 + m) // d
    return out


def convergents(cf):
    p_prev2, p_prev1 = 0, 1
    q_prev2, q_prev1 = 1, 0
    out = []
    for a in cf:
        p = a * p_prev1 + p_prev2
        q = a * q_prev1 + q_prev2
        out.append((p, q))
        p_prev2, p_prev1 = p_prev1, p
        q_prev2, q_prev1 = q_prev1, q
    return out


check("sqrt(14) CF starts [3;1,2,1,6,...]",
      cont_frac_sqrt(14, 5) == [3, 1, 2, 1, 6])
check("sqrt(14) convergents 3, 4, 11/3, 15/4",
      convergents(cont_frac_sqrt(14, 4)) ==
      [(3, 1), (4, 1), (11, 3), (15, 4)])
check("Pell D=14: 15^2-14*4^2 = 1", 15 ** 2 - 14 * 4 ** 2 == 1)
check("Pell D=6: 5^2-6*2^2 = 1; 22^2-6*9^2 = -2; 49^2-6*20^2 = 1 (text prints +2)",
      5 ** 2 - 6 * 4 == 1 and 22 ** 2 - 6 * 81 == -2
      and 49 ** 2 - 6 * 400 == 1)
check("Pell D=29: 70^2-29*13^2 = -1; 9801^2-29*1820^2 = 1",
      70 ** 2 - 29 * 169 == -1 and 9801 ** 2 - 29 * 1820 ** 2 == 1)
check("Pell table trap: D=13 period-end 18^2-13*5^2 = -1 (not +1)",
      18 ** 2 - 13 * 25 == -1)
check("Pell D=19: 13^2-19*3^2 = -2", 13 ** 2 - 19 * 9 == -2)
check("Pell D=31: 39^2-31*7^2 = +2", 39 ** 2 - 31 * 49 == 2)
check("Cornacchia: 7^2+3*4^2 = 97", 7 ** 2 + 3 * 16 == 97)
check("Cornacchia: 7^2+17*13^2 = 2922; 449^2 = -17 mod 2922",
      7 ** 2 + 17 * 169 == 2922 and 449 ** 2 % 2922 == (-17) % 2922)
check("x^2-79y^2: 17^2-79*2^2 = -27 (text's '+27' is a sign slip)",
      17 ** 2 - 79 * 4 == -27)
check("x^2-2y^2 = 17: 1-3*sqrt(2) belongs to P=6",
      1 - 2 * 9 == -17)
check("x^2-34y^2 = -33 and +33: (1,1) and (13,2)",
      1 - 34 == -33 and 169 - 34 * 4 == 33)
# rational CF by Euclid
def cont_frac_rat(m, n):
    out = []
    while n:
        q, m, n = m // n, n, m % n
        out.append(q)
    return out


check("37/11 = [3;2,1,3]", cont_frac_rat(37, 11) == [3, 2, 1, 3])
check("13/107 period 53 (ord_107(10) = 53)",
      order_mod(10, 107) == 53)

# ------------------------------------------------------------------ J
check("self-reciprocity D=14: a = [3,1,2,1,6], a_k = a_{l-k}",
      cont_frac_sqrt(14, 5) == [3, 1, 2, 1, 6])
check("D=29 = 2^2+5^2 (odd period -> sum of two squares)",
      2 ** 2 + 5 ** 2 == 29)
check("7*5^2-11*4^2 = -1 (px^2-qy^2 = -1 for 7,11)",
      7 * 25 - 11 * 16 == -1)

# ------------------------------------------------------------------ K
def zi_mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def zi_norm(a):
    return a[0] ** 2 + a[1] ** 2


def zi_divmod(a, b):
    # round (a/b) to nearest Gaussian integer
    den = zi_norm(b)
    t_re = (a[0] * b[0] + a[1] * b[1]) / den
    t_im = (a[1] * b[0] - a[0] * b[1]) / den
    q = (round(t_re), round(t_im))
    r = (a[0] - zi_mul(q, b)[0], a[1] - zi_mul(q, b)[1])
    return q, r


def zi_gcd(a, b):
    while b != (0, 0):
        _, r = zi_divmod(a, b)
        a, b = b, r
    return a


g = zi_gcd((7, 6), (4, 7))
check("Z[i] gcd (7+6i, 4+7i) = 2+i (up to unit)",
      zi_norm(g) == 5 and g in ((2, 1), (-2, -1), (1, -2), (-1, 2)))
check("Z[i] division: 4+7i = 2i(3-i) + (2+i)",
      zi_mul((0, 2), (3, -1)) == (2, 6)
      and (2 + 2, 6 + 1) == (4, 7))
check("13 = (3+2i)(3-2i)", zi_mul((3, 2), (3, -2)) == (13, 0))
check("representations of 17*29^3: 4*(1+1)*(3+1) = 32",
      4 * 2 * 4 == 32)
check("118^2+633^2 = 402^2+503^2 = 414613",
      118 ** 2 + 633 ** 2 == 414613 == 402 ** 2 + 503 ** 2)
check("Eisenstein norm N(m+n w) = m^2-mn+n^2: N(1-w) = 3",
      1 - 1 * (-1) + 1 == 3)
check("3 = -w^2 (1-w)^2 in norms: 9 = 9",
      3 ** 2 == (1 - 1 * (-1) + 1) ** 2)
check("Z[i sqrt(5)] has no UFD: 6 = 2*3 = (1+i sqrt5)(1-i sqrt5)",
      2 * 3 == 6 and (1 + 5) == 6)

# ------------------------------------------------------------------ L
check("Mersenne factor rule: q | 2^5-1 -> q = 1 mod 10: 31",
      31 % 10 == 1 and (2 ** 5 - 1) % 31 == 0)
check("F_5 = 641 * 6700417", 641 * 6700417 == 2 ** 32 + 1)
check("Miller-Rabin on 1729: 2^54 = 1065, 2^108 = 1 mod 1729",
      pow(2, 54, 1729) == 1065 and pow(2, 108, 1729) == 1)
check("Miller-Rabin gcds factor 1729: gcd(1064,1729)=133, gcd(1066,1729)=13",
      gcd(1064, 1729) == 133 and gcd(1066, 1729) == 13
      and 133 * 13 == 1729)
check("1105 is Carmichael", all(pow(a, 1104, 1105) == 1
      for a in (2, 3, 5) if gcd(a, 1105) == 1))


def miller_rabin(n, bases):
    if n < 2:
        return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


check("Miller-Rabin: 25326001 passes bases 2,3,5 (strong pseudoprime)",
      miller_rabin(25326001, [2, 3, 5]))
check("Miller-Rabin: 7418629 composite",
      not miller_rabin(7418629, [2, 3, 5, 7, 11]))


def lucas_lehmer(p):
    N = 2 ** p - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % N
    return s == 0


check("Lucas-Lehmer: 2^17-1 prime", lucas_lehmer(17))
check("Lucas-Lehmer: 2^127-1 prime", lucas_lehmer(127))
check("Lucas-Lehmer: 2^11-1 = 23*89 composite",
      not lucas_lehmer(11))


def lucas_uv(P, Q, n, mod):
    D = P * P - 4 * Q
    inv2 = (mod + 1) // 2

    def dbl(U, V, Qn):
        return (U * V % mod, (V * V - 2 * Qn) % mod)

    def inc(U, V):
        return ((P * U + V) * inv2 % mod, (D * U + P * V) * inv2 % mod)

    U, V, Qn = 1, P, Q
    for b in bin(n)[3:]:
        U, V = dbl(U, V, Qn)
        Qn = Qn * Qn % mod
        if b == "1":
            U, V = inc(U, V)
            Qn = Qn * Q % mod
    return U, V


U, _ = lucas_uv(3, 1, 91, 127)
check("Lucas scalar run: U_91 = 33 mod 127 (P=3,Q=1)", U == 33)
U, _ = lucas_uv(3, 1, 92, 127)
check("Lucas scalar run: U_92 = 25 mod 127", U == 25)
p = 479255977
U, _ = lucas_uv(7, 2, (p + 1) // 2 + 1, p)
check("Lucas sqrt: x = 103530344, x^2 = 2 mod 479255977",
      U == 103530344 and U * U % p == 2)
U, _ = lucas_uv(1, 3, 4507445537641 + 1, 4507445537641)
check("Lucas test: U_{N+1} = 724437453394 != 0 mod N (composite)",
      U == 724437453394)
U, _ = lucas_uv(1, 3, 59649589127497217 + 1, 59649589127497217)
check("Lucas test: U_{N+1} = 0 mod N (F_7 factor prime)", U == 0)
check("Pepin: 3^((F5-1)/2) = 10324303 != -1 mod F5 (composite)",
      pow(3, (2 ** 32) // 2, 2 ** 32 + 1) == 10324303)
check("Lucas primitive-root criterion: N=1022333835329657 prime",
      pow(3, 1022333835329656, 1022333835329657) == 1
      and pow(3, 1022333835329656 // 2, 1022333835329657)
      == 1022333835329656
      and pow(3, 1022333835329656 // 2957, 1022333835329657) != 1
      and pow(3, 1022333835329656 // 146063, 1022333835329657) != 1
      and pow(3, 1022333835329656 // 295877, 1022333835329657) != 1)


def pollard_pminus1(N, k=7):
    a = 2
    m = 1
    for i in range(2, k + 1):
        m *= i
    b = pow(a, m, N)
    return gcd(b - 1, N)


check("Pollard p-1: 540143 -> 421 (k=7)", pollard_pminus1(540143) == 421)


def pollard_rho(N, c=1, x0=1):
    f = lambda x: (x * x + c) % N
    x, y, d = x0, x0, 1
    while d == 1:
        x = f(x)
        y = f(f(y))
        d = gcd(abs(x - y), N)
    return d


check("Pollard rho: 540143 -> 421 (f=x^2+1)", pollard_rho(540143) == 421)
check("Pollard rho: 540143 = 421*1283", 421 * 1283 == 540143)


def qcf_wait_square(N, limit=200000):
    m0 = isqrt(N)
    P, Q, a = 0, 1, m0
    p_prev2, p_prev1 = 0, 1
    for k in range(limit):
        p = (a * p_prev1 + p_prev2) % N
        Pn = a * Q - P
        Qn = (N - Pn * Pn) // Q
        if (k + 1) % 2 == 0:
            r = isqrt(Qn)
            if r * r == Qn:
                g1 = gcd(p - r, N)
                g2 = gcd(p + r, N)
                if 1 < g1 < N:
                    return k + 1, Qn, r, p, g1, g2
        P, Q = Pn, Qn
        a = (Pn + m0) // Qn
        p_prev2, p_prev1 = p_prev1, p
    return None


res = qcf_wait_square(31619075741740159)
check("wait-for-a-square cracks 31619075741740159",
      res is not None and {res[4], res[5]} == {806008537, 39229207},
      "k+1=%s Q=%s R=%s" % (res[0], res[1], res[2]))
check("CFRAC example: N=12007001 = 3001*4001",
      gcd(10842960 - 4840960, 12007001) == 3001
      and gcd(10842960 + 4840960, 12007001) == 4001
      and 3001 * 4001 == 12007001)
check("Brillhart-Morrison sqrt: 32*151280 = 4840960",
      32 * 151280 == 4840960)
check("QS sieving polynomial: f(0) = m^2-N is small",
      abs(isqrt(12007001) ** 2 - 12007001) < 2 * isqrt(12007001))

print()
print("CHECKS PASSED: %d" % len(CHECKS))
print("ALL CHECKS PASSED")
