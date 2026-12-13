#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Thomson, A Handbook of Anatomy for Art Students (1915) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson thomson-handbook-anatomy-art-students.md):
  R1  erect posture is man's distinction; dignity comes from it
  R2  child passes three stages: all fours, assisted, erect alone
  R3  primary curves exist at birth; secondary curves come with walking
  R4  alternating curves keep the column vertical under gravity
  R5  lumbar curve appears when the child walks; the adult back flows
  R6  erector muscles hold the column upright; age weakens them
  R7  long bones are levers; lower-limb bones are stouter than upper
  R8  plate bones protect and give muscle attachment
  R9  chest-wall is a movable elastic cage: bellows action
  R10 movable joint: cartilage, capsule, ligaments, synovial fluid
  R11 limited joints: fibrous pads between vertebrae, small but summed
  R12 column of 34 segments: 24 movable, sacrum 5 fused, coccyx 4-5
  R13 vertebra = body + arch + canal + three rows of processes
  R14 curves are springs and shock absorbers with the disks
  R15 grooves beside the spines house the erector muscles
  R16 ribs: 7 true, 3 false joined, 2 floating; barrel-shaped thorax
  R17 sternum of three parts; sternal angle marks the joint
  R18 linea alba is the midline cord of fused aponeuroses
  R19 rectus abdominis is cut by tendinous intersections
  R20 external oblique fibres run obliquely from the lower ribs
  R21 clavicle is an S-curved spring rod; its curves mark labour
  R22 pit of the neck lies between the sternal ends of the clavicles
  R23 scapula is a triangle over ribs 2-7; its spine divides two fossae
  R24 trapezius is a tippet: lozenge of tendon at vertebra prominens
  R25 serratus magnus rotates the scapula when the arm rises
  R26 deltoid caps the shoulder; pectoralis major folds the armpit
  R27 armpit is a four-sided pyramid; posterior fold reaches lower
  R28 humerus: inner condyle more prominent than the outer
  R29 biceps is a supinator as well as a flexor
  R30 pronation/supination: radius crosses the ulna, 180 deg bent
  R31 straight arm adds shoulder rotation: 270 deg of hand turn
  R32 flexor mass is larger than the extensor mass; inner condyle wins
  R33 hand: 5 metacarpals, 14 phalanges; thumb free, fingers bound
  R34 knuckles: first row round, second and third rows flattened
  R35 pelvis is fixed to the trunk; shoulder girdle is free to move
  R36 acetabulum deep for support; glenoid shallow for freedom
  R37 femur oblique: knees touch, heads apart by pelvic width
  R38 hamstrings split at lower-middle third; knee locks in extension
  R39 ankle: inner malleolus high and broad, outer low and pointed
  R40 proportions: adult 7.5 heads, child at birth just over 4 heads

Run:  python3 thomson_handbook_anatomy_demo.py
Outputs (in this directory):
  thomson-fig1-spine-curves.png
  thomson-fig2-thorax-barrel.png
  thomson-fig3-shoulder-girdle.png
  thomson-fig4-pronation-supination.png
  thomson-fig5-hand-skeleton.png
  thomson-fig6-proportions.png
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)
    return path


def fig1_spine_curves():
    """R3-R5, R14: infant single curve vs adult alternating curves."""
    fig, ax = plt.subplots(figsize=(7, 5))
    y = np.linspace(0, 10, 200)
    infant = 0.6 * np.sin((y / 10.0) * np.pi * 0.5) + 0.15 * y * 0
    adult = (
        0.55 * np.sin((y / 10.0) * np.pi * 2.0 - 0.4)
        + 0.25 * np.sin((y / 10.0) * np.pi * 4.0)
    )
    ax.plot(infant + 1.0, y, color="#8a5a2b", lw=3, label="infant: one curve")
    ax.plot(adult + 4.0, y, color="#1f4e79", lw=3, label="adult: alternating curves")
    ax.axvline(4.0, color="#999999", lw=1, ls="--")
    ax.text(4.05, 9.6, "vertical line of gravity", fontsize=8, color="#555555")
    for label, yy in (("cervical fwd", 8.6), ("dorsal back", 6.4),
                      ("lumbar fwd", 3.6), ("sacral back", 1.2)):
        ax.text(5.6, yy, label, fontsize=8, color="#1f4e79")
    ax.set_title("Spine curves: infant vs adult (R3-R5, R14)")
    ax.set_xlabel("forward / backward")
    ax.set_ylabel("height along column")
    ax.set_xlim(0, 7.5)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_aspect("equal")
    return save(fig, "thomson-fig1-spine-curves.png")


