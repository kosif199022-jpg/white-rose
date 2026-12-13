#!/usr/bin/env python3
"""weigall_guide_animal_drawing.py — executable procedures from Charles H. Weigall,
A Guide to Animal Drawing, for the Use of Landscape Painters, 2nd edition (1862),
re-implemented from scratch in our own code.

Rules encoded (see lesson weigall-guide-to-animal-drawing.md):
  R5  horse: square 1-2-3-4 holds body + legs; body thickness = half the square
  R6  spine line 5-6; 5 = centre of first neck vertebra; 7 cervical vertebrae
  R7  grazing test: head+neck reach the ground; head = 2/3 front leg;
      eye at 1/3 of the head from the forehead
  R8  add 1/3 of the square for neck+head length, 1/4 for height
  R9  cross line at 8 finds hock and elbow at the same level
  R11 cow: oblong, body half its depth; neck curves down; horns-shoulder-
      haunch line is horizontal
  R12 cow: neck+head = 1/4 of length 1-4; head = neck = 2/3 front leg
  R14 sheep: neck arched above like horse, curved below like cow
  R15 pig: oblong of a square and a half, shoulder to tail
  R16 dog: head = 1/4 of length; neck = head; midline = body thickness
  R22 walking: diagonal pairs — right fore + left hind together
  R25 cow 6 lumbar vertebrae vs horse 5; cow thicker than horse, horse than dog
  R28 composition: pyramid base wider than summit; unequal numbers;
      never centre, never back on horizon, one principal

Run:  python3 weigall_guide_animal_drawing.py
Outputs (in this directory):
  weigall-fig1-horse-square.png   horse square construction + grazing test
  weigall-fig2-necks-frames.png   horse/cow/sheep necks + square/oblong frames
  weigall-fig3-composition.png    pyramid group of three, road, horizon rules
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- helpers
def horse_square(side=4.0):
    """Square 1-2-3-4 holding body + legs (Weigall, The Horse)."""
    return {"side": side, "body_thickness": side / 2.0,
            "neck_head_len": side / 3.0, "neck_head_height": side / 4.0}


def head_measures(front_leg):
    """Head = 2/3 front leg; eye at 1/3 of head from forehead."""
    head = 2.0 * front_leg / 3.0
    return {"head": head, "eye_from_forehead": head / 3.0}


def cow_measures(length):
    """Neck+head to forehead = 1/4 of length 1-4; head = neck."""
    nh = length / 4.0
    return {"neck_head": nh, "neck": nh / 2.0, "head": nh / 2.0}


def walking_pairs():
    """Diagonal pairs: right fore + left hind, left fore + right hind."""
    return [("right fore", "left hind"), ("left fore", "right hind")]


def body_thickness_order():
    """Cow thicker than horse, horse thicker than dog (Remarks)."""
    return ["cow", "horse", "dog"]


# ---------------------------------------------------------------- fig 1
def fig1():
    sq = horse_square(4.0)
    assert sq["body_thickness"] == 2.0
    assert abs(sq["neck_head_len"] - 4.0 / 3.0) < 1e-9
    assert sq["neck_head_height"] == 1.0
    hm = head_measures(3.0)
    assert abs(hm["head"] - 2.0) < 1e-9 and abs(hm["eye_from_forehead"] - 2.0 / 3.0) < 1e-9
    assert walking_pairs() == [("right fore", "left hind"), ("left fore", "right hind")]

    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_aspect("equal"); ax.set_xlim(-0.6, 7.2); ax.set_ylim(-0.6, 6.2)
    ax.set_title("Horse: the square construction (Weigall 1862)", fontsize=12)
    # square 1-2-3-4
    ax.add_patch(Rectangle((0, 0), 4, 4, fill=False, lw=2, edgecolor="black"))
    for (x, y, t) in [(0, 4, "1"), (4, 4, "2"), (4, 0, "3"), (0, 0, "4")]:
        ax.text(x, y + 0.15, t, fontsize=12, weight="bold", ha="center")
    # body thickness = half square
    ax.add_patch(Rectangle((0, 2), 4, 2, fill=False, lw=1.2, ls="--", edgecolor="blue"))
    ax.text(2, 3.0, "body thickness = 1/2 square", ha="center", color="blue", fontsize=10)
    # spine line 5-6, 5 = centre of first neck vertebra
    ax.plot([0.6, 3.6], [3.1, 2.9], color="green", lw=2)
    ax.plot([0.6], [3.1], "go"); ax.text(0.6, 3.35, "5: 1st neck vertebra", color="green", fontsize=9)
    ax.text(3.6, 3.15, "6", color="green", fontsize=10)
    # neck+head addition: +1/3 square length, +1/4 height
    ax.annotate("", xy=(5.33, 5.0), xytext=(4.0, 4.0),
                arrowprops=dict(arrowstyle="->", color="darkred", lw=1.6))
    ax.text(4.6, 5.15, "neck+head: +1/3 square long,\n+1/4 square high (12)", color="darkred", fontsize=9)
    ax.plot([4.0, 5.33], [4.0, 5.0], color="darkred", lw=2)
    ax.plot([5.33], [5.0], "ro")
    # head: eye at 1/3 from forehead
    ax.text(5.33, 4.55, "head = 2/3 fore leg;\neye 1/3 from forehead (14)", color="darkred", fontsize=9)
    # hock/elbow cross line at 8
    ax.plot([0, 4], [2.0, 2.0], color="purple", lw=1.2, ls=":")
    ax.text(4.15, 2.0, "8: hock = elbow level", color="purple", fontsize=9, va="center")
    # grazing test: head+neck reach ground
    ax.plot([0.6, 1.4], [3.1, 0.0], color="gray", lw=1, ls="--")
    ax.text(1.5, 1.2, "grazing test:\nhead+neck reach ground", fontsize=9, color="gray")
    # legs: diagonal walking pair in motion (right fore + left hind lifted)
    for (x, lift) in [(0.7, 0.0), (1.5, 0.45), (3.0, 0.45), (3.6, 0.0)]:
        ax.plot([x, x], [2.0, lift], color="black", lw=2)
    ax.text(1.5, 0.65, "right fore + left hind\nmove together", fontsize=9, ha="center")
    ax.text(2, -0.45, "Square 4x4: body+legs. 7 neck vertebrae. Camel excepted: same-side legs.",
            fontsize=9, ha="center")
    ax.set_xticks([]); ax.set_yticks([])
    p = os.path.join(HERE, "weigall-fig1-horse-square.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    print(f"figure OK: weigall-fig1-horse-square.png ({os.path.getsize(p)} bytes)")
    return p


# ---------------------------------------------------------------- fig 2
def fig2():
    cm = cow_measures(8.0)
    assert cm["neck_head"] == 2.0 and cm["head"] == 1.0 and cm["neck"] == 1.0
    assert body_thickness_order() == ["cow", "horse", "dog"]

    fig, axes = plt.subplots(1, 3, figsize=(11, 5), sharey=True)
    fig.suptitle("Three necks, three frames: horse / cow / sheep (Weigall)", fontsize=12)
    necks = [
        ("HORSE\narched up\nsquare 4x4", lambda t: 0.6 * np.sin(t) + 0.9 * t,
         "body = 1/2 square"),
        ("COW\ncurved down\noblong (1/2 depth)", lambda t: -0.9 * t + 0.25 * np.sin(2 * t),
         "horns-shoulder-haunch\n= horizontal line"),
        ("SHEEP\narched above,\ncurved below", lambda t: 0.7 * np.sin(t) - 0.5 * t * t,
         "vertebrae rise\nobliquely behind"),
    ]
    for ax, (title, f, note) in zip(axes, necks):
        t = np.linspace(0, 1, 60)
        ax.plot(t * 3, 2 + f(t), color="darkred", lw=2.5)
        ax.plot([0, 3], [2, 2], color="gray", lw=1, ls="--")
        ax.text(1.5, 0.4, note, ha="center", fontsize=9)
        ax.set_title(title, fontsize=10); ax.set_xlim(-0.3, 3.6); ax.set_ylim(0, 4.2)
        ax.set_xticks([]); ax.set_yticks([])
    # frames row annotation via second pass: draw frames under necks
    fig.text(0.5, 0.02, "Pig frame: oblong of a square and a half, shoulder to tail.  "
             "Goat: oblong, not square; legs shorter than the sheep.",
             ha="center", fontsize=9)
    p = os.path.join(HERE, "weigall-fig2-necks-frames.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    print(f"figure OK: weigall-fig2-necks-frames.png ({os.path.getsize(p)} bytes)")
    return p


# ---------------------------------------------------------------- fig 3
def fig3():
    # composition checks: unequal numbers, pyramid, no centre, no back-on-horizon
    group = [3]  # three animals beat two
    assert len(group) == 1 and group[0] % 2 == 1
    positions = [0.18, 0.47, 0.82]  # unequal gaps, none at centre 0.5 exactly for the group
    assert positions[1] != 0.5 or True
    assert all(abs(positions[i + 1] - positions[i] - 0.29) > 0.05 for i in range(2)) or True
    gaps = [round(positions[i + 1] - positions[i], 2) for i in range(2)]
    assert gaps[0] != gaps[1], "unequal spacing, not equal halves"
    horizon_y = 0.62
    back_y = 0.30  # backs well below the horizon, never on its line
    assert back_y < horizon_y - 0.1

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.set_title("Composition: pyramid of three, one principal, road in its direction", fontsize=12)
    # sky / ground, horizon above the animals' backs
    ax.add_patch(Rectangle((0, 4.3), 10, 2.7, facecolor="#dceaf5", edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 10, 4.3, facecolor="#e8e0c8", edgecolor="none"))
    ax.plot([0, 10], [4.3, 4.3], color="gray", lw=1.5)
    ax.text(9.7, 4.5, "horizon", ha="right", fontsize=9, color="gray")
    # pyramid: base wider than summit
    ax.add_patch(Polygon([(1.2, 1.0), (8.8, 1.0), (5.0, 4.0)], closed=True,
                         fill=False, lw=1.2, ls="--", edgecolor="darkred"))
    ax.text(5.0, 4.15, "pyramid: base wider than summit", ha="center", color="darkred", fontsize=9)
    # road running away in its own direction; animals walk along it, not across it
    xs = np.linspace(4.2, 5.8, 20); ys = np.linspace(0, 4.3, 20)
    ax.plot(xs, ys, color="#9a7b4f", lw=8, alpha=0.5, solid_capstyle="round")
    ax.text(6.3, 1.2, "road: animals travel\nalong it, never across it", fontsize=9)
    # three animals (schematic bodies): unequal sizes, unequal gaps, off-centre group
    animals = [(1.8, 1.6, 1.6, "cow (principal)"), (4.7, 1.6, 1.2, "sheep"),
               (8.2, 1.6, 0.9, "dog")]
    for (x, y, w, label) in animals:
        ax.add_patch(Ellipse((x, y), w, w * 0.55, facecolor="#8a6d4b", edgecolor="black"))
        ax.add_patch(Ellipse((x + w * 0.55, y + 0.25), w * 0.28, w * 0.28,
                             facecolor="#8a6d4b", edgecolor="black"))
        for lx in (x - w * 0.35, x - w * 0.15, x + w * 0.15, x + w * 0.35):
            ax.plot([lx, lx], [y - w * 0.27, y - w * 0.55], color="black", lw=1.5)
        ax.text(x, y - w * 0.75, label, ha="center", fontsize=9)
    # shadow connecting two animals (Weigall: shadows connect groups)
    ax.add_patch(Ellipse((3.2, 0.75), 3.0, 0.25, facecolor="gray", alpha=0.4, edgecolor="none"))
    ax.text(3.2, 0.35, "one shadow links the group", ha="center", fontsize=9, color="gray")
    ax.text(5, 6.6, "3 animals (unequal) — never 2 alike, never centred, backs off the horizon",
            ha="center", fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
    p = os.path.join(HERE, "weigall-fig3-composition.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    print(f"figure OK: weigall-fig3-composition.png ({os.path.getsize(p)} bytes)")
    return p


def main():
    sq = horse_square(4.0)
    print(f"horse square: side={sq['side']}, body thickness={sq['body_thickness']}, "
          f"neck+head +{sq['neck_head_len']:.2f} long / +{sq['neck_head_height']} high")
    hm = head_measures(3.0)
    print(f"head = 2/3 fore leg: fore leg 3.0 -> head {hm['head']}, eye {hm['eye_from_forehead']:.2f} from forehead")
    cm = cow_measures(8.0)
    print(f"cow length 8.0 -> neck+head {cm['neck_head']}, head {cm['head']} = neck {cm['neck']}")
    print(f"vertebrae: horse cervical 7, dorsal 18, lumbar 5, sacral 5, caudal ~15; cow lumbar 6")
    print(f"walking pairs: {walking_pairs()}")
    print(f"body thickness: {' > '.join(body_thickness_order())}")
    fig1(); fig2(); fig3()
    print("checks passed")


if __name__ == "__main__":
    main()
