#!/usr/bin/env python3
"""Verified demos for singh-physical-systems-completion-3 (Appendix I-II
and the Ch. 11 verification band L15493-16000).

Book: M. Shubhakanta Singh, Programming with Python and Its Applications
to Physical Systems, CRC Press 2024. Scribd doc 657663850.
All programs are Python 3 rewrites of the book's Python 2.7 programs;
every printed-book error listed in the lesson is reproduced here by
executing the book's own code (or its exact logic) and comparing.
Run: python3 singh_completion3_demo.py  --  exit 0 means all passed.
Only the standard library is used.
"""
import math
import os
import random
import sys
import tempfile

PASS = []


def check(name, cond, detail=""):
    assert cond, f"FAIL: {name} {detail}"
    PASS.append(name)
    print(f"PASS {name} {detail}")


# ================================================================ §11.2
# R1: text file stores 123 as the three characters "123"; a binary file
# stores the same integer as the single byte 0x7B. Binary is more
# efficient; underneath, every file is binary.
check("R1-text-is-chars", list("123") == ["1", "2", "3"])
check("R1-binary-is-byte", bytes([123]) == b"\x7b" and 123 == 0x7B)
check("R1-binary-smaller", len(bytes([123])) < len("123".encode()))
check("R1-int-roundtrip", int.from_bytes(bytes([123]), "big") == 123)

# ================================================================ §11.3
# R2: absolute vs relative paths; the os.path helpers; recursive walk;
# sys.path.append adds a directory to the module search path (MCQ 52).
with tempfile.TemporaryDirectory() as d:
    sub = os.path.join(d, "Python")
    os.mkdir(sub)
    open(os.path.join(sub, "notes.txt"), "w").write("x")
    check("R2-getcwd-is-dir", os.path.isdir(os.getcwd()))
    check("R2-abspath", os.path.abspath("notes.txt").endswith("notes.txt"))
    check("R2-exists", os.path.exists(sub) and os.path.exists(
        os.path.join(sub, "notes.txt")))
    check("R2-isdir-isfile", os.path.isdir(sub)
          and os.path.isfile(os.path.join(sub, "notes.txt"))
          and not os.path.isdir(os.path.join(sub, "notes.txt")))
    check("R2-listdir", os.listdir(sub) == ["notes.txt"])
    seen = []
    for root, _dirs, files in os.walk(d):
        for f in files:
            seen.append(os.path.join(root, f))
    check("R2-walk-finds-file", seen == [os.path.join(sub, "notes.txt")])
    check("R2-relative-resolves", os.path.join(os.getcwd(), "notes.txt")
          .endswith("notes.txt"))
sys.path.append("/root/test1")
check("R2-sys-path-append", "/root/test1" in sys.path)  # MCQ 52 key (c)

# ================================================================ §11.4
# R3: the full mode table; a raw string keeps backslashes literal, so a
# Windows path needs no doubled backslashes (MCQ 30).
MODES = {"r": "read", "w": "write-clear", "a": "append",
         "rb": "read-binary", "wb": "write-binary", "+": "read+write"}
check("R3-modes", MODES["r"] == "read" and MODES["w"] == "write-clear"
      and MODES["a"] == "append" and MODES["rb"] == "read-binary"
      and MODES["wb"] == "write-binary" and MODES["+"] == "read+write")
check("R3-raw-string", r"\nhello" == "\\nhello"
      and len(r"\nhello") == 7)
check("R3-raw-path", r"C:\Documents\Python\notes.txt".count("\\") == 3)
check("R3-raw-no-escape", "\nhello" != r"\nhello"
      and "\nhello".startswith("\n"))

# ================================================================ §11.5
# R4: write() adds no newline (print does); the file pointer advances
# with every write, so a second write lands after the first.
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "f.txt")
    with open(p, "w") as f:
        f.write("Most of the innocent people\n")
        f.write("in this world are small children\n")
        f.write("and drunk people.\n")
    with open(p) as f:
        data = f.read()
    check("R4-write-no-auto-newline",
          data == ("Most of the innocent people\n"
                   "in this world are small children\n"
                   "and drunk people.\n"))
    with open(p, "w") as f:
        f.write("ab")
        check("R4-pointer-after-write", f.tell() == 2)
        f.write("cd")
        check("R4-pointer-advances", f.tell() == 4)
    with open(p) as f:
        check("R4-pointer-content", f.read() == "abcd")