def fig2_thorax_barrel():
    """R9, R16-R17: barrel-shaped thorax, 12 rib pairs, sternum."""
    fig, ax = plt.subplots(figsize=(6, 6))
    y = np.linspace(0, 10, 100)
    half_w = 1.1 + 1.5 * np.sin((y / 10.0) * np.pi) ** 0.8
    ax.plot(half_w, y, color="#7a3b2e", lw=2)
    ax.plot(-half_w, y, color="#7a3b2e", lw=2)
    for i, yy in enumerate(np.linspace(1.2, 9.2, 12)):
        w = 1.1 + 1.5 * np.sin((yy / 10.0) * np.pi) ** 0.8
        kind = "true" if i < 7 else ("false" if i < 10 else "floating")
        ax.plot([-w, w], [yy, yy], color="#2e5d7a", lw=1.6)
        if i in (0, 6, 9, 11):
            ax.text(w + 0.25, yy, f"rib {i+1} ({kind})", fontsize=7,
                    va="center", color="#2e5d7a")
    ax.plot([0, 0], [0.4, 9.8], color="#333333", lw=4)
    ax.text(0.25, 9.6, "sternum (3 parts)", fontsize=8)
    ax.text(0.25, 7.9, "sternal angle", fontsize=8)
    ax.annotate("", xy=(0.35, 8.1), xytext=(0.05, 8.1),
                arrowprops=dict(arrowstyle="->", color="#333333"))
    ax.set_title("Thorax: barrel cage, 7 true / 3 false / 2 floating ribs")
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(0, 10.4)
    ax.set_aspect("equal")
    ax.axis("off")
    return save(fig, "thomson-fig2-thorax-barrel.png")


def fig3_shoulder_girdle():
    """R21-R23: clavicle S-curve, scapula triangle, pit of the neck."""
    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.linspace(-3, 3, 200)
    clav = 0.35 * np.sin(x * 1.4)
    ax.plot(x, clav + 2.2, color="#8a5a2b", lw=4, label="clavicle: S-curved rod")
    ax.plot([-0.35, 0.35], [2.2, 2.2], color="#333333", lw=3)
    ax.text(0, 2.55, "pit of the neck", ha="center", fontsize=8)
    # scapula triangles, left and right
    for sgn in (-1, 1):
        tri_x = sgn * np.array([1.1, 3.4, 3.0, 1.1])
        tri_y = np.array([1.9, 1.9, -1.2, 1.9])
        ax.plot(tri_x, tri_y, color="#1f4e79", lw=2)
        ax.fill(tri_x, tri_y, color="#1f4e79", alpha=0.12)
        ax.plot(sgn * np.array([1.3, 3.3]), [0.6, 0.6], color="#1f4e79", lw=2.5)
        ax.text(sgn * 2.2, 0.85, "spine of scapula", ha="center", fontsize=7,
                color="#1f4e79")
        ax.text(sgn * 2.2, -1.55, "inferior angle", ha="center", fontsize=7,
                color="#1f4e79")
    ax.text(-2.2, 2.55, "sternal end", ha="center", fontsize=7)
    ax.text(2.9, 2.55, "acromial end", ha="center", fontsize=7)
    ax.set_title("Shoulder girdle: clavicle prop + scapula triangle (R21-R23)")
    ax.set_xlim(-4, 4)
    ax.set_ylim(-2, 3.2)
    ax.set_aspect("equal")
    ax.legend(fontsize=8, loc="lower center")
    ax.axis("off")
    return save(fig, "thomson-fig3-shoulder-girdle.png")


