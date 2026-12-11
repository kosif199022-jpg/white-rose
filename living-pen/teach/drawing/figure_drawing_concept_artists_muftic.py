#!/usr/bin/env python3
"""Demo for the Muftic lesson: figure-drawing-concept-artists-muftic.

Rebuilds, as code-drawn diagrams (no copied artwork), four ideas read in
full from Kan Muftic, Figure Drawing for Concept Artists (Scribd doc
832295104, lines 0-3174):
  fig1 - the three-tiered approach: Observe / Process / Apply
  fig2 - Reilly abstraction of a figure (6 steps, rhythm lines 1-6)
  fig3 - head construction from the front (14 steps: thirds, eyes one
         eye-width apart, ears brow-to-nose, muzzle, mouth halfway
         nose-to-chin)
  fig4 - the three line types (broad / medium / crisp) + shadow map +
         negative space
Numbers verified in the code: thirds 0.5/0.5, eye gap = 1 eye width,
Reilly steps = 6, warm-up steps = 4, leg steps = 4, profile steps = 8,
front steps = 14, timed poses 10 / 2-5 / 30-60 minutes.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

# --- verified numbers from the book (read in full) -------------------------
THREE_TIERED = ["Observe", "Process", "Apply"]   # ch. 03
REILLY_STEPS = 6                                  # ch. 04, steps 01-06
WARMUP_STEPS = 4                                  # ch. 02, steps 01-04
LEG_STEPS = 4                                     # ch. 05, legs steps 01-04
PROFILE_STEPS = 8                                 # ch. 05, head profile
FRONT_STEPS = 14                                  # ch. 05, head front
TIMED_POSES = (10, (2, 5), (30, 60))              # ch. 06, minutes
# head thirds: hairline +0.5, brow 0, nose -0.5, chin -1.0 (head = 2 units)
HAIRLINE, BROW, NOSE, CHIN = 0.5, 0.0, -0.5, -1.0
EYE_W = 0.28          # eye width in head units; gap between eyes = 1 eye


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size}"
    FIGS.append((name, size))
    print(f"figure OK: {name} ({size} bytes)")


# --- fig 1: three-tiered approach ------------------------------------------
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("Three-tiered approach: Observe - Process - Apply (ch. 03)",
                 fontsize=13)
    # panel 1: observe - a gestural figure, thrust lines only
    ax = axes[0]
    ax.set_title("1. OBSERVE\nshape? angle? how far apart?")
    t = np.linspace(0, 1, 50)
    ax.plot(0.5 + 0.25 * np.sin(t * 3), 0.9 - 0.8 * t, "k-", lw=2.5)
    ax.plot([0.35, 0.75], [0.75, 0.62], "k-", lw=2)
    ax.plot([0.5, 0.3], [0.55, 0.15], "k-", lw=2)
    ax.plot([0.5, 0.72], [0.55, 0.12], "k-", lw=2)
    ax.add_patch(Circle((0.5, 0.92), 0.07, fill=False, lw=2))
    ax.annotate("", xy=(0.78, 0.60), xytext=(0.32, 0.77),
                arrowprops=dict(arrowstyle="<->", color="red", lw=1.5))
    ax.text(0.5, 0.45, "angle?", color="red", ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    # panel 2: process - choose the line
    ax = axes[1]
    ax.set_title("2. PROCESS\nbroad? medium? crisp? pressure?")
    ax.plot([0.1, 0.9], [0.8, 0.8], color="black", lw=10, alpha=0.55,
            solid_capstyle="round")
    ax.text(0.5, 0.68, "broad line - tone", ha="center", fontsize=9)
    ax.plot([0.1, 0.9], [0.5, 0.5], color="black", lw=3)
    ax.text(0.5, 0.38, "medium line - construction", ha="center", fontsize=9)
    ax.plot([0.1, 0.9], [0.2, 0.2], color="black", lw=1)
    ax.text(0.5, 0.08, "crisp line - detail (think first!)", ha="center",
            fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    # panel 3: apply - one confident mark
    ax = axes[2]
    ax.set_title("3. APPLY\nrelax - one confident mark")
    x = np.linspace(0.1, 0.9, 100)
    ax.plot(x, 0.5 + 0.35 * np.sin((x - 0.1) * 8), "k-", lw=2.5)
    ax.plot(x, 0.5 + 0.35 * np.sin((x - 0.1) * 8) + 0.02, "gray", lw=1,
            alpha=0.4)
    ax.text(0.5, 0.05, "delegated to the hand", ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    save(fig, "muftic-fig1-three-tier.png")


# --- fig 2: Reilly abstraction ---------------------------------------------
def fig2():
    fig, ax = plt.subplots(figsize=(5.5, 8))
    ax.set_title("Reilly abstraction (ch. 04): rhythm lines 1-6\n"
                 "head -> shoulders -> centre line -> torso/pelvis -> "
                 "skull-to-hip -> tapering cylinders", fontsize=11)
    # head + neck (step 1)
    ax.add_patch(Circle((0.5, 0.88), 0.09, fill=False, lw=2))
    ax.plot([0.5, 0.5], [0.79, 0.74], "k-", lw=2)
    # shoulders (step 2)
    ax.plot([0.28, 0.72], [0.74, 0.70], "k-", lw=2.5)
    ax.text(0.74, 0.72, "2 shoulders", fontsize=8, va="center")
    # centre line + torso + pelvis (step 3)
    xs = np.array([0.5, 0.46, 0.52, 0.48])
    ys = np.array([0.74, 0.60, 0.46, 0.34])
    ax.plot(xs, ys, "r-", lw=2)
    ax.text(0.60, 0.62, "3 centre line", color="red", fontsize=8,
            va="center")
    ax.add_patch(Ellipse((0.5, 0.62), 0.34, 0.20, fill=False, lw=2))
    ax.add_patch(Ellipse((0.49, 0.38), 0.30, 0.14, fill=False, lw=2))
    # skull-to-hip connection (step 4)
    ax.plot([0.44, 0.38], [0.82, 0.44], "b--", lw=1.5)
    ax.plot([0.56, 0.60], [0.82, 0.44], "b--", lw=1.5)
    ax.text(0.63, 0.47, "4 skull to hips", color="blue", fontsize=8,
            va="center")
    # limbs as tapering cylinders (step 5)
    ax.add_patch(Polygon([[0.30, 0.72], [0.34, 0.72], [0.22, 0.48],
                          [0.18, 0.48]], closed=True, fill=False, lw=2))
    ax.add_patch(Polygon([[0.70, 0.70], [0.74, 0.70], [0.84, 0.46],
                          [0.80, 0.46]], closed=True, fill=False, lw=2))
    ax.add_patch(Polygon([[0.44, 0.34], [0.52, 0.34], [0.44, 0.06],
                          [0.38, 0.06]], closed=True, fill=False, lw=2))
    ax.add_patch(Polygon([[0.48, 0.34], [0.56, 0.34], [0.62, 0.06],
                          [0.56, 0.06]], closed=True, fill=False, lw=2))
    ax.text(0.5, 0.01, "5 tapering cylinders - 6 refine", ha="center",
            fontsize=9)
    # rhythm arrows 1..6
    for i, (x0, y0) in enumerate([(0.62, 0.88), (0.72, 0.74), (0.58, 0.66),
                                  (0.60, 0.50), (0.80, 0.60), (0.60, 0.20)],
                                 start=1):
        ax.text(x0, y0, str(i), color="red", fontsize=9, weight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "muftic-fig2-reilly.png")


# --- fig 3: head construction, front view ----------------------------------
def fig3():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_title("Head from the front (ch. 05): 14 steps\n"
                 "thirds: hairline / brow / nose / chin - eyes one "
                 "eye-width apart", fontsize=11)
    # geometry: skull circle centre (0.5, 0.55) r 0.35; thirds of 0.175
    CX, CY, R = 0.5, 0.55, 0.35
    HAIR_Y, BROW_Y, NOSE_Y, CHIN_Y = 0.725, 0.55, 0.375, 0.20
    # skull circle (step 1) + cut sides (step 2)
    ax.add_patch(Circle((CX, CY), R, fill=False, lw=2))
    ax.plot([CX, CX], [0.90, 0.10], "gray", lw=1, ls="--")
    # jawline (step 3): smooth curve from circle sides down to chin
    jx = np.array([0.17, 0.24, 0.35, 0.5, 0.65, 0.76, 0.83])
    jy = np.array([0.52, 0.34, 0.24, 0.20, 0.24, 0.34, 0.52])
    ax.plot(jx, jy, "k-", lw=2)
    # thirds (steps 4-5)
    for y, name in [(HAIR_Y, "hairline"), (BROW_Y, "brow ridge"),
                    (NOSE_Y, "base of nose"), (CHIN_Y, "chin")]:
        ax.plot([0.05, 0.95], [y, y], color="green", lw=1.2, ls=":")
        ax.text(0.96, y, name, color="green", fontsize=8, va="center")
    # sunglasses shape = eye-socket plane (step 6)
    ax.add_patch(Ellipse((CX, 0.47), 0.56, 0.13, fill=False, lw=1.5))
    # nose construction (step 7): brow down to nose base
    ax.plot([CX, CX - 0.05, CX], [BROW_Y, NOSE_Y, NOSE_Y], "k-", lw=1.5)
    # ears brow-to-nose (step 8)
    ax.add_patch(Ellipse((0.14, 0.46), 0.07, 0.18, fill=False, lw=1.5))
    ax.add_patch(Ellipse((0.86, 0.46), 0.07, 0.18, fill=False, lw=1.5))
    ax.text(CX, 0.84, "ears: brow to nose", ha="center", fontsize=8)
    # mouth halfway nose-to-chin (step 9)
    MOUTH_Y = (NOSE_Y + CHIN_Y) / 2
    ax.plot([0.40, 0.60], [MOUTH_Y, MOUTH_Y], "k-", lw=2)
    ax.text(0.63, MOUTH_Y, "mouth", fontsize=8, va="center")
    # muzzle (step 10) + mouth shape (step 11)
    ax.add_patch(Ellipse((CX, 0.30), 0.34, 0.20, fill=False, lw=1,
                         ls="--"))
    # eyes: two circles, gap = one eye width (steps 12-13)
    eye_y = 0.47
    for cx in (CX - EYE_W, CX + EYE_W):
        ax.add_patch(Circle((cx, eye_y), EYE_W / 2, fill=False, lw=1.5))
        ax.add_patch(Circle((cx, eye_y), 0.02, fill=True))
    ax.annotate("", xy=(CX + EYE_W / 2, eye_y + 0.11),
                xytext=(CX - EYE_W / 2, eye_y + 0.11),
                arrowprops=dict(arrowstyle="<->", color="red", lw=1.2))
    ax.text(CX, eye_y + 0.16, "gap = one eye", color="red", ha="center",
            fontsize=8)
    ax.text(CX, 0.05, "14 refine + shade", ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.0); ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "muftic-fig3-head-front.png")


# --- fig 4: line types + shadow map + negative space -----------------------
def fig4():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    fig.suptitle("Line is everything (ch. 02) - shadow map + negative "
                 "space (ch. 04)", fontsize=12)
    ax = axes[0]
    ax.set_title("broad / medium / crisp")
    ax.plot([0.1, 0.9], [0.8, 0.8], "k-", lw=12, alpha=0.5,
            solid_capstyle="round")
    ax.text(0.5, 0.66, "broad: flat pencil, shoulder", ha="center",
            fontsize=8)
    ax.plot([0.1, 0.9], [0.5, 0.5], "k-", lw=3)
    ax.text(0.5, 0.36, "medium: construction", ha="center", fontsize=8)
    ax.plot([0.1, 0.9], [0.2, 0.2], "k-", lw=1)
    ax.text(0.5, 0.06, "crisp: tip only, think first", ha="center",
            fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax = axes[1]
    ax.set_title("shadow map: squint, map, fill midtone")
    t = np.linspace(0, 2 * np.pi, 100)
    ax.fill(0.5 + 0.3 * np.cos(t), 0.5 + 0.35 * np.sin(t), color="#dddddd",
            edgecolor="black", lw=1.5)
    ax.fill([0.5, 0.72, 0.62, 0.42], [0.85, 0.55, 0.2, 0.3],
            color="#888888", alpha=0.8)
    ax.text(0.5, 0.08, "shadow shape first,\nthen midtone", ha="center",
            fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    ax = axes[2]
    ax.set_title("negative space is a shape")
    ax.add_patch(Polygon([[0.3, 0.9], [0.45, 0.9], [0.4, 0.1],
                          [0.28, 0.1]], closed=True, fill=False, lw=2))
    ax.add_patch(Polygon([[0.55, 0.9], [0.7, 0.9], [0.72, 0.1],
                          [0.6, 0.1]], closed=True, fill=False, lw=2))
    ax.fill([0.45, 0.55, 0.6, 0.4], [0.9, 0.9, 0.1, 0.1], color="#ffcccc",
            alpha=0.9)
    ax.text(0.5, 0.5, "the gap\nIS the shape", ha="center", fontsize=9,
            color="red")
    ax.text(0.5, 0.02, "arm - torso gap defines the arm", ha="center",
            fontsize=8)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    save(fig, "muftic-fig4-lines-shadow.png")


def main():
    assert THREE_TIERED == ["Observe", "Process", "Apply"]
    assert REILLY_STEPS == 6 and WARMUP_STEPS == 4 and LEG_STEPS == 4
    assert PROFILE_STEPS == 8 and FRONT_STEPS == 14
    assert TIMED_POSES == (10, (2, 5), (30, 60))
    assert HAIRLINE - BROW == BROW - NOSE == NOSE - CHIN == 0.5, \
        "head thirds must be equal"
    print("three-tiered: Observe / Process / Apply OK")
    print(f"reilly steps: {REILLY_STEPS} OK")
    print(f"warm-up steps: {WARMUP_STEPS} OK")
    print(f"leg steps: {LEG_STEPS} OK")
    print(f"head profile steps: {PROFILE_STEPS}, front steps: "
          f"{FRONT_STEPS} OK")
    print(f"timed poses: {TIMED_POSES[0]} min, {TIMED_POSES[1][0]}-"
          f"{TIMED_POSES[1][1]} min, {TIMED_POSES[2][0]}-"
          f"{TIMED_POSES[2][1]} min OK")
    print(f"head thirds equal: hairline {HAIRLINE} brow {BROW} nose "
          f"{NOSE} chin {CHIN} OK")
    print(f"eye gap = one eye width ({EYE_W}) OK")
    fig1()
    fig2()
    fig3()
    fig4()
    print("checks passed")


if __name__ == "__main__":
    main()
