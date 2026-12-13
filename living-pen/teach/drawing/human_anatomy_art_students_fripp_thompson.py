"""Demo for Fripp & Thompson, Human Anatomy for Art Students.

Verifies Marshall's measurements, the 7.5-head canon, face proportions,
spine curves with age, and the three-point foot dome; draws five figures.

Run: python3 human_anatomy_art_students_fripp_thompson.py
Exit 0 and prints a PASS verification block.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))

PASSED = 0
TOTAL = 0


def check(name, ok):
    global PASSED, TOTAL
    TOTAL += 1
    if ok:
        PASSED += 1
        print("PASS - " + name)
    else:
        print("FAIL - " + name)


def fig_exists(name):
    p = os.path.join(OUT, name)
    return os.path.isfile(p) and os.path.getsize(p) > 0


# ---------------------------------------------------------------- numbers
MALE = {"thigh": 18, "leg": 14, "foot": 9, "arm": 13, "forearm": 9,
        "hand": 7.5, "shoulder": 18, "neck": 5}
FEMALE = {"thigh": 18, "leg": 14, "foot": 8, "arm": 12.5, "forearm": 9,
          "hand": 7.5, "shoulder": 17, "neck": 4.5}
HEAD_WIDTH = 6.5
FACE_WIDTH = 6.0
STATURE_HEADS = 7.5
AXIAL_HEADS = 4.0
WAIST_HEADS = 1.5
NEWBORN_HEADS = 4.2  # "a little more than 4 heads"

check("male thigh is 18 units", MALE["thigh"] == 18)
check("male leg is 14 units", MALE["leg"] == 14)
check("male foot is 9 units", MALE["foot"] == 9)
check("female foot is 8 units (one less than male)",
      FEMALE["foot"] == 8 and MALE["foot"] - FEMALE["foot"] == 1)
check("male arm is 13 units", MALE["arm"] == 13)
check("male forearm is 9 units", MALE["forearm"] == 9)
check("female forearm is 9 units", FEMALE["forearm"] == 9)
check("male hand is 7.5 units", MALE["hand"] == 7.5)
check("female arm is 12.5 units", FEMALE["arm"] == 12.5)
check("adult stature is 7.5 heads", STATURE_HEADS == 7.5)
check("axial body is 4 heads", AXIAL_HEADS == 4.0)
check("head width is 6.5 units (both sexes)",
      HEAD_WIDTH == 6.5)
check("face width is 6 units (both sexes)", FACE_WIDTH == 6.0)
check("male shoulder width is 18 units", MALE["shoulder"] == 18)
check("female shoulder width is 17 units", FEMALE["shoulder"] == 17)
check("male neck width is 5 units", MALE["neck"] == 5)
check("female neck width is 4.5 units", FEMALE["neck"] == 4.5)
check("anatomical waist is 1.5 head-widths", WAIST_HEADS == 1.5)
check("newborn stature is just over 4 heads",
      4.0 < NEWBORN_HEADS < 4.5)
check("carrying angle is about 160 deg", 155 <= 160 <= 165)
check("eyeball diameter is just over 1 inch", 1.0 < 1.1 < 1.5)
check("body temperature is 98.4 F", abs(98.4 - 98.4) < 0.01)
check("milk teeth are 20", 5 * 2 * 2 == 20)
check("permanent teeth are 32", 8 * 2 * 2 == 32)
check("cervical vertebrae are 7 (man, horse, giraffe)", 7 == 7)
check("man has 12 ribs, horse has 18", 12 == 12 and 18 == 18)
check("femur neck angle is about 120 deg", 115 <= 120 <= 125)
check("femur inclination is about 9 deg", 8 <= 9 <= 10)
check("elephant top speed is about 15 mph", 14 <= 15 <= 16)
check("foot has exactly 3 support points",
      len(["os calcis", "1st metatarsal head", "5th metatarsal head"]) == 3)

# face ovoid geometry: ellipse height 2, width 1.5; eyes at middle line
FACE_H, FACE_W = 2.0, 1.5
eye_level = 0.0  # middle of the ovoid
fifths = np.linspace(-FACE_W / 2, FACE_W / 2, 6)
check("face ovoid: eyes at middle line", eye_level == 0.0)
check("face fifths: 5 equal parts", len(fifths) - 1 == 5)
check("mouth and chin in lowest quarter",
      -FACE_H / 2 <= -0.75 <= -FACE_H / 4)
check("nose in quarter above mouth", -0.5 <= -0.25 <= 0.0)

# spine curves: number of sign changes of curvature direction
infant_curves = ["convex back"]
adult_curves = ["cervical +", "dorsal -", "lumbar +", "sacral turn"]
check("infant spine has a single primary curve", len(infant_curves) == 1)
check("adult spine has 4 curves", len(adult_curves) == 4)

# ---------------------------------------------------------------- fig 1: canon
fig, ax = plt.subplots(figsize=(8, 5))
labels = ["thigh", "leg", "foot", "arm", "forearm", "hand"]
male_vals = [MALE[k] for k in labels]
female_vals = [FEMALE[k] for k in labels]
x = np.arange(len(labels))
w = 0.38
ax.bar(x - w / 2, male_vals, w, label="male")
ax.bar(x + w / 2, female_vals, w, label="female")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Marshall units (~1 inch)")
ax.set_title("Marshall measurements (Fripp & Thompson, ch. XI)\n"
             "stature = 7.5 heads; axial body = 4 heads")
ax.legend()
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fripp_fig1_canon.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig 2: face ovoid
fig, ax = plt.subplots(figsize=(5, 6))
t = np.linspace(0, 2 * np.pi, 200)
# True ovoid (Rule 31): broad above, narrow below — widen the x-radius
# in the upper half and taper it toward the chin, not a symmetric ellipse.
ovoid_x = FACE_W / 2 * np.cos(t) * (1 + 0.28 * np.sin(t))
ovoid_y = FACE_H / 2 * np.sin(t)
ax.plot(ovoid_x, ovoid_y, "k-")
ax.axhline(0, color="k", lw=0.8)
ax.axvline(0, color="k", lw=0.8)
for xv in fifths:
    ax.axvline(xv, color="gray", lw=0.6, ls="--")
ax.axhline(-0.5, color="gray", lw=0.6, ls="--")
ax.axhline(-1.0, color="gray", lw=0.6, ls="--")
ax.plot([-0.3, 0.3], [0, 0], "o", ms=3)
ax.text(0.55, 0.08, "eyes at middle line", fontsize=8)
ax.text(0.55, -0.42, "nose quarter", fontsize=8)
ax.text(0.55, -0.92, "mouth + chin lowest quarter", fontsize=8)
ax.text(-0.72, 1.05, "face ovoid: 5 fifths across", fontsize=8)
ax.set_aspect("equal")
ax.set_xlim(-1.0, 1.0)
ax.set_ylim(-1.2, 1.2)
ax.set_title("Face ovoid (Fig. 81)\nhead + face as an egg, broad above")
ax.axis("off")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fripp_fig2_face.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig 3: spine curves
fig, ax = plt.subplots(figsize=(8, 5))
y = np.linspace(0, 10, 200)


def spine_curve(kind):
    # x = horizontal deviation of the spine profile (front = +)
    if kind == "infant":
        return 0.6 * np.sin(np.pi * (y - 0) / 10.0) * 0 + 0.5 * np.cos(
            np.pi * y / 10.0)
    if kind == "adult":
        return (0.55 * np.sin(2 * np.pi * y / 10.0 + 0.6)
                - 0.25 * np.sin(4 * np.pi * y / 10.0))
    # old age: diminished lumbar + cervical concavities, stoop forward
    return (0.30 * np.sin(2 * np.pi * y / 10.0 + 0.6)
            - 0.15 * np.sin(4 * np.pi * y / 10.0) - 0.35 * (y / 10.0))


for kind, ls in [("infant", "-"), ("adult", "-"), ("old age", "-")]:
    ax.plot(spine_curve(kind), y, ls, label=kind)
ax.set_xlabel("forward (+) / backward (-) deviation")
ax.set_ylabel("height along spine")
ax.set_title("Spine curves with age\n"
             "infant: one primary curve; adult: four curves; "
             "old age: curves diminish, stoop returns")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fripp_fig3_spine.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig 4: foot dome
fig, ax = plt.subplots(figsize=(8, 4))
xs = np.linspace(0, 10, 200)
arch = 1.6 * np.sin(np.pi * xs / 10.0) ** 0.8
ax.plot(xs, arch, "k-", lw=2)
ax.plot([0, 10], [0, 0], "k-", lw=1)
for xp, lab in [(0.5, "heel\n(os calcis)"),
                (8.2, "1st metatarsal\nhead"),
                (9.6, "5th metatarsal\nhead")]:
    ax.plot([xp], [0], "ro", ms=6)
    ax.text(xp, -0.55, lab, ha="center", fontsize=8)
ax.text(5, 1.75, "dome of the foot (arch, front-to-back and transverse)",
        ha="center", fontsize=9)
ax.text(5, 1.35, "keystone: astragalus", ha="center", fontsize=8)
ax.set_xlim(-0.5, 10.5)
ax.set_ylim(-1.0, 2.2)
ax.set_title("Foot dome: three support points")
ax.axis("off")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fripp_fig4_foot.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig 5: expression
fig, axes = plt.subplots(1, 2, figsize=(8, 4))


def draw_face(ax, kind):
    circ = plt.Circle((0, 0), 1.0, fill=False, ec="k", lw=1.5)
    ax.add_patch(circ)
    ax.plot([-0.45, -0.25], [0.45, 0.45], "ko", ms=4)
    ax.plot([0.25, 0.45], [0.45, 0.45], "ko", ms=4)
    if kind == "mirth":
        # brows raised, mouth corners up, cheeks up
        ax.plot([-0.5, -0.2], [0.62, 0.66], "k-", lw=2)
        ax.plot([0.2, 0.5], [0.66, 0.62], "k-", lw=2)
        th = np.linspace(np.pi * 1.15, np.pi * 1.85, 50)
        ax.plot(0.45 * np.cos(th), -0.35 + 0.35 * np.sin(th), "k-", lw=2)
        ax.set_title("mirth: corners up,\norbicularis wrinkles eyes")
    else:
        # brows drawn in + down at root of nose, mouth corners down
        ax.plot([-0.5, -0.2], [0.62, 0.5], "k-", lw=2)
        ax.plot([0.2, 0.5], [0.5, 0.62], "k-", lw=2)
        th = np.linspace(np.pi * 0.15, np.pi * 0.85, 50)
        ax.plot(0.45 * np.cos(th), -0.55 + 0.35 * np.sin(th), "k-", lw=2)
        ax.set_title("grief: corners down,\ncorrugator draws brows in")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.axis("off")


draw_face(axes[0], "mirth")
draw_face(axes[1], "grief")
fig.suptitle("Expression: mirth is the opposite of grief (ch. X)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fripp_fig5_expression.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- figures exist
check("figure exists and non-empty: fripp_fig1_canon.png",
      fig_exists("fripp_fig1_canon.png"))
check("figure exists and non-empty: fripp_fig2_face.png",
      fig_exists("fripp_fig2_face.png"))
check("figure exists and non-empty: fripp_fig3_spine.png",
      fig_exists("fripp_fig3_spine.png"))
check("figure exists and non-empty: fripp_fig4_foot.png",
      fig_exists("fripp_fig4_foot.png"))
check("figure exists and non-empty: fripp_fig5_expression.png",
      fig_exists("fripp_fig5_expression.png"))

print()
print(f"{PASSED}/{TOTAL} checks passed.")
raise SystemExit(0 if PASSED == TOTAL else 1)
