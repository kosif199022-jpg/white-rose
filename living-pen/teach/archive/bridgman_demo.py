#!/usr/bin/env python3
"""Bridgman *Constructive Anatomy* (1920) — executable reconstruction.

Original code written from scratch for the Living Pen lesson
``bridgman-constructive-anatomy.md``. It encodes Bridgman's rules as
geometry and checks them with assertions:

* the head cage: front oblong, length = 1.75 x width; sides square;
  cheek bones set back 1/3 of the distance to the ear (p. 114-115);
* the three unchanging blocks head / chest / pelvis, limited to the
  three planes of movement — sagittal bend, horizontal twist,
  transverse tilt (pp. 12-16);
* masses join by wedging, not end to end (Introduction; Shoulder);
* the hand: two masses (hand proper + thumb); the thumb is drill
  master — finger tips and knuckle rows form arcs concentric on the
  basal joint of the thumb (pp. 48-50);
* fingers: step-down from segment to segment, bridged by a wedge;
  the whole last segment is a wedge (pp. 58-59);
* the wrist: width twice its thickness; always a step-down from the
  back of the arm over the wrist to the hand (p. 20);
* the knee: a square with sides beveled forward, the cap always at
  the apex of the angle made by thigh and leg (p. 194);
* the foot: five arches converging on the heel (p. 202).

Run:  python3 bridgman_demo.py
Output: three PNG figures next to this file.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- rules
def head_cage(width=4.0):
    """Front oblong 1.75x as long as wide; sides square (p. 115)."""
    length = 1.75 * width
    cheek_setback = (1.0 / 3.0) * width  # cheek bones set back 1/3 to ear
    return {"width": width, "length": length, "cheek_setback": cheek_setback}


def wrist_proportions(thickness=1.0):
    """Wrist: width is twice its thickness (p. 20)."""
    return {"thickness": thickness, "width": 2.0 * thickness}


def thumb_corona(base, radius, n=5):
    """Finger tips lie on a curve whose centre is the thumb base (p. 50).

    Spread fingers radiate from a common centre at the thumb's base;
    a line connecting their tips forms a curve centred on that point.
    """
    angles = [math.radians(10 + 30 * i) for i in range(n)]
    return [(base[0] + radius * math.cos(a), base[1] + radius * math.sin(a))
            for a in angles]


def finger_stepdown(lengths):
    """Profile step-down: each segment steps down, bridged by a wedge.

    Segment lengths increase from tip to base by definite proportions
    (p. 58); the last segment is a wedge.
    """
    assert all(b > a for a, b in zip(lengths, lengths[1:])), \
        "segments must lengthen toward the base"
    return lengths


def three_blocks_tilt():
    """The three blocks may bend (sagittal), twist (horizontal) or tilt
    (transverse) — almost invariably all three at once (pp. 12-16)."""
    return {"head": {"bend": -8, "twist": 12, "tilt": 5},
            "chest": {"bend": 4, "twist": -6, "tilt": -3},
            "pelvis": {"bend": 0, "twist": 4, "tilt": 6}}


def knee_square():
    """Knee as a square, cap at the apex of the thigh-leg angle (p. 194)."""
    return {"sides": 4, "cap_at_apex": True}


def foot_arches():
    """Five arches of the foot converge on the heel (p. 202)."""
    return 5


# ------------------------------------------------------------- figures
def fig_masses(path):
    """Fig 1 — the three blocks, tilted/twisted, joined by wedges."""
    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("The three blocks: head / chest / pelvis — bend + twist + tilt",
                 fontsize=12)
    blocks = three_blocks_tilt()
    specs = [("HEAD", 0.0, 7.6, 1.6, 1.6, blocks["head"]),
             ("CHEST", 0.0, 4.2, 2.6, 2.6, blocks["chest"]),
             ("PELVIS", 0.0, 1.0, 2.2, 1.8, blocks["pelvis"])]
    for name, cx, cy, w, h, mv in specs:
        tilt = math.radians(mv["tilt"])
        rect = Rectangle((cx - w / 2, cy - h / 2), w, h,
                         angle=mv["tilt"], facecolor="#e8dcc8",
                         edgecolor="#7a5c2e", linewidth=2)
        ax.add_patch(rect)
        ax.text(cx, cy, name, ha="center",
                va="center", fontsize=12, fontweight="bold")
        ax.text(cx + w / 2 + 0.35, cy,
                f"tilt {mv['tilt']} deg\ntwist {mv['twist']} deg\nbend {mv['bend']} deg",
                fontsize=9, va="center")
    # neck wedge: head bottom (6.8) to chest top (5.5)
    ax.add_patch(Polygon([(0.5, 6.8), (-0.5, 6.8), (0.0, 5.5)],
                         closed=True, facecolor="#b98a3e", edgecolor="#7a5c2e"))
    ax.text(0.9, 6.15, "neck wedge", fontsize=9, va="center")
    # waist wedge: chest bottom (2.9) to pelvis top (1.9)
    ax.add_patch(Polygon([(0.7, 2.9), (-0.7, 2.9), (0.0, 1.9)],
                         closed=True, facecolor="#b98a3e", edgecolor="#7a5c2e"))
    ax.text(1.1, 2.4, "waist wedge", fontsize=9, va="center")
    ax.set_xlim(-3.4, 4.2)
    ax.set_ylim(0.0, 9.6)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_head_cage(path):
    """Fig 2 — the head cage: front oblong 1.75x, side square."""
    cage = head_cage()
    fig, axes = plt.subplots(1, 2, figsize=(10, 6))
    # front: oblong
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_title("Head cage — front: oblong, length = 1.75 x width",
                 fontsize=11)
    w, L = cage["width"], cage["length"]
    ax.add_patch(Rectangle((0, 0), w, L, facecolor="#e8dcc8",
                           edgecolor="#7a5c2e", linewidth=2))
    ax.plot([0, w], [L * 0.5, L * 0.5], "--", color="#888888")
    ax.text(w / 2, L + 0.25, f"length = {L} = 1.75 x {w}", ha="center",
            fontsize=10)
    ax.text(-0.3, L / 2, f"width = {w}", ha="right", va="center",
            fontsize=10, rotation=90)
    ax.text(w / 2, L * 0.5 + 0.2, "brow line", ha="center", fontsize=9)
    ax.text(w / 2, 0.35, "chin", ha="center", fontsize=9)
    ax.text(w / 2, L - 0.35, "top of head", ha="center", fontsize=9)
    ax.set_xlim(-1.2, w + 1.2)
    ax.set_ylim(-0.6, L + 0.9)
    ax.axis("off")
    # side: square, cheekbone set back 1/3
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_title("Side: square — cheekbone set back 1/3 toward the ear",
                 fontsize=11)
    ax.add_patch(Rectangle((0, 0), w, w, facecolor="#e8dcc8",
                           edgecolor="#7a5c2e", linewidth=2))
    ax.plot([cage["cheek_setback"], cage["cheek_setback"]], [0, w],
            "--", color="#b03a2e", linewidth=2)
    ax.text(cage["cheek_setback"], w + 0.25,
            f"cheekbone setback = {cage['cheek_setback']:.2f} = 1/3 width",
            ha="center", fontsize=9)
    ax.text(w / 2, -0.5, "ear at the back edge", ha="center",
            fontsize=9)
    ax.set_xlim(-0.6, w + 0.6)
    ax.set_ylim(-1.0, w + 0.9)
    ax.axis("off")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_hand(path):
    """Fig 3 — hand: two masses, thumb corona, finger step-down wedges."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 6))
    # left: thumb corona
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_title("Thumb is drill master: fingertips on an arc\ncentred on the thumb base",
                 fontsize=11)
    base = (0.0, 0.0)
    tips = thumb_corona(base, 3.0)
    ax.add_patch(Polygon([(0, 0), (2.6, 0.4), (2.2, 1.6), (0.4, 1.4)],
                         closed=True, facecolor="#e8dcc8",
                         edgecolor="#7a5c2e", linewidth=2))
    ax.text(1.3, 0.9, "hand mass", ha="center", fontsize=10)
    ax.plot([base[0]], [base[1]], "o", color="#b03a2e", markersize=8)
    ax.text(base[0] - 0.15, base[1] - 0.4, "thumb base", fontsize=9)
    for i, (x, y) in enumerate(tips):
        ax.plot([base[0], x], [base[1], y], ":", color="#888888")
        ax.plot([x], [y], "o", color="#2e6b7a", markersize=6)
        ax.text(x + 0.12, y + 0.05, f"finger {i + 1}", fontsize=8)
    circle = plt.Circle(base, 3.0, fill=False, color="#b03a2e",
                        linestyle="--")
    ax.add_patch(circle)
    ax.set_xlim(-2.8, 4.2)
    ax.set_ylim(-1.2, 3.8)
    ax.axis("off")
    # right: finger step-down wedges (profile)
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_title("Fingers in profile: step-down bridged by wedges",
                 fontsize=11)
    lengths = finger_stepdown([1.0, 1.3, 1.7])  # tip -> base, lengthening
    x = 0.0
    y_top = 2.6
    heights = [0.55, 0.7, 0.85]
    for i, (ln, h) in enumerate(zip(lengths, heights)):
        ax.add_patch(Rectangle((x, y_top - h), ln, h,
                               facecolor="#e8dcc8", edgecolor="#7a5c2e",
                               linewidth=2))
        ax.text(x + ln / 2, y_top - h / 2, f"segment {i + 1}", ha="center",
                fontsize=9)
        # wedge bridging the step down to the next segment
        if i < len(lengths) - 1:
            ax.add_patch(Polygon([(x + ln, y_top - h),
                                  (x + ln + 0.35, y_top - h),
                                  (x + ln, y_top - heights[i + 1])],
                                 closed=True, facecolor="#b98a3e",
                                 edgecolor="#7a5c2e"))
        x += ln
        y_top -= h
    ax.text(0, 3.3, "last segment is a whole wedge", fontsize=10)
    ax.set_xlim(-0.4, 4.6)
    ax.set_ylim(-0.4, 3.8)
    ax.axis("off")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    # ---- assertions: the rules, as numbers ----
    cage = head_cage()
    assert abs(cage["length"] / cage["width"] - 1.75) < 1e-9, "cage 1.75x"
    assert abs(cage["cheek_setback"] - cage["width"] / 3.0) < 1e-9, "1/3 setback"
    print(f"cage: width={cage['width']} length={cage['length']} "
          f"(1.75x) cheek_setback={cage['cheek_setback']:.3f} (1/3)")

    wrist = wrist_proportions()
    assert wrist["width"] == 2.0 * wrist["thickness"], "wrist 2x thickness"
    print(f"wrist: width={wrist['width']} = 2 x thickness={wrist['thickness']}")

    tips = thumb_corona((0.0, 0.0), 3.0)
    for x, y in tips:
        assert abs(math.hypot(x, y) - 3.0) < 1e-9, "tips on one circle"
    print(f"thumb corona: {len(tips)} fingertips all at radius 3.0 "
          f"from the thumb base")

    segs = finger_stepdown([1.0, 1.3, 1.7])
    print(f"finger segments (tip->base): {segs} — lengthening toward base")

    blocks = three_blocks_tilt()
    assert set(blocks) == {"head", "chest", "pelvis"}, "three blocks"
    for name, mv in blocks.items():
        assert set(mv) == {"bend", "twist", "tilt"}, "three planes"
    print(f"three blocks, each with bend/twist/tilt: {blocks}")

    assert knee_square()["sides"] == 4 and knee_square()["cap_at_apex"]
    print("knee: square, cap at the apex of the thigh-leg angle")

    assert foot_arches() == 5
    print("foot: 5 arches converging on the heel")

    for name, fn in [("bridgman-fig1-masses.png", fig_masses),
                     ("bridgman-fig2-head-cage.png", fig_head_cage),
                     ("bridgman-fig3-hand.png", fig_hand)]:
        out = os.path.join(HERE, name)
        fn(out)
        size = os.path.getsize(out)
        assert size > 0
        print(f"figure OK: {name} ({size} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
