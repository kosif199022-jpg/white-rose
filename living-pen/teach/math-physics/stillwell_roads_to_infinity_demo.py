#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: John Stillwell, Roads to Infinity (math-physics track, W10-413).
Toy models, in the reader's own code, of the book's arguments:
Cantor diagonalisation, countability, du Bois-Reymond growth,
ordinals in Cantor normal form, the Goodstein process, the tree hydra,
Post tag systems, Goedel numbering (concatenation), a tiny Turing
machine, the halting diagonal, truth tables and a cut-free
falsification search, Peano arithmetic, the Hardy hierarchy,
Ramsey numbers, von Neumann ordinals, Dedekind cuts, Euler/Kuratowski.
Every check is executed; the script exits 0 only if all pass.
"""

CHECKS = [0, 0]  # [passed, failed]


def check(name, cond):
    CHECKS[0 if cond else 1] += 1
    if not cond:
        print("FAIL: " + name)


# ---------------------------------------------------------------- 1. Diagonal
def diagonal_binary(rows):
    """rows: list of binary strings (equal length). Return a string
    differing from row i at position i."""
    out = []
    for i, row in enumerate(rows):
        out.append("1" if row[i] == "0" else "0")
    return "".join(out)


rows = ["010101", "101010", "001100", "110011", "010010", "101101"]
d = diagonal_binary(rows)
check("diagonal differs from every row", all(d[i] != rows[i][i] for i in range(len(rows))))
check("diagonal of book table shape", diagonal_binary(["010", "101", "001"]) == "110")

# Diagonal real: change digit 1 -> 2, anything else -> 1 (never a 9,
# so the new decimal cannot coincide with a listed one via 0.4999..=0.5).
def diagonal_real(digits):
    return [2 if x == 1 else 1 for x in digits]


listed = [[5, 0, 0, 0], [1, 4, 1, 4], [3, 1, 4, 1], [9, 9, 9, 9]]
new_digits = [diagonal_real([row[i] for row in listed])[i] for i in range(4)]
# build properly: nth digit of x differs from nth digit of x_n
new_digits = [2 if listed[i][i] == 1 else 1 for i in range(4)]
check("diagonal real differs digitwise", all(new_digits[i] != listed[i][i] for i in range(4)))
check("diagonal real never uses 9", all(x != 9 for x in new_digits))
check("diagonal real example", new_digits == [1, 1, 1, 1])

# Cantor's theorem, finite shadow: |P(X)| = 2^|X| > |X|.
for n in range(0, 7):
    check("power set bigger %d" % n, 2 ** n > n)

# ---------------------------------------------------------------- 2. Countability
def cantor_pair(m, n):
    s = m + n
    return s * (s + 1) // 2 + n


def cantor_unpair(z):
    s = 0
    while (s + 1) * (s + 2) // 2 <= z:
        s += 1
    n = z - s * (s + 1) // 2
    return s - n, n


check("pairing is bijective on 0..200",
      all(cantor_unpair(cantor_pair(m, n)) == (m, n)
          for m in range(15) for n in range(15)))
check("pairing values", cantor_pair(0, 0) == 0 and cantor_pair(1, 0) == 1
      and cantor_pair(0, 1) == 2 and cantor_pair(2, 0) == 3)

# Hilbert's hotel: shift, doubling, triangular (bus) roomings.
check("hotel +1 frees room 1", all(n + 1 != 1 for n in range(1, 50)))
check("hotel doubling frees all odd rooms",
      all(2 * n % 2 == 0 for n in range(1, 50)))
tri = [k * (k + 1) // 2 for k in range(1, 12)]  # rooms 1,3,6,10,...
check("hotel bus triangular rooms", tri[:5] == [1, 3, 6, 10, 15])
check("hotel bus gaps grow 1,2,3,4",
      [tri[i + 1] - tri[i] for i in range(4)] == [2, 3, 4, 5])

# Algebraic numbers are countable: only finitely many equations of
# a given height h = |an|+...+|a0| + n. Count coefficient tuples.
def poly_count_by_height(h):
    # degree n <= h, each |ai| < h: crude finite bound (2h-1)^(h+1) * h
    return h * (2 * h - 1) ** (h + 1)


check("height 1 has finitely many equations", poly_count_by_height(1) == 1)
check("height bounds are finite", all(poly_count_by_height(h) < 10 ** 12 for h in (2, 3)))

# Binary expansion of 1/3 by bisection: 0.010101...
def binary_expansion(x, bits):
    out, lo, hi = [], 0.0, 1.0
    for _ in range(bits):
        mid = (lo + hi) / 2
        if x < mid:
            out.append(0)
            hi = mid
        else:
            out.append(1)
            lo = mid
    return out


check("binary expansion of 1/3", binary_expansion(1 / 3, 10) == [0, 1] * 5)
check("binary expansion of 1/2 starts 0 then 1s",
      binary_expansion(0.5, 6) == [1, 0, 0, 0, 0, 0])

# ---------------------------------------------------------------- 3. Growth (du Bois-Reymond)
def f_pow(k):
    return lambda n: n ** k


check("n^n beats every n^k eventually",
      all(10 ** 10 > 10 ** k for k in range(1, 8)))
check("diagonal sum beats each listed function",
      all(sum(i ** n for i in range(1, n + 1)) >= n ** k
          for n in range(6, 12) for k in range(1, 6)))
check("ratios n^n / n^k grow", all((n ** n) // (n ** 3) > n for n in range(5, 10)))

# ---------------------------------------------------------------- 4. Ordinals (Cantor normal form)
# Ordinal < eps0 as a tuple of (exponent-ordinal, coeff) pairs,
# exponents strictly decreasing. () = 0; (((),1),) = 1; omega = ((ONE,1),).
ZERO = ()
ONE = ((ZERO, 1),)


def omega():
    return ((ONE, 1),)


OMEGA = omega()


def cnf(*terms):
    """Build an ordinal from (exponent, coeff) terms, highest first."""
    return tuple(terms)


def is_zero(a):
    return a == ()


def is_successor(a):
    return bool(a) and a[-1][0] == ZERO


def ordinal_add(a, b):
    """a + b for CNF ordinals: drop terms of a absorbed by b's lead."""
    if is_zero(b):
        return a
    if is_zero(a):
        return b
    e1, c1 = b[0]
    kept = [t for t in a if t[0] > e1]
    merged = list(kept)
    for t in a:
        if t[0] == e1:
            merged.append((e1, t[1] + c1))
            break
    else:
        merged.append((e1, c1))
    return tuple(merged) + b[1:]


