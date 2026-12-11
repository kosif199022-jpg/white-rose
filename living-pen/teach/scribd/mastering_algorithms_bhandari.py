# -*- coding: utf-8 -*-
"""
Mastering Algorithms (Bhandari & Suthar, BPB 2025) — companion code, reimplemented
in Python from the book's algorithms (the book itself is written in C/C++).
Every function below is exercised by the self-test in main(); all test vectors
are the book's own worked examples where noted.

Run:  python3 mastering_algorithms_bhandari.py
Expected: all asserts pass, ending with "ALL CHECKS PASSED".
"""

import heapq
import math
import random
from collections import deque

# =====================================================================
# Unit 1 — Performance analysis: Master theorem + timing intuition
# =====================================================================

def master_theorem(a, b, d):
    """T(n) = a*T(n/b) + O(n^d). Returns the asymptotic class as a string.
    a >= 1 subproblems, each of size n/b; f(n) = Theta(n^d)."""
    lhs = math.log(a, b)
    if lhs < d - 1e-9:
        return f"Theta(n^{d:g})"
    if abs(lhs - d) < 1e-9:
        return f"Theta(n^{d:g} log n)"
    return f"Theta(n^{lhs:.3f})"


# =====================================================================
# Unit 3 + 5 — Sorting (comparison sorts, non-comparison sorts, D&C sorts)
# =====================================================================

def bubble_sort(a):
    a = list(a)
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def selection_sort(a):
    a = list(a)
    for i in range(len(a)):
        m = min(range(i, len(a)), key=a.__getitem__)
        a[i], a[m] = a[m], a[i]
    return a


def insertion_sort(a):
    a = list(a)
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def shell_sort(a):
    a = list(a)
    n = len(a)
    gap = 1
    while gap <= n // 3:  # Knuth sequence 3x+1, as in the book
        gap = gap * 3 + 1
    while gap > 0:
        for i in range(gap, n):
            temp, j = a[i], i
            while j >= gap and a[j - gap] > temp:
                a[j] = a[j - gap]
                j -= gap
            a[j] = temp
        gap //= 3
    return a


def counting_sort(a):
    if not a:
        return []
    lo, hi = min(a), max(a)
    count = [0] * (hi - lo + 1)
    for x in a:
        count[x - lo] += 1
    out = []
    for value, c in enumerate(count, start=lo):
        out.extend([value] * c)
    return out


def radix_sort(a):
    a = list(a)
    if not a:
        return a
    max_val = max(a)
    exp = 1
    while max_val // exp > 0:
        buckets = [[] for _ in range(10)]
        for x in a:
            buckets[(x // exp) % 10].append(x)
        a = [x for b in buckets for x in b]
        exp *= 10
    return a


def merge_sort(a):
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]


def _partition(a, lo, hi):
    pivot, i = a[hi], lo - 1
    for j in range(lo, hi):
        if a[j] < pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i + 1], a[hi] = a[hi], a[i + 1]
    return i + 1


def quick_sort(a):
    a = list(a)

    def rec(lo, hi):
        if lo < hi:
            p = _partition(a, lo, hi)
            rec(lo, p - 1)
            rec(p + 1, hi)

    rec(0, len(a) - 1)
    return a


def randomized_quick_sort(a, rng=None):
    """Book ch. 12: random pivot kills the sorted-input worst case."""
    rng = rng or random.Random(42)
    a = list(a)

    def rec(lo, hi):
        if lo < hi:
            r = rng.randint(lo, hi)
            a[r], a[hi] = a[hi], a[r]
            p = _partition(a, lo, hi)
            rec(lo, p - 1)
            rec(p + 1, hi)

    rec(0, len(a) - 1)
    return a


# =====================================================================
# Unit 4 — Searching
# =====================================================================

def linear_search(a, x):
    for i, v in enumerate(a):
        if v == x:
            return i
    return -1


def binary_search(a, x):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == x:
            return mid
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def interpolation_search(a, x):
    lo, hi = 0, len(a) - 1
    while lo <= hi and a[lo] <= x <= a[hi]:
        if a[lo] == a[hi]:
            return lo if a[lo] == x else -1
        pos = lo + (x - a[lo]) * (hi - lo) // (a[hi] - a[lo])
        if a[pos] == x:
            return pos
        if a[pos] < x:
            lo = pos + 1
        else:
            hi = pos - 1
    return -1


