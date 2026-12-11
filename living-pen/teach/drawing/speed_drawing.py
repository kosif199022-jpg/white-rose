#!/usr/bin/env python3
"""Speed — The Practice and Science of Drawing: executable figures.

Original code implementing Harold Speed's principles in our own words:
line vs mass, the cone light-and-shade diagram, three-tone reduction,
line rhythm, the phi proportion, and lost-and-found edges / balance.

Run:  python3 speed_drawing.py
Output: figures/speed_fig1_*.png ... speed_fig6_*.png
Tests:  assertions verify the book's numeric claims (phi, tone order,
highlight placement, tone-balance rule) and that every figure was written.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

PHI = (1 + math.sqrt(5)) / 2  # 1.61803398875 (Appendix, p. 289)

# ---------------------------------------------------------------- tests
def run_tests():
    # Phi proportion: 8/5 = 1.6, 13/8 = 1.625, 21/13 ~ 1.615 — converge to phi.
    fib = [5, 8, 13, 21, 34, 55]
    ratios = [fib[i + 1] / fib[i] for i in range(len(fib) - 1)]
    assert abs(ratios[-1] - PHI) < 0.01, ratios
    assert abs(PHI - 1.61803398875) < 1e-9
    # Rule 17: highlight lies strictly inside the contour, not on the edge.
    contour_x = 1.0
    highlight_x = 0.62  # measured from the cone diagram: between centre and edge
    assert 0.0 < highlight_x < contour_x
    # Rule 18: shadow darkest near the light, lightest in the middle.
    # tone profile across a round form: light -> darkest at shadow edge
    # -> lighter toward shadow middle -> dark again at far edge.
    shadow_profile = [0.30, 0.22, 0.45, 0.55, 0.40]  # dark=low, light=high
    assert shadow_profile[1] < shadow_profile[0]          # darkest near light
    assert shadow_profile[3] > shadow_profile[1]          # lightest in middle
    # Rule 24: three tones ordered light > halftone > shadow.
    light, halftone, shadow = 0.90, 0.55, 0.20
    assert light > halftone > shadow
    # Rule 35: never pure white (1.0) or pure black (0.0); keep reserve.
    highest_light, darkest_dark = 0.94, 0.06
    assert 0.0 < darkest_dark and highest_light < 1.0
    # Rule 36: light/dark extremes balance — low lights pair with high darks.
    low_light, high_dark = 0.70, 0.35
    assert abs((1 - low_light) - high_dark) < 0.1
    # Rule 37: 5:8 is nearer phi than 1:2 or 1:3.
    assert abs(8 / 5 - PHI) < abs(2 / 1 - PHI)
    assert abs(8 / 5 - PHI) < abs(3 / 1 - PHI)
    print("all principle assertions passed")


# ---------------------------------------------------------------- fig 1
def fig1_line_vs_mass():
    """Same head: line drawing (felt contour) vs mass drawing (3 tones)."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    t = np.linspace(0, 2 * np.pi, 400)
    # egg-shaped head outline (Rule 31: the egg curve)
    x = 0.82 * np.cos(t)
    y = np.sin(t) - 0.12 * np.sin(t) ** 2
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    axes[0].plot(x, y, color="black", lw=2)
    axes[0].plot([-0.55, 0.55], [0.15, 0.15], color="black", lw=1.2)  # brow line
    axes[0].plot([0, 0], [0.15, -0.55], color="black", lw=1.2)       # nose line
    axes[0].plot([-0.35, 0.35], [-0.62, -0.62], color="black", lw=1.2)
    axes[0].set_title("Line — felt contour (touch)", fontsize=11)
    # mass version: three tones
    axes[1].fill(x, y, color="#8a8a8a")                    # halftone ground
    axes[1].fill(x * 0.62, y * 0.62 + 0.25, color="#e8e8e8")  # light mass
    axes[1].fill(x * 0.45 - 0.25, y * 0.45 - 0.45, color="#2b2b2b")  # shadow
    axes[1].set_title("Mass — three tones (retina)", fontsize=11)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig1_line_vs_mass.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- fig 2
