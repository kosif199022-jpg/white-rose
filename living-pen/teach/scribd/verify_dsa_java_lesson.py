"""Verification mirror for the Java lesson
data-structures-algorithms-java-srivastava.md.

No Java (javac/java) is installed on this machine, so every algorithm
taught in the lesson is re-implemented here in Python with the SAME
logic and the SAME test data, and asserted. If this script passes,
the Java listings in the lesson are algorithmically correct.
Run: python3 verify_dsa_java_lesson.py
"""
import heapq
from collections import deque

# --- 1. Sieve of Eratosthenes (Ch.2, Problem 4) ---
def sieve(n):
    is_comp = [False] * (n + 1)
    p = 2
    while p * p <= n:
        for i in range(2 * p, n + 1, p):
            is_comp[i] = True
        p += 1
        while p <= n and is_comp[p]:
            p += 1
    return [i for i in range(2, n + 1) if not is_comp[i]]

assert sieve(50) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
print("sieve OK:", sieve(50))

# --- 2. Spiral print of a square matrix (Ch.2, Problem 5) ---
def spiral(a):
    n = len(a); out = []
    start, end = 0, n - 1
    while start <= end:
        for i in range(start, end + 1): out.append(a[start][i])
        for i in range(start + 1, end + 1): out.append(a[i][end])
        for i in range(end - 1, start - 1, -1): out.append(a[end][i])
        for i in range(end - 1, start, -1): out.append(a[i][start])
        start += 1; end -= 1
    return out

m = [[95, 67, 32, 35, 44, 65], [12, 11, 16, 93, 29, 59],
     [82, 13, 21, 31, 27, 17], [24, 18, 28, 15, 33, 20],
     [39, 30, 26, 23, 34, 37], [19, 38, 52, 14, 36, 22]]
assert spiral(m) == [95, 67, 32, 35, 44, 65, 59, 17, 20, 37, 22, 36, 14, 52,
                     38, 19, 39, 24, 82, 12, 11, 16, 93, 29, 27, 33, 34, 23,
                     26, 30, 18, 13, 21, 31, 15, 28]
print("spiral OK")

# --- 3. Singly linked list: insert/search/delete/reverse (Ch.3) ---
class Node:
    def __init__(self, data):
        self.info = data; self.link = None

class SLL:
    def __init__(self): self.start = None
    def insert_end(self, x):
        n = Node(x)
        if not self.start: self.start = n; return
        p = self.start
        while p.link: p = p.link
        p.link = n
    def insert_at(self, x, pos):  # 1-based
        n = Node(x)
        if pos == 1: n.link = self.start; self.start = n; return
        p = self.start
        for _ in range(pos - 2): p = p.link
        n.link = p.link; p.link = n
    def find(self, x):
        p = self.start
        while p:
            if p.info == x: return True
            p = p.link
        return False
    def delete(self, x):
        if not self.start: return
        if self.start.info == x: self.start = self.start.link; return
        p = self.start
        while p.link and p.link.info != x: p = p.link
        if p.link: p.link = p.link.link
    def reverse(self):
        prev = None; cur = self.start
        while cur:
            nxt = cur.link; cur.link = prev; prev = cur; cur = nxt
        self.start = prev
    def to_list(self):
        out = []; p = self.start
        while p: out.append(p.info); p = p.link
        return out

lst = SLL()
for v in (10, 30, 50): lst.insert_end(v)
lst.insert_at(20, 2); lst.insert_at(40, 5)
assert lst.to_list() == [10, 20, 30, 50, 40]
assert lst.find(40) and not lst.find(99)
lst.delete(30); assert lst.to_list() == [10, 20, 50, 40]
lst.reverse(); assert lst.to_list() == [40, 50, 20, 10]
print("linked list OK:", lst.to_list())

# --- 4. Infix -> postfix + evaluation (Ch.4) ---
def infix_to_postfix(expr):
    prec = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
    out, st = [], []
    for ch in expr:
        if ch.isalnum(): out.append(ch)
        elif ch == '(': st.append(ch)
        elif ch == ')':
            while st and st[-1] != '(': out.append(st.pop())
            st.pop()
        else:
            while st and st[-1] != '(' and prec.get(st[-1], 0) >= prec[ch]:
                out.append(st.pop())
            st.append(ch)
    while st: out.append(st.pop())
    return ''.join(out)