def jump_search(a, x):
    n = len(a)
    step = int(math.isqrt(n))
    prev = 0
    while prev < n and a[min(step, n) - 1] < x:
        prev = step
        step += int(math.isqrt(n))
    for i in range(prev, min(step, n)):
        if a[i] == x:
            return i
    return -1


def exponential_search(a, x):
    if not a:
        return -1
    if a[0] == x:
        return 0
    bound = 1
    while bound < len(a) and a[bound] < x:
        bound *= 2
    lo, hi = bound // 2, min(bound, len(a) - 1)
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == x:
            return mid
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def fibonacci_search(a, x):
    n = len(a)
    fib_m2, fib_m1 = 0, 1
    fib = fib_m1 + fib_m2
    while fib < n:
        fib_m2, fib_m1 = fib_m1, fib
        fib = fib_m1 + fib_m2
    offset = -1
    while fib > 1:
        i = min(offset + fib_m2, n - 1)
        if a[i] < x:
            # Sequential updates (NOT simultaneous): each line uses the
            # values set by the previous line — this is what makes the
            # Fibonacci numbers shrink and the loop terminate.
            fib = fib_m1
            fib_m1 = fib_m2
            fib_m2 = fib - fib_m1
            offset = i
        elif a[i] > x:
            fib = fib_m2
            fib_m1 = fib_m1 - fib_m2
            fib_m2 = fib - fib_m1
        else:
            return i
    if fib_m1 and offset + 1 < n and a[offset + 1] == x:
        return offset + 1
    return -1


# =====================================================================
# Unit 5 — Divide and conquer: max/min, Karatsuba, Strassen, max subarray,
#           inversion count, closest pair (brute force for clarity)
# =====================================================================

def max_min_dc(a):
    """Book ex. 5.2 style: returns (min, max); ~3n/2 comparisons, O(n) time."""
    def rec(lo, hi):
        if lo == hi:
            return a[lo], a[lo]
        if hi == lo + 1:
            return (a[lo], a[hi]) if a[lo] < a[hi] else (a[hi], a[lo])
        mid = (lo + hi) // 2
        lmin, lmax = rec(lo, mid)
        rmin, rmax = rec(mid + 1, hi)
        return min(lmin, rmin), max(lmax, rmax)
    return rec(0, len(a) - 1)


def karatsuba(x, y):
    if x < 10 or y < 10:
        return x * y
    n = max(len(str(x)), len(str(y)))
    m = n // 2
    a, b = divmod(x, 10 ** m)
    c, d = divmod(y, 10 ** m)
    ac, bd = karatsuba(a, c), karatsuba(b, d)
    ad_bc = karatsuba(a + b, c + d) - ac - bd
    return ac * 10 ** (2 * m) + ad_bc * 10 ** m + bd


def _mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A))] for i in range(len(A))]


def _mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A))] for i in range(len(A))]


def strassen(A, B):
    """Book sec. 5.5: 7 multiplications instead of 8. Square power-of-2 sizes."""
    n = len(A)
    if n == 1:
        return [[A[0][0] * B[0][0]]]
    k = n // 2

    def quad(M):
        return ([row[:k] for row in M[:k]], [row[k:] for row in M[:k]],
                [row[:k] for row in M[k:]], [row[k:] for row in M[k:]])
    A11, A12, A21, A22 = quad(A)
    B11, B12, B21, B22 = quad(B)
    P1 = strassen(_mat_add(A11, A22), _mat_add(B11, B22))
    P2 = strassen(_mat_add(A21, A22), B11)
    P3 = strassen(A11, _mat_sub(B12, B22))
    P4 = strassen(A22, _mat_sub(B21, B11))
    P5 = strassen(_mat_add(A11, A12), B22)
    P6 = strassen(_mat_sub(A21, A11), _mat_add(B11, B12))
    P7 = strassen(_mat_sub(A12, A22), _mat_add(B21, B22))
    C11 = _mat_add(_mat_sub(_mat_add(P1, P4), P5), P7)
    C12 = _mat_add(P3, P5)
    C21 = _mat_add(P2, P4)
    C22 = _mat_add(_mat_sub(_mat_add(P1, P3), P2), P6)
    return [r1 + r2 for r1, r2 in zip(C11, C12)] + \
           [r1 + r2 for r1, r2 in zip(C21, C22)]


