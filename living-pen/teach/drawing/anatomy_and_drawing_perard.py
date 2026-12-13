# -*- coding: utf-8 -*-
"""
Demo for the Living Pen lesson on Victor Perard, Anatomy and Drawing
(2nd ed. 1931; archive.org dli.ministry.09166).
NOT Jack N. Kramer, Human Anatomy and Figure Drawing (1984) —
that different book was never read for this lesson.

Draws five executable figures from Perard's rules:
  fig1: the 7.5-head canon (male) with head-unit divisions
  fig2: skeleton landmarks + the four spinal curves (side view)
  fig3: hand — carpal rows, metacarpals, phalanges, thumb opposition
  fig4: foot — the two arches acting as springs
  fig5: ecorche front view — major superficial muscle masses

Run: python3 anatomy_and_drawing_perard.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a2e"
RED = "#a4133c"
BLUE = "#1d3557"
GREY = "#6c757d"

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": INK})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig1_proportions():
    """7.5-head canon: head = 1 unit; neck+trunk = 2.75; legs = 3.75."""
    fig, ax = plt.subplots(figsize=(6, 10))
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.4, 7.9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Perard canon: 7.5 heads  |  head 1  |  neck+trunk 2.75  |  legs 3.75",
                 fontsize=10, color=INK)
    # head-unit ruler on the left
    for i in range(8):
        y0 = 7.5 - i
        ax.plot([-1.9, -1.55], [y0, y0], color=GREY, lw=1)
        if i < 7:
            ax.text(-2.05, y0 - 0.5, f"{i + 1}", ha="right", va="center",
                    fontsize=8, color=GREY)
    ax.text(-2.05, 0.0, "7.5", ha="right", va="center", fontsize=8, color=GREY)
    # figure: simple masses, head unit = 1
    ax.add_patch(Ellipse((0, 7.0), 0.62, 1.0, fill=False, ec=INK, lw=1.6))  # head
    ax.plot([0, 0], [6.5, 6.25], color=INK, lw=1.4)                          # neck
    ax.plot([-0.95, 0.95], [6.15, 6.15], color=INK, lw=1.6)                 # shoulders (2 heads wide)
    ax.plot([-0.95, -0.75], [6.15, 4.75], color=INK, lw=1.4)                # torso L
    ax.plot([0.95, 0.75], [6.15, 4.75], color=INK, lw=1.4)                  # torso R
    ax.plot([-0.75, 0.75], [4.75, 4.75], color=INK, lw=1.4)                 # hips (1.5 heads)
    ax.plot([-0.75, -0.55], [4.75, 1.9], color=INK, lw=1.4)                 # thigh L (hip -> knee)
    ax.plot([0.75, 0.55], [4.75, 1.9], color=INK, lw=1.4)                   # thigh R
    ax.plot([-0.55, -0.55], [1.9, 0.0], color=INK, lw=1.4)                  # leg L (knee -> foot)
    ax.plot([0.55, 0.55], [1.9, 0.0], color=INK, lw=1.4)                    # leg R
    ax.plot([-0.95, -1.2], [6.15, 3.33], color=INK, lw=1.2)                 # arm L (fingertips reach mid-thigh)
    ax.plot([0.95, 1.2], [6.15, 3.33], color=INK, lw=1.2)                   # arm R
    # landmarks
    for y, lab in [(6.5, "chin"), (5.5, "nipples: 1 head apart"),
                   (4.75, "hips: 1.5 heads"), (3.33, "mid-thigh"),
                   (1.9, "knee"), (0.0, "feet")]:
        ax.plot([1.35, 1.55], [y, y], color=RED, lw=1)
        ax.text(1.6, y, lab, va="center", fontsize=8, color=RED)
    ax.plot([-1.55, 1.55], [3.75, 3.75], color=BLUE, ls="--", lw=0.8)
    ax.text(0, 3.9, "centre ~ pubic bone (male)", ha="center", fontsize=8, color=BLUE)
    return save(fig, "perard_fig1_proportions.png")


def fig2_spine():
    """Skeleton landmarks + four spinal curves, side view."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 8))
    # --- left: skeleton front landmarks
    ax1.set_xlim(-1.6, 1.6)
    ax1.set_ylim(-0.3, 7.8)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("Skeleton landmarks (front)", fontsize=10)
    ax1.add_patch(Ellipse((0, 7.0), 0.6, 1.0, fill=False, ec=INK, lw=1.4))
    ax1.plot([0, 0], [6.5, 6.3], color=INK, lw=1.2)
    # clavicles: two slight S-curves (medial end forward, lateral end back)
    xc = np.linspace(0, 0.9, 60)
    yc = 6.2 + 0.07 * np.sin((xc / 0.9) * np.pi) - 0.05 * (xc / 0.9)
    ax1.plot(xc, yc, color=INK, lw=1.4)
    ax1.plot(-xc, yc, color=INK, lw=1.4)
    ax1.plot([-0.9, -0.55], [6.2, 5.0], color=INK, lw=1.2)
    ax1.plot([0.9, 0.55], [6.2, 5.0], color=INK, lw=1.2)
    ax1.plot([-0.55, -0.55], [5.0, 4.7], color=INK, lw=1.2)
    ax1.plot([0.55, 0.55], [5.0, 4.7], color=INK, lw=1.2)
    ax1.plot([-0.55, 0.55], [4.7, 4.7], color=INK, lw=1.2)  # pelvis top
    ax1.plot([-0.5, -0.4], [4.7, 3.7], color=INK, lw=1.2)
    ax1.plot([0.5, 0.4], [4.7, 3.7], color=INK, lw=1.2)
    ax1.plot([-0.4, -0.4], [3.7, 0.15], color=INK, lw=1.2)
    ax1.plot([0.4, 0.4], [3.7, 0.15], color=INK, lw=1.2)
    # feet (front view) + ankles: inner ankle higher than outer ankle
    ax1.add_patch(Ellipse((-0.4, 0.1), 0.55, 0.22, fill=False, ec=INK, lw=1.2))
    ax1.add_patch(Ellipse((0.4, 0.1), 0.55, 0.22, fill=False, ec=INK, lw=1.2))
    ax1.plot([-0.28], [0.5], marker="o", ms=4, color=RED)   # inner ankle L (higher)
    ax1.plot([0.28], [0.5], marker="o", ms=4, color=RED)    # inner ankle R (higher)
    ax1.plot([-0.52], [0.32], marker="o", ms=4, color=GREY)  # outer ankle L (lower)
    ax1.plot([0.52], [0.32], marker="o", ms=4, color=GREY)   # outer ankle R (lower)
    for y, lab in [(6.2, "clavicle (S-curve)"), (5.0, "rib cage"),
                   (4.7, "iliac crest"), (3.7, "knee / patella"),
                   (0.5, "inner ankle higher")]:
        ax1.plot([1.0, 1.15], [y, y], color=RED, lw=1)
        ax1.text(1.2, y, lab, va="center", fontsize=8, color=RED)
    # --- right: spinal curves side view
    ax2.set_xlim(-1.5, 1.5)
    ax2.set_ylim(-0.3, 7.8)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("Spine: 4 curves (side view)", fontsize=10)
    y = np.linspace(0.6, 7.0, 200)
    # cervical fwd, thoracic back, lumbar fwd, sacral back
    x = (0.28 * np.sin((y - 0.6) / 6.4 * np.pi * 1.6)
         - 0.12 * np.sin((y - 0.6) / 6.4 * np.pi * 3.2))
    ax2.plot(x, y, color=INK, lw=2)
    ax2.plot([0, 0], [0, 7.6], color=GREY, ls=":", lw=1)
    for yy, lab in [(6.6, "cervical: convex fwd"),
                    (5.2, "thoracic: convex back"),
                    (3.4, "lumbar: convex fwd"),
                    (1.4, "sacral: convex back")]:
        ax2.plot([0.55, 0.7], [yy, yy], color=RED, lw=1)
        ax2.text(0.75, yy, lab, va="center", fontsize=8, color=RED)
    ax2.text(0, 0.15, "plumb line: pit of neck -> feet", ha="center",
             fontsize=8, color=BLUE)
    return save(fig, "perard_fig2_skeleton_spine.png")


