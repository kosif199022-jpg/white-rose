#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Stillwell Algebraic Number Theory for Beginners lesson.
Fig 1: Gaussian-integer lattice, multiples of 3+i (norm 10) highlighted.
Fig 2: Pell hyperbola x^2 - 2y^2 = 1 with its integer solutions.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/home/hatch/workspace/living-pen-build/teach/math-physics"

# ---------------------------------------------------------------- Fig 1
fig, ax = plt.subplots(figsize=(7, 7))
pts = [(a, b) for a in range(-6, 7) for b in range(-6, 7)]
ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=18, c="#888888",
           label="Gaussian integers a + bi")
# multiples of 3+i: (3+i)(u+vi) = (3u - v, u + 3v)
mults = set()
for u in range(-3, 4):
    for v in range(-3, 4):
        m = (3 * u - v, u + 3 * v)
        if abs(m[0]) <= 6 and abs(m[1]) <= 6:
            mults.add(m)
ax.scatter([p[0] for p in mults], [p[1] for p in mults], s=70, c="#b00020",
           marker="s", label="multiples of 3 + i")
for p in [(3, 1), (1, 3), (-1, 3), (-3, -1)]:
    ax.annotate("%d%+di" % (p[0], p[1]), p,
                textcoords="offset points", xytext=(6, 4), fontsize=9)
th = [t * 2 * math.pi / 200 for t in range(201)]
ax.plot([math.sqrt(10) * math.cos(t) for t in th],
        [math.sqrt(10) * math.sin(t) for t in th],
        c="#1f77b4", ls="--", lw=1, label="circle |z| = sqrt(10)")
ax.axhline(0, c="k", lw=0.6)
ax.axvline(0, c="k", lw=0.6)
ax.set_aspect("equal")
ax.set_xlim(-6.5, 6.5)
ax.set_ylim(-6.5, 6.5)
ax.set_xlabel("Re")
ax.set_ylabel("Im")
ax.set_title("Gaussian integers: the sublattice (3 + i)Z[i], N(3 + i) = 10")
ax.legend(fontsize=9, loc="lower right")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/stillwell_ant_fig_gaussian_lattice.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- Fig 2
fig, ax = plt.subplots(figsize=(7, 5))
xs = [1 + t * 0.02 for t in range(0, 1200)]
ys = [math.sqrt((x * x - 1) / 2) for x in xs]
ax.plot(xs, ys, c="#1f77b4", lw=1.6, label="x^2 - 2y^2 = 1  (upper branch)")
ax.plot(xs, [-y for y in ys], c="#1f77b4", lw=1.6)
ax.plot(xs, [x / math.sqrt(2) for x in xs], c="#888888", ls=":", lw=1,
        label="asymptote y = x / sqrt(2)")
sols = [(1, 0), (3, 2), (17, 12)]
ax.scatter([s[0] for s in sols], [s[1] for s in sols], s=60,
           c="#b00020", zorder=5, label="integer solutions")
for s in sols:
    ax.annotate("(%d, %d)" % s, s, textcoords="offset points",
                xytext=(6, 2), fontsize=10)
ax.set_xlim(0, 25)
ax.set_ylim(-2, 16)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Pell equation x^2 - 2y^2 = 1: solutions (3,2), (17,12), (99,70), ...")
ax.legend(fontsize=9, loc="upper left")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/stillwell_ant_fig_pell.png", dpi=150)
plt.close(fig)
print("figures written")
