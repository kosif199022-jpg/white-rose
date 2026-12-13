"""Singh completion 2 — checks for the second addendum.

Covers ONLY the two spans read line by line for this addendum:
  Chapter 1 body, Scribd text-layer lines L1035-L2388, and
  Chapter 7, lines L7827-L8200 and L8754-L9877
of Scribd doc 657663850 (Singh, Programming with Python and Its
Applications to Physical Systems, CRC 2024).

Every check recomputes a value from those spans independently in
Python 3 (the book is written for Python 2.7). Where the printed
book is wrong, the check asserts the CORRECT value and the test
name carries the suffix _book_wrong to mark the disagreement.
Run:  python3 singh_completion2_demo.py   ->  ALL CHECKS PASSED
"""

import builtins
import math
import sys

CHECKS = []


def check(name, got, want):
    ok = got == want
    CHECKS.append((name, ok, got, want))
    if not ok:
        print(f"FAIL {name}: got {got!r}, want {want!r}")


def check_close(name, got, want, tol=1e-9):
    ok = abs(got - want) <= tol
    CHECKS.append((name, ok, got, want))
    if not ok:
        print(f"FAIL {name}: got {got!r}, want {want!r}")


def check_raises(name, exc, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except exc:
        CHECKS.append((name, True, exc.__name__, exc.__name__))
    except Exception as e:  # noqa: BLE001 - deliberate: wrong exception
        CHECKS.append((name, False, type(e).__name__, exc.__name__))
        print(f"FAIL {name}: raised {type(e).__name__}, want {exc.__name__}")
    else:
        CHECKS.append((name, False, "no error", exc.__name__))
        print(f"FAIL {name}: no error raised, want {exc.__name__}")


# ---------------------------------------------------------------- Ch. 1 §1.4
# Rule 1: an algorithm has five characteristics; a procedure that
# never ends fails Finiteness.  A bounded loop always terminates.
def bounded_steps(n):
    steps = 0
    i = 0
    while i < n:
        i += 1
        steps += 1
    return steps


check("alg1_finite_loop_5_steps", bounded_steps(5), 5)
check("alg1_zero_inputs_ok", bounded_steps(0), 0)


# Rule 2: flowchart symbols — six distinct shapes in §1.4.2.
FLOWCHART_SYMBOLS = {"start/stop", "processing", "decision",
                     "looping", "input/output", "connector"}
check("alg2_six_flowchart_symbols", len(FLOWCHART_SYMBOLS), 6)
check("alg2_has_decision_symbol", "decision" in FLOWCHART_SYMBOLS, True)


# Rule 3: reversing digits — remainder and quotient by 10 (§1.5.1).
def reverse_digits(n):
    rev = 0
    while n > 0:
        rev = rev * 10 + n % 10
        n //= 10
    return rev


check("rev_12345", reverse_digits(12345), 54321)
check("rev_100", reverse_digits(100), 1)
check("rev_7", reverse_digits(7), 7)


# Rule 4: primality — test divisors up to sqrt(n); the book starts
# its divisor at 3, so it wrongly calls 4 prime (§1.5.2).
def prime_book(n):
    if n < 2:
        return False
    i = 3
    while i <= math.isqrt(n):
        if n % i == 0:
            return False
        i += 1
    return True


def prime_correct(n):
    if n < 2:
        return False
    i = 2
    while i <= math.isqrt(n):
        if n % i == 0:
            return False
        i += 1
    return True


check("prime_book_wrong_4", prime_book(4), True)   # book: prime (wrong)
check("prime_correct_4", prime_correct(4), False)
check("prime_correct_37", prime_correct(37), True)
check("prime_correct_9", prime_correct(9), False)
check("prime_correct_2", prime_correct(2), True)
check("prime_sqrt37_bound", math.isqrt(37), 6)    # book: divide 37 by 2..6


# Rule 5 (was §1.5.3 selection sort): NOT a new rule — the same
# selection sort is already completion rule 60.  Verified here only
# as a cross-check that the two presentations agree.
def selection_sort(a):
    a = list(a)
    for i in range(len(a)):
        m = min(range(i, len(a)), key=lambda j: a[j])
        a[i], a[m] = a[m], a[i]
    return a


check("sort_crosscheck", selection_sort([5, 2, 9, 1, 7]), [1, 2, 5, 7, 9])


# Rule 6: digit-pair square root (§1.5.4) — m*m = n defines the root.
def isqrt_pairing(n):
    # integer square root by the pairing idea: largest m with m*m <= n
    return math.isqrt(n)


check("sqrt_144", isqrt_pairing(144), 12)
check("sqrt_2025", isqrt_pairing(2025), 45)
check("sqrt_defines_root", 12 * 12, 144)
check("sqrt_nonperfect_floor", isqrt_pairing(50), 7)


# Rule 7: factorial, iterative (§1.5.5): 5! = 120.
def factorial_iter(n):
    fact = 1
    i = 1
    while i <= n:
        fact *= i
        i += 1
    return fact


check("fact_iter_5", factorial_iter(5), 120)
check("fact_iter_1", factorial_iter(1), 1)
check("fact_iter_0", factorial_iter(0), 1)
check("fact_iter_steps", [factorial_iter(k) for k in range(1, 6)],
      [1, 2, 6, 24, 120])


# Rule 8: Fibonacci, three-term algorithm (§1.5.6): 8 terms.
def fibonacci_terms(n):
    if n <= 0:
        return []
    first, second = 0, 1
    out = [first, second][:n]
    i = 3
    while i <= n:
        third = first + second
        out.append(third)
        first, second = second, third
        i += 1
    return out


check("fib8_terms", fibonacci_terms(8), [0, 1, 1, 2, 3, 5, 8, 13])
check("fib_terms_f3_f8", fibonacci_terms(8)[2:], [1, 2, 3, 5, 8, 13])
# The book's algorithm prints the first two terms unconditionally,
# so for n = 1 it still shows two terms — a flaw, not a feature.
def book_fib_printed_count(n):
    # prints First_term and Second_term, then loops from i = 3
    count = 2
    i = 3
    while i <= n:
        count += 1
        i += 1
    return count


check("fib_book_flaw_n1_prints_2", book_fib_printed_count(1), 2)
check("fib_book_flaw_n2_prints_2", book_fib_printed_count(2), 2)


# Rule 9: power by repeated multiplication (§1.5.7), both algorithms.
def power_alg1(m, n):
    power = 1
    i = 1
    while i <= n:
        power *= m
        i += 1
    return power


def power_alg2(m, n):
    # as printed: for n < 0 the loop 'until i <= n' with i = 1
    # never runs, so the result stays 1 (wrong).
    power = 1
    i = 1
    if n == 0:
        return power
    if n > 0:
        while i <= n:
            power *= m
            i += 1
    if n < 0:
        while i <= n:
            power *= (1 / m)
            i += 1
    return power


def power_correct(m, n):
    if n < 0:
        return 1 / power_alg1(m, -n)
    return power_alg1(m, n)


check("power_10_4", power_alg1(10, 4), 10000)
check("power_10_0", power_alg2(10, 0), 1)
check("power_10_minus2_book_wrong", power_alg2(10, -2), 1)  # book: 1 (wrong)
check_close("power_10_minus2_correct", power_correct(10, -2), 0.01)


# Rule 10: reversing an array by swapping from both ends (§1.5.8).
def reverse_array(a):
    a = list(a)
    i = 0
    while i < len(a) / 2:
        a[i], a[len(a) - 1 - i] = a[len(a) - 1 - i], a[i]
        i += 1
    return a


check("rev_array", reverse_array([12, 5, 34, 7, 89]), [89, 7, 34, 5, 12])
check("rev_array_even", reverse_array([1, 2, 3, 4]), [4, 3, 2, 1])


# Rule 11: largest in an array — assume the first, then scan (§1.5.9).
def largest(a):
    big = a[0]
    for v in a[1:]:
        if v > big:
            big = v
    return big


check("largest_book_example", largest([25, 6, 7, 78, 99]), 99)
check("largest_first_is_max", largest([99, 6, 7]), 99)


# Rule 12: quadratic equation (§1.5.10) — the discriminant decides.
def quadratic_roots(a, b, c):
    if a == 0 and b == 0:
        return "no root"
    if a == 0:
        return (-c / b,)
    d = b * b - 4 * a * c
    if d < 0:
        return "imaginary"
    if d == 0:
        return (-b / (2 * a),)
    s = math.sqrt(d)
    return ((-b + s) / (2 * a), (-b - s) / (2 * a))


check("quad_1_-5_6", quadratic_roots(1, -5, 6), (3.0, 2.0))
check("quad_equal_roots", quadratic_roots(1, -2, 1), (1.0,))
check("quad_imaginary", quadratic_roots(1, 0, 1), "imaginary")
check("quad_linear_case", quadratic_roots(0, 2, -4), (2.0,))
check("quad_no_root", quadratic_roots(0, 0, 5), "no root")
# The book's Step 5 calls Dino the SQUARE ROOT of (b^2-4ac) and then
# tests D < 0 — impossible for a square root of a negative number.
check_raises("quad_dino_sqrt_negative", ValueError, math.sqrt, -4)
check("quad_discriminant_not_sqrt", 0 * 0 - 4 * 1 * 1, -4)


# Rules 13-15: why Python / PyPI / installation (§1.6-§1.8).
# Indentation defines blocks: a mis-indented line changes meaning.
CODE_INDENT = "if True:\n    x = 1\n"
ns = {}
exec(CODE_INDENT, ns)  # noqa: S102 - test fixture, own literal
check("indent_block_executes", ns["x"], 1)
check_raises("indent_bad_raises", IndentationError, compile,
             "if True:\n  x = 1\n   y = 2\n", "<t>", "exec")
# The book's PyPI count (4,000 packages) is a dated snapshot, not
# a fact to re-verify; the durable point is that packages install
# with a single command.  Check the interpreter itself instead:
check("py_version_is_3", sys.version_info.major, 3)


# ---------------------------------------------------------------- Ch. 7 §7.1
# Rule 16: one function replaces three near-identical loops; but
# the book's calls sum one element too far (§7.1, §7.1.2, Ex. 7.14).
def sum_range(no1, no2):
    result = 0
    for i in range(no1, no2 + 1):
        result += i
    return result


check("sum_func_1_16_book", sum_range(1, 16), 136)      # book prints 136
check("sum_1_to_15_book_wrong", sum_range(1, 16) != sum(range(1, 16)), True)
check("sum_1_to_15_correct", sum(range(1, 16)), 120)
check("sum_func_21_41_book", sum_range(21, 41), 651)
check("sum_21_to_40_correct", sum(range(21, 41)), 610)
check("sum_func_38_61_book", sum_range(38, 61), 1188)
check("sum_38_to_60_correct", sum(range(38, 61)), 1127)


# Rule 17: built-in vs user-defined functions; the book's Table 7.1
# lists Python 2 names that no longer exist in Python 3.
PY2_ONLY = ["basestring", "execfile", "file", "long", "raw_input",
            "unichr", "xrange", "cmp"]
for name in PY2_ONLY:
    check(f"builtin_gone_{name}", hasattr(builtins, name), False)
check("builtin_still_abs", hasattr(builtins, "abs"), True)
check("builtin_still_print", hasattr(builtins, "print"), True)
check("builtin_still_input", hasattr(builtins, "input"), True)


# Rule 18: a function definition has seven elements (§7.1.2);
# a statement at the wrong indent is outside the body.
def area(radius):
    temp = 3.141592653589793 * radius ** 2
    return temp


check("area_r5", round(area(5), 4), 78.5398)
# The one-line-after-header form keeps only the first statement
# inside:  def f(): statement1 / statement2  ->  statement2 is out.
SRC = "def f():\n    a = 1\nb = 2\n"
tree_ns = {}
exec(compile(SRC, "<t>", "exec"), tree_ns)  # noqa: S102 - own literal
check("indent_body_boundary", (tree_ns["a"] if "a" in tree_ns else None,
                               tree_ns["b"]), (None, 2))


# Rule 19: calling — names need not match, arity must (§7.1.2).
def compare(x, y):
    if x > y:
        return 1
    elif x == y:
        return 0
    else:
        return -1


check("compare_10_70", compare(10, 70), -1)
check("compare_5_5", compare(5, 5), 0)
check("compare_7_3", compare(7, 3), 1)
check_raises("call_arity_mismatch", TypeError, compare, 10)


# Rule 20: recursive Fibonacci and its call graph (§7.5, Ex. 7.8).
COUNTS = {0: 0, 1: 0}


def fibonacci(n):
    if n == 0:
        COUNTS[0] += 1
        return 0
    if n == 1:
        COUNTS[1] += 1
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


check("fib_rec_5", fibonacci(5), 5)
check("fib_rec_5_base0_calls", COUNTS[0], 3)
check("fib_rec_5_base1_calls", COUNTS[1], 5)
COUNTS[0] = COUNTS[1] = 0
check("fib_rec_10", fibonacci(10), 55)
check("fib_rec_10_total_base_calls", COUNTS[0] + COUNTS[1], 89)


# Rule 21: palindrome, recursively (§7.5, Ex. 7.9).
def first(word):
    return word[0]


def last(word):
    return word[-1]


def middle(word):
    return word[1:-1]


def is_palindrome(word):
    if len(word) <= 1:
        return True
    if first(word) != last(word):
        return False
    return is_palindrome(middle(word))


check("pal_madam", is_palindrome("madam"), True)
check("pal_malayalam", is_palindrome("malayalam"), True)
check("pal_redivider", is_palindrome("redivider"), True)
check("pal_allen", is_palindrome("allen"), False)
check("pal_single", is_palindrome("a"), True)
check("pal_middle", middle("malayalam"), "alayala")
# The book's docstring for last() says "all but the first
# character" — that describes word[1:], not word[-1]:
check("last_docstring_wrong", last("madam"), "m")
check("word_1_slice_differs", "madam"[1:], "adam")


# Rule 22: iterative power (§7.5, Ex. 7.10).
def iter_power(base, exp):
    result = 1
    if exp < 0:
        return None
    if exp == 0:
        return result
    while exp != 0:
        result *= base
        exp -= 1
    return result


check("iter_power_2_8", iter_power(2, 8), 256)
check("iter_power_2_0", iter_power(2, 0), 1)
check("iter_power_2_neg3", iter_power(2, -3), None)


# Rule 23: recursive power (§7.5, Ex. 7.11) — the printed first
# version returns `base` for exp <= 0, so its printed outputs
# (64, 1, 1) cannot come from its own code (128, 2, 2).
def recur_power_book(base, exp):
    if exp <= 0:
        return base
    return base * recur_power_book(base, exp - 1)


def recur_power_fixed(base, exp):
    if exp <= 0:
        return 1
    return base * recur_power_fixed(base, exp - 1)


check("recur_book_2_6_wrong", recur_power_book(2, 6), 128)  # book prints 64
check("recur_book_2_0_wrong", recur_power_book(2, 0), 2)    # book prints 1
check("recur_book_2_neg3_wrong", recur_power_book(2, -3), 2)  # book: 1
check("recur_fixed_2_6", recur_power_fixed(2, 6), 64)
check("recur_fixed_2_0", recur_power_fixed(2, 0), 1)
check("recur_fixed_2_neg3", recur_power_fixed(2, -3), 1)


# Rule 24: power by squaring (§7.5, Ex. 7.12).
def recur_power_new(base, exp):
    if exp <= 0:
        return 1
    if exp % 2 == 0:
        return recur_power_new(base * base, exp // 2)
    return base * recur_power_new(base, exp - 1)


def simple_power_new_book(base, exp):
    # as printed: exp == 1 returns result (1) instead of base.
    result = 1
    if exp < 0:
        return None
    elif exp == 1:
        return result
    elif exp % 2 == 0:
        return (base * base) ** (exp // 2)
    else:
        return base * (base ** (exp - 1))


check("squaring_2_6", recur_power_new(2, 6), 64)
check("squaring_2_5", recur_power_new(2, 5), 32)
check("squaring_3_4", recur_power_new(3, 4), 81)
check("simple_new_book_2_1_wrong", simple_power_new_book(2, 1), 1)  # want 2
check("simple_new_book_2_6", simple_power_new_book(2, 6), 64)
check("simple_new_book_2_5", simple_power_new_book(2, 5), 32)


# Rule 25: greatest common divisor, iterative and recursive (§7.5).
def gcd_iter(m, n):
    if n > m:
        m, n = n, m
    while m % n != 0:
        m, n = n, m % n
    return n


def gcd_recur(a, b):
    if b == 0:
        return a
    return gcd_recur(b, a % b)


for pair, want in [((2, 12), 2), ((12, 2), 2), ((6, 12), 6),
                   ((9, 12), 3), ((17, 12), 1), ((12, 9), 3)]:
    check(f"gcd_iter{pair}", gcd_iter(*pair), want)
    check(f"gcd_recur{pair}", gcd_recur(*pair), want)


# Rule 26: isinstance guards recursion (§7.6).
def factorial_guarded(n):
    if not isinstance(n, int):
        return None
    if n < 0:
        return None
    if n == 0:
        return 1
    return n * factorial_guarded(n - 1)


check("fact_guard_6", factorial_guarded(6), 720)
check("fact_guard_neg5", factorial_guarded(-5), None)
check("fact_guard_5_8", factorial_guarded(5.8), None)
check("fact_guard_3_5", factorial_guarded(3.5), None)
# bool IS an int subclass, so the guard lets True through:
check("fact_guard_bool_is_int", isinstance(True, int), True)
check("fact_guard_true", factorial_guarded(True), 1)
check_close("fact_float_gamma", math.gamma(6.5), 287.8852778154354, 1e-9)


# Rule 27: modules (§7.7) — a later definition with the same name wins.
MOD_SRC = "def f():\n    return 1\n\n\ndef f():\n    return 2\n"
mod_ns = {}
exec(compile(MOD_SRC, "<t>", "exec"), mod_ns)  # noqa: S102 - own literal
check("module_later_def_wins", mod_ns["f"](), 2)
check("module_reuse_sum", sum_range(1, 16) + sum_range(21, 41), 787)


# Rule 28: global and local scope (§7.8).
GLOBAL_VARIABLE = 123


def function2():
    global_variable = 456  # local shadow; the global is untouched
    return global_variable


check("scope_local_shadows", function2(), 456)
check("scope_global_unchanged", GLOBAL_VARIABLE, 123)

X = 100


def function3():
    global X
    X = X + 50
    return X


check("scope_global_stmt_inside", function3(), 150)
check("scope_global_stmt_outside", X, 150)


def maybe_create(flag):
    if flag:
        y = 10
        return y
    return None


check("scope_conditional_created", maybe_create(True), 10)
check("scope_conditional_absent", maybe_create(False), None)


def use_uncreated_y(flag):
    if flag:
        y = 10
    return y  # NameError when flag is False: y was never created


check_raises("scope_conditional_nameerror", NameError, use_uncreated_y, False)


def loop_leak():
    total = 0
    for i in range(10):
        total += i
    return i, total


check("scope_loop_var_leaks", loop_leak(), (9, 45))


# Rule 29: default and named arguments (§7.9).
def calculate_area(height=2, width=5):
    return width * height


check("default_both", calculate_area(), 10)
check("default_named_width", calculate_area(width=5.6), 11.2)
check("default_named_height", calculate_area(height=9), 45)
check("default_named_both", calculate_area(width=7, height=5), 35)
check("default_positional", calculate_area(4.5, 3.5), 15.75)
check("default_one_positional", calculate_area(5), 25)
check_raises("default_duplicate_keyword", TypeError, calculate_area,
             4.5, 3.5, height=9)  # height given twice: positional + named
check_raises("nondefault_after_default_def", SyntaxError, compile,
             "def bad(a=1, b):\n    pass\n", "<t>", "exec")
check_raises("positional_after_keyword", SyntaxError, compile,
             "calculate_area(width=4, 4)", "<t>", "eval")


# ---------------------------------------------------------------- summary
passed = sum(1 for _, ok, _, _ in CHECKS if ok)
total = len(CHECKS)
print(f"{passed}/{total} checks passed")
if passed == total:
    print("ALL CHECKS PASSED")
    sys.exit(0)
print("SOME CHECKS FAILED")
sys.exit(1)