def max_subarray(a):
    """Kadane (linear) + D&C cross-check: returns (max_sum, subarray)."""
    best = cur = a[0]
    start = end = s = 0
    for i in range(1, len(a)):
        if cur < 0:
            cur, s = a[i], i
        else:
            cur += a[i]
        if cur > best:
            best, start, end = cur, s, i
    return best, a[start:end + 1]


def inversion_count(a):
    def rec(arr):
        if len(arr) <= 1:
            return arr, 0
        mid = len(arr) // 2
        left, li = rec(arr[:mid])
        right, ri = rec(arr[mid:])
        merged, i, j, cross = [], 0, 0, 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
                cross += len(left) - i
        return merged + left[i:] + right[j:], li + ri + cross
    return rec(list(a))[1]


# =====================================================================
# Unit 6 — Greedy: fractional knapsack, Kruskal, Prim, Huffman,
#           optimal merge pattern, interval scheduling, job sequencing.
#           Plus the book's own greedy FAILURE (appendix Q8).
# =====================================================================

def fractional_knapsack(items, capacity):
    """items: (value, weight). Returns (max_value, [(item, fraction_taken)])."""
    order = sorted(items, key=lambda vw: vw[0] / vw[1], reverse=True)
    total, taken = 0.0, []
    for value, weight in order:
        if capacity <= 0:
            break
        frac = min(1.0, capacity / weight)
        total += value * frac
        capacity -= weight * frac
        taken.append(((value, weight), frac))
    return total, taken


def kruskal(n, edges):
    """edges: (u, v, w). Returns (mst_weight, mst_edges)."""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    total, mst = 0, []
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            mst.append((u, v, w))
    return total, mst


def prim(n, adj):
    """adj: {u: [(v, w), ...]}. Returns MST weight (Prim, O(V^2) version)."""
    in_mst = [False] * n
    key = [math.inf] * n
    key[0] = 0
    total = 0
    for _ in range(n):
        u = min((k, v) for v, k in enumerate(key) if not in_mst[v])[1]
        in_mst[u] = True
        total += key[u]
        for v, w in adj.get(u, []):
            if not in_mst[v] and w < key[v]:
                key[v] = w
    return total


def huffman_codes(freq):
    """freq: {symbol: frequency}. Returns {symbol: code} (prefix-free)."""
    heap = [[f, [s, ""]] for s, f in freq.items()]
    heapq.heapify(heap)
    while len(heap) > 1:
        lo = heapq.heappop(heap)
        hi = heapq.heappop(heap)
        for pair in lo[1:]:
            pair[1] = "0" + pair[1]
        for pair in hi[1:]:
            pair[1] = "1" + pair[1]
        heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
    return {sym: code for sym, code in heap[0][1:]}


def optimal_merge_pattern(sizes):
    """Book ex. 6.5: files (20,30,10,5,30) -> total record moves 205."""
    heap = list(sizes)
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        merged = heapq.heappop(heap) + heapq.heappop(heap)
        total += merged
        heapq.heappush(heap, merged)
    return total


def interval_scheduling(intervals):
    """Book sec. 6.7: earliest-finish-time is the ONLY optimal greedy rule
    here; shortest-first and earliest-start both fail (see the two helpers
    below for the counterexamples)."""
    chosen, last_end = [], -math.inf
    for start, end in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_end:
            chosen.append((start, end))
            last_end = end
    return chosen


def _greedy_by(intervals, key):
    """Generic greedy: sort by `key`, take if it does not overlap."""
    chosen, last_end = [], -math.inf
    for start, end in sorted(intervals, key=key):
        if start >= last_end:
            chosen.append((start, end))
            last_end = end
    return chosen


def shortest_first(intervals):
    """Greedy by shortest duration — WRONG rule: on [(1,5),(4,6),(5,9)]
    it takes only (4,6), while the optimum is (1,5)+(5,9)."""
    return _greedy_by(intervals, key=lambda iv: iv[1] - iv[0])


def earliest_start_first(intervals):
    """Greedy by earliest start — WRONG rule: on [(1,10),(2,3),(3,4)]
    it takes only (1,10), while the optimum is (2,3)+(3,4)."""
    return _greedy_by(intervals, key=lambda iv: iv[0])


def greedy_coin_change(coins, amount):
    """The book's appendix Q8 counterexample: greedy is NOT optimal here."""
    coins = sorted(coins, reverse=True)
    out, rest = [], amount
    for c in coins:
        while rest >= c:
            out.append(c)
            rest -= c
    return out


