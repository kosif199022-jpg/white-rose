#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for Kittel 8th-ed. lesson (reader W10-443).
Fig 1: phonon dispersion - monatomic chain + diatomic chain (acoustic/optical gap).
Fig 2: Kronig-Penney bands (P = 3*pi/2) + free-electron Fermi sphere of Cu.
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------- Fig 1: phonon dispersion ----------------
C = 10.0            # N/m, nearest-neighbour force constant (as in demo)
M_SI = 28.085 * 1.66053906660e-27
M_GE = 72.63 * 1.66053906660e-27
a = 5.43e-10

K = np.linspace(-math.pi / a, math.pi / a, 601)
w_mono = 2 * math.sqrt(C / M_SI) * np.abs(np.sin(K * a / 2))
# diatomic chain, masses M1 (light, Si) and M2 (heavy, Ge), lattice period 2a
# omega^2 = C(1/M1+1/M2) +- C*sqrt((1/M1+1/M2)^2 - 4 sin^2(Ka)/(M1 M2))
s = 1 / M_SI + 1 / M_GE
disc = np.sqrt(s**2 - 4 * np.sin(K * a) ** 2 / (M_SI * M_GE))
w_ac = np.sqrt(C * (s - disc))
w_op = np.sqrt(C * (s + disc))

fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.plot(K * a / math.pi, w_mono / 1e13, label="monatomic chain (Si mass)", lw=2)
ax.plot(K * a / math.pi, w_ac / 1e13, label="diatomic: acoustic branch", lw=2)
ax.plot(K * a / math.pi, w_op / 1e13, label="diatomic: optical branch", lw=2)
ax.axvline(1.0, color="grey", ls="--", lw=1)
ax.axvline(-1.0, color="grey", ls="--", lw=1)
ax.text(0.55, 0.2, "zone boundary\nK = pi/a", fontsize=9, color="grey")
ax.set_xlabel("wavevector Ka / pi")
ax.set_ylabel("phonon frequency omega (10^13 rad/s)")
ax.set_title("Phonon dispersion: one atom per cell vs two atoms per cell")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/kittel_fig_phonon.png", dpi=150)
plt.close(fig)

# ---------------- Fig 2: Kronig-Penney bands + Fermi sphere ----------------
P = 3 * math.pi / 2
ka = np.linspace(0.01, 3 * math.pi, 3000)
f = (P / ka) * np.sin(ka) + np.cos(ka)
# band energy E = (hbar^2/2m a^2) * (Ka)^2 ; reduced-zone k from cos(ka)=f
ka_allowed = ka[np.abs(f) <= 1.0]
E_allowed = ka_allowed**2
k_red = np.arccos(np.clip([(P / x) * math.sin(x) + math.cos(x) for x in ka_allowed], -1, 1))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4))
ax1.scatter(k_red / math.pi, E_allowed, s=2, c="tab:blue")
ax1.set_xlabel("reduced wavevector ka / pi  (first Brillouin zone)")
ax1.set_ylabel("energy E / (hbar^2 / 2 m a^2)")
ax1.set_title("Kronig-Penney bands, P = 3 pi/2")
ax1.set_xlim(0, 1)
ax1.grid(alpha=0.3)
# Fermi sphere of Cu: k_F = 1.36e10 1/m; draw circle + square 1st BZ of fcc (111) cut
th = np.linspace(0, 2 * math.pi, 400)
ax2.plot(1.36 * np.cos(th), 1.36 * np.sin(th), lw=2, label="Fermi sphere, Cu (k_F = 1.36e10 1/m)")
bz = 1.85  # half-width of the (schematic) zone face in units of 1e10 1/m
ax2.add_patch(plt.Rectangle((-bz, -bz), 2 * bz, 2 * bz, fill=False, ls="--",
                            edgecolor="grey", label="1st Brillouin zone (schematic)"))
ax2.set_aspect("equal")
ax2.set_xlabel("k_x (10^10 1/m)")
ax2.set_ylabel("k_y (10^10 1/m)")
ax2.set_title("Fermi surface: filled states inside k_F")
ax2.legend(fontsize=8, loc="lower right")
ax2.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/kittel_fig_bands_fermi.png", dpi=150)
plt.close(fig)
print("figures written")