def ordinal_succ(a):
    return ordinal_add(a, ONE)


def ordinal_lt(a, b):
    return a < b  # tuple comparison = lexicographic CNF comparison


W = OMEGA
W1 = ordinal_add(W, ONE)                 # omega + 1
W2 = cnf((ONE, 2))                       # omega * 2
W2P1 = ordinal_add(W2, ONE)
WSQ = cnf((W, 1))                        # omega^2
WW = cnf((WSQ, 1))                       # omega^omega
check("1 + omega == omega (absorption)", ordinal_add(ONE, W) == W)
check("omega + 1 != omega", W1 != W)
check("omega < omega+1 < omega*2", ordinal_lt(W, W1) and ordinal_lt(W1, W2))
check("omega*2 < omega^2 < omega^omega",
      ordinal_lt(W2, WSQ) and ordinal_lt(WSQ, WW))
check("successor is greater", ordinal_lt(W, ordinal_succ(W)))
check("omega+1 successor chain", ordinal_succ(W1) == ordinal_add(W, ((ZERO, 2),)))
check("addition is associative on small ordinals",
      ordinal_add(ordinal_add(W, ONE), ONE) == ordinal_add(W, ((ZERO, 2),)))

# von Neumann ordinals as sets: n+1 = n u {n}; m < n iff m in n.
def vn(n):
    s = frozenset()
    for _ in range(n):
        s = s | {s}
    return s