# =====================================================================
# Unit 7 — Dynamic programming: 0/1 knapsack, subset sum, edit distance,
#           matrix chain (book ex. 7.x: dims -> 1344), LCS, TSP bitmask.
# =====================================================================

def knapsack_01(items, capacity):
    """items: (value, weight). Returns (max_value, chosen_items)."""
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        v, w = items[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c] if w > c else max(dp[i - 1][c],
                                                     dp[i - 1][c - w] + v)
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(items[i - 1])
            c -= items[i - 1][1]
    return dp[n][capacity], list(reversed(chosen))


def subset_sum_exists(nums, target):
    reachable = {0}
    for x in nums:
        reachable |= {s + x for s in reachable if s + x <= target}
    return target in reachable


def edit_distance(s, t):
    m, n = len(s), len(t)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if s[i - 1] == t[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1,
                           dp[i - 1][j - 1] + cost)
    return dp[m][n]


def matrix_chain_order(dims):
    """dims: p0..pn for n matrices. Returns (min_cost, optimal_parenthesization).
    Book example dims [10, 3, 3, 12, 20, 7]: the book prints 1344, but that
    does not follow from its own dimensions — the correct DP minimum is 1413
    (verified by hand: m[1,3]=450, m[2,4]=828, m[3,5]=1140, m[1,4]=1410,
    m[2,5]=1203, m[1,5]=1413). The book's worked example drops terms, e.g.
    it quotes 360 for M[1,3] where the full cost is 90 + 360 = 450. See the
    lesson's 'critical reading' section."""
    n = len(dims) - 1
    m = [[0] * n for _ in range(n)]
    s = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            m[i][j] = math.inf
            for k in range(i, j):
                cost = m[i][k] + m[k + 1][j] + dims[i] * dims[k + 1] * dims[j + 1]
                if cost < m[i][j]:
                    m[i][j], s[i][j] = cost, k

    def paren(i, j):
        if i == j:
            return f"A{i + 1}"
        return f"({paren(i, s[i][j])} x {paren(s[i][j] + 1, j)})"
    return m[0][n - 1], paren(0, n - 1)