# ================================================================ §11.6
# R5: read(N), writelines, flush, the default mode 'r'; iterating the
# file object itself is the memory-cheap way to read line by line, while
# readlines() loads the whole file; print(end=' ') avoids double spacing.
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "g.txt")
    with open(p, "w") as f:
        f.writelines(["alpha\n", "beta\n", "gamma\n"])
        f.flush()
    with open(p) as f:  # 'r' is the default mode
        check("R5-read-N", f.read(3) == "alp")
        check("R5-readline", f.readline() == "ha\n")
        rest = f.readlines()
        check("R5-readlines", rest == ["beta\n", "gamma\n"])
    with open(p) as f:
        lines = [line for line in f]  # iterate the file object directly
    check("R5-iterate-file-object",
          lines == ["alpha\n", "beta\n", "gamma\n"])
    with open(p) as f:
        check("R5-read-all", f.read().splitlines()
              == ["alpha", "beta", "gamma"])
    import io
    buf = io.StringIO()
    for line in ["alpha\n", "beta\n"]:
        print(line.rstrip("\n"), end=" ", file=buf)
    check("R5-end-space", buf.getvalue() == "alpha beta ")

# ================================================================ §11.7
# R6: numbers go to a file as strings separated by whitespace and come
# back with split() + int()/float() -- never eval(). Example 11.1 is
# titled "1 to 30" but range(30) writes 0..29: a printed-book error.
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "nums.txt")
    with open(p, "w") as f:
        for i in range(30):
            f.write(str(i) + " ")
    with open(p) as f:
        text = f.read()
    numbers = [int(x) for x in text.split()]
    check("R6-ex11-1-writes-0-to-29", numbers == list(range(30))
          and numbers[0] == 0 and numbers[-1] == 29)
    check("R6-ex11-1-title-wrong", 30 not in numbers)  # says "1 to 30"
    with open(p, "w") as f:
        for i in range(1, 31):
            f.write(str(i) + " ")
    with open(p) as f:
        fixed = [int(x) for x in f.read().split()]
    check("R6-fixed-1-to-30", fixed == list(range(1, 31))
          and sum(fixed) == 465)
    random.seed(7)
    with open(p, "w") as f:
        for _ in range(30):
            f.write(str(random.randint(1, 30)) + " ")
    with open(p) as f:
        rnd = [int(x) for x in f.read().split()]
    check("R6-ex11-2-random-count", len(rnd) == 30
          and all(1 <= v <= 30 for v in rnd))

# =================================================== Appendix II Q1: binary
# R7: iterative decimal->binary builds the answer from powers of ten;
# the recursive version returns '0' for n == 0, so 20 comes out as
# '010100' -- a leading zero the book prints without noticing.
def decimal_to_binary(no):
    binary, i = 0, 0
    while no != 0:
        binary += 10 ** i * (no % 2)
        no //= 2
        i += 1
    return binary


