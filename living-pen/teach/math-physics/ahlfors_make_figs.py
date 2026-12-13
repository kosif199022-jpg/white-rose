#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Ahlfors Complex Analysis lesson (own plots)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Fig 1: Mobius map w = (z - i)/(z + i): upper half-plane -> unit disk ----
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax = axes[0]
for xv in np.linspace(-3, 3, 13):
    ys = np.linspace(0.05, 3, 200)
    ax.plot(np.full_like(ys, xv), ys, color="#2c6e91", lw=0.8)
for yv in np.linspace(0.2, 3, 15):
    xs = np.linspace(-3, 3, 200)
    ax.plot(xs, np.full_like(xs, yv), color="#c0392b", lw=0.8)
ax.axhline(0, color="k", lw=1)
ax.set_xlim(-3, 3); ax.set_ylim(0, 3)
ax.set_aspect("equal"); ax.set_title("z-plane: Im z > 0")
ax.set_xlabel("Re z"); ax.set_ylabel("Im z")

ax = axes[1]
for xv in np.linspace(-3, 3, 13):
    ys = np.linspace(0.05, 3, 200)
    w = (xv + 1j * ys - 1j) / (xv + 1j * ys + 1j)
    ax.plot(w.real, w.imag, color="#2c6e91", lw=0.8)
for yv in np.linspace(0.2, 3, 15):
    xs = np.linspace(-3, 3, 200)
    w = (xs + 1j * yv - 1j) / (xs + 1j * yv + 1j)
    ax.plot(w.real, w.imag, color="#c0392b", lw=0.8)
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(th), np.sin(th), "k", lw=1.2)
ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1)
ax.set_aspect("equal"); ax.set_title("w-plane: |w| < 1")
ax.set_xlabel("Re w"); ax.set_ylabel("Im w")
fig.suptitle("Mobius map w = (z - i) / (z + i)")
fig.tight_layout()
fig.savefig("ahlfors_fig_moebius.png", dpi=150)
print("saved ahlfors_fig_moebius.png")

# ---- Fig 2: phase portrait of f(z) = 1/(z^2+1), poles at +-i ----
n = 500
xs = np.linspace(-2.5, 2.5, n)
ys = np.linspace(-2.5, 2.5, n)
X, Y = np.meshgrid(xs, ys)
Z = X + 1j * Y
F = 1 / (Z ** 2 + 1)
phase = np.angle(F)
mag = np.abs(F)
light = 0.35 + 0.65 * (1 - 1 / (1 + np.log1p(mag)))
fig, ax = plt.subplots(figsize=(6, 6))
ax.imshow(np.mod(phase, 2 * np.pi), extent=[-2.5, 2.5, -2.5, 2.5],
          origin="lower", cmap="hsv", alpha=light)
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(2 * np.cos(th), 2 * np.sin(th), "w", lw=1.6)
ax.plot([0], [1], "wx", ms=12, mew=2)
ax.plot([0], [-1], "wx", ms=12, mew=2)
ax.text(0.12, 1.05, "pole i", color="white", fontsize=11)
ax.text(0.12, -1.25, "pole -i", color="white", fontsize=11)
ax.text(1.55, 1.45, "|z| = 2", color="white", fontsize=11)
ax.set_xlim(-2.5, 2.5); ax.set_ylim(-2.5, 2.5)
ax.set_aspect("equal")
ax.set_title("Phase portrait of f(z) = 1 / (z^2 + 1)")
ax.set_xlabel("Re z"); ax.set_ylabel("Im z")
fig.tight_layout()
fig.savefig("ahlfors_fig_residue.png", dpi=150)
print("saved ahlfors_fig_residue.png")