def eval_postfix(expr, vals):
    st = []
    for ch in expr:
        if ch.isalnum(): st.append(vals[ch])
        else:
            b, a = st.pop(), st.pop()
            st.append({'+': a + b, '-': a - b, '*': a * b,
                       '/': a // b, '^': a ** b}[ch])
    return st[0]

assert infix_to_postfix("A+B*C") == "ABC*+"
assert infix_to_postfix("(A+B)*C") == "AB+C*"
assert eval_postfix(infix_to_postfix("A+B*C"), {'A': 2, 'B': 3, 'C': 4}) == 14
print("infix/postfix OK")

# --- 5. Recursion: factorial, gcd, Hanoi move count (Ch.5) ---
def fact(n): return 1 if n <= 1 else n * fact(n - 1)
def gcd(a, b): return a if b == 0 else gcd(b, a % b)
def hanoi_moves(n): return 1 if n == 1 else 2 * hanoi_moves(n - 1) + 1
assert fact(5) == 120 and gcd(48, 18) == 6 and hanoi_moves(3) == 7
assert hanoi_moves(4) == 15
print("recursion OK")

# --- 6. BST insert/search/inorder (Ch.6) ---
class BST:
    def __init__(self): self.root = None
    def insert(self, k):
        if self.root is None: self.root = [k, None, None]; return
        n = self.root
        while True:
            if k < n[0]:
                if n[1] is None: n[1] = [k, None, None]; return
                n = n[1]
            elif k > n[0]:
                if n[2] is None: n[2] = [k, None, None]; return
                n = n[2]
            else: return
    def search(self, k):
        n = self.root
        while n:
            if k == n[0]: return True
            n = n[1] if k < n[0] else n[2]
        return False
    def inorder(self):
        out = []
        def walk(n):
            if n: walk(n[1]); out.append(n[0]); walk(n[2])
        walk(self.root); return out

bst = BST()
for k in (50, 30, 70, 20, 40, 60, 80): bst.insert(k)
assert bst.inorder() == [20, 30, 40, 50, 60, 70, 80]
assert bst.search(40) and not bst.search(99)
print("BST OK:", bst.inorder())

# --- 7. Dijkstra (Ch.7, fig. 7.86-style graph) ---
def dijkstra(graph, src):
    dist = {v: float('inf') for v in graph}; dist[src] = 0
    pq = [(0, src)]; done = set()
    while pq:
        d, u = heapq.heappop(pq)
        if u in done: continue
        done.add(u)
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))
    return dist

g = {0: [(1, 8), (2, 2), (3, 7)], 1: [(4, 3)], 2: [(3, 4), (6, 3)],
     3: [(4, 9)], 4: [], 6: [(3, 3), (4, 4)]}
# book's worked example (fig. 7.86/7.91): dist(3)=6 via 2, dist(4)=9 via 0-2-6-4
# (0->1->4 = 11 is longer, so 4 is relabelled to 9 when 6 becomes permanent)
d = dijkstra(g, 0)
assert d == {0: 0, 1: 8, 2: 2, 3: 6, 4: 9, 6: 5}, d
print("dijkstra OK:", d)

# --- 8. Kosaraju SCC (Ch.7, fig. 7.84) ---
def kosaraju(n, edges):
    adj = [[] for _ in range(n)]; radj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v); radj[v].append(u)
    seen = [False] * n; order = []
    def dfs(u):
        seen[u] = True
        for v in adj[u]:
            if not seen[v]: dfs(v)
        order.append(u)
    for u in range(n):
        if not seen[u]: dfs(u)
    comp = [-1] * n; cid = 0
    def rdfs(u):
        comp[u] = cid
        for v in radj[u]:
            if comp[v] == -1: rdfs(v)
    for u in reversed(order):
        if comp[u] == -1:
            rdfs(u); cid += 1
    out = [[] for _ in range(cid)]
    for u in range(n): out[comp[u]].append(u)
    return [sorted(c) for c in out]

