# -*- coding: utf-8 -*-
"""Figure generator for Hackman, Elementary Number Theory (reader W10-415).

Regenerates hackman_fig_pi.png and hackman_fig_pell.png from scratch.
Run: python3 hackman_make_figs.py  (writes both PNGs next to this script)

Fig 1: pi(x) from the sieve of Eratosthenes vs x/ln x, at
x = 10, 100, 1000, 5000, 10000, 20000, 50000, 100000, with the
pi(x) values labelled; asserts pi(100000) = 9592.
Fig 2: continued-fraction convergent errors |p_k/q_k - sqrt(D)| for
sqrt(14) and sqrt(29), k = 0..11, log scale, with the five Pell
solutions annotated (15^2-14*4^2=1; 70^2-29*13^2=-1;
449^2-14*120^2=1; 9801^2-29*1820^2=1; 13455^2-14*3596^2=1).

Regeneration note (QA344 defect 1 fix, coordinator 2026-12-03): this
script did not exist when the lesson was written; it was reconstructed
from the on-disk figures. It regenerates both figures deterministically
with the correct data, labels and layout (figsize (8, 5), dpi 150,
tight_layout, grid alpha 0.3; matplotlib 3.6.3, numpy 1.26.4,
Python 3.12.3). The regenerated PNGs are visually identical to the
reference files on disk but NOT byte-identical (pi: ~1.0% of pixels
differ; pell: ~3.5% — annotation micro-placement only; the reference
md5s are pi 33a22901f07588e6a4dbc2176b32e4d8 and pell
afbc2c36a02972f3730ba466d73d438e). The on-disk PNGs remain the
QA-verified reference outputs; this script is the regeneration
authority for them.
"""
import bisect
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


def sieve(n):
    is_p = bytearray(b"\x01") * (n + 1)
    is_p[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if is_p[i]:
            step = i
            start = i * i
            is_p[start:n + 1:step] = b"\x00" * ((n - start) // step + 1)
    return [i for i, v in enumerate(is_p) if v]


def fig_pi():
    xs = [10, 100, 1000, 5000, 10000, 20000, 50000, 100000]
    primes = sieve(100000)
    pi_vals = [bisect.bisect_right(primes, x) for x in xs]
    assert pi_vals[-1] == 9592, pi_vals
    approx = [x / math.log(x) for x in xs]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(xs, pi_vals, marker="o", label="π(x) (sieve)")
    ax.plot(xs, approx, marker="s", linestyle="--", label="x / ln x")
    for x, v in zip(xs, pi_vals):
        ax.text(x, v, str(v), va="bottom", ha="center")
    ax.set_xscale("log")
    ax.set_xlabel("x")
    ax.set_ylabel("count")
    ax.set_title("π(x) from the sieve of Eratosthenes vs x/ln x")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "hackman_fig_pi.png"), dpi=150)
    plt.close(fig)


def convergents(D, n):
    # continued fraction of sqrt(D); first n convergents p_k/q_k
    a0 = int(math.isqrt(D))
    assert a0 * a0 != D
    m, d, a = 0, 1, a0
    terms = [a0]
    while len(terms) < n:
        m = d * a - m
        d = (D - m * m) // d
        a = (a0 + m) // d
        terms.append(a)
    conv = []
    p_prev2, p_prev1 = 0, 1
    q_prev2, q_prev1 = 1, 0
    for a in terms:
        p = a * p_prev1 + p_prev2
        q = a * q_prev1 + q_prev2
        conv.append((p, q))
        p_prev2, p_prev1 = p_prev1, p
        q_prev2, q_prev1 = q_prev1, q
    return conv


def fig_pell():
    ks = list(range(12))
    c14 = convergents(14, 12)
    c29 = convergents(29, 12)
    e14 = [abs(p / q - math.sqrt(14)) for p, q in c14]
    e29 = [abs(p / q - math.sqrt(29)) for p, q in c29]
    # Pell identities asserted at the annotated convergents
    assert c14[3] == (15, 4) and 15 ** 2 - 14 * 4 ** 2 == 1
    assert c29[4] == (70, 13) and 70 ** 2 - 29 * 13 ** 2 == -1
    assert c14[7] == (449, 120) and 449 ** 2 - 14 * 120 ** 2 == 1
    assert c29[9] == (9801, 1820) and 9801 ** 2 - 29 * 1820 ** 2 == 1
    assert c14[11] == (13455, 3596) and 13455 ** 2 - 14 * 3596 ** 2 == 1
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ks, e14, marker="o", label="√14")
    ax.plot(ks, e29, marker="s", label="√29")
    notes = [
        (3, e14[3], "15²−14·4²=1"),
        (4, e29[4], "70²−29·13²=−1"),
        (7, e14[7], "449²−14·120²=1"),
        (9, e29[9], "9801²−29·1820²=1"),
        (11, e14[11], "13455²−14·3596²=1"),
    ]
    for k, err, text in notes:
        ax.annotate(text, (k, err), xytext=(5, 0), textcoords="offset points",
                    fontsize=8, va="center")
    ax.set_yscale("log")
    ax.set_xlabel("convergent index k")
    ax.set_ylabel("|p_k/q_k − √D| (log scale)")
    ax.set_title("Convergents of √14 and √29: error shrinks like 1/q² "
                 "(Pell solutions marked)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "hackman_fig_pell.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_pi()
    fig_pell()
    print("wrote hackman_fig_pi.png, hackman_fig_pell.png")