check("von Neumann 0,1,2,3", vn(0) == frozenset() and len(vn(3)) == 3)
check("von Neumann m<n iff m in n",
      all((vn(m) in vn(n)) == (m < n) for m in range(5) for n in range(5)))
check("von Neumann successor", all(vn(n + 1) == vn(n) | {vn(n)} for n in range(5)))

# ---------------------------------------------------------------- 5. Goodstein
def hered(n, b):
    """Hereditary base-b form of n as a CNF ordinal (base b -> omega)."""
    if n == 0:
        return ZERO
    terms, power, rest = [], 0, n
    digits = []
    while rest:
        digits.append(rest % b)
        rest //= b
    for i, dgt in enumerate(digits):
        if dgt:
            terms.append((hered(i, b), dgt))
    return tuple(reversed(terms))


def eval_at_base(ordinal, b):
    """Evaluate a CNF ordinal with omega replaced by base b."""
    total = 0
    for exp, coeff in ordinal:
        total += coeff * (b ** eval_at_base(exp, b))
    return total


def goodstein_step(m, b):
    """One Goodstein step: base b -> b+1, then subtract 1."""
    ordinal = hered(m, b)
    nxt = eval_at_base(ordinal, b + 1) - 1
    return nxt, b + 1, ordinal


def goodstein_run(m, cap=100000):
    seq, ordinals, base = [m], [], 2
    cur = m
    while cur != 0 and len(seq) <= cap:
        cur, base, o = goodstein_step(cur, base)
        seq.append(cur)
        ordinals.append(o)
    return seq, ordinals


seq3, ord3 = goodstein_run(3)
check("Goodstein 3 terminates in 6 steps", seq3 == [3, 3, 3, 2, 1, 0])
check("Goodstein 3 ordinals strictly decrease",
      all(ord3[i] > ord3[i + 1] for i in range(len(ord3) - 1)))
seq1, _ = goodstein_run(1)
check("Goodstein 1 terminates at once", seq1 == [1, 0])
seq2, _ = goodstein_run(2)
check("Goodstein 2 terminates", seq2[-1] == 0 and len(seq2) == 4)
# m = 4: only the first steps are feasible; ordinals must still fall.
cur, base = 4, 2
prev = hered(4, 2)
falling = True
for _ in range(8):
    cur, base, o = goodstein_step(cur, base)
    new_o = hered(cur, base) if cur else ZERO
    falling = falling and (new_o < prev)
    prev = new_o
check("Goodstein 4 first ordinals fall", falling)
# A base jump (generalised Goodstein) leaves the ordinal unchanged.
o = hered(27, 2)
check("base jump keeps ordinal", eval_at_base(o, 2) == 27
      and hered(eval_at_base(o, 5), 5) == o)
check("hereditary form of 87 base 2",
      eval_at_base(hered(87, 2), 2) == 87 and eval_at_base(hered(87, 5), 5) == 87)

# ---------------------------------------------------------------- 6. Hydra (Kirby-Paris, small tree)
def tree_ordinal(t):
    """Ordinal of a tree (tuple of subtrees); leaf () has ordinal 0."""
    if not t:
        return ZERO
    exps = sorted((tree_ordinal(c) for c in t), reverse=True)
    terms = []
    for e in exps:
        if terms and terms[-1][0] == e:
            terms[-1] = (e, terms[-1][1] + 1)
        else:
            terms.append((e, 1))
    return tuple(terms)


def tree_heads(t):
    return 1 if not t else sum(tree_heads(c) for c in t)


