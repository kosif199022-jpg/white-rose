#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Sakurai (3rd ed.) lesson. Run: python3 sakurai_make_figs.py"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Figure 1: spin-1/2 rotation — amplitude cos(theta/2), probability cos^2(theta/2)
th = np.linspace(0, 4 * np.pi, 2001)
amp = np.cos(th / 2)
prob = np.cos(th / 2) ** 2
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(th, amp, label="amplitude <+|D_y(theta)|+> = cos(theta/2)")
ax.plot(th, prob, label="probability P(Sz=+) = cos^2(theta/2)")
ax.axhline(0, color="k", lw=0.6)
for x, lab in [(2 * np.pi, "2pi: amplitude -1"), (4 * np.pi, "4pi: amplitude +1")]:
    ax.axvline(x, color="gray", ls="--", lw=0.8)
    ax.annotate(lab, (x, 0.92), fontsize=9, ha="center")
ax.set_xlabel("rotation angle theta (radians)")
ax.set_ylabel("amplitude / probability")
ax.set_title("Spin-1/2 rotation about y: the spinor needs 4pi to return")
ax.set_xticks([0, np.pi, 2 * np.pi, 3 * np.pi, 4 * np.pi])
ax.set_xticklabels(["0", "pi", "2pi", "3pi", "4pi"])
ax.legend(fontsize=9, loc="lower left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("sakurai_fig_spinor_4pi.png", dpi=150)
plt.close(fig)

# ---- Figure 2: first Born differential cross section, Yukawa potential
# f^(1)(theta) = -2 m V0 / (mu^2 + q^2), q = 2 k sin(theta/2); m = hbar = 1
mu, V0 = 0.5, 0.7
ths = np.linspace(0.01, np.pi, 2000)
fig, ax = plt.subplots(figsize=(8, 4.6))
for k in [0.5, 2.0, 5.0]:
    q = 2 * k * np.sin(ths / 2)
    f = -2 * V0 / (mu * mu + q * q)
    ax.plot(np.degrees(ths), np.abs(f) ** 2, label=f"k = {k}")
ax.set_yscale("log")
ax.set_xlabel("scattering angle theta (degrees)")
ax.set_ylabel("d sigma / d Omega  (1st Born, Yukawa)")
ax.set_title("Yukawa scattering, first Born approximation: forward peak grows with k")
ax.legend(fontsize=9)
ax.grid(alpha=0.3, which="both")
fig.tight_layout()
fig.savefig("sakurai_fig_yukawa_born.png", dpi=150)
plt.close(fig)
print("figures written")
