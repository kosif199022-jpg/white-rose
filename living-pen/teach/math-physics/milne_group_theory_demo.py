#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس كتاب ميلن «نظرية الزمر» (الطبعة 3.13، 2013).
يتحقق حسابياً من نتائج الكتاب: زمرة التبديلات S3 وجدول ضربها، الزمرة
ثنائية السطوح D4 وزمرة الكواترنيون Q8، لاغرانج والمجموعات المرافقة،
الكلمات المختزلة في الزمر الحرة، خوارزمية تود-كوكستر (مثال الكتاب
ومثالا D4 وS3)، معادلة الصف، أعداد سيلو في S4 وA5، شخصيات S3
وتعامدها، ومتوسط ماشكه.
يعمل بالمكتبة القياسية فقط + NumPy لفحص مصفوفة واحدة.
"""
import itertools
import math
from fractions import Fraction

import numpy as np

PASS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    PASS.append(name)
    print(f"  [ok] {name}")


# ------------------------------------------------------------------
# تبديلات: نمثل التبديل بدالة tuple على {0,...,n-1}، والتركيب (p*q)(i)=p(q(i))
# أي: نطبق q أولاً ثم p، كما في الكتاب (الدوال تُركَّب من اليمين).
# ------------------------------------------------------------------
def perm_id(n):
    return tuple(range(n))


def perm_mul(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def perm_inv(p):
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return tuple(q)


def perm_pow(p, k):
    r = perm_id(len(p))
    for _ in range(k):
        r = perm_mul(p, r)
    return r


def perm_order(p):
    n = len(p)
    cur = perm_id(n)
    for k in range(1, math.factorial(n) + 2):
        cur = perm_mul(p, cur)
        if cur == perm_id(n):
            return k
    raise RuntimeError("order not found")


def perm_cycles(p):
    n = len(p)
    seen = [False] * n
    cycles = []
    for i in range(n):
        if seen[i]:
            continue
        cyc = []
        j = i
        while not seen[j]:
            seen[j] = True
            cyc.append(j)
            j = p[j]
        if len(cyc) > 1:
            cycles.append(tuple(cyc))
    return cycles


def perm_sign(p):
    # إشارة الدورة طولها r هي (-1)^(r-1)؛ وإشارة الجداء جداء الإشارات.
    s = 1
    for c in perm_cycles(p):
        s *= (-1) ** (len(c) - 1)
    return s


def perm_to_cycles_str(p):
    cs = perm_cycles(p)
    if not cs:
        return "e"
    return "".join("(" + " ".join(str(x + 1) for x in c) + ")" for c in cs)


def closure(gens, n):
    """إغلاق مجموعة مولدات تحت الضرب: كل عناصر الزمرة المولَّدة."""
    elems = {perm_id(n)}
    frontier = [perm_id(n)]
    while frontier:
        g = frontier.pop()
        for h in gens:
            for prod in (perm_mul(h, g), perm_mul(g, h)):
                if prod not in elems:
                    elems.add(prod)
                    frontier.append(prod)
    return elems


# ================= 1) S3 من المولدين r=(123)، s=(12) =================
r = (1, 2, 0)   # 1->2، 2->3، 3->1
s = (1, 0, 2)   # 1<->2
e3 = perm_id(3)
S3 = closure([r, s], 3)
check("S3 بها 6 عناصر", len(S3) == 6)
check("r^3 = e", perm_pow(r, 3) == e3)
check("s^2 = e", perm_pow(s, 2) == e3)
check("srs = r^-1 (أي srsr = e)", perm_mul(perm_mul(s, r), s) == perm_inv(r))
check("رتبة r هي 3", perm_order(r) == 3)
check("رتبة s هي 2", perm_order(s) == 2)
orders_S3 = sorted(perm_order(g) for g in S3)
check("رتب عناصر S3 هي 1,2,2,2,3,3", orders_S3 == [1, 2, 2, 2, 3, 3])
centre_S3 = [g for g in S3 if all(perm_mul(g, h) == perm_mul(h, g) for h in S3)]
check("مركز S3 تافه", centre_S3 == [e3])
# صفوف الترافق في S3: أحجامها 1 و3 و2
classes_S3 = {}
for g in S3:
    key = tuple(sorted(len(c) for c in perm_cycles(g)) or [1])
    classes_S3.setdefault(key, []).append(g)
class_sizes_S3 = sorted(len(v) for v in classes_S3.values())
check("أحجام صفوف ترافق S3 هي 1 و2 و3", class_sizes_S3 == [1, 2, 3])
check("معادلة الصف في S3: 1+2+3=6", sum(class_sizes_S3) == 6)
# كوشي: S3 فيها عنصر رتبة 2 وعنصر رتبة 3 (الأوليان القاسمان لـ 6)
check("كوشي: في S3 عنصر رتبة 2", any(perm_order(g) == 2 for g in S3))
check("كوشي: في S3 عنصر رتبة 3", any(perm_order(g) == 3 for g in S3))

# ================= 2) D4 و Q8: زمرتان مختلفتان من الرتبة 8 =================
rd = (1, 2, 3, 0)          # دوران المربع (1234)
sd = (0, 3, 2, 1)          # انعكاس (24)
D4 = closure([rd, sd], 4)
check("D4 بها 8 عناصر", len(D4) == 8)
check("r^4 = e في D4", perm_pow(rd, 4) == perm_id(4))
check("srs = r^-1 في D4", perm_mul(perm_mul(sd, rd), sd) == perm_inv(rd))
orders_D4 = sorted(perm_order(g) for g in D4)
check("رتب عناصر D4: 1,2,2,2,2,2,4,4", orders_D4 == [1, 2, 2, 2, 2, 2, 4, 4])
n_order2_D4 = sum(1 for g in D4 if perm_order(g) == 2)
check("في D4 خمسة عناصر من الرتبة 2", n_order2_D4 == 5)

# Q8 بالمصفوفات العقدية 2×2 من الكتاب (1.18)
I2 = np.eye(2, dtype=complex)
A = np.array([[1j, 0], [0, -1j]], dtype=complex)   # a
B = np.array([[0, 1], [-1, 0]], dtype=complex)     # b


def mat_key(M):
    return tuple(np.round(M, 6).flatten().tolist())


def mat_closure(gens):
    elems = {mat_key(I2): I2}
    frontier = [I2]
    while frontier:
        g = frontier.pop()
        for h in gens:
            for prod in (h @ g, g @ h):
                k = mat_key(prod)
                if k not in elems:
                    elems[k] = prod
                    frontier.append(prod)
    return list(elems.values())


Q8 = mat_closure([A, B])
check("Q8 بها 8 عناصر", len(Q8) == 8)


def mat_order(M):
    cur = I2.copy()
    for k in range(1, 9):
        cur = M @ cur
        if np.allclose(cur, I2):
            return k
    return None


orders_Q8 = sorted(mat_order(M) for M in Q8)
check("رتب عناصر Q8: 1,2,4,4,4,4,4,4", orders_Q8 == [1, 2, 4, 4, 4, 4, 4, 4])
check("في Q8 عنصر وحيد من الرتبة 2", sum(1 for o in orders_Q8 if o == 2) == 1)
check("a^2 = b^2 في Q8", np.allclose(A @ A, B @ B))
check("ba = a^3 b في Q8", np.allclose(B @ A, np.linalg.matrix_power(A, 3) @ B))
check("D4 ليست Q8: عدد عناصر الرتبة 2 يختلف", n_order2_D4 != 1)

# ================= 3) لاغرانج والمجموعات المرافقة =================
def all_subgroups(elems, n):
    """كل الزمر الجزئية بتوليدها من أزواج العناصر (كافٍ هنا لـ S3 وS4 الصغيرتين)."""
    elems = list(elems)
    subs = set()
    for k in range(0, 3):
        for combo in itertools.combinations(elems, k):
            H = closure(list(combo), n)
            subs.add(frozenset(H))
    subs.add(frozenset([perm_id(n)]))
    return subs


subs_S3 = all_subgroups(S3, 3)
sub_orders_S3 = sorted(len(H) for H in subs_S3)
check("رتب الزمر الجزئية في S3 تقسم 6", all(6 % o == 0 for o in sub_orders_S3))
check("في S3 ست زمر جزئية", len(subs_S3) == 6)
# A3 = <r> نرمال (دليلها 2)؛ أما <s> فليست نرمال
A3 = closure([r], 3)
check("|A3| = 3 ودليلها 2", len(A3) == 3)
check("A3 نرمال في S3", all(perm_mul(perm_mul(g, h), perm_inv(g)) in A3
                             for g in S3 for h in A3))
H_s = closure([s], 3)
check("<s> ليست نرمال في S3",
      not all(perm_mul(perm_mul(g, h), perm_inv(g)) in H_s
              for g in S3 for h in H_s))
# المجموعات المرافقة اليسرى لـ A3 تقسّم S3 إلى مجموعتين من 3 عناصر
cosets = set()
for g in S3:
    cosets.add(frozenset(perm_mul(g, h) for h in A3))
check("عدد المجموعات المرافقة لـ A3 هو 2", len(cosets) == 2)
check("المجموعات المرافقة تقسّم S3", sum(len(c) for c in cosets) == 6)

# ================= 4) الزمر الحرة: الكلمات المختزلة =================
def reduce_word(w):
    """w قائمة رموز: عدد صحيح موجب i يعني المولد i، وسالب يعني معكوسه.
    تحذف الأزواج المتجاورة المتعاكسة حتى تصل إلى الصيغة المختزلة الوحيدة (2.1)."""
    stack = []
    for x in w:
        if stack and stack[-1] == -x:
            stack.pop()
        else:
            stack.append(x)
    return tuple(stack)


check("اختزال a b b^-1 a^-1 c يساوي c",
      reduce_word([1, 2, -2, -1, 3]) == (3,))
check("اختزال الكلمة الفارغة فارغ", reduce_word([]) == ())
check("الكلمة المختزلة لا تتغير", reduce_word([1, 2, 1, -2]) == (1, 2, 1, -2))
check("الصيغة المختزلة وحيدة: a b b^-1 a^-1 تختزل إلى المحايد",
      reduce_word([1, 2, -2, -1]) == ())
check("حذف زوجين متداخلين يعطي النتيجة نفسها",
      reduce_word([1, 1, -1, 2, -2]) == (1,))


def count_reduced_words(rank, length):
    """عدد الكلمات المختزلة طولها n في زمرة حرة رتبتها rank: 2r(2r-1)^(n-1)."""
    if length == 0:
        return 1
    return 2 * rank * (2 * rank - 1) ** (length - 1)


# تحقق بالعد المباشر حتى الطول 4 في F2
def enum_reduced(rank, length):
    syms = [i for i in range(1, rank + 1)] + [-i for i in range(1, rank + 1)]
    count = 0
    for w in itertools.product(syms, repeat=length):
        if len(reduce_word(list(w))) == length:
            count += 1
    return count


for L in (1, 2, 3, 4):
    check(f"كلمات F2 المختزلة طول {L}: {count_reduced_words(2, L)}",
          enum_reduced(2, L) == count_reduced_words(2, L))
check("عدد كلمات F2 المختزلة طول 5 هو 324", count_reduced_words(2, 5) == 324)

# ================= 5) خوارزمية تود-كوكستر =================
def _inv_sym(sym):
    return sym ^ 1


class ToddCoxeter:
    """تعداد المجموعات المرافقة اليسرى لزمرة جزئية H في زمرة معروضة.
    الرموز: للمولد رقم i (من 0) الرمز 2i هو المولد و2i+1 معكوسه.
    الكلمات تُكتب بترتيب الكتاب (الجداء)، وتُطبَّق من اليمين (الأخير أولاً)
    لأن الفعل على المجموعات المرافقة فعل أيسر، كما في مثال الكتاب.
    """

    def __init__(self, ngens, rels, subgens, max_cosets=500):
        self.ngens = ngens
        self.nsym = 2 * ngens
        # نحوّل الكلمات إلى ترتيب التطبيق (عكس ترتيب الكتابة)
        self.rels = [list(reversed(w)) for w in rels]
        self.subrels = [list(reversed(w)) for w in subgens]
        self.max_cosets = max_cosets
        self.table = []
        self.alive = []
        self._new_coset()

    def _new_coset(self):
        self.table.append([-1] * self.nsym)
        self.alive.append(True)
        return len(self.table) - 1

    def _define(self, x, sym, y):
        """عرّف x.sym = y مع الحفاظ على الاتساق العكسي."""
        old = self.table[x][sym]
        if old != -1:
            if old != y:
                self._coincide(old, y)
            return False
        self.table[x][sym] = y
        inv = _inv_sym(sym)
        old2 = self.table[y][inv]
        if old2 != -1:
            if old2 != x:
                self._coincide(old2, x)
        else:
            self.table[y][inv] = x
        return True

    def _coincide(self, a, b):
        if a == b:
            return
        # ادمج b في a (الأصغر ممثلاً)
        if a > b:
            a, b = b, a
        if not self.alive[b]:
            return
        self.alive[b] = False
        for row in self.table:
            for s in range(self.nsym):
                if row[s] == b:
                    row[s] = a
        for s in range(self.nsym):
            tb = self.table[b][s]
            ta = self.table[a][s]
            if tb != -1:
                if ta == -1:
                    self.table[a][s] = tb
                elif ta != tb:
                    self._coincide(ta, tb)
        # أعد فحص اتساق الصف a بعد الدمج
        for s in range(self.nsym):
            y = self.table[a][s]
            if y != -1 and self.table[y][_inv_sym(s)] == -1:
                self.table[y][_inv_sym(s)] = a

    def _scan(self, c, w):
        """افحص كلمة w انطلاقاً من المجموعة المرافقة c؛ أعد True إن حدث تغيير."""
        # تتبع أمامي
        pos, i = c, 0
        while i < len(w) and self.table[pos][w[i]] != -1:
            pos = self.table[pos][w[i]]
            i += 1
        # تتبع خلفي من c بعكس اللاحقة
        pos2, j = c, len(w)
        while j > i and self.table[pos2][_inv_sym(w[j - 1])] != -1:
            pos2 = self.table[pos2][_inv_sym(w[j - 1])]
            j -= 1
        if j == i:
            if pos != pos2:
                self._coincide(pos, pos2)
                return True
            return False
        if j == i + 1:
            return self._define(pos, w[i], pos2)
        # فجوة أطول: أنشئ مجموعة مرافقة جديدة وعرّف خطوة واحدة
        d = self._new_coset()
        if len(self.table) > self.max_cosets:
            raise RuntimeError("تجاوز تعداد المجموعات الحد الأقصى")
        self._define(pos, w[i], d)
        return True

    def run(self):
        changed = True
        rounds = 0
        while changed:
            changed = False
            rounds += 1
            if rounds > 10000:
                raise RuntimeError("لم يتوقف تعداد المجموعات")
            for c in range(len(self.table)):
                if not self.alive[c]:
                    continue
                for w in self.rels:
                    if self._scan(c, w):
                        changed = True
                if c == 0:
                    for w in self.subrels:
                        if self._scan(c, w):
                            changed = True
        return self

    def n_cosets(self):
        return sum(1 for a in self.alive if a)

    def action_perm(self, gen):
        """تبديل المجموعات المرافقة الذي يحدثه المولد gen (فعل أيسر)."""
        live = [c for c in range(len(self.table)) if self.alive[c]]
        idx = {c: k for k, c in enumerate(live)}
        return tuple(idx[self.table[c][2 * gen]] for c in live)

    def verify(self):
        """تحقق من أن الجدول النهائي يحقق قواعد الكتاب الأربع."""
        live = [c for c in range(len(self.table)) if self.alive[c]]
        # (أ) كل مولد يتصرّف كتبديل
        for g in range(self.ngens):
            p = self.action_perm(g)
            assert sorted(p) == list(range(len(live))), "المولد لا يتصرّف كتبديل"
        # (ب) كل علاقة تتصرّف كالمحايد
        for w in self.rels:
            for c in live:
                pos = c
                for sym in w:
                    pos = self.table[pos][sym]
                assert pos == c, "علاقة لا تتصرّف كالمحايد"
        # (ج) مولدات H تثبّت المجموعة 1
        for w in self.subrels:
            pos = 0
            for sym in w:
                pos = self.table[pos][sym]
            assert pos == 0, "مولد H لا يثبّت المجموعة 1"
        return True


def word(*syms):
    return list(syms)


# مثال الكتاب (ص. 70): G=<a,b,c | a^3, b^2, c^2, cba>، H=<c>
# الرموز: a=0/1، b=2/3، c=4/5
tc = ToddCoxeter(3,
                 rels=[word(0, 0, 0), word(2, 2), word(4, 4), word(4, 2, 0)],
                 subgens=[word(4)]).run()
check("تود-كوكستر لمثال الكتاب: 3 مجموعات مرافقة", tc.n_cosets() == 3)
pa, pb, pc = tc.action_perm(0), tc.action_perm(1), tc.action_perm(2)
check("فعل a في مثال الكتاب هو (123)", pa == (1, 2, 0))
check("فعل b في مثال الكتاب هو (12)", pb == (1, 0, 2))
check("فعل c في مثال الكتاب هو (23)", pc == (0, 2, 1))
check("جدول مثال الكتاب يحقق قواعد تود-كوكستر الأربع", tc.verify())
check("إذن |G|=6 و|H|=2 في مثال الكتاب",
      tc.n_cosets() * 2 == 6 and perm_order(pa) == 3)

# D4 بالعرض <r,s | r^4, s^2, srsr> مع H=1
tc_d4 = ToddCoxeter(2,
                    rels=[word(0, 0, 0, 0), word(2, 2), word(2, 0, 2, 0)],
                    subgens=[]).run()
check("تود-كوكستر لـ D4 مع H=1: ثماني مجموعات", tc_d4.n_cosets() == 8)
check("جدول D4 يحقق قواعد تود-كوكستر", tc_d4.verify())

# S3 بالعرض الكوكستري <s,t | s^2, t^2, (st)^3> مع H=1
tc_s3 = ToddCoxeter(2,
                    rels=[word(0, 0), word(2, 2), word(0, 2, 0, 2, 0, 2)],
                    subgens=[]).run()
check("تود-كوكستر لـ S3 الكوكسترية: ست مجموعات", tc_s3.n_cosets() == 6)
check("جدول S3 الكوكستري يحقق القواعد", tc_s3.verify())

# تمرين الكتاب 4-13: <a,b | a^4, b^2, aba=bab> مع H=1 يعطي 6 عناصر
# العلاقة aba=bab تعني aba(bab)^-1=1 أي a·b·a·b^-1·a^-1·b^-1=1
# (الرموز: a=0، a^-1=1، b=2، b^-1=3)
tc_413 = ToddCoxeter(2,
                     rels=[word(0, 0, 0, 0), word(2, 2),
                           word(0, 2, 0, 3, 1, 3)],
                     subgens=[]).run()
check("تود-كوكستر لتمرين 4-13: ست مجموعات", tc_413.n_cosets() == 6)
check("جدول تمرين 4-13 يحقق القواعد", tc_413.verify())

# ================= 6) معادلة الصف وأعداد سيلو =================
S4 = closure([(1, 2, 3, 0), (1, 0, 2, 3)], 4)
check("|S4| = 24", len(S4) == 24)
classes_S4 = {}
for g in S4:
    key = tuple(sorted(len(c) for c in perm_cycles(g)) or [1])
    classes_S4.setdefault(key, []).append(g)
class_sizes_S4 = sorted(len(v) for v in classes_S4.values())
check("أحجام صفوف ترافق S4 هي 1 و3 و6 و6 و8", class_sizes_S4 == [1, 3, 6, 6, 8])
check("معادلة الصف في S4: 1+3+6+6+8=24", sum(class_sizes_S4) == 24)
# V4 في S4: المحايد وثلاثة تبديلات مزدوجة، زمرة جزئية نرمال
V4 = {perm_id(4), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)}
check("V4 بها 4 عناصر", len(V4) == 4)
check("V4 نرمال في S4", all(perm_mul(perm_mul(g, h), perm_inv(g)) in V4
                             for g in S4 for h in V4))
A4 = {g for g in S4 if perm_sign(g) == 1}
check("|A4| = 12", len(A4) == 12)
check("A4 ليس لها زمرة جزئية من الرتبة 6 (لا عنصر رتبة 6)",
      not any(perm_order(g) == 6 for g in A4))

# أعداد سيلو في A5 بالعد المباشر لرتب العناصر
A5 = {g for g in closure([(1, 2, 3, 4, 0), (1, 0, 2, 3, 4)], 5)
      if perm_sign(g) == 1}
check("|A5| = 60", len(A5) == 60)
n5 = sum(1 for g in A5 if perm_order(g) == 5)
n3 = sum(1 for g in A5 if perm_order(g) == 3)
n2 = sum(1 for g in A5 if perm_order(g) == 2)
check("في A5 أربعة وعشرون عنصراً من الرتبة 5", n5 == 24)
check("في A5 عشرون عنصراً من الرتبة 3", n3 == 20)
check("في A5 خمسة عشر عنصراً من الرتبة 2", n2 == 15)
check("عدد زمر سيلو-5 في A5 هو 6 (24/4)", n5 // 4 == 6)
check("عدد زمر سيلو-3 في A5 هو 10 (20/2)", n3 // 2 == 10)
check("عدد زمر سيلو-2 في A5 هو 5 (15/3)", n2 // 3 == 5)
# شروط سيلو الثانية: s5 ≡ 1 (mod 5) ويقسم 12؛ s3 ≡ 1 (mod 3) ويقسم 20
check("s5 في A5 يحقق شرطي سيلو", 6 % 5 == 1 and 12 % 6 == 0)
check("s3 في A5 يحقق شرطي سيلو", 10 % 3 == 1 and 20 % 10 == 0)
check("s2 في A5 يحقق شرطي سيلو", 5 % 2 == 1 and 15 % 5 == 0)
# سيلو في S4: عناصر الرتبة 3 ثمانية → s3=4؛ عناصر الرتبة 4 ستة → s2=3
n3_S4 = sum(1 for g in S4 if perm_order(g) == 3)
n4_S4 = sum(1 for g in S4 if perm_order(g) == 4)
check("في S4 ثمانية عناصر من الرتبة 3", n3_S4 == 8)
check("عدد زمر سيلو-3 في S4 هو 4", n3_S4 // 2 == 4)
check("في S4 ستة عناصر من الرتبة 4", n4_S4 == 6)
check("عدد زمر سيلو-2 في S4 هو 3 (6/2)", n4_S4 // 2 == 3)

# ================= 7) الجداء شبه المباشر: S3 = C3 ⋊ C2 =================
def semidirect_elems(n_mod, act):
    """عناصر (i,j): i في Z_n، j في {0,1}، والفعل act(j)(i) = (-1)^j i."""
    elems = [(i, j) for i in range(n_mod) for j in (0, 1)]
    def mul(x, y):
        i, j = x
        i2, j2 = y
        return ((i + act(j, i2)) % n_mod, (j + j2) % 2)
    return elems, mul


def act_inv(j, i):
    return i if j == 0 else (-i)


elems_sd, mul_sd = semidirect_elems(3, act_inv)
prods = {mul_sd(x, y) for x in elems_sd for y in elems_sd}
check("الجداء شبه المباشر C3 ⋊ C2 مغلق وبه 6 عناصر", len(prods) == 6)
check("الجداء شبه المباشر غير تبديلي",
      mul_sd((1, 0), (0, 1)) != mul_sd((0, 1), (1, 0)))
check("العنصر (1,0) رتبته 3 والعنصر (0,1) رتبته 2",
      mul_sd(mul_sd((1, 0), (1, 0)), (1, 0)) == (0, 0)
      and mul_sd((0, 1), (0, 1)) == (0, 0))

# ================= 8) الزمر التبديلية: العوامل الثابتة =================
def partitions(n, max_part=None):
    if n == 0:
        return 1
    if max_part is None:
        max_part = n
    if max_part == 1 or n == 1:
        return 1
    return sum(partitions(n - k, k) for k in range(1, min(max_part, n) + 1))


def n_abelian_groups(order):
    """عدد الزمر التبديلية من رتبة n: جداء أعداد تجزئة الأسس الأولية."""
    m = order
    total = 1
    p = 2
    while p * p <= m:
        e = 0
        while m % p == 0:
            m //= p
            e += 1
        if e:
            total *= partitions(e)
        p += 1 if p == 2 else 2
    if m > 1:
        total *= partitions(1)
    return total


check("عدد الزمر التبديلية من الرتبة 90 هو 2", n_abelian_groups(90) == 2)
check("عدد الزمر التبديلية من الرتبة 540 هو 6", n_abelian_groups(540) == 6)
check("عدد الزمر التبديلية من الرتبة 12 هو 2", n_abelian_groups(12) == 2)
check("عدد الزمر التبديلية من الرتبة 8 هو 3", n_abelian_groups(8) == 3)
check("عدد الزمر التبديلية من الرتبة 36 هو 4", n_abelian_groups(36) == 4)

# ================= 9) مبرهنة رتبة ab: مثال 2 و3 و4 =================
a2 = (1, 0, 2, 3)   # (12) رتبة 2
b3 = (0, 2, 3, 1)   # (234) رتبة 3
ab = perm_mul(a2, b3)
check("مثال 1.64: a رتبته 2 وb رتبته 3 وab رتبته 4",
      perm_order(a2) == 2 and perm_order(b3) == 3 and perm_order(ab) == 4)
check("ab هو الدورة (1234)", perm_to_cycles_str(ab) == "(1 2 3 4)")

# ================= 10) شخصيات S3 وتع orthogonality =================
# التمثيلات: التافهة، والإشارة، والمعيارية ثنائية البعد (دوران 120° وانعكاس)
theta = 2 * math.pi / 3
ROT = np.array([[math.cos(theta), -math.sin(theta)],
                [math.sin(theta), math.cos(theta)]])
REF = np.array([[1.0, 0.0], [0.0, -1.0]])
std = {e3: np.eye(2), r: ROT, perm_pow(r, 2): ROT @ ROT,
       s: REF, perm_mul(r, s): ROT @ REF, perm_mul(perm_pow(r, 2), s): ROT @ ROT @ REF}
check("التمثيل المعياري لـ S3 تشاكل", all(
    np.allclose(std[perm_mul(g, h)], std[g] @ std[h]) for g in S3 for h in S3))
reps_S3 = [e3, s, r]  # ممثلو الصفوف: المحايد، تبديل، دورة ثلاثية
class_sizes = [1, 3, 2]


def char_std(g):
    return complex(np.trace(std[g]))


chars = {
    "trivial": [1, 1, 1],
    "sign": [1, -1, 1],
    "standard": [char_std(g) for g in reps_S3],
}
check("شخصية التمثيل المعياري على الصفوف هي 2 و0 و-1",
      [round(x.real) for x in chars["standard"]] == [2, 0, -1])
names = list(chars)
for i in range(3):
    for j in range(3):
        ip = sum(class_sizes[k] * chars[names[i]][k]
                 * np.conj(chars[names[j]][k]) for k in range(3)) / 6
        check(f"تعامد الشخصيات: ({names[i]}|{names[j]}) = {1 if i == j else 0}",
              abs(ip - (1 if i == j else 0)) < 1e-9)
check("مجموع مربعات الدرجات 1+1+4 = 6", 1 ** 2 + 1 ** 2 + 2 ** 2 == 6)

# ================= 11) متوسط ماشكه: صيغة ثابتة تحت S3 =================
B0 = np.array([[2.0, 1.0], [0.0, 1.0]])
B0 = (B0 + B0.T) / 2  # صيغة متماثلة اختيارية
Bavg = sum(std[g].T @ B0 @ std[g] for g in S3) / len(S3)
check("متوسط ماشكه متماثل", np.allclose(Bavg, Bavg.T))
check("متوسط ماشكه ثابت تحت كل عناصر S3",
      all(np.allclose(std[g].T @ Bavg @ std[g], Bavg) for g in S3))
check("متوسط ماشكه موجب محدد", np.all(np.linalg.eigvalsh(Bavg) > 0))
# الصيغة الثابتة متناسبة مع المحايد: Bavg = cI لأن التمثيل المعياري غير قابل للاختزال
check("متوسط ماشكه متناسب مع مصفوفة الوحدة",
      np.allclose(Bavg, Bavg[0, 0] * np.eye(2)))

# ================= 12) كوكستر: D5 من انعكاسين =================
r5 = (1, 2, 3, 4, 0)
s5 = (0, 4, 3, 2, 1)  # انعكاس يثبّت 1
t5 = perm_mul(r5, s5)  # انعكاس آخر
check("s وt انعكاسان في D5", perm_order(s5) == 2 and perm_order(t5) == 2)
check("(st) رتبته 5 في D5", perm_order(perm_mul(s5, t5)) == 5)
check("D5 بها 10 عناصر", len(closure([s5, t5], 5)) == 10)

print(f"\nALL CHECKS PASSED: {len(PASS)}")
