#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Kirillov Lie groups & Lie algebras lesson (own plots)."""
import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Fig 1: A2 root system (sl(3)): 6 roots, simple roots, Weyl chambers ----
a1 = np.array([1.0, 0.0])
a2 = np.array([-0.5, math.sqrt(3) / 2])
roots = {"a1": a1, "a2": a2, "a1+a2": a1 + a2,
         "-a1": -a1, "-a2": -a2, "-(a1+a2)": -(a1 + a2)}
fig, ax = plt.subplots(figsize=(7, 7))
# Weyl chamber walls: lines orthogonal to each root (6 lines -> 6 chambers)
for ang in range(6):
    t = math.radians(30 + 60 * ang)
    d = np.array([math.cos(t), math.sin(t)])
    ax.plot([-1.35 * d[0], 1.35 * d[0]], [-1.35 * d[1], 1.35 * d[1]],
            color="#bbbbbb", lw=0.8, zorder=1)
for name, r in roots.items():
    simple = name in ("a1", "a2")
    ax.annotate("", xy=r, xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", lw=2.2 if simple else 1.6,
                                color="#c0392b" if simple else "#2c6e91"))
    lab = r * 1.22
    ax.text(lab[0], lab[1], name, fontsize=12,
            ha="center", va="center",
            color="#c0392b" if simple else "#2c6e91",
            fontweight="bold" if simple else "normal")
ax.plot(0, 0, "ko", ms=5)
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-1.5, 1.5)
ax.set_aspect("equal")
ax.set_xlabel("h*  (real span of the roots)")
ax.set_ylabel("")
ax.set_title("Root system A2 (sl(3,C)): 6 roots, simple roots in red,\n"
             "grey lines are the Weyl-chamber walls (6 chambers)")
ax.grid(True, alpha=0.25)
fig.tight_layout()
fig.savefig("kirillov_fig_a2_roots.png", dpi=150)
print("saved kirillov_fig_a2_roots.png")

# ---- Fig 2: sl(2) weight ladder of V5 + spherical Laplacian spectrum ----
fig2, (axl, axr) = plt.subplots(1, 2, figsize=(11, 5))
# left: weight ladder V5: weights 5,3,1,-1,-3,-5 ; f lowers, e raises
weights = [5, 3, 1, -1, -3, -5]
for w in weights:
    axl.plot([0, 1], [w, w], "o-", color="#2c6e91", lw=2, ms=7)
    axl.text(1.12, w, "v,  weight %d" % w, va="center", fontsize=10)
for w0, w1 in zip(weights[:-1], weights[1:]):
    axl.annotate("", xy=(0.5, w1), xytext=(0.5, w0),
                 arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.6))
    axl.annotate("", xy=(0.5, w0), xytext=(0.5, w1),
                 arrowprops=dict(arrowstyle="->", color="#27ae60", lw=1.2))
axl.text(0.5, 6.3, "f lowers (red)  /  e raises (green)", ha="center", fontsize=10)
axl.set_xlim(-0.3, 2.1)
axl.set_ylim(-6.5, 7)
axl.set_xticks([])
axl.set_ylabel("weight (eigenvalue of h)")
axl.set_title("Weight ladder of V5, dim 6\nsl(2,C) irreducible, highest weight 5")
axl.grid(True, axis="y", alpha=0.25)
# right: spherical Laplacian eigenvalues -k(k+1), multiplicity 2k+1
ks = np.arange(0, 7)
eigs = -ks * (ks + 1)
mults = 2 * ks + 1
bars = axr.bar([str(k) for k in ks], eigs, color="#2c6e91")
for k, e, m in zip(ks, eigs, mults):
    if k == 0:
        axr.text(k, 0.8, "mult %d" % m, ha="center", va="bottom",
                 fontsize=9, color="#2c6e91", fontweight="bold")
    else:
        axr.text(k, e + 0.3, "mult %d" % m, ha="center", va="bottom",
                 fontsize=8, color="white", fontweight="bold")
axr.set_ylim(-46, 2)
axr.set_xlabel("k")
axr.set_ylabel("eigenvalue")
axr.set_title("Spherical Laplacian on S^2:\nlambda_k = -k(k+1), multiplicity 2k+1")
axr.grid(True, axis="y", alpha=0.25)
fig2.tight_layout()
fig2.savefig("kirillov_fig_weights_laplacian.png", dpi=150)
print("saved kirillov_fig_weights_laplacian.png")
