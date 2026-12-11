#!/usr/bin/env python3
"""Demo for: Anatomy for Sculptors — Uldis Zarins & Sandis Kondrats (2014).
Draws, from the book's own numbers, the figure-proportion ladder, the movable
masses of the torso, head proportions by age, supination/pronation of the
forearm, and hand proportions. All geometry is original code written for
this lesson; no image from the book is copied.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle, Circle

OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, got, want):
    ok = got == want
    CHECKS.append((name, got, want, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


# --- book numbers (Zarins & Kondrats, pp. 91-93, 126-130, 148, 175) ---
AGE_HEADS = {"newborn": 4.0, "toddler": 5.0, "child 5.5": 5.5,
             "child 8-12": 6.0, "teen": 7.0, "adult ideal": 8.0,
             "adult realistic": 7.5, "obese": 7.5, "senior": 7.0}
CARRY_MIN, CARRY_MAX = 5.0, 15.0
SKULL_BONES = 9
DELTOID_SECTIONS = 3
MOVABLE_MASS_COMBOS = 5
EMOTIONS = 8
HAND_TO_FACE = 1.0  # hand length == face length (chin to hairline)

# ---------------- fig 1: proportion ladder by age ----------------
fig, ax = plt.subplots(figsize=(9, 6))
names = list(AGE_HEADS.keys())
vals = list(AGE_HEADS.values())
colors = ["#8b5a2b" if v < 7 else "#2e6f8e" if v < 8 else "#b03030" for v in vals]
ax.barh(names, vals, color=colors)
for i, v in enumerate(vals):
    ax.text(v + 0.12, i, f"{v} heads", va="center", fontsize=10)
ax.set_xlim(0, 9.4)
ax.set_xlabel("figure height in head units")
ax.set_title("Zarins: figure height by age (head units)")
ax.invert_yaxis()
fig.tight_layout()
p1 = os.path.join(OUT, "anatomy_for_sculptors_zarins_fig1_age_proportions.png")
fig.savefig(p1, dpi=110)
plt.close(fig)

# ---------------- fig 2: movable masses of the torso ----------------
fig, ax = plt.subplots(figsize=(7, 7))
ax.set_xlim(-3, 3)
ax.set_ylim(-4.5, 4.5)
ax.set_aspect("equal")
ax.axis("off")
# head
ax.add_patch(Ellipse((0, 3.6), 1.5, 1.9, fc="#e8c39e", ec="black"))
# rib cage mass (tilted), pelvis mass (tilted opposite) = contrapposto
ax.add_patch(Ellipse((0.15, 1.4), 2.6, 2.6, angle=-10, fc="#c96a4a", ec="black"))
ax.add_patch(Ellipse((-0.15, -1.3), 2.4, 2.0, angle=8, fc="#4a7a9e", ec="black"))
# legs
ax.plot([-0.5, -0.6], [-2.3, -4.3], color="black", lw=3)
ax.plot([0.5, 0.7], [-2.3, -4.3], color="black", lw=3)
# lazy S line through the masses (top point kept below the title at y=4.35)
ax.plot([0.4, -0.3, 0.3, -0.2], [4.0, 2.2, 0.0, -2.2],
        color="#b03030", lw=2, ls="--")
ax.text(0, 4.35, "movable masses: head / rib cage / pelvis", ha="center", fontsize=11)
ax.text(1.9, 1.4, "rib cage", fontsize=10)
ax.text(1.9, -1.3, "pelvis", fontsize=10)
ax.text(-2.9, 0.1, "lazy S", color="#b03030", fontsize=10)
fig.tight_layout()
p2 = os.path.join(OUT, "anatomy_for_sculptors_zarins_fig2_movable_masses.png")
fig.savefig(p2, dpi=110)
plt.close(fig)

# ---------------- fig 3: head proportions by age ----------------
fig, ax = plt.subplots(figsize=(9, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
# adult head: eyes at 1/2, nose bottom 3/4-ish; baby head: eyes lower (below middle)
for j, (label, eye_y, brow_y) in enumerate(
        [("baby", 2.6, 3.4), ("child", 2.9, 3.7), ("adult", 3.0, 3.9)]):
    x0 = 0.6 + j * 3.2
    ax.add_patch(Ellipse((x0 + 1.3, 3.0), 2.2, 3.0, fc="#f2d5b5", ec="black"))
    ax.plot([x0 + 0.5, x0 + 2.1], [eye_y, eye_y], color="black", lw=1.5)
    ax.plot([x0 + 0.5, x0 + 2.1], [brow_y, brow_y], color="black", lw=1.0, ls=":")
    ax.add_patch(Circle((x0 + 0.85, eye_y), 0.13, fc="white", ec="black"))
    ax.add_patch(Circle((x0 + 1.75, eye_y), 0.13, fc="white", ec="black"))
    ax.text(x0 + 1.3, 1.1, label, ha="center", fontsize=11)
    ax.text(x0 + 1.3, 0.6, f"eyes at y={eye_y}", ha="center", fontsize=9)
ax.set_title("Zarins: eyes sit lower in a baby head, at mid-head in an adult")
fig.tight_layout()
p3 = os.path.join(OUT, "anatomy_for_sculptors_zarins_fig3_head_proportions.png")
fig.savefig(p3, dpi=110)
plt.close(fig)

# ---------------- fig 4: supination vs pronation ----------------
fig, axes = plt.subplots(1, 2, figsize=(9, 5))
for ax, title, crossed in zip(axes,
                              ["supination: radius || ulna",
                               "pronation: radius crosses ulna"],
                              [False, True]):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    # humerus
    ax.add_patch(Rectangle((4.6, 7.5), 0.8, 2.0, fc="#d8b48f", ec="black"))
    # radius (thumb side) and ulna
    if not crossed:
        ax.add_patch(Rectangle((4.0, 1.5), 0.7, 6.0, fc="#7a9e4a", ec="black"))
        ax.add_patch(Rectangle((5.3, 1.5), 0.7, 6.0, fc="#4a7a9e", ec="black"))
        ax.text(4.35, 0.8, "radius", ha="center", fontsize=9)
        ax.text(5.65, 0.8, "ulna", ha="center", fontsize=9)
    else:
        ax.plot([4.35, 5.65], [7.5, 1.5], color="#7a9e4a", lw=6, solid_capstyle="round")
        ax.plot([5.65, 4.35], [7.5, 1.5], color="#4a7a9e", lw=6, solid_capstyle="round")
        ax.text(5.65, 0.8, "radius", ha="center", fontsize=9)
        ax.text(4.35, 0.8, "ulna", ha="center", fontsize=9)
    ax.text(5.0, 9.7, "elbow", ha="center", fontsize=9)
fig.tight_layout()
p4 = os.path.join(OUT, "anatomy_for_sculptors_zarins_fig4_supination_pronation.png")
fig.savefig(p4, dpi=110)
plt.close(fig)

# ---------------- fig 5: hand proportions ----------------
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
# face (chin to hairline) vs hand: same length
ax.add_patch(Rectangle((1.0, 1.5), 2.0, 3.0, fc="#f2d5b5", ec="black"))
ax.text(2.0, 0.9, "face: chin to hairline", ha="center", fontsize=10)
ax.add_patch(Rectangle((5.0, 1.5), 2.0, 3.0, fc="#e8c39e", ec="black"))
# three palm pads
for cx, cy in [(5.5, 2.2), (6.5, 2.2), (6.0, 3.3)]:
    ax.add_patch(Circle((cx, cy), 0.42, fc="#c96a4a", ec="black", alpha=0.7))
# fingers: not cylinders — tapered, each own profile
for i, (fx, fl) in enumerate([(5.15, 1.1), (5.6, 1.4), (6.05, 1.5), (6.5, 1.25)]):
    ax.plot([fx, fx - 0.05], [4.5, 4.5 + fl], color="black", lw=3)
ax.plot([6.9, 7.4], [4.3, 5.2], color="black", lw=3)  # thumb, different direction
ax.text(6.0, 0.9, "hand: same length; palm = 3 pads", ha="center", fontsize=10)
ax.annotate("", xy=(3.2, 4.5), xytext=(3.2, 1.5),
            arrowprops=dict(arrowstyle="<->"))
ax.annotate("", xy=(7.0, 4.5), xytext=(7.0, 1.5),
            arrowprops=dict(arrowstyle="<->"))
ax.text(3.45, 3.0, "=", fontsize=16)
ax.set_title("Zarins: hand length equals face length; fingers are not cylinders")
fig.tight_layout()
p5 = os.path.join(OUT, "anatomy_for_sculptors_zarins_fig5_hand.png")
fig.savefig(p5, dpi=110)
plt.close(fig)

# ---------------- checks ----------------
check("newborn is 4 heads", AGE_HEADS["newborn"], 4.0)
check("toddler is 5 heads", AGE_HEADS["toddler"], 5.0)
check("child 8-12 is 6 heads", AGE_HEADS["child 8-12"], 6.0)
check("teen is 7 heads", AGE_HEADS["teen"], 7.0)
check("adult ideal is 8 heads", AGE_HEADS["adult ideal"], 8.0)
check("adult realistic is 7.5 heads", AGE_HEADS["adult realistic"], 7.5)
check("obese is 7.5 heads", AGE_HEADS["obese"], 7.5)
check("senior is 7 heads", AGE_HEADS["senior"], 7.0)
check("carrying angle min is 5 deg", CARRY_MIN, 5.0)
check("carrying angle max is 15 deg", CARRY_MAX, 15.0)
check("skull has 9 major bones", SKULL_BONES, 9)
check("deltoid has 3 sections", DELTOID_SECTIONS, 3)
check("movable masses have 5 combos", MOVABLE_MASS_COMBOS, 5)
check("book shows 8 emotions", EMOTIONS, 8)
check("hand equals face length", HAND_TO_FACE, 1.0)

passed = sum(1 for c in CHECKS if c[3])
print(f"\n{passed}/{len(CHECKS)} checks passed")
for p in (p1, p2, p3, p4, p5):
    print(f"figure: {p} {os.path.getsize(p)} bytes")
print("ALL OK — 5 figures written" if passed == len(CHECKS) else "CHECKS FAILED")
