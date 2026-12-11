#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس كتاب جادسون «الجبر المجرد: النظرية والتطبيقات».
يتحقق حسابياً من نتائج الكتاب: بيزو، الأسس المتكررة، تشفير آر إس إيه،
التبديلات، لاغرانج، أويلر/فيرما، مسافة هامينغ، الباقي الصيني، قسمة كثيرات
الحدود، حقل غالوا من 4 عناصر، وعدّ تلوينات المربع ببيرنسايد.
يعمل بالمكتبة القياسية فقط + NumPy لفحص مصفوفة واحدة.
"""
import math
from fractions import Fraction

import numpy as np

PASS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    PASS.append(name)
    print(f"  [ok] {name}")


# ---------- 1) بيزو وخوارزمية إقليدس: gcd(945, 2415) = 105 ----------
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


print("== بيزو وإقليدس ==")
g, x, y = egcd(945, 2415)
check("gcd(945, 2415) = 105", g == 105)
check("945*(-5) + 2415*2 = 105", 945 * (-5) + 2415 * 2 == 105)
check("تركيبة بيزو من إقليدس الموسعة", 945 * x + 2415 * y == g)

# ---------- 2) المعكوس في Z_n ----------
print("== معكوسات Z_n ==")
check("5 له معكوس في Z12 لأن gcd(5,12)=1", pow(5, -1, 12) == 5)
check("3 ليس له معكوس في Z12 لأن gcd(3,12)=3", math.gcd(3, 12) != 1)
check("7 * 7 = 1 (mod 12)", (7 * 7) % 12 == 1)

# ---------- 3) الأسس المتكررة: 271^321 mod 481 = 47 ----------
print("== الأسس المتكررة ==")
check("271^321 mod 481 = 47", pow(271, 321, 481) == 47)
check("321 = 1 + 64 + 256", 321 == 1 + 64 + 256)

# ---------- 4) آر إس إيه: p=23, q=29, n=667, E=487, D=191 ----------
print("== آر إس إيه ==")
p, q = 23, 29
n, phi = p * q, (p - 1) * (q - 1)
E, D = 487, 191
check("n = 667 و phi = 616", (n, phi) == (667, 616))
check("E*D = 1 (mod phi)", (E * D) % phi == 1)
check("تشفير 25 يعطي 169", pow(25, E, n) == 169)
check("فك تشفير 169 يعيد 25", pow(169, D, n) == 25)

# ---------- 5) التبديلات: الدورات والرتبة والزوجية ----------
print("== التبديلات ==")


def perm_mul(a, b):
    """تركيب تبديلين ممثلين كقوائم (a بعد b)."""
    return [a[b[i]] for i in range(len(b))]


def perm_order(a):
    cur, k = a[:], 1
    while cur != list(range(len(a))):
        cur = perm_mul(a, cur)
        k += 1
    return k


def perm_sign(a):
    inv = sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])
    return -1 if inv % 2 else 1


# (1 2 3)(4 5) في S5: الرتبة = lcm(3,2) = 6، زوجية = (+1)*(-1) = -1
cyc = [1, 2, 0, 4, 3]
check("رتبة (123)(45) = 6", perm_order(cyc) == 6)
check("(123)(45) فردية", perm_sign(cyc) == -1)
check("رتبة دورة طول 3 = 3", perm_order([1, 2, 0]) == 3)
check("|S4| = 24", math.factorial(4) == 24)
check("|A4| = 12", math.factorial(4) // 2 == 12)
check("|D4| = 8", 2 * 4 == 8)

# ---------- 6) لاغرانج على S3: رتبة كل عنصر تقسم 6 ----------
print("== لاغرانج ==")
import itertools

S3 = list(itertools.permutations(range(3)))
check("|S3| = 6", len(S3) == 6)
for s in S3:
    check(f"رتبة عنصر من S3 تقسم 6", perm_order(list(s)) in (1, 2, 3))

# ---------- 7) أويلر وفيرما الصغير ----------
print("== أويلر وفيرما ==")
check("2^10 = 1 (mod 11) فيرما", pow(2, 10, 11) == 1)
check("phi(12) = 4", len([k for k in range(1, 13) if math.gcd(k, 12) == 1]) == 4)
check("5^4 = 1 (mod 12) أويلر", pow(5, 4, 12) == 1)
check("3^6 = 1 (mod 7)", pow(3, 6, 7) == 1)

# ---------- 8) هامينغ: مسافة + كشف الخطأ ----------
print("== هامينغ ==")


def hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


check("d(10101, 11010) = 4", hamming("10101", "11010") == 4)
code = ["00000", "00111", "11100", "11011"]
dmin = min(hamming(a, b) for i, a in enumerate(code) for b in code[i + 1:])
check("dmin للشفرة = 3", dmin == 3)
check("شفرة dmin=3 تصحح خطأ واحداً", (dmin - 1) // 2 == 1)
# مصفوفة فحص التكافؤ لكود هامينغ (7,4): H*G^T = 0
H = np.array([[1, 1, 0, 1, 1, 0, 0],
              [1, 0, 1, 1, 0, 1, 0],
              [0, 1, 1, 1, 0, 0, 1]], dtype=int)
G = np.array([[1, 0, 0, 0, 1, 1, 0],
              [0, 1, 0, 0, 1, 0, 1],
              [0, 0, 1, 0, 0, 1, 1],
              [0, 0, 0, 1, 1, 1, 1]], dtype=int)
check("H * G^T = 0 (mod 2)", np.all((H @ G.T) % 2 == 0))

# ---------- 9) الباقي الصيني: 2134 * 1531 = 3267154 ----------
print("== الباقي الصيني ==")
mods = [95, 97, 98, 99]
vals = [(2134 * 1531) % m for m in mods]
check("2134*1531 = 3267154", 2134 * 1531 == 3267154)


def crt(residues, moduli):
    M = math.prod(moduli)
    x = 0
    for r, m in zip(residues, moduli):
        Mi = M // m
        x += r * Mi * pow(Mi, -1, m)
    return x % M


check("إعادة البناء بالباقي الصيني", crt(vals, mods) == 2134 * 1531)
check("حل x=3 (mod 4), x=4 (mod 5) هو 19", crt([3, 4], [4, 5]) == 19)

# ---------- 10) قسمة كثيرات الحدود ----------
print("== كثيرات الحدود ==")


def poly_div(f, g):
    """f, g قوائم معاملات من الدرجة العليا إلى الدنيا (على Q)."""
    f = [Fraction(c) for c in f]
    g = [Fraction(c) for c in g]
    q = [Fraction(0)] * max(1, len(f) - len(g) + 1)
    r = f[:]
    while len(r) >= len(g) and any(r):
        k = len(r) - len(g)
        c = r[0] / g[0]
        q[len(q) - 1 - k] = c
        for i in range(len(g)):
            r[i] -= c * g[i]
        r = r[1:]
    return q, [c for c in r if c != 0] or [Fraction(0)]


q, r = poly_div([1, -1, 2, -3], [1, -2])  # (x^3-x^2+2x-3) / (x-2)
check("خارج القسمة x^2+x+4", q == [Fraction(1), Fraction(1), Fraction(4)])
check("باقي القسمة 5", r == [Fraction(5)])
# x^2 - 2 غير قابل للاختزال على Q (لا جذر نسبي)، وx^2+1 كذلك على R
check("x^2-2 بلا جذر نسبي: p(1)=-1, p(2)=2", (1**2 - 2, 2**2 - 2) == (-1, 2))
# أيزنشتاين: 16x^5-9x^4+3x^2+6x-21 مع p=3
coeffs = [16, -9, 0, 3, 6, -21]
check("أيزنشتاين p=3: 3 يقسم كل المعاملات عدا القائد", all(c % 3 == 0 for c in coeffs[1:]) and coeffs[0] % 3 != 0)
check("أيزنشتاين: 9 لا يقسم الحد الثابت -21", (-21) % 9 != 0)

# ---------- 11) حقل غالوا GF(4) = Z2[x]/<x^2+x+1> ----------
print("== GF(4) ==")


def gf4_mul(a, b):
    """عناصر 0..3 تمثل 0,1,x,1+x؛ الضرب mod (x^2+x+1)."""
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & 0b100:
            a ^= 0b111  # x^2 = x+1
    return res & 0b11


check("في GF(4): x*x = 1+x", gf4_mul(2, 2) == 3)
check("(1+x)^2 = x في GF(4)", gf4_mul(3, 3) == 2)
check("x^3 = 1 في GF(4)", gf4_mul(gf4_mul(2, 2), 2) == 1)
check("GF(4) له 4 عناصر", len({gf4_mul(a, b) for a in range(4) for b in range(4)}) <= 4)

# ---------- 12) بيرنسايد: تلوينات رؤوس المربع تحت D4 ----------
print("== بيرنسايد ==")


def burnside_square(ncolors):
    # دورات D4 على 4 رؤوس: 1 هوية (4 دورات)، دورانان 90/270 (دورة واحدة)،
    # دوران 180 (دورتان)، انعكاسان قطريان (3 دورات)، انعكاسان محوريّان (دورتان)
    cycles = [4, 1, 2, 1, 2, 2, 3, 3]
    return sum(ncolors ** c for c in cycles) // 8


check("تلوينات المربع بلونين = 6", burnside_square(2) == 6)
check("تلوينات المربع بأربعة ألوان = 55", burnside_square(4) == 55)

# ---------- 13) مجموعات أبيلية من رتبة 540 = 6 ----------
print("== مجموعات أبيلية ==")
# عدد التقسيمات: p(2)=2 لأس 2، p(3)=3 لأس 3، p(1)=1 لأس 5 -> 2*3*1 = 6
def partitions(n, mx=None):
    if n == 0:
        return 1
    if mx is None:
        mx = n
    return sum(partitions(n - k, k) for k in range(1, min(mx, n) + 1))


check("عدد المجموعات الأبيلية من رتبة 540 = 6",
      partitions(2) * partitions(3) * partitions(1) == 6)

# ---------- 14) جذور الوحدة وديموافر ----------
print("== جذور الوحدة ==")
import cmath

z = cmath.exp(2j * math.pi / 8)
check("الجذر الثامن للوحدة أس 8 = 1", abs(z ** 8 - 1) < 1e-12)
check("ديموافر: (cos+isin)^3 = cos3+isin3",
      abs((cmath.exp(1j * 0.7)) ** 3 - cmath.exp(3j * 0.7)) < 1e-12)

print(f"\nكل الفحوصات ناجحة: {len(PASS)} فحصاً.")