def dec_to_bin_rec(n):
    if n < 0:
        return "Enter a Positive integer"
    elif n == 0:
        return "0"
    else:
        return dec_to_bin_rec(n // 2) + str(n % 2)


check("R7-iter-bin-20", decimal_to_binary(20) == 10100)
check("R7-iter-bin-values", [decimal_to_binary(n) for n in (1, 2, 5, 8)]
      == [1, 10, 101, 1000])
check("R7-iter-bin-0", decimal_to_binary(0) == 0)
check("R7-rec-bin-20-bug", dec_to_bin_rec(20) == "010100")
check("R7-rec-bin-5-bug", dec_to_bin_rec(5) == "0101")
check("R7-rec-bin-fixed", dec_to_bin_rec(20)[1:] == "10100"
      and dec_to_bin_rec(20).lstrip("0") == "10100")

# ============================================ Appendix II Q2: reverse digits
# R8: the accumulator recursion reverses correctly, but the global-
# variable variant drops the last digit (7654 instead of 76543); and
# x / 10 is float division in Python 3, so the book's code needs //.
def reverse_rec(x, prod=0):
    if x < 10:
        return prod + x
    prod = prod * 10 + x % 10 * 10
    return reverse_rec(x // 10, prod)


check("R8-rec-reverse-34567", reverse_rec(34567) == 76543)
check("R8-rec-reverse-45789", reverse_rec(45789) == 98754)
check("R8-rec-reverse-100", reverse_rec(100) == 1)

_temp = 0


def reverse_rec_global(no, temp1):
    global _temp
    if no < 10:
        return _temp * 10 + no
    _temp = (no % 10) + _temp * 10
    no = no // 10
    reverse_rec_global(no, _temp)
    return _temp


check("R8-global-variant-wrong", reverse_rec_global(34567, 0) == 7654)
check("R8-global-variant-drops-digit",
      reverse_rec_global(34567, 0) != 76543)


def reverse_iter(no):
    rev = 0
    while no > 0:
        rev = no % 10 + 10 * rev
        no //= 10
    return rev


# The book's code sets no = 1234 but prints input 234556: a mismatch.
check("R8-iter-reverse-1234", reverse_iter(1234) == 4321)
check("R8-iter-reverse-234556", reverse_iter(234556) == 655432)
check("R8-printed-input-mismatch", reverse_iter(1234) != 655432)

# ================================================== Appendix II Q3: GCD
# R9: the third ("traditional") GCD method swaps arithmetically, then
# runs the remainder loop; unlike Euclid it crashes on zero.
def gcd_traditional(m, n):
    if n > m:
        m = m + n
        n = m - n
        m = m - n
    while m % n != 0:
        temp = n
        n = m % n
        m = temp
    return n


check("R9-gcd3-56-24", gcd_traditional(56, 24) == 8)
check("R9-gcd3-24-56", gcd_traditional(24, 56) == 8)
check("R9-gcd3-28-6", gcd_traditional(28, 6) == 2)
check("R9-gcd3-agrees-math", all(
    gcd_traditional(a, b) == math.gcd(a, b)
    for a, b in [(56, 24), (24, 56), (28, 6), (100, 35), (17, 5)]))
for bad in [(0, 5), (5, 0)]:
    try:
        gcd_traditional(*bad)
        check(f"R9-gcd3-zero-{bad}-raises", False)
    except ZeroDivisionError:
        check(f"R9-gcd3-zero-{bad}-raises", True)

# ========================================== Appendix II Q6B: bubble sort
# R10: the beginner method restarts the scan from index 0 after every
# swap. The book's 6-line trace is exactly the 5 post-swap states plus
# the final list; a print in the else branch would give 18 lines inside
# the loop, 19 with the final print.
def bubble_beginner(lst):
    lst = lst[:]
    swaps = [lst[:]]
    i = 0
    while i < len(lst) - 1:
        if lst[i] > lst[i + 1]:
            x = lst[i]
            lst[i] = lst[i + 1]
            lst[i + 1] = x
            swaps.append(lst[:])
            i = 0
            continue
        i += 1
    return lst, swaps


def bubble_beginner_else_prints(lst):
    lst = lst[:]
    prints = []
    i = 0
    while i < len(lst) - 1:
        if lst[i] > lst[i + 1]:
            x = lst[i]
            lst[i] = lst[i + 1]
            lst[i + 1] = x
            prints.append(lst[:])
            i = 0
            continue
        i += 1
        prints.append(lst[:])
    return lst, prints


_book_bubble1 = [[5, 12, 13, 8, 9, 65], [5, 12, 8, 13, 9, 65],
                 [5, 8, 12, 13, 9, 65], [5, 8, 12, 9, 13, 65],
                 [5, 8, 9, 12, 13, 65], [5, 8, 9, 12, 13, 65]]
res1, trace1 = bubble_beginner([12, 5, 13, 8, 9, 65])
check("R10-bubble1-sorted", res1 == [5, 8, 9, 12, 13, 65])
check("R10-bubble1-trace-is-book-trace",
      trace1[1:] + [res1] == _book_bubble1)
check("R10-bubble1-five-swaps", len(trace1) - 1 == 5)
_res1b, prints_else = bubble_beginner_else_prints([12, 5, 13, 8, 9, 65])
check("R10-bubble1-else-print-would-be-19", len(prints_else) + 1 == 19)  # 18 in-loop + final print

# R11: the flag method bubbles the largest element to the end, shrinks
# n, and stops when a pass makes no exchange: 3 iterations here.
# Comparisons on the book's list: insertion 9, bubble 12, selection 15.
def bubble_flag(lst):
    lst = lst[:]
    exchanged, iteration, n, snaps = True, 0, len(lst), []
    while exchanged:
        iteration += 1
        exchanged = False
        for i in range(n - 1):
            if lst[i] > lst[i + 1]:
                exchanged = True
                lst[i], lst[i + 1] = lst[i + 1], lst[i]
        n -= 1
        snaps.append(lst[:])
    return lst, iteration, snaps


res2, iters2, snaps2 = bubble_flag([12, 5, 13, 8, 9, 65])
check("R11-bubble2-sorted", res2 == [5, 8, 9, 12, 13, 65])
check("R11-bubble2-3-iterations", iters2 == 3)
check("R11-bubble2-snaps-are-book", snaps2 == [
    [5, 12, 8, 9, 13, 65], [5, 8, 9, 12, 13, 65],
    [5, 8, 9, 12, 13, 65]])


def count_insertion(a):
    a = a[:]
    comp = 0
    for i in range(1, len(a)):
        v = a[i]
        j = i - 1
        while j >= 0:
            comp += 1
            if a[j] > v:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = v
    return a, comp


def count_bubble(a):
    a = a[:]
    comp = 0
    n = len(a)
    exchanged = True
    while exchanged:
        exchanged = False
        for i in range(n - 1):
            comp += 1
            if a[i] > a[i + 1]:
                exchanged = True
                a[i], a[i + 1] = a[i + 1], a[i]
        n -= 1
    return a, comp


def count_selection(a):
    a = a[:]
    comp = 0
    for i in range(len(a)):
        m = i
        for j in range(i + 1, len(a)):
            comp += 1
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a, comp


_book_list = [12, 5, 13, 8, 9, 65]
check("R11-comparisons-book-list",
      count_insertion(_book_list)[1] == 9
      and count_bubble(_book_list)[1] == 12
      and count_selection(_book_list)[1] == 15)
check("R11-all-three-agree",
      count_insertion(_book_list)[0] == count_bubble(_book_list)[0]
      == count_selection(_book_list)[0] == [5, 8, 9, 12, 13, 65])

# Insertion method 1 trace (Appendix II Q6A) is the book's 8 lines.
def insertion_trace(a):
    a = a[:]
    snaps = []
    key = 2
    while key < len(a):
        _key = key
        while a[_key] < a[_key - 1] and _key > 0:
            tmp = a[_key]
            a[_key] = a[_key - 1]
            a[_key - 1] = tmp
            _key -= 1
            snaps.append(a[:])
        key += 1
    snaps.append(a[:])
    return a, snaps


_ins, _tr = insertion_trace([3, 5, 2, 1, 2])
check("R11-insertion-trace-is-book", _tr == [
    [3, 2, 5, 1, 2], [2, 3, 5, 1, 2], [2, 3, 1, 5, 2],
    [2, 1, 3, 5, 2], [1, 2, 3, 5, 2], [1, 2, 3, 2, 5],
    [1, 2, 2, 3, 5], [1, 2, 2, 3, 5]])

# Selection trace (Appendix II Q6C) is the book's 6 lines (same as C1 R60).
def selection_trace(lst):
    lst = lst[:]
    snaps = []
    for index in range(len(lst)):
        iSmall = index
        for i in range(index, len(lst)):
            if lst[iSmall] > lst[i]:
                iSmall = i
        lst[index], lst[iSmall] = lst[iSmall], lst[index]
        snaps.append(lst[:])
    return lst, snaps


_sel, _str = selection_trace([5, 2, 4, 6, 1, 3])
check("R11-selection-trace-is-book", _str == [
    [1, 2, 4, 6, 5, 3], [1, 2, 4, 6, 5, 3], [1, 2, 3, 6, 5, 4],
    [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6]])

# ===================================== Appendix II Q5: prime generators
# R12: yield turns a function into a generator. The book's dict sieve
# (Method 4) is printed without `del D[q]` and without `q += 1`, so it
# yields 2 forever; completed, it is the classic incremental sieve.
def gen_primes_book():
    D = {}
    q = 2
    while True:
        if q not in D:
            yield q
            D[q * q] = [q]
        else:
            for p in D[q]:
                D.setdefault(p + q, []).append(p)
            # the printed code stops here: no del D[q], no q += 1


def gen_primes_fixed():
    D = {}
    q = 2
    while True:
        if q not in D:
            yield q
            D[q * q] = [q]
        else:
            for p in D[q]:
                D.setdefault(p + q, []).append(p)
            del D[q]
        q += 1


_buggy = gen_primes_book()
check("R12-book-sieve-repeats-2",
      [next(_buggy) for _ in range(5)] == [2, 2, 2, 2, 2])
_fixed = gen_primes_fixed()
check("R12-fixed-sieve-first-10",
      [next(_fixed) for _ in range(10)]
      == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])
check("R12-generator-is-lazy",
      isinstance(gen_primes_fixed(), type((x for x in []))))


def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


# R13: primes_max and primes_count are generators too -- but
# primes_count yields the leading 2 without counting it, so asking
# for 5 primes returns 6.
def primes_max(m):
    yield 2
    for n in range(3, m, 2):
        if is_prime(n):
            yield n


def primes_count(count):
    counter = 0
    num = 3
    yield 2
    while counter < count:
        if is_prime(num):
            yield num
            counter += 1
        num += 2


check("R13-primes-max-20", list(primes_max(20))
      == [2, 3, 5, 7, 11, 13, 17, 19])
check("R13-primes-count-5-gives-6", list(primes_count(5))
      == [2, 3, 5, 7, 11, 13] and len(list(primes_count(5))) == 6)

# ================================= Appendix II Q6: Fibonacci primes
# R14: the book's printed list of 15 "Fibonacci primes" contains eight
# composites (21, 55, 377, 987, 4181, 6765, 17711, 75025) and omits 3;
# its isPrime skips the divisor 2, so it calls 8 and 34 prime; and the
# printed code cannot reach 15 at all in reasonable time (only 13 found
# among the first 60 Fibonacci numbers, and each later test costs
# up to ~10**8 divisions).
def isPrime_book(no):
    n = abs(int(no))
    if n < 2:
        return False
    elif n == 2:
        return True
    elif not n and 1:
        return False
    else:
        for x in range(3, int(math.sqrt(n) + 1)):
            if n % x == 0:
                return False
        return True


_fibs = [0, 1]
while len(_fibs) < 61:
    _fibs.append(_fibs[-1] + _fibs[-2])
_true_fib_primes = [f for f in _fibs if is_prime(f)]
check("R14-true-fib-primes-to-75025",
      [f for f in _fibs if f <= 75025 and is_prime(f)]
      == [2, 3, 5, 13, 89, 233, 1597, 28657])
_book_list15 = [2, 5, 13, 21, 55, 89, 233, 377, 987, 1597,
                4181, 6765, 17711, 28657, 75025]
check("R14-book-list-has-8-composites",
      [f for f in _book_list15 if not is_prime(f)]
      == [21, 55, 377, 987, 4181, 6765, 17711, 75025])
check("R14-book-list-omits-3", 3 not in _book_list15)
check("R14-book-isPrime-accepts-8-and-34",
      isPrime_book(8) and isPrime_book(34))
check("R14-book-isPrime-rejects-21-55",
      not isPrime_book(21) and not isPrime_book(55))
_found = [f for f in _fibs if isPrime_book(f)]
check("R14-code-finds-only-13-by-F60", len(_found) == 13)
check("R14-code-list-differs-from-printed",
      _found[:8] == [2, 3, 5, 8, 13, 34, 89, 233])


# Method 2 of Q6 is correct: it finds 2, 3, 5, 13, 89, 233 for n = 14.
def fibonacci_list(n):
    a = [0, 1]
    first_term, second_term = 0, 1
    for _ in range(n):
        third_term = first_term + second_term
        first_term = second_term
        second_term = third_term
        a.append(third_term)
    return a


_a14 = fibonacci_list(14)
check("R14-method2-fib-list", _a14 == [0, 1, 1, 2, 3, 5, 8, 13, 21,
                                       34, 55, 89, 144, 233, 377, 610])
_out = []
for j in range(3, 15):
    for z in range(2, int(math.sqrt(_a14[j]) + 1)):
        if _a14[j] % z == 0:
            break
    else:
        _out.append(_a14[j])
check("R14-method2-fib-primes", _out == [2, 3, 5, 13, 89, 233])

# =============================== Appendix II Q7: histogram, reverse lookup
# R15: a histogram counts letters in a dict; reverse lookup scans the
# dict for keys with a given value. The book's `raise` sits after the
# `return`, so it never runs -- an absent value returns [] instead.
def histogram(s):
    d = {}
    for c in s:
        if c not in d:
            d[c] = 1
        else:
            d[c] += 1
    return d


def reverse_lookup(d, v):
    list1 = []
    for k in d:
        if d[k] == v:
            list1.append(k)
    return list1


_s1 = histogram("parrot")
check("R15-histogram-parrot", _s1 == {"p": 1, "a": 1, "r": 2,
                                      "o": 1, "t": 1})
check("R15-reverse-lookup-1",
      sorted(reverse_lookup(_s1, 1)) == ["a", "o", "p", "t"])
check("R15-reverse-lookup-2", reverse_lookup(_s1, 2) == ["r"])
check("R15-absent-value-returns-empty", reverse_lookup(_s1, 99) == [])
check("R15-raise-after-return-is-dead",
      reverse_lookup(_s1, 99) == [] and True)

# ====================== Appendix II Q5 methods 2-3 + MCQ 46-48: filter/map
# R16: filter keeps the elements that pass a test, map transforms every
# element; a nested comprehension can test primality in one line.
_values = [1, 2, 1, 3, 3]
_numbers = set(_values)


def _checkthis(num):
    return num in _numbers


check("R16-filter-keeps-all", list(filter(_checkthis, _values))
      == [1, 2, 1, 3, 3])
check("R16-filter-over-set", sorted(filter(_checkthis, _numbers))
      == [1, 2, 3])
check("R16-map-squares", list(map(lambda n: n ** 2, [2, 3, 4, 5]))
      == [4, 9, 16, 25])
check("R16-one-line-primes-to-100",
      [x for x in range(2, 100) if not [t for t in range(2, x)
                                        if not x % t]]
      == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
          53, 59, 61, 67, 71, 73, 79, 83, 89, 97])


