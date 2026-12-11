#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Apostol Mathematical Analysis lesson (own plots)."""
import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Fig 1: Fourier partial sums of the square wave (Gibbs phenomenon) ----
x = np.linspace(-np.pi, np.pi, 2001)
ideal = np.sign(np.sin(x))
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(x, ideal, "k--", lw=1.2, label="square wave")
for N, color in [(1, "#2c6e91"), (3, "#c0392b"), (9, "#27ae60"), (25, "#8e44ad")]:
    s = np.zeros_like(x)
    for k in range(N):
        n = 2 * k + 1
        s += 4 / (np.pi * n) * np.sin(n * x)
    ax.plot(x, s, color=color, lw=1.1, label=f"S_{2 * N - 1} (N={N})")
ax.set_xlim(-np.pi, np.pi)
ax.set_ylim(-1.5, 1.5)
ax.set_xlabel("x")
ax.set_ylabel("S_N(x)")
ax.set_title("Fourier partial sums of the square wave (Gibbs phenomenon)")
ax.legend(loc="lower right", fontsize=9)
fig.tight_layout()
fig.savefig("apostol_fig_fourier.png", dpi=150)
print("saved apostol_fig_fourier.png")

# ---- Fig 2: Taylor polynomials of e^x about 0 ----
x2 = np.linspace(-1, 1, 400)
fig2, ax2 = plt.subplots(figsize=(10, 5))
ax2.plot(x2, np.exp(x2), "k", lw=1.8, label="e^x")
for deg, color in [(1, "#2c6e91"), (2, "#c0392b"), (3, "#27ae60"), (5, "#8e44ad")]:
    p = np.zeros_like(x2)
    for k in range(deg + 1):
        p += x2 ** k / math.factorial(k)
    ax2.plot(x2, p, color=color, lw=1.1, label=f"degree {deg}")
ax2.set_xlim(-1, 1)
ax2.set_ylim(0, 3)
ax2.set_xlabel("x")
ax2.set_ylabel("y")
ax2.set_title("Taylor polynomials of e^x about 0")
ax2.legend(loc="upper left", fontsize=9)
fig2.tight_layout()
fig2.savefig("apostol_fig_taylor.png", dpi=150)
print("saved apostol_fig_taylor.png")