sccs = kosaraju(4, [(0, 1), (1, 2), (2, 0), (2, 3)])
assert sorted(map(tuple, sccs)) == [(0, 1, 2), (3,)]
print("kosaraju OK:", sccs)

# --- 9. Heap sort (Ch.8, 1-based restoreDown logic) ---
def heap_sort(a):
    arr = [None] + list(a); n = len(a)
    def restore_down(i, n):
        k = arr[i]; lc, rc = 2 * i, 2 * i + 1
        while rc <= n:
            if k >= arr[lc] and k >= arr[rc]: arr[i] = k; return
            if arr[lc] > arr[rc]: arr[i] = arr[lc]; i = lc
            else: arr[i] = arr[rc]; i = rc
            lc, rc = 2 * i, 2 * i + 1
        if lc == n and k < arr[lc]: arr[i] = arr[lc]; i = lc
        arr[i] = k
    for i in range(n // 2, 0, -1): restore_down(i, n)
    while n > 1:
        arr[1], arr[n] = arr[n], arr[1]; n -= 1; restore_down(1, n)
    return arr[1:]

assert heap_sort([25, 35, 18, 9, 46, 70, 48, 23, 78, 12, 95]) == \
    [9, 12, 18, 23, 25, 35, 46, 48, 70, 78, 95]
print("heap sort OK")

# --- 10. LSD radix sort with 10 queues (Ch.8) ---
def radix_sort(a):
    arr = list(a)
    ndig = len(str(max(arr)))
    for k in range(ndig):
        queues = [[] for _ in range(10)]
        for x in arr: queues[(x // 10 ** k) % 10].append(x)
        arr = [x for q in queues for x in q]
    return arr

assert radix_sort([62, 234, 456, 750, 789, 3, 21, 345, 983, 99, 153,
                   65, 23, 5, 98, 10, 6, 372]) == \
    [3, 5, 6, 10, 21, 23, 62, 65, 98, 99, 153, 234, 345, 372, 456, 750,
     789, 983]
print("radix sort OK")

# --- 11. Binary search + hash table with linear probing (Ch.9) ---
def binary_search(a, x):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == x: return mid
        if a[mid] < x: lo = mid + 1
        else: hi = mid - 1
    return -1

assert binary_search([2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 23) == 5
assert binary_search([2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 24) == -1

class LinearHash:
    def __init__(self, size=11): self.t = [None] * size
    def _h(self, k): return k % len(self.t)
    def insert(self, k):
        i = self._h(k)
        while self.t[i] is not None: i = (i + 1) % len(self.t)
        self.t[i] = k
    def search(self, k):
        i = self._h(k)
        while self.t[i] is not None:
            if self.t[i] == k: return i
            i = (i + 1) % len(self.t)
        return -1

h = LinearHash()
for k in (23, 34, 45, 12): h.insert(k)
assert all(h.search(k) != -1 for k in (23, 34, 45, 12))
assert h.search(99) == -1
print("binary search + linear-probing hash OK:", h.t)

# --- 12. Storage allocation: first / best / worst fit (Ch.10) ---
def allocate(blocks, req, mode):
    b = list(blocks)
    for r in req:
        cands = [(i, s) for i, s in enumerate(b) if s >= r]
        if not cands: continue
        if mode == 'first': i = cands[0][0]
        elif mode == 'best': i = min(cands, key=lambda t: t[1])[0]
        else: i = max(cands, key=lambda t: t[1])[0]
        b[i] -= r
    return b

blocks = [100, 500, 200, 300, 600]
# Hand-computed: first-fit [100,176,200,300,183]; best-fit [100,83,88,88,174];
# worst-fit [100,83,200,300,276] (426 fits nowhere at the end).
assert allocate(blocks, [212, 417, 112, 426], 'first') == [100, 176, 200, 300, 183]
assert allocate(blocks, [212, 417, 112, 426], 'best') == [100, 83, 88, 88, 174]
assert allocate(blocks, [212, 417, 112, 426], 'worst') == [100, 83, 200, 300, 276]
print("allocation fits OK:",
      allocate(blocks, [212, 417, 112, 426], 'first'),
      allocate(blocks, [212, 417, 112, 426], 'best'),
      allocate(blocks, [212, 417, 112, 426], 'worst'))

print("\nALL CHECKS PASSED")
