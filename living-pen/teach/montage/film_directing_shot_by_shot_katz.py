#!/usr/bin/env python3
"""Demo for the Living Pen lesson on 'Film Directing Shot by Shot'
(Steven D. Katz, Scribd doc 633559524).

Builds five figures from the book's procedures:

1. The 180-degree line of action (working semicircle + camera positions).
2. The triangle system (three camera points, five setups).
3. The three staging patterns A / I / L (overhead view).
4. The shot-size ladder (ELS ... ECU as framing heights of a human body).
5. Tracking choreography: an S-bend camera path with subject motion.

All text in the figures is Arabic-friendly (uses the DejaVu Sans font
shipped with matplotlib; labels use transliterated terms where Arabic
glyph shaping is unavailable, plus numbers and arrows).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = [
    "film_directing_shot_by_shot_katz_fig1.png",
    "film_directing_shot_by_shot_katz_fig2.png",
    "film_directing_shot_by_shot_katz_fig3.png",
    "film_directing_shot_by_shot_katz_fig4.png",
    "film_directing_shot_by_shot_katz_fig5.png",
]


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(path, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1
def fig1_line_of_action():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_title("180-degree rule: line of action and working semicircle")
    # line of action between the two players
    ax.plot([-3, 3], [0, 0], "k-", lw=2)
    ax.plot([-3], [0], "o", ms=14, color="#c0392b")
    ax.plot([3], [0], "o", ms=14, color="#2980b9")
    ax.text(-3, 0.45, "Player A", ha="center", fontsize=11, weight="bold")
    ax.text(3, 0.45, "Player B", ha="center", fontsize=11, weight="bold")
    ax.annotate("", xy=(2.6, 0), xytext=(-2.6, 0),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(0, -0.55, "line of action (sight line)", ha="center", fontsize=10)
    # working semicircle (upper half) and the forbidden half
    ax.add_patch(Wedge((0, 0), 5.2, 0, 180, facecolor="#2ecc71", alpha=0.25))
    ax.add_patch(Wedge((0, 0), 5.2, 180, 360, facecolor="#e74c3c", alpha=0.12))
    ax.text(0, 6.0, "WORKING SEMICIRCLE (cameras stay here)",
            ha="center", fontsize=11, weight="bold", color="#1e8449")
    ax.text(0, -5.6, "FORBIDDEN HALF (crossing flips screen direction)",
            ha="center", fontsize=11, weight="bold", color="#922b21")
    # legal camera positions A, B, C
    for (x, y, label) in [(-4.4, 2.6, "Cam 1"), (-0.1, 4.8, "Cam 2"),
                          (4.4, 2.6, "Cam 3")]:
        ax.plot([x], [y], "s", ms=12, color="#1e8449")
        ax.text(x, y + 0.5, label, ha="center", fontsize=10, weight="bold")
        ax.add_patch(FancyArrowPatch((x, y), (0, 0), arrowstyle="->",
                                     mutation_scale=12, color="#1e8449", lw=1))
    # illegal camera
    ax.plot([0], [-4.8], "x", ms=16, color="#922b21", mew=3)
    ax.text(0, -4.2, "Cam X (crossed line)", ha="center",
            fontsize=10, weight="bold", color="#922b21")
    ax.set_xlim(-6, 6)
    ax.set_ylim(-6.5, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, OUT[0])


# ---------------------------------------------------------------- fig 2
def fig2_triangle():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_title("Triangle system: 3 camera points, 5 setups")
    ax.plot([-3], [0], "o", ms=14, color="#c0392b")
    ax.plot([3], [0], "o", ms=14, color="#2980b9")
    ax.text(-3, 0.5, "Player A", ha="center", fontsize=11, weight="bold")
    ax.text(3, 0.5, "Player B", ha="center", fontsize=11, weight="bold")
    ax.plot([-3, 3], [0, 0], "k--", lw=1.5)
    ax.add_patch(Wedge((0, 0), 5.0, 0, 180, facecolor="#2ecc71", alpha=0.18))
    # three camera points of the triangle
    points = [(-4.4, 2.8, "P1: left singles"),
              (0, 5.0, "P2: master two-shot"),
              (4.4, 2.8, "P3: right singles")]
    for (x, y, label) in points:
        ax.plot([x], [y], "s", ms=12, color="#1e8449")
        ax.text(x, y + 0.55, label, ha="center", fontsize=10, weight="bold")
    # sight lines from points to players
    for (x, y) in [(-4.4, 2.8), (0, 5.0), (4.4, 2.8)]:
        ax.plot([x, -3], [y, 0], ":", color="#1e8449", lw=1)
        ax.plot([x, 3], [y, 0], ":", color="#1e8449", lw=1)
    ax.text(0, -1.3,
            "Five setups: angular singles / master two-shot / over-shoulder\n"
            "/ point-of-view singles / profile",
            ha="center", fontsize=10)
    ax.text(0, -2.6, "One camera moving between P1-P2-P3 covers a feature "
            "dialogue scene.", ha="center", fontsize=10, style="italic")
    ax.set_xlim(-6, 6)
    ax.set_ylim(-3.2, 6.2)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, OUT[1])


# ---------------------------------------------------------------- fig 3
def fig3_patterns():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4))
    fig.suptitle("Staging patterns (overhead): I / A / L", fontsize=13,
                 weight="bold")
    patterns = {
        "I pattern\n(two in a line)": [(-0.5, 0.5), (0.5, -0.5)],
        "A pattern\n(one flanked by two)": [(-1.2, 0.8), (0, -0.4), (1.2, 0.8)],
        "L pattern\n(one isolated to a side)": [(-1.2, 0.8), (-0.2, 0.2),
                                                (1.4, -0.9)],
    }
    for ax, (title, pts) in zip(axes, patterns.items()):
        ax.set_title(title, fontsize=11)
        ax.set_xlim(-2, 2)
        ax.set_ylim(-2, 2)
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.3)
        # camera at the bottom
        ax.plot([0], [-1.7], "s", ms=12, color="#1e8449")
        ax.text(0, -1.35, "CAM", ha="center", fontsize=9, weight="bold")
        for i, (x, y) in enumerate(pts):
            ax.plot([x], [y], "o", ms=14, color="#c0392b" if i == 0 else "#2980b9")
            ax.text(x, y + 0.28, f"P{i + 1}", ha="center", fontsize=10,
                    weight="bold")
            ax.add_patch(FancyArrowPatch((x, y), (0, -1.6),
                                         arrowstyle="->", mutation_scale=10,
                                         color="gray", lw=0.8, alpha=0.6))
    save(fig, OUT[2])


# ---------------------------------------------------------------- fig 4
def fig4_shot_sizes():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_title("Shot-size ladder: framing height = emotional distance")
    sizes = [("ELS", 0.08), ("LS", 0.20), ("FS", 0.35), ("MS", 0.55),
             ("MCU", 0.72), ("CU", 0.88), ("ECU", 1.0)]
    x = np.arange(len(sizes))
    heights = [h for _, h in sizes]
    ax.bar(x, heights, color="#5b83b3", edgecolor="k")
    ax.set_xticks(x)
    ax.set_xticklabels([s for s, _ in sizes], fontsize=11, weight="bold")
    ax.set_ylabel("Frame height filled by the subject")
    ax.set_ylim(0, 1.15)
    labels = ["landscape", "whole figure\n+ space", "head to toe",
              "waist up", "chest up", "head and\nshoulders", "eyes only"]
    for xi, h, lab in zip(x, heights, labels):
        ax.text(xi, h + 0.06, lab, ha="center", fontsize=9)
    ax.text(3, -0.22, "closer frame = closer emotional distance",
            ha="center", fontsize=10, style="italic")
    ax.grid(axis="y", alpha=0.3)
    save(fig, OUT[3])


# ---------------------------------------------------------------- fig 5
def fig5_tracking():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_title("Tracking choreography: S-bend camera path vs. subject path")
    t = np.linspace(0, 1, 200)
    # subject walks a straight line
    subj_x = -4 + 8 * t
    subj_y = np.zeros_like(t)
    # camera follows an S-bend (approaches, crosses, retracks)
    cam_x = -4.5 + 9 * t
    cam_y = 1.6 * np.sin(2 * np.pi * t)
    ax.plot(subj_x, subj_y, "r-", lw=2.5, label="subject path")
    ax.plot(cam_x, cam_y, "b--", lw=2.5, label="camera path (S-bend)")
    ax.plot([-4], [0], "o", ms=12, color="#c0392b")
    ax.plot([4], [0], "o", ms=12, color="#c0392b")
    ax.text(-4, 0.5, "start", ha="center", fontsize=10)
    ax.text(4, 0.5, "end", ha="center", fontsize=10)
    # markers: approach / cross / retrack
    for frac, lab in [(0.25, "approach\n(cup CU)"),
                      (0.5, "cross the track\n(subject passes)"),
                      (0.75, "retrack\n(reverse direction)")]:
        i = int(frac * 199)
        ax.plot([cam_x[i]], [cam_y[i]], "s", ms=11, color="#1e8449")
        ax.text(cam_x[i], cam_y[i] + 0.55, lab, ha="center", fontsize=9,
                weight="bold")
    ax.set_xlim(-5.5, 5.5)
    ax.set_ylim(-2.5, 2.8)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower left")
    save(fig, OUT[4])


def main():
    fig1_line_of_action()
    fig2_triangle()
    fig3_patterns()
    fig4_shot_sizes()
    fig5_tracking()
    print("OK: 5 figures written.")


if __name__ == "__main__":
    main()