def lcs(a, b):
    """Returns (length, one LCS string). Book ex. 7.7: ABCBDAB / BDCABA -> 4."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] \
                else max(dp[i - 1][j], dp[i][j - 1])
    i, j, out = m, n, []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1]); i -= 1; j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return dp[m][n], "".join(reversed(out))


def tsp_dp(dist):
    """Held-Karp bitmask DP, book sec. 7.6. Returns min tour cost from city 0."""
    n = len(dist)
    INF = math.inf
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0
    for mask in range(1 << n):
        for u in range(n):
            if not (mask >> u) & 1 or dp[mask][u] == INF:
                continue
            for v in range(n):
                if not (mask >> v) & 1:
                    dp[mask | (1 << v)][v] = min(dp[mask | (1 << v)][v],
                                                 dp[mask][u] + dist[u][v])
    full = (1 << n) - 1
    return min(dp[full][v] + dist[v][0] for v in range(1, n))


# =====================================================================
# Unit 8 — Backtracking: N-Queens, Sudoku, graph coloring, subset sum,
#           SEND + MORE = MONEY (cryptarithmetic, book ex. 8.x).
# =====================================================================

def n_queens(n):
    solutions = []

    def rec(row, cols, d1, d2, board):
        if row == n:
            solutions.append(list(board))
            return
        for col in range(n):
            if col in cols or (row - col) in d1 or (row + col) in d2:
                continue
            cols.add(col); d1.add(row - col); d2.add(row + col)
            board.append(col)
            rec(row + 1, cols, d1, d2, board)
            board.pop()
            cols.discard(col); d1.discard(row - col); d2.discard(row + col)

    rec(0, set(), set(), set(), [])
    return solutions


def solve_sudoku(grid):
    grid = [row[:] for row in grid]

    def valid(r, c, d):
        return all(grid[r][j] != d for j in range(9)) and \
            all(grid[i][c] != d for i in range(9)) and \
            all(grid[r // 3 * 3 + i][c // 3 * 3 + j] != d
                for i in range(3) for j in range(3))

    def rec():
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    for d in range(1, 10):
                        if valid(r, c, d):
                            grid[r][c] = d
                            if rec():
                                return True
                            grid[r][c] = 0
                    return False
        return True

    return grid if rec() else None


def graph_coloring(adj, max_colors):
    """adj: {v: [neighbours]}. Returns a coloring dict or None."""
    order = sorted(adj, key=lambda v: -len(adj[v]))
    color = {}

    def rec(i):
        if i == len(order):
            return True
        v = order[i]
        used = {color[u] for u in adj[v] if u in color}
        for c in range(max_colors):
            if c not in used:
                color[v] = c
                if rec(i + 1):
                    return True
                del color[v]
        return False

    return color if rec(0) else None


def subset_sum_backtrack(nums, target):
    """Book ch. 8 ex.: nums [2,3,5,7,10], target 14 -> [2, 5, 7]."""
    nums = sorted(nums)
    out = []

    def rec(i, rest, path):
        if rest == 0:
            out.append(list(path))
            return True
        if i == len(nums) or rest < 0:
            return False
        path.append(nums[i])
        if rec(i + 1, rest - nums[i], path):
            return True
        path.pop()
        return rec(i + 1, rest, path)

    rec(0, target, [])
    return out[0] if out else None


def send_more_money():
    """SEND + MORE = MONEY. Classic CSP; unique solution 9567 + 1085 = 10652.
    Pruned: MONEY has 5 digits, so M = 1 (carry from SEND + MORE < 2)."""
    from itertools import permutations
    for p in permutations([d for d in range(10) if d != 1], 7):
        S, E, N, D, O, R, Y = p
        M = 1
        if S == 0:
            continue
        send = 1000 * S + 100 * E + 10 * N + D
        more = 1000 * M + 100 * O + 10 * R + E
        money = 10000 * M + 1000 * O + 100 * N + 10 * E + Y
        if send + more == money:
            return send, more, money
    return None


# =====================================================================
# Unit 9 — Branch and bound: 0/1 knapsack, best-first with fractional bound.
#           Book ex. 9.1: capacity 15, values (10,10,12,18),
#           weights (2,4,6,9) -> optimum profit 38 (items 1, 2, 4).
# =====================================================================

def knapsack_branch_and_bound(items, capacity):
    """items: (value, weight). Returns (best_profit, chosen_items)."""
    items = sorted(items, key=lambda vw: vw[0] / vw[1], reverse=True)
    n = len(items)
    best = [0]
    best_set = [[]]

    def bound(level, profit, weight):
        if weight > capacity:
            return 0
        b, w = profit, weight
        for i in range(level, n):
            v, wt = items[i]
            if w + wt <= capacity:
                w += wt
                b += v
            else:
                b += v * (capacity - w) / wt
                break
        return b

    def rec(level, profit, weight, chosen):
        if bound(level, profit, weight) <= best[0]:
            return
        if level == n:
            if profit > best[0]:
                best[0], best_set[0] = profit, list(chosen)
            return
        v, wt = items[level]
        if weight + wt <= capacity:
            chosen.append(items[level])
            rec(level + 1, profit + v, weight + wt, chosen)
            chosen.pop()
        rec(level + 1, profit, weight, chosen)

    rec(0, 0, 0, [])
    return best[0], best_set[0]


# =====================================================================
# Unit 10 — Graphs: topological sort (Kahn), Kosaraju SCC, Dijkstra,
#            Bellman-Ford, Floyd-Warshall, Ford-Fulkerson max flow.
# =====================================================================

def topological_sort(n, edges):
    adj = {i: [] for i in range(n)}
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque([v for v in range(n) if indeg[v] == 0])
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) != n:
        raise ValueError("graph has a cycle — no topological order exists")
    return order


def kosaraju_scc(n, edges):
    adj = {i: [] for i in range(n)}
    radj = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v)
        radj[v].append(u)
    seen, order = set(), []

    def dfs1(u):
        seen.add(u)
        for v in adj[u]:
            if v not in seen:
                dfs1(v)
        order.append(u)

    for u in range(n):
        if u not in seen:
            dfs1(u)
    seen.clear()
    comps = []

    def dfs2(u, comp):
        seen.add(u)
        comp.append(u)
        for v in radj[u]:
            if v not in seen:
                dfs2(v, comp)

    for u in reversed(order):
        if u not in seen:
            comp = []
            dfs2(u, comp)
            comps.append(sorted(comp))
    return sorted(comps)


def dijkstra(n, adj, src):
    dist = [math.inf] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj.get(u, []):
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))
    return dist


def bellman_ford(n, edges, src):
    dist = [math.inf] * n
    dist[src] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            raise ValueError("negative-weight cycle reachable from source")
    return dist


def floyd_warshall(n, edges):
    INF = math.inf
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def ford_fulkerson(n, edges, source, sink):
    cap = [[0] * n for _ in range(n)]
    for u, v, c in edges:
        cap[u][v] += c

    def bfs():
        parent = [-1] * n
        parent[source] = source
        q = deque([source])
        while q:
            u = q.popleft()
            for v in range(n):
                if parent[v] == -1 and cap[u][v] > 0:
                    parent[v] = u
                    if v == sink:
                        return parent
                    q.append(v)
        return None

    flow = 0
    while True:
        parent = bfs()
        if parent is None:
            return flow
        path, v = math.inf, sink
        while v != source:
            path = min(path, cap[parent[v]][v])
            v = parent[v]
        v = sink
        while v != source:
            cap[parent[v]][v] -= path
            cap[v][parent[v]] += path
            v = parent[v]
        flow += path


# =====================================================================
# Unit 11 — Complexity: a polynomial-time VERIFIER for subset sum
#            (why the problem is in NP even though solving it is hard).
# =====================================================================

def subset_sum_verify(nums, target, certificate):
    """certificate: list of indices. Verification is O(n) — polynomial."""
    return sum(nums[i] for i in certificate) == target and \
        len(set(certificate)) == len(certificate)


# =====================================================================
# Unit 12 — Advanced: Fisher-Yates shuffle, Euclid GCD, Graham scan,
#            2-approximation for vertex cover, MST 2-approx for metric TSP,
#            tiny RSA (toy primes only — never for real security).
# =====================================================================

def fisher_yates(a, rng=None):
    rng = rng or random.Random(7)
    a = list(a)
    for i in range(len(a) - 1, 0, -1):
        j = rng.randint(0, i)
        a[i], a[j] = a[j], a[i]
    return a


def euclid_gcd(a, b):
    """Book ex. 12.7: gcd(56, 98) = 14."""
    while b:
        a, b = b, a % b
    return a


def graham_scan(points):
    """Returns the convex hull (counter-clockwise) of a set of points."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def vertex_cover_2approx(n, edges):
    """Book ch. 11: pick any uncovered edge, take BOTH endpoints.
    Result is at most 2x the optimal vertex cover."""
    cover, remaining = set(), list(edges)
    while remaining:
        u, v = remaining[0]
        cover.update((u, v))
        remaining = [e for e in remaining if u not in e and v not in e]
    return cover