def fig4_pronation_supination():
    """R30-R31: radius parallel (supine) vs crossing ulna (prone)."""
    fig, axes = plt.subplots(1, 2, figsize=(8, 5))
    for ax, title, cross in (
        (axes[0], "Supine: palm up\nradius beside ulna", False),
        (axes[1], "Prone: palm down\nradius crosses ulna", True),
    ):
        ax.plot([0, 0], [0, 8], color="#555555", lw=6, label="ulna (fixed)")
        if cross:
            ax.plot([1.2, -0.4], [8, 0], color="#b3541e", lw=6,
                    label="radius (crosses)")
        else:
            ax.plot([1.2, 1.2], [0, 8], color="#b3541e", lw=6,
                    label="radius (parallel)")
        ax.plot([-0.6, 1.8], [8.4, 8.4], color="#333333", lw=3)
        ax.text(0.6, 8.9, "elbow", ha="center", fontsize=8)
        ax.plot([-0.9, 2.1], [-0.6, -0.6], color="#333333", lw=3)
        ax.text(0.6, -1.4, "wrist + hand", ha="center", fontsize=8)
        ax.set_title(title, fontsize=10)
        ax.set_xlim(-2, 3)
        ax.set_ylim(-2, 9.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.legend(fontsize=7, loc="lower center")
    fig.suptitle("Pronation / supination: 180 deg bent elbow, 270 deg straight (R30-R31)")
    return save(fig, "thomson-fig4-pronation-supination.png")


def fig5_hand_skeleton():
    """R33-R34: 5 metacarpals, 14 phalanges, transverse arch, knuckle rows."""
    fig, ax = plt.subplots(figsize=(6, 6))
    # carpus
    for i in range(8):
        cx = -1.6 + (i % 4) * 1.05
        cy = 8.6 - (i // 4) * 0.9
        ax.add_patch(plt.Circle((cx, cy), 0.38, fill=False, color="#555555", lw=1.5))
    ax.text(0, 9.9, "carpus: 8 bones", ha="center", fontsize=8)
    # metacarpals with transverse arch (middle higher)
    arch = [0.0, 0.5, 0.7, 0.5, 0.0]
    for i in range(5):
        x = -1.7 + i * 0.85
        ax.plot([x, x + arch[i] * 0.1], [7.6, 4.6], color="#1f4e79", lw=4)
        ax.plot([x + arch[i] * 0.1], [4.6], marker="o", color="#1f4e79", ms=9)
    ax.text(0.6, 4.0, "1st knuckle row: round heads", fontsize=8, color="#1f4e79")
    # phalanges: 3 per finger, 2 for thumb (leftmost, angled out)
    for i in range(4):
        x = -0.85 + i * 0.85
        y0 = 4.6
        for j, ln in enumerate((1.1, 0.85, 0.6)):
            ax.plot([x, x], [y0, y0 - ln], color="#7a3b2e", lw=3)
            y0 -= ln
            ax.plot([x], [y0], marker="o", color="#7a3b2e", ms=5)
    # thumb: 2 phalanges, angled away
    tx, ty = -1.7, 5.6
    ax.plot([tx, tx - 0.9], [ty, ty - 0.9], color="#7a3b2e", lw=3)
    ax.plot([tx - 0.9, tx - 1.5], [ty - 0.9, ty - 1.7], color="#7a3b2e", lw=3)
    ax.text(-2.9, 3.2, "thumb: 2 phalanges,\nfree metacarpal", fontsize=8,
            color="#7a3b2e")
    ax.text(0.6, 0.6, "2nd + 3rd knuckle rows: flattened", fontsize=8,
            color="#7a3b2e")
    ax.set_title("Hand skeleton: 5 metacarpals, 14 phalanges (R33-R34)")
    ax.set_xlim(-3.6, 3.6)
    ax.set_ylim(-0.2, 10.4)
    ax.set_aspect("equal")
    ax.axis("off")
    return save(fig, "thomson-fig5-hand-skeleton.png")


def fig6_proportions():
    """R40: adult 7.5 heads, child at birth just over 4 heads."""
    fig, ax = plt.subplots(figsize=(7, 6))
    for x0, heads, label, color in (
        (0.0, 7.5, "adult: 7.5 heads", "#1f4e79"),
        (3.0, 4.2, "newborn: just over 4 heads", "#b3541e"),
    ):
        total = heads
        ax.plot([x0, x0], [0, total], color=color, lw=3)
        for i in range(int(heads) + 1):
            ax.plot([x0 - 0.25, x0 + 0.25], [i, i], color=color, lw=1.5)
        ax.add_patch(plt.Circle((x0, total - 0.5), 0.5, fill=False,
                                color=color, lw=2))
        ax.text(x0, total + 0.35, label, ha="center", fontsize=9, color=color)
        ax.text(x0 + 0.55, total - 0.5, "head", fontsize=8, color=color)
        ax.text(x0 + 0.55, total / 2.0, f"{heads} heads tall", fontsize=8,
                color=color)
    ax.text(1.5, 0.4, "centre of figure falls\nfrom navel to pubis as legs grow",
            ha="center", fontsize=8, color="#555555")
    ax.set_title("Proportion by head units: birth to adult (R40)")
    ax.set_xlim(-1.2, 5.2)
    ax.set_ylim(-0.4, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return save(fig, "thomson-fig6-proportions.png")


def main():
    paths = [
        fig1_spine_curves(),
        fig2_thorax_barrel(),
        fig3_shoulder_girdle(),
        fig4_pronation_supination(),
        fig5_hand_skeleton(),
        fig6_proportions(),
    ]
    for p in paths:
        assert os.path.getsize(p) > 0, p
    print("OK: 6 figures, demo exit 0")


if __name__ == "__main__":
    main()
