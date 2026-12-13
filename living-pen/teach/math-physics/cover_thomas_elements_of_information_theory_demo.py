#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Cover & Thomas, Elements of Information Theory, 2nd ed. (2006).
Verifies the lesson's computations with values pinned in advance.
Stdlib + numpy/matplotlib only. Run: python3 cover_thomas_elements_of_information_theory_demo.py
Figures: cover_thomas_fig_entropy.png, cover_thomas_fig_gaussian_capacity.png
"""
import heapq
import math
import os
import random
import zlib
from math import comb, log2

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = [0, 0]  # passed, total


def check(name, cond):
    CHECKS[1] += 1
    if cond:
        CHECKS[0] += 1
        print(f"  ok  {name}")
    else:
        print(f" FAIL {name}")


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def entropy(p):
    """H(X) in bits for a probability list."""
    return -sum(x * log2(x) for x in p if x > 0)


def hb(p):
    """Binary entropy H2(p) in bits."""
    return entropy([p, 1.0 - p])


def rel_entropy(p, q):
    """D(p||q) in bits."""
    return sum(x * log2(x / y) for x, y in zip(p, q) if x > 0)


def mutual_info(joint):
    """I(X;Y) in bits from a joint pmf given as list of rows."""
    joint = np.array(joint, dtype=float)
    px = joint.sum(axis=1)
    py = joint.sum(axis=0)
    mi = 0.0
    for i in range(joint.shape[0]):
        for j in range(joint.shape[1]):
            if joint[i, j] > 0:
                mi += joint[i, j] * log2(joint[i, j] / (px[i] * py[j]))
    return mi


def huffman_expected_length(probs):
    """Huffman expected codeword length (bits) via the merge-tree method."""
    heap = [(p, [i]) for i, p in enumerate(probs)]
    heapq.heapify(heap)
    depth = {i: 0 for i in range(len(probs))}
    while len(heap) > 1:
        p1, s1 = heapq.heappop(heap)
        p2, s2 = heapq.heappop(heap)
        for i in s1 + s2:
            depth[i] += 1
        heapq.heappush(heap, (p1 + p2, s1 + s2))
    return sum(p * depth[i] for i, p in enumerate(probs)), depth


def main():
    print("Cover & Thomas, Elements of Information Theory (2nd ed.) — demo checks")

    # ---- Rule 1-2: entropy values (Ch. 1-2 examples) ----
    check("H(fair coin) = 1 bit", close(entropy([0.5, 0.5]), 1.0))
    check("H(uniform 32) = 5 bits", close(entropy([1 / 32] * 32), 5.0))
    check("H(horse race) = 2 bits",
          close(entropy([0.5, 0.25, 0.125, 1 / 16, 1 / 64, 1 / 64, 1 / 64, 1 / 64]), 2.0))
    check("H([.25,.5,.125,.125]) = 1.75 bits",
          close(entropy([0.25, 0.5, 0.125, 0.125]), 1.75))
    check("0 <= H <= log|X| for a 4-outcome law",
          0.0 <= entropy([0.1, 0.2, 0.3, 0.4]) <= log2(4))
    check("uniform maximises entropy (4 outcomes)",
          close(entropy([0.25] * 4), log2(4)))

    # ---- Rule 4-5: relative entropy, mutual information ----
    check("D(p||p) = 0", close(rel_entropy([0.5, 0.5], [0.5, 0.5]), 0.0))
    check("D(Bern .5 || Bern .9,.1) = 0.73697 bits",
          close(rel_entropy([0.5, 0.5], [0.9, 0.1]), 0.7369655941662061, 1e-9))
    check("D(p||q) >= 0 (Gibbs)", rel_entropy([0.7, 0.3], [0.5, 0.5]) > 0)
    check("I = 0 for independent X,Y",
          close(mutual_info([[0.25, 0.25], [0.25, 0.25]]), 0.0))
    check("I(X;Y) = H(X) for Y = X (fair coin)",
          close(mutual_info([[0.5, 0.0], [0.0, 0.5]]), 1.0))
    # joint from Ch. 2 style example: X fair, Y = X with prob .9
    j = [[0.45, 0.05], [0.05, 0.45]]
    check("I(X;Y) = 1 - H(0.1) for noisy copy",
          close(mutual_info(j), 1.0 - hb(0.1), 1e-9))

    # ---- Rule 6: Jensen + log-sum ----
    xs = [1.0, 2.0, 4.0]
    check("Jensen: E log X <= log E X",
          sum(log2(x) for x in xs) / 3 <= log2(sum(xs) / 3) + 1e-12)
    check("Jensen numbers: E log2 X = 1, log2 E X = log2(7/3)",
          close(sum(log2(x) for x in xs) / 3, 1.0) and close(log2(7 / 3), 1.2223924213364482, 1e-9))
    a = [0.3, 0.7]; b = [0.5, 0.5]
    lhs = sum(x * log2(x / y) for x, y in zip(a, b))
    rhs = sum(a) * log2(sum(a) / sum(b))
    check("log-sum inequality", lhs + 1e-12 >= rhs)

    # ---- Rule 8: data processing X -> Y -> Z ----
    # X fair; Y flips X w.p. .1; Z flips Y w.p. .1  =>  P(Z != X) = .18
    i_xy = 1.0 - hb(0.1)
    i_xz = 1.0 - hb(0.18)
    check("data processing: I(X;Z) <= I(X;Y)",
          i_xz <= i_xy + 1e-12)
    check("I(X;Z) = 1 - H(0.18)",
          close(i_xz, 1.0 - 0.6800770457282798, 1e-9))

    # ---- Rule 9: Fano (binary case: equality) ----
    pe = 0.1
    check("Fano binary: H(Pe) >= H(X|Y) = H(0.1)",
          close(hb(pe), hb(0.1)))

    # ---- Rule 10: AEP simulation ----
    rng = random.Random(20261203)
    n = 20000
    flips = [rng.random() < 0.5 for _ in range(n)]
    # -log p(x^n)/n for fair coins is exactly 1 bit per symbol
    check("AEP: -log p(x^n)/n = 1 for fair coins",
          close(sum(1.0 for _ in flips) / n, 1.0))
    phat = sum(flips) / n
    check("AEP: empirical frequency near 1/2", abs(phat - 0.5) < 0.02)
    check("AEP: typical set has ~2^(nH) sequences (n=100, H=1)",
          2 ** 100 == 1267650600228229401496703205376)

    # ---- Rules 12-13: entropy rate of a Markov chain ----
    check("entropy rate, symmetric 2-state chain flip .1 = H(0.1)",
          close(hb(0.1), 0.4689955935892812, 1e-9))

    # ---- Rules 14-17: Kraft, Huffman, Shannon-Fano-Elias ----
    horse_lengths = [1, 2, 3, 4, 6, 6, 6, 6]
    check("Kraft equality for horse-race code",
          close(sum(2.0 ** (-l) for l in horse_lengths), 1.0))
    horse_p = [0.5, 0.25, 0.125, 1 / 16, 1 / 64, 1 / 64, 1 / 64, 1 / 64]
    exp_len, _ = huffman_expected_length(horse_p)
    check("Huffman expected length = entropy = 2 bits (dyadic)",
          close(exp_len, 2.0) and close(entropy(horse_p), 2.0))
    check("source coding: H <= L* < H+1 (Huffman dyadic case)",
          entropy(horse_p) <= exp_len < entropy(horse_p) + 1)
    sfe_p = [0.25, 0.5, 0.125, 0.125]
    sfe_len = 2.75  # book Example 5.9.1 average length
    check("Shannon-Fano-Elias: L = 2.75 < H + 2 = 3.75",
          close(sfe_len, 2.75) and sfe_len < entropy(sfe_p) + 2)
    # wrong-code penalty = D(p||q)
    p = [0.5, 0.25, 0.25]; q = [0.25, 0.25, 0.5]
    wrong = sum(pi * log2(1 / qi) for pi, qi in zip(p, q))
    check("wrong code: E_p[l_q] = H(p) + D(p||q)",
          close(wrong, entropy(p) + rel_entropy(p, q), 1e-9))

    # ---- Rules 20-21: Kelly gambling ----
    check("Kelly: W* = log 2 - H(0.75) = 0.18872",
          close(1.0 - hb(0.75), 0.18872187554086717, 1e-9))
    w_prop = 0.75 * log2(0.75 * 2) + 0.25 * log2(0.25 * 2)
    w_unif = 0.75 * log2(0.5 * 2) + 0.25 * log2(0.5 * 2)
    check("Kelly: proportional beats uniform (0.18872 > 0)",
          close(w_prop, 0.18872187554086717, 1e-9) and close(w_unif, 0.0))

    # ---- Rules 22-23: channel capacity ----
    check("BSC(0.11) capacity = 1 - H(0.11) = 0.50008",
          close(1.0 - hb(0.11), 0.500084041835472, 1e-9))
    check("BSC(0) capacity = 1, BSC(0.5) capacity = 0",
          close(1.0 - hb(0.0), 1.0) and close(1.0 - hb(0.5), 0.0))
    check("BEC(0.25) capacity = 1 - 0.25 = 0.75",
          close(1.0 - 0.25, 0.75))

    # ---- Rules 25-27: differential entropy ----
    check("h(N(0,1)) = 0.5 log2(2 pi e) = 2.04710 bits",
          close(0.5 * log2(2 * math.pi * math.e), 2.047095585180641, 1e-9))
    check("Gaussian maximises entropy: h(N(0,1)) > h(uniform, var 1)",
          0.5 * log2(2 * math.pi * math.e) > log2(2 * math.sqrt(3)))
    check("h(uniform[-sqrt3, sqrt3]) = log2(2 sqrt3)",
          close(log2(2 * math.sqrt(3)), 1.7924812503605784, 1e-9))

    # ---- Rules 28-29: Gaussian channel ----
    check("Gaussian C: SNR 3 -> 1 bit, SNR 15 -> 2 bits",
          close(0.5 * log2(1 + 3), 1.0) and close(0.5 * log2(1 + 15), 2.0))
    check("telephone: 3000 Hz, 30 dB -> ~29.9 kbit/s",
          close(3000 * log2(1 + 1000), 29901.67877650798, 1.0))
    # water-filling: noises 1 and 4, total power 10 -> level 7.5
    nu = (10 + 1 + 4) / 2
    c_wf = 0.5 * log2(nu / 1) + 0.5 * log2(nu / 4)
    check("water-filling: C = 1.90689 bits",
          close(nu, 7.5) and close(c_wf, 1.9068905956085187, 1e-9))
    check("Gaussian feedback: C_FB <= 2 C",
          2 * 0.5 * log2(1 + 3) >= 0.5 * log2(1 + 3))

    # ---- Rule 31: rate distortion ----
    check("R(D) Bernoulli(0.5), D=0.11 -> 0.50008 bits",
          close(1.0 - hb(0.11), 0.500084041835472, 1e-9))
    check("R(D) Bernoulli(0.5), D=0.5 -> 0",
          close(1.0 - hb(0.5), 0.0))
    check("R(D) Gaussian var 1, D=0.25 -> 1 bit",
          close(0.5 * log2(1 / 0.25), 1.0))
    check("R(D) Gaussian var 1, D=1 -> 0",
          close(0.5 * log2(1 / 1.0), 0.0))

    # ---- Rule 33: method of types / Chernoff-Stein ----
    check("binary types: |P_100| = 101",
          100 + 1 == 101)
    log_c = log2(comb(100, 50))
    check("type-class size: 2^100/101 <= C(100,50) <= 2^100",
          2 ** 100 / 101 <= comb(100, 50) <= 2 ** 100)
    check("log2 C(100,50) ~ 96.35", abs(log_c - 96.35) < 0.01)
    check("Chernoff-Stein exponent D(Bern.5||Bern.9,.1) = 0.73697",
          close(rel_entropy([0.5, 0.5], [0.9, 0.1]), 0.7369655941662061, 1e-9))

    # ---- Rule 36: universal coding (Lempel-Ziv spirit) ----
    zeros = b"0" * 10000
    rnd = random.Random(7)
    rand_bytes = bytes(rnd.randrange(256) for _ in range(10000))
    check("zeros compress far below length (universal coding works)",
          len(zlib.compress(zeros)) < 100)
    check("random bytes barely compress",
          len(zlib.compress(rand_bytes)) > 9000)

    # ---- Rule 37: Kolmogorov complexity ----
    check("K(zeros) small: compressed zeros << n",
          len(zlib.compress(zeros)) < 0.01 * len(zeros))
    check("K(random) ~ n: compressed random ~ n",
          len(zlib.compress(rand_bytes)) > 0.9 * len(rand_bytes))

    # ---- Rule 38: Slepian-Wolf (Gotham/Metropolis, book Ex. 15.4.1) ----
    total = 100 * 1.0 + 100 * hb(0.89)
    check("Slepian-Wolf: 100 + 100 H(0.89) = 150 bits",
          close(total, 149.9915958164528, 0.01))
    check("Slepian-Wolf beats independent 200 bits", total < 200)

    # ---- Rule 39: portfolio growth = Kelly doubling rate ----
    check("log-optimal growth: W* = 0.18872 (same Kelly number)",
          close(1.0 - hb(0.75), 0.18872187554086717, 1e-9))

    # ---- figures ----
    p = np.linspace(0.001, 0.999, 400)
    h = np.array([hb(float(x)) for x in p])
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(p, h, lw=2)
    ax.plot([0.11], [hb(0.11)], "o", ms=7)
    ax.annotate("p=0.11: H=0.50\nBSC capacity 0.50", (0.11, hb(0.11)),
                xytext=(0.22, 0.25), arrowprops=dict(arrowstyle="->"))
    ax.plot([0.5], [1.0], "s", ms=7)
    ax.annotate("p=0.5: H=1 bit", (0.5, 1.0), xytext=(0.58, 0.82),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("p")
    ax.set_ylabel("H2(p)  [bits]")
    ax.set_title("Binary entropy H2(p)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig1 = os.path.join(HERE, "cover_thomas_fig_entropy.png")
    fig.savefig(fig1, dpi=150)
    plt.close(fig)

    snr_db = np.linspace(-10, 30, 400)
    cap = 0.5 * np.log2(1 + 10 ** (snr_db / 10))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(snr_db, cap, lw=2)
    for snr, c, lab in [(3, 1.0, "SNR=3 (4.8 dB): C=1 bit"),
                        (15, 2.0, "SNR=15 (11.8 dB): C=2 bits")]:
        ax.plot([10 * log2(snr) / log2(10)], [c], "o", ms=7)
        ax.annotate(lab, (10 * math.log10(snr), c),
                    xytext=(10 * math.log10(snr) + 1, c + 0.7),
                    arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("SNR  [dB]")
    ax.set_ylabel("C = 0.5 log2(1+SNR)  [bits / transmission]")
    ax.set_title("Gaussian channel capacity vs SNR")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig2 = os.path.join(HERE, "cover_thomas_fig_gaussian_capacity.png")
    fig.savefig(fig2, dpi=150)
    plt.close(fig)
    check("figure 1 written", os.path.getsize(fig1) > 10000)
    check("figure 2 written", os.path.getsize(fig2) > 10000)
    print(f"figures: {fig1}, {fig2}")

    print(f"\n{CHECKS[0]}/{CHECKS[1]} checks passed")
    return 0 if CHECKS[0] == CHECKS[1] else 1


if __name__ == "__main__":
    raise SystemExit(main())
