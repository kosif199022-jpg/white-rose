"""Figures for singh-physical-systems-completion-2.

Fig 1 — the recursive Fibonacci call graph (Ch. 7, Ex. 7.8, L8758-8816):
total calls and base-case calls grow exponentially with n; at n = 5
fibonacci(0) is called 3 times and fibonacci(1) 5 times, exactly as
counted from the book's call graph.

Fig 2 — power by repeated multiplication vs power by squaring
(Ch. 7, Ex. 7.10-7.12, L8871-9109): multiplications needed for
2**exp, exp = 1..64.  Squaring (recurPowerNew) needs O(log n)
multiplications where the plain versions need n.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT1 = "singh_completion2_fig1_fib_calls.png"
OUT2 = "singh_completion2_fig2_power_squaring.png"


def fib_counts(n):
    total = [0]
    base = [0]

    def fib(k):
        total[0] += 1
        if k <= 1:
            base[0] += 1
            return k
        return fib(k - 1) + fib(k - 2)

    value = fib(n)
    return value, total[0], base[0]


def mult_counts(exp):
    # plain iterative / recursive: one multiplication per unit of exp
    plain = exp
    # squaring version, counting multiplications
    count = [0]

    def sq(base, e):
        if e <= 0:
            return 1
        if e % 2 == 0:
            count[0] += 1  # base * base
            return sq(base * base, e // 2)
        count[0] += 1  # base * recursive result
        return base * sq(base, e - 1)

    sq(2, exp)
    return plain, count[0]


def fig1():
    ns = list(range(1, 16))
    totals, bases = [], []
    for n in ns:
        _, t, b = fib_counts(n)
        totals.append(t)
        bases.append(b)
    plt.figure(figsize=(8, 5))
    plt.plot(ns, totals, "o-", label="total calls")
    plt.plot(ns, bases, "s-", label="base-case calls (0 / 1)")
    plt.yscale("log")
    plt.xlabel("n")
    plt.ylabel("calls (log scale)")
    plt.title("Recursive Fibonacci: call count explodes with n")
    plt.annotate("n=5: fib(0) x3, fib(1) x5",
                 xy=(5, 15), xytext=(7, 60),
                 arrowprops={"arrowstyle": "->"})
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT1, dpi=150)
    plt.close()
    print(OUT1, "n=5 total", totals[4], "base", bases[4])


def fig2():
    exps = list(range(1, 65))
    plain, squared = [], []
    for e in exps:
        p, s = mult_counts(e)
        plain.append(p)
        squared.append(s)
    plt.figure(figsize=(8, 5))
    plt.plot(exps, plain, label="iterPower / recurPower (n mults)")
    plt.plot(exps, squared, "o-", markersize=3,
             label="recurPowerNew, squaring (O(log n))")
    plt.xlabel("exponent")
    plt.ylabel("multiplications")
    plt.title("Power by squaring beats repeated multiplication")
    plt.annotate("exp=64: 64 vs 7 mults",
                 xy=(64, 7), xytext=(30, 45),
                 arrowprops={"arrowstyle": "->"})
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT2, dpi=150)
    plt.close()
    print(OUT2, "exp=64 plain", plain[-1], "squared", squared[-1])


if __name__ == "__main__":
    fig1()
    fig2()
