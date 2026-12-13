#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the Stewart Precalculus lesson (own plots, no book images)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Fig 1: harmonic motion ----
# (a) y = 3 sin(2x - pi/3): amplitude 3, period pi, phase shift pi/6
# (b) spring y = 10 sin(4 pi t) and its damped cousin with envelope +-10 e^{-0.5 t}
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

ax = axes[0]
x = np.linspace(-0.5, 4.5, 600)
y = 3 * np.sin(2 * x - np.pi / 3)
ax.plot(x, y, color="#2c6e91", lw=2)
ax.axhline(0, color="k", lw=0.8)
ax.axvline(0, color="k", lw=0.8)
ax.axhline(3, color="#c0392b", ls="--", lw=1)
ax.axhline(-3, color="#c0392b", ls="--", lw=1)
ax.plot([np.pi / 6, np.pi / 6], [0, 3], color="#c0392b", ls=":", lw=1)
ax.plot(np.pi / 6, 0, "o", color="#c0392b")
ax.plot(5 * np.pi / 12, 3, "o", color="#c0392b")
ax.set_xlim(-0.5, 4.5)
ax.set_ylim(-3.6, 3.6)
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("y = 3 sin(2x - pi/3): amplitude 3, period pi,\nphase shift pi/6, max 3 at x = 5 pi/12")

ax = axes[1]
t = np.linspace(0, 3, 600)
ax.plot(t, 10 * np.sin(4 * np.pi * t), color="#2c6e91", lw=1.6,
        label="y = 10 sin 4 pi t (period 1/2 s)")
env = 10 * np.exp(-0.5 * t)
ax.plot(t, env, color="#c0392b", ls="--", lw=1)
ax.plot(t, -env, color="#c0392b", ls="--", lw=1)
ax.plot(t, 10 * np.exp(-0.5 * t) * np.sin(4 * np.pi * t), color="#c0392b", lw=1.2,
        label="damped: 10 e^{-0.5 t} sin 4 pi t")
ax.axhline(0, color="k", lw=0.8)
ax.set_xlim(0, 3)
ax.set_ylim(-11, 11)
ax.set_xlabel("t (s)")
ax.set_ylabel("y")
ax.set_title("Simple vs damped harmonic motion")
ax.legend(fontsize=8, loc="upper right")

fig.tight_layout()
fig.savefig("stewart_precalculus_fig_harmonic.png", dpi=150)
plt.close(fig)

# ---- Fig 2: the three conics ----
fig, ax = plt.subplots(figsize=(7, 7))
# parabola x^2 = 8y  (focus (0,2), directrix y = -2)
xs = np.linspace(-6, 6, 400)
ax.plot(xs, xs ** 2 / 8, color="#2c6e91", lw=2, label="parabola x^2 = 8y")
ax.plot(0, 2, "o", color="#2c6e91")
ax.annotate("focus (0, 2)", (0, 2), xytext=(1.2, 3.2), fontsize=9)
ax.axhline(-2, color="#2c6e91", ls="--", lw=1)
ax.annotate("directrix y = -2", (3.4, -2.3), fontsize=9, color="#2c6e91")
# ellipse x^2/25 + y^2/9 = 1  (foci (+-4, 0))
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(5 * np.cos(th), 3 * np.sin(th), color="#c0392b", lw=2,
        label="ellipse x^2/25 + y^2/9 = 1")
ax.plot([-4, 4], [0, 0], "o", color="#c0392b")
ax.annotate("foci (+-4, 0)", (-4, 0), xytext=(-5.8, -1.4), fontsize=9, color="#c0392b")
# hyperbola x^2/16 - y^2/9 = 1  (foci (+-5, 0), asymptotes y = +- (3/4) x)
xh = np.linspace(4, 8, 200)
ax.plot(xh, 3 * np.sqrt(xh ** 2 / 16 - 1), color="#27ae60", lw=2)
ax.plot(xh, -3 * np.sqrt(xh ** 2 / 16 - 1), color="#27ae60", lw=2)
ax.plot(-xh, 3 * np.sqrt(xh ** 2 / 16 - 1), color="#27ae60", lw=2)
ax.plot(-xh, -3 * np.sqrt(xh ** 2 / 16 - 1), color="#27ae60", lw=2,
        label="hyperbola x^2/16 - y^2/9 = 1")
xa = np.linspace(-8, 8, 100)
ax.plot(xa, 0.75 * xa, color="#27ae60", ls="--", lw=1)
ax.plot(xa, -0.75 * xa, color="#27ae60", ls="--", lw=1)
ax.plot([5, -5], [0, 0], "o", color="#27ae60")
ax.annotate("foci (+-5, 0)", (5, 0), xytext=(5.2, 1.2), fontsize=9, color="#27ae60")
ax.axhline(0, color="k", lw=0.8)
ax.axvline(0, color="k", lw=0.8)
ax.set_xlim(-8, 8)
ax.set_ylim(-6, 6)
ax.set_aspect("equal")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_title("Parabola, ellipse and hyperbola with foci and asymptotes")
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig("stewart_precalculus_fig_conics.png", dpi=150)
plt.close(fig)
print("wrote stewart_precalculus_fig_harmonic.png and stewart_precalculus_fig_conics.png")