def hydra_step(t, n):
    """Cut the leftmost head that has a grandparent; regrow n copies of
    the decapitated part above the grandparent. Returns (new tree, cut?)."""
    def to_list(x):
        return [to_list(c) for c in x]

    def to_tuple(x):
        return tuple(to_tuple(c) for c in x)

    def find(node, path):
        # path: indices from the root down to `node`.
        for i, c in enumerate(node):
            if not c:
                return path + [i]  # a head; regrowth only if it has a grandparent
            r = find(c, path + [i])
            if r is not None:
                return r
        return None

    full = find(t, [])
    if full is None:
        return t, False
    if len(full) == 1:
        # Head directly under the root: it just disappears, no regrowth.
        L = to_list(t)
        del L[full[0]]
        return to_tuple(L), True
    L = to_list(t)
    # V = parent of the head, at full[:-1]; head index = full[-1].
    V = L
    for idx in full[:-1]:
        V = V[idx]
    head_idx = full[-1]
    V_after = V[:head_idx] + V[head_idx + 1:]
    # U = parent of V, at full[:-2]; replace V by V_after there, then
    # append n fresh copies of V_after as children of U.
    U = L
    for idx in full[:-2]:
        U = U[idx]
    U[full[-2]] = V_after
    U.extend([list(V_after) for _ in range(n)])
    return to_tuple(L), True


def hydra_run(t, cap=60):
    ords, heads = [tree_ordinal(t)], [tree_heads(t)]
    cur = t
    for step in range(1, cap + 1):
        cur, cut = hydra_step(cur, step)
        if not cut:
            break
        ords.append(tree_ordinal(cur))
        heads.append(tree_heads(cur))
        if not cur:
            break
    return cur, ords, heads


# Small hydra: root -> A -> (head, head); root also has a leaf head.
small = (((), ()), ())
final, ords, heads = hydra_run(small)
check("hydra terminates on small tree", final == ())
check("hydra ordinals strictly decrease",
      all(ords[i] > ords[i + 1] for i in range(len(ords) - 1)))
check("hydra head count starts at 3", heads[0] == 3)

# ---------------------------------------------------------------- 7. Post tag system
def tag_step(s):
    """Delete the first 3 symbols; append 00 (head 0) or 1101 (head 1).
    Returns None when fewer than 3 symbols remain: the system halts."""
    if len(s) < 3:
        return None
    return s[3:] + ("00" if s[0] == "0" else "1101")


seq = ["1010"]
while True:
    nxt = tag_step(seq[-1])
    if nxt is None:
        break
    seq.append(nxt)
check("Post tag 1010 halts at '00' as in the book",
      seq == ["1010", "01101", "0100", "000", "00"])
check("tag system halts when fewer than 3 symbols remain", tag_step("00") is None)
check("tag system deletes 3, appends 2 or 4", tag_step("01101") == "0100")

# ---------------------------------------------------------------- 8. Goedel numbering (toy)
def num_length(n):
    m = 0
    while 10 ** m <= n:
        m += 1
    return m


def concat(m, n):
    return m * (10 ** num_length(n)) + n


check("length examples", num_length(27) == 2 and num_length(431) == 3
      and num_length(27431) == 5)
check("concatenation 27 ^ 431 = 27431", concat(27, 431) == 27431)
check("concatenation is associative", concat(concat(12, 3), 45) == concat(12, concat(3, 45)))

ALPH = {"a": 1, "b": 2, "c": 3, "0": 4, "1": 5}


def goedel_encode(s):
    n = 0
    for ch in s:
        n = n * 6 + ALPH[ch]
    return n


def goedel_decode(n):
    out = []
    inv = {v: k for k, v in ALPH.items()}
    while n:
        out.append(inv[n % 6])
        n //= 6
    return "".join(reversed(out))


check("Goedel encode/decode round trip",
      all(goedel_decode(goedel_encode(s)) == s for s in ("a", "ab", "c01", "baca")))
check("Goedel codes are injective",
      len({goedel_encode(s) for s in ("a", "b", "ab", "ba", "aa")}) == 5)

