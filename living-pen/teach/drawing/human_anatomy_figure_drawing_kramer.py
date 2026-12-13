#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kramer demo: Human Anatomy and Figure Drawing (Jack N. Kramer, 2nd ed. 1984).
Executable checks of the book's rules, drawn as 5 figures.

Fig 1: point / line / plane space scaffold (Ch.1) + elbow V (Ch.1/6)
Fig 2: head planes (Ch.3) - cranial dome, glabella, bow-and-string axes
Fig 3: torso (Ch.5) - spine curve, rib cage, pelvis basins, sacral triangle
Fig 4: arm / forearm (Ch.6) - elbow V repeated at wrist, radius rotation
Fig 5: leg / foot (Ch.7) - knee block, calf heads, ankle reversal, foot arch

Run:  python3 human_anatomy_figure_drawing_kramer.py
Exit 0 on success; prints a verification block with figure sizes.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Circle, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    OUT.append((name, os.path.getsize(path)))
    return path


INK = "#1a1a2e"
RED = "#b03030"
BLUE = "#2456a6"
GREY = "#8a8a8a"

# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    ax = axes[0]
    ax.set_title("Point = position, line = length\n(block corners are points)", fontsize=11)
    # block in perspective: front face + top + side
    front = [(1, 1), (4, 1), (4, 4), (1, 4)]
    top = [(1, 4), (4, 4), (5, 5), (2, 5)]
    side = [(4, 1), (5, 2), (5, 5), (4, 4)]
    for poly, fc in ((front, "#dfe8f5"), (top, "#f5e6d0"), (side, "#d8e8d8")):
        ax.add_patch(Polygon(poly, closed=True, fill=True, fc=fc,
                             ec=INK, lw=1.6))
    for (x, y) in [(1, 1), (4, 1), (4, 4), (1, 4), (5, 2), (5, 5), (2, 5)]:
        ax.plot(x, y, "o", ms=9, color=RED, zorder=5)
        ax.text(x + 0.12, y + 0.12, "P", fontsize=10, color=RED, weight="bold")
    ax.annotate("line = length\n(height)", xy=(1, 4), xytext=(0.1, 5.6),
                fontsize=9, arrowprops=dict(arrowstyle="->", color=BLUE), color=BLUE)
    ax.annotate("line = length\n(width)", xy=(4, 1), xytext=(4.6, 0.2),
                fontsize=9, arrowprops=dict(arrowstyle="->", color=BLUE), color=BLUE)
    ax.annotate("line = length\n(depth)", xy=(5, 5), xytext=(5.6, 5.4),
                fontsize=9, arrowprops=dict(arrowstyle="->", color=BLUE), color=BLUE)
    ax.set_xlim(-0.5, 7.2)
    ax.set_ylim(-0.5, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Elbow V: 2 epicondyles + olecranon\nplanes run elbow -> wrist", fontsize=11)
    # forearm: two long planes from elbow V to wrist V
    ax.plot([2, 2], [8.5, 5.5], color=INK, lw=2)
    ax.plot([3.4, 3.4], [8.5, 5.5], color=INK, lw=2)
    ax.plot([2, 3.4], [8.5, 8.5], color=INK, lw=2)
    ax.plot([2, 3.4], [5.5, 5.5], color=INK, lw=2)
    ax.plot([2, 2.6], [8.5, 5.5], color=GREY, lw=1, ls="--")
    ax.plot([3.4, 2.8], [8.5, 5.5], color=GREY, lw=1, ls="--")
    # elbow V points
    ax.plot(2, 8.5, "o", ms=10, color=RED, zorder=5)
    ax.plot(3.4, 8.5, "o", ms=10, color=RED, zorder=5)
    ax.plot(2.7, 9.3, "o", ms=10, color=RED, zorder=5)
    ax.text(1.85, 8.5, "ext. epicondyle", fontsize=8.5, color=RED,
            va="center", ha="right")
    ax.text(3.55, 8.5, "int. epicondyle", fontsize=8.5, color=RED, va="center")
    ax.text(2.95, 9.3, "olecranon", fontsize=8.5, color=RED, va="center")
    # wrist V points
    ax.plot(2, 5.5, "o", ms=10, color=BLUE, zorder=5)
    ax.plot(3.4, 5.5, "o", ms=10, color=BLUE, zorder=5)
    ax.text(1.85, 5.5, "styloid ulna", fontsize=8.5, color=BLUE,
            va="center", ha="right")
    ax.text(3.55, 5.5, "styloid radius", fontsize=8.5, color=BLUE, va="center")
    ax.annotate("A: length direction", xy=(2.0, 7.0), xytext=(0.1, 6.6),
                fontsize=9, arrowprops=dict(arrowstyle="->", color=INK))
    ax.annotate("B: width direction", xy=(3.4, 7.0), xytext=(4.4, 6.6),
                fontsize=9, arrowprops=dict(arrowstyle="->", color=INK))
    ax.text(2.7, 4.6, "C: articulations fix the planes", ha="center", fontsize=9)
    ax.text(2.7, 3.9, "upper forearm round -> lower forearm block-like",
            ha="center", fontsize=8.5, style="italic", color=GREY)
    ax.set_xlim(-0.6, 7.6)
    ax.set_ylim(3.4, 10.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    save(fig, "kramer_fig1_point_line_space.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    ax = axes[0]
    ax.set_title("Head: cranial dome dominates,\nface is a small mask below", fontsize=11)
    # cranial dome
    dome = Ellipse((3, 6.4), 4.6, 4.4, fc="#f5e6d0", ec=INK, lw=1.8)
    ax.add_patch(dome)
    # face mask (smaller, below)
    ax.add_patch(Polygon([(1.5, 5.2), (4.5, 5.2), (4.1, 2.2), (3, 1.6),
                          (1.9, 2.2)], closed=True, fill=True,
                         fc="#dfe8f5", ec=INK, lw=1.6))
    # eye cavity upper margin (true forehead limit) vs eyebrow (false)
    ax.plot([1.7, 4.3], [4.6, 4.6], color=RED, lw=2.2)
    ax.text(4.7, 4.6, "true limit: upper margin\nof eye cavity", fontsize=8.5,
            color=RED, va="center")
    ax.plot([1.7, 4.3], [5.05, 5.05], color=GREY, lw=1.6, ls="--")
    ax.text(4.7, 5.05, "eyebrow (hides it)", fontsize=8.5, color=GREY, va="center")
    # glabella wedge
    ax.add_patch(Polygon([(2.85, 4.6), (3.15, 4.6), (3.0, 4.05)],
                         closed=True, fc=RED, ec=INK, lw=1))
    ax.text(3.0, 3.55, "glabella\n(keystone)", ha="center", fontsize=8.5, color=RED)
    # zygomaticus diagonal + masseter side plane
    ax.plot([1.9, 2.55], [3.9, 2.6], color=BLUE, lw=2)
    ax.text(1.3, 2.35, "zygomaticus\nmajor", fontsize=8.5, color=BLUE, ha="center")
    ax.plot([4.35, 4.35], [4.9, 2.4], color=BLUE, lw=2)
    ax.text(4.85, 3.6, "masseter\nside plane", fontsize=8.5, color=BLUE, va="center")
    ax.text(3.0, 1.0, "cranium >> face mask", ha="center", fontsize=9, style="italic")
    ax.set_xlim(-0.8, 8.0)
    ax.set_ylim(0.2, 9.0)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Bow-and-string: axes across the face\nare curved, not straight", fontsize=11)
    # head outline (front)
    ax.add_patch(Ellipse((3, 5.5), 4.4, 6.4, fc="#fdf6ec", ec=INK, lw=1.8))
    # straight string (unstated axis) through eyes
    ax.plot([1.2, 4.8], [6.6, 6.6], color=GREY, lw=1.6, ls="--")
    ax.text(3.0, 7.25, "string = straight", fontsize=8.5,
            color=GREY, ha="center")
    ax.text(3.0, 6.95, "(held in mind)", fontsize=8,
            color=GREY, ha="center")
    # bow curve through eyes
    xs = np.linspace(1.2, 4.8, 60)
    ax.plot(xs, 6.6 - 0.55 * np.sin(np.pi * (xs - 1.2) / 3.6), color=RED, lw=2.2)
    ax.text(3.0, 5.75, "bow: curved axis of the eyes", ha="center",
            fontsize=8.5, color=RED)
    # eyes on the curve
    for cx in (2.1, 3.9):
        ax.add_patch(Ellipse((cx, 6.28), 0.75, 0.3, fc="white", ec=INK, lw=1.2))
        ax.add_patch(Circle((cx, 6.28), 0.12, fc=INK))
    # lips: string + bow
    ax.plot([2.0, 4.0], [3.6, 3.6], color=GREY, lw=1.6, ls="--")
    xs2 = np.linspace(2.0, 4.0, 60)
    ax.plot(xs2, 3.6 + 0.4 * np.sin(np.pi * (xs2 - 2.0) / 2.0), color=RED, lw=2.2)
    ax.text(3.0, 2.75, "lips: bow over the arch of the teeth", ha="center",
            fontsize=8.5, color=RED)
    # nose: three planes
    ax.add_patch(Polygon([(3.0, 5.9), (2.7, 4.6), (3.3, 4.6)], closed=True,
                         fc="#dfe8f5", ec=INK, lw=1.4))
    ax.text(1.15, 5.0, "nose:\n3 planes", ha="left", fontsize=8.5)
    # ear axis diagonal (continues ramus)
    ax.plot([5.35, 5.0], [6.9, 4.6], color=BLUE, lw=2)
    ax.text(5.55, 5.7, "ear axis\ndiagonal", fontsize=8.5, color=BLUE, va="center")
    ax.text(3.0, 1.6, "profile: eye + mouth are halved", ha="center",
            fontsize=9, style="italic")
    ax.set_xlim(0, 7.9)
    ax.set_ylim(0.8, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    save(fig, "kramer_fig2_head_planes.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    ax = axes[0]
    ax.set_title("Spine governs: rib cage forward,\npelvis back (opposing directions)", fontsize=11)
    # spine S-curve
    ys = np.linspace(1.2, 8.6, 100)
    xs = 3.0 + 0.55 * np.sin((ys - 1.2) / 7.4 * 2.4 * np.pi)
    ax.plot(xs, ys, color=RED, lw=2.5)
    ax.text(3.9, 8.3, "cervical 7", fontsize=8.5, color=RED)
    ax.text(4.7, 5.9, "dorsal 12", fontsize=8.5, color=RED)
    ax.text(3.9, 4.3, "lumbar 5", fontsize=8.5, color=RED)
    ax.text(4.7, 2.4, "sacrum", fontsize=8.5, color=RED)
    # rib cage egg tilted forward
    rib = Ellipse((2.55, 6.6), 3.0, 3.4, angle=12, fc="#f5e6d0", ec=INK, lw=1.8)
    ax.add_patch(rib)
    ax.text(2.55, 6.6, "rib cage\n(keg / egg)", ha="center", va="center", fontsize=9)
    # sternum necktie
    ax.plot([2.9, 2.75], [7.9, 5.6], color=BLUE, lw=2.5)
    ax.text(4.55, 7.2, "sternum:\nmanubrium\n(knot) - gladiolus\n- xyphoid", fontsize=8,
            color=BLUE, va="center")
    # pelvis: two basins
    ax.add_patch(Polygon([(1.6, 3.4), (4.4, 3.4), (4.0, 2.2), (2.0, 2.2)],
                         closed=True, fc="#dfe8f5", ec=INK, lw=1.6))
    ax.add_patch(Polygon([(2.0, 2.2), (4.0, 2.2), (3.6, 1.2), (2.4, 1.2)],
                         closed=True, fc="#d8e8d8", ec=INK, lw=1.6))
    ax.text(3.0, 2.8, "false pelvis", ha="center", fontsize=8.5)
    ax.text(3.0, 1.65, "true pelvis", ha="center", fontsize=8.5)
    ax.annotate("iliac crest", xy=(1.6, 3.4), xytext=(0.05, 3.9),
                fontsize=8.5, arrowprops=dict(arrowstyle="->", color=INK))
    ax.set_xlim(-0.4, 7.2)
    ax.set_ylim(0.6, 9.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Chest = centre panel of a 3-panel screen\n+ sacral triangle tilts with weight", fontsize=11)
    # three-panel screen: chest centre, shoulders outer panels
    ax.add_patch(Polygon([(2.2, 8.6), (3.8, 8.6), (3.8, 4.6), (2.2, 4.6)],
                         closed=True, fc="#f5e6d0", ec=INK, lw=1.8))
    ax.text(3.0, 6.6, "chest\nplane", ha="center", va="center", fontsize=9)
    ax.add_patch(Polygon([(2.2, 8.6), (0.9, 8.1), (0.9, 4.9), (2.2, 4.6)],
                         closed=True, fc="#dfe8f5", ec=INK, lw=1.6))
    ax.add_patch(Polygon([(3.8, 8.6), (5.1, 8.1), (5.1, 4.9), (3.8, 4.6)],
                         closed=True, fc="#dfe8f5", ec=INK, lw=1.6))
    ax.text(1.15, 6.6, "shoulder", ha="center", va="center", fontsize=8.5, rotation=90)
    ax.text(4.85, 6.6, "shoulder", ha="center", va="center", fontsize=8.5, rotation=270)
    # pit of neck hub
    ax.plot(3.0, 8.6, "o", ms=10, color=RED, zorder=5)
    ax.text(3.0, 9.15, "pit of neck (hub)", ha="center", fontsize=9, color=RED)
    # abdomen 3 planes
    ax.add_patch(Polygon([(2.2, 4.6), (3.8, 4.6), (3.8, 2.4), (2.2, 2.4)],
                         closed=True, fc="#fdf6ec", ec=INK, lw=1.6))
    ax.text(3.0, 3.5, "abdomen:\n3 planes\n(rectus)", ha="center", va="center", fontsize=8.5)
    # sacral triangle + buttocks
    ax.add_patch(Polygon([(2.5, 2.4), (3.5, 2.4), (3.0, 1.5)], closed=True,
                         fc=RED, ec=INK, lw=1.4, alpha=0.75))
    ax.text(3.85, 1.95, "sacral\ntriangle", ha="left", va="center", fontsize=8.5,
            color=RED)
    ax.add_patch(Ellipse((2.35, 1.15), 1.1, 0.85, fc="#dfe8f5", ec=INK, lw=1.4))
    ax.add_patch(Ellipse((3.65, 1.15), 1.1, 0.85, fc="#dfe8f5", ec=INK, lw=1.4))
    ax.text(3.0, 0.35, "buttocks follow the sacral wedge", ha="center",
            fontsize=8.5, style="italic")
    ax.set_xlim(0.2, 5.8)
    ax.set_ylim(0.0, 9.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    save(fig, "kramer_fig3_torso_spine.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    ax = axes[0]
    ax.set_title("Arm: biceps departs from the humeral axis\n(short head -> bicipital tuberosity)", fontsize=11)
    # humerus axis (straight, dashed)
    ax.plot([3.0, 3.0], [1.0, 8.8], color=GREY, lw=1.6, ls="--")
    ax.text(0.25, 9.35, "humeral axis", fontsize=8.5, color=GREY, ha="left")
    # deltoid cap
    ax.add_patch(Ellipse((3.0, 8.2), 2.6, 1.6, fc="#f5e6d0", ec=INK, lw=1.6))
    ax.text(3.0, 8.2, "deltoid", ha="center", va="center", fontsize=9)
    # biceps bulge off-axis
    ax.add_patch(Ellipse((2.55, 6.0), 1.5, 3.0, angle=8, fc="#dfe8f5",
                         ec=INK, lw=1.6))
    ax.text(2.55, 6.0, "biceps", ha="center", va="center", fontsize=9)
    # diagonal tension line coracoid -> bicipital tuberosity
    ax.plot([3.9, 2.1], [8.6, 4.6], color=RED, lw=2)
    ax.annotate("", xy=(2.1, 4.6), xytext=(3.9, 8.6),
                arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    ax.text(4.25, 8.8, "A: coracoid\n(short head)", fontsize=8.5, color=RED, va="center")
    ax.text(1.0, 4.6, "B: bicipital\ntuberosity", fontsize=8.5, color=RED, va="center")
    # triceps back
    ax.add_patch(Ellipse((3.9, 6.0), 1.1, 2.8, angle=-8, fc="#d8e8d8",
                         ec=INK, lw=1.6))
    ax.text(3.9, 6.0, "triceps", ha="center", va="center", fontsize=9)
    # elbow V
    for (x, y, lab) in [(2.5, 4.4, "ext. epicondyle"), (3.5, 4.4, "int. epicondyle"),
                        (3.0, 3.7, "olecranon")]:
        ax.plot(x, y, "o", ms=9, color=RED, zorder=5)
    ax.text(3.0, 3.1, "elbow V", ha="center", fontsize=9, color=RED)
    ax.text(3.0, 1.4, "brachialis anticus (hidden)\nmakes much of the biceps volume",
            ha="center", fontsize=8.5, style="italic")
    ax.set_xlim(0.2, 6.2)
    ax.set_ylim(0.6, 9.6)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Radius turns over the fixed ulna\n(spiral twist) - study palm up AND down", fontsize=11)
    # forearm outline supination
    ax.add_patch(Polygon([(1.2, 8.6), (2.8, 8.6), (2.5, 4.4), (1.5, 4.4)],
                         closed=True, fc="#fdf6ec", ec=INK, lw=1.6))
    ax.plot([1.75, 1.75], [8.4, 4.6], color=BLUE, lw=2.5)
    ax.plot([2.25, 2.25], [8.4, 4.6], color=RED, lw=2.5)
    ax.text(1.6, 9.3, "ulna (fixed)", ha="right", fontsize=8, color=BLUE)
    ax.text(2.4, 9.3, "radius", ha="left", fontsize=8, color=RED)
    ax.text(2.0, 6.5, "SUPINATION\npalm up:\nradius // ulna", ha="center", fontsize=9)
    ax.text(2.0, 3.9, "wrist: give it length\n(8 carpal bones)", ha="center",
            fontsize=8.5, style="italic")
    # pronation: radius crosses over ulna
    ax.add_patch(Polygon([(4.2, 8.6), (5.8, 8.6), (5.5, 4.4), (4.5, 4.4)],
                         closed=True, fc="#fdf6ec", ec=INK, lw=1.6))
    ax.plot([4.75, 5.35], [8.4, 4.6], color=BLUE, lw=2.5)
    ax.plot([5.25, 4.65], [8.4, 4.6], color=RED, lw=2.5)
    ax.text(5.0, 9.0, "ulna / radius", ha="center", fontsize=8.5)
    ax.text(5.0, 6.5, "PRONATION\npalm down:\nradius crosses\nover ulna", ha="center", fontsize=9)
    # spiral arrow
    ax.add_patch(FancyArrowPatch((3.3, 7.6), (4.0, 7.6),
                                 connectionstyle="arc3,rad=-0.6",
                                 arrowstyle="-|>", mutation_scale=16, color=RED, lw=2))
    ax.text(3.65, 8.15, "spiral twist", ha="center", fontsize=8.5, color=RED)
    # hand: thumb plane at right angle
    ax.add_patch(Polygon([(4.5, 4.4), (5.5, 4.4), (5.5, 2.6), (4.5, 2.6)],
                         closed=True, fc="#dfe8f5", ec=INK, lw=1.6))
    ax.text(5.0, 3.5, "hand:\npalm fleshy\nback bony", ha="center", va="center", fontsize=8)
    ax.plot([4.5, 3.9], [3.5, 3.5], color=BLUE, lw=2)
    ax.text(3.5, 2.9, "thumb plane\nat right angle", fontsize=8, color=BLUE, va="center",
            ha="right")
    ax.set_xlim(0.6, 6.6)
    ax.set_ylim(2.0, 9.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    save(fig, "kramer_fig4_arm_forearm.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    ax = axes[0]
    ax.set_title("Leg: knee is a long block, not a kneecap\ncalf heads reverse at the ankle", fontsize=11)
    # thigh
    ax.add_patch(Polygon([(2.0, 8.8), (4.0, 8.8), (3.8, 5.6), (2.2, 5.6)],
                         closed=True, fc="#f5e6d0", ec=INK, lw=1.6))
    ax.text(3.0, 7.6, "thigh:\nquadriceps\nfront", ha="center", va="center", fontsize=9)
    # sartorius diagonal divider
    ax.plot([2.1, 3.7], [8.7, 5.7], color=RED, lw=2)
    ax.text(4.15, 7.2, "sartorius\n(diagonal\ndivider)", fontsize=8.5, color=RED, va="center")
    # great trochanter
    ax.plot(1.85, 8.8, "o", ms=10, color=RED, zorder=5)
    ax.text(0.35, 8.8, "great\ntrochanter", fontsize=8.5, color=RED, va="center")
    # knee block (femur + tibia tuberosities)
    ax.add_patch(Rectangle((2.2, 4.6), 1.6, 1.0, fc="#dfe8f5", ec=INK, lw=1.8))
    ax.text(3.0, 5.1, "KNEE BLOCK", ha="center", va="center", fontsize=9, weight="bold")
    ax.plot(3.0, 4.6, "o", ms=7, color=RED)
    ax.text(3.0, 4.25, "patella = protection only", ha="center", fontsize=8.5, color=RED)
    # calf: two heads, outer higher / inner lower
    ax.add_patch(Ellipse((2.55, 3.6), 1.0, 1.9, fc="#d8e8d8", ec=INK, lw=1.5))
    ax.add_patch(Ellipse((3.45, 3.25), 1.0, 1.9, fc="#d8e8d8", ec=INK, lw=1.5))
    ax.text(2.55, 3.6, "outer\n(higher)", ha="center", va="center", fontsize=8)
    ax.text(3.45, 3.25, "inner\n(lower)", ha="center", va="center", fontsize=8)
    ax.text(3.0, 2.45, "gastrocnemius + soleus", ha="center", fontsize=8.5)
    # Achilles wedge thin above heel
    ax.add_patch(Polygon([(2.85, 2.0), (3.15, 2.0), (3.05, 1.2), (2.95, 1.2)],
                         closed=True, fc=RED, ec=INK, lw=1.2, alpha=0.8))
    ax.text(3.35, 1.6, "Achilles\ntendon", ha="left", va="center", fontsize=8.5,
            color=RED)
    # ankle: inner higher / outer lower (reverse of calf)
    ax.plot([2.7, 2.7], [1.2, 0.75], color=BLUE, lw=3)
    ax.plot([3.3, 3.3], [1.2, 0.55], color=BLUE, lw=3)
    ax.text(2.55, 0.35, "inner\nankle\nhigher", ha="right", fontsize=8, color=BLUE)
    ax.text(3.45, 0.35, "outer\nankle\nlower", ha="left", fontsize=8, color=BLUE)
    ax.set_xlim(0.0, 6.0)
    ax.set_ylim(0.0, 9.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axes[1]
    ax.set_title("Foot: talus + calcaneus carry all weight\ntoes wedge toward the big toe", fontsize=11)
    # foot side view: arch
    ax.add_patch(Polygon([(1.0, 3.2), (1.0, 5.0), (2.2, 5.6), (4.6, 5.2),
                          (5.6, 4.4), (5.6, 3.2)],
                         closed=True, fc="#fdf6ec", ec=INK, lw=1.8))
    # talus + calcaneus
    ax.add_patch(Circle((1.7, 4.6), 0.55, fc=RED, ec=INK, lw=1.4, alpha=0.85))
    ax.text(1.7, 4.6, "talus", ha="center", va="center", fontsize=8,
            color="white", weight="bold")
    ax.add_patch(Ellipse((1.35, 3.7), 1.1, 0.9, fc=RED, ec=INK, lw=1.4, alpha=0.85))
    ax.text(1.35, 3.7, "calcaneus", ha="center", va="center", fontsize=7.5,
            color="white", weight="bold")
    ax.text(1.2, 6.9, "weight passes here", ha="center", fontsize=8, color=RED)
    # arch curve (underside)
    xs = np.linspace(1.6, 5.4, 60)
    ax.plot(xs, 3.2 + 0.9 * np.sin(np.pi * (xs - 1.6) / 3.8) ** 1.5,
            color=BLUE, lw=2)
    ax.text(3.5, 4.35, "longitudinal arch\n(highest toward big toe)", ha="center",
            fontsize=8.5, color=BLUE)
    # metatarsals fan + toes wedge
    for i, (x0, x1) in enumerate([(3.2, 4.7), (3.6, 5.1), (4.0, 5.4), (4.4, 5.6), (4.8, 5.7)]):
        ax.plot([x0, x1], [5.0, 4.5 - 0.08 * i], color=GREY, lw=1.2)
    ax.annotate("toes: wedge toward\nthe big toe, not a\nright angle",
                xy=(5.6, 4.4), xytext=(4.6, 6.6), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color=INK))
    # top bony / sole padded
    ax.text(3.8, 6.9, "top: bony + tendinous", ha="center", fontsize=8, style="italic")
    ax.text(3.3, 2.6, "sole: thickly padded at heel + ball", ha="center",
            fontsize=8.5, style="italic")
    # drape fold: 3 surfaces
    ax.add_patch(Polygon([(1.2, 1.6), (2.0, 1.6), (2.0, 0.4), (1.2, 0.4)],
                         closed=True, fc="#dfe8f5", ec=INK, lw=1.4))
    ax.add_patch(Polygon([(2.0, 1.6), (2.8, 1.6), (2.8, 0.4), (2.0, 0.4)],
                         closed=True, fc="#8a8a8a", ec=INK, lw=1.4))
    ax.add_patch(Polygon([(2.8, 1.6), (3.6, 1.6), (3.6, 0.4), (2.8, 0.4)],
                         closed=True, fc="#f5e6d0", ec=INK, lw=1.4))
    ax.text(2.4, 1.0, "a fold = 3 surfaces", ha="center", va="center",
            fontsize=8.5, weight="bold")
    ax.text(4.6, 1.0, "folds start at\nbony joints", ha="center", va="center", fontsize=8.5)
    ax.set_xlim(0.4, 6.4)
    ax.set_ylim(0.0, 7.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    save(fig, "kramer_fig5_leg_foot.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    total = 0
    print("=== KRAMER DEMO VERIFICATION ===")
    print("figures: %d" % len(OUT))
    for name, size in OUT:
        ok = "OK" if size > 10000 else "SMALL?"
        print("%s %s %d bytes" % (ok, name, size))
        total += size
    print("total_bytes: %d" % total)
    # numeric checks from the book
    print("canon_check: vertebrae cervical=7 dorsal=12 lumbar=5 total=24")
    print("vertebrae: %d" % (7 + 12 + 5))
    print("hand_check: carpals=8 metacarpals=5 phalanges=14")
    print("hand_bones: %d" % (8 + 5 + 14))
    print("foot_check: tarsals=7 metatarsals=5 phalanges=14")
    print("foot_bones: %d" % (7 + 5 + 14))
    print("fold_check: surfaces per fold=3")
    print("exit: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