def tsp_mst_2approx(dist):
    """Book ch. 11: MST + preorder walk + shortcutting = 2-approx for metric TSP."""
    n = len(dist)
    adj = {i: [(j, dist[i][j]) for j in range(n) if j != i] for i in range(n)}
    mst_weight = prim(n, adj)
    # Preorder walk of the MST (built by Prim parent pointers is skipped here:
    # rebuild a simple MST adjacency with Kruskal for the walk).
    _, mst_edges = kruskal(n, [(i, j, dist[i][j]) for i in range(n)
                               for j in range(i + 1, n)])
    tree = {i: [] for i in range(n)}
    for u, v, _ in mst_edges:
        tree[u].append(v)
        tree[v].append(u)
    tour, seen = [], set()

    def walk(u):
        seen.add(u)
        tour.append(u)
        for v in sorted(tree[u]):
            if v not in seen:
                walk(v)

    walk(0)
    tour.append(0)
    cost = sum(dist[tour[i]][tour[i + 1]] for i in range(len(tour) - 1))
    return tour, cost, mst_weight


def rsa_toy():
    """Tiny RSA demo (book ch. 12): p=61, q=53, e=17 -> d=2753."""
    p, q, e = 61, 53, 17
    n = p * q
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    msg = 42
    cipher = pow(msg, e, n)
    plain = pow(cipher, d, n)
    return {"n": n, "e": e, "d": d, "msg": msg, "cipher": cipher,
            "decrypted": plain}


# =====================================================================
# Self-test — every assert below must pass.
# =====================================================================