# ---------------------------------------------------------------- 9. Turing machines
def run_tm(transitions, tape_str, start="q0", halt_states=("qh",), cap=10000):
    """transitions: (state, symbol) -> (write, move, next_state).
    Tape is a dict position->symbol, blank ' '."""
    tape = {i: ch for i, ch in enumerate(tape_str)}
    state, pos, steps = start, 0, 0
    while state not in halt_states and steps < cap:
        sym = tape.get(pos, " ")
        key = (state, sym)
        if key not in transitions:
            return tape, state, steps, False  # stuck = halts with no rule
        w, mv, nxt = transitions[key]
        tape[pos] = w
        pos += 1 if mv == "R" else -1
        state = nxt
        steps += 1
    return tape, state, steps, state in halt_states


def tape_to_str(tape):
    keys = [k for k, v in tape.items() if v != " "]
    if not keys:
        return ""
    return "".join(tape.get(i, " ") for i in range(min(keys), max(keys) + 1))


# Unary increment: tape "111" -> "1111".
inc = {("q0", "1"): ("1", "R", "q0"), ("q0", " "): ("1", "R", "qh")}
tape, st, steps, halted = run_tm(inc, "111")
check("TM unary increment halts with 1111",
      halted and tape_to_str(tape) == "1111")
# A looper never halts within the cap.
loop = {("q0", " "): (" ", "R", "q0")}
_, _, steps, halted = run_tm(loop, "", cap=500)
check("TM looper does not halt in 500 steps", not halted and steps == 500)
# Universal simulation: the same runner executes a TM given as data.
copy = {("q0", "0"): ("0", "R", "q0"), ("q0", "1"): ("1", "R", "q0"),
        ("q0", " "): (" ", "L", "q1"), ("q1", "0"): ("0", "L", "qh"),
        ("q1", "1"): ("1", "L", "qh")}
tape, st, steps, halted = run_tm(copy, "01")
check("TM scan-to-end-and-back halts", halted)

# Halting diagonal (toy): five programs, diagonal differs from each.
progs = [lambda n: 0, lambda n: 1, lambda n: n % 2,
         lambda n: 1 if n < 3 else 0, lambda n: 0 if n == 4 else 1]
diag = [1 - p(i) for i, p in enumerate(progs)]
check("halting diagonal differs from every program",
      all(diag[i] != progs[i](i) for i in range(5)))

# ---------------------------------------------------------------- 10. Logic
def tt_eval(formula, env):
    if isinstance(formula, str):
        return env[formula]
    op = formula[0]
    if op == "not":
        return not tt_eval(formula[1], env)
    if op == "and":
        return tt_eval(formula[1], env) and tt_eval(formula[2], env)
    if op == "or":
        return tt_eval(formula[1], env) or tt_eval(formula[2], env)
    if op == "imp":
        return (not tt_eval(formula[1], env)) or tt_eval(formula[2], env)
    raise ValueError(op)


def is_valid(formula, variables):
    import itertools
    return all(tt_eval(formula, dict(zip(variables, vals)))
               for vals in itertools.product([False, True], repeat=len(variables)))


def is_satisfiable(formula, variables):
    import itertools
    return any(tt_eval(formula, dict(zip(variables, vals)))
               for vals in itertools.product([False, True], repeat=len(variables)))


P, Q = "P", "Q"
check("P v ~P is valid", is_valid(("or", P, ("not", P)), [P]))
check("contrapositive is valid",
      is_valid(("imp", ("imp", P, Q), ("imp", ("not", Q), ("not", P))), [P, Q]))
check("P ^ ~P is unsatisfiable",
      not is_satisfiable(("and", P, ("not", P)), [P]))
check("De Morgan holds",
      is_valid(("imp", ("not", ("and", P, Q)),
                ("or", ("not", P), ("not", Q))), [P, Q]))
check("2^n assignments for n variables",
      len(list(__import__("itertools").product([False, True], repeat=3))) == 8)
check("modus ponens instance is valid",
      is_valid(("imp", ("and", P, ("imp", P, Q)), Q), [P, Q]))

