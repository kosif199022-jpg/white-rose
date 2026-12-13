#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Landau & Lifshitz Classical Theory of Fields lesson.
Fig 1: dipole angular pattern vs ultrarelativistic beamed pattern.
Fig 2: synchrotron spectral function F(xi) vs xi = omega / omega_c.
Run: python3 landau_lifshitz_make_figs.py
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import quad
from scipy.special import kv

# ---------------- Fig 1: radiation patterns (polar) ----------------
theta = np.linspace(0, 2 * np.pi, 2000)
dipole = np.sin(theta) ** 2                      # dI/dOmega ~ sin^2 th
gamma = 10.0
beta = np.sqrt(1 - 1 / gamma**2)
# ultrarelativistic charge, acceleration perp to velocity, in orbital plane:
# dP/dOmega ~ (1-beta cos th)^-3 * (1 - sin^2 th / (gamma^2 (1-beta cos th)^2))
den = 1 - beta * np.cos(theta)
beamed = den**-3 * (1 - np.sin(theta) ** 2 / (gamma**2 * den**2))
beamed = np.clip(beamed, 0, None)
beamed = beamed / beamed.max()
dipole_n = dipole / dipole.max()

fig = plt.figure(figsize=(7, 7))
ax = fig.add_subplot(111, polar=True)
ax.plot(theta, dipole_n, label="dipole: sin^2 theta (max at 90 deg)", lw=2)
ax.plot(theta, beamed, label="ultrarelativistic, gamma=10 (beamed forward)", lw=2)
ax.set_title("Radiation angular pattern: dipole vs relativistically beamed",
             fontsize=12)
ax.legend(loc="upper right", fontsize=9)
ax.set_rticks([0.25, 0.5, 0.75, 1.0])
fig.tight_layout()
fig.savefig("landau_fig_radiation_pattern.png", dpi=150)
plt.close(fig)

# ---------------- Fig 2: synchrotron spectrum ----------------
def F(xi):
    if xi <= 0:
        return 0.0
    val, _ = quad(lambda y: kv(5.0 / 3.0, y), xi, np.inf, limit=200)
    return xi * val

xis = np.linspace(0.01, 3.0, 120)
Fs = np.array([F(x) for x in xis])
ipeak = int(np.argmax(Fs))
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(xis, Fs, lw=2)
ax.axvline(xis[ipeak], ls="--", lw=1)
ax.plot([xis[ipeak]], [Fs[ipeak]], "o")
ax.annotate(f"peak near xi = {xis[ipeak]:.2f}",
            (xis[ipeak], Fs[ipeak]), textcoords="offset points",
            xytext=(10, -25), fontsize=10)
ax.set_xlabel("xi = omega / omega_c")
ax.set_ylabel("F(xi) = xi * integral_xi^inf K_{5/3}(y) dy")
ax.set_title("Synchrotron spectrum: most power near the critical frequency")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("landau_fig_synchrotron_spectrum.png", dpi=150)
plt.close(fig)
print("figures written")
