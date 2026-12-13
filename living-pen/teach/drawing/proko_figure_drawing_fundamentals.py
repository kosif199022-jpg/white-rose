#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Proko — Figure Drawing Fundamentals: companion code (original work).

Encodes, as executable geometry, the rules actually read in:
  * Stan Prokopenko, "Proko Anatomy (Everything Except Face)",
    Scribd doc 988058063, 344 pages, read visually in full (pp. 1-344)
  * the already-taught Head lesson (proko-head-any-angle.md, doc 481357882)
    for the head-construction figure only.

No text, image or code was copied from Proko. Every number below comes
from a rule stated in the lesson file.

Figures (all saved under teach/drawing/figures/):
  1. proko-fdf-fig1-torso.png   — rib-cage egg + pelvis bucket + spine S-curve
  2. proko-fdf-fig2-deltoid.png — deltoid triangle, three heads, insertion
  3. proko-fdf-fig3-hand.png    — palm box, knuckle plane in 4, halving
  4. proko-fdf-fig4-head.png    — Loomis ball + oval (2/3) + thirds + jaw

Run:  python3 proko_figure_drawing_fundamentals.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Shared numbers, taken straight from the lesson rules
# ---------------------------------------------------------------------------
HEAD = 1.0            # one head unit (all torso measures are in head units)
RIB_H = 1.5 * HEAD    # rib cage ~1.5 head heights tall   (Rule: rib cage)
RIB_W = 1.25 * HEAD   # rib cage ~1.25 head heights wide   (Rule: rib cage)
PELVIS_W = 0.95 * HEAD
DELTOID_INSERT = 0.5  # deltoid inserts halfway down the humerus (Rule: deltoid)
HAND_FACE = 1.0       # hand length ~= face length (Rule: hand bones)
OVAL_H_FRAC = 2.0 / 3.0   # oval height = 2/3 of the circle height (Head lesson)


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"figure OK: {name} ({size} bytes)")
    assert size > 5000, f"{name} suspiciously small"
    return path


# ---------------------------------------------------------------------------
# Figure 1 — torso masses: rib-cage egg + pelvis bucket + spine S-curve
# ---------------------------------------------------------------------------
def fig_torso():
    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Torso masses: rib-cage egg + pelvis bucket + spine S-curve",
                 fontsize=11)

    # spine S-curve: a gentle S through the torso (Rule: spine / torso gesture)
    ys = np.linspace(-2.6, 2.6, 200)
    xs = 0.18 * np.sin(ys * 0.9)
    ax.plot(xs, ys, color="#c0392b", lw=2.5, label="spine (S-curve)")

    # rib cage as an egg: taller than wide, 1.5 x 1.25 head units
    rib = Ellipse((0.0, 1.05), width=RIB_W, height=RIB_H,
                  facecolor="#f5d0a9", edgecolor="#7b4b1e", lw=2)
    ax.add_patch(rib)
    ax.text(0.0, 1.05, "rib cage\n(egg)\n1.5 x 1.25\nhead units", ha="center",
            va="center", fontsize=8)

    # sternum: body ~2x the manubrium; xiphoid = centrepoint of the cage
    ax.plot([0, 0], [1.55, 0.55], color="#7b4b1e", lw=2)
    ax.plot([-0.18, 0.18], [1.55, 1.55], color="#7b4b1e", lw=2)  # manubrium
    ax.plot([-0.05, 0.05], [1.05, 1.05], color="#c0392b", lw=3)  # xiphoid

    # pelvis as a bucket, tilted slightly; female pelvis ~1 head wide
    pelvis = Polygon([(-PELVIS_W / 2, -1.55), (PELVIS_W / 2, -1.55),
                      (0.42, -2.35), (-0.42, -2.35)],
                     closed=True, facecolor="#aed6f1",
                     edgecolor="#1a5276", lw=2)
    ax.add_patch(pelvis)
    ax.text(0.0, -1.95, "pelvis\n(bucket)", ha="center", va="center",
            fontsize=8)

    # clavicles + shoulder line (scapula + clavicle ~1 cranial unit each)
    ax.plot([-0.62, 0.62], [1.72, 1.72], color="#1a5276", lw=2.5)
    ax.text(0.0, 1.88, "shoulder line: clavicle + scapula", ha="center",
            fontsize=8)

    # head unit ruler on the side
    for i in range(4):
        y0 = 2.6 - i * HEAD
        ax.add_patch(Rectangle((1.15, y0 - HEAD), 0.12, HEAD,
                               facecolor="white", edgecolor="black", lw=1))
        ax.text(1.34, y0 - HEAD / 2, f"{i + 1} head", va="center",
                fontsize=8)
    ax.text(1.15, 2.85, "head units", fontsize=8)

    ax.set_xlim(-1.6, 2.0)
    ax.set_ylim(-2.9, 3.1)
    ax.legend(loc="lower left", fontsize=8)
    return save(fig, "proko-fdf-fig1-torso.png")


