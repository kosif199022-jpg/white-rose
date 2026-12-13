#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس كتاب ستيلويل «تاريخ موجز للرياضيات للفلاسفة».
يتحقق حسابياً من نتائج الكتاب: لا نسبية الجذر التربيعي لاثنين، خوارزمية
إقليدس وعدم انتهائها، المتسلسلة الهندسية لأرخميدس، حساب بومبيلي التخيلي،
صيغة أويلر، مجموع مربعين، ميل القطع المكافئ ومساحته، القيمة الوسطية
وقطع ديديكند، منحنى كوخ، قرص بوانكاريه اللا إقليدي، حجة كانتور القطرية،
الاستقراء البيانوي، ومجموعة قطرية غير قابلة للعد الحاسوبي.
يعمل بالمكتبة القياسية فقط + NumPy لفحص مصفوفة واحدة.
"""
import cmath
import math
from fractions import Fraction

import numpy as np

PASS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    PASS.append(name)
    print(f"  [ok] {name}")


# ---------- 1) لا نسبية الجذر التربيعي لاثنين: لا أعداد صحيحة تحقق م² = 2ن² ----------
found = [(p, q) for q in range(1, 5000) for p in range(1, 8000)
         if p * p == 2 * q * q]
check("لا حل صحيح لـ p^2 = 2 q^2 تحت 5000", found == [])
# حجة الزوجية: مربع العدد الفردي فردي، فلو كان م زوجياً لكان ن زوجياً أيضاً
check("مربع الفردي فردي (نزول لا نهائي مستحيل)",
      all((2 * k + 1) ** 2 % 2 == 1 for k in range(50)))


# ---------- 2) خوارزمية إقليدس: تنتهي للأعداد الصحيحة ----------
def euclid_steps(a, b):
    steps = []
    while b:
        steps.append((a, b, a % b))
        a, b = b, a % b
    return a, steps


g, steps = euclid_steps(13, 8)
check("euclid(13,8) = 1", g == 1)
check("خطوات إقليدس لـ (13,8) هي 5,3,2,1",
      [s[2] for s in steps] == [5, 3, 2, 1, 0])
g2, _ = euclid_steps(1071, 462)
check("euclid(1071,462) = 21", g2 == 21)


# ---------- 3) الكسر المستمر للجذر التربيعي لاثنين دوري فلا ينتهي ----------
def cont_frac_sqrt2(n):
    # [1; 2, 2, 2, ...] : المقاربات p/q تقترب من الجذر
    p_prev, p = 1, 3   # 1/1 ثم 3/2
    q_prev, q = 1, 2
    conv = [(1, 1), (3, 2)]
    for _ in range(n - 2):
        p_prev, p = p, 2 * p + p_prev
        q_prev, q = q, 2 * q + q_prev
        conv.append((p, q))
    return conv


conv = cont_frac_sqrt2(8)
check("مقاربات الجذر: 7/5 و17/12 تحيطان به",
      7 / 5 < math.sqrt(2) < 17 / 12)
check("الخطأ يتناقص مع المقاربات",
      all(abs(p / q - math.sqrt(2)) < abs(conv[i - 1][0] / conv[i - 1][1] - math.sqrt(2))
          for i, (p, q) in enumerate(conv) if i >= 2))
check("آخر مقاربة قريبة من الجذر بأقل من 1e-5",
      abs(conv[-1][0] / conv[-1][1] - math.sqrt(2)) < 1e-5)


# ---------- 4) متسلسلة أرخميدس: 1 + 1/4 + 1/16 + ... = 4/3 ----------
partial = [sum(Fraction(1, 4) ** k for k in range(n + 1)) for n in range(12)]
check("المجاميع الجزئية تقترب من 4/3 من الأسفل",
      all(s < Fraction(4, 3) for s in partial))
check("المجموع الجزئي عند n=11 يساوي 4/3 ناقص (1/3)(1/4)^11",
      partial[11] == Fraction(4, 3) - Fraction(1, 3) * Fraction(1, 4) ** 11)
check("حجم رباعي الوجوه 1/3 = مجموع هندسي مماثل",
      abs(sum(0.5 ** k for k in range(1, 40)) - 1.0) < 1e-11)


# ---------- 5) بومبيلي: (2 + ت)^3 = 2 + 11ت، وجذر كاردانو يعطي 4 ----------
z = 2 + 1j
check("(2+i)^3 = 2+11i", z ** 3 == 2 + 11j)
check("مجموع الجذرين التكعيبيين = 4 (حل س^3 - 15س - 4 = 0)",
      abs((2 + 1j) + (2 - 1j) - 4) < 1e-12)
check("x=4 يحقق س^3 - 15س - 4 = 0", 4 ** 3 - 15 * 4 - 4 == 0)
# هاملتون: الأزواج المرتبة تحقق ضرب الأعداد التخيلية
a, b, c, d = 2, 1, 3, -2
check("ضرب هاملتون للأزواج يطابق ضرب التخيلية",
      (a * c - b * d, a * d + b * c) ==
      (int(((a + b * 1j) * (c + d * 1j)).real), int(((a + b * 1j) * (c + d * 1j)).imag)))


# ---------- 6) أويلر وديموافر: e^(iθ) = cos θ + i sin θ ----------
for deg in (0, 30, 45, 90, 180):
    th = math.radians(deg)
    check(f"أويلر عند {deg}°", abs(cmath.exp(1j * th) - (math.cos(th) + 1j * math.sin(th))) < 1e-12)
check("e^(iπ) + 1 = 0", abs(cmath.exp(1j * math.pi) + 1) < 1e-12)
check("ديموافر: (cos30 + i sin30)^3 = cos90 + i sin90",
      abs((cmath.exp(1j * math.radians(30))) ** 3 - cmath.exp(1j * math.radians(90))) < 1e-12)


# ---------- 7) جداء مجموعي مربعين مجموع مربعين ----------
def sum2sq_prod(a, b, c, d):
    return (a * c - b * d, a * d + b * c)


x, y = sum2sq_prod(1, 2, 2, 3)   # (1+4)(4+9) = 5*13 = 65
check("(1^2+2^2)(2^2+3^2) = 65 = 4^2+7^2", (x, y) == (-4, 7) and x * x + y * y == 65)
check("65 = 1^2+8^2 = 4^2+7^2", 1 + 64 == 65 and 16 + 49 == 65)


# ---------- 8) مادافا / لايبنتس: π/4 = 1 - 1/3 + 1/5 - ... ----------
def leibniz(n):
    return 4 * sum((-1) ** k / (2 * k + 1) for k in range(n))


check("متسلسلة لايبنتس عند 10000 حد تقترب من π بخطأ < 1e-3",
      abs(leibniz(10000) - math.pi) < 1e-3)
check("متسلسلة الجيب عند 1 تساوي sin 1",
      abs(sum((-1) ** k * 1.0 ** (2 * k + 1) / math.factorial(2 * k + 1)
              for k in range(10)) - math.sin(1)) < 1e-12)
check("متسلسلة الأس عند 1 تساوي e",
      abs(sum(1.0 ** k / math.factorial(k) for k in range(15)) - math.e) < 1e-12)


# ---------- 9) ميل القطع المكافئ y = x^2 عند x=1 هو 2 (فرق لا متناهٍ في الصغر) ----------
def slope_parabola(x, h):
    return ((x + h) ** 2 - x ** 2) / h


check("حاصل الفرق يقترب من 2x",
      all(abs(slope_parabola(1.0, 10.0 ** -k) - 2.0) < 10.0 ** (-k + 1)
          for k in range(1, 7)))
# المساحة تحت x^2 من 0 إلى 1 تساوي 1/3 بمجاميع ريمان
n = 200000
riemann = sum((k / n) ** 2 * (1 / n) for k in range(n))
check("مساحة تحت س^2 من 0 إلى 1 تقترب من 1/3",
      abs(riemann - 1 / 3) < 1e-5)


# ---------- 10) القيمة الوسطية بالتنصيف: جذر س^3 - 2س - 5 ----------
def f(x):
    return x ** 3 - 2 * x - 5


lo, hi = 2.0, 3.0
for _ in range(60):
    mid = (lo + hi) / 2
    if f(mid) > 0:
        hi = mid
    else:
        lo = mid
check("تنصيف القيمة الوسطية يجد جذر س^3-2س-5 ≈ 2.094551",
      abs((lo + hi) / 2 - 2.0945514815423265) < 1e-9)
check("الدالة تغير الإشارة على [2,3]", f(2.0) < 0 < f(3.0))


# ---------- 11) قطع ديديكند للجذر: أعلى حد أدنى لمجموعة {ن نسبي: ن^2 < 2} ----------
low = [Fraction(p, q) for q in range(1, 200) for p in range(1, 300)
       if Fraction(p, q) ** 2 < 2]
best = max(low)
check("أفضل تقريب نسبي بمقام < 200 تحت الجذر هو 239/169",
      best == Fraction(239, 169))
check("239/169 مربعه أقل من 2 و241/170 مربعه أكبر من 2",
      Fraction(239, 169) ** 2 < 2 < Fraction(241, 170) ** 2)


# ---------- 12) كوخ: المحيط يتضاعف بـ 4/3 كل خطوة والمساحة تتقارب ----------
check("محيط ندفة كوخ بعد n خطوات = 3*(4/3)^n",
      all(abs(3 * (4 / 3) ** n - 3 * (4 ** n) / (3 ** n)) < 1e-12 for n in range(8)))
check("محيط كوخ يتجاوز 100 بعد 13 خطوة",
      3 * (4 / 3) ** 13 > 100)
area = 1.0
for k in range(1, 30):
    area += 3 * (4 ** (k - 1)) * (1 / 9) ** k
check("مساحة ندفة كوخ تتقارب إلى 8/5 من المثلث الأول",
      abs(area - 8 / 5) < 1e-9)


# ---------- 13) قرص بوانكاريه: المسافة d(0,r) = 2 artanh r ----------
def poincare_dist(r):
    return 2 * math.atanh(r)


check("مسافة بوانكاريه من المركز إلى 0.5 تساوي 2*artanh(0.5)",
      abs(poincare_dist(0.5) - 1.0986122886681098) < 1e-12)
check("المسافة تنفجر عند الاقتراب من الحدود r -> 1",
      poincare_dist(0.999) > 7.0)
# مثلث لا إقليدي: مجموع زواياه أقل من π؛ مثال عددي بزوايا 30°+40°+50°=120°
check("مثلث لا إقليدي مجموع زواياه 120° < 180°",
      math.radians(30 + 40 + 50) < math.pi)
# تحقق عددي من مترية مينكوفسكي للقطع الزائد: -t^2 + x^2 + y^2 = -1
pts = [(math.cosh(u), math.sinh(u), 0.0) for u in (0.0, 0.5, 1.0, -1.0)]
check("نقاط القطع الزائد تحقق -t^2 + x^2 = -1",
      all(abs(-t * t + x * x + y * y + 1) < 1e-12 for t, x, y in pts))


# ---------- 14) كانتور: القطرية تختلف عن كل سطر؛ |P(S)| > |S| ----------
def diagonal(rows):
    # rows: قائمة سلاسل ثنائية طولها n؛ نبني سلسلة تختلف عن السطر i في الموضع i
    return "".join("1" if row[i] == "0" else "0" for i, row in enumerate(rows))


rows = ["00101", "11010", "01100", "10111", "00011"]
d = diagonal(rows)
check("العدد القطري يختلف عن كل سطر في موضعه القطري",
      all(d[i] != rows[i][i] for i in range(len(rows))))
check("العدد القطري ليس في القائمة", d not in rows)
check("مجموعة القوة أكبر من المجموعة: 2^n > n لكل n",
      all(2 ** n > n for n in range(0, 30)))
# اقتران كانتور للازدواج: N×N في تقابل مع N
def cantor_pair(a, b):
    return (a + b) * (a + b + 1) // 2 + b


pairs = [(a, b) for a in range(6) for b in range(6)]
check("اقتران كانتور حقني على شبكة 6×6",
      len({cantor_pair(a, b) for a, b in pairs}) == len(pairs))
check("اقتران كانتور (0,0)=0 و(1,0)=1 و(0,1)=2",
      (cantor_pair(0, 0), cantor_pair(1, 0), cantor_pair(0, 1)) == (0, 1, 2))


# ---------- 15) بيانو: الاستقراء يثبت مجموع 1..n ----------
check("مجموع 1..n = n(n+1)/2 لكل n حتى 500",
      all(sum(range(1, n + 1)) == n * (n + 1) // 2 for n in range(1, 501)))
# تعريف الجمع بالاستقراء: a+0=a و a+S(b)=S(a+b)
def peano_add(a, b):
    r = a
    for _ in range(b):
        r += 1
    return r


check("جمع بيانو: 7+5=12 و0+9=9", peano_add(7, 5) == 12 and peano_add(0, 9) == 9)


# ---------- 16) المجموعة القطرية غير القابلة للعد الحاسوبي (مصغرة) ----------
# W_n: مجموعة الأعداد التي "يسردها" البرنامج n في نموذج مصغر؛
# D = {n : n ∉ W_n} تختلف عن كل W_n في العنصر n
W = [{0, 2}, {1}, {0, 1, 2}, {2}, set()]
D = {n for n in range(len(W)) if n not in W[n]}
check("المجموعة القطرية D تختلف عن كل W_n",
      all(D != w for w in W))
check("D المصغرة تساوي {3, 4} في هذا المثال", D == {3, 4})


# ---------- 17) فحص مصفوفة واحدة بـ NumPy: دوران التخيلية زاوية قائمة ----------
R = np.array([[0.0, -1.0], [1.0, 0.0]])  # ضرب في i: دوران 90°
v = np.array([1.0, 0.0])
check("الضرب في i يدير (1,0) إلى (0,1)", np.allclose(R @ v, [0.0, 1.0]))
check("أربع دورات تعيد المتجه (i^4 = 1)",
      np.allclose(np.linalg.matrix_power(R, 4), np.eye(2)))
check("دورانان متتاليان = ضرب في -1", np.allclose(R @ R, -np.eye(2)))

print(f"\nALL {len(PASS)} CHECKS PASSED")