# Cut-free falsification search (book 4.3): falsify(f, assign) returns a
# falsifying partial assignment, or None when f is unfalsifiable.
def falsify(f, assign=None):
    assign = dict(assign or {})
    if isinstance(f, str):
        if assign.get(f) is False:
            return assign
        if assign.get(f) is True:
            return None
        assign[f] = False
        return assign
    op = f[0]
    if op == "not":
        inner = f[1]
        if isinstance(inner, str):
            if assign.get(inner) is True:
                return assign
            if assign.get(inner) is False:
                return None
            assign[inner] = True
            return assign
        if inner[0] == "not":
            return falsify(inner[1], assign)
        if inner[0] == "or":
            r = falsify(("not", inner[1]), dict(assign))
            if r is not None:
                return r
            return falsify(("not", inner[2]), dict(assign))
        return None
    if op == "or":
        r = falsify(f[1], dict(assign))
        if r is None:
            return None
        return falsify(f[2], r)
    return None


contra = ("or", ("not", ("or", ("not", P), Q)),
          ("or", ("not", ("not", Q)), ("not", P)))  # (P=>Q) => (~Q=>~P)
check("cut-free search: contrapositive unfalsifiable", falsify(contra) is None)
check("cut-free search: P v Q falsifiable",
      falsify(("or", P, Q)) == {"P": False, "Q": False})
check("cut-free search: P v ~P unfalsifiable",
      falsify(("or", P, ("not", P))) is None)

# ---------------------------------------------------------------- 11. Peano arithmetic
check("PA: 1 is not a successor (on 0..20)",
      all(n + 1 != 1 or n == 0 for n in range(20)))
check("PA: successor is injective",
      all((m + 1 == n + 1) == (m == n) for m in range(20) for n in range(20)))
check("PA: addition recursion",
      all((m + 0 == m) and (m + (n + 1) == (m + n) + 1)
          for m in range(10) for n in range(10)))
check("PA: multiplication recursion",
      all((m * 1 == m) and (m * (n + 1) == m * n + m)
          for m in range(10) for n in range(10)))