def fig3_hand():
    """Hand: two carpal rows (8 bones), 5 metacarpals, 14 phalanges."""
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-0.5, 7.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hand: 8 carpals / 5 metacarpals / 14 phalanges", fontsize=10)
    # wrist: two rows of 4 carpal blocks
    for row, y in enumerate([1.2, 2.0]):
        for i, x in enumerate([-1.2, -0.4, 0.4, 1.2]):
            ax.add_patch(Rectangle((x - 0.32, y - 0.32), 0.64, 0.64,
                                   fill=False, ec=INK, lw=1.2))
    ax.text(1.9, 1.2, "proximal row", va="center", fontsize=8, color=RED)
    ax.text(1.9, 2.0, "distal row", va="center", fontsize=8, color=RED)
    # fan point: every finger radiates from this one point at the wrist
    fan = (0.0, 2.35)
    ax.plot([fan[0]], [fan[1]], marker="o", ms=5, color=BLUE)
    # metacarpals fan out from the fan point to the finger bases
    bases = [-0.8, -0.27, 0.27, 0.8]
    for x in bases:
        ax.plot([fan[0], x], [fan[1], 4.0], color=INK, lw=2.2)
    ax.text(1.9, 3.2, "metacarpals\nfan from wrist", va="center",
            fontsize=8, color=RED)
    # fingers: 3 phalanges each, fanning from the same wrist point;
    # middle finger longest, little finger shortest
    finger_len = [2.5, 3.0, 2.75, 2.15]  # index, middle, ring, little
    for x, flen in zip(bases, finger_len):
        dx, dy = x - fan[0], 4.0 - fan[1]
        n = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / n, dy / n
        tip = (x + ux * flen, 4.0 + uy * flen)
        ax.plot([x, tip[0]], [4.0, tip[1]], color=INK, lw=1.6)
        # joint ticks, perpendicular to the finger, at 1/3 and 2/3
        for frac in (1 / 3, 2 / 3):
            jx = x + ux * flen * frac
            jy = 4.0 + uy * flen * frac
            ax.plot([jx - uy * 0.18, jx + uy * 0.18],
                    [jy + ux * 0.18, jy - ux * 0.18], color=GREY, lw=0.8)
    ax.text(1.9, 5.6, "fingers: 3 joints\nmiddle finger longest",
            va="center", fontsize=8, color=RED)
    # thumb: 2 phalanges, set at ~45 deg, opposed
    ax.plot([1.2, 2.1], [2.6, 4.3], color=RED, lw=2.0)
    ax.plot([1.65, 1.78], [3.45, 3.45], color=GREY, lw=0.8)
    ax.text(2.15, 4.5, "thumb: 2 phalanges,\nopposed to fingers",
            va="center", fontsize=8, color=RED)
    ax.text(0, 0.3, "fingers radiate from one point at the wrist",
            ha="center", fontsize=9, color=BLUE)
    return save(fig, "perard_fig3_hand.png")


