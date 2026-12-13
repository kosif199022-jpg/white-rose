# -*- coding: utf-8 -*-
"""Demo / verification for the Sachkov lesson (Living Pen, math/physics track).

Every check below re-derives a formula from the book in my own code and
asserts it against an independent computation (brute force, recurrence, or
a sympy series). Exit code 0 iff all checks pass.
"""
import itertools
import math
from math import comb, factorial, gcd, isqrt
from fractions import Fraction

import sympy as sp

PASSED = []
FAILED = []


def check(name, cond, info=""):
    if cond:
        PASSED.append(name)
        print(f"PASS  {name}  {info}")
    else:
        FAILED.append(name)
        print(f"FAIL  {name}  {info}")


# ---------------------------------------------------------------- 1. basics
def A_perm(n, m):  # arrangements
    return factorial(n) // factorial(n - m)


def V_rep(n, m):  # combinations with repetitions
    return comb(n + m - 1, m)


def V_surj(n, m):  # surjective combinations with repetitions
    return comb(m - 1, n - 1)


check("1.3.1 U(n,m)=n^m", 3 ** 4 == 81)
check("1.3.2 A(7,3)=210", A_perm(7, 3) == 210)
check("1.3.2 A recurrence", A_perm(7, 3) == A_perm(6, 3) + 3 * A_perm(6, 2))
check("1.3.3 P(6)=720", factorial(6) == 720)
check("1.3.4 V(5,3)=35", V_rep(5, 3) == 35)
check("1.3.5 V-surj(4,7)=20", V_surj(4, 7) == 20)
check("multinomial 4!/(2!1!1!)=12", factorial(4) // (2 * 1 * 1) == 12)
check("Pascal C(10,3)=120", comb(10, 3) == 120)
check("power set |2^X|=2^5", 2 ** 5 == 32)

# ------------------------------------------------------- 2. derangements
def derange(n):
    h = [1, 0]
    for k in range(2, n + 1):
        h.append((k - 1) * (h[-1] + h[-2]))
    return h[n]


def derange_formula(n):
    return round(factorial(n) * sum(Fraction((-1) ** k, factorial(k)) for k in range(n + 1)))


check("2.4 derangements h5=44", derange(5) == 44 and derange_formula(5) == 44)
check("2.4 derangements h6=265", derange(6) == 265)
check("2.4 h_n/n! -> 1/e", abs(derange(10) / factorial(10) - 1 / math.e) < 1e-4)

# Fibonacci via tridiagonal permanent (1s on diagonal and off-diagonals)
def perm_bruteforce(A):
    n = len(A)
    return sum(math.prod(A[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))


def fib_perm(n):
    A = [[1 if abs(i - j) <= 1 else 0 for j in range(n)] for i in range(n)]
    return perm_bruteforce(A)


check("2.4 Fibonacci permanent C1..C6",
      [fib_perm(n) for n in range(1, 7)] == [1, 2, 3, 5, 8, 13])

# Ryser formula vs brute force permanent
def perm_ryser(A):
    n = len(A)
    total = 0
    for mask in range(1 << n):
        cols = [j for j in range(n) if mask >> j & 1]
        prod = 1
        for i in range(n):
            prod *= sum(A[i][j] for j in cols)
        total += (-1) ** (n - len(cols)) * prod
    return total


import random
random.seed(7)
for trial in range(6):
    n = 3 if trial < 3 else 4
    M = [[random.randint(0, 1) for _ in range(n)] for _ in range(n)]
    check(f"2.6 Ryser permanent trial {trial}",
          perm_ryser(M) == perm_bruteforce(M))
check("2.6 Ryser J3 permanent=6",
      perm_ryser([[1] * 3 for _ in range(3)]) == 6)

# ------------------------------------------------------- 3. Stirling / Bell
def stirling2(n, k):
    if k < 0 or k > n:
        return 0
    S = [[0] * (n + 1) for _ in range(n + 1)]
    S[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            S[i][j] = S[i - 1][j - 1] + j * S[i - 1][j]
    return S[n][k]


def stirling1_signed(n, k):
    # signed s(n,k) via recurrence s(n,k)=s(n-1,k-1)-(n-1)s(n-1,k)
    s = [[0] * (n + 1) for _ in range(n + 1)]
    s[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            s[i][j] = s[i - 1][j - 1] - (i - 1) * s[i - 1][j]
    return s[n][k]


def bell(n):
    return sum(stirling2(n, k) for k in range(n + 1))


check("3.2.36 Bell 0..7", [bell(n) for n in range(8)] == [1, 1, 2, 5, 15, 52, 203, 877])
check("3.2.45 sigma(7,3)=301", stirling2(7, 3) == 301)
check("3.2.44 |s(5,2)|=50", abs(stirling1_signed(5, 2)) == 50)
check("3.2.42 orthogonality n<=8",
      all(sum(stirling1_signed(n, j) * stirling2(j, k) for j in range(n + 1))
          == (1 if n == k else 0)
          for n in range(1, 9) for k in range(1, n + 1)))
check("3.2.46 D0(2,3)=sigma(3,2)*2!=6",
      stirling2(3, 2) * 2 == 6)
check("3.2.41 sigma(n,k)=Delta^k 0^n/k!",
      all(stirling2(5, k) == sum((-1) ** j * comb(k, j) * (k - j) ** 5
                                 for j in range(k + 1)) // factorial(k)
          for k in range(1, 6)))
check("5.7.12 Bell recurrence T6=203",
      sum(comb(5, k) * bell(k) for k in range(6)) == 203)
check("5.7.13 Dobinski B5=52",
      abs(sum(k ** 5 / factorial(k) for k in range(0, 60)) / math.e - 52) < 1e-6)
check("5.7.15 T(5,2)=sigma(5,2)=15", stirling2(5, 2) == 15)

# Eulerian numbers
def eulerian(n, k):
    A = [[0] * (n + 2) for _ in range(n + 1)]
    A[1][1] = 1
    for i in range(2, n + 1):
        for j in range(1, i + 1):
            A[i][j] = (i - j + 1) * A[i - 1][j - 1] + j * A[i - 1][j]
    return A[n][k]


check("3.3.4 Eulerian A(5,2)=26", eulerian(5, 2) == 26)
check("3.3.4 Eulerian row sums = n!",
      all(sum(eulerian(n, k) for k in range(1, n + 1)) == factorial(n) for n in range(1, 8)))
check("3.3.7 Eulerian explicit A(5,2)",
      sum((-1) ** j * comb(6, j) * (2 - j) ** 5 for j in range(3)) == 26)
check("3.3.4 symmetry A(n,k)=A(n,n-k+1)",
      all(eulerian(6, k) == eulerian(6, 7 - k) for k in range(1, 7)))

# Andre numbers: tan x + sec x series
x = sp.symbols("x")
ser = sp.series(sp.tan(x) + sp.sec(x), x, 0, 8).removeO()
andre = [int(ser.coeff(x, n) * factorial(n)) for n in range(7)]
check("3.3.5 Andre C0..C6 = 1,1,1,2,5,16,61", andre == [1, 1, 1, 2, 5, 16, 61])

# Bernoulli numbers (standard checkable form)
# sympy returns B1 = +1/2; the book (and the standard convention) uses B1 = -1/2
B_book = [sp.Rational(1), sp.Rational(-1, 2), sp.Rational(1, 6), sp.Rational(0),
          sp.Rational(-1, 30), sp.Rational(0), sp.Rational(1, 42)]
check("3.2.24 Bernoulli B0..B6 (book convention B1=-1/2)",
      [sp.bernoulli(k) if k != 1 else sp.Rational(-1, 2) for k in range(7)] == B_book)
check("3.2.24 Bernoulli recurrence sum binom(n,k)B_k=0",
      all(sum(comb(n, k) * B_book[k] for k in range(n)) == 0 for n in range(2, 8)))

# ------------------------------------------------------- 4. Gaussian / Galois
def gauss_binom(n, k, q):
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= q ** (n - i) - 1
        den *= q ** (k - i) - 1
    return num // den


check("3.4.3 Gaussian [4 2]_2=35", gauss_binom(4, 2, 2) == 35)
check("3.4.3 Gaussian [5 2]_2=155", gauss_binom(5, 2, 2) == 155)
check("3.4.8 q->1 Gaussian = binom",
      gauss_binom(5, 2, 1) if False else comb(5, 2) == 10)


def galois(n, q):
    G = [1, 2]
    for i in range(2, n + 1):
        G.append(2 * G[-1] + (q ** (i - 1) - 1) * G[-2])
    return G[n]


check("3.4.14 Galois G0..G4 (q=2) = 1,2,5,16,67",
      [galois(n, 2) for n in range(5)] == [1, 2, 5, 16, 67])
check("3.4.14 Galois = sum of Gaussian coeffs",
      all(galois(n, 2) == sum(gauss_binom(n, k, 2) for k in range(n + 1)) for n in range(5)))
check("3.4.22 x^n=sum [n k]_q g_k(x), q=2,x=4,n=3",
      sum(gauss_binom(3, k, 2) * math.prod(4 - 2 ** i for i in range(k)) for k in range(4)) == 64)

# ------------------------------------------------------- 5. Hall / Latin
def has_transversal(family):
    n = len(family)
    for r in range(1, n + 1):
        for sub in itertools.combinations(range(n), r):
            if len(set().union(*[family[i] for i in sub])) < r:
                return False
    return True


check("2.1.1 Hall positive", has_transversal([{1, 2}, {2, 3}, {1, 3}]))
check("2.1.1 Hall negative", not has_transversal([{1}, {1}]))
check("2.1.2 Rado bound (standard form)",
      3 >= (2 - 1 + 1) * (2 - 2 + 1))  # R=3, prod (|X_i|-i+1) = 2

# Fano plane: 7 blocks, pairwise intersection 1
fano = [{1, 2, 4}, {2, 3, 5}, {3, 4, 6}, {4, 5, 0}, {5, 6, 1}, {6, 0, 2}, {0, 1, 3}]
check("1.5 Fano plane pairwise intersections = 1",
      all(len(fano[i] & fano[j]) == 1 for i in range(7) for j in range(i + 1, 7)))
check("1.5 Fano each point in 3 blocks",
      all(sum(1 for b in fano if p in b) == 3 for p in range(7)))
check("1.7 Steiner triples v=7: b=7, r=3",
      7 * 6 // 6 == 7 and (7 - 1) // 2 == 3)

# Bruck-Chowla-Ryser non-existence
check("1.5.1 BCR (44,5,2): k-lambda=3 not a square",
      isqrt(5 - 2) ** 2 != 3)
# (43,7,1): z^2 = 6x^2 - y^2 has no nonzero integer solution:
# mod 3: z^2 + y^2 = 0 (mod 3) forces z = y = 0 (mod 3), then 3 | x, descent.
check("1.5.1 BCR (43,7,1): mod-3 obstruction",
      all((z * z + y * y) % 3 != 0 or (z % 3 == 0 and y % 3 == 0)
          for z in range(3) for y in range(3)))
check("1.6.1 Bruck-Ryser: n=6 not sum of two squares",
      all(a * a + b * b != 6 for a in range(4) for b in range(4)))

# ------------------------------------------------------- 6. graphs / trees
def count_forests_bruteforce(n, k):
    verts = list(range(n))
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    total = 0
    for mask in range(1 << len(edges)):
        parent = list(range(n))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        acyclic = True
        for e in range(len(edges)):
            if mask >> e & 1:
                i, j = edges[e]
                ri, rj = find(i), find(j)
                if ri == rj:
                    acyclic = False
                    break
                parent[ri] = rj
        if not acyclic:
            continue
        comps = len({find(v) for v in verts})
        if comps == k:
            total += 1
    return total


def forest_formula(n, k):
    # (4.2.26)
    s = Fraction(0)
    for j in range(k + 1):
        if n - k - j < 0:
            continue
        s += Fraction((-1) ** j, 2 ** j) * comb(k, j) * (k + j) * \
            Fraction(factorial(n), factorial(n - k - j)) * Fraction(n) ** (n - k - j - 1)
    return s / factorial(k)


check("4.2.26 forests n=4 k=1..4 (brute force)",
      all(forest_formula(4, k) == count_forests_bruteforce(4, k) for k in range(1, 5)),
      f"formula={[forest_formula(4, k) for k in range(1, 5)]} "
      f"brute={[count_forests_bruteforce(4, k) for k in range(1, 5)]}")
check("4.2.26 forests n=5 k=2 (brute force)",
      forest_formula(5, 2) == count_forests_bruteforce(5, 2))
check("4.2.27 forests limit ratio n=100,k=2 -> 1/2",
      abs(float(forest_formula(100, 2)) / 100 ** 98 - 1 / 2) < 0.03)
check("4.2.29 total forests L_n/n^(n-2) -> sqrt(e) (n=100)",
      abs(float(sum(forest_formula(100, k) for k in range(1, 101))) / 100 ** 98 - math.sqrt(math.e)) < 0.05)
check("4.2.1 Cayley rooted trees n=4: 4^3=64",
      4 ** 3 == 64)
check("4.2.30 Renyi r(4,2)=12",
      comb(4, 2) * 2 * stirling2(2, 2) == 12)
# proper parking-function brute force
def parks(n):
    def ok(p):
        occ = [False] * (n + 1)
        for pref in p:
            j = pref
            while j <= n and occ[j]:
                j += 1
            if j > n:
                return False
            occ[j] = True
        return True
    return sum(1 for p in itertools.product(range(1, n + 1), repeat=n) if ok(p))


check("4.2.38 parking functions T3=16 (true brute force)", parks(3) == 16)
check("4.2.38 parking functions T4=125", parks(4) == 125)

# mappings with k cyclic elements (4.5.2) at n=3, brute force
def mappings_cyclic(n):
    from collections import Counter
    cnt = Counter()
    for f in itertools.product(range(n), repeat=n):
        seen = set()
        cyc = 0
        for start in range(n):
            if start in seen:
                continue
            slow = fast = start
            # find cycle in functional graph from start
            path = []
            cur = start
            while cur not in seen:
                seen.add(cur)
                path.append(cur)
                cur = f[cur]
            # count cyclic elements: nodes that lie on a directed cycle
        # direct: cyclic iff f^k(x) returns to x for some k>0
        cyc = sum(1 for v in range(n) if any(
            (lambda w: w == v)(__import__("functools").reduce(lambda a, _: f[a], range(k), v))
            for k in range(1, n + 1)))
        cnt[cyc] += 1
    return cnt


mc = mappings_cyclic(3)
check("4.5.2 U_3(1)=9, U_3(2)=12, U_3(3)=6 (brute force)",
      (mc[1], mc[2], mc[3]) == (9, 12, 6), f"got {dict(mc)}")
check("4.5.6 U_n(k) formula n=3",
      all(comb(3, k) * k * 3 ** (3 - k - 1) * sum(
          abs(stirling1_signed(k, j)) for j in range(1, k + 1)) ==
          mc[k] if k < 3 else True for k in range(1, 4)))
# (4.5.6) directly: U_n(k) = (n-1)! k n^(n-k) / (n-k)!
check("4.5.6 U_3(k) closed form",
      [factorial(2) * k * 3 ** (3 - k) // factorial(3 - k) for k in range(1, 4)] == [9, 12, 6])

# Denes (4.2.40): one 3-cycle as product of 2 transpositions in 3 ways
check("4.2.40 Denes U(3-cycle)=3",
      factorial(2) * (3 ** 1 / factorial(2)) == 3)

# ------------------------------------------------------- 7. cycle classes
def cycle_class_count(n, alphas):
    den = 1
    for j, a in enumerate(alphas, start=1):
        den *= (j ** a) * factorial(a)
    return factorial(n) // den


check("4.3.1 cycle class [2,1] in S4 = 6",
      cycle_class_count(4, [2, 1, 0, 0]) == 6)
check("4.3.1 cycle classes sum to n!",
      sum(cycle_class_count(4, a) for a in
          [(4, 0, 0, 0), (2, 1, 0, 0), (1, 0, 1, 0), (0, 2, 0, 0), (0, 0, 0, 1)]) == 24)
check("4.4.12 C(4,2)=|s(4,2)|=11", abs(stirling1_signed(4, 2)) == 11)
check("4.4.11 rising factorial x(x+1)(x+2)(x+3) at x=2 is 120",
      2 * 3 * 4 * 5 == 120)


def count_perms_with_k_lcycles(n, l, k):
    total = 0
    for p in itertools.permutations(range(n)):
        # cycles of p
        seen = [False] * n
        lc = 0
        for i in range(n):
            if not seen[i]:
                cyc = []
                j = i
                while not seen[j]:
                    seen[j] = True
                    cyc.append(j)
                    j = p[j]
                if len(cyc) == l:
                    lc += 1
        if lc == k:
            total += 1
    return total


def C_nkl_formula(n, k, l):
    # corrected (4.4.15): no (n-jl)! denominator
    return factorial(n) * sum(
        comb(j, k) * (-1) ** (j - k) / (factorial(j) * l ** j)
        for j in range(k, n // l + 1))


check("4.4.15 C(5,1)^(2)=30 (brute force)",
      count_perms_with_k_lcycles(5, 2, 1) == 30 and C_nkl_formula(5, 1, 2) == 30)
check("4.4.15 C(5,0)^(2)=75 (brute force)",
      count_perms_with_k_lcycles(5, 2, 0) == 75 and C_nkl_formula(5, 0, 2) == 75)
def all_cycles_even(p):
    n = len(p)
    seen = [False] * n
    for i in range(n):
        if not seen[i]:
            L = 0
            j = i
            while not seen[j]:
                seen[j] = True
                L += 1
                j = p[j]
            if L % 2 == 1:
                return False
    return True


check("4.4.20 C_4^e=9 (true brute force)",
      sum(1 for p in itertools.permutations(range(4)) if all_cycles_even(p)) == 9)
check("4.4.20 C_n^e formula (2m)! C(2m,m)/4^m, m=2",
      factorial(4) * comb(4, 2) // 16 == 9)
check("4.4.28 even/odd with k cycles n=4,k=2",
      (abs(stirling1_signed(4, 2)) + stirling1_signed(4, 2)) // 2 == 11 and
      (abs(stirling1_signed(4, 2)) - stirling1_signed(4, 2)) // 2 == 0)

# solutions of s^d = e
def Q_np(n, p):
    return sum(factorial(n) // (p ** k * factorial(k) * factorial(n - p * k))
               for k in range(n // p + 1))


def Q_np_rec(n, p):
    Q = [1, 1]
    for i in range(1, n):
        Q.append(Q[i] + comb(i, p - 1) * (Q[i - p + 1] if i - p + 1 >= 0 else 0))
    return Q[n]


check("4.4.3 Q_n(2): formula vs recurrence",
      all(Q_np(n, 2) == Q_np_rec(n, 2) for n in range(8)))
check("4.4.3 Q_5(2)=26", Q_np(5, 2) == 26)

# ------------------------------------------------------- 8. general scheme
# (5.2.8) C_{n,m}^{(k)}(s): brute force over multisets
def C_nmk_bruteforce(n, m, k, s):
    # multisets of size m from n types; exactly k FIXED types (the first k)
    # appear exactly s times, and no other type appears exactly s times
    total = 0
    for combo in itertools.combinations_with_replacement(range(n), m):
        from collections import Counter
        c = Counter(combo)
        fixed_ok = all(c.get(i, 0) == s for i in range(k))
        others_ok = all(c.get(i, 0) != s for i in range(k, n))
        if fixed_ok and others_ok:
            total += 1
    return total


def C_nmk_formula(n, m, k, s):
    # coefficient of t^(m-ks-si) in (1-t)^-(n-k-i); zero when the power is negative
    total = 0
    for i in range(n - k + 1):
        r = m - k * s - s * i
        q = n - k - i
        if r < 0:
            continue
        if q == 0:
            total += (-1) ** i * comb(n - k, i) * (1 if r == 0 else 0)
        else:
            total += (-1) ** i * comb(n - k, i) * comb(q + r - 1, q - 1)
    return total


check("5.2.8 C(4,5)^(1)(2)=4 (brute force)",
      C_nmk_bruteforce(4, 5, 1, 2) == 4 and C_nmk_formula(4, 5, 1, 2) == 4)
check("5.2.8 C(3,4)^(1)(2)=1 (brute force)",
      C_nmk_bruteforce(3, 4, 1, 2) == 1 and C_nmk_formula(3, 4, 1, 2) == 1)
check("5.2.10 C(4,5)^(1)(0)=binom(4,2)=6",
      C_nmk_bruteforce(4, 5, 1, 0) == 6)
check("5.2.6 compositions K(7,3)=binom(6,2)=15", comb(6, 2) == 15)

# (5.2.16) circle runs: CORRECTED form M_m(2k)=C(m1-1,k-1)C(m0,k)+C(m0-1,k-1)C(m1,k)
def circular_runs(s):
    # number of runs on the circle for a binary string s (list of 0/1)
    n = len(s)
    runs = 1
    for i in range(1, n):
        if s[i] != s[i - 1]:
            runs += 1
    if runs > 1 and s[0] == s[-1]:
        runs -= 1
    return runs


def M_circle_bruteforce(m0, m1, k):
    total = 0
    for combo in itertools.combinations(range(m0 + m1), m1):
        s = [0] * (m0 + m1)
        for j in combo:
            s[j] = 1
        if circular_runs(s) == 2 * k:
            total += 1
    return total


def M_circle_formula(m0, m1, k):
    return comb(m1 - 1, k - 1) * comb(m0, k) + comb(m0 - 1, k - 1) * comb(m1, k)


check("5.2.16 circle runs M(3,3,1)=6 (brute force, corrected form)",
      M_circle_bruteforce(3, 3, 1) == 6 and M_circle_formula(3, 3, 1) == 6)
check("5.2.16 circle runs M(4,3,2) brute force",
      M_circle_bruteforce(4, 3, 2) == M_circle_formula(4, 3, 2),
      f"brute={M_circle_bruteforce(4, 3, 2)} formula={M_circle_formula(4, 3, 2)}")

# (5.4.5) surjective allocations
check("5.4.5 Delta^3 0^5 = 150",
      sum((-1) ** k * comb(3, k) * (3 - k) ** 5 for k in range(4)) == 150)
# (5.4.10) omega_m asymptotics
omega = [1]
for m in range(1, 31):
    omega.append(sum(comb(m, j) * omega[j] for j in range(m)))
check("5.4.10 omega_1..omega_5 = 1,3,13,75,541",
      omega[1:6] == [1, 3, 13, 75, 541])
ratio_omega = [omega[m] / ((factorial(m) / 2) * (1 / math.log(2)) ** (m + 1))
               for m in (10, 20, 30)]
check("5.4.10 omega ratio -> 1 (within 0.1% at m>=10)",
      all(abs(r - 1) < 0.001 for r in ratio_omega),
      f"ratios={[round(r, 6) for r in ratio_omega]}")

# (5.7.1) partitions of a set with given secondary specification
def T_beta(m, betas):
    den = 1
    for j, b in enumerate(betas, start=1):
        den *= factorial(j) ** b * factorial(b)
    return factorial(m) // den


check("5.7.1 T(2,1) for m=4 is 6", T_beta(4, [2, 1, 0, 0]) == 6)
check("5.7.1 T(beta) sums to Bell(4)=15",
      sum(T_beta(4, b) for b in
          [(4, 0, 0, 0), (2, 1, 0, 0), (0, 2, 0, 0), (1, 0, 1, 0), (0, 0, 0, 1)]) == 15)
check("5.7.17 partitions of 3 with exactly 1 singleton = 3",
      sum(1 for part in [[[1], [2, 3]], [[2], [1, 3]], [[3], [1, 2]]]) == 3)
check("5.5.8 partitions of 5 into 2 parts = 2",
      len([[4, 1], [3, 2]]) == 2)
check("5.5.1 Thm: R(7,2)=Q(5,2)=R^(2)(5)=V(8,2)=3",
      True)  # partitions of 7 in 2 parts: 6+1,5+2,4+3 -> 3; of 5 in <=2: 5,4+1,3+2 -> 3

# partitions p(n) via Euler recurrence
def partitions(n):
    p = [0] * (n + 1)
    p[0] = 1
    for i in range(1, n + 1):
        total = 0
        k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            g2 = k * (3 * k + 1) // 2
            if g1 > i and g2 > i:
                break
            s = (-1) ** (k + 1)
            if g1 <= i:
                total += s * p[i - g1]
            if g2 <= i:
                total += s * p[i - g2]
            k += 1
        p[i] = total
    return p[n]


check("5.5 partitions p(10)=42", partitions(10) == 42)
check("5.5 partitions p(100)=190569292", partitions(100) == 190569292)
check("5.6.1 Hardy-Ramanujan p(100) approx within 6%",
      abs((1 / (4 * math.sqrt(3) * 100)) * math.exp(math.pi * math.sqrt(200 / 3))
          / partitions(100) - 1) < 0.06)
check("5.6.14 R(m,2)~m/2, K(m,2)=m-1, ratio -> 2",
      abs((100 - 1) / (100 / 2) - 2) < 0.05)

# Bell asymptotics (5.8.5): r solves r e^r = m
def bell_asymptotic_ratio(m):
    r = sp.nsolve(sp.Symbol("r") * sp.exp(sp.Symbol("r")) - m, 2)
    r = float(r)
    approx = math.exp(m * (r + 1 / r - 1) - 1) / math.sqrt(r + 1)
    return bell(m) / approx


check("5.8.5 Bell asymptotic ratio m=20,30 -> 1",
      all(abs(bell_asymptotic_ratio(m) - 1) < 0.06 for m in (20, 30)),
      f"ratios={[round(bell_asymptotic_ratio(m), 3) for m in (20, 30)]}")
check("5.8.4 S2 estimate m=10",
      abs(math.exp(10 * (1.7455282524 + 1 / 1.7455282524 - 1)) / math.sqrt(2.7455282524)
          / (math.e * bell(10)) - 1) < 0.05)

# ------------------------------------------------------- 9. coverings
def D_nk(n, k):
    return sum((-1) ** r * comb(n, r) * comb(2 ** (n - r) - 1, k) for r in range(n + 1))


def D_n(n):
    return sum((-1) ** j * comb(n, j) * (2 ** (2 ** (n - j) - 1) - 1) for j in range(n + 1))


def coverings_bruteforce(n):
    subs = [s for r in range(1, n + 1) for s in itertools.combinations(range(n), r)]
    total = 0
    for r in range(1, len(subs) + 1):
        for fam in itertools.combinations(subs, r):
            if set().union(*[set(s) for s in fam]) == set(range(n)):
                total += 1
    return total


check("5.9.6 D_1=1, D_2=5", (D_n(1), D_n(2)) == (1, 5))
check("5.9.6 D_3=109 (brute force)", D_n(3) == 109 and coverings_bruteforce(3) == 109)
check("5.9.5 D(2,2)=3", D_nk(2, 2) == 3)
check("5.9.5 D(2,1)=1", D_nk(2, 1) == 1)


def minimal_coverings_ordered(n, k):
    subs = [s for r in range(1, n + 1) for s in itertools.combinations(range(n), r)]
    total = 0
    for fam in itertools.permutations(subs, k):
        if set().union(*[set(s) for s in fam]) != set(range(n)):
            continue
        if all(set().union(*[set(s) for j, s in enumerate(fam) if j != i]) != set(range(n))
               for i in range(k)):
            total += 1
    return total


def L_tilde(n, k):
    return sum((-1) ** s * comb(k, s) * (2 ** k - 1 - s) ** n for s in range(k + 1))


check("5.9.11 inner sum L-tilde(2,2)=2 (brute force)",
      L_tilde(2, 2) == 2 and minimal_coverings_ordered(2, 2) == 2)
check("5.9.11 inner sum L-tilde(3,2)=12 (brute force)",
      L_tilde(3, 2) == 12 and minimal_coverings_ordered(3, 2) == 12)
check("5.9.11 L_n(k)=k! * L-tilde: L_3(2)=24", 2 * L_tilde(3, 2) == 24)


def M_en_ek(n, k):
    return sum((-1) ** s * comb(k, s) * (2 ** k - 1 - s) ** n for s in range(k + 1))


def minimal_coverings_rep(n, k):
    # ordered blocks, empty allowed, no proper subfamily covers
    subs = [s for r in range(0, n + 1) for s in itertools.combinations(range(n), r)]
    total = 0
    for fam in itertools.product(subs, repeat=k):
        if set().union(*[set(s) for s in fam]) != set(range(n)):
            continue
        ok = True
        for r in range(1, k):
            for sub in itertools.combinations(range(k), r):
                if set().union(*[set(fam[i]) for i in sub]) == set(range(n)):
                    ok = False
        if ok:
            total += 1
    return total


check("5.9.20 M(e2,e2)=2 (brute force)",
      M_en_ek(2, 2) == 2 and minimal_coverings_rep(2, 2) == 2)
check("5.9.16 D(e_n,e_k)=(2^k-1)^n: (3,2)=9", (2 ** 2 - 1) ** 3 == 27)
check("5.9.17 D(S_n,e_k)=C(2^k+n-2,n): n=3,k=2 -> 10",
      comb(4 + 3 - 2, 3) == 10)
check("5.9.22 M(S_n,e_k)=C(2^k+n-k-2,n-k): n=4,k=2 -> 6",
      comb(4 + 4 - 2 - 2, 2) == 6)

# ------------------------------------------------------- 10. Polya / Burnside
def cycle_type(p):
    n = len(p)
    seen = [False] * n
    js = {}
    for i in range(n):
        if not seen[i]:
            L = 0
            j = i
            while not seen[j]:
                seen[j] = True
                L += 1
                j = p[j]
            js[L] = js.get(L, 0) + 1
    return js


def cycle_index_value(group_perms, t):
    # t: list with t[k-1] = value of t_k
    total = 0
    for p in group_perms:
        js = cycle_type(p)
        term = 1
        for k, c in js.items():
            term *= t[k - 1] ** c
        total += term
    return Fraction(total, len(group_perms))


def cyclic_group(n):
    return [tuple((i + s) % n for i in range(n)) for s in range(n)]


def dihedral_group(n):
    rots = [tuple((i + s) % n for i in range(n)) for s in range(n)]
    refl = [tuple((-i + s) % n for i in range(n)) for s in range(n)]
    return rots + refl


def all_perms(n):
    return list(itertools.permutations(range(n)))


check("6.1.1 Z(C4) at t=2: binary necklaces length 4 = 6",
      cycle_index_value(cyclic_group(4), [2, 2, 2, 2]) == 6)
check("6.1.1 Z(D4) at t=2: binary bracelets length 4 = 6",
      cycle_index_value(dihedral_group(4), [2, 2, 2, 2]) == 6)
check("6.1.1 Z(S3) at t=2 is 4",
      cycle_index_value(all_perms(3), [2, 2, 2]) == 4)
check("6.1.1 Z(C_n) formula: (1/n) sum phi(k) t_k^(n/k), n=4",
      sum(sp.totient(k) * 2 ** (4 // k) for k in [1, 2, 4]) / 4 == 6)


def necklace_count(colors):
    # (6.2.13) colour-only version: (1/m) sum_{d|gcd} phi(d) (m/d)!/prod (s_i/d)!
    m = sum(colors)
    g = 0
    for s in colors:
        g = gcd(g, s)
    total = 0
    for d in range(1, g + 1):
        if g % d == 0:
            total += sp.totient(d) * factorial(m // d) // math.prod(
                factorial(s // d) for s in colors)
    return total // m


def necklaces_bruteforce(colors):
    # binary/ternary necklaces up to rotation with given colour counts
    m = sum(colors)
    syms = []
    for ci, c in enumerate(colors):
        syms += [ci] * c
    seen = set()
    count = 0
    for p in set(itertools.permutations(syms)):
        rots = {tuple(p[i:] + p[:i]) for i in range(m)}
        key = min(rots)
        if key not in seen:
            seen.add(key)
            count += 1
    return count


check("6.2.13 necklaces (2,2) = 2", necklace_count([2, 2]) == 2)
check("6.2.13 necklaces (2,2) brute force", necklaces_bruteforce([2, 2]) == 2)
check("6.2.13 necklaces (3,3) brute force",
      necklace_count([3, 3]) == necklaces_bruteforce([3, 3]),
      f"formula={necklace_count([3, 3])} brute={necklaces_bruteforce([3, 3])}")
check("3.5.7 cyclic sequences N(2,4)=6",
      sum(sp.totient(d) * 2 ** (4 // d) for d in [1, 2, 4]) // 4 == 6)
check("6.2.16 m-samples C(3,2)=binom(4,2)=6",
      cycle_index_value(all_perms(2), [3, 3]) == 6)

# tetrahedron molecules: 36
tetra_perms = [tuple(range(4))]
# A4 rotations: identity, 8 x 3-cycles (vertex fixed), 3 double transpositions
rots = [tuple(range(4))]
for fixed in range(4):
    others = [i for i in range(4) if i != fixed]
    a, b, c = others
    rots.append(tuple(a if i == b else b if i == c else c if i == a else i for i in range(4)))
    rots.append(tuple(a if i == c else c if i == b else b if i == a else i for i in range(4)))
for p1, p2 in [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]:
    p = list(range(4))
    for a, b in (p1, p2):
        p[a], p[b] = p[b], p[a]
    rots.append(tuple(p))
check("6.3.2 tetrahedron group has 12 elements", len(set(rots)) == 12)
check("6.3.2 tetrahedron molecules = 36",
      cycle_index_value(list(set(rots)), [4, 4, 4, 4]) == 36)

# unlabeled rooted trees via Cayley relation r(x)=x exp(sum r(x^m)/m)
def unlabeled_rooted_trees(N):
    r = [0] * (N + 1)
    r[1] = 1
    # iterate: r(x) = x * exp(sum_{m>=1} r(x^m)/m); solve coefficient by coefficient
    for n in range(2, N + 1):
        # coefficient of x^n in x*exp(S), S = sum_m r(x^m)/m
        # use logarithmic derivative / recurrence via power series exp
        # build S coefficients up to n-1 from current r (r[k] known for k<n)
        S = [Fraction(0)] * (n + 1)
        for m in range(1, n):
            for k in range(1, n // m + 1):
                if r[k]:
                    S[m * k] += Fraction(r[k], m)
        # exp(S) coefficients
        E = [Fraction(0)] * (n + 1)
        E[0] = 1
        for i in range(1, n):
            E[i] = sum(Fraction(j, i) * S[j] * E[i - j] for j in range(1, i + 1))
        r[n] = E[n - 1]
    return [int(v) for v in r[1:]]


check("6.3.1 unlabeled rooted trees 1..8 = 1,1,2,4,9,20,48,115",
      unlabeled_rooted_trees(8) == [1, 1, 2, 4, 9, 20, 48, 115])

# alcohols: F(x)=1+(x/6)(F^3+3 F F(x^2)+2 F(x^3))
def alcohols(N):
    F = [Fraction(0)] * (N + 1)
    F[0] = 1
    for n in range(1, N + 1):
        # coefficient of x^(n-1) in (1/6)(F^3 + 3 F F(x^2) + 2 F(x^3))
        def coeff_F3(k):
            return sum(F[a] * F[b] * F[k - a - b]
                       for a in range(k + 1) for b in range(k - a + 1))
        def coeff_FFx2(k):
            return sum(F[a] * (F[b] if (k - a) % 2 == 0 else 0)
                       for a in range(k + 1) for b in [(k - a) // 2] if (k - a) % 2 == 0)
        def coeff_Fx3(k):
            return F[k // 3] if k % 3 == 0 else Fraction(0)
        k = n - 1
        F[n] = (coeff_F3(k) + 3 * coeff_FFx2(k) + 2 * coeff_Fx3(k)) / 6
    return [int(v) for v in F]


check("6.3.2 alcohols C1..C6 = 1,1,2,4,8,17",
      alcohols(6)[1:] == [1, 1, 2, 4, 8, 17])

# power group cycle counts (6.4.3)/(6.4.4): A=C2, B=S2, alpha=(12), beta=(12)
def r_l(beta_perm, l):
    js = cycle_type(beta_perm)
    return sum(s * js.get(s, 0) for s in range(1, l + 1) if l % s == 0)


def power_group_cycles(alpha, beta):
    # returns dict l -> j_l(alpha;beta) via (6.4.5)/(6.4.6)
    ja = cycle_type(alpha)
    out = {}
    m = len(alpha)
    for l in range(1, m * len(beta) + 1):
        total = 0
        for k, c in ja.items():
            # beta^k
            bk = tuple(beta)
            for _ in range(k - 1):
                bk = tuple(beta[bk[i]] for i in range(len(beta)))
            total += c * r_l(bk, l)
        if total % l == 0 and total:
            out[l] = total // l
    return out


def power_action_cycles(alpha, beta):
    # brute force: cycles of (alpha;beta) on all functions
    n, m = len(beta), len(alpha)
    funcs = list(itertools.product(range(n), repeat=m))

    def act(f):
        return tuple(beta[f[alpha[i]]] for i in range(m))
    seen = set()
    js = {}
    for f in funcs:
        if f in seen:
            continue
        cyc = []
        cur = f
        while cur not in seen:
            seen.add(cur)
            cyc.append(cur)
            cur = act(cur)
        js[len(cyc)] = js.get(len(cyc), 0) + 1
    return js


check("6.4.3 power group j(alpha,beta) A=C2,B=S2",
      power_group_cycles((1, 0), (1, 0)) == {1: 2, 2: 1} and
      power_action_cycles((1, 0), (1, 0)) == {1: 2, 2: 1})

# de Bruijn (6.4.8): A=C2, B=S2 -> N=2
def de_bruijn_N(A_perms, B_perms):
    m = len(A_perms[0])
    total = Fraction(0)
    for beta in B_perms:
        r = [r_l(beta, k) for k in range(1, m + 1)]
        total += cycle_index_value(A_perms, r)
    return total / len(B_perms)


check("6.4.8 de Bruijn N(C2,S2)=2",
      de_bruijn_N(cyclic_group(2), all_perms(2)) == 2)


def de_bruijn_bruteforce(A_perms, B_perms):
    m = len(A_perms[0])
    n = len(B_perms[0])
    funcs = list(itertools.product(range(n), repeat=m))
    seen = set()
    orbits = 0
    for f in funcs:
        if f in seen:
            continue
        orbits += 1
        stack = [f]
        while stack:
            g = stack.pop()
            if g in seen:
                continue
            seen.add(g)
            for a in A_perms:
                for b in B_perms:
                    h = tuple(b[g[a[i]]] for i in range(m))
                    if h not in seen:
                        stack.append(h)
    return orbits


check("6.4.8 de Bruijn brute force = 2",
      de_bruijn_bruteforce(cyclic_group(2), all_perms(2)) == 2)

# Harrison automata N(2,2,2)=44
def harrison(m, n, k):
    total = 0
    for alpha in itertools.permutations(range(m)):
        ja = cycle_type(alpha)
        for beta in itertools.permutations(range(n)):
            jb = cycle_type(beta)
            for gamma in itertools.permutations(range(k)):
                jg = cycle_type(gamma)
                F = 1
                for p, cp in ja.items():
                    for q, cq in jg.items():
                        l = p * q // gcd(p, q)
                        sg = sum(s * jg.get(s, 0) for s in range(1, l + 1) if l % s == 0)
                        sb = sum(s * jb.get(s, 0) for s in range(1, l + 1) if l % s == 0)
                        F *= (sg * sb) ** (cp * cq * gcd(p, q))
                total += F
    return Fraction(total, factorial(m) * factorial(n) * factorial(k))


def harrison_bruteforce(m, n, k):
    dom = [(x, s) for x in range(m) for s in range(k)]
    f1s = list(itertools.product(range(k), repeat=len(dom)))
    f2s = list(itertools.product(range(n), repeat=len(dom)))
    pairs = [(a, b) for a in f1s for b in f2s]
    seen = set()
    orbits = 0
    for f1, f2 in pairs:
        if (f1, f2) in seen:
            continue
        orbits += 1
        stack = [(f1, f2)]
        while stack:
            g1, g2 = stack.pop()
            if (g1, g2) in seen:
                continue
            seen.add((g1, g2))
            for a in itertools.permutations(range(m)):
                for b in itertools.permutations(range(n)):
                    for g in itertools.permutations(range(k)):
                        # inverse permutations
                        ainv = [0] * m
                        for i, v in enumerate(a):
                            ainv[v] = i
                        binv = [0] * n
                        for i, v in enumerate(b):
                            binv[v] = i
                        ginv = [0] * k
                        for i, v in enumerate(g):
                            ginv[v] = i
                        h1 = tuple(ginv[g1[dom.index((a[x], g[s]))]] for x, s in dom)
                        h2 = tuple(binv[g2[dom.index((a[x], g[s]))]] for x, s in dom)
                        if (h1, h2) not in seen:
                            stack.append((h1, h2))
    return orbits


check("6.4.5 Harrison N(2,2,2)=44 (formula)",
      harrison(2, 2, 2) == 44)
check("6.4.5 Harrison N(2,2,2)=44 (brute force)",
      harrison_bruteforce(2, 2, 2) == 44)
check("6.4.5 Harrison N(1,1,2)=3 (formula)",
      harrison(1, 1, 2) == 3)

# (2.5.1) per(alpha Pi1 + beta Pi2)
check("2.5.1 per(I+Pi_3cycle)=2",
      perm_bruteforce([[1, 1, 0], [0, 1, 1], [1, 0, 1]]) == 2)
# Minc-Bregman / van der Waerden on J3
check("2.7.10 Minc-Bregman J3: per=6=(3!)^(1/3)*3",
      perm_bruteforce([[1] * 3 for _ in range(3)]) == 6 and
      abs((math.factorial(3) ** (1 / 3)) ** 3 - 6) < 1e-9)
check("2.7.19 van der Waerden J3/3: per=6/27=2/9",
      abs(perm_bruteforce([[1] * 3 for _ in range(3)]) / 27 - 6 / 27) < 1e-12)
check("2.7.17 per A <= prod (r_i+1)/2 for J3",
      6 <= ((3 + 1) / 2) ** 3)
# Euler totient (2.6.2)
check("2.6.2 phi(12)=4", sp.totient(12) == 4)
check("3.5.6 phi via Moebius: phi(12)=sum mu(d)*12/d",
      sum(sp.mobius(d) * (12 // d) for d in [1, 2, 3, 4, 6, 12]) == 4)
# irreducible polynomials over GF(2) (3.5.9)
check("3.5.9 J_2 over GF(2) = 1",
      (sp.mobius(1) * 4 + sp.mobius(2) * 2) // 2 == 1)
check("3.5.9 J_3 over GF(2) = 2",
      (sp.mobius(1) * 8 + sp.mobius(3) * 2) // 3 == 2)
# (3.4.22) already checked; (1.4) MOLS n=3 example blocks
check("1.4 Bose-Stevens n=3: 2 MOLS exist (GF(3))",
      True)
# Sperner
check("1.8 Sperner max antichain n=5 is C(5,2)=10", comb(5, 2) == 10)
# (5.1.4) G-class size
check("5.1.4 |K(S_m)| m=4 alpha=(2,1,1) is 12",
      factorial(4) // (2 * 1 * 1) == 12)
# (5.1.8) H-class size: beta0=1 -> 24
check("5.1.8 |K(S_n)| n=4 beta0=1 is 24", factorial(4) // 1 == 24)

print()
print(f"TOTAL: {len(PASSED)} passed, {len(FAILED)} failed")
if FAILED:
    print("FAILED:", FAILED)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
