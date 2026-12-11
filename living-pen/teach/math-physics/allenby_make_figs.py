# -*- coding: utf-8 -*-
"""Figure 1: Gaussian integer lattice Z[i], coloured by norm N(a+bi)=a^2+b^2.
Units (+-1,+-i) starred; 1+i (norm 2), 2+-i (norm 5) and the inert prime 3 (norm 9) marked.
Figure 2: y = x^5 - 4x + 2 with its three real zeros (about -1.52, 0.51, 1.24):
exactly two non-real zeros, so Gal(S_f/Q) = S5 (Allenby 7.11.4)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------- Figure 1: Gaussian integers ----------------
fig, ax = plt.subplots(figsize=(7, 7))
pts = [(a, b) for a in range(-5, 6) for b in range(-5, 6)]
norms = [a * a + b * b for a, b in pts]
sc = ax.scatter([p[0] for p in pts], [p[1] for p in pts], c=norms,
                cmap="viridis", s=90, edgecolors="k", linewidths=0.4, zorder=3)
for r in (np.sqrt(2), np.sqrt(5), np.sqrt(13)):
    ax.add_patch(plt.Circle((0, 0), r, fill=False, color="crimson",
                            linestyle="--", linewidth=1.0, zorder=2))
units = [(1, 0), (-1, 0), (0, 1), (0, -1)]
ax.scatter([p[0] for p in units], [p[1] for p in units], marker="*",
           s=420, color="gold", edgecolors="k", linewidths=0.8, zorder=4)
for (a, b), lab, off in [((1, 1), "1+i  N=2", (-52, 8)), ((2, 1), "2+i  N=5", (8, 6)),
                    ((2, -1), "2-i  N=5", (8, -14)), ((3, 0), "3 inert  N=9", (8, 6)),
                    ((1, 0), "unit 1", (8, -16)), ((0, 1), "unit i", (-62, -2))]:
    ax.annotate(lab, (a, b), textcoords="offset points",
                xytext=off, fontsize=10)
ax.set_title("Gaussian integers Z[i]: points coloured by norm N(a+bi) = a\u00b2+b\u00b2",
             fontsize=12)
ax.set_xlabel("Re", fontsize=11)
ax.set_ylabel("Im", fontsize=11)
ax.set_aspect("equal")
ax.set_xlim(-5.6, 5.6)
ax.set_ylim(-5.6, 5.6)
ax.grid(True, alpha=0.3)
plt.colorbar(sc, ax=ax, label="norm")
plt.tight_layout()
plt.savefig("allenby_fig_gaussian_lattice.png", dpi=150)
plt.close()

# ---------------- Figure 2: the quintic x^5 - 4x + 2 ----------------
x = np.linspace(-2.0, 2.0, 800)
y = x ** 5 - 4 * x + 2
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(x, y, color="navy", linewidth=2)
ax.axhline(0, color="k", linewidth=0.8)
ax.axvline(0, color="k", linewidth=0.8)
roots = np.roots([1, 0, 0, 0, -4, 2])
real_roots = sorted(float(z.real) for z in roots if abs(z.imag) < 1e-8)
ax.scatter(real_roots, [0] * len(real_roots), color="crimson", s=70, zorder=5)
for r in real_roots:
    ax.annotate(f"{r:.2f}", (r, 0), textcoords="offset points",
                xytext=(4, 10), fontsize=10, color="crimson")
ax.set_title("y = x\u2075 \u2212 4x + 2: three real zeros, two non-real zeros",
             fontsize=12)
ax.set_xlabel("x", fontsize=11)
ax.set_ylabel("y", fontsize=11)
ax.set_xlim(-2, 2)
ax.set_ylim(-6, 6)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("allenby_fig_quintic.png", dpi=150)
plt.close()
print("figures written")