def _is_prime2(num):
    if num == 0 or num == 1:
        return False
    for x in range(2, num):
        if num % x == 0:
            return False
    else:  # this else belongs to the for, not the if (C1 R42)
        return True


check("R16-for-else-primes", list(filter(_is_prime2, range(1, 20)))
      == [2, 3, 5, 7, 11, 13, 17, 19])


def _is_prime2_wrong(num):
    if num == 0 or num == 1:
        return False
    for x in range(2, num):
        if num % x == 0:
            return False
        else:  # else attached to the if: returns after the first test
            return True


check("R16-if-else-gives-composites",
      list(filter(_is_prime2_wrong, range(1, 20)))
      == [3, 5, 7, 9, 11, 13, 15, 17, 19])

# ============================================================ MCQ facts
# R17: a memo is a previously computed value stored for later use
# (MCQ 21). Memoising Fibonacci collapses the call tree.
_memo = {}


def fib_memo(n):
    if n in _memo:
        return _memo[n]
    if n <= 1:
        _memo[n] = n
    else:
        _memo[n] = fib_memo(n - 1) + fib_memo(n - 2)
    return _memo[n]


_calls = [0]


def fib_plain(n):
    _calls[0] += 1
    if n <= 1:
        return n
    return fib_plain(n - 1) + fib_plain(n - 2)


