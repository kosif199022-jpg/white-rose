# -*- coding: utf-8 -*-
"""Generate the two figures for the Sachkov lesson."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------- Figure 1: Bell numbers vs the (5.8.5) asymptotic ----------
def stirling2(n, k):
    if k < 0 or k > n:
        return 0
    S = [[0] * (n + 1) for _ in range(n + 1)]
    S[0][0] = 1
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            S[i][j] = S[i - 1][j - 1] + j * S[i - 1][j]
    return S[n][k]


def bell(n):
    return sum(stirling2(n, k) for k in range(n + 1))


def lambert_w_r(m):
    # solve r e^r = m by Newton
    r = math.log(m)
    for _ in range(50):
        r = r - (r * math.exp(r) - m) / (math.exp(r) * (r + 1))
    return r


ns = list(range(1, 26))
B = [bell(n) for n in ns]
approx = []
for n in ns:
    r = lambert_w_r(n)
    approx.append(math.exp(n * (r + 1 / r - 1) - 1) / math.sqrt(r + 1))

plt.figure(figsize=(7.2, 4.6))
plt.semilogy(ns, B, "o-", label="Bell numbers B(n)")
plt.semilogy(ns, approx, "s--", label="Asymptotic (5.8.5)")
plt.xlabel("n")
plt.ylabel("value (log scale)")
plt.title("Bell numbers and the Moser-Wyman asymptotic (5.8.5)")
plt.legend()
plt.grid(True, which="both", alpha=0.3)
plt.tight_layout()
plt.savefig("sachkov_fig_bell.png", dpi=150)
plt.close()

# ---------- Figure 2: partitions p(n) vs Hardy-Ramanujan (5.6.1) ----------
def partitions_upto(N):
    p = [0] * (N + 1)
    p[0] = 1
    for i in range(1, N + 1):
        total = 0
        k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            g2 = k * (3 * k + 1) // 2
            if g1 > i and g2 > i:
                break
            sgn = (-1) ** (k + 1)
            if g1 <= i:
                total += sgn * p[i - g1]
            if g2 <= i:
                total += sgn * p[i - g2]
            k += 1
        p[i] = total
    return p


p = partitions_upto(100)
ns2 = list(range(1, 101))
hr = [(1 / (4 * math.sqrt(3) * n)) * math.exp(math.pi * math.sqrt(2 * n / 3)) for n in ns2]

plt.figure(figsize=(7.2, 4.6))
plt.semilogy(ns2, [p[n] for n in ns2], "o-", markersize=3, label="Partitions p(n)")
plt.semilogy(ns2, hr, "--", label="Hardy-Ramanujan (5.6.1)")
plt.xlabel("n")
plt.ylabel("value (log scale)")
plt.title("Partition numbers and the Hardy-Ramanujan formula (5.6.1)")
plt.legend()
plt.grid(True, which="both", alpha=0.3)
plt.tight_layout()
plt.savefig("sachkov_fig_partitions.png", dpi=150)
plt.close()

print("figures written")
print("p(100) =", p[100], " HR approx =", round(hr[99]), " ratio =", round(hr[99] / p[100], 4))
print("B(25) =", B[-1], " approx =", round(approx[-1]), " ratio =", round(approx[-1] / B[-1], 4))
