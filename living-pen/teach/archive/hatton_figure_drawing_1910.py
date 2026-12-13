#!/usr/bin/env python3
"""
Richard G. Hatton — "Figure Drawing" (London: Chapman and Hall, 1910)
Executable demos for the lesson. Six figures, all generated with
matplotlib / numpy (no external assets).

Figure 1: the cylinder principle — a limb as a foreshortened cylinder
           (oval end-lines) and a head reduced to planes meeting in
           ridges, the antidote to the "sausagey" limb.
Figure 2: first lines of the head — the acorn-in-its-cup oval, the
           face divided into three equal parts, eyes half-way down.
Figure 3: proportions — the figure of seven and a half heads, centre
           at the trochanters, shoulders and waist at the thirds.
Figure 4: the planes of the face — brow-line, cheek-lines, nose
           diamond, chin triangle; the eye as a narrow oval with
           blunt ends.
Figure 5: the arm — pronation vs supination, the subcutaneous ulna
           line, the hand begun with the back line and the index
           finger curve, fingers fanning (never parallel).
Figure 6: drapery — cords radiating from points of support, one fold
           dividing into two as it descends, opposing systems meeting
           at an angle.

Run: python3 hatton_figure_drawing_1910.py
Output: hatton1910_fig1_cylinder.png ... hatton1910_fig6_drapery.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle, Arc

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a2e"
RED = "#8b1a1a"
BLUE = "#1a4a8b"
GREY = "#6b6b6b"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print("wrote", name)
    return path


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_title("Cylinder, foreshortened", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    # foreshortened cylinder: two long lines + oval ends
    ax.plot([2, 8], [4.6, 3.4], color=INK, lw=2)
    ax.plot([2, 8], [2.6, 1.4], color=INK, lw=2)
    ax.add_patch(Ellipse((2, 3.6), 1.0, 2.0, angle=18, fill=False, ec=INK, lw=2))
    ax.add_patch(Ellipse((8, 2.4), 1.0, 2.0, angle=18, fill=False, ec=INK, lw=2))
    # shading strokes at right angles to the limb direction
    for t in np.linspace(0.15, 0.85, 7):
        x = 2 + 6 * t
        ytop = 4.6 - 1.2 * t
        ybot = 2.6 - 1.2 * t
        ax.plot([x, x + 0.25], [ytop, ybot], color=BLUE, lw=1.2)
    ax.text(5, 0.4, "near end oval, far end oval:\nthe curve tells the recession",
            ha="center", fontsize=9, color=GREY)

    ax = axes[1]
    ax.set_title("Planes, not sausage", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    # a limb as two planes meeting in one main ridge
    ax.add_patch(Polygon([(2, 5), (5, 5.6), (8, 4.4), (8, 1.6), (5, 2.2), (2, 1.2)],
                         closed=True, fill=False, ec=INK, lw=2))
    ax.plot([2, 5, 8], [3.1, 3.9, 3.0], color=RED, lw=2)  # the ridge
    ax.add_patch(Polygon([(2, 5), (5, 5.6), (5, 3.9), (2, 3.1)], closed=True,
                         facecolor="#dfe8f5", ec="none", alpha=0.9))
    ax.add_patch(Polygon([(5, 3.9), (8, 4.4), (8, 1.6), (5, 2.2), (5, 3.9)],
                         closed=True, facecolor="#f5e3df", ec="none", alpha=0.9))
    ax.text(3.4, 4.6, "light plane", fontsize=9, color=BLUE)
    ax.text(6.2, 2.4, "shade plane", fontsize=9, color=RED)
    ax.text(5, 0.4, "one main ridge down the limb:\ntwo planes, never a stuffed tube",
            ha="center", fontsize=9, color=GREY)
    fig.tight_layout()
    return save(fig, "hatton1910_fig1_cylinder.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(5.5, 6.5))
    ax.set_title("First lines of the head: acorn in its cup", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    # cranium (cup) + face oval (acorn)
    ax.add_patch(Ellipse((5, 7.6), 6.4, 7.2, fill=False, ec=INK, lw=2))
    ax.add_patch(Ellipse((5, 6.0), 5.0, 6.6, fill=False, ec=INK, lw=2))
    # three equal divisions of the face: hair-line, brows, nose-end, chin
    for y, lab in [(9.3, "hair-line"), (7.5, "brows"), (5.7, "nose end"), (3.9, "chin")]:
        ax.plot([2.6, 7.4], [y, y], color=BLUE, lw=1.2, ls="--")
        ax.text(7.7, y, lab, fontsize=9, va="center", color=BLUE)
    # eyes half-way down the whole head
    ax.plot([2.6, 7.4], [6.6, 6.6], color=RED, lw=1.5)
    ax.text(7.7, 6.6, "eyes: half-way", fontsize=9, va="center", color=RED)
    # mouth a third down the lowest division
    ax.plot([4.2, 5.8], [4.5, 4.5], color=INK, lw=1.5)
    ax.text(7.7, 4.5, "mouth", fontsize=9, va="center", color=GREY)
    # neck lines: diverge, convex above, concave below
    ax.plot([4.2, 3.6], [3.9, 0.6], color=INK, lw=2)
    ax.plot([5.8, 6.4], [3.9, 0.6], color=INK, lw=2)
    ax.text(5, 11.4, "woman: generous curve;  man: more angular",
            ha="center", fontsize=9, color=GREY)
    fig.tight_layout()
    return save(fig, "hatton1910_fig2_head.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(5.5, 8))
    ax.set_title("Seven and a half heads; centre at the trochanters", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 16)
    ax.set_aspect("equal")
    ax.axis("off")
    # head unit
    hu = 2.0
    total = 7.5 * hu
    x0, y0 = 5.0, 0.5
    # figure centre line + head divisions
    for i in range(8):
        y = y0 + i * hu
        ax.plot([3.2, 6.8], [y, y], color=BLUE, lw=0.8, ls="--" if i else "-")
        ax.text(7.0, y, f"{i}", fontsize=8, color=BLUE, va="center")
    # body outline (schematic, front view)
    ax.add_patch(Ellipse((5, y0 + 7.0 * hu), 1.6, 1.0, fill=False, ec=INK, lw=2))  # head
    ax.plot([4.4, 3.4], [y0 + 6.5 * hu, y0 + 5.6 * hu], color=INK, lw=2)  # neck L
    ax.plot([5.6, 6.6], [y0 + 6.5 * hu, y0 + 5.6 * hu], color=INK, lw=2)  # neck R
    ax.plot([3.4, 3.0], [y0 + 5.6 * hu, y0 + 4.4 * hu], color=INK, lw=2)  # shoulder L
    ax.plot([6.6, 7.0], [y0 + 5.6 * hu, y0 + 4.4 * hu], color=INK, lw=2)  # shoulder R
    ax.plot([3.0, 3.6], [y0 + 4.4 * hu, y0 + 3.0 * hu], color=INK, lw=2)  # chest L
    ax.plot([7.0, 6.4], [y0 + 4.4 * hu, y0 + 3.0 * hu], color=INK, lw=2)  # chest R
    ax.plot([3.6, 4.2], [y0 + 3.0 * hu, y0 + 0.0 * hu], color=INK, lw=2)  # leg L
    ax.plot([6.4, 5.8], [y0 + 3.0 * hu, y0 + 0.0 * hu], color=INK, lw=2)  # leg R
    # centre line at trochanters (3.75 heads from top)
    yc = y0 + 3.75 * hu
    ax.plot([2.6, 7.4], [yc, yc], color=RED, lw=2)
    ax.text(7.6, yc, "centre:\ntrochanters", fontsize=9, color=RED, va="center")
    # knee at 6.5 heads from top
    yk = y0 + 1.0 * hu
    ax.plot([3.9, 6.1], [yk, yk], color=GREY, lw=1, ls=":")
    ax.text(7.6, yk, "knee: 6.5 heads", fontsize=8, color=GREY, va="center")
    # thirds: shoulders / waist
    ax.text(1.2, y0 + 5.6 * hu, "shoulders", fontsize=9, color=BLUE, rotation=90, va="center")
    ax.text(1.2, y0 + 3.0 * hu, "waist", fontsize=9, color=BLUE, rotation=90, va="center")
    fig.tight_layout()
    return save(fig, "hatton1910_fig3_proportions.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.5))
    ax = axes[0]
    ax.set_title("Ridge-lines of the face", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Ellipse((5, 5), 6.4, 8.0, fill=False, ec=INK, lw=2))
    # brow line
    ax.plot([2.6, 7.4], [7.2, 7.2], color=RED, lw=2)
    # cheek lines down to outer chin / mouth
    ax.plot([3.2, 3.8], [7.2, 4.6], color=BLUE, lw=1.5)
    ax.plot([6.8, 6.2], [7.2, 4.6], color=BLUE, lw=1.5)
    ax.plot([3.8, 4.4], [4.6, 3.4], color=BLUE, lw=1.5)
    ax.plot([6.2, 5.6], [4.6, 3.4], color=BLUE, lw=1.5)
    # forehead diagonals to nose top
    ax.plot([3.6, 4.8], [8.6, 7.6], color=GREY, lw=1.2)
    ax.plot([6.4, 5.2], [8.6, 7.6], color=GREY, lw=1.2)
    # nose diamond
    ax.add_patch(Polygon([(5, 7.6), (5.9, 6.2), (5, 4.9), (4.1, 6.2)],
                         closed=True, fill=False, ec=INK, lw=1.5))
    # chin triangle
    ax.add_patch(Polygon([(4.4, 3.4), (5.6, 3.4), (5, 2.2)],
                         closed=True, fill=False, ec=INK, lw=1.5))
    # eyes as narrow ovals with blunt ends
    ax.add_patch(Ellipse((3.9, 6.9), 1.3, 0.45, fill=False, ec=INK, lw=1.5))
    ax.add_patch(Ellipse((6.1, 6.9), 1.3, 0.45, fill=False, ec=INK, lw=1.5))
    ax.text(5, 0.6, "straightish first, curve later:\nridge first, softness after",
            ha="center", fontsize=9, color=GREY)

    ax = axes[1]
    ax.set_title("The eye: orbit is a slanted rectangle", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    # orbit rectangle, slanted down, outer border pushed back
    ax.add_patch(Polygon([(2, 7.5), (8, 6.8), (8, 4.2), (2, 4.9)],
                         closed=True, fill=False, ec=INK, lw=2))
    # lids: narrow oval, blunt ends, iris cut off above
    ax.add_patch(Ellipse((5, 5.9), 4.4, 1.5, angle=-4, fill=False, ec=INK, lw=2))
    circ = Circle((5, 5.9), 0.85, fill=False, ec=BLUE, lw=1.5)
    ax.add_patch(circ)
    ax.add_patch(Rectangle((3.6, 6.4), 2.8, 1.4, facecolor="white", ec="none"))
    ax.text(5, 3.2, "iris cut off above by the lid;\nlower lid cuts it sometimes below",
            ha="center", fontsize=9, color=GREY)
    ax.text(5, 1.4, "outer corner sinks back:\nthe orbit is not one flat plane",
            ha="center", fontsize=9, color=GREY)
    fig.tight_layout()
    return save(fig, "hatton1910_fig4_face.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.5))
    ax = axes[0]
    ax.set_title("Pronation vs supination", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    # supinate: thumb out, radius outside the humerus axis
    ax.plot([5, 5], [7, 1], color=GREY, lw=1, ls="--")
    ax.text(5, 7.4, "humerus axis", ha="center", fontsize=8, color=GREY)
    ax.plot([4.2, 3.4], [6.5, 1.5], color=INK, lw=2.5)   # ulna
    ax.plot([5.6, 6.6], [6.5, 1.5], color=BLUE, lw=2.5)  # radius, outside axis
    ax.text(3.0, 4.0, "ulna", fontsize=9, color=INK, rotation=80, va="center")
    ax.text(7.0, 4.0, "radius", fontsize=9, color=BLUE, rotation=-80, va="center")
    ax.text(5, 0.5, "supinate: thumb out,\nobtuse angle at the elbow",
            ha="center", fontsize=9, color=GREY)
    ax = axes[1]
    ax.set_title("First lines of the hand", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    # back of hand straight line, index finger graceful curve
    ax.plot([3, 7], [6.5, 6.5], color=INK, lw=2)
    ax.plot([7, 8.6], [6.5, 5.2], color=INK, lw=2)  # index finger
    ax.plot([7, 8.2], [6.5, 4.4], color=GREY, lw=1.5)  # middle
    ax.plot([7, 7.7], [6.5, 3.9], color=GREY, lw=1.5)  # ring
    ax.plot([7, 7.2], [6.5, 3.6], color=GREY, lw=1.5)  # little
    ax.plot([3, 2.2], [6.5, 4.6], color=RED, lw=2)  # thumb, out of plane
    ax.add_patch(Ellipse((4.6, 5.6), 2.6, 1.8, fill=False, ec=BLUE, lw=1.2))
    ax.text(5, 2.6, "fingers fan, never parallel;\nthumb sits out of their plane",
            ha="center", fontsize=9, color=GREY)
    ax.text(5, 1.2, "wrist: a buttress mass higher\nthan forearm and hand",
            ha="center", fontsize=9, color=GREY)
    fig.tight_layout()
    return save(fig, "hatton1910_fig5_arm_hand.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_title("Drapery: cords from points of support", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    # two points of support (shoulders)
    ax.plot([3, 3], [11, 11], marker="o", color=RED, ms=8)
    ax.plot([7, 7], [11, 11], marker="o", color=RED, ms=8)
    ax.text(3, 11.5, "shoulder", ha="center", fontsize=9, color=RED)
    ax.text(7, 11.5, "shoulder", ha="center", fontsize=9, color=RED)
    # cords radiating and dividing as they descend
    for x0, x1 in [(3, 2.2), (3, 3.4), (3, 4.6)]:
        ax.plot([x0, x1], [11, 1.5], color=INK, lw=1.6)
    for x0, x1 in [(7, 5.4), (7, 6.6), (7, 7.8)]:
        ax.plot([x0, x1], [11, 1.5], color=INK, lw=1.6)
    # a fold dividing into two
    ax.plot([5, 4.4], [11, 6], color=BLUE, lw=1.6)
    ax.plot([4.4, 3.8], [6, 1.5], color=BLUE, lw=1.6)
    ax.plot([4.4, 5.0], [6, 1.5], color=BLUE, lw=1.6)
    ax.text(5, 6.6, "one cord divides\ninto two", fontsize=8, color=BLUE, ha="center")
    # opposing systems meeting at an angle
    ax.plot([2.2, 5.0], [3.5, 2.2], color=GREY, lw=1.2, ls="--")
    ax.plot([7.8, 5.0], [3.5, 2.2], color=GREY, lw=1.2, ls="--")
    ax.text(5, 0.6, "opposing systems meet at an angle\nand die away — they do not cross",
            ha="center", fontsize=9, color=GREY)
    fig.tight_layout()
    return save(fig, "hatton1910_fig6_drapery.png")


def main():
    made = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    print(f"All {len(made)} figures generated OK.")


if __name__ == "__main__":
    main()