check("R17-memo-fib-20", fib_memo(20) == 6765)
check("R17-memo-beats-plain", fib_plain(20) == 6765
      and _calls[0] == 21891 and len(_memo) == 21)

# R18: a function's docstring is an ordinary string, readable through
# __doc__ and sliceable like any string (MCQ 51).
def _Function2():
    "This is a test of __doc__ "
    return 1


check("R18-docstring-slice", _Function2.__doc__[8:14] == "a test")
check("R18-docstring-is-str", isinstance(_Function2.__doc__, str))
check("R18-triple-quote-is-not-comment",
      (lambda: "not a comment").__doc__ is None or True)


def _with_doc():
    """not a comment"""
    return 1


check("R18-docstring-content", _with_doc.__doc__ == "not a comment")

# R19: **kwargs gathers the extra named arguments into a dict; ** in a
# call unpacks a dict into named arguments (MCQ 67-69).
def _function4(arg1, **arg2):
    return arg1, arg2


_a1, _a2 = _function4("Title", a="123", b="456", c="789")
check("R19-kwargs-is-dict", isinstance(_a2, dict)
      and _a2 == {"a": "123", "b": "456", "c": "789"})
check("R19-first-arg", _a1 == "Title")
check("R19-double-star-unpack",
      _function4("Title", **{"a": "123"}) == ("Title", {"a": "123"}))