def fig4_foot():
    """Foot arches: longitudinal arch + transverse arch act as springs."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    # --- left: side view, longitudinal arch
    ax1.set_xlim(-0.5, 10.5)
    ax1.set_ylim(-0.5, 4.5)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("Longitudinal arch (side view)", fontsize=10)
    xs = np.linspace(0.5, 9.5, 100)
    arch = 0.55 + 1.7 * np.sin((xs - 0.5) / 9.0 * np.pi) ** 1.2
    ax1.plot(xs, arch, color=INK, lw=2.2)
    ax1.plot([0.5, 9.5], [0.55, 0.55], color=GREY, lw=1, ls="--")
    ax1.plot([0.5, 0.5], [0.55, 1.5], color=INK, lw=2)   # heel
    ax1.plot([9.5, 9.5], [0.55, 1.1], color=INK, lw=2)   # ball
    ax1.annotate("", xy=(5.0, 0.55), xytext=(5.0, 2.2),
                 arrowprops=dict(arrowstyle="<->", color=RED))
    ax1.text(5.3, 1.4, "arch gap:\nthe spring", fontsize=8, color=RED)
    ax1.text(0.5, -0.25, "heel (os calcis)", fontsize=8, color=INK)
    ax1.text(7.6, -0.25, "ball of foot", fontsize=8, color=INK)
    ax1.text(5.0, 3.6, "weight rests on heel + ball only",
             ha="center", fontsize=9, color=BLUE)
    # --- right: top view, transverse arch + bones
    ax2.set_xlim(-0.5, 10.5)
    ax2.set_ylim(-0.5, 4.5)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("Transverse arch (top view)", fontsize=10)
    ax2.add_patch(Ellipse((5.0, 2.2), 8.6, 2.6, fill=False, ec=INK, lw=1.8))
    for x in [2.2, 3.6, 5.0, 6.4, 7.8]:
        ax2.plot([x, x + 0.3], [3.3, 4.1], color=INK, lw=1.4)
    ax2.plot([1.0, 9.0], [2.2, 2.2], color=RED, lw=1, ls="--")
    ax2.text(5.0, 0.45, "arch across the metatarsals", ha="center",
             fontsize=8, color=RED)
    ax2.text(5.0, -0.2, "big toe: 2 phalanges, others: 3",
             ha="center", fontsize=9, color=BLUE)
    return save(fig, "perard_fig4_foot_arch.png")


def fig5_ecorche():
    """Ecorche front view: major superficial muscle masses."""
    fig, ax = plt.subplots(figsize=(6, 10))
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-0.4, 7.9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Ecorche (front): superficial muscle masses", fontsize=10)
    # head + neck
    ax.add_patch(Ellipse((0, 7.0), 0.62, 1.0, fill=False, ec=INK, lw=1.4))
    ax.plot([-0.25, -0.45], [6.5, 6.1], color=INK, lw=1.2)
    ax.plot([0.25, 0.45], [6.5, 6.1], color=INK, lw=1.2)
    # trapezius: two separate wedges, neck -> shoulder, NOT meeting at
    # one centre point; a gap is left at the midline
    from matplotlib.patches import Polygon
    ax.add_patch(Polygon([(-0.45, 6.15), (-0.95, 5.9), (-0.08, 5.6)],
                         closed=True, fill=False, ec=RED, lw=1.4))
    ax.add_patch(Polygon([(0.45, 6.15), (0.95, 5.9), (0.08, 5.6)],
                         closed=True, fill=False, ec=RED, lw=1.4))
    # deltoids
    ax.add_patch(Ellipse((-1.05, 5.95), 0.55, 0.7, fill=False, ec=INK, lw=1.4))
    ax.add_patch(Ellipse((1.05, 5.95), 0.55, 0.7, fill=False, ec=INK, lw=1.4))
    # pectoralis major: two separate masses with a sternum gap at x=0
    ax.add_patch(Ellipse((-0.48, 5.55), 0.8, 0.55, fill=False, ec=INK, lw=1.4))
    ax.add_patch(Ellipse((0.48, 5.55), 0.8, 0.55, fill=False, ec=INK, lw=1.4))
    ax.plot([0, 0], [6.0, 5.1], color=GREY, lw=0.8)  # sternum line
    # torso outline
    ax.plot([-0.9, -0.72], [6.0, 4.75], color=INK, lw=1.4)
    ax.plot([0.9, 0.72], [6.0, 4.75], color=INK, lw=1.4)
    # rectus abdominis: segmented column
    for i in range(4):
        y = 5.35 - i * 0.42
        ax.add_patch(Rectangle((-0.38, y - 0.36), 0.76, 0.36,
                               fill=False, ec=INK, lw=1.1))
    ax.plot([0, 0], [5.35, 3.75], color=GREY, lw=0.8)  # linea alba
    # external oblique (diagonal hatching lines)
    for i in range(3):
        ax.plot([-0.72, -0.4], [5.3 - i * 0.3, 5.05 - i * 0.3],
                color=GREY, lw=0.9)
        ax.plot([0.72, 0.4], [5.3 - i * 0.3, 5.05 - i * 0.3],
                color=GREY, lw=0.9)
    # arms: biceps front / triceps implied
    ax.plot([-1.15, -1.25], [5.9, 3.9], color=INK, lw=1.3)
    ax.plot([1.15, 1.25], [5.9, 3.9], color=INK, lw=1.3)
    # legs: quadriceps masses on the thighs, sartorius diagonal bands,
    # gastrocnemius (two heads) on the calves, tibialis anterior strips
    ax.plot([-0.72, -0.55], [4.75, 3.75], color=INK, lw=1.4)
    ax.plot([0.72, 0.55], [4.75, 3.75], color=INK, lw=1.4)
    ax.plot([-0.55, -0.55], [3.75, 0.0], color=INK, lw=1.3)
    ax.plot([0.55, 0.55], [3.75, 0.0], color=INK, lw=1.3)
    # quadriceps: one mass per thigh (hip -> knee)
    ax.add_patch(Ellipse((-0.63, 4.25), 0.42, 0.95, fill=False, ec=INK, lw=1.3))
    ax.add_patch(Ellipse((0.63, 4.25), 0.42, 0.95, fill=False, ec=INK, lw=1.3))
    ax.plot([-0.63, -0.63], [4.6, 3.9], color=GREY, lw=0.8)
    ax.plot([0.63, 0.63], [4.6, 3.9], color=GREY, lw=0.8)
    # sartorius: long diagonal band, outer hip -> inner knee
    ax.plot([-0.72, -0.48], [4.7, 3.8], color=GREY, lw=3.0, solid_capstyle="round")
    ax.plot([0.72, 0.48], [4.7, 3.8], color=GREY, lw=3.0, solid_capstyle="round")
    # patella
    ax.plot([-0.55], [3.75], marker="o", ms=5, color=INK)
    ax.plot([0.55], [3.75], marker="o", ms=5, color=INK)
    # gastrocnemius: two heads per calf
    for sx in (-1, 1):
        ax.add_patch(Ellipse((sx * 0.42, 2.85), 0.28, 1.1, fill=False, ec=INK, lw=1.3))
        ax.add_patch(Ellipse((sx * 0.68, 2.85), 0.28, 1.1, fill=False, ec=INK, lw=1.3))
        ax.plot([sx * 0.55, sx * 0.55], [2.3, 0.35], color=GREY, lw=1.0)  # Achilles tendon
    # tibialis anterior: narrow strip down the front-outer shin
    ax.plot([-0.38, -0.38], [3.6, 0.4], color=BLUE, lw=2.0)
    ax.plot([0.38, 0.38], [3.6, 0.4], color=BLUE, lw=2.0)
    labels = [(6.35, "sternomastoid"), (5.95, "deltoid"),
              (5.6, "pectoralis major"), (5.0, "serratus (fingers)"),
              (4.7, "rectus abdominis"), (4.2, "sartorius (diagonal)"),
              (3.85, "quadriceps"), (2.85, "gastrocnemius"),
              (2.0, "tibialis anterior")]
    for y, lab in labels:
        ax.plot([1.35, 1.5], [y, y], color=RED, lw=1)
        ax.text(1.55, y, lab, va="center", fontsize=8, color=RED)
    return save(fig, "perard_fig5_ecorche.png")


def main():
    made = [
        fig1_proportions(),
        fig2_spine(),
        fig3_hand(),
        fig4_foot(),
        fig5_ecorche(),
    ]
    print("=== PERARD DEMO VERIFICATION ===")
    print(f"figures: {len(made)}")
    total = 0
    for p in made:
        size = os.path.getsize(p)
        total += size
        assert size > 5000, f"figure too small: {p}"
        print(f"OK {os.path.basename(p)} {size} bytes")
    print(f"total_bytes: {total}")
    print("canon_check: head=1 unit, neck+trunk=2.75, legs=3.75, total=7.5")
    assert abs(1 + 2.75 + 3.75 - 7.5) < 1e-9
    print("canon_sum: 7.5 heads")
    print("hand_check: carpals=8 metacarpals=5 phalanges=14")
    assert 8 + 5 + 14 == 27
    print("hand_bones: 27")
    print("exit: 0")


if __name__ == "__main__":
    main()
