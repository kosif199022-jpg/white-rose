#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Crawford lesson (regenerated on disk)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/home/hatch/workspace/living-pen-build/teach/math-physics/"


def sieve(n):
    s = [True] * (n + 1)
    s[0] = s[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, n + 1, i):
                s[j] = False
    return [i for i, v in enumerate(s) if v]


# Fig 1: prime counting pi(x) up to 100 (Ch2 sieve)
primes = sieve(100)
xs = list(range(0, 101))
pi = [sum(1 for p in primes if p <= x) for x in xs]
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.step(xs, pi, where="post", linewidth=2)
ax.scatter([100], [25], s=60, zorder=3)
ax.annotate("pi(100) = 25", (100, 25), xytext=(50, 13),
            arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("x")
ax.set_ylabel("pi(x)")
ax.set_title("Prime counting: pi(x) up to 100 (sieve)")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(OUT + "crawford_fig_sieve.png", dpi=150)
plt.close(fig)

# Fig 2: modular cycles (Ch12): 5^k mod 7 (period 6) and 7^n mod 10 (period 4)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.8))
k = list(range(13))
a1.plot(k, [pow(5, i, 7) for i in k], marker="o")
a1.set_xticks(k)
a1.set_title("5^k mod 7 (period 6)")
a1.set_xlabel("k")
a1.grid(True, alpha=0.3)
n = list(range(13))
a2.plot(n, [pow(7, i, 10) for i in n], marker="s")
a2.set_xticks(n)
a2.set_title("7^n mod 10 (period 4)")
a2.set_xlabel("n")
a2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(OUT + "crawford_fig_modcycle.png", dpi=150)
plt.close(fig)
print("figures written")