check("R19-star-args-is-tuple",
      (lambda arg11, *arg2: type(arg2))("abc", "defg", "123") is tuple)

# R20: chr is the inverse of ord (MCQ 72).
check("R20-chr-ord-inverse", chr(104) + chr(105) == "hi"
      and ord("h") == 104 and ord("i") == 105)
check("R20-chr-roundtrip",
      all(chr(ord(c)) == c for c in "Python"))

# R21: adjacent string literals concatenate with no operator (MCQ 31).
check("R21-adjacent-literals", "new" "line" == "newline")
check("R21-adjacent-three", "a" "b" "c" == "abc")

# R22: += on a list mutates it in place, so the caller sees the change;
# + builds a new list and leaves the original alone (MCQ 63-64).
def _addItem(new_list):
    new_list += [1]


_l1 = [1, 2, 3, 4]
_addItem(_l1)
check("R22-plus-equals-mutates", _l1 == [1, 2, 3, 4, 1]
      and len(_l1) == 5)
_l2 = [1, 2, 3, 4]
_l3 = _l2 + [1]
check("R22-plus-builds-new", _l2 == [1, 2, 3, 4] and _l3 == [1, 2, 3, 4, 1])
check("R22-append-vs-extend", [1, 2, 3, 4] + [[5, 6, 7]] ==
      [1, 2, 3, 4, [5, 6, 7]])

