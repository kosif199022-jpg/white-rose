"""Living Pen — Peck, Atlas of Human Anatomy for the Artist (1951/1982).

Original code built from the lesson's rules (own words, no book text).
Draws four deterministic anatomy-construction figures and self-tests the
numeric facts they encode (head-unit canon, spine curve, finger thirds,
growth scale, bone lengths).

Run:  python3 peck_anatomy.py
Figures: teach/drawing/figures/peck_fig{1..4}_*.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------- data
# Head-length canon (Peck, Part IV): 7.5 heads, midpoint at pubic arch,
# quarter points at nipples and knees. Levels measured in head units
# from the crown (0) downward.
CANON_HEADS = 7.5
LANDMARKS = [  # (name, head-units from crown)
    ("crown", 0.0),
    ("chin", 1.0),
    ("nipples", 2.0),
    ("navel", 3.0),
    ("pubic arch / midpoint", 3.75),
    ("fingertips (arm at side)", 4.0),
    ("knees", 5.5),
    ("ankles", 7.0),
    ("soles", 7.5),
]
# Bone lengths in inches (Peck, Part I): skull height 8, humerus 13,
# femur 18, tibia 15, clavicle 6, scapula ~6.5 vertical.
BONE_INCHES = {"skull height": 8.0, "humerus": 13.0, "femur": 18.0,
               "tibia": 15.0, "clavicle": 6.0, "scapula": 6.5}
# Growth: head-lengths into height by age (Peck, Part VI charts).
GROWTH = [(0, 4.0), (2, 4.5), (6, 6.0), (10, 6.5), (16, 7.0), (20, 7.5)]
# Finger phalanges, "diminishing thirds": proximal = median + distal.
# Relative lengths for fingers II-V (proximal, median, distal).
FINGER_THIRDS = (3.0, 2.0, 1.0)
# Spine four-arch curve: (segment, direction) +1 = convex forward.
SPINE_ARCHES = [("cervical", +1), ("thoracic", -1),
                ("lumbar", +1), ("sacral", -1)]


def check_canon():
    assert CANON_HEADS == 7.5
    mid = dict(LANDMARKS)["pubic arch / midpoint"]
    assert abs(mid - CANON_HEADS / 2) < 1e-9, "midpoint must halve the figure"
    assert dict(LANDMARKS)["soles"] == CANON_HEADS
    assert dict(LANDMARKS)["nipples"] == 2.0  # quarter point
    assert dict(LANDMARKS)["knees"] == 5.5
    return "canon OK: 7.5 heads, midpoint 3.75, nipples 2.0, knees 5.5"


def check_bones():
    assert BONE_INCHES["femur"] > BONE_INCHES["tibia"] > BONE_INCHES["humerus"]
    assert abs(BONE_INCHES["humerus"] - 1.625 * BONE_INCHES["skull height"]) < 1e-9
    assert abs(BONE_INCHES["femur"] / BONE_INCHES["skull height"] - 2.25) < 1e-9
    assert BONE_INCHES["tibia"] == 15.0
    return "bones OK: femur 18 > tibia 15 > humerus 13 in; skull 8 in"


def check_fingers():
    p, m, d = FINGER_THIRDS
    assert p == m + d, "proximal must equal median + distal"
    assert p > m > d
    return "fingers OK: proximal 3 = median 2 + distal 1"


def check_growth():
    heads = [h for _, h in GROWTH]
    assert heads == sorted(heads) and heads[0] == 4.0 and heads[-1] == 7.5
    assert GROWTH[2] == (6, 6.0), "age 6: six heads"
    return "growth OK: 4 heads at birth -> 7.5 at maturity"


def check_spine():
    dirs = [d for _, d in SPINE_ARCHES]
    assert dirs == [1, -1, 1, -1], "four arches must alternate forward/back"
    return "spine OK: cervical +, thoracic -, lumbar +, sacral -"


# ---------------------------------------------------------------- figures
def fig1_proportion_canon():
    fig, ax = plt.subplots(figsize=(5, 9))
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(7.7, -0.2)
    ax.set_title("Peck canon: 7.5 head-lengths", fontsize=12)
    for i in range(8):
        ax.axhline(i, color="#cccccc", lw=0.7)
    ax.axhline(7.5, color="#cccccc", lw=0.7)
    # simple stick figure: head ellipse + torso/limb lines
    ax.add_patch(Ellipse((0, 0.5), 0.62, 1.0, fill=False, lw=1.6))
    ax.plot([0, 0], [1.0, 3.75], color="k", lw=1.6)          # torso
    ax.plot([-0.55, 0.55], [1.35, 1.35], color="k", lw=1.4)  # shoulders
    ax.plot([-0.55, -0.62], [1.35, 4.0], color="k", lw=1.2)  # arms
    ax.plot([0.55, 0.62], [1.35, 4.0], color="k", lw=1.2)
    ax.plot([0, -0.35], [3.75, 7.5], color="k", lw=1.6)      # legs
    ax.plot([0, 0.35], [3.75, 7.5], color="k", lw=1.6)
    for name, y in LANDMARKS:
        ax.plot(0.85, y, marker="o", ms=3, color="crimson")
        ax.text(0.95, y, f"{name} — {y}", va="center", fontsize=8)
    ax.text(-1.55, 3.75, "midpoint", rotation=90, va="center", fontsize=8,
            color="crimson")
    ax.set_xticks([]); ax.set_ylabel("head-lengths from crown")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "peck_fig1_proportion_canon.png")
    fig.savefig(p, dpi=150); plt.close(fig)
    return p


def fig2_spine_four_arches():
    import math
    fig, ax = plt.subplots(figsize=(5, 8))
    ax.set_title("The four-arch curve of the spine (side view)", fontsize=12)
    # Build a smooth S-curve alternating forward/back over 4 segments.
    xs, ys = [], []
    for i in range(401):
        t = i / 400.0  # 0 top (head) -> 1 bottom (sacrum)
        # alternating sine: forward +, backward - per segment
        x = 0.35 * math.sin(2 * math.pi * t) * (1 - 0.3 * t)
        xs.append(x); ys.append(1 - t)
    ax.plot(xs, ys, color="k", lw=2)
    labels = [("cervical\nconvex forward", 0.12),
              ("thoracic\nconvex backward", 0.38),
              ("lumbar\nconvex forward", 0.64),
              ("sacral\nconvex backward", 0.88)]
    for name, y in labels:
        ax.text(0.75, y, name, fontsize=8, va="center")
        ax.plot([0.45, 0.7], [y, y], color="#999999", lw=0.8)
    ax.axvline(0, color="#cccccc", lw=0.8)
    ax.set_xlim(-0.8, 1.6); ax.set_ylim(-0.05, 1.05)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("forward  ->  <-  backward")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "peck_fig2_spine_four_arches.png")
    fig.savefig(p, dpi=150); plt.close(fig)
    return p


def fig3_hand_finger_thirds():
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_title("Fingers II–V: diminishing thirds", fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    # Four fingers, middle longest; proximal=3, median=2, distal=1 units.
    lengths = {"index": 5.2, "middle": 6.0, "ring": 5.2, "little": 4.0}
    colors = ["#d9a441", "#c97b2d", "#8a5a2b"]
    for i, (name, total) in enumerate(lengths.items()):
        x = 1.5 + i * 2.0
        scale = total / 6.0
        segs = [s * scale for s in FINGER_THIRDS]
        y = 0.5
        for j, s in enumerate(segs):
            ax.add_patch(plt.Rectangle((x - 0.35, y), 0.7, s,
                                       facecolor=colors[j], edgecolor="k"))
            ax.text(x + 0.5, y + s / 2, f"{s:.1f}", fontsize=8, va="center")
            y += s
        ax.text(x, 0.2, name, ha="center", fontsize=9)
    ax.text(5, 6.6, "proximal = median + distal  (3 = 2 + 1)",
            ha="center", fontsize=10)
    ax.text(5, 6.25, "middle finger longest & straightest; others turn toward it",
            ha="center", fontsize=8)
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    p = os.path.join(FIGDIR, "peck_fig3_finger_thirds.png")
    fig.savefig(p, dpi=150); plt.close(fig)
    return p


def fig4_growth_and_gravity():
    fig, axes = plt.subplots(1, 2, figsize=(9, 6))
    # Left: growth in head-lengths.
    ax = axes[0]
    ages = [a for a, _ in GROWTH]; heads = [h for _, h in GROWTH]
    ax.plot(ages, heads, marker="o", color="k")
    for a, h in GROWTH:
        ax.annotate(f"{h} heads", (a, h), textcoords="offset points",
                    xytext=(4, 6), fontsize=8)
    ax.set_xlabel("age (years)"); ax.set_ylabel("head-lengths into height")
    ax.set_title("Growth: 4 heads at birth\nto 7.5 at maturity")
    ax.grid(True, lw=0.4)
    # Right: line of gravity in standing figure.
    ax = axes[1]
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(0, 8)
    ax.set_title("Line of gravity:\npit of neck -> between feet")
    ax.plot([0, 0], [0.5, 7.0], color="k", lw=1.6)
    ax.add_patch(Ellipse((0, 7.4), 0.7, 0.8, fill=False, lw=1.4))
    ax.plot([-0.5, 0.5], [0.5, 0.5], color="k", lw=2)  # base of support
    ax.add_patch(FancyArrowPatch((0, 7.0), (0, 0.6), arrowstyle="->",
                                 mutation_scale=12, color="crimson", lw=1.6))
    ax.text(0.15, 4.0, "plumb line\nmust fall inside\nthe base of support",
            fontsize=8, color="crimson")
    ax.text(0, 0.15, "feet = base of support", ha="center", fontsize=8)
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    p = os.path.join(FIGDIR, "peck_fig4_growth_gravity.png")
    fig.savefig(p, dpi=150); plt.close(fig)
    return p


def main():
    checks = [check_canon(), check_bones(), check_fingers(),
              check_growth(), check_spine()]
    for c in checks:
        print("PASS:", c)
    paths = [fig1_proportion_canon(), fig2_spine_four_arches(),
             fig3_hand_finger_thirds(), fig4_growth_and_gravity()]
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 1000, p
        print("FIGURE:", p, os.path.getsize(p), "bytes")
    print("ALL TESTS PASSED: 5 checks, 4 figures")


if __name__ == "__main__":
    main()