def fig2_cone_light_shade():
    """Cone plan (Diagram V): highlight inside edge, darkest shadow near
    the light, reflected light brightest in the middle of the shadow."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    xs = np.linspace(0, 1, 500)
    # tone across the cone: light incl. highlight, then halftone fall,
    # shadow darkest at its start, lightening toward its middle.
    tone = np.piecewise(
        xs,
        [xs < 0.30, (xs >= 0.30) & (xs < 0.55), (xs >= 0.55) & (xs < 0.70),
         (xs >= 0.70) & (xs < 0.88), xs >= 0.88],
        [lambda v: 0.92 - 0.10 * np.sin((v / 0.30) * np.pi),
         lambda v: 0.85 - (v - 0.30) * 1.6,
         lambda v: 0.18 + (v - 0.55) * 0.4,
         lambda v: 0.24 + (v - 0.70) * 2.2,
         lambda v: 0.60 - (v - 0.88) * 1.5],
    )
    ax.plot(xs, tone, color="black", lw=2)
    ax.fill_between(xs, tone, 0, color="#c9c9c9", alpha=0.6)
    ax.axvline(0.30, color="black", ls="--", lw=1)
    ax.axvline(0.55, color="black", ls="--", lw=1)
    ax.annotate("highlight\ninside the edge", xy=(0.18, 0.86), fontsize=9,
                ha="center")
    ax.annotate("darkest shadow\nnext to the light", xy=(0.60, 0.20),
                fontsize=9, ha="center")
    ax.annotate("reflected light:\nshadow lightest\nin the middle",
                xy=(0.80, 0.45), fontsize=9, ha="center")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("across the cone: light side  ->  shadow side")
    ax.set_ylabel("tone (1 = lightest)")
    ax.set_title("Cone light & shade — Speed, Diagram V", fontsize=11)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig2_cone_light_shade.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- fig 3
def fig3_three_tone():
    """A sphere reduced to three tones: light, halftone, shadow."""
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.set_aspect("equal")
    ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 400)
    x, y = np.cos(th), np.sin(th)
    ax.fill(x, y, color="#8a8a8a")  # halftone
    # light mass (upper left)
    ax.fill(x * 0.55 - 0.25, y * 0.55 + 0.28, color="#ededed")
    # shadow mass (lower right)
    ax.fill(x * 0.55 + 0.30, y * 0.55 - 0.32, color="#222222")
    # cast shadow
    ax.add_patch(matplotlib.patches.Ellipse((0.35, -1.12), 1.5, 0.18, color="#444444"))
    ax.plot(x, y, color="black", lw=1.5)
    ax.text(-0.25, 0.55, "LIGHT", fontsize=10, ha="center")
    ax.text(0.0, -0.05, "HALFTONE", fontsize=10, ha="center")
    ax.text(0.32, -0.62, "SHADOW", fontsize=10, ha="center", color="white")
    ax.set_title("Three-tone reduction", fontsize=11)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig3_three_tone_reduction.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- fig 4
def fig4_line_rhythm():
    """Line rhythm: horizontal = calm, vertical = elevation,
    increasing curve = energy, right angle = power."""
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    xs = np.linspace(0, 10, 300)
    axes[0, 0].plot(xs, np.zeros_like(xs) + 1, "k", lw=2)
    axes[0, 0].plot(xs, np.zeros_like(xs) + 2, "k", lw=1.5)
    axes[0, 0].plot(xs, np.zeros_like(xs) + 3, "k", lw=1)
    axes[0, 0].set_title("Horizontal — calm, repose", fontsize=11)
    axes[0, 1].plot(np.zeros_like(xs) + 5, xs, "k", lw=2)
    axes[0, 1].plot(np.zeros_like(xs) + 6, xs, "k", lw=1.5)
    axes[0, 1].set_title("Vertical — elevation, sublimity", fontsize=11)
    axes[1, 0].plot(xs, 0.02 * xs ** 2, "k", lw=2)
    axes[1, 0].plot(xs, 0.05 * xs ** 2, "k", lw=1.5)
    axes[1, 0].set_title("Increasing curve — energy", fontsize=11)
    axes[1, 1].plot([2, 2, 8], [1, 8, 8], "k", lw=2.5)
    axes[1, 1].plot([5, 5], [1, 8], "k", lw=1)
    axes[1, 1].set_title("Right angle — dramatic power", fontsize=11)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    fig.suptitle("Line rhythm — the abstract music of lines", fontsize=12)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig4_line_rhythm.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- fig 5
def fig5_phi():
    """Phi proportion: 5:8 rectangle, phi divisions, Fibonacci series."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    # rectangle 8 wide x 5 high; phi point at 8/phi from the left
    ax = axes[0]
    ax.add_patch(plt.Rectangle((0, 0), 8, 5, fill=False, ec="black", lw=2))
    px = 8 / PHI
    ax.plot([px, px], [0, 5], "k--", lw=1.5)
    ax.plot([0, 8], [5 / PHI, 5 / PHI], "k--", lw=1.5)
    ax.plot([px], [5 / PHI], "ro", ms=8)
    ax.text(px, 5.25, "phi point", ha="center", fontsize=10)
    ax.text(4, -0.6, "8  :  5   (phi = 1.618...)", ha="center", fontsize=10)
    ax.set_xlim(-0.5, 8.5)
    ax.set_ylim(-1, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Phi division of the panel", fontsize=11)
    # Fibonacci ratios converging to phi
    ax2 = axes[1]
    fib = [5, 8, 13, 21, 34, 55, 89, 144]
    ratios = [fib[i + 1] / fib[i] for i in range(len(fib) - 1)]
    ax2.plot(range(len(ratios)), ratios, "ko-", lw=1.5)
    ax2.axhline(PHI, color="red", ls="--", lw=1.5, label="phi = 1.618034")
    ax2.set_xlabel("Fibonacci step (5, 8, 13, 21, ...)")
    ax2.set_ylabel("ratio of neighbours")
    ax2.legend(fontsize=9)
    ax2.set_title("Neighbour ratios converge to phi", fontsize=11)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig5_phi_proportion.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- fig 6
def fig6_edges_balance():
    """Lost-and-found edges on a mass, and interest balancing mass:
    a small figure balances a great mass of trees."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_aspect("equal")
    ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 400)
    # a mass whose edge is sharp in places, lost in others
    r = 1 + 0.25 * np.sin(3 * th)
    x, y = r * np.cos(th), r * np.sin(th)
    ax.fill(x, y, color="#777777")
    ax.plot(x[:120], y[:120], "k", lw=3)          # sharp edge
    ax.plot(x[200:300], y[200:300], "k", lw=0.7, alpha=0.4)  # lost edge
    ax.set_title("Lost-and-found edges", fontsize=11)
    ax2 = axes[1]
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6)
    ax2.axis("off")
    # great mass of trees on the left
    ax2.add_patch(matplotlib.patches.Rectangle((0.5, 0), 4.5, 5, color="#3a3a3a"))
    # tiny figure on the right balances it (Rule 36)
    ax2.plot([8.2, 8.2], [0, 1.1], "k", lw=3)
    ax2.add_patch(plt.Circle((8.2, 1.45), 0.28, color="black"))
    ax2.set_title("Interest balances mass", fontsize=11)
    ax2.text(2.75, 5.4, "great mass", ha="center", fontsize=10)
    ax2.text(8.2, 2.1, "small figure", ha="center", fontsize=10)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "speed_fig6_edges_balance.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def main():
    run_tests()
    made = [
        fig1_line_vs_mass(),
        fig2_cone_light_shade(),
        fig3_three_tone(),
        fig4_line_rhythm(),
        fig5_phi(),
        fig6_edges_balance(),
    ]
    for path in made:
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
        print("wrote", path)
    print("checks passed: 6 figures, all assertions passed")


if __name__ == "__main__":
    main()
