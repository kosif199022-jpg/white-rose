"""Generate the two figures for the Sternberg Lie Algebras lesson.

fig1: A2 root system (hexagon) + B2 root system (square + diagonals).
fig2: sl(2) weight diagram for rho_4 + Casimir eigenvalue curve 0.5*lam*(lam+2).
Run: python3 sternberg_make_figs.py -> writes sternberg_fig_roots.png
      + sternberg_fig_sl2_weights.png
"""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# ---------------- fig 1: A2 and B2 root systems ----------------
fig, axes = plt.subplots(1, 2, figsize=(10, 5), dpi=150)

# A2: 6 roots on the unit circle at multiples of 60 degrees
ax = axes[0]
a1 = np.array([1.0, 0.0])
a2 = np.array([-0.5, math.sqrt(3) / 2])
roots_a2 = []
for c1 in (-1, 0, 1):
    for c2 in (-1, 0, 1):
        v = c1 * a1 + c2 * a2
        if abs(np.linalg.norm(v) - 1) < 1e-9:
            roots_a2.append(v)
for v in roots_a2:
    ax.annotate("", xy=v, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="tab:blue", lw=1.6))
    ax.plot([v[0]], [v[1]], "o", color="tab:blue", ms=5)
ax.annotate("", xy=1.15 * a1, xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="crimson", lw=2.2))
ax.annotate("", xy=1.15 * a2, xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="crimson", lw=2.2))
ax.text(1.22, 0.05, "a1", color="crimson", fontsize=12)
ax.text(-0.62, 1.08, "a2", color="crimson", fontsize=12)
ax.set_xlim(-1.4, 1.4)
ax.set_ylim(-1.4, 1.4)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title("A2 root system: 6 roots, Cartan [[2,-1],[-1,2]]", fontsize=11)
ax.set_xlabel("simple roots a1, a2 in red")

# B2: 4 short roots +-e1, +-e2 and 4 long roots +-e1+-e2
ax = axes[1]
short = [np.array([1, 0]), np.array([-1, 0]), np.array([0, 1]), np.array([0, -1])]
long = [np.array([1, 1]), np.array([1, -1]), np.array([-1, 1]), np.array([-1, -1])]
for v in short:
    ax.annotate("", xy=v, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="tab:blue", lw=1.6))
    ax.plot([v[0]], [v[1]], "o", color="tab:blue", ms=5)
for v in long:
    ax.annotate("", xy=v, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="tab:green", lw=1.6))
    ax.plot([v[0]], [v[1]], "s", color="tab:green", ms=5)
b1 = np.array([1, -1], dtype=float)
b2 = np.array([0, 1], dtype=float)
ax.annotate("", xy=1.15 * b1, xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="crimson", lw=2.2))
ax.annotate("", xy=1.15 * b2, xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="crimson", lw=2.2))
ax.text(1.22, -1.25, "b1", color="crimson", fontsize=12)
ax.text(0.08, 1.25, "b2", color="crimson", fontsize=12)
ax.set_xlim(-1.6, 1.6)
ax.set_ylim(-1.6, 1.6)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title("B2 root system: 8 roots, Cartan [[2,-1],[-2,2]]", fontsize=11)
ax.set_xlabel("short roots blue, long roots green, simples red")

fig.tight_layout()
fig.savefig("sternberg_fig_roots.png")
print("saved sternberg_fig_roots.png")

# ---------------- fig 2: sl(2) weights + Casimir curve ----------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), dpi=150)

ax = axes[0]
weights = [4, 2, 0, -2, -4]
ax.scatter([0] * 5, weights, s=120, color="tab:blue", zorder=3)
for w in weights:
    ax.text(0.12, w, f"{w}", fontsize=12, va="center")
for w0, w1 in zip(weights[:-1], weights[1:]):
    ax.annotate("", xy=(0, w1), xytext=(0, w0),
                arrowprops=dict(arrowstyle="->", color="tab:orange", lw=1.8,
                                connectionstyle="arc3,rad=0.35"))
    ax.annotate("", xy=(0, w0), xytext=(0, w1),
                arrowprops=dict(arrowstyle="->", color="tab:green", lw=1.8,
                                connectionstyle="arc3,rad=-0.35"))
ax.text(0.55, 3.0, "f lowers", color="tab:orange", fontsize=10)
ax.text(-1.15, -3.0, "e raises", color="tab:green", fontsize=10)
ax.set_xlim(-1.3, 1.3)
ax.set_ylim(-5, 5)
ax.set_xticks([])
ax.set_ylabel("weight (eigenvalue of h)")
ax.set_title("Weights of rho_4 (dim 5)", fontsize=11)
ax.grid(True, alpha=0.3, axis="y")

ax = axes[1]
lam = np.arange(0, 7)
cas = 0.5 * lam * (lam + 2)
ax.plot(lam, cas, "o-", color="tab:blue", lw=2)
for x, y in zip(lam, cas):
    ax.text(x + 0.12, y + 0.4, f"{y:g}", fontsize=9)
ax.set_xlabel("highest weight lambda")
ax.set_ylabel("Casimir eigenvalue")
ax.set_title("Casimir on rho_lam: (1/2) lam (lam+2)", fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_xticks(lam)

fig.tight_layout()
fig.savefig("sternberg_fig_sl2_weights.png")
print("saved sternberg_fig_sl2_weights.png")
