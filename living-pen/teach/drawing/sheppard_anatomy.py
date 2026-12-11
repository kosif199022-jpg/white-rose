"""Living Pen — Joseph Sheppard, *Anatomy: A Complete Guide for Artists*.

Original code (in my own words, from the lesson rules). Implements the
book's working models as checkable numbers and draws five figures:

  1. 8-heads proportion grid with landmarks (Ch. 1)
  2. Male vs female torso widths (Ch. 6)
  3. Hand and foot proportions (Chs. 3 and 5)
  4. Head measures: eye = half a head, ear band (Ch. 7)
  5. Spine segments and rib classes (Ch. 6)

All measurements are in "heads" (the book's own unit), unless stated.
Run:  python3 sheppard_anatomy.py
Output: figures under teach/drawing/figures/sheppard_fig*.png
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Ch. 1 — Proportion: the 8-heads canon
# ---------------------------------------------------------------------------

# Landmarks, measured down from the top of the head, in heads.
LANDMARKS_HEADS = {
    "top_of_head": 0.0,
    "chin": 1.0,
    "nipples": 2.0,
    "navel": 3.0,
    "pubis_middle_of_body": 4.0,
    "fingertips_mid_thigh": 4.0,
    "knees": 6.0,
    "ankles": 7.0,
    "soles": 8.0,
}

# Convenient measurements from Ch. 1 (in heads).
MEASURES_HEADS = {
    "head_width": 0.5,
    "hand_length": 0.75,
    "shoulder_width": 2.0,
    "chest_nipple_span": 1.5,
    "nipple_to_navel": 1.0,
    "waist_width": 1.0,
    "hip_width": 1.5,
    "thigh_length": 2.0,
    "lower_leg_length": 2.0,
    "foot_length": 1.0,
    "sternum_height": 0.75,
}

# Height in heads by age (Ch. 1).
AGE_HEADS = {
    1: 4.0,
    4: 5.0,
    8: 6.5,
    12: 7.0,
    16: 7.5,
    25: 8.0,   # adult
    75: 7.0,   # old age
}

# Torso widths, shoulders / hips, in heads (Ch. 6).
TORSO_WIDTHS = {
    "male": {"shoulders": 2.0, "hips": 1.5},
    "female": {"shoulders": 1.5, "hips": 2.0},
}

# Spine (Ch. 6): cervical 7, thoracic 12, lumbar 5; total 24 vertebrae.
SPINE = {"cervical": 7, "thoracic": 12, "lumbar": 5}
# Ribs (Ch. 6): 12 pairs — 7 true (direct to sternum), 3 false (to rib
# above), 2 floating (no sternal attachment).
RIBS = {"true": 7, "false": 3, "floating": 2}

# Skull (Ch. 7): 8 bones cranium + 14 bones face.
SKULL = {"cranium": 8, "face": 14}
# Teeth (Ch. 7): 16 upper; lower 16, or 14 when the third molar is missing.
TEETH = {"upper": 16, "lower": 16, "lower_no_third_molar": 14}


def figure_height_heads(age_years):
    """Height in heads for a given age (Ch. 1 table)."""
    if age_years <= 1:
        return AGE_HEADS[1]
    if age_years >= 75:
        return AGE_HEADS[75]
    ages = sorted(AGE_HEADS)
    for a, b in zip(ages, ages[1:]):
        if a <= age_years <= b:
            t = (age_years - a) / (b - a)
            return AGE_HEADS[a] + t * (AGE_HEADS[b] - AGE_HEADS[a])
    return AGE_HEADS[25]


def landmark_y(name):
    """Vertical position of a landmark, in heads below the top of the head."""
    return LANDMARKS_HEADS[name]


def torso_width(sex, where):
    """Torso width in heads: sex in {'male','female'}, where in
    {'shoulders','hips'} (Ch. 6)."""
    return TORSO_WIDTHS[sex][where]


def hand_check(hand_len, head_len):
    """Hand length should be 3/4 of a head (Ch. 3). Returns ratio."""
    return hand_len / head_len


def foot_check(foot_len, head_len):
    """Foot length should be 1 head (Chs. 1 and 5). Returns ratio."""
    return foot_len / head_len


def pronation_angle(radius_cross_deg=180.0):
    """Pronation: the radius crosses obliquely over the ulna (Ch. 2).
    Supinated the two forearm bones are parallel (0 deg crossing);
    fully pronated the radius has crossed the ulna (180 deg of twist).
    Returns the radius endpoint offset for a unit forearm."""
    theta = math.radians(radius_cross_deg)
    return (round(math.cos(theta), 10), round(math.sin(theta), 10))


def head_measures():
    """Head measures from Ch. 7: the eye sits in its socket and is
    one-half the head's measurement; the ear lies between the eyebrow
    line and the nasal-spine line."""
    return {
        "eye_width_heads": 0.5,
        "ear_top": "eyebrow_line",
        "ear_bottom": "nasal_spine_line",
        "head_parts": ["cranium", "mandible"],
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def fig1_proportion_grid():
    fig, ax = plt.subplots(figsize=(6, 10))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(8.4, -0.4)
    ax.set_aspect("equal")
    ax.set_title("Sheppard — 8-heads figure (Ch. 1)\n"
                 "middle of the body = 4 heads (pubis)")
    # head blocks
    for i in range(8):
        ax.add_patch(Rectangle((-0.5, i), 1.0, 1.0, fill=False,
                               edgecolor="#888888", linestyle="--",
                               linewidth=0.7))
        ax.text(-0.62, i + 0.5, f"{i + 1}", ha="right", va="center",
                fontsize=9, color="#555555")
    # body outline (schematic, in heads)
    xs = [-0.5, -1.0, -0.85, -0.75, -0.55, -0.5, -0.75, -0.55, -0.45,
          -0.35, -0.30, -0.28]
    ys = [0.0, 1.35, 2.0, 3.0, 4.0, 5.0, 6.0, 6.0, 7.0, 7.0, 7.9, 8.0]
    ax.plot(xs, ys, color="#1f4e79", lw=1.6)
    ax.plot([-x for x in xs], ys, color="#1f4e79", lw=1.6)
    ax.add_patch(Ellipse((0, 0.5), 1.0, 1.0, fill=False,
                         edgecolor="#1f4e79", lw=1.6))
    # landmarks
    for name, y in LANDMARKS_HEADS.items():
        if name == "top_of_head":
            continue
        ax.plot([-1.25, 1.25], [y, y], color="#c00000", lw=0.6,
                linestyle=":")
        ax.text(1.28, y, name.replace("_", " "), va="center", fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right", "bottom", "left"):
        ax.spines[s].set_visible(False)
    path = os.path.join(FIG_DIR, "sheppard_fig1_proportion_8heads.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig2_torso_widths():
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = ["shoulders", "hips"]
    male = [TORSO_WIDTHS["male"][k] for k in labels]
    female = [TORSO_WIDTHS["female"][k] for k in labels]
    x = range(len(labels))
    ax.bar([i - 0.18 for i in x], male, 0.36, label="male", color="#1f4e79")
    ax.bar([i + 0.18 for i in x], female, 0.36, label="female",
           color="#c00000")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("width (heads)")
    ax.set_ylim(0, 2.4)
    ax.set_title("Sheppard — torso widths (Ch. 6)\n"
                 "male: 2 heads at shoulders, 1.5 at hips;\n"
                 "female: the opposite")
    for i, v in enumerate(male):
        ax.text(i - 0.18, v + 0.07, f"{v}", ha="center", fontsize=10)
    for i, v in enumerate(female):
        ax.text(i + 0.18, v + 0.07, f"{v}", ha="center", fontsize=10)
    ax.legend()
    path = os.path.join(FIG_DIR, "sheppard_fig2_torso_widths.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig3_hand_foot():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    # hand: length 3/4 head; middle finger longest, thumb ends short of
    # the 2nd joint of the index finger (Ch. 3)
    ax = axes[0]
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.set_aspect("equal")
    ax.set_title("Hand (Ch. 3)\nlength = 3/4 head")
    palm = Rectangle((0.30, 0.15), 0.40, 0.35, fill=False,
                     edgecolor="#1f4e79", lw=1.6)
    ax.add_patch(palm)
    fingers = {"index": (0.32, 0.50, 0.20), "middle": (0.42, 0.50, 0.27),
               "ring": (0.52, 0.50, 0.23), "little": (0.62, 0.50, 0.15)}
    for name, (fx, fy, fl) in fingers.items():
        ax.add_patch(Rectangle((fx, fy), 0.07, fl, fill=False,
                               edgecolor="#1f4e79", lw=1.2))
        ax.text(fx + 0.035, fy + fl + 0.03, name, ha="center", fontsize=7)
    # thumb ends short of the 2nd joint of the index finger
    ax.add_patch(Rectangle((0.16, 0.28), 0.07, 0.16, fill=False,
                           edgecolor="#c00000", lw=1.4))
    ax.text(0.19, 0.22, "thumb", ha="center", fontsize=7, color="#c00000")
    ax.annotate("middle finger\nlongest, straightest",
                xy=(0.46, 0.77), xytext=(0.05, 0.88), fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xticks([])
    ax.set_yticks([])
    # foot: length 1 head; 2nd toe longest; arch breaks at bases of
    # 1st + 5th metatarsals, dividing the foot in half (Ch. 5)
    ax = axes[1]
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.set_aspect("equal")
    ax.set_title("Foot (Ch. 5)\nlength = 1 head")
    ax.plot([0.15, 0.85], [0.30, 0.30], color="#1f4e79", lw=2)
    ax.plot([0.15, 0.85], [0.42, 0.42], color="#1f4e79", lw=1.2)
    ax.plot([0.50, 0.50], [0.30, 0.42], color="#c00000", lw=1.2,
            linestyle="--")
    ax.text(0.50, 0.46, "midpoint:\narch breaks at bases\n"
            "of 1st + 5th metatarsals", ha="center", fontsize=7)
    toes = ["big", "2nd (longest)", "3rd", "4th", "little"]
    for i, t in enumerate(toes):
        x = 0.78 - i * 0.13
        ax.add_patch(Ellipse((x, 0.52), 0.10, 0.16, fill=False,
                             edgecolor="#1f4e79", lw=1.1))
        ax.text(x, 0.64, t, ha="center", fontsize=6.5)
    ax.text(0.50, 0.12, "inside: high arch (spring)\n"
            "outside: flat", ha="center", fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    path = os.path.join(FIG_DIR, "sheppard_fig3_hand_foot.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig4_head():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(2.6, -0.4)
    ax.set_aspect("equal")
    ax.set_title("Sheppard — head (Ch. 7)\n"
                 "eye = 1/2 head; ear between eyebrow\n"
                 "line and nasal-spine line")
    # cranium (rounded) + mandible (jaw)
    ax.add_patch(Ellipse((0, 0.75), 1.6, 1.5, fill=False,
                         edgecolor="#1f4e79", lw=1.8))
    ax.plot([-0.55, -0.45, -0.30, 0.0, 0.30, 0.45, 0.55],
            [1.30, 1.75, 2.05, 2.10, 2.05, 1.75, 1.30],
            color="#1f4e79", lw=1.8)
    # eye sockets: rectangles with rounded edges, eye = half a head wide
    for cx in (-0.38, 0.38):
        ax.add_patch(Rectangle((cx - 0.25, 0.85), 0.5, 0.28, fill=False,
                               edgecolor="#555555", lw=1.1))
        ax.add_patch(Ellipse((cx, 0.99), 0.22, 0.20, fill=False,
                             edgecolor="#c00000", lw=1.2))
    ax.text(0, 0.62, "eye width = 1/2 head", ha="center", fontsize=9,
            color="#c00000")
    # ear band: eyebrow line to nasal-spine line
    ax.plot([-1.15, 1.15], [0.85, 0.85], color="#2e7d32", lw=1.0,
            linestyle="--")
    ax.text(1.18, 0.85, "eyebrow line", va="center", fontsize=8,
            color="#2e7d32")
    ax.plot([-1.15, 1.15], [1.55, 1.55], color="#2e7d32", lw=1.0,
            linestyle="--")
    ax.text(1.18, 1.55, "nasal-spine line", va="center", fontsize=8,
            color="#2e7d32")
    # ear: helix like a question mark, at the back of the mandible
    ax.add_patch(Ellipse((-0.85, 1.20), 0.22, 0.55, fill=False,
                         edgecolor="#1f4e79", lw=1.4))
    ax.text(-0.85, 1.20, "?", ha="center", va="center", fontsize=16,
            color="#1f4e79")
    ax.text(-0.85, 1.62, "ear: helix = ?", ha="center", fontsize=8)
    # nose cavity like an upside-down heart
    ax.plot([0, -0.12, 0, 0.12, 0], [1.30, 1.48, 1.62, 1.48, 1.30],
            color="#1f4e79", lw=1.2)
    ax.text(0.30, 1.50, "nose cavity:\nupside-down heart", fontsize=8)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right", "bottom", "left"):
        ax.spines[s].set_visible(False)
    path = os.path.join(FIG_DIR, "sheppard_fig4_head.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig5_spine_ribs():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    ax = axes[0]
    segs = [("cervical", 7, "#1f4e79"), ("thoracic", 12, "#2e7d32"),
            ("lumbar", 5, "#c00000")]
    y = 0
    for name, n, color in segs:
        ax.barh(0, n, left=y, height=0.5, color=color, label=f"{name} {n}")
        ax.text(y + n / 2, 0, f"{n}", ha="center", va="center",
                color="white", fontsize=11, fontweight="bold")
        y += n
    ax.set_xlim(0, 24)
    ax.set_ylim(-0.6, 0.6)
    ax.set_yticks([])
    ax.set_xlabel("vertebrae (24 total)")
    ax.set_title("Spine (Ch. 6)\n7 cervical + 12 thoracic + 5 lumbar")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3,
              fontsize=8)
    ax = axes[1]
    rib_classes = [("true\n(to sternum)", 7, "#1f4e79"),
                   ("false\n(to rib above)", 3, "#2e7d32"),
                   ("floating\n(no attachment)", 2, "#c00000")]
    x = 0
    for name, n, color in rib_classes:
        ax.bar(x, n, 0.6, color=color)
        ax.text(x, n + 0.3, f"{n}", ha="center", fontsize=11,
                fontweight="bold")
        ax.text(x, -0.9, name, ha="center", fontsize=8)
        x += 1
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(0, 8.5)
    ax.set_xticks([])
    ax.set_ylabel("pairs of ribs (12 total)")
    ax.set_title("Ribcage (Ch. 6)")
    path = os.path.join(FIG_DIR, "sheppard_fig5_spine_ribs.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# Self-tests (the book's numbers, checked, not estimated)
# ---------------------------------------------------------------------------

def run_tests():
    checks = []

    def check(name, got, want):
        ok = got == want
        checks.append((name, ok, got, want))
        return ok

    check("adult height is 8 heads", figure_height_heads(25), 8.0)
    check("age 1 is 4 heads", figure_height_heads(1), 4.0)
    check("age 8 is 6.5 heads", figure_height_heads(8), 6.5)
    check("age 16 is 7.5 heads", figure_height_heads(16), 7.5)
    check("old age is 7 heads", figure_height_heads(75), 7.0)
    check("middle of body at 4 heads", landmark_y("pubis_middle_of_body"),
          4.0)
    check("knees at 6 heads", landmark_y("knees"), 6.0)
    check("soles at 8 heads", landmark_y("soles"), 8.0)
    check("male shoulders 2 heads", torso_width("male", "shoulders"), 2.0)
    check("male hips 1.5 heads", torso_width("male", "hips"), 1.5)
    check("female shoulders 1.5 heads", torso_width("female", "shoulders"),
          1.5)
    check("female hips 2 heads", torso_width("female", "hips"), 2.0)
    check("hand is 3/4 head", hand_check(0.75, 1.0), 0.75)
    check("foot is 1 head", foot_check(1.0, 1.0), 1.0)
    check("spine has 24 vertebrae", sum(SPINE.values()), 24)
    check("ribs total 12 pairs", sum(RIBS.values()), 12)
    check("skull has 22 bones", sum(SKULL.values()), 22)
    check("upper teeth 16", TEETH["upper"], 16)
    check("eye is half a head", head_measures()["eye_width_heads"], 0.5)
    check("pronation crosses radius over ulna",
          pronation_angle(180.0), (-1.0, 0.0))
    check("supination keeps bones parallel",
          pronation_angle(0.0), (1.0, 0.0))

    passed = sum(1 for _, ok, _, _ in checks if ok)
    for name, ok, got, want in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got!r}, "
              f"want {want!r}")
    print(f"\n{passed}/{len(checks)} checks passed")
    assert passed == len(checks), "some checks failed"
    return passed, len(checks)


def main():
    passed, total = run_tests()
    paths = [
        fig1_proportion_grid(),
        fig2_torso_widths(),
        fig3_hand_foot(),
        fig4_head(),
        fig5_spine_ribs(),
    ]
    print(f"\n{passed}/{total} checks passed")
    for p in paths:
        print("figure:", p, os.path.getsize(p), "bytes")
        assert os.path.getsize(p) > 10000, f"figure too small: {p}"
    print("ALL OK — 5 figures written")


if __name__ == "__main__":
    main()
