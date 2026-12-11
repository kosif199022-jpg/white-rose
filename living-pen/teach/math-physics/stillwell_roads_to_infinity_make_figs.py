#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Stillwell Roads to Infinity lesson (W10-413).
Fig 1: growth rates - the diagonal function n^n outgrows every n^k.
Fig 2: left, the Goodstein process for m=3 (values across bases 2..7);
right, the Hardy hierarchy H_omega, H_{omega*2}, H_{omega^2}."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Fig 1: growth rates (log scale) -------------------------------------
n = np.arange(1, 11)
fig, ax = plt.subplots(figsize=(8, 5))
for k, label in ((1, "n"), (2, "n^2"), (3, "n^3")):
    ax.plot(n, n ** k, marker="o", label=label)
ax.plot(n, 2.0 ** n, marker="s", label="2^n")
ax.plot(n, n.astype(float) ** n, marker="D", label="n^n  (diagonal)")
ax.set_yscale("log")
ax.set_xlabel("n")
ax.set_ylabel("value (log scale)")
ax.set_title("The diagonal function outgrows every listed power")
ax.legend()
ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "stillwell_fig_growth.png"), dpi=150)
plt.close(fig)

# --- Fig 2: Goodstein m=3 + Hardy hierarchy ------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
bases = np.arange(2, 8)
values = [3, 3, 3, 2, 1, 0]
ax1.bar(bases, values, color="#4a7fb5")
ax1.set_xticks(bases)
ax1.set_xlabel("base")
ax1.set_ylabel("value of m")
ax1.set_title("Goodstein process, m = 3")
ax1.set_ylim(0, 4)
for b, v in zip(bases, values):
    ax1.text(b, v + 0.15, str(v), ha="center")

nn = np.arange(1, 9)
ax2.plot(nn, 2 * nn, marker="o", label="H_omega(n) = 2n")
ax2.plot(nn, 4 * nn, marker="s", label="H_{omega*2}(n) = 4n")
ax2.plot(nn, nn * 2 ** nn, marker="D", label="H_{omega^2}(n) = n*2^n")
ax2.set_xlabel("n")
ax2.set_ylabel("value")
ax2.set_title("Hardy hierarchy: first rungs")
ax2.legend(fontsize=8)
ax2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "stillwell_fig_goodstein_hardy.png"), dpi=150)
plt.close(fig)
print("figures written")
