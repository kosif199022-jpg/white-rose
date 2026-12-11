"""Figures for the Axler MIRA lesson (math track, 2 figures)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from math import pi

# ---- Figure 1: Riemann/Darboux vs Lebesgue horizontal slicing ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# (a) Darboux sums for x^2 on [0,1] converging to 1/3
ns = np.arange(1, 101)
L = (2 * ns**2 - 3 * ns + 1) / (6 * ns**2)
U = (2 * ns**2 + 3 * ns + 1) / (6 * ns**2)
ax = axes[0]
ax.plot(ns, L, label="lower Darboux sum L", color="#1f77b4")
ax.plot(ns, U, label="upper Darboux sum U", color="#d62728")
ax.axhline(1 / 3, color="k", linestyle="--", label="integral = 1/3")
ax.set_xlabel("n (equal subintervals)")
ax.set_ylabel("Darboux sum")
ax.set_title("(a) Riemann: vertical slices squeeze to 1/3")
ax.legend(fontsize=8)
ax.set_xlim(1, 100)

# (b) Lebesgue: slice the RANGE of f(x)=x^2 horizontally; level sets
x = np.linspace(0, 1, 400)
ax = axes[1]
ax.plot(x, x**2, color="k", label="f(x) = x^2")
levels = np.linspace(0, 1, 9)
for y0, y1 in zip(levels[:-1], levels[1:]):
    xa, xb = np.sqrt(y0), np.sqrt(y1)
    ax.fill_betweenx([y0, y1], xa, xb, alpha=0.25, color="#2ca02c")
    ax.hlines([y0, y1], 0, [xa, xb], colors="#2ca02c", linewidths=0.5)
ax.set_xlabel("x")
ax.set_ylabel("f(x)  (range sliced horizontally)")
ax.set_title("(b) Lebesgue: slice the range, measure level sets")
ax.legend(fontsize=8)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.05)

fig.tight_layout()
fig.savefig("axler_mira_fig_lebesgue.png", dpi=150)
print("wrote axler_mira_fig_lebesgue.png")

# ---- Figure 2: Fourier series of the sawtooth + Gaussian self-duality ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

# (a) Fourier partial sums of f(t)=t on (-pi, pi]: S_N(t) = sum 2(-1)^{n+1} sin(nt)/n
t = np.linspace(-pi, pi, 800)
ax = axes[0]
ax.plot(t, t, color="k", label="f(t) = t", linewidth=1.2)
for N, c in ((1, "#1f77b4"), (3, "#2ca02c"), (10, "#d62728"), (50, "#9467bd")):
    S = sum(2 * (-1) ** (n + 1) * np.sin(n * t) / n for n in range(1, N + 1))
    ax.plot(t, S, label=f"N = {N}", color=c, linewidth=0.9)
ax.set_xlabel("t")
ax.set_ylabel("partial sum S_N(t)")
ax.set_title("(a) Fourier series of the sawtooth (Gibbs at jumps)")
ax.legend(fontsize=8)
ax.set_xlim(-pi, pi)

# (b) Gaussian equals its own Fourier transform (11.51)
N = 4096
Lx = 8.0
x = np.linspace(-Lx / 2, Lx / 2, N, endpoint=False)
dx = x[1] - x[0]
f = np.exp(-pi * x**2)
F = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(f))) * dx
freq = np.fft.fftshift(np.fft.fftfreq(N, d=dx))
ax = axes[1]
m = np.abs(x) < 2.5
ax.plot(x[m], f[m], label="f(x) = exp(-pi x^2)", color="#1f77b4")
ax.plot(freq[m], np.real(F[m]), "--", label="Fourier transform f^(t)", color="#d62728")
ax.set_xlabel("x / t")
ax.set_ylabel("value")
ax.set_title("(b) The Gaussian is its own Fourier transform")
ax.legend(fontsize=8)
ax.set_xlim(-2.5, 2.5)

fig.tight_layout()
fig.savefig("axler_mira_fig_fourier.png", dpi=150)
print("wrote axler_mira_fig_fourier.png")