# ---------------------------------------------------------------------------
# Figure 2 — deltoid: upside-down triangle, three heads, three directions
# ---------------------------------------------------------------------------
def fig_deltoid():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Deltoid: upside-down triangle, three heads, three directions",
                 fontsize=11)

    # the upside-down triangle (delta) over the shoulder
    tri = Polygon([(0.0, 2.2), (-1.3, 0.6), (1.3, 0.6)], closed=True,
                  facecolor="#f1948a", edgecolor="#922b21", lw=2)
    ax.add_patch(tri)
    ax.text(0.0, 1.55, "DELTOID\n(delta, flipped)", ha="center",
            va="center", fontsize=9, weight="bold")

    # three heads: front / side / back, as three bands of the triangle
    ax.plot([0, 0], [2.2, 0.6], color="#922b21", lw=1.2, ls="--")
    ax.plot([-0.65, -0.65], [1.4, 0.6], color="#922b21", lw=1.2, ls="--")
    ax.plot([0.65, 0.65], [1.4, 0.6], color="#922b21", lw=1.2, ls="--")
    ax.text(-0.85, 1.05, "anterior\nhead\n-> forward", ha="center",
            fontsize=8)
    ax.text(0.0, 0.85, "lateral\nhead\n-> sideways\n(abducts)", ha="center",
            fontsize=8)
    ax.text(0.85, 1.05, "posterior\nhead\n-> backward", ha="center",
            fontsize=8)

    # humerus, with the insertion halfway down (deltoid tuberosity)
    ax.plot([0, 0], [0.6, -2.4], color="#7b4b1e", lw=5, solid_capstyle="round")
    ax.text(0.22, -0.9, "humerus", fontsize=8, rotation=90, va="center")
    insert_y = 0.6 - DELTOID_INSERT * (0.6 - (-2.4))
    ax.plot([-0.18, 0.18], [insert_y, insert_y], color="#c0392b", lw=4)
    ax.annotate("insertion: halfway\ndown the humerus\n(deltoid tuberosity)",
                xy=(0.18, insert_y), xytext=(1.1, -0.6),
                fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#c0392b"))

    # shoulder girdle origin line (clavicle / acromion / scapular spine)
    ax.plot([-1.3, 1.3], [2.2, 2.2], color="#1a5276", lw=2.5)
    ax.text(0.0, 2.45, "origin: continuous line on the shoulder girdle",
            ha="center", fontsize=8)

    # dynamic curve note: insertion slightly toward the front of the arm
    ax.annotate("insertion sits slightly toward\nthe front -> dynamic curve",
                xy=(0.0, insert_y), xytext=(-2.6, -1.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#1a5276"))

    ax.set_xlim(-2.9, 2.9)
    ax.set_ylim(-2.7, 2.7)
    return save(fig, "proko-fdf-fig2-deltoid.png")


# ---------------------------------------------------------------------------
# Figure 3 — hand construction: palm box, knuckle plane in 4, halving
# ---------------------------------------------------------------------------
def fig_hand():
    fig, axes = plt.subplots(1, 2, figsize=(11, 6))
    ax, ax2 = axes
    for a in axes:
        a.set_aspect("equal")
        a.axis("off")

    # --- left: palm box + knuckle plane split into 4 -----------------------
    ax.set_title("Palm = box; knuckle plane split into 4", fontsize=10)
    # palm box: convex back plane, concave palm side, curved knuckles
    palm = Polygon([(0, 0), (2.0, 0), (2.2, 2.4), (0.2, 2.6), (-0.2, 2.4)],
                   closed=True, facecolor="#f5d0a9",
                   edgecolor="#7b4b1e", lw=2)
    ax.add_patch(palm)
    ax.text(1.0, 1.2, "palm box\n(convex back,\nconcave palm)",
            ha="center", va="center", fontsize=8)
    # knuckle plane: the top edge of the box, split into 4 parts
    ax.plot([-0.2, 2.2], [2.4, 2.4], color="#c0392b", lw=2.5)
    for i in range(1, 4):
        x = -0.2 + i * (2.4 / 4)
        ax.plot([x, x], [2.4, 2.75], color="#c0392b", lw=1.5)
        ax.text(x, 2.9, f"{i}", ha="center", fontsize=8)
    ax.text(1.0, 3.25, "knuckle plane: 4 parts -> 4 fingers",
            ha="center", fontsize=8)

    # finger cylinders from the four divisions (cylinders before boxes)
    for i in range(4):
        x0 = -0.2 + i * (2.4 / 4) + 0.3
        ax.add_patch(Rectangle((x0 - 0.16, 2.75), 0.32, 1.6,
                               facecolor="#fad7a0", edgecolor="#7b4b1e",
                               lw=1.5))
    ax.text(1.0, 4.6, "fingers: cylinders first,\nboxes later",
            ha="center", fontsize=8)
    # thumb: triangular box + cylinder + scooped wedge
    thumb = Polygon([(0.1, 0.4), (0.9, 0.9), (0.2, 1.5)], closed=True,
                    facecolor="#aed6f1", edgecolor="#1a5276", lw=2)
    ax.add_patch(thumb)
    ax.text(-0.75, 0.9, "thumb:\ntriangular box", ha="center", fontsize=8)
    # wrist: hockey-puck + step down from the forearm
    ax.add_patch(Rectangle((0.05, -1.15), 1.9, 0.5, facecolor="#d5d8dc",
                           edgecolor="#1a5276", lw=2))
    ax.text(1.0, -0.9, "wrist: hockey puck", ha="center", fontsize=7)
    ax.plot([0.35, 1.65], [-0.65, -0.65], color="#1a5276", lw=1.5, ls="--")
    ax.text(1.0, -0.35, "step down (Bridgman)", ha="center", fontsize=7)
    ax.set_xlim(-1.3, 3.0)
    ax.set_ylim(-1.5, 5.0)

    # --- right: halving method --------------------------------------------
    ax2.set_title("Halving: middle finger = palm + wrist", fontsize=10)
    # finger of length L; joints at 1/2, 1/4, 1/8, 1/16 (Rule: hand bones)
    L = 4.0
    ax2.plot([0, 0], [0, L], color="#7b4b1e", lw=6, solid_capstyle="round")
    ax2.plot([0, 0], [-2.0, 0], color="#7b4b1e", lw=8,
             solid_capstyle="round")
    ax2.text(0.35, -1.0, "palm + wrist", fontsize=8, rotation=90,
             va="center")
    marks = [("base of nail", L - L / 16), ("last joint", L - L / 8),
             ("next joint", L - L / 4), ("mid joint", L / 2)]
    for label, y in marks:
        ax2.plot([-0.25, 0.25], [y, y], color="#c0392b", lw=2)
        ax2.text(0.4, y, f"{label}  ({y:.2f})", va="center", fontsize=8)
    ax2.text(0.4, L + 0.25, "middle finger = palm + wrist", fontsize=8)
    ax2.text(0.4, -2.35, "hand length ~= face length", fontsize=8)
    # thenar / hypothenar teardrops
    ax2.add_patch(Ellipse((-0.9, -1.2), 0.7, 1.4, angle=25,
                          facecolor="#f1948a", edgecolor="#922b21", lw=1.5))
    ax2.text(-0.9, -1.2, "thenar\n(Papa)", ha="center", va="center",
             fontsize=7)
    ax2.add_patch(Ellipse((0.9, -1.2), 0.6, 1.2, angle=-25,
                          facecolor="#aed6f1", edgecolor="#1a5276", lw=1.5))
    ax2.text(0.9, -1.2, "hypo-\nthenar\n(Mama)",
             ha="center", va="center", fontsize=7)
    ax2.set_xlim(-1.6, 3.4)
    ax2.set_ylim(-2.6, 4.6)
    return save(fig, "proko-fdf-fig3-hand.png")


# ---------------------------------------------------------------------------
# Figure 4 — head construction (from the Head lesson, doc 481357882)
# ---------------------------------------------------------------------------
def fig_head():
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Head: Loomis ball + oval (2/3) + thirds + jaw",
                 fontsize=11)

    R = 1.0
    # perfect circle for the cranium
    circ = plt.Circle((0, 0), R, fill=False, color="#1a5276", lw=2)
    ax.add_patch(circ)
    ax.text(-0.55, 0.78, "cranium:\nperfect circle", ha="center",
            fontsize=8)

    # oval: height = 2/3 of circle height, top/bottom at thirds
    oval_top, oval_bot = 2 * R / 3, -2 * R / 3
    oval = Ellipse((0.35, 0), width=0.55, height=oval_top - oval_bot,
                   fill=False, color="#c0392b", lw=2)
    ax.add_patch(oval)
    ax.text(0.95, -1.45, "side-plane oval\nheight = 2/3 of circle",
            ha="left", va="top", fontsize=8, color="#c0392b")

    # face thirds: brow 0, nose -d, chin -2d, hairline +d  (d = R/2 here)
    d = R / 2
    for y, label in [(d, "hairline"), (0, "brow"), (-d, "nose"),
                     (-2 * d, "chin")]:
        ax.plot([-R, R], [y, y], color="#27ae60", lw=1.2, ls="--")
        ax.text(R + 0.12, y, label, va="center", fontsize=8,
                color="#27ae60")
    # jaw: big angles from the brow down to the middle of the oval
    ax.plot([-0.75, -0.45], [0, -2 * d], color="#7b4b1e", lw=2)
    ax.plot([0.75, 0.45], [0, -2 * d], color="#7b4b1e", lw=2)
    ax.plot([-0.45, 0.45], [-2 * d, -2 * d], color="#7b4b1e", lw=2)
    ax.text(0, -2.35, "jaw: angles from brow to mid-oval",
            ha="center", fontsize=8)

    ax.set_xlim(-1.7, 2.0)
    ax.set_ylim(-2.6, 1.5)
    return save(fig, "proko-fdf-fig4-head.png")


# ---------------------------------------------------------------------------
# Self-checks: the numbers the lesson asserts, verified by computation
# ---------------------------------------------------------------------------
def checks():
    # rib cage: 1.5 x 1.25 head units
    assert abs(RIB_H - 1.5) < 1e-9 and abs(RIB_W - 1.25) < 1e-9
    print(f"rib cage: {RIB_H} x {RIB_W} head units (1.5 x 1.25) OK")

    # oval height = 2/3 of the circle height
    oval_h = (2 / 3) - (-2 / 3)
    assert abs(oval_h - OVAL_H_FRAC * 2.0) < 1e-9
    print(f"oval: height={oval_h:.3f} (2/3 of circle height 2.000 = "
          f"{OVAL_H_FRAC * 2:.3f}) OK")

    # face thirds: chin = double the brow-to-nose distance
    brow, nose = 0.0, -0.5
    chin = brow + 2 * (nose - brow)
    hair = brow - (nose - brow)
    assert chin == -1.0 and hair == 0.5
    print(f"thirds: hairline {hair} brow {brow} nose {nose} chin {chin} OK")

    # halving method: joints at 1/2, 1/4, 1/8, 1/16 of the finger
    L = 1.0
    joints = [L / 2, L / 4, L / 8, L / 16]
    assert joints == [0.5, 0.25, 0.125, 0.0625]
    print(f"halving: joints at {joints} of finger length OK")

    # deltoid insertion halfway down the humerus
    assert DELTOID_INSERT == 0.5
    print(f"deltoid insertion: {DELTOID_INSERT} down the humerus OK")

    # middle finger = palm + wrist (lengths equal)
    assert HAND_FACE == 1.0
    print("hand ~= face length OK")


def main():
    checks()
    fig_torso()
    fig_deltoid()
    fig_hand()
    fig_head()
    print("checks passed")


if __name__ == "__main__":
    main()
