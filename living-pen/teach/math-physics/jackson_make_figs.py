#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the two figures for the Jackson Classical Electrodynamics lesson.
Deterministic: fixed parameters, no randomness, fixed DPI and style, so
re-running this script regenerates byte-identical PNG files.
Figure 1: electric-dipole radiation pattern dP/dOmega ~ sin^2(theta).
Figure 2: retarded-potential wavefronts of a charge moving at v = 0.5 c
(Lienard-Wiechert, Ch. 14): spherical wavefronts emitted at successive
retarded times, centred on the retarded positions - the crowding ahead
of the charge is the origin of relativistic beaming.
"""
import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({
    "font.size": 11,
    "axes.linewidth": 0.8,
    "figure.dpi": 150,
    "savefig.dpi": 150,
})


def fig_dipole_pattern(path):
    theta = np.linspace(0, 2 * np.pi, 721)
    power = np.sin(theta) ** 2  # dP/dOmega normalised to its maximum
    fig = plt.figure(figsize=(7.2, 3.6))
    ax = fig.add_subplot(1, 2, 1, polar=True)
    ax.plot(theta, power, color="#8b1a1a", lw=2)
    ax.fill(theta, power, color="#8b1a1a", alpha=0.18)
    ax.set_title("dP/dΩ ∝ sin²θ  (polar)", pad=12)
    ax.set_rticks([0.25, 0.5, 0.75, 1.0])
    ax.set_rlabel_position(135)
    ax2 = fig.add_subplot(1, 2, 2)
    deg = np.degrees(np.linspace(0, np.pi, 361))
    ax2.plot(deg, np.sin(np.radians(deg)) ** 2, color="#8b1a1a", lw=2)
    ax2.set_xlabel("θ (degrees from dipole axis)")
    ax2.set_ylabel("dP/dΩ  (normalised)")
    ax2.set_title("Dipole pattern, 0°–180°")
    ax2.set_xlim(0, 180)
    ax2.set_ylim(0, 1.05)
    ax2.grid(True, alpha=0.3)
    ax2.annotate("zero along the axis\n(θ = 0°, 180°)",
                 xy=(0, 0), xytext=(18, 0.78),
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.8),
                 fontsize=9)
    ax2.annotate("maximum broadside\n(θ = 90°)",
                 xy=(90, 1.0), xytext=(105, 0.55),
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.8),
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(path, metadata={"Creation Time": None})
    plt.close(fig)


def fig_retarded_wavefronts(path):
    beta = 0.5  # v / c
    # Wavefronts emitted at retarded times t_ret = -n * T (n = 0..7);
    # each has radius c * (t_obs - t_ret) with t_obs = 0, and its centre
    # is where the charge was at emission: x = v * t_ret.
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    T = 1.0  # emission period in units where c = 1
    for n in range(0, 8):
        t_ret = -n * T
        radius = -t_ret  # c * (0 - t_ret), c = 1
        centre = beta * t_ret
        circ = plt.Circle((centre, 0), radius, fill=False,
                          color="#1a3a8b", lw=1.1, alpha=0.9)
        ax.add_patch(circ)
        ax.plot([centre], [0], "o", color="#8b1a1a", ms=3)
    # charge position now (t = 0) and its path
    ax.plot([0], [0], "o", color="#8b1a1a", ms=7)
    ax.annotate("charge now (t = 0)", xy=(0, 0), xytext=(0.6, 1.1),
                arrowprops=dict(arrowstyle="->", color="black", lw=0.8),
                fontsize=9)
    ax.annotate("wavefronts crowd ahead:\nrelativistic beaming",
                xy=(2.6, 0.4), xytext=(3.4, 2.6),
                arrowprops=dict(arrowstyle="->", color="black", lw=0.8),
                fontsize=9)
    ax.annotate("retarded centres\n(x = v·t_ret)",
                xy=(-3.5, 0), xytext=(-6.8, -3.2),
                arrowprops=dict(arrowstyle="->", color="black", lw=0.8),
                fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlim(-8.5, 8.5)
    ax.set_ylim(-4.6, 4.6)
    ax.set_xlabel("x  (units c·T)")
    ax.set_ylabel("y  (units c·T)")
    ax.set_title("Retarded wavefronts of a charge moving at v = 0.5c")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, metadata={"Creation Time": None})
    plt.close(fig)


def main():
    fig_dipole_pattern(os.path.join(HERE, "jackson_fig_dipole.png"))
    fig_retarded_wavefronts(os.path.join(HERE, "jackson_fig_retarded.png"))
    print("wrote jackson_fig_dipole.png")
    print("wrote jackson_fig_retarded.png")


if __name__ == "__main__":
    main()
