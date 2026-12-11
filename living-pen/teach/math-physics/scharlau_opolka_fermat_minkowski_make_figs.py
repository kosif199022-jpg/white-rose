#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Scharlau & Opolka lesson.
Fig 1: growth of the minimal Pell solution x1 (log10) vs d.
Fig 2: Minkowski's lattice-point disc for p=29 (x^2+y^2=29).
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def cf_sqrt(d):
    a0 = int(d ** 0.5)
    m, den, a = 0, 1, a0
    period = []
    while True:
        m = den * a - m
        den = (d - m * m) // den
        a = (a0 + m) // den
        period.append(a)
        if a == 2 * a0:
            break
    return a0, period


def convergents(a0, period, n):
    seq = [a0] + [period[i % len(period)] for i in range(n)]
    p_prev, p_cur = 1, seq[0]
    q_prev, q_cur = 0, 1
    for a in seq[1:]:
        p_prev, p_cur = p_cur, a * p_cur + p_prev
        q_prev, q_cur = q_cur, a * q_cur + q_prev
    return p_cur, q_cur


def pell_min_x(d):
    a0, period = cf_sqrt(d)
    L = len(period)
    if L % 2 == 0:
        x, _ = convergents(a0, period, L - 1)
    else:
        x, _ = convergents(a0, period, 2 * L - 1)
    return x


# ---------------------------------------------------------- Fig 1: Pell growth
ds, logs = [], []
for d in range(2, 100):
    r = int(d ** 0.5)
    if r * r == d:
        continue
    ds.append(d)
    logs.append(math.log10(pell_min_x(d)))
ds = np.array(ds)
logs = np.array(logs)

fig, ax = plt.subplots(figsize=(9, 4.6))
ax.bar(ds, logs, width=0.85, color="#7a5c2e")
i61 = list(ds).index(61)
ax.bar([61], [logs[i61]], width=0.85, color="#a31621")
ax.annotate("d=61: x=1,766,319,049\n(log10 = 9.25)",
            xy=(61, logs[i61]), xytext=(72, 8.2),
            arrowprops=dict(arrowstyle="->", color="#a31621"),
            fontsize=10, color="#a31621")
ax.set_xlabel("d  (non-square, 2..99)")
ax.set_ylabel("log10 of minimal x in  x^2 - d y^2 = 1")
ax.set_title("Pell equation: the minimal solution explodes irregularly with d")
ax.set_xlim(0, 101)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "scharlau_fig_pell.png"), dpi=150)
print("wrote scharlau_fig_pell.png")

# ---------------------------------------------------------- Fig 2: Minkowski disc, p = 29
p = 29
u = 12  # 12^2 = 144 = -1 mod 29
r = 2 * math.sqrt(p / math.pi)
pts = [(x, y) for x in range(-8, 9) for y in range(-8, 9)
       if (y - u * x) % p == 0]
hit = [(5, 2), (5, -2), (-5, 2), (-5, -2), (2, 5), (2, -5), (-2, 5), (-2, -5)]

fig, ax = plt.subplots(figsize=(6.4, 6.4))
theta = np.linspace(0, 2 * np.pi, 400)
ax.plot(r * np.cos(theta), r * np.sin(theta), color="#a31621", lw=2,
        label=f"disc radius 2*sqrt(29/pi) = {r:.2f}")
ax.scatter([q[0] for q in pts], [q[1] for q in pts], s=42, color="#2e5a7a",
           zorder=3, label="lattice points  y = 12x (mod 29)")
ax.scatter([q[0] for q in hit], [q[1] for q in hit], s=110, color="#a31621",
           marker="*", zorder=4, label="x^2 + y^2 = 29")
ax.annotate("(5, 2): 25 + 4 = 29", xy=(5, 2), xytext=(3.2, 6.6),
            arrowprops=dict(arrowstyle="->", color="#a31621"),
            fontsize=11, color="#a31621")
ax.axhline(0, color="gray", lw=0.6)
ax.axvline(0, color="gray", lw=0.6)
ax.set_aspect("equal")
ax.set_xlim(-8.5, 8.5)
ax.set_ylim(-8.5, 8.5)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Minkowski's lattice-point theorem: the disc must contain\n"
             "a lattice point with x^2 + y^2 = 29")
ax.legend(loc="lower left", fontsize=9)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "scharlau_fig_minkowski.png"), dpi=150)
print("wrote scharlau_fig_minkowski.png")