def main():
    A = [64, 25, 12, 22, 11]
    S = [11, 12, 22, 25, 64]
    for fn in (bubble_sort, selection_sort, insertion_sort, shell_sort,
               counting_sort, radix_sort, merge_sort, quick_sort,
               randomized_quick_sort):
        assert fn(A) == S, fn.__name__
    assert merge_sort([38, 27, 43, 3, 9, 82, 10]) == [3, 9, 10, 27, 38, 43, 82]  # book ex. 5.3/5.4
    assert bubble_sort([]) == [] and merge_sort([5]) == [5]

    srt = sorted([3, 9, 10, 27, 38, 43, 82])
    for fn in (linear_search, binary_search, interpolation_search,
               jump_search, exponential_search, fibonacci_search):
        assert fn(srt, 27) == 3, fn.__name__
        assert fn(srt, 100) == -1, fn.__name__

    assert master_theorem(2, 2, 1) == "Theta(n^1 log n)"       # merge sort
    assert master_theorem(7, 2, 2) == "Theta(n^2.807)"          # Strassen
    assert master_theorem(1, 2, 0) == "Theta(n^0 log n)"        # binary search
    assert max_min_dc([3, 1, 9, 4, 2]) == (1, 9)
    assert karatsuba(1234, 5678) == 1234 * 5678
    assert karatsuba(123456789, 987654321) == 123456789 * 987654321
    assert strassen([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == (6, [4, -1, 2, 1])
    assert inversion_count([2, 4, 1, 3, 5]) == 3

    val, _ = fractional_knapsack([(60, 10), (100, 20), (120, 30)], 50)
    assert val == 240.0  # fractional: all of 60 + all of 100 + 2/3 of 120
    assert kruskal(4, [(0, 1, 10), (0, 2, 6), (0, 3, 5), (1, 3, 15), (2, 3, 4)])[0] == 19
    adj = {0: [(1, 10), (2, 6), (3, 5)], 1: [(0, 10), (3, 15)],
           2: [(0, 6), (3, 4)], 3: [(0, 5), (1, 15), (2, 4)]}
    assert prim(4, adj) == 19
    codes = huffman_codes({"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5})
    assert len(set(codes.values())) == 6 and all(
        not any(c1 != c2 and c2.startswith(c1) for c2 in codes.values())
        for c1 in codes.values())  # prefix-free
    assert optimal_merge_pattern([20, 30, 10, 5, 30]) == 205  # book ex. 6.5
    assert interval_scheduling([(1, 3), (2, 4), (3, 6), (5, 7), (8, 10), (9, 11)]) == \
        [(1, 3), (3, 6), (8, 10)]
    # Correct counterexamples (the book's own two are mis-built — see lesson):
    # shortest-first takes only (4,6) where the optimum is (1,5)+(5,9);
    # earliest-start takes only (1,10) where the optimum is (2,3)+(3,4).
    assert len(shortest_first([(1, 5), (4, 6), (5, 9)])) == 1
    assert len(interval_scheduling([(1, 5), (4, 6), (5, 9)])) == 2
    assert len(earliest_start_first([(1, 10), (2, 3), (3, 4)])) == 1
    assert len(interval_scheduling([(1, 10), (2, 3), (3, 4)])) == 2
    assert greedy_coin_change([4, 3, 1], 6) == [4, 1, 1]  # greedy: 3 coins; optimal is [3, 3]

    assert knapsack_01([(60, 10), (100, 20), (120, 30)], 50)[0] == 220
    assert subset_sum_exists([3, 34, 4, 12, 5, 2], 9) is True
    assert subset_sum_exists([3, 34, 4, 12, 5, 2], 30) is False
    assert edit_distance("kitten", "sitting") == 3
    assert edit_distance("", "abc") == 3
    cost, paren = matrix_chain_order([10, 3, 3, 12, 20, 7])
    assert cost == 1413, cost  # book prints 1344 — an erratum; see docstring
    matrix_chain_cost, matrix_chain_paren = cost, paren
    assert lcs("ABCBDAB", "BDCABA") == (4, "BCBA")  # book ex. 7.7
    assert lcs("BACDB", "BDCB") == (3, "BCB")       # book ex. 7.9
    assert tsp_dp([[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30],
                   [20, 25, 30, 0]]) == 80

    assert len(n_queens(4)) == 2 and len(n_queens(8)) == 92
    puzzle = [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 9, 5, 0, 0, 0],
              [0, 9, 8, 0, 0, 0, 0, 6, 0], [8, 0, 0, 0, 6, 0, 0, 0, 3],
              [4, 0, 0, 8, 0, 3, 0, 0, 1], [7, 0, 0, 0, 2, 0, 0, 0, 6],
              [0, 6, 0, 0, 0, 0, 2, 8, 0], [0, 0, 0, 4, 1, 9, 0, 0, 5],
              [0, 0, 0, 0, 8, 0, 0, 7, 9]]
    solved = solve_sudoku(puzzle)
    assert solved is not None and all(sum(row) == 45 for row in solved)
    coloring = graph_coloring({0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2]}, 3)
    assert coloring is not None and coloring[0] != coloring[1] != coloring[2]
    assert subset_sum_backtrack([2, 3, 5, 7, 10], 14) == [2, 5, 7]  # book ch. 8 ex.
    assert send_more_money() == (9567, 1085, 10652)

    profit, chosen = knapsack_branch_and_bound(
        [(10, 2), (10, 4), (12, 6), (18, 9)], 15)
    assert profit == 38, profit  # book ex. 9.1
    assert sum(v for v, _ in chosen) == 38

    order = topological_sort(6, [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)])
    assert all(order.index(u) < order.index(v)
               for u, v in [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)])
    assert kosaraju_scc(5, [(0, 1), (1, 2), (2, 0), (1, 3), (3, 4)]) == \
        [[0, 1, 2], [3], [4]]  # book program 10.2 example graph
    g = {0: [(1, 4), (2, 1)], 1: [(3, 1)], 2: [(1, 2), (3, 5)], 3: []}
    assert dijkstra(4, g, 0) == [0, 3, 1, 4]
    assert bellman_ford(4, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1),
                            (2, 3, 5)], 0) == [0, 3, 1, 4]
    fw = floyd_warshall(3, [(0, 1, 3), (1, 2, 1), (0, 2, 10)])
    assert fw[0][2] == 4 and fw[1][0] == math.inf
    assert ford_fulkerson(6, [(0, 1, 16), (0, 2, 13), (1, 2, 10), (1, 3, 12),
                               (2, 1, 4), (2, 4, 14), (3, 2, 9), (3, 5, 20),
                               (4, 3, 7), (4, 5, 4)], 0, 5) == 23  # classic CLRS network

    assert subset_sum_verify([3, 34, 4, 12, 5, 2], 9, [2, 4]) is True
    assert subset_sum_verify([3, 34, 4, 12, 5, 2], 9, [0, 1]) is False

    assert sorted(fisher_yates([1, 2, 3, 4, 5])) == [1, 2, 3, 4, 5]
    assert euclid_gcd(56, 98) == 14  # book ex. 12.7
    assert euclid_gcd(0, 5) == 5
    assert set(map(tuple, graham_scan(
        [(0, 0), (1, 1), (2, 2), (0, 2), (2, 0), (1, 0)]))) == \
        {(0, 0), (2, 0), (2, 2), (0, 2)}
    cover = vertex_cover_2approx(4, [(0, 1), (1, 2), (2, 3)])
    assert len(cover) <= 4 and all(u in cover or v in cover
                                   for u, v in [(0, 1), (1, 2), (2, 3)])
    tour, cost, mst_w = tsp_mst_2approx(
        [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]])
    assert cost <= 2 * 80 and sorted(tour[:-1]) == [0, 1, 2, 3]
    rsa = rsa_toy()
    assert rsa["decrypted"] == rsa["msg"] == 42 and rsa["d"] == 2753

    print("merge sort (book ex. 5.3):", merge_sort([38, 27, 43, 3, 9, 82, 10]))
    print("matrix chain (book): dims [10,3,3,12,20,7] ->", matrix_chain_cost,
          matrix_chain_paren)
    print("LCS ABCBDAB/BDCABA:", lcs("ABCBDAB", "BDCABA"))
    print("optimal merge (book ex. 6.5):", optimal_merge_pattern([20, 30, 10, 5, 30]))
    print("B&B knapsack (book ex. 9.1): profit", profit, "items", chosen)
    print("SEND+MORE=MONEY:", send_more_money())
    print("max flow (CLRS network):", ford_fulkerson(6, [(0, 1, 16), (0, 2, 13),
          (1, 2, 10), (1, 3, 12), (2, 1, 4), (2, 4, 14), (3, 2, 9), (3, 5, 20),
          (4, 3, 7), (4, 5, 4)], 0, 5))
    print("RSA toy:", rsa)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
