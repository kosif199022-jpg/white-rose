#!/usr/bin/env python3
"""Demo for Hawkins & Wallis, Comparative Anatomy as Applied to the
Purposes of the Artist (1883), archive.org item comparativeanato00hawk.

Own reconstructions in code from the book's stated numbers and
procedures; no image from the book is copied:
  fig1 - gorilla vs human limb lengths (book's own inch measurements)
  fig2 - the human hand: 27 bones (8 carpals + 5 metacarpals + 14 phalanges)
  fig3 - human forearm vs horse foreleg: the same plan, different use
  fig4 - elephant heads: African globose vs Asiatic concave profile
  fig5 - the camel's pace: same-side limbs together, nodding neck
  fig6 - scale standard: human 6 ft vs Indian ~8.5 ft vs African 11 ft

Exit 0 and writes 6 valid PNGs next to this script. Deterministic.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"

# --- book numbers (inches / feet), asserted before drawing ---------------
GORILLA_HUMERUS = 17.5
HUMAN_HUMERUS = 12.0
GORILLA_FOREARM = 14.5   # ulna and radius
GORILLA_HAND = 10.25
GORILLA_FEMUR = 14.5
HUMAN_HAND_BONES = 27    # 8 carpals + 5 metacarpals + 14 phalanges
HORSE_CARPALS = 7
HUMAN_CARPALS = 8
HORSE_METACARPALS = 3
HUMAN_METACARPALS = 5
AFRICAN_HEIGHT_FT = 11.0
INDIAN_HEIGHT_FT = 8.5    # book range 7-10 ft, midpoint
HUMAN_HEIGHT_FT = 6.0
CAMEL_TEETH = 34
NECK_VERTEBRAE = 7

assert GORILLA_HUMERUS > HUMAN_HUMERUS
assert GORILLA_FOREARM > HUMAN_HUMERUS
assert HUMAN_HAND_BONES == 8 + 5 + 14
assert HORSE_CARPALS < HUMAN_CARPALS
assert HORSE_METACARPALS < HUMAN_METACARPALS
assert AFRICAN_HEIGHT_FT > INDIAN_HEIGHT_FT > HUMAN_HEIGHT_FT
assert CAMEL_TEETH == 2 + 12 + 2 + 6 + 2 + 10  # upper 16 + lower 18
assert NECK_VERTEBRAE == 7


def save(fig, name):
    fig.savefig(HERE + name, dpi=110)
    plt.close(fig)
    print(name, os.path.getsize(HERE + name), "bytes")


# --- fig1: gorilla vs human limb lengths ---------------------------------
fig, ax = plt.subplots(figsize=(7.2, 4.2))
labels = ["humerus\n(gorilla)", "forearm\n(gorilla)", "hand\n(gorilla)",
          "femur\n(gorilla)", "humerus\n(human)"]
vals = [GORILLA_HUMERUS, GORILLA_FOREARM, GORILLA_HAND,
        GORILLA_FEMUR, HUMAN_HUMERUS]
cols = ["#7a4a2b", "#7a4a2b", "#7a4a2b", "#7a4a2b", "#2b5d7a"]
bars = ax.bar(labels, vals, color=cols)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:g} in",
            ha="center", fontsize=10)
ax.set_ylim(0, 20)
ax.set_ylabel("inches")
ax.set_title("Gorilla limb lengths vs the human humerus (book measurements)")
save(fig, "hawkins-fig1-gorilla-lengths.png")

# --- fig2: the 27 bones of the human hand --------------------------------
fig, ax = plt.subplots(figsize=(6.4, 6.4))
ax.set_xlim(0, 10.5)
ax.set_ylim(0, 12)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Human hand: 8 carpals + 5 metacarpals + 14 phalanges = 27 bones")
# carpals: two rows of four (distinct short labels: trapezium=trapz, trapezoid=trapd)
carpal_names = ["scaphoid", "lunare", "cuneiform", "pisiform",
                "trapezium", "trapezoid", "os magnum", "unciform"]
carpal_labels = ["scaph", "lunar", "cunei", "pisif",
                 "trapz", "trapd", "magn", "uncif"]
for i, nm in enumerate(carpal_names):
    x = 2.2 + (i % 4) * 1.9
    y = 2.0 + (1.6 if i < 4 else 0.0)
    ax.add_patch(Circle((x, y), 0.72, fill=False, lw=1.6))
    ax.text(x, y, carpal_labels[i], ha="center", va="center", fontsize=7)
# metacarpals: five shafts, thumb set apart
for i in range(5):
    x = 2.2 + i * 1.9
    y0 = 3.9 if i else 4.4
    ax.add_patch(Rectangle((x - 0.28, y0), 0.56, 2.6, fill=False, lw=1.6))
# phalanges: 3-3-3-3-2 segments
for i, nseg in enumerate([2, 3, 3, 3, 3]):
    x = 2.2 + i * 1.9
    y = 6.5 if i else 7.0
    for s in range(nseg):
        ax.add_patch(Rectangle((x - 0.24, y), 0.48, 1.1, fill=False, lw=1.4))
        y += 1.25
ax.text(5, 11.4, "thumb = trapezium, index = trapezoid, middle = os magnum,",
        ha="center", fontsize=9)
ax.text(5, 10.9, "4th + 5th fingers = unciform", ha="center", fontsize=9)
save(fig, "hawkins-fig2-hand-27-bones.png")

# --- fig3: human forearm vs horse foreleg --------------------------------
fig, ax = plt.subplots(figsize=(7.6, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title("One plan, two uses: human forearm vs horse foreleg")
# human column
ax.text(2.5, 5.6, "MAN: radius + ulna distinct", ha="center", fontsize=10)
ax.add_patch(Rectangle((1.6, 3.2), 0.7, 1.8, fc="#2b5d7a", ec="k"))
ax.add_patch(Rectangle((2.7, 3.2), 0.7, 1.8, fc="#4a90b8", ec="k"))
ax.text(2.5, 2.9, "carpus: 8 bones", ha="center", fontsize=9)
for i in range(8):
    ax.add_patch(Circle((1.5 + (i % 4) * 0.65, 2.3 - (i // 4) * 0.55),
                        0.26, fill=False, lw=1.2))
ax.text(2.5, 1.4, "metacarpals: 5", ha="center", fontsize=9)
for i in range(5):
    ax.add_patch(Rectangle((1.3 + i * 0.48, 0.5), 0.32, 0.75, fill=False, lw=1.2))
# horse column
ax.text(7.5, 5.6, "HORSE: ulna fused to radius (wedge)", ha="center", fontsize=10)
ax.add_patch(Polygon([(6.9, 5.0), (8.1, 5.0), (7.7, 3.2), (7.3, 3.2)],
                     closed=True, fc="#7a4a2b", ec="k"))
ax.text(7.5, 2.9, "carpus: 7 bones (no trapezium)", ha="center", fontsize=9)
for i in range(7):
    ax.add_patch(Circle((6.6 + (i % 4) * 0.6, 2.3 - (i // 4) * 0.55),
                        0.26, fill=False, lw=1.2))
ax.text(7.5, 1.4, "metacarpals: 3 (cannon + 2 splints)", ha="center", fontsize=9)
ax.add_patch(Rectangle((7.25, 0.5), 0.5, 0.75, fill=False, lw=1.4))
ax.add_patch(Rectangle((6.85, 0.5), 0.22, 0.6, fill=False, lw=1.2))
ax.add_patch(Rectangle((7.93, 0.5), 0.22, 0.6, fill=False, lw=1.2))
ax.annotate("", xy=(4.6, 4.1), xytext=(5.4, 4.1),
            arrowprops=dict(arrowstyle="<->", lw=1.6))
ax.text(5.0, 4.4, "same\nbones", ha="center", fontsize=9)
save(fig, "hawkins-fig3-arm-vs-foreleg.png")

# --- fig4: elephant head profiles ----------------------------------------
x = np.linspace(0, 10, 200)
# African: globose dome, high and convex; Asiatic: concave forehead dip
african = 6.0 + 2.6 * np.sin(np.pi * x / 10.0) ** 0.8
asiatic = 6.0 + 2.6 * np.sin(np.pi * x / 10.0) ** 0.8 - 1.5 * np.exp(-((x - 3.0) ** 2) / 1.2)
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.plot(x, african, lw=2.4, label="African: globose head")
ax.plot(x, asiatic, lw=2.4, label="Asiatic: concave forehead")
ax.fill_between(x, 0, african, alpha=0.12)
ax.fill_between(x, 0, asiatic, alpha=0.12)
ax.set_ylim(0, 10)
ax.set_xlabel("head, from crown to trunk (schematic)")
ax.set_ylabel("height of profile")
ax.set_title("Elephant heads: African globose vs Asiatic concave")
ax.legend()
assert african.max() > asiatic.max()
save(fig, "hawkins-fig4-elephant-heads.png")

# --- fig5: the camel's pace ----------------------------------------------
fig, ax = plt.subplots(figsize=(7.6, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title("The camel paces: both limbs of one side together, then the other")
# body + two humps
ax.add_patch(Ellipse((5, 2.6), 6.4, 1.5, fc="#c9a06a", ec="k", lw=1.5))
ax.add_patch(Ellipse((3.8, 3.5), 1.3, 1.0, fc="#c9a06a", ec="k", lw=1.5))
ax.add_patch(Ellipse((6.2, 3.5), 1.3, 1.0, fc="#c9a06a", ec="k", lw=1.5))
ax.text(5, 4.35, "two humps: fat reserve, no link to the bones", ha="center", fontsize=8)
# neck + head
ax.plot([7.9, 9.0], [3.0, 4.3], color="#c9a06a", lw=7, solid_capstyle="round")
ax.add_patch(Circle((9.15, 4.35), 0.32, fc="#c9a06a", ec="k", lw=1.5))
# legs: right-side pair forward (solid), left-side pair back (dashed)
# labels use alternating alignment so neighbouring labels never touch
for x0, style, lab, ha in [(2.6, "-", "right fore", "right"), (3.6, "--", "left fore", "left"),
                       (6.4, "--", "left hind", "right"), (7.4, "-", "right hind", "left")]:
    ax.plot([x0, x0 + (0.5 if style == "-" else -0.4)], [2.0, 0.2],
            color="k", lw=3, linestyle=style)
    ax.text(x0, 0.05, lab, ha=ha, fontsize=8)
ax.text(5, 4.75, "step 1: right side together  |  step 2: left side together",
        ha="center", fontsize=9)
save(fig, "hawkins-fig5-camel-pace.png")

# --- fig6: scale standard --------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 4.4))
names = ["human\n(standard)", "Indian elephant\n(7-10 ft)", "African elephant\n(full grown)"]
heights = [HUMAN_HEIGHT_FT, INDIAN_HEIGHT_FT, AFRICAN_HEIGHT_FT]
cols = ["#2b5d7a", "#8a7a5a", "#5a4632"]
bars = ax.bar(names, heights, color=cols)
for b, v in zip(bars, heights):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.3, f"{v:g} ft",
            ha="center", fontsize=11)
ax.set_ylim(0, 13)
ax.set_ylabel("feet, measured at the shoulder")
ax.set_title("The human figure as the scale: man 6 ft, elephant up to 11 ft")
save(fig, "hawkins-fig6-scale-standard.png")

print("OK: 6 figures written, all book-number assertions passed")
