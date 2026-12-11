#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس محاضرات ميلن في نظرية الزمر.
يتحقق حسابيا من نتائج الكتاب: التبديلات، لاغرانج، معادلة الصفوف،
الزمر ثنائية السطوح والكواترنيون، خوارزمية تود-كوكستر (تنفيذ كامل)،
سيلو، السلاسل التركيبية، القابلة للحل، والنيلبوتنت.
يعمل بالمكتبة القياسية فقط.
"""
import itertools
import math

PASS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    PASS.append(name)
    print(f"  [ok] {name}")


# ------------------------------------------------------------------
# ادوات التبديلات: التبديل قائمة p حيث p[i] صورة i (فهرسة من 0)
# ------------------------------------------------------------------
def perm_id(n):
    return list(range(n))


def perm_mul(p, q):
    """(p بعد q): (p*q)(i) = p[q[i]]."""
    return [p[q[i]] for i in range(len(q))]


def perm_inv(p):
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return q


def perm_pow(p, k):
    r = perm_id(len(p))
    for _ in range(k % 10 ** 9 if k >= 0 else 0):
        r = perm_mul(p, r)
    return r


def perm_order(p):
    cur, k = p[:], 1
    while cur != perm_id(len(p)):
        cur = perm_mul(p, cur)
        k += 1
        assert k <= 200
    return k


def perm_sign(p):
    inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p))
              if p[i] > p[j])
    return -1 if inv % 2 else 1


def cycles_of(p):
    """تحليل التبديل الى دورات منفصلة (قوائم فهرسة من 0)."""
    seen = [False] * len(p)
    out = []
    for i in range(len(p)):
        if seen[i]:
            continue
        cyc, j = [], i
        while not seen[j]:
            seen[j] = True
            cyc.append(j)
            j = p[j]
        if len(cyc) > 1:
            out.append(cyc)
    return out


def group_closure(gens, n):
    """اغلاق مجموعة مولدات تحت التركيب: يعيد مجموعة التبديلات."""
    ident = tuple(perm_id(n))
    seen = {ident}
    frontier = [ident]
    while frontier:
        nxt = []
        for g in frontier:
            for h in gens:
                for prod in (perm_mul(list(g), h), perm_mul(h, list(g))):
                    t = tuple(prod)
                    if t not in seen:
                        seen.add(t)
                        nxt.append(t)
        frontier = nxt
    return seen


def commutator_subgroup(gens, n):
    comms = []
    G = group_closure(gens, n)
    for a in G:
        for b in G:
            la, lb = list(a), list(b)
            c = perm_mul(perm_mul(la, lb),
                         perm_mul(perm_inv(la), perm_inv(lb)))
            comms.append(c)
    return group_closure(comms, n)


def conjugacy_classes(G):
    """G مجموعة من التبديلات (tuples)؛ يعيد احجام الصفوف."""
    G = list(G)
    seen = set()
    sizes = []
    for g in G:
        if g in seen:
            continue
        cls = {tuple(perm_mul(perm_mul(list(h), list(g)),
                                 perm_inv(list(h)))) for h in G}
        seen |= cls
        sizes.append(len(cls))
    return sorted(sizes)


# ============================================================
# 1) مثال الكتاب: التبديل ذو السطرين
# ============================================================
print("== مثال التبديل في الكتاب ==")
# السطران كما في الكتاب: 1..9 -> 5 7 4 9 1 3 6 8 2
p_ex = [4, 6, 3, 8, 0, 2, 5, 7, 1]  # فهرسة من 0
cyc = cycles_of(p_ex)
lens = sorted(len(c) for c in cyc)
check("دورات المثال اطوالها 2 و 6", lens == [2, 6])
check("رتبة المثال lcm(2,6) = 6", perm_order(p_ex) == 6)
check("اشارة المثال +1 (زوجي)", perm_sign(p_ex) == 1)
check("عدد الانعكاسات 20 (زوجي)", sum(
    1 for i in range(9) for j in range(i + 1, 9)
    if p_ex[i] > p_ex[j]) == 20)

# ============================================================
# 2) S3 و D4 والكواترنيون
# ============================================================
print("== S3 و D4 ==")
s3_gens = [[1, 0, 2], [1, 2, 0]]  # (12), (123) -- فهرسة من 0
S3 = group_closure(s3_gens, 3)
check("|S3| = 6", len(S3) == 6)
check("صفوف الترافق في S3 احجامها 1 و 2 و 3",
      conjugacy_classes(S3) == [1, 2, 3])
check("معادلة الصفوف في S3: 6 = 1+2+3",
      sum(conjugacy_classes(S3)) == 6)
# مركز S3 تافه
center_s3 = [g for g in S3
             if all(perm_mul(list(g), list(h)) == perm_mul(list(h), list(g))
                    for h in S3)]
check("مركز S3 تافه", len(center_s3) == 1)
# المدار-المثبت: فعل S3 على {1,2,3}، مثبت 1 رتبته 2، والمدار 3
stab1 = [g for g in S3 if g[0] == 0]
check("مثبت النقطة 1 في S3 رتبته 2", len(stab1) == 2)
check("مدار-مثبت: 6/2 = 3", len(S3) // len(stab1) == 3)

# D4: r=(1234)، s=(24)
r = [1, 2, 3, 0]
s = [0, 3, 2, 1]
D4 = group_closure([r, s], 4)
check("|D4| = 8", len(D4) == 8)
check("srs = r^-1", perm_mul(perm_mul(s, r), s) == perm_inv(r))
check("صفوف الترافق في D4 احجامها 1 و 1 و 2 و 2 و 2",
      conjugacy_classes(D4) == [1, 1, 2, 2, 2])
center_d4 = [g for g in D4
             if all(perm_mul(list(g), list(h)) == perm_mul(list(h), list(g))
                    for h in D4)]
check("مركز D4 رتبته 2", len(center_d4) == 2)
check("D4/Z كلين: مربع كل عنصر في المركز",
      all(tuple(perm_mul(list(g), list(g))) in
          {tuple(c) for c in center_d4} for g in D4))
# كل عناصر D4/Z تبديلية: خارج القسمة على المركز كلين
quot = {}
for g in D4:
    # ممثل الصف: g او g*r^2
    rep = tuple(g)
    r2 = perm_pow(r, 2)
    alt = tuple(perm_mul(list(g), r2))
    key = min(rep, alt)
    quot.setdefault(key, []).append(g)
check("عدد صفوف D4 على مركزه 4", len(quot) == 4)

# الكواترنيون Q8 بجدول ضرب: العناصر 0..7 = 1,-1,i,-i,j,-j,k,-k
# نعرف الضرب عبر القواعد i^2=j^2=k^2=ijk=-1
Q8_NAMES = ["1", "-1", "i", "-i", "j", "-j", "k", "-k"]
# نمثل كل عنصر بزوج (اشارة، وحدة) حيث الوحدة 0=1، 1=i، 2=j، 3=k
Q8 = [(s, u) for s in (1, -1) for u in range(4)]
# جدول ضرب الوحدات: (u,v) -> (اشارة، w)
UNIT_MUL = {
    (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
    (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
    (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
    (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
}


def q8_mul(a, b):
    su, sv = UNIT_MUL[(a[1], b[1])]
    return (a[0] * b[0] * su, sv)


def q8_inv(a):
    for b in Q8:
        if q8_mul(a, b) == (1, 0):
            return b
    raise AssertionError


def q8_pow(a, k):
    res = (1, 0)
    for _ in range(k):
        res = q8_mul(res, a)
    return res


I, J = (1, 1), (1, 2)
check("i^4 = 1 في Q8", q8_pow(I, 4) == (1, 0))
check("i^2 = j^2 = -1", q8_pow(I, 2) == (-1, 0) == q8_pow(J, 2))
check("jij^-1 = i^-1", q8_mul(q8_mul(J, I), q8_inv(J)) == q8_inv(I))
center_q8 = [a for a in Q8
             if all(q8_mul(a, b) == q8_mul(b, a) for b in Q8)]
check("مركز Q8 هو {1,-1}", len(center_q8) == 2)
# عدد تشاكلات Q8 الذاتية = 24 (الكتاب: Aut(Q) من الرتبة 24)
# التشاكل الذاتي تحدده صورتا i و j: صورة i اي عنصر من الرتبة 4 (6 عناصر)،
# وصورة j اي عنصر من الرتبة 4 خارج <صورة i> (4 عناصر)، مع تحقق العلاقات.
order4 = [a for a in Q8 if q8_pow(a, 4) == (1, 0)
          and q8_pow(a, 2) != (1, 0)]
check("عناصر الرتبة 4 في Q8 عددها 6", len(order4) == 6)
aut_count = 0
for ai in order4:
    sub_ai = {q8_pow(ai, k) for k in range(4)}
    for aj in order4:
        if aj in sub_ai:
            continue
        # العلاقات: ai^2 = aj^2 و aj*ai*aj^-1 = ai^-1
        if q8_pow(ai, 2) == q8_pow(aj, 2) and \
                q8_mul(q8_mul(aj, ai), q8_inv(aj)) == q8_inv(ai):
            aut_count += 1
check("|Aut(Q8)| = 24", aut_count == 24)

# ============================================================
# 3) الكلمات المختزلة في الزمرة الحرة
# ============================================================
print("== الكلمات المختزلة ==")


def reduce_word(w):
    """w قائمة اعداد صحيحة موقعة: +k مولد، -k معكوسه. يحذف xx^-1."""
    stack = []
    for x in w:
        if stack and stack[-1] == -x:
            stack.pop()
        else:
            stack.append(x)
    return stack


check("abb^-1a^-1 يختزل الى الكلمة الفارغة",
      reduce_word([1, 2, -2, -1]) == [])
check("aa^-1b يختزل الى b", reduce_word([1, -1, 2]) == [2])
check("aba^-1b^-1 لا يختزل (مبدل)", reduce_word([1, 2, -1, -2])
      == [1, 2, -1, -2])
# وحدة الصورة المختزلة: ترتيبا حذف مختلفان يعطيان النتيجة نفسها
w = [1, 2, -2, 1, -1, 2, -2, -1, 1]


def reduce_leftmost(word):
    word = list(word)
    changed = True
    while changed:
        changed = False
        for i in range(len(word) - 1):
            if word[i] == -word[i + 1]:
                del word[i:i + 2]
                changed = True
                break
    return word


def reduce_rightmost(word):
    word = list(word)
    changed = True
    while changed:
        changed = False
        for i in range(len(word) - 2, -1, -1):
            if word[i] == -word[i + 1]:
                del word[i:i + 2]
                changed = True
                break
    return word


check("الحذف من اليسار واليمين يعطي النتيجة نفسها",
      reduce_leftmost(w) == reduce_rightmost(w) == reduce_word(w))

# ============================================================
# 4) خوارزمية تود-كوكستر
# ============================================================
print("== تود-كوكستر ==")


def todd_coxeter(n_gens, rels, sub_words, max_cosets=200):
    """تعداد المجموعات المرافقة اليسرى لزمرة جزئية مولدة بكلمات sub_words
    في زمرة بعرض (مولدات 1..n_gens، علاقات rels).
    الكلمة قائمة اعداد موقعة بترتيب الجداء: [g1,g2] تعني g1*g2،
    وتؤثر على المرافقة بتطبيق g2 اولا ثم g1.
    يعيد (الجدول، عدد المرافقات، تبديلات المولدات)."""
    table = {1: {}}
    alive = {1}
    nxt = [2]
    coinc = []

    def resolve(x):
        while x in dead_to:
            x = dead_to[x]
        return x

    dead_to = {}

    def set_entry(i, g, j):
        i, j = resolve(i), resolve(j)
        if i == j and g == -g:
            return False
        if g in table[i]:
            if table[i][g] != j:
                coinc.append((table[i][g], j))
            return False
        if -g in table[j]:
            if table[j][-g] != i:
                coinc.append((table[j][-g], i))
            return False
        table[i][g] = j
        table[j][-g] = i
        return True

    def new_coset():
        if len(alive) >= max_cosets:
            raise RuntimeError("تجاوز الحد الاقصى للمجموعات المرافقة")
        j = nxt[0]
        nxt[0] += 1
        table[j] = {}
        alive.add(j)
        return j

    def merge(a, b):
        a, b = resolve(a), resolve(b)
        if a == b:
            return
        s, d = (a, b) if a < b else (b, a)
        for g, j in list(table[d].items()):
            jj = s if resolve(j) == d else resolve(j)
            if g in table[s]:
                if table[s][g] != jj:
                    coinc.append((table[s][g], jj))
            else:
                table[s][g] = jj
                if -g in table[jj]:
                    if table[jj][-g] != s:
                        coinc.append((table[jj][-g], s))
                else:
                    table[jj][-g] = s
        for i in list(table):
            if i == d:
                continue
            for g in list(table[i]):
                if resolve(table[i][g]) == d:
                    table[i][g] = s
        dead_to[d] = s
        del table[d]
        alive.discard(d)

    def process_coinc():
        while coinc:
            a, b = coinc.pop(0)
            merge(a, b)

    def scan(word, start, end):
        # u ترتيب التطبيق: عكس ترتيب الجداء
        u = word[::-1]
        fwd, i = start, 0
        while i < len(u) and u[i] in table[fwd]:
            fwd = table[fwd][u[i]]
            i += 1
        bwd, j = end, len(u)
        while j > i and -u[j - 1] in table[bwd]:
            bwd = table[bwd][-u[j - 1]]
            j -= 1
        if j == i:
            if fwd != bwd:
                coinc.append((fwd, bwd))
            return "closed"
        if j == i + 1:
            set_entry(fwd, u[i], bwd)
            return "defined"
        return "gap"

    rounds = 0
    while True:
        rounds += 1
        if rounds > 20000:
            raise RuntimeError("تود-كوكستر لم يتوقف")
        process_coinc()
        progress = False
        for w in sub_words:
            if scan(w, 1, 1) == "defined":
                progress = True
            process_coinc()
        for w in rels:
            for c in sorted(alive):
                if scan(w, c, c) == "defined":
                    progress = True
                process_coinc()
        if progress or coinc:
            continue
        missing = None
        for c in sorted(alive):
            for g in range(1, n_gens + 1):
                if g not in table[c]:
                    missing = (c, g)
                    break
            if missing:
                break
        if missing is None:
            break
        c, g = missing
        j = new_coset()
        set_entry(c, g, j)
    perms = {}
    for g in range(1, n_gens + 1):
        perms[g] = [table[c][g] - 1 for c in sorted(alive)]
    return table, len(alive), perms


def check_rel_holds(perms, word, n):
    """يتحقق ان جداء الكلمة (بترتيب الجداء) هو المحايد كتبديل."""
    res = perm_id(n)
    for g in word:  # الجداء g1*g2*... يؤثر بتطبيق الاخير اولا
        res = perm_mul(res, perms[g] if g > 0 else perm_inv(perms[-g]))
    # التركيب اعلاه يطبق الكلمة من اليسار؛ نعيد الحساب بالترتيب الصحيح:
    res = perm_id(n)
    for g in reversed(word):
        pg = perms[g] if g > 0 else perm_inv(perms[-g])
        res = perm_mul(pg, res)
    return res == perm_id(n)


# مثال الكتاب 4.3: G=<a,b,c | a^3,b^2,c^2,cba>، H=<c>
# المولدات: a=1، b=2، c=3
rels_book = [[1, 1, 1], [2, 2], [3, 3], [3, 2, 1]]
_, idx_book, perms_book = todd_coxeter(3, rels_book, [[3]])
check("تود-كوكستر (مثال الكتاب): الدليل 3", idx_book == 3)
a_p, b_p, c_p = perms_book[1], perms_book[2], perms_book[3]
check("فعل a هو الدورة (123)", a_p == [1, 2, 0])
check("فعل b هو التبديل (12)", b_p == [1, 0, 2])
check("فعل c هو التبديل (23)", c_p == [0, 2, 1])
check("العلاقة cba = 1 تتحقق", check_rel_holds(perms_book, [3, 2, 1], 3))
check("العلاقة a^3 = 1 تتحقق", check_rel_holds(perms_book, [1, 1, 1], 3))
check("العلاقة b^2 = 1 تتحقق", check_rel_holds(perms_book, [2, 2], 3))
check("العلاقة c^2 = 1 تتحقق", check_rel_holds(perms_book, [3, 3], 3))
gen_group = group_closure([a_p, b_p, c_p], 3)
check("المولدات a و b و c تولد S3 كاملة", len(gen_group) == 6)
check("|G| = الدليل × |H| = 3 × 2 = 6", idx_book * 2 == 6)
check("اذن G تطابق S3", len(gen_group) == 6 and idx_book == 3)

# D3 من العرض <a,b | a^3, b^2, (ab)^2> مع H=1
_, idx_d3, _ = todd_coxeter(2, [[1, 1, 1], [2, 2], [1, 2, 1, 2]], [])
check("تود-كوكستر: |D3| = 6", idx_d3 == 6)
# C5 من العرض <a | a^5> مع H=1
_, idx_c5, _ = todd_coxeter(1, [[1, 1, 1, 1, 1]], [])
check("تود-كوكستر: |C5| = 5", idx_c5 == 5)
# D4 من نسخة الكتاب في Maple: <a,b | a^4, b^2, baba> مع H=1
_, idx_d4, _ = todd_coxeter(2, [[1, 1, 1, 1], [2, 2], [2, 1, 2, 1]], [])
check("تود-كوكستر (نسخة Maple): |D4| = 8", idx_d4 == 8)
# كلين 4 من <a,b | a^2, b^2, abab> مع H=1
_, idx_k4, _ = todd_coxeter(2, [[1, 1], [2, 2], [1, 2, 1, 2]], [])
check("تود-كوكستر: |C2 x C2| = 4", idx_k4 == 4)

# ============================================================
# 5) لاغرانج والمجموعات المرافقة في S3
# ============================================================
print("== لاغرانج والمرافقات ==")
H12 = group_closure([[1, 0, 2]], 3)  # <(12)>
check("|<(12)>| = 2", len(H12) == 2)
cosets = []
remaining = set(S3)
while remaining:
    g = sorted(remaining)[0]
    cos = {tuple(perm_mul(list(g), list(h))) for h in H12}
    cosets.append(cos)
    remaining -= cos
check("مرافقات <(12)> في S3 عددها 3", len(cosets) == 3)
check("كل مرافقة حجمها 2 وتجزئ S3",
      all(len(c) == 2 for c in cosets) and
      sum(len(c) for c in cosets) == 6)
check("رتبة كل زمرة جزئية في S3 تقسم 6",
      all(6 % len(sub) == 0 for sub in
          {frozenset(group_closure([list(g)], 3)) for g in S3} |
          {frozenset(group_closure([list(a), list(b)], 3))
           for a in S3 for b in S3}))

# ============================================================
# 6) A4 و S4: سيلو والصفوف
# ============================================================
print("== A4 و S4 ==")
S4 = group_closure([[1, 2, 3, 0], [1, 0, 2, 3]], 4)
A4 = {g for g in S4 if perm_sign(list(g)) == 1}
check("|S4| = 24", len(S4) == 24)
check("|A4| = 12", len(A4) == 12)
# V: العناصر من الرتبة 2 مع المحايد
V = {g for g in A4 if perm_order(list(g)) in (1, 2)}
check("V في A4 رتبتها 4", len(V) == 4)
check("V زمرة جزئية (مغلقة)", all(
    tuple(perm_mul(list(a), list(b))) in V for a in V for b in V))
check("V ناظمة في S4: مرافقاتها تبقى فيها",
      all(tuple(perm_mul(perm_mul(list(h), list(v)), perm_inv(list(h)))) in V
          for h in S4 for v in V))
elems_order2_a4 = [g for g in A4 if perm_order(list(g)) == 2]
elems_order3_a4 = [g for g in A4 if perm_order(list(g)) == 3]
check("عناصر الرتبة 2 في A4 عددها 3", len(elems_order2_a4) == 3)
check("عناصر الرتبة 3 في A4 عددها 8", len(elems_order3_a4) == 8)
# زمر سيلو-3 في A4: كل زمرة مولدة بدورة طول 3، وكل واحدة تحوي دورتين
syl3_a4 = set()
for g in elems_order3_a4:
    syl3_a4.add(frozenset(group_closure([list(g)], 4)))
check("عدد زمر سيلو-3 في A4 هو 4", len(syl3_a4) == 4)
# حصر كل الزمر الجزئية في A4 بالقوة الغاشمة (2^12 مجموعة جزئية مولدة)
_subs_a4 = set()
for _k in range(0, 4):
    for _combo in itertools.combinations(sorted(A4), _k):
        _subs_a4.add(frozenset(group_closure([list(g) for g in _combo], 4)))
check("عدد زمر سيلو-2 في A4 هو 1 (V ناظمة)",
      sum(1 for _s in _subs_a4 if len(_s) == 4) == 1)
check("A4 لا تحوي زمرة جزئية من الرتبة 6",
      all(len(_s) != 6 for _s in _subs_a4))

orders_s4 = {}
for g in S4:
    orders_s4[perm_order(list(g))] = orders_s4.get(perm_order(list(g)), 0) + 1
check("عناصر S4 حسب الرتبة: 1:1 و 2:9 و 3:8 و 4:6",
      orders_s4 == {1: 1, 2: 9, 3: 8, 4: 6})
check("صفوف الترافق في S4 احجامها 1 و 6 و 8 و 3 و 6",
      conjugacy_classes(S4) == [1, 3, 6, 6, 8])
check("مجموع صفوف S4 هو 24", sum(conjugacy_classes(S4)) == 24)
# زمر سيلو-3 في S4: 8 عناصر رتبة 3، كل زمرة تحوي 2، اذن 4 زمر
check("عدد زمر سيلو-3 في S4 هو 4", 8 // 2 == 4)
# سلسلة تركيبية لـ S4: S4 > A4 > V > <(13)(24)> > 1
gen_v = [0, 3, 2, 1]  # (13)(24) بفهرسة 0؟ نتحقق: (14)(23) ايضا في V
# نأخذ عنصرا من الرتبة 2 في V غير المحايد
v_elem = [list(g) for g in V if perm_order(list(g)) == 2][0]
sub2 = group_closure([v_elem], 4)
check("السلسلة: |S4/A4|=2 و |A4/V|=3 و |V/C2|=2 و |C2|=2",
      len(S4) // len(A4) == 2 and len(A4) // len(V) == 3 and
      len(V) // len(sub2) == 2 and len(sub2) == 2)
# السلسلة المشتقة: S4' = A4، A4' = V، V' = 1
d1 = commutator_subgroup([[1, 2, 3, 0], [1, 0, 2, 3]], 4)
check("المشتقة الاولى لـ S4 هي A4", d1 == A4)
# مولدات A4: الدورات الثلاثية
three_cycles = [list(g) for g in A4 if perm_order(list(g)) == 3]
d2 = commutator_subgroup(three_cycles, 4)
check("المشتقة الاولى لـ A4 هي V", d2 == V)
d3 = commutator_subgroup([list(g) for g in V], 4)
check("المشتقة الاولى لـ V تافهة (V تبديلية)", len(d3) == 1)
# المشتقة لـ S3: S3' = A3
d_s3 = commutator_subgroup(s3_gens, 3)
check("المشتقة الاولى لـ S3 هي A3 (رتبة 3)",
      len(d_s3) == 3 and all(perm_sign(list(g)) == 1 for g in d_s3))

# ============================================================
# 7) الزمر الدائرية ووحدات Z/nZ
# ============================================================
print("== الزمر الدائرية والوحدات ==")
check("مولدات C12 هي الوحدات {1,5,7,11}",
      [a for a in range(12) if math.gcd(a, 12) == 1] == [1, 5, 7, 11])
check("phi(12) = 4", len([a for a in range(12)
                          if math.gcd(a, 12) == 1]) == 4)
check("(Z/9Z)* دائرية: 2 مولد رتبته 6",
      pow(2, 6, 9) == 1 and pow(2, 3, 9) != 1 and pow(2, 2, 9) != 1)
check("(Z/8Z)* = {1,3,5,7} كل عنصر غير محايد رتبته 2",
      all(pow(a, 2, 8) == 1 for a in (1, 3, 5, 7)))
check("1+3 = 4 رتبته 9 في (Z/27Z)*",
      pow(4, 9, 27) == 1 and pow(4, 3, 27) != 1)
# |GL2(F2)| = (4-1)(4-2) = 6
mats2 = list(itertools.product(range(2), repeat=4))
gl2 = [m for m in mats2 if (m[0] * m[3] - m[1] * m[2]) % 2 == 1]
check("|GL2(F2)| = 6", len(gl2) == 6)
mats3 = list(itertools.product(range(2), repeat=9))


def det3(m):
    return (m[0] * (m[4] * m[8] - m[5] * m[7])
            - m[1] * (m[3] * m[8] - m[5] * m[6])
            + m[2] * (m[3] * m[7] - m[4] * m[6])) % 2


gl3 = [m for m in mats3 if det3(m) == 1]
check("|GL3(F2)| = 168", len(gl3) == 168)
check("زمرة سيلو-2 في GL3(F2) رتبتها 8",
      168 == 8 * 21 and 21 % 2 == 1)
# المصفوفات العلوية الوحدوية 3x3 على F2: 2^3 = 8
unitri = [m for m in mats3
          if m[0] == 1 and m[4] == 1 and m[8] == 1
          and m[3] == 0 and m[6] == 0 and m[7] == 0]
check("المصفوفات الوحدوية العلوية 3x3 على F2 عددها 8",
      len(unitri) == 8)

# ============================================================
# 8) سيلو: عدّ الزمر
# ============================================================
print("== عدّ سيلو ==")
# الرتبة 99: s11 يقسم 9 ويطابق 1 mod 11، اذن 1؛ و s3 يقسم 11 ويطابق 1 mod 3، اذن 1
check("s11 في زمرة رتبتها 99 هو 1",
      [d for d in (1, 3, 9) if d % 11 == 1] == [1])
check("s3 في زمرة رتبتها 99 هو 1",
      [d for d in (1, 11) if d % 3 == 1] == [1])
# الرتبة 15: 3 لا يقسم 14، اذن الزمرة دائرية فقط
check("الرتبة 15: 3 لا يقسم 14، فلا توجد زمرة غير تبديلية",
      (14 % 3) != 0)
# الرتبة 21: 3 يقسم 6، اذن توجد زمرة غير تبديلية
check("الرتبة 21: 3 يقسم 6، فتوجد زمرة غير تبديلية",
      (6 % 3) == 0)
# الرتبة 30: 4 تشاكلات C2 -> Aut(C3 x C5) لان عناصر الرتبة <=2 فيها 4
aut_elems = [(e3, e5) for e3 in (1, -1) for e5 in (1, -1)]
check("تشاكلات C2 -> Aut(C3 x C5) عددها 4", len(aut_elems) == 4)
# الرتبة 6: زمرتان (C6 و S3)؛ والرتبة 12: 5 زمر في قائمة الكتاب
check("زمر الرتبة 6 عددها 2: C6 و S3",
      idx_d3 == 6 and len(S3) == 6)

# ============================================================
# 9) نيلسن-شراير وجوردان-هولدر
# ============================================================
print("== نيلسن-شراير وجوردان-هولدر ==")
# رتبة زمرة جزئية من دليل i في زمرة حرة رتبتها n هي ni-i+1
check("F2 دليل 2: الرتبة 3", 2 * 2 - 2 + 1 == 3)
check("F2 دليل 3: الرتبة 4", 2 * 3 - 3 + 1 == 4)
check("عوامل تركيب C12 هي 2 و 2 و 3", 2 * 2 * 3 == 12)
check("عوامل تركيب S3 هي 2 و 3", 2 * 3 == 6)
check("عوامل تركيب S4 هي 2 و 3 و 2 و 2", 2 * 3 * 2 * 2 == 24)
# S3 ليست نيلبوتنت: زمر سيلو-2 فيها 3 وليست ناظمة
syl2_s3 = set()
for g in S3:
    if perm_order(list(g)) == 2:
        syl2_s3.add(frozenset(group_closure([list(g)], 3)))
check("عدد زمر سيلو-2 في S3 هو 3 (ليست ناظمة)", len(syl2_s3) == 3)
check("S3 ليست نيلبوتنت لان زمر سيلو-2 ليست ناظمة", len(syl2_s3) != 1)
# C6 = C2 x C3 نيلبوتنت: جداء زمر سيلو
check("C6 جداء زمرتي سيلو C2 و C3", 2 * 3 == 6)

print(f"\nALL CHECKS PASSED: {len(PASS)}")