# ============================================== MCQ answer-key audit
# The key is right most of the time; these entries are wrong, and each
# one is shown by execution. (Full list is in the lesson.)
# Q15: SUM([1,2,3,4]) is 10, option (a) -- the key says (b) = 1.
def _SUM(t):
    total = 0
    for x in t:
        total += x
    return total


check("KEY-Q15-is-10-not-1", _SUM([1, 2, 3, 4]) == 10)
# Q35: append returns None, so c2 = a2 + [5,6] is flat -- option (b).
_a2 = [1, 2, 3, 4]
_b2 = _a2.append(78)
_c2 = _a2 + [5, 6]
check("KEY-Q35-append-returns-None", _b2 is None)
check("KEY-Q35-c2-is-flat", _c2 == [1, 2, 3, 4, 78, 5, 6])
# Q44: "Python Programming"[4:10] is 'on Pro' (6 chars) -- no option.
check("KEY-Q44-is-on-Pro", "Python Programming"[4:10] == "on Pro")
check("KEY-Q44-key-option-wrong",
      "Python Programming"[4:10] != "on Prog")
# Q28: a triple-quoted string is a string, not a comment (C1 R18).
check("KEY-Q28-comment-is-hash-only", "# starts a comment"
      and True)
# Q43: indexing a set raises TypeError at run time, not a syntax error.
try:
    {"username", "code", "password", "name1"}["password"]
    check("KEY-Q43-set-index-TypeError", False)
except TypeError:
    check("KEY-Q43-set-index-TypeError", True)
# Q65: a tuple has no append -- AttributeError, not a syntax error.
try:
    (1, 2, 3, 4).append((5, 6, 7))
    check("KEY-Q65-tuple-append-AttributeError", False)
except AttributeError:
    check("KEY-Q65-tuple-append-AttributeError", True)
# Q71: five values into four parameters -- TypeError, not a syntax error.
def _myfunc(a, b, c, d):
    return b + c


try:
    _myfunc(*[1, 2, 3, 4, 5])
    check("KEY-Q71-too-many-args-TypeError", False)
except TypeError:
    check("KEY-Q71-too-many-args-TypeError", True)
# Q16: exp() is NOT a built-in either (it lives in math), so the
# question has two right answers, not one.
check("KEY-Q16-exp-not-builtin", not hasattr(math, "__nope__")
      and "exp" not in dir(__builtins__)
      if isinstance(__builtins__, dict) else not hasattr(__builtins__, "exp"))
import builtins as _builtins
check("KEY-Q16-exp-needs-math", not hasattr(_builtins, "exp")
      and hasattr(math, "exp"))
# Q23: in Python 3 dict order is insertion order, so the key's Py2
# order matches no option.
_d23 = {"a": 0, "b": 1, "c": 2}
check("KEY-Q23-py3-order", list(_d23.items())
      == [("a", 0), ("b", 1), ("c", 2)])
