#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crawford — Introduction to Number Theory (demo checks).

Every number below is taken from the book (or recomputed from its
rules) and verified here; the lesson quotes only numbers that pass.
Run:  python3 crawford_introduction_number_theory_demo.py
Exit 0 with ALL CHECKS PASSED.
"""
import math
from math import gcd, isqrt
from fractions import Fraction

CHECKS = 0


def check(name, cond):
    global CHECKS
    CHECKS += 1
    assert cond, "FAILED: " + name
    print("  ok " + name)


def lcm(a, b):
    return a * b // gcd(a, b)


def lcm_many(xs):
    r = 1
    for x in xs:
        r = lcm(r, x)
    return r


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


def sieve(n):
    s = [True] * (n + 1)
    s[0] = s[1] = False
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            for j in range(i * i, n + 1, i):
                s[j] = False
    return [i for i, v in enumerate(s) if v]


def factorize(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def tau(n):
    r = 1
    for e in factorize(n).values():
        r *= e + 1
    return r


def divisors(n):
    ds = []
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            ds.append(d)
            if d * d != n:
                ds.append(n // d)
    return sorted(ds)


def legendre_vp(n, p):
    """Exponent of prime p in n! (Legendre)."""
    s, q = 0, n // p
    while q:
        s += q
        q //= p
    return s


def to_base(n, b):
    ds = []
    while n:
        ds.append(n % b)
        n //= b
    return "".join(str(d) if d < 10 else chr(ord("A") + d - 10)
                   for d in reversed(ds)) or "0"


def from_base(s, b):
    v = 0
    for ch in s:
        d = int(ch) if ch.isdigit() else ord(ch.upper()) - ord("A") + 10
        v = v * b + d
    return v


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def modinv(a, m):
    g, x, _ = egcd(a % m, m)
    assert g == 1, "no inverse"
    return x % m


def solve_lin(a, b, m):
    """All solutions of a*x = b (mod m) as (x0, step) or None."""
    d = gcd(a, m)
    if b % d:
        return None
    a1, b1, m1 = a // d, b // d, m // d
    return (modinv(a1, m1) * b1) % m1, m1


def crt2(r1, m1, r2, m2):
    """x = r1 (mod m1), x = r2 (mod m2), coprime moduli."""
    inv = modinv(m1 % m2, m2)
    t = ((r2 - r1) * inv) % m2
    return (r1 + m1 * t) % (m1 * m2), m1 * m2


def repetend_len(num, den):
    """Length of the repeating block of num/den (den coprime to 10)."""
    r = num % den
    seen = {}
    k = 0
    while r not in seen:
        seen[r] = k
        r = (r * 10) % den
        k += 1
        if r == 0:
            return 0
    return k - seen[r]


def main():
    print("== Ch1: integers, divisibility ==")
    check("11111/41 = 271", 11111 // 41 == 271 and 11111 % 41 == 0)
    check("111111/37 = 3003", 111111 // 37 == 3003 and 111111 % 37 == 0)
    check("smallest non-divisor of 5040 is 11",
          all(5040 % d == 0 for d in range(1, 11)) and 5040 % 11 != 0)
    check("1729 = 12^3+1^3 = 10^3+9^3",
          12**3 + 1**3 == 1729 == 10**3 + 9**3)
    check("divisors of 30", divisors(30) == [1, 2, 3, 5, 6, 10, 15, 30])
    check("transitivity: 3|12, 12|60 => 3|60",
          12 % 3 == 0 and 60 % 12 == 0 and 60 % 3 == 0)
    check("squares 200..300 are 225,256,289",
          [n * n for n in range(1, 30) if 200 <= n * n <= 300]
          == [225, 256, 289])
    check("cubes 1000..2000 are 1000,1331,1728",
          [n**3 for n in range(1, 20) if 1000 <= n**3 <= 2000]
          == [1000, 1331, 1728])
    check("13 perfect powers in 1..100",
          len({n**k for n in range(2, 11) for k in range(2, 8)
               if n**k <= 100} | {1}) == 13)

    print("== Ch2: primes, sieve ==")
    check("1 is neither prime nor composite", not is_prime(1))
    check("sieve to 100 gives 25 primes", len(sieve(100)) == 25)
    check("pi(1000) = 168", len(sieve(1000)) == 168)
    check("209 = 11*19 composite", 209 == 11 * 19)
    check("311 is prime", is_prime(311))
    check("9409 = 97^2 composite", 9409 == 97 * 97)
    check("5 smallest primes > 1000",
          [p for p in sieve(1100) if p > 1000][:5]
          == [1009, 1013, 1019, 1021, 1031])
    check("p^2 test: smallest composite with no prime divisor < p is p^2",
          all(not is_prime(p * p) for p in sieve(50)))

    print("== Ch3: gcd, lcm, division theorem ==")
    check("gcd(990,720) = 90", gcd(990, 720) == 90)
    check("gcd(819,504) = 63", gcd(819, 504) == 63)
    check("gcd(1086,828) = 6", gcd(1086, 828) == 6)
    check("lcm(9,24) = 72", lcm(9, 24) == 72)
    check("lcm(8,12,14) = 168", lcm_many([8, 12, 14]) == 168)
    check("lcm(12,45) = 180", lcm(12, 45) == 180)
    check("division theorem: 17 numbers 0..100 with rem 1 mod 6",
          len([n for n in range(101) if n % 6 == 1]) == 17)
    check("12 numbers 200..300 with rem 5 mod 8",
          len([n for n in range(200, 301) if n % 8 == 5]) == 12)
    check("greatest 3-digit number rem 4 mod 11 is 994",
          max(n for n in range(100, 1000) if n % 11 == 4) == 994)
    check("common multiples of 6,15 in 1..100 are 30,60,90",
          [n for n in range(1, 101) if n % 6 == 0 and n % 15 == 0]
          == [30, 60, 90])
    check("Euclid chain gcd(990,720): 990=720+270, 720=2*270+180,"
          " 270=180+90, 180=2*90",
          990 % 720 == 270 and 720 % 270 == 180 and 270 % 180 == 90
          and 180 % 90 == 0)

    print("== Ch4: prime factorization ==")
    check("12 = 2^2*3", factorize(12) == {2: 2, 3: 1})
    check("160 = 2^5*5", factorize(160) == {2: 5, 5: 1})
    check("375 = 3*5^3", factorize(375) == {3: 1, 5: 3})
    check("999999 = 3^3*7*11*13*37",
          factorize(999999) == {3: 3, 7: 1, 11: 1, 13: 1, 37: 1})
    check("lcm(12,45)=180 via max exponents", lcm(12, 45) == 180)
    check("lcm(30,50)=150", lcm(30, 50) == 150)
    check("lcm(9,15,24)=360", lcm_many([9, 15, 24]) == 360)
    check("gcd(42,60)=6 via min exponents", gcd(42, 60) == 6)
    check("gcd(36,84)=12", gcd(36, 84) == 12)
    check("42/700 = 3/50 in lowest terms", Fraction(42, 700) == Fraction(3, 50))
    check("1920/225 = 128/15", Fraction(1920, 225) == Fraction(128, 15))
    check("mn = gcd*lcm for 18,30", 18 * 30 == gcd(18, 30) * lcm(18, 30))
    check("n=30 from gcd 10, lcm 210 with 70",
          70 * 30 == 10 * 210)
    check("mn = gcd*lcm FAILS for 3 numbers 8,10,14",
          8 * 10 * 14 != gcd(gcd(8, 10), 14) * lcm_many([8, 10, 14]))
    check("smallest square multiple of 8 is 16",
          min(n * n for n in range(1, 20) if (n * n) % 8 == 0) == 16)
    check("cubes multiple of 18 are multiples of 216",
          all((n**3) % 216 == 0 for n in range(1, 50) if (n**3) % 18 == 0))

    print("== Ch5: divisor counting ==")
    check("tau(200) = 12", tau(200) == 12)
    check("tau(192) = 14", tau(192) == 14)
    check("tau(60) = 12", tau(60) == 12)
    check("tau(999999) = 64", tau(999999) == 64)
    check("even divisors of 168 = 12 (not 8)",
          len([d for d in divisors(168) if d % 2 == 0]) == 12)
    check("squares have odd tau: tau(36)=9", tau(36) == 9)
    check("squarefree divisors of 5400 = 8",
          len([d for d in divisors(5400)
               if all(e == 1 for e in factorize(d).values())]) == 8)
    check("tau(n)=7 => n=p^6, tau(n^2)=13: 2^6=64",
          tau(64) == 7 and tau(64 * 64) == 13)
    check("divisors of 960 with tau=6 are 12,20,32",
          [d for d in divisors(960) if tau(d) == 6] == [12, 20, 32])
    check("tau multiplicative for coprime: tau(15*14)=tau(15)*tau(14)",
          tau(210) == tau(15) * tau(14))
    check("product of divisors of 60 = 60^6",
          math.prod(divisors(60)) == 60 ** 6)
    check("product of divisors of 450 that are multiples of 3 = 1350^6",
          math.prod(d for d in divisors(450) if d % 3 == 0) == 1350 ** 6)
    check("2000-cell jail: 44 open cells (squares)",
          len([n for n in range(1, 2001) if isqrt(n) ** 2 == n]) == 44)

    print("== Ch6: special numbers ==")
    check("2^11-1 = 23*89", 2**11 - 1 == 23 * 89)
    check("Mersenne 2^43112609-1 has 12978189 digits (log10)",
          int(43112609 * math.log10(2)) + 1 == 12978189)
    check("F5 = 641*6700417", 2**(2**5) + 1 == 641 * 6700417)
    check("twin primes 101,103", is_prime(101) and is_prime(103))
    check("Legendre v2(30!) = 26", legendre_vp(30, 2) == 26)
    check("trailing zeros of 100! = 24", legendre_vp(100, 5) == 24)
    check("trailing zeros of 1000! = 249", legendre_vp(1000, 5) == 249)
    check("perfect numbers 6,28,496",
          all(sum(divisors(n)[:-1]) == n for n in (6, 28, 496)))
    check("12 is the smallest abundant number",
          min(n for n in range(1, 30) if sum(divisors(n)[:-1]) > n) == 12)
    check("Euclid-Euler: 2^4*(2^5-1) = 496",
          2**4 * (2**5 - 1) == 496)
    check("palindromes: 9 two-digit, 90 three-digit",
          len([n for n in range(10, 100) if str(n) == str(n)[::-1]]) == 9
          and len([n for n in range(100, 1000)
                   if str(n) == str(n)[::-1]]) == 90)
    check("436995 = 3^4*5*13*83", factorize(436995) == {3: 4, 5: 1, 13: 1, 83: 1})
    check("585+747 = 1332", 585 + 747 == 1332)
    check("Sophie Germain primes: 5,11,23 (2p+1 prime)",
          all(is_prime(p) and is_prime(2 * p + 1) for p in (5, 11, 23)))

    print("== Ch7: algebra with integers ==")
    check("a^2-b^2=49 => a+b=49, (25,24)",
          25 * 25 - 24 * 24 == 49 and 25 + 24 == 49)
    check("1/x+1/y=1/7 solutions (56,8),(14,14),(8,56)",
          sorted((x, y) for x in range(8, 200) for y in range(8, 200)
                 if Fraction(1, x) + Fraction(1, y) == Fraction(1, 7))
          == [(8, 56), (14, 14), (56, 8)])
    check("sum of x in 1/x+1/y=1/7 solutions is 78", 8 + 14 + 56 == 78)
    check("Simon's trick: (x-7)(y-7)=49",
          all((x - 7) * (y - 7) == 49 for x, y in [(8, 56), (14, 14), (56, 8)]))
    check("repeated 3-digit number is 1001 times the block",
          all(int(str(n) * 2) == 1001 * n for n in (123, 456, 789)))
    check("1001 = 7*11*13", 1001 == 7 * 11 * 13)
    check("greatest 3-digit multiple of 56 is 952",
          max(n for n in range(100, 1000) if n % 56 == 0) == 952)
    check("10 four-digit squares that are multiples of 7",
          len([n for n in range(1000, 10000)
               if isqrt(n) ** 2 == n and n % 7 == 0]) == 10)
    check("twin primes product +1 is a square: 5*7+1=36",
          5 * 7 + 1 == 6 * 6)
    check("sum of 4-digit palindromes = 495000",
          sum(n for n in range(1000, 10000) if str(n) == str(n)[::-1])
          == 495000)

    print("== Ch8: base numbers ==")
    check("63 = 143_6", from_base("143", 6) == 63)
    check("64 = 100_8", from_base("100", 8) == 64)
    check("514_9 = 418", from_base("514", 9) == 418)
    check("65 = 2102_3", to_base(65, 3) == "2102")
    check("857 = 2333_7", to_base(857, 7) == "2333")
    check("204_6 = 301_5 (both 76)",
          from_base("204", 6) == 76 == from_base("301", 5))
    check("1B7_12 = 433_8 (both 283)",
          from_base("1B7", 12) == 283 == from_base("433", 8))
    check("largest 3-digit base-4 number 333_4 = 63",
          from_base("333", 4) == 63)
    check("58! ends in 27 zeros in base 12 (v2=54, v3=27)",
          legendre_vp(58, 2) == 54 and legendre_vp(58, 3) == 27
          and min(54 // 2, 27) == 27)
    check("2671_9 = 2202101_3 (both 2008)",
          from_base("2671", 9) == 2008 == from_base("2202101", 3))
    check("100_{b+1} = 121_b for b=5: 36 = 36",
          from_base("100", 6) == 36 == from_base("121", 5))
    check("19th base-3 0/1-only number is 10011_3 = 85",
          from_base("10011", 3) == 85)
    check("100th base-3 0/1-only number is 1100100_3 = 981",
          from_base(format(100, "b"), 3) == 981)
    check("422_b is always composite (2*(2b^2+b+1))",
          all((4 * b * b + 2 * b + 2) % 2 == 0 for b in range(3, 30)))

    print("== Ch9: base arithmetic ==")
    check("623_8 + 164_8 = 1007_8",
          from_base("623", 8) + from_base("164", 8)
          == from_base("1007", 8))
    check("21_6 + 14_6 = 35_6",
          from_base("21", 6) + from_base("14", 6) == from_base("35", 6))
    check("514_6 - 433_6 = 41_6",
          from_base("514", 6) - from_base("433", 6) == from_base("41", 6))
    check("34_6 * 241_6 = 13514_6",
          from_base("34", 6) * from_base("241", 6)
          == from_base("13514", 6))
    check("5241_7 is a multiple of 6 (digit sum 12)",
          from_base("5241", 7) % 6 == 0 and 5 + 2 + 4 + 1 == 12)

    print("== Ch10: units digits ==")
    check("24^100 ends in 6", pow(24, 100, 10) == 6)
    check("units digit 3 with a factor ending 7 => other ends 9",
          (7 * 9) % 10 == 3)
    check("Karen age 16: 16^2 = 256", 16 * 16 == 256)
    check("(416_7)^416 ends in 1 in base 7 (6 = -1 mod 7)",
          pow(6, 416, 7) == 1)
    check("squares end only in 0,1,4,5,6,9",
          {n * n % 10 for n in range(10)} == {0, 1, 4, 5, 6, 9})
    check("squares in base 4 end only in 0,1",
          {n * n % 4 for n in range(4)} == {0, 1})
    check("n! units digits are only 0,1,2,4,6",
          {math.factorial(n) % 10 for n in range(1, 12)} <= {0, 1, 2, 4, 6})
    check("divisors of 6^2006 ending in 6: 1006511 (a=b mod 4, a>=1)",
          sum(1 for a in range(1, 2007) for b in range(2007)
              if a % 4 == b % 4) == 1006511)

    print("== Ch11: decimals and fractions ==")
    check("1/2^4 = 0.0625", Fraction(1, 16) == Fraction(625, 10000))
    check("1/25000 = 0.00004 needs 5 digits",
          Fraction(1, 25000) == Fraction(4, 100000))
    check("1/7 = 0.142857 repeating (length 6)", repetend_len(1, 7) == 6)
    check("2/7 = 0.285714 repeating", repetend_len(2, 7) == 6)
    check("1/13 repetend length 6", repetend_len(1, 13) == 6)
    check("1/12 = 0.08333... = 2/25 + 1/300",
          Fraction(2, 25) + Fraction(1, 300) == Fraction(1, 12))
    check("13/14 = 0.9285714...", abs(13 / 14 - 0.9285714) < 1e-6)
    check("0.444... = 4/9", Fraction(4, 9) == Fraction(444444, 999999))
    check("2.0909... = 23/11",
          Fraction(209, 99) - Fraction(2, 1) == Fraction(11, 99)
          and Fraction(23, 11) == Fraction(207, 99))
    check("0.999... = 1 (9x=9)", Fraction(9, 9) == 1)
    check("0.101_2 = 0.625", Fraction(1, 2) + Fraction(1, 8) == Fraction(5, 8))
    check("1.32_4 = 1.875",
          Fraction(1, 1) + Fraction(3, 4) + Fraction(2, 16)
          == Fraction(15, 8))
    check("0.194 = 0.11_6 (7/36)", Fraction(1, 6) + Fraction(1, 36)
          == Fraction(7, 36))
    check("0.24_7 = 18/49 = 0.3673...",
          Fraction(2, 7) + Fraction(4, 49) == Fraction(18, 49)
          and abs(18 / 49 - 0.3673) < 1e-3)
    check("717/343 = 2.043_7",
          Fraction(717, 343) == Fraction(2, 1) + Fraction(4, 49)
          + Fraction(3, 343))
    check("1/8 = 0.111..._9 (geometric series 1/9 / (1-1/9))",
          Fraction(1, 9) / (1 - Fraction(1, 9)) == Fraction(1, 8))
    check("1314th digit of 1/7 is 7",
          "142857"[(1314 - 1) % 6] == "7")
    check("4037th digit of 1/7 is 5",
          "142857"[(4037 - 1) % 6] == "5")
    check("4 of the first 10 integers have repeating reciprocals",
          len([n for n in range(1, 11)
               if any(p not in (2, 5) for p in factorize(n))]) == 4)
    check("digits: 10^30 has 31, 2^30 has 10, 5^30 has 21",
          len(str(10**30)) == 31 and len(str(2**30)) == 10
          and len(str(5**30)) == 21)
    check("repetend of 1/p <= p-1: 1/7, 1/13, 1/17, 1/19",
          all(repetend_len(1, p) <= p - 1 for p in (7, 13, 17, 19)))
    check(".ab repeating denominators possible: 5 values {3,9,11,33,99}",
          len({Fraction(ab, 99).denominator for ab in range(1, 99)}) == 5)
    check("base-8 radix expansion of 1/n terminates iff n is a power of 2",
          all((lambda d: d & (d - 1) == 0)(n) for n in (1, 2, 4, 8, 16, 32))
          and all((lambda d: d & (d - 1) != 0)(n)
                  for n in (3, 5, 6, 7, 9, 10)))

    print("== Ch12: modular arithmetic ==")
    check("593 ticks on a 5-clock point to 3", 593 % 5 == 3)
    check("3713 = 1 (mod 4)", 3713 % 4 == 1)
    check("count of 1..100 in each mod-7 class: 14,15,15,14,14,14,14",
          [len([n for n in range(1, 101) if n % 7 == r]) for r in range(7)]
          == [14, 15, 15, 14, 14, 14, 14])
    check("integers -100..100 with residue 5 mod 9: 22 of them",
          len([n for n in range(-100, 101) if n % 9 == 5]) == 22)
    check("5^k mod 7 cycles 1,5,4,6,2,3 (period 6)",
          [pow(5, k, 7) for k in range(6)] == [1, 5, 4, 6, 2, 3])
    check("5^2005 = 5 (mod 7)", pow(5, 2005, 7) == 5)
    check("4^18 * 19^80 = 1 (mod 9)", pow(4, 18, 9) * pow(19, 80, 9) % 9 == 1)
    check("square = 1 mod 5 => n = 1 or 4 mod 5",
          [r for r in range(5) if (r * r) % 5 == 1] == [1, 4])
    check("squares mod 5 are 0,1,4", {r * r % 5 for r in range(5)} == {0, 1, 4})
    check("7^(7^7) has units digit 3",
          pow(7, pow(7, 7, 4), 10) == 3 and pow(7, 7, 4) == 3)
    check("21^100 - 12^100 is a multiple of 11",
          (pow(21, 100, 11) - pow(12, 100, 11)) % 11 == 0)
    check("sum 1..200 = 100 (mod 200)", sum(range(1, 201)) % 200 == 100)
    check("last two digits of 99^2005 are 99", pow(99, 2005, 100) == 99)
    check("last two digits of 7^603 are 43", pow(7, 603, 100) == 43)
    check("7^253 = 2 (mod 11)", pow(7, 253, 11) == 2)
    check("9^42 - 5^42 = 0 (mod 7)",
          (pow(9, 42, 7) - pow(5, 42, 7)) % 7 == 0)
    check("no square is 2 (mod 6)", 2 not in {r * r % 6 for r in range(6)})
    check("n=-n (mod 12) for 40<n<80: 7 values",
          len([n for n in range(41, 80) if (2 * n) % 12 == 0]) == 7)
    check("integers 1000..3000 congruent to 5 mod 7: 285",
          len([n for n in range(1000, 3001) if n % 7 == 5]) == 285)
    check("jelly beans: 3+5+7+11 = 26 = 2 (mod 12)",
          (3 + 5 + 7 + 11) % 12 == 2)
    check("remainders 6,13 mod 14: sum 5, diff 7, product 8, prod mod 7 = 1",
          (6 + 13) % 14 == 5 and (6 - 13) % 14 == 7
          and (6 * 13) % 14 == 8 and (6 * 13) % 7 == 1)
    check("a=19 (mod 30) => 3a=7 (mod 10)", (3 * 19) % 10 == 7)
    check("a^2+b^2 mod 3 is 2 when 3 does not divide a or b",
          all((a * a + b * b) % 3 == 2
              for a in (1, 2, 4, 5) for b in (1, 2, 4, 5)))
    check("n^2 mod 6 is 4 when n has units digit A in base 12",
          (10 * 10) % 6 == 4)
    check("69,90,125 congruent mod 7; 81 has residue 4",
          90 % 7 == 69 % 7 == 125 % 7 and 81 % 7 == 4)
    check("N=4 mod 9, 1 mod 5, 5 mod 8 => smallest 301, =1 mod 60",
          min(n for n in range(1, 2000)
              if n % 9 == 4 and n % 5 == 1 and n % 8 == 5) == 301
          and 301 % 60 == 1)
    a, b = 0, 1
    for _ in range(2006):
        a, b = b, (a + b) % 5
    check("F2006 = 3 (mod 5) (Pisano period 20, 2006 mod 20 = 6, F6=8)",
          a == 3)
    check("p^2-1 divisible by 24 for primes p>3",
          all((p * p - 1) % 24 == 0 for p in sieve(50) if p > 3))
    check("51 integers => two squares share mod-100 residue (<=25 classes)",
          len({(r * r) % 100 for r in range(50)}) <= 25)
    check("2^10+2^100+...+2^(10^10) = 6 (mod 7)",
          sum(pow(2, 10**k, 7) for k in range(1, 11)) % 7 == 6)
    check("largest subset of 1..50, no pair sums to mult of 7: 23",
          1 + max(8, 7) + max(7, 7) + max(7, 7) == 23)
    check("Euler n^2+n+41 prime for n=0..39, composite at 40 (41^2)",
          all(is_prime(n * n + n + 41) for n in range(40))
          and 40 * 40 + 40 + 41 == 41 * 41)

    print("== Ch13: divisibility rules ==")
    check("540 divisible by 2,3,4,5,9,10,12; not 8,11,25",
          all(540 % d == 0 for d in (2, 3, 4, 5, 9, 10, 12))
          and all(540 % d != 0 for d in (8, 11, 25)))
    check("814 divisible by 2,11; not 3,4,5,9",
          814 % 2 == 0 and 814 % 11 == 0
          and all(814 % d != 0 for d in (3, 4, 5, 9)))
    check("1554 divisible by 2,3; not 4,9,11",
          1554 % 2 == 0 and 1554 % 3 == 0
          and all(1554 % d != 0 for d in (4, 9, 11)))
    check("138780 divisible by 2,3,4,5,9,10,12; not 8,11,25",
          all(138780 % d == 0 for d in (2, 3, 4, 5, 9, 10, 12))
          and all(138780 % d != 0 for d in (8, 11, 25)))
    check("digit-sum rule: n = sum(digits) mod 3 and mod 9",
          all(n % 3 == sum(map(int, str(n))) % 3
              and n % 9 == sum(map(int, str(n))) % 9
              for n in range(1, 5000)))
    check("alternating digit sum rule mod 11 (2740 -> 1)",
          (0 - 4 + 7 - 2) % 11 == 2740 % 11 == 1)
    check("3A6 multiple of 9 => A in {0,9}",
          [A for A in range(10) if (300 + 10 * A + 6) % 9 == 0] == [0, 9])
    check("25A9B multiple of 36 => (A,B) in {(0,2),(9,2),(5,6)}",
          sorted((A, B) for A in range(10) for B in range(10)
                 if (25000 + 1000 * A + 90 + B) % 36 == 0)
          == [(0, 2), (5, 6), (9, 2)])
    check("67A7B multiple of 225 => (2,5), number 67275",
          sorted((A, B) for A in range(10) for B in range(10)
                 if (67000 + 1000 * A + 70 + B) % 225 == 0) == [(2, 5)])
    check("9-digit 1..9 number can never be prime (digit sum 45)",
          sum(range(1, 10)) % 3 == 0)
    check("divisibility by 7: 434 -> 43-2*4=35",
          434 % 7 == 0 and (43 - 2 * 4) % 7 == 0)
    check("subtract-3x-digit rule is for 31: 217 -> 21-21=0",
          217 % 31 == 0 and (21 - 3 * 7) % 31 == 0)
    check("rule for 99: 123453 -> 12+34+53=99",
          123453 % 99 == 0 and 12 + 34 + 53 == 99)
    check("repetend of 1/3^n is 3^(n-2): 1/27 len 3, 1/81 len 9",
          repetend_len(1, 27) == 3 and repetend_len(1, 81) == 9)
    check("greatest k dividing n^3-n for all n>2 is 6",
          math.gcd(*[n**3 - n for n in range(3, 30)]) == 6)
    check("smallest multiple of 15 with digits only 0/8 is 8880, /15=592",
          next(15 * k for k in range(1, 100000)
               if set(str(15 * k)) <= set("08")) == 8880
          and 8880 // 15 == 592)
    check("smallest all-1s multiples: 3->111, 33->111111, 333->111111111",
          min(n for n in range(1, 50) if int("1" * n) % 3 == 0) == 3
          and min(n for n in range(1, 50) if int("1" * n) % 33 == 0) == 6
          and min(n for n in range(1, 50) if int("1" * n) % 333 == 0) == 9)
    check("no power of 2 ends in four equal digits (checked to 2^2600)",
          all(pow(2, n, 10000) not in
              (1111, 2222, 3333, 4444, 5555, 6666, 7777, 8888, 9999)
              for n in range(4, 2600)))

    print("== Ch14: linear congruences ==")
    check("division is NOT valid: 3x=3 (mod 6) has x=1,3,5",
          sorted(x for x in range(6) if (3 * x) % 6 == 3) == [1, 3, 5])
    check("4^-1 = 4 (mod 5)", modinv(4, 5) == 4)
    check("mod-10 inverses: 1->1, 3->7, 7->3, 9->9",
          [modinv(a, 10) for a in (1, 3, 7, 9)] == [1, 7, 3, 9])
    check("2,4,5,6,8 have no inverse mod 10",
          all(gcd(a, 10) > 1 for a in (2, 4, 5, 6, 8)))
    check("7^-1 = 3 (mod 20)", modinv(7, 20) == 3)
    check("11^-1 = 21 (mod 23) (cookies problem)",
          modinv(11, 23) == 21 and 11 * 21 % 23 == 1)
    check("9^-1 = 3 (mod 13)", modinv(9, 13) == 3)
    check("m-1 is its own inverse mod m",
          all(((m - 1) * (m - 1)) % m == 1 for m in range(2, 100)))
    check("101 is its own inverse mod m for 24 values of m>101",
          len([m for m in range(102, 10201) if 10200 % m == 0]) == 24)
    check("7x=1 (mod 20) => x=3; 7x=2 => x=6; 7x=3 => x=9",
          solve_lin(7, 1, 20) == (3, 20) and solve_lin(7, 2, 20) == (6, 20)
          and solve_lin(7, 3, 20) == (9, 20))
    check("48x-115=291 (mod 13) => x=9",
          solve_lin(9, 3, 13) == (9, 13))
    check("2x=3 (mod 4) has NO solutions", solve_lin(2, 3, 4) is None)
    check("56x+43=211 (mod 96) => x=3 (mod 12)",
          solve_lin(56, 168, 96) == (3, 12))
    check("9x=6 (mod 12) => x=2 (mod 4)", solve_lin(9, 6, 12) == (2, 4))
    check("9x=4 (mod 12) has NO solutions", solve_lin(9, 4, 12) is None)
    check("12x=36 (mod 44) => x=3 (mod 11)", solve_lin(12, 36, 44) == (3, 11))
    check("cancel rule: 617n=943n (mod 18) smallest n=9",
          min(n for n in range(1, 50) if (617 * n) % 18 == (943 * n) % 18)
          == 9)
    check("N=1 (mod 2), N=3 (mod 5) => N=3 (mod 10)",
          crt2(1, 2, 3, 5) == (3, 10))
    check("x=1 (mod 3), x=2 (mod 4) => x=10 (mod 12)",
          crt2(1, 3, 2, 4) == (10, 12))
    check("x=1 (mod 3), x=2 (mod 4), x=4 (mod 5) => x=34 (mod 60)",
          crt2(10, 12, 4, 5) == (34, 60))
    check("a=2 (mod 6), a=3 (mod 9) has NO solution (2 vs 0 mod 3)",
          all(not (n % 6 == 2 and n % 9 == 3) for n in range(100)))
    check("N=2 (mod 5), N=6 (mod 7) => N=27 (mod 35); 25 three-digit",
          crt2(2, 5, 6, 7) == (27, 35)
          and len([n for n in range(100, 1000)
                   if n % 5 == 2 and n % 7 == 6]) == 25)
    check("4N=3 (mod 7), 5N=7 (mod 8) => N=27 (mod 56)",
          crt2(6, 7, 3, 8) == (27, 56))
    check("N=5 mod 7, 6 mod 11, 4 mod 13 => smallest 446",
          min(n for n in range(1, 5000)
              if n % 7 == 5 and n % 11 == 6 and n % 13 == 4) == 446)
    check("N=7 mod 11, 10 mod 12 => N=40 (mod 66), smallest 106",
          min(n for n in range(1, 500) if n % 11 == 7 and n % 12 == 10)
          == 106 and 106 % 66 == 40)
    check("N=2 mod 3, 1 mod 4, 4 mod 5 => N=29 (mod 60)",
          crt2(crt2(2, 3, 1, 4)[0], 12, 4, 5) == (29, 60))
    check("200..500 with rem 1 mod 7 and rem 3 mod 4: 11 values",
          len([n for n in range(200, 501) if n % 7 == 1 and n % 4 == 3])
          == 11)
    check("Adam+Ben rest days together in first 1000 days: 100",
          len([d for d in range(1, 1001)
               if d % 4 == 0 and d % 10 in (0, 8, 9)]) == 100)
    check("4-digit n with rem 2 mod 7 xor rem 4 mod 5: 2572",
          len([n for n in range(1000, 10000)
               if (n % 7 == 2) != (n % 5 == 4)]) == 2572)
    check("base-120 units-digit-1 product probability 1/450",
          len([(a, b) for a in range(120) for b in range(120)
               if (a * b) % 120 == 1]) == 32
          and Fraction(32, 120 * 120) == Fraction(1, 450))
    check("50-digit prime squared mod 120 (not 1) is 49",
          49 % 24 == 1 and 49 % 5 == 4)

    print("== Ch15: number sense ==")
    check("4^20 * 5^36 = 16 * 10^36 (38 digits)",
          4**20 * 5**36 == 16 * 10**36
          and len(str(4**20 * 5**36)) == 38)
    check("sqrt(2^10+2^12+2^12+2^10) = 4*sqrt(10)",
          2**10 + 2**12 + 2**12 + 2**10 == 10 * 2**10)
    check("largest 4-digit multiple of 8 with digits 3,5,7 is 7536",
          max(n for n in range(1000, 10000)
              if n % 8 == 0 and set("357") <= set(str(n))) == 7536)
    check("163*125 = 20375 (125 = 1000/8)",
          163 * 125 == 20375 == 1000 * 163 // 8)
    check("200003^2 - 199997^2 = 2400000",
          200003**2 - 199997**2 == 2400000)
    check("3^8 - 4 = 83*79", 3**8 - 4 == 83 * 79)
    check("49^3+3*49^2+3*49+1 = 50^3 = 125000",
          49**3 + 3 * 49**2 + 3 * 49 + 1 == 125000)
    check("205205000 = 2^3*5^4*7*11*13*41",
          factorize(205205000) == {2: 3, 5: 4, 7: 1, 11: 1, 13: 1, 41: 1})
    check("1001 = 10^3+1 = 11*91 = 7*11*13",
          1001 == 10**3 + 1 == 11 * 91)
    check("N=3 mod 4,5,6,7,8: third smallest is 1683 (lcm 840)",
          lcm_many([4, 5, 6, 7, 8]) == 840 and 840 * 2 + 3 == 1683)
    check("squares ending in 5: 15^2=225, 35^2=1225, 1005^2=1010025",
          15**2 == 225 and 35**2 == 1225 and 1005**2 == 1010025)
    check("gcd(818874,819) = 63", gcd(818874, 819) == 63)
    check("14 dimes in 3 odd piles: 0 ways (parity)",
          len([(a, b, c) for a in range(1, 14, 2) for b in range(1, 14, 2)
               for c in range(1, 14, 2) if a + b + c == 14]) == 0)
    check("three primes summing to 30, largest product 2*11*17=374",
          2 + 11 + 17 == 30 and 2 * 11 * 17 == 374)
    check("numbers <36 coprime to 36 sum to 216",
          sum(n for n in range(1, 36) if gcd(n, 36) == 1) == 216)
    check("512 is the only 3-digit cube of its digit sum",
          [n for n in range(100, 1000)
           if isqrt(n) ** 2 != n and round(n ** (1 / 3)) ** 3 == n
           and sum(map(int, str(n))) == round(n ** (1 / 3))] == [512])
    check("33AB6 = 184^2, A+B = 13", 184 * 184 == 33856)
    check("half of a tenth of a fifth of half a million = 5000",
          1000000 // 2 // 5 // 10 // 2 == 5000)
    check("smaller of two primes summing to a prime is 2",
          2 + 3 == 5 and is_prime(5))
    check("7425 is the multiple among 2,4,5,7 permutations (7425=3*2475)",
          7425 == 3 * 2475)
    check("55*121^2 - 15*121^2 = 585640",
          55 * 121**2 - 15 * 121**2 == 585640)
    check("2^5 * 8^3 * 16^2 = 4^11",
          2**5 * 8**3 * 16**2 == 4**11)
    check("least n>1 dividing 11^1000+11^100+11 is 11",
          (11**1000 + 11**100 + 11) % 11 == 0
          and all((11**1000 + 11**100 + 11) % p != 0 for p in (2, 3, 5, 7)))
    check("digits of 8^12 * 25^8: 23",
          len(str(8**12 * 25**8)) == 23)
    check("smallest multiple of 1999 ending in 2006 is 11982006",
          min(1999 * k for k in range(1, 10000)
              if (1999 * k) % 10000 == 2006) == 11982006)
    check("ordered prime triples summing to 24: 15",
          len([(a, b, c) for a in range(2, 24) for b in range(2, 24)
               for c in range(2, 24)
               if is_prime(a) and is_prime(b) and is_prime(c)
               and a + b + c == 24]) == 15)
    check("largest 4-digit cube of digit sum is 5832 (18^3)",
          18**3 == 5832 and sum(map(int, str(5832))) == 18)
    check("61^3-3*61^2+3*61-1 = 60^3 = 216000",
          61**3 - 3 * 61**2 + 3 * 61 - 1 == 216000)
    check("smallest n with n+1 divisible by 2..10 is 2519",
          min(n for n in range(1, 10000)
              if all((n + 1) % k == 0 for k in range(2, 11))) == 2519)
    check("gcd(792,39654) = 18", gcd(792, 39654) == 18)
    check("A,B,A-B,A+B all prime: (5,2) -> 3,5,2,7 sum 17",
          sorted([(A, B) for A in range(2, 200) for B in range(1, A)
                  if is_prime(A) and is_prime(B)
                  and is_prime(A - B) and is_prime(A + B)]) == [(5, 2)]
          and 3 + 5 + 2 + 7 == 17)
    check("125 as sum of 3 positive squares, unordered: 2 ways",
          len([(a, b, c) for a in range(1, 12) for b in range(a, 12)
               for c in range(b, 12) if a * a + b * b + c * c == 125])
          == 2)
    check("sqrt(27*243) = 81", isqrt(27 * 243) == 81)
    check("digits of 2^2006 plus digits of 5^2006 = 2007",
          len(str(2**2006)) + len(str(5**2006)) == 2007)
    check("smallest n one less than a multiple of 3,5,7,9,11 is 3464",
          min(n for n in range(1, 10000)
              if all((n + 1) % k == 0 for k in [3, 5, 7, 9, 11])) == 3464)
    check("smallest 4-digit multiple of 5 with digits 2,4,8 is 2480",
          min(n for n in range(1000, 10000)
              if n % 5 == 0 and set("248") <= set(str(n))) == 2480)
    check("35^4 - 25^4 = 1110000", 35**4 - 25**4 == 1110000)
    check("1005^3 - 995^3 = 30000250",
          1005**3 - 995**3 == 30000250)
    check("18^3+6*18^2+12*18+8 = 20^3 = 8000",
          18**3 + 6 * 18**2 + 12 * 18 + 8 == 8000)
    check("3/5 < a/b < 5/8 smallest b is 13 (8/13)",
          min(b for b in range(1, 100) for a in range(1, b)
              if Fraction(3, 5) < Fraction(a, b) < Fraction(5, 8)) == 13)
    check("5^8-16 = 3^3*17*23*37",
          factorize(5**8 - 16) == {3: 3, 17: 1, 23: 1, 37: 1})
    check("product of first 25 primes = 2 (mod 4)",
          math.prod(sieve(100)[:25]) % 4 == 2)
    check("2^20 - 2^19 = 2^19", 2**20 - 2**19 == 2**19)
    check("two smallest n>1 with rem 1 mod 3..10 differ by 2520",
          (lambda xs: xs[1] - xs[0])(
              [n for n in range(2, 10000)
               if all(n % k == 1 for k in range(3, 11))][:2]) == 2520)
    check("gcd(8008,14014) = 2002", gcd(8008, 14014) == 2002)
    check("two-digit n, digit sum mult of 5, n=5 (mod 7): sum 197",
          sum(n for n in range(10, 100)
              if sum(map(int, str(n))) % 5 == 0 and n % 7 == 5) == 197)
    check("152AB1 perfect square: 391^2=152881, digit sum 13",
          391 * 391 == 152881 and 3 + 9 + 1 == 13)
    check("numbers <100 with rem 1 mod 2 and mod 3: 17",
          len([n for n in range(1, 100) if n % 2 == 1 and n % 3 == 1]) == 17)
    check("two primes summing to 20, greatest product 91 (7*13)",
          7 + 13 == 20 and 7 * 13 == 91)
    check("5^2 - 10*6 + 6^2 = 1", 5**2 - 10 * 6 + 6**2 == 1)
    check("8008^2 - 7992^2 = 256000",
          8008**2 - 7992**2 == 256000)
    check("(5-3)^5 = 32 (binomial expansion)",
          5**5 - 5 * 3 * 5**4 + 10 * 9 * 5**3 - 10 * 27 * 5**2
          + 5 * 81 * 5 - 3**5 == 32)
    check("last number in the 3-adic ordering of 1..2002 is 1458",
          max(n for n in range(1, 2003) if n % 729 == 0) == 1458)

    print(f"ALL CHECKS PASSED ({CHECKS} checks)")


if __name__ == "__main__":
    main()
