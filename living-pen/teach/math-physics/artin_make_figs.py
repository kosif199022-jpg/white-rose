"""Generate the two figures for the Artin Galois-theory lesson.

fig1: lattice of intermediate fields Q(4th-root-2, i) over Q (degree 8, D4).
fig2: 17th roots of unity (blue dots) + 5th roots (red squares) on the unit circle.
Run: python3 artin_make_figs.py  -> writes artin_fig_lattice.png + artin_fig_roots_of_unity.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Circle

# ---------------- fig 1: intermediate-fields lattice ----------------
fig, ax = plt.subplots(figsize=(8.5, 6.5), dpi=150)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")
ax.set_title("Lattice of intermediate fields: Q(\u2074\u221a2, i) over Q\n(degree 8, Galois group D\u2084)",
             fontsize=13, pad=10)

def box(x, y, text):
    ax.text(x, y, text, ha="center", va="center", fontsize=10, zorder=3)
    # box sized to the text: fixed width/height in axes coords
    w, h = 0.20, 0.075
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.008,rounding_size=0.01",
                                fc="white", ec="black", lw=1, zorder=2))

def edge(p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color="gray", lw=1, zorder=1)

E = (0.50, 0.86)
L4, M4, R4 = (0.13, 0.63), (0.50, 0.63), (0.87, 0.63)
L2, M2, R2 = (0.13, 0.40), (0.50, 0.40), (0.87, 0.40)
Q = (0.50, 0.15)
for a, b in [(E, L4), (E, M4), (E, R4), (L4, R2), (M4, M2), (R4, M2),
             (L2, Q), (M2, Q), (R2, Q)]:
    edge(a, b)
box(*E, "E = Q(\u2074\u221a2, i)\ndegree 8")
box(*L4, "Q((1+i)\u2074\u221a2)\ndegree 4")
box(*M4, "Q(\u2074\u221a2)\ndegree 4")
box(*R4, "Q(i\u00b7\u2074\u221a2)\ndegree 4")
box(*L2, "Q(i)\ndegree 2")
box(*M2, "Q(\u221a2)\ndegree 2")
box(*R2, "Q(i\u221a2)\ndegree 2")
box(*Q, "Q\ndegree 1")
ax.text(0.5, 0.015,
        "Larger field above smaller field; every step has degree 2.\n"
        "Two more degree-4 fields exist: Q(\u221a2, i) and Q((1\u2212i)\u2074\u221a2).\n"
        "Q(i) sits inside Q(\u221a2, i), not inside the three degree-4 fields shown.",
        ha="center", va="bottom", fontsize=10)
fig.savefig("artin_fig_lattice.png", dpi=150)
plt.close(fig)
print("saved artin_fig_lattice.png")

# ---------------- fig 2: roots of unity ----------------
fig, ax = plt.subplots(figsize=(6.5, 6.5), dpi=150)
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-1.25, 1.25)
ax.set_ylim(-1.25, 1.25)
ax.set_title("17th roots of unity on the unit circle\n(degree 16 = 2\u2074, hence the 17-gon is constructible)",
             fontsize=12, pad=10)
circ = Circle((0, 0), 1, fill=False, ec="black", lw=1)
ax.add_patch(circ)
th17 = 2 * np.pi * np.arange(17) / 17
x17, y17 = np.cos(th17), np.sin(th17)
ax.plot([0] * 17, [0] * 17, lw=0)  # no-op, keeps structure clear
for x, y in zip(x17, y17):
    ax.plot([0, x], [0, y], color="#9ecae1", lw=0.7, zorder=1)
th5 = 2 * np.pi * np.arange(5) / 5
x5, y5 = np.cos(th5), np.sin(th5)
ax.scatter(x5, y5, marker="s", s=95, facecolors="none", edgecolors="red", linewidths=1.4,
           label="5th roots", zorder=3)
ax.scatter(x17, y17, s=55, color="#1f77b4", label="17th roots", zorder=4)
ax.scatter([1], [0], s=70, color="black", zorder=5)
ax.text(1.06, 0, "1", fontsize=12, va="center")
ax.legend(loc="lower left", fontsize=10)
fig.savefig("artin_fig_roots_of_unity.png", dpi=150)
plt.close(fig)
print("saved artin_fig_roots_of_unity.png")