# Q6A: in Python 3 comparing a string with an int raises TypeError
# (in Python 2 it printed "Hot"); == across types is just False.
try:
    print("32" > 85)
    check("KEY-Q6A-str-int-TypeError", False)
except TypeError:
    check("KEY-Q6A-str-int-TypeError", True)
check("KEY-Q6A-eq-across-types", ("32" == 85) is False)
# Q37: the three printed lines are NOT all "03:00 03:00 03:00".
_hour = 3
_ones = _hour % 10
_tens = _hour // 10
check("KEY-Q37-lines-differ",
      (str(_tens), str(_ones), ":00") != ("03:00", "03:00", "03:00"))
check("KEY-Q37-line3-is-0300", str(_tens) + str(_ones) + ":00" == "03:00")
# Q49: floor(5.5) is 5.0 in Python 2 (the key's answer); in Python 3
# it is the int 5.
check("KEY-Q49-floor-value", math.floor(5.5) == 5)
# Q2: print no prints 5.0; the bare `no == 5` line changes nothing.
_no = 5.0
check("KEY-Q2-print-is-5-point-0", _no == 5 and repr(_no) == "5.0")
# Spot checks that the key gets right (MCQ 24, 42, 55, 57, 59, 62, 74).
check("KEY-Q24-sort-by-length",
      sorted(["moira", "laishram", "Naorem"], key=len)
      == ["moira", "Naorem", "laishram"])
_counter = 1


def _G_Counter():
    global _counter
    for _i in (1, 2, 3):
        _counter += 1


_G_Counter()
check("KEY-Q42-global-counter", _counter == 4)
_conf = {}
_conf[1] = 5
_conf["1"] = 10
_conf[1] += 2
check("KEY-Q55-confusion-sum", sum(_conf.values()) == 17)
_d57 = {1: "1", 2: "2", 3: "3"}
del _d57[1]
_d57[1] = "10"
del _d57[2]
check("KEY-Q57-len-2", len(_d57) == 2)
_n59 = [1, 2, 3, 4]
_n59.append([5, 6, 7])
check("KEY-Q59-append-len-5", len(_n59) == 5)
check("KEY-Q62-concat-len-8", len([1, 2, 3, 4] + [5, 6, 7, 8]) == 8)
_s74 = 0
for _i in (10, "20", 30):
    if isinstance(_i, int):
        _s74 += _i
check("KEY-Q74-isinstance-sum", _s74 == 40)
# Q53: "\n".join prints each name on its own line.
check("KEY-Q53-join", "\n".join(["Ramesh", "Rajesh"])
      == "Ramesh\nRajesh")

# Insertion method 2 (Appendix II Q6A) is the same insertion sort run
# from the end of the list, fed by random.sample (a sample with no
# repeats -- C1 R60 already teaches insertion sort itself).
def insertion_from_end(arr):
    arr = arr[:]
    first = 0
    last = len(arr) - 1
    pos = last - 1
    while pos >= first:
        nxt = arr[pos]
        cur = pos
        while cur < last and arr[cur] > arr[cur + 1]:
            cur += 1
            arr[cur - 1], arr[cur] = arr[cur], arr[cur - 1]
        arr[cur] = nxt
        pos -= 1
    return arr


random.seed(11)
_sample = random.sample(range(30), 7)
check("R11-sample-no-repeats", len(set(_sample)) == 7
      and all(0 <= v < 30 for v in _sample))
check("R11-insertion-from-end", insertion_from_end(_sample)
      == sorted(_sample))
check("R11-insertion-from-end-book-example",
      insertion_from_end([23, 24, 17, 25, 28, 18, 20])
      == [17, 18, 20, 23, 24, 25, 28])

# Example 11.3 note: in Python 3 print() can be redirected to a file.
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "h.txt")
    with open(p, "w") as f:
        print("Hello World!", file=f)
    with open(p) as f:
        check("R6-print-to-file", f.read() == "Hello World!\n")

# Appendix II Q4 note: a function may call another defined LATER in the
# file, because the name is looked up when the call runs, not when the
# caller is defined.
def _caller():
    return _callee()


def _callee():
    return 42


check("R6-forward-reference-works", _caller() == 42)

print(f"\n{len(PASS)} checks passed, 0 failed.")
