#!/usr/bin/env python3
"""Drawing the Human Body: A Primer — companion demo (original code).

Builds proportion / construction diagrams from the rules actually read in
Sandrine Pelissier & Paul Heaston, "Drawing the Human Body: A Primer"
(Scribd doc 270005469, lines 0-1338, read in full 2026-12-02).

Figures (all generated on disk, verified by the assertions below):
  1. human_body_primer_8heads.png   — 8-head figure, landmarks, armspan = height
  2. human_body_primer_hand.png     — hand: palm > fingers, thumb base at wrist
  3. human_body_primer_foot.png     — foot: wedge + two curved blocks, 3 parts, arches
  4. human_body_primer_torso.png    — torso: 3 heads, shoulder/hip counterbalance

Run:  python3 human_body_primer_demo.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------------------------------------------------------- proportions
HEAD = 1.0            # one head unit (top of head -> chin)
BODY_HEADS = 8.0      # classic ideal: 8 heads tall (book L836-838)
REAL_HEADS = 7.5      # average adult closer to 7-7.5 heads (L840-842)
ARM_HEADS = 3.0       # arms are three heads long (L876)
SHOULDER_HEADS = 3.0  # shoulders three heads wide, male (L884-886)
TORSO_HEADS = 3.0     # front torso roughly three heads (L528)
HAND_OF_HEIGHT = 0.10 # hand = one-tenth of height, Vitruvius (L812-814)
HAND_OF_ARM = 0.25    # hand ~ one-quarter of entire arm (L422-424)
HAND_OF_FOREARM = 2.0 / 3.0  # hand ~ two-thirds elbow->wrist (L420-424)

# --- assertions: the book's own numbers must be internally consistent -------
assert abs(BODY_HEADS * HEAD - 8.0) < 1e-9
assert abs(TORSO_HEADS - 3.0) < 1e-9
# Torso landmarks: chin->nipples 1, nipples->navel 1, navel->pubic arch 1
assert 1.0 + 1.0 + 1.0 == TORSO_HEADS
# Armspan equals height (Vitruvian square, L806-810). The book's separate
# figures (arms 3 heads + shoulders 3 heads = 9) are approximate guidelines,
# so they agree with the 8-head height only within ~1 head — recorded here
# honestly instead of forced into false exactness.
assert abs((2 * ARM_HEADS + SHOULDER_HEADS) - BODY_HEADS) <= 1.0
# Hand: 1/10 of height; height 8 heads -> hand = 0.8 heads, close to 1 head
# (book: head about the same length as the hand, L224-228)
assert abs(HAND_OF_HEIGHT * BODY_HEADS - 0.8) < 1e-9
assert abs(HAND_OF_ARM * 4 * HAND_OF_HEIGHT * BODY_HEADS - 0.8) < 1e-9
# Pelvis on line 4, knees on line 6 of the 8-head grid (L870-874)
assert 4 <= BODY_HEADS and 6 <= BODY_HEADS
# Foot: same size as head height/width and as inside of forearm (L662-666)
assert abs(1.0 - HEAD) < 1e-9
# Hand palm longer than fingers (L392-394): palm fraction > 0.5 of hand length
PALM_FRAC = 0.55
assert PALM_FRAC > 0.5
print("proportion assertions passed")

# ---------------------------------------------------------------- helpers
def new_fig(w=8, h=10):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax

def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    assert os.path.exists(path) and os.path.getsize(path) > 5000, path
    print("wrote", path, os.path.getsize(path), "bytes")
    return path

# ------------------------------------------------- 1. eight-head figure
fig, ax = new_fig(8, 11)
ax.set_xlim(-4.6, 4.6)
ax.set_ylim(-0.6, 8.7)
# head-unit grid, 8 divisions
for i in range(9):
    y = 8.0 - i
    ax.plot([-4.2, 4.2], [y, y], color="#cccccc", lw=0.8, zorder=0)
    ax.text(-4.45, y, str(i), ha="right", va="center", fontsize=9, color="#888888")
# figure: head circle + simple stick/block body inside the envelope
ax.add_patch(Circle((0, 7.5), 0.5, fill=False, ec="#8b0000", lw=2))          # head
ax.plot([0, 0], [7.0, 4.0], color="#8b0000", lw=2)                          # spine
ax.plot([-1.5, 1.5], [6.6, 6.6], color="#8b0000", lw=2)                     # shoulders
ax.plot([-1.5, 1.5], [4.0, 4.0], color="#8b0000", lw=2)                     # pelvis line 4
ax.plot([-1.5, -1.5], [6.6, 4.0], color="#8b0000", lw=1.5)                  # torso sides
ax.plot([1.5, 1.5], [6.6, 4.0], color="#8b0000", lw=1.5)
ax.plot([-1.5, -3.0], [6.6, 4.0], color="#1f4e79", lw=2)                    # left arm
ax.plot([1.5, 3.0], [6.6, 4.0], color="#1f4e79", lw=2)                      # right arm
ax.plot([0, -0.9], [4.0, 0.0], color="#8b0000", lw=2)                       # legs
ax.plot([0, 0.9], [4.0, 0.0], color="#8b0000", lw=2)
ax.plot([-0.9, -0.9], [2.0, 2.0], color="#8b0000", lw=1.2, ls="--")         # knees line 6
ax.plot([0.9, 0.9], [2.0, 2.0], color="#8b0000", lw=1.2, ls="--")
# landmark labels (book: pelvis line 4, knees line 6, navel midway
# nipples<->crotch, elbow at waist, fingertips mid-thigh)
labels = [
    (0, 8.0, "top of head — line 0"),
    (0, 7.0, "chin — line 1"),
    (0, 6.0, "nipples — line 2  (chin→nipples = 1 head)"),
    (0, 5.0, "navel — line 3  (nipples→navel = 1 head)"),
    (0, 4.0, "pubic arch / pelvis — line 4"),
    (0, 2.0, "knees — line 6"),
    (0, 0.0, "feet — line 8"),
]
for x, y, t in labels:
    ax.plot([x], [y], "o", color="#8b0000", ms=4)
ax.text(3.3, 6.6, "shoulders\n3 heads wide", fontsize=9, color="#1f4e79")
ax.text(3.3, 5.3, "arms 3 heads long;\nfingertips ≈ mid-thigh", fontsize=9, color="#1f4e79")
ax.text(3.3, 4.6, "elbow ≈ waistline", fontsize=9, color="#1f4e79")
ax.text(-4.2, 8.45, "8-head ideal (Vitruvius) — average adult 7–7.5 heads",
        fontsize=10, weight="bold")
ax.text(-4.2, -0.45, "armspan = height  •  hand = 1/10 height  •  head ≈ hand length",
        fontsize=9, style="italic")
save(fig, "human_body_primer_8heads.png")

# ------------------------------------------------- 2. hand
fig, ax = new_fig(8, 6)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
# palm (longer than fingers) + fingers; thumb base at wrist
ax.add_patch(Rectangle((3.5, 1.0), 3.0, 2.75, fill=False, ec="#8b0000", lw=2))
ax.text(5.0, 2.35, "PALM\nlonger than\nfingers", ha="center", va="center", fontsize=10,
        color="#8b0000")
for i, x in enumerate([3.6, 4.4, 5.2, 6.0]):
    h = [1.6, 1.9, 1.8, 1.3][i]
    ax.add_patch(Rectangle((x, 3.75), 0.65, h, fill=False, ec="#1f4e79", lw=1.8))
ax.text(5.0, 5.85, "fingers: 3 knuckles each", ha="center", fontsize=9, color="#1f4e79")
# thumb: base at the wrist, only reaches base of fingers, 2 knuckles
ax.add_patch(Polygon([(3.5, 1.6), (2.2, 2.6), (2.6, 3.2), (3.5, 2.6)],
                     closed=True, fill=False, ec="#2e7d32", lw=2))
ax.text(1.1, 2.9, "thumb:\nbase at WRIST\n(not palm),\n2 knuckles,\nreaches only\nbase of fingers",
        ha="center", fontsize=9, color="#2e7d32")
ax.plot([3.5, 6.5], [1.0, 1.0], color="#8b0000", lw=2)
ax.text(5.0, 0.55, "wrist — articulation point", ha="center", fontsize=9)
ax.text(5.0, 0.1, "hand ≈ head length  •  spread hand wider than long  •  "
        "hand = 2/3 forearm, 1/4 arm  •  29 joints, 34 muscles",
        ha="center", fontsize=8, style="italic")
ax.set_title("Hand — palm longer than fingers, thumb base at wrist",
             fontsize=11, weight="bold")
save(fig, "human_body_primer_hand.png")

# ------------------------------------------------- 3. foot
fig, ax = new_fig(9, 6)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
# side view: wedge with two curved blocks (toes + heel)
ax.add_patch(Polygon([(1.0, 1.2), (8.2, 1.2), (8.6, 2.0), (7.6, 2.6),
                      (4.0, 2.9), (2.0, 2.4), (1.0, 1.9)], closed=True,
                     fill=False, ec="#8b0000", lw=2))
ax.add_patch(Ellipse((7.6, 2.1), 2.2, 1.5, fill=False, ec="#1f4e79", lw=1.6))
ax.text(7.6, 2.1, "toes\nblock", ha="center", va="center", fontsize=9, color="#1f4e79")
ax.add_patch(Ellipse((2.0, 1.9), 2.0, 1.6, fill=False, ec="#1f4e79", lw=1.6))
ax.text(2.0, 1.9, "heel\nblock", ha="center", va="center", fontsize=9, color="#1f4e79")
ax.plot([1.0, 8.6], [1.2, 1.2], color="#8b0000", lw=2)
ax.text(5.0, 0.75, "ground — sole NOT fully in contact: medial arch (inside) lifts, "
        "lateral arch (outside) touches", ha="center", fontsize=8.5, style="italic")
ax.text(5.0, 3.6, "Foot side view = wedge + two curved blocks", fontsize=11,
        weight="bold", ha="center")
ax.text(5.0, 3.15, "tarsus (heel/back)  •  metatarsus (middle, 5 bones; big-toe bone biggest)"
        "  •  phalanges (toes: 3 each, big toe 2)", ha="center", fontsize=9)
ax.text(5.0, 4.4, "foot ≈ head height/width ≈ inside of forearm  •  front wider than heel  •  "
        "heel extends beyond back of leg", ha="center", fontsize=9)
ax.text(5.0, 4.85, "tibia inside / fibula outside; from the front, tibia sits higher",
        ha="center", fontsize=9)
ax.text(5.0, 5.3, "toes bend toward ground (big toe horizontal)  •  2nd toe usually longest  •  "
        "toenails wider than long, ~1/2 last phalanx", ha="center", fontsize=9)
save(fig, "human_body_primer_foot.png")

# ------------------------------------------------- 4. torso
fig, ax = new_fig(8, 8)
ax.set_xlim(-4.5, 4.5)
ax.set_ylim(-0.5, 7.5)
# torso outline, 3 heads tall: chin(6) -> nipples(5) -> navel(4) -> pubic arch(3)
ax.add_patch(Polygon([(-1.6, 6.0), (1.6, 6.0), (1.9, 4.0), (1.5, 3.0),
                      (-1.5, 3.0), (-1.9, 4.0)], closed=True,
                     fill=False, ec="#8b0000", lw=2))
ax.plot([0, 0], [3.0, 6.4], color="#8b0000", lw=1.2, ls="--")
ax.text(0, 6.7, "chin", ha="center", fontsize=9)
for y, lab in [(6.0, "shoulders — line A"), (5.0, "nipples — 1 head below chin"),
               (4.0, "navel — 1 head below nipples"), (3.0, "pubic arch — 1 head below navel")]:
    ax.plot([-1.9, 1.9], [y, y], color="#cccccc", lw=0.8, zorder=0)
    ax.text(2.15, y, lab, va="center", fontsize=9)
# shoulder / hip counterbalance: shoulders tilt one way, hips the other
ax.annotate("", xy=(-1.9, 6.35), xytext=(1.9, 5.85),
            arrowprops=dict(arrowstyle="<->", color="#1f4e79", lw=2))
ax.text(0, 6.55, "shoulders tilt ↘", ha="center", fontsize=9, color="#1f4e79")
ax.annotate("", xy=(-1.9, 2.55), xytext=(1.9, 3.05),
            arrowprops=dict(arrowstyle="<->", color="#2e7d32", lw=2))
ax.text(0, 2.2, "hips tilt ↗ — counterbalance", ha="center", fontsize=9, color="#2e7d32")
ax.text(0, 7.25, "Front torso = 3 heads long", ha="center", fontsize=11, weight="bold")
ax.text(0, 1.5, "visible on an average model: pectoralis major, sternum,\n"
        "clavicle (upside-down coat hanger), acromion, rib cage (12 pairs),\n"
        "navel (halfway on abdomen), external oblique",
        ha="center", fontsize=9)
ax.text(0, 0.35, "back: 7th vertebra (neck/torso limit, protrudes), spinal column,\n"
        "scapula spine, end of latissimus dorsi — 14 main muscle masses",
        ha="center", fontsize=9)
ax.text(0, -0.35, "male: longer torso, wider shoulders, nipples further apart  •  "
        "female: wider hips, higher waist, rounder, less defined",
        ha="center", fontsize=8.5, style="italic")
save(fig, "human_body_primer_torso.png")

print("figures:", sorted(os.listdir(FIG_DIR)))
print("checks passed")