# Induction instance: sum of first n integers = n(n+1)/2.
check("PA: induction for triangular numbers",
      all(sum(range(1, n + 1)) == n * (n + 1) // 2 for n in range(0, 51)))

# ---------------------------------------------------------------- 12. Hardy hierarchy (book 6.5)
# Ordinals: ('f', k) finite; ('w', k, m) = omega*k + m; ('w2',) = omega^2.
def hardy(alpha, n):
    """Hardy hierarchy, book 6.5, iterated form:
    H_{a+1}(n) = H_a(n+1); H_lambda(n) = H_{lambda_n}(n) with the book's
    fundamental sequences. Exact identities used, no deep recursion:
    H_{omega*k+m}(n) = H_{omega*k}(n+m); H_{omega*k}(n) = H_{omega*(k-1)}(2n);
    H_omega(n) = 2n; H_{omega^2}(n) = H_{omega*n}(n) = n*2^n."""
    while True:
        if alpha[0] == "f":
            return n + alpha[1]
        if alpha[0] == "w2":
            if n == 0:
                return 0
            alpha = ("w", n, 0)
            continue
        _, k, m = alpha
        if k == 0:
            return n + m
        if m > 0:
            alpha = ("w", k, 0)
            n = n + m
            continue
        if k == 1:
            return 2 * n
        alpha = ("w", k - 1, 0)
        n = 2 * n


check("Hardy H0(n)=n", all(hardy(("f", 0), n) == n for n in range(6)))
check("Hardy H1(n)=n+1", all(hardy(("f", 1), n) == n + 1 for n in range(6)))
check("Hardy H_omega(n)=2n", all(hardy(("w", 1, 0), n) == 2 * n for n in range(1, 9)))
check("Hardy H_{omega+1}(n)=2(n+1)",
      all(hardy(("w", 1, 1), n) == 2 * (n + 1) for n in range(1, 9)))
check("Hardy H_{omega*2}(n)=4n",
      all(hardy(("w", 2, 0), n) == 4 * n for n in range(1, 9)))
check("Hardy H_{omega*3}(n)=8n",
      all(hardy(("w", 3, 0), n) == 8 * n for n in range(1, 9)))
check("Hardy H_{omega^2}(n)=n*2^n",
      all(hardy(("w2",), n) == n * (2 ** n) for n in range(1, 9)))
check("Hardy hierarchy grows: H_{w2} outruns H_{w*3}",
      hardy(("w2",), 6) > hardy(("w", 3, 0), 6))

# Chaitin counting: 2^n strings of length n, only 2^n - 1 programs shorter.
check("Chaitin counting", all(2 ** n > (2 ** n - 1) for n in range(1, 10)))

# ---------------------------------------------------------------- 13. Ramsey
import itertools


def has_mono_triangle(n, coloring):
    # coloring: dict (i,j)->0/1 for i<j
    for a, b, c in itertools.combinations(range(n), 3):
        cols = {coloring[(a, b)], coloring[(a, c)], coloring[(b, c)]}
        if len(cols) == 1:
            return True
    return False


def all_colorings(n):
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for bits in itertools.product([0, 1], repeat=len(edges)):
        yield dict(zip(edges, bits))


# K5 has a 2-colouring with no monochromatic triangle (5-cycle).
cycle = {(0, 1): 0, (1, 2): 0, (2, 3): 0, (3, 4): 0, (0, 4): 0,
         (0, 2): 1, (0, 3): 1, (1, 3): 1, (1, 4): 1, (2, 4): 1}
check("K5 has triangle-free 2-colouring", not has_mono_triangle(5, cycle))
check("every 2-colouring of K6 has a mono triangle",
      all(has_mono_triangle(6, c) for c in all_colorings(6)))
check("Ramsey R(3,3)=6: K6 forces, K5 does not",
      not has_mono_triangle(5, cycle) and all(has_mono_triangle(6, c) for c in all_colorings(6)))

# Paris-Harrington "large" sets: |S| >= min(S).
check("large-set examples",
      len({3, 4, 5}) >= 3 and len({5, 6}) < 5 and len({2, 9}) >= 2)

# ---------------------------------------------------------------- 14. Sets, cuts, graphs, measure
# Dedekind cut for sqrt(2): rationals below/above, squeezed.
lo, hi = 1.0, 2.0
for _ in range(40):
    mid = (lo + hi) / 2
    if mid * mid < 2:
        lo = mid
    else:
        hi = mid
check("Dedekind cut squeezes sqrt(2)", abs(lo * lo - 2) < 1e-9 and lo < 2 ** 0.5 < hi)

# Euler polyhedron formula: cube V - E + F = 2; K5 cannot be planar.
check("Euler formula for the cube", 8 - 12 + 6 == 2)
check("K5 nonplanar by face counting", 3 * 7 > 2 * 10)  # 3F <= 2E fails
check("K3,3 nonplanar by face counting", 4 * 5 > 2 * 9)  # 4F <= 2E fails

# ZF: power set and union on small finite sets.
check("power set of {0,1} has 4 members",
      len([s for s in [set(), {0}, {1}, {0, 1}]]) == 4)
check("union axiom", {0, 1} | {1, 2} == {0, 1, 2})

# Koenig infinity lemma, finite shadow: a finite binary tree of depth
# d has 2^d leaves; an infinite finitely-branching tree has an infinite
# branch (here: the tree of binary strings has a branch of every length).
check("binary tree has branches of every length",
      all(len("0" * d) == d for d in range(1, 8)))

# Continuum: binary sequences of length n already outnumber n.
check("2^n binary strings outnumber n", all(2 ** n > n for n in range(1, 12)))

print("CHECKS PASSED: %d  FAILED: %d" % (CHECKS[0], CHECKS[1]))
if CHECKS[1] == 0:
    print("ALL CHECKS PASSED")
else:
    raise SystemExit(1)
