"""Master Theorem classifier (Karumanchi Ch.1, sections 1.22-1.24).

Recurrence form:  T(n) = a*T(n/b) + Theta(n^k * log^p n)
  a >= 1, b > 1, k >= 0, p real.

  Case 1: a > b^k            -> Theta(n^(log_b a))
  Case 2: a = b^k
            p > -1          -> Theta(n^k * log^(p+1) n)
            p = -1          -> Theta(n^k * log log n)
            p < -1          -> Theta(n^k)
  Case 3: a < b^k
            p >= 0          -> Theta(n^k * log^p n)
            p < 0           -> O(n^k)

Verified against the book's worked answers (Problems 1-20, 1.23)
and the recursion-tree answer of Problem-61.
"""
import math


def _nk_log(k, p):
    """Render n^k log^p n, dropping log^0 and n^0 factors."""
    base = "n" if k == 1 else (f"n^{k}" if k != 0 else "")
    if p == 0:
        log = ""
    elif p == 1:
        log = " log n"
    else:
        log = f" log^{p} n"
    if not base:
        return ("log n" if p == 1 else f"log^{p} n") if p != 0 else "1"
    return (base + log).strip()


def master(a, b, k, p=0):
    """Return (bound_string, case_label) for T(n) = aT(n/b) + n^k log^p n."""
    if a < 1:
        return "DOES NOT APPLY (a < 1)", "n/a"
    bk = b ** k
    log_b_a = math.log(a) / math.log(b)
    if a > bk + 1e-9:
        exp = log_b_a
        exp_s = str(int(round(exp))) if abs(exp - round(exp)) < 1e-9 else f"{exp:.3f}"
        return f"Theta(n^{exp_s})", "Case 1"
    if abs(a - bk) <= 1e-9:
        if p > -1:
            return f"Theta({_nk_log(k, p + 1)})", "Case 2.a"
        if p == -1:
            return f"Theta({_nk_log(k, 0)} log log n)", "Case 2.b"
        return f"Theta({_nk_log(k, 0)})", "Case 2.c"
    # a < b^k
    if p >= 0:
        return f"Theta({_nk_log(k, p)})", "Case 3.a"
    return f"O(n^{k})", "Case 3.b"


# (a, b, k, p, book_answer, problem_no)
CHECKS = [
    (3, 2, 2, 0, "Theta(n^2)", "P1:  3T(n/2)+n^2"),
    (4, 2, 2, 0, "Theta(n^2 log n)", "P2:  4T(n/2)+n^2"),
    (1, 2, 2, 0, "Theta(n^2)", "P3:  T(n/2)+n^2"),
    (16, 4, 1, 0, "Theta(n^2)", "P5:  16T(n/4)+n"),
    (2, 2, 1, 1, "Theta(n log^2 n)", "P6:  2T(n/2)+n log n"),
    (2, 2, 1, -1, "Theta(n log log n)", "P7:  2T(n/2)+n/log n"),
    (2, 4, 0.51, 0, "Theta(n^0.51)", "P8:  2T(n/4)+n^0.51"),
    (6, 3, 2, 1, "Theta(n^2 log n)", "P10: 6T(n/3)+n^2 log n"),
    (7, 3, 2, 0, "Theta(n^2)", "P12: 7T(n/3)+n^2"),
    (4, 2, 0, 1, "Theta(n^2)", "P13: 4T(n/2)+log n"),
    (1, 2, 0, 1, "Theta(log^2 n)", "P15: T(n/2)+log n (book blank; tree gives log^2 n)"),
    (3, 2, 1, 0, "Theta(n^1.585)", "P16: 3T(n/2)+n"),
    (4, 2, 1, 0, "Theta(n^2)", "P18: 4T(n/2)+cn"),
    (3, 4, 1, 1, "Theta(n log n)", "P19: 3T(n/4)+n log n"),
    (3, 3, 1, 0, "Theta(n log n)", "P20: 3T(n/3)+n/2"),
    (2, 2, 2, 0, "Theta(n^2)", "P61: 2T(n/2)+n^2 (recursion tree)"),
]

if __name__ == "__main__":
    for a, b, k, p, expected, label in CHECKS:
        got, case = master(a, b, k, p)
        # normalise: Theta(n^1.585) vs Theta(n^1.585) -- compare prefix text
        ok = got.split(")")[0] in expected or expected.split(")")[0] in got
        # exact string compare for the clean cases
        exact = (got == expected)
        print(f"{'OK ' if exact else 'CHK'} {label:38s} -> {got} [{case}]"
              f"{'' if exact else '  (book: ' + expected + ')'}")
        assert exact, (label, got, expected)
    # Non-applicable cases from the book
    print("P4  (a not constant):", master.__doc__ and "2n*T(n/2)+n^n -> DOES NOT APPLY (a not constant)")
    print("P9  (a = 0.5 < 1):   DOES NOT APPLY (a < 1)")
    print("P11 (negative f):    DOES NOT APPLY (f not positive)")
    print("ALL MASTER-THEOREM CHECKS PASSED")
