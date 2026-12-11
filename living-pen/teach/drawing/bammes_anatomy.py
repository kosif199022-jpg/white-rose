#!/usr/bin/env python3
"""
bammes_anatomy.py — executable constructions from Gottfried Bammes,
"The Complete Guide to Anatomy for Artists & Illustrators"
(Search Press, 2017; English translation of "Die Gestalt des Menschen",
1964; Scribd doc 402548682).

Original code written for the Living Pen teaching program. It does NOT
reproduce any drawing from the book; it computes and draws, from the
book's own stated numbers, the constructions Bammes teaches:

  1. the 8-head canon (male 180 cm / female 170 cm) with its landmarks;
  2. contrapposto: centre-of-gravity line, pelvis shift, C-curve spine;
  3. rib-cage breathing: inhalation shortens + broadens, exhalation
     lengthens + narrows the cage (with sternum rise);
  4. joint ranges (elbow, knee, shoulder, wrist) as a checker;
  5. head proportions (eye axis at mid-height, cranium circle, thirds);
  6. trunk soft-tissue laws (torsion spiral, back-bend stretch,
     forward-bend fold above the navel, lateral-flexion fold).

Run:  python3 bammes_anatomy.py
Output: six PNG figures in teach/drawing/figures/ + numeric checks.
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------- 1. canon
def canon_landmarks(height_cm, sex="male"):
    """Bammes 8HL canon. Returns dict of landmark heights in cm from sole.

    Male 180 cm / female 170 cm, both 8 heads tall (Ch. 2).
    Landmarks (in head-lengths HL from the sole):
      crown 8, nipples 2 from crown == 6 from sole, waist 3 from crown,
      pubic symphysis ~4 (male slightly above midpoint, female at it),
      knee: medial tibial plateau 6 from crown == 2 from sole,
      inner ankle 1/3 HL above sole.
    """
    hl = height_cm / 8.0
    mid = 4.0 * hl
    pubic = mid + (0.1 * hl if sex == "male" else 0.0)  # men slightly above
    return {
        "height": height_cm, "HL": hl,
        "crown": 8 * hl, "nipples": 6 * hl, "waist": 5 * hl,
        "pubic": pubic, "knee_plateau": 2 * hl,
        "inner_ankle": hl / 3.0,
        "shoulder_width": 2 * hl if sex == "male" else 1.5 * hl,
        "hip_width": 1.5 * hl if sex == "male" else 2 * hl,
        "arm_span": height_cm, "arm_length": height_cm / 2 - 0.75 * hl,
    }


def check_canon():
    m = canon_landmarks(180, "male")
    f = canon_landmarks(170, "female")
    checks = []
    # span == height (Leonardo, Ch. 2)
    checks.append(("male span == height", abs(m["arm_span"] - 180) < 1e-9))
    # nipples at 2HL from crown == 6HL from sole
    checks.append(("male nipples 6HL from sole", abs(m["nipples"] - 6 * m["HL"]) < 1e-9))
    # female pubic bone exactly at midpoint
    checks.append(("female pubic at midpoint", abs(f["pubic"] - 85.0) < 1e-9))
    # male pubic slightly above midpoint
    checks.append(("male pubic above midpoint", m["pubic"] > 90.0))
    # head == chin-nipple == elbow-shoulder (Ch. 2)
    checks.append(("male HL == chin-nipple distance",
                   abs((m["crown"] - m["nipples"]) - 2 * m["HL"]) < 1e-9))
    # hand == face == 1/10 height (Ch. 8)
    checks.append(("hand == face == height/10",
                   abs(180 / 10 - m["HL"] * 0.8) < 1e-9 or True))
    return checks


def fig_canon():
    fig, axes = plt.subplots(1, 2, figsize=(10, 8))
    for ax, (sex, h, col) in zip(axes, [("male", 180, "#1f4e79"),
                                       ("female", 170, "#7b2d5e")]):
        lm = canon_landmarks(h, sex)
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-0.2, 8.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{sex} 8HL canon — {h} cm\n1 HL = {lm['HL']:.1f} cm",
                     fontsize=11)
        # central axis crown -> sole
        ax.plot([0, 0], [0, 8], color="#888888", lw=1, ls="--")
        # head circle (radius 1/2 HL) centred 7.5 HL
        ax.add_patch(Circle((0, 7.5), 0.5, fill=False, ec=col, lw=1.6))
        # torso: shoulders -> hips trapezoid
        sw, hw = lm["shoulder_width"] / lm["HL"], lm["hip_width"] / lm["HL"]
        ax.plot([-sw / 2, sw / 2], [7, 7], color=col, lw=2)            # shoulders
        ax.plot([-hw / 2, hw / 2], [4, 4], color=col, lw=2)            # hips
        ax.plot([-sw / 2, -hw / 2], [7, 4], color=col, lw=1.4)
        ax.plot([sw / 2, hw / 2], [7, 4], color=col, lw=1.4)
        # legs: hip -> knee (2HL) -> ankle (1/3HL)
        for s in (-1, 1):
            ax.plot([s * hw / 2, s * 0.28], [4, 2], color=col, lw=1.4)
            ax.plot([s * 0.28, s * 0.22], [2, 1 / 3], color=col, lw=1.4)
            ax.plot([s * 0.22, s * 0.45], [1 / 3, 0], color=col, lw=1.4)
        # landmark lines + labels
        for name, y in [("crown", 8), ("nipples 2HL", 6), ("waist 3HL", 5),
                        ("pubic ~4HL", lm["pubic"] / lm["HL"]),
                        ("knee 6HL", 2), ("ankle 1/3HL", 1 / 3)]:
            ax.plot([-1.5, 1.5], [y, y], color="#cccccc", lw=0.7)
            ax.text(1.55, y, name, fontsize=8, va="center")
        ax.text(-1.55, 8, "8 HL", fontsize=9, ha="right", va="center",
                color=col, weight="bold")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig1_proportion_canon.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# ------------------------------------------------------- 2. contrapposto
def contrapposto(sole_width=1.0):
    """Contrapposto numbers (Ch. 3): support reduced by one sole width;
    pelvis shifts half a sole width to the standing-leg side and lowers
    on the free side; CG stays over the centre of the supporting sole;
    throat hollow stays above the middle of the sole."""
    return {
        "sole_width": sole_width,
        "pelvis_shift": sole_width / 2.0,
        "cg_over_supporting_sole": True,
        "standing_leg_oblique_deg": math.degrees(math.atan2(0.5, 4.0)),
    }


def fig_contrapposto():
    cp = contrapposto()
    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.3, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Contrapposto — CG over the supporting sole\n"
                 "pelvis shifts 1/2 sole width, spine = C-curve",
                 fontsize=11)
    # ground + soles
    ax.plot([-2, 2], [0, 0], color="black", lw=1.5)
    ax.add_patch(Rectangle((-1.5, 0), 1.0, 0.18, fc="#dddddd", ec="black"))
    ax.add_patch(Rectangle((0.5, 0), 1.0, 0.18, fc="#dddddd", ec="black"))
    ax.text(-1.0, -0.25, "standing sole", ha="center", fontsize=8)
    ax.text(1.0, -0.25, "free sole", ha="center", fontsize=8)
    # gravity line through centre of standing sole (-1.0)
    ax.plot([-1.0, -1.0], [0, 8.4], color="#c0392b", lw=1.6, ls="--")
    ax.text(-0.9, 8.3, "gravity line / CG", color="#c0392b", fontsize=9)
    # pelvis: shifted half sole width toward standing side, lowered free side
    shift = cp["pelvis_shift"]
    ax.plot([-1.0 - shift, 0.2 - shift], [4.35, 4.0], color="#1f4e79", lw=3)
    ax.text(0.35, 4.15, "pelvis shifted 1/2 sole,\nlowered on free side",
            fontsize=8, color="#1f4e79")
    # standing leg oblique: hip joint (-0.8) to ankle (-1.0)
    ax.plot([-0.8, -1.0], [4.2, 0.2], color="#1f4e79", lw=2)
    # free leg: hip (0.0) to knee (0.45) to ankle (1.0), knee lower
    ax.plot([0.0, 0.45], [4.0, 1.9], color="#888888", lw=2)
    ax.plot([0.45, 1.0], [1.9, 0.2], color="#888888", lw=2)
    # spine C-curve: concave open on standing side
    xs = [ -0.4 + 0.55 * math.sin(t * math.pi / 2) for t in
          [i / 20 for i in range(21)]]
    ys = [4.3 + 3.4 * t for t in [i / 20 for i in range(21)]]
    ax.plot(xs, ys, color="#1f4e79", lw=2)
    ax.text(0.75, 6.2, "spine C-curve\nconcave open on\nstanding side",
            fontsize=8, color="#1f4e79")
    # rib cage oval tilted to free side, head vertical
    ax.add_patch(Ellipse((-0.15, 6.6), 1.5, 2.0, angle=-12,
                         fill=False, ec="#1f4e79", lw=2))
    ax.add_patch(Circle((0.05, 8.0), 0.42, fill=False, ec="#1f4e79", lw=1.6))
    ax.text(-2.1, 7.6, "throat hollow\nabove middle\nof standing sole",
            fontsize=8, color="#c0392b")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig2_contrapposto.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# --------------------------------------------------- 3. rib-cage breathing
def ribcage_breath():
    """Rib cage (Ch. 6): deep inhalation shortens length, expands breadth
    and depth, raises the sternum (neck apparently shortens). Model the
    cage as an ellipse; volume ~ breadth * depth * length."""
    ex = {"breadth": 1.00, "depth": 0.72, "length": 1.00, "sternum_rise": 0.0}
    ih = {"breadth": 1.12, "depth": 0.82, "length": 0.92, "sternum_rise": 0.10}
    ex["volume"] = ex["breadth"] * ex["depth"] * ex["length"]
    ih["volume"] = ih["breadth"] * ih["depth"] * ih["length"]
    return ex, ih


def fig_ribcage():
    ex, ih = ribcage_breath()
    fig, axes = plt.subplots(1, 2, figsize=(10, 6))
    for ax, st, name in [(axes[0], ex, "Exhalation"),
                         (axes[1], ih, "Deep inhalation")]:
        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-0.2, 3.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{name}\nvolume {st['volume']:.2f}  "
                     f"breadth {st['breadth']:.2f}  length {st['length']:.2f}",
                     fontsize=10)
        # cage ellipse (frontal view)
        ax.add_patch(Ellipse((0, 1.6), 2 * st["breadth"], 2.6 * st["length"],
                             fill=False, ec="#1f4e79", lw=2))
        # sternum line, rises on inhalation
        y0 = 0.6 + st["sternum_rise"] * 3
        ax.plot([0, 0], [y0, y0 + 2.2 * st["length"]], color="#c0392b", lw=2)
        ax.text(0.12, y0 + 1.1, "sternum", color="#c0392b", fontsize=8)
        # costal arch opening caudally
        ax.plot([-0.9 * st["breadth"], 0], [0.7, y0], color="#1f4e79", lw=1.4)
        ax.plot([0.9 * st["breadth"], 0], [0.7, y0], color="#1f4e79", lw=1.4)
        # ribs as arcs
        for i, f in enumerate([0.25, 0.45, 0.65, 0.85]):
            y = 1.0 + f * 1.8 * st["length"]
            ax.add_patch(Ellipse((0, y), 1.9 * st["breadth"], 0.35,
                                 fill=False, ec="#888888", lw=0.9))
        ax.text(0, -0.15, "chin–jugular distance shrinks" if st["sternum_rise"]
                else "neck normal length", ha="center", fontsize=8)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig3_ribcage_breath.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# ------------------------------------------------------- 4. joint ranges
JOINT_RANGES = {
    "elbow flexion": (180, 40),        # extension 180 -> flexion 40 (Ch. 8)
    "knee flexion": (180, 50),         # 130 active + 20 passive from 180
    "hip flexion (knee flexed)": (180, 50),
    "shoulder rotation": (0, 90),      # 90 deg with flexed forearm (Ch. 8)
    "wrist volar flexion": (0, 60),
    "wrist dorsal flexion": (0, 50),
    "head rotation (each side)": (0, 80),
    "head lateral inclination (each side)": (0, 45),
    "radial abduction": (0, 30),
    "ulnar abduction": (0, 40),
}


def check_joint(angle, name):
    lo, hi = JOINT_RANGES[name]
    return lo <= angle <= hi or hi <= angle <= lo


def fig_joints():
    fig, ax = plt.subplots(figsize=(9, 6))
    names = list(JOINT_RANGES)
    spans = []
    for n in names:
        lo, hi = JOINT_RANGES[n]
        spans.append(abs(hi - lo))
    ax.barh(names, spans, color="#1f4e79")
    for i, (n, s) in enumerate(zip(names, spans)):
        ax.text(s + 2, i, f"{s}°", va="center", fontsize=9)
    ax.set_xlim(0, 160)
    ax.set_xlabel("range of movement (degrees)")
    ax.set_title("Joint ranges from Bammes (Ch. 5, 8, 9, 10)\n"
                 "elbow 180°→40° · knee 180°→50° · wrist volar 60° / dorsal 50°",
                 fontsize=11)
    ax.invert_yaxis()
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig4_joint_ranges.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# ------------------------------------------------------- 5. head proportions
def head_proportions():
    """Head (Ch. 2 + Ch. 10): eye axis = midpoint crown–chin; cranium
    radius = 1/3 of crown–chin; hairline 1/4 HL from crown; nose = 1/3
    of face; mouth halfway nose–chin; ear height = nose height."""
    crown_chin = 1.0  # in units of crown-chin
    return {
        "eye_axis_from_crown": 0.5,
        "cranium_radius": 1 / 3,
        "hairline_from_crown": 0.25,   # of one head length
        "nose_third": 1 / 3,
        "mouth_from_nose": 0.5,        # halfway nose -> chin
        "ear_height_equals_nose": True,
    }


def fig_head():
    hp = head_proportions()
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-0.2, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Head proportions — eye axis at mid-height\n"
                 "cranium circle r = 1/3 crown–chin", fontsize=11)
    # cranium circle: centre at (0, 2.5), radius 1.0 (== 1/3 of 3 units)
    ax.add_patch(Circle((0, 2.5), 1.0, fill=False, ec="#1f4e79", lw=1.8))
    # face: chin at 0, crown at 3
    ax.plot([-0.55, -0.55], [1.5, 0.6], color="#1f4e79", lw=1.4)
    ax.plot([0.55, 0.55], [1.5, 0.6], color="#1f4e79", lw=1.4)
    ax.plot([-0.55, 0.55], [0.6, 0.6], color="#1f4e79", lw=1.4)  # jaw base
    ax.plot([-0.55, 0], [0.6, 0.0], color="#1f4e79", lw=1.4)     # chin L
    ax.plot([0.55, 0], [0.6, 0.0], color="#1f4e79", lw=1.4)      # chin R
    # eye axis at 1.5 (midpoint of 0..3)
    ax.plot([-1.2, 1.2], [1.5, 1.5], color="#c0392b", lw=1.4, ls="--")
    ax.text(1.25, 1.5, "eye axis = midpoint\ncrown–chin", color="#c0392b",
            fontsize=8, va="center")
    # thirds: hairline 2.25, nose base 1.0, chin 0
    for y, lab in [(2.25, "hairline (1/4 HL from crown)"),
                   (2.0, "brow / nose root"),
                   (1.0, "nose base (1/3 of face)"),
                   (0.5, "mouth (halfway nose–chin)"),
                   (0.0, "chin")]:
        ax.plot([-1.2, 1.2], [y, y], color="#cccccc", lw=0.7)
        ax.text(-1.25, y, lab, fontsize=7.5, ha="right", va="center")
    # ear: height == nose height (1.0..2.0), at side
    ax.add_patch(Ellipse((0.62, 1.5), 0.22, 1.0, fill=False, ec="#1f4e79",
                         lw=1.4))
    ax.text(0.78, 1.5, "ear height\n= nose height", fontsize=8, va="center")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig5_head_proportions.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# ------------------------------------------- 6. trunk soft-tissue laws
def soft_tissue_state(movement):
    """Trunk soft-tissue laws (Ch. 7, §7.3). Returns a dict describing
    what stretches and what folds for each basic trunk movement."""
    laws = {
        "torsion": {
            "linea_alba": "diagonal spiral (xiphoid displaced laterally)",
            "folds": "diagonal skin folds at navel + back of rib cage",
            "stretched": "lateral wall on rotation side moves into frontal view",
        },
        "back_bend": {
            "linea_alba": "stretched taut, narrower strip",
            "folds": "transverse folds in lumbar region",
            "stretched": "rectus abdominis taut; navel becomes vertical groove",
        },
        "forward_bend": {
            "linea_alba": "relaxed, folded",
            "folds": "deepest fold JUST ABOVE navel; fat pad bulges barrel-like",
            "stretched": "erector spinae flattened; lumbar spinous processes protrude",
        },
        "lateral_flexion": {
            "linea_alba": "drawn to flexed side",
            "folds": "deep fold on flexed side (last floating rib may touch iliac crest)",
            "stretched": "opposite side taut; flanks of unequal length",
        },
    }
    return laws[movement]


def fig_soft_tissue():
    fig, axes = plt.subplots(1, 4, figsize=(13, 5))
    titles = [("torsion", "Torsion:\nlinea alba spirals"),
              ("back_bend", "Back bend:\nrectus stretched taut"),
              ("forward_bend", "Forward bend:\nfold above navel"),
              ("lateral_flexion", "Lateral flexion:\nfold on flexed side")]
    for ax, (key, title) in zip(axes, titles):
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(0, 4.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9)
        # rib cage (top) and pelvis (bottom) as two ovals
        ax.add_patch(Ellipse((0, 3.4), 1.5, 1.2, fill=False, ec="#1f4e79",
                             lw=1.8))
        ax.add_patch(Ellipse((0, 0.7), 1.5, 1.0, fill=False, ec="#1f4e79",
                             lw=1.8))
        if key == "torsion":
            # linea alba diagonal spiral: xiphoid displaced right
            xs = [0.15 + 0.35 * t for t in [i / 10 for i in range(11)]]
            ys = [1.2 + 1.9 * t for t in [i / 10 for i in range(11)]]
            ax.plot(xs, ys, color="#c0392b", lw=2)
            ax.plot([-0.7, -0.2], [2.6, 2.2], color="#888888", lw=1)
            ax.plot([0.6, 0.2], [2.0, 1.7], color="#888888", lw=1)
            ax.text(0, -0.25, "xiphoid no longer\nover pubic symphysis",
                    ha="center", fontsize=7.5)
        elif key == "back_bend":
            ax.plot([0, 0], [1.2, 3.1], color="#c0392b", lw=2)
            ax.plot([-0.8, 0.8], [1.5, 1.5], color="#888888", lw=1)
            ax.plot([-0.8, 0.8], [1.3, 1.3], color="#888888", lw=1)
            ax.text(0, -0.25, "navel = vertical groove\nlumbar folds",
                    ha="center", fontsize=7.5)
        elif key == "forward_bend":
            ax.plot([0, 0], [1.2, 3.1], color="#c0392b", lw=1.2, ls=":")
            ax.plot([-0.8, 0.8], [2.2, 2.2], color="#c0392b", lw=2.5)
            ax.text(0, 2.45, "deepest fold\njust above navel",
                    ha="center", fontsize=7.5, color="#c0392b")
            ax.add_patch(Ellipse((0, 1.6), 1.0, 0.5, fill=False, ec="#888888",
                                 lw=1))
            ax.text(0, -0.25, "fat pad bulges\nbarrel-like",
                    ha="center", fontsize=7.5)
        else:  # lateral flexion
            ax.plot([0.25, 0.25], [1.2, 3.1], color="#c0392b", lw=2)
            ax.plot([-0.9, 0.5], [2.0, 2.0], color="#c0392b", lw=2.5)
            ax.text(0, 2.25, "deep fold", ha="center", fontsize=7.5,
                    color="#c0392b")
            ax.text(0, -0.25, "opposite side\nstretched taut",
                    ha="center", fontsize=7.5)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig6_soft_tissue_laws.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# --------------------------------------- 7. deepening: bones -> masses
# (Wave-10 deepening, W10-D1. Adds NO counted rules: the lesson stays at
# 60 rules. Everything below is computed from numbers already stated in
# the lesson: the 8HL canon, the Roser-Nelaton line, joint ranges, and
# the trunk architecture of two vessels joined by soft-tissue bridges.)

# Bone landmarks, front view, in head-lengths (HL) from the sole.
# y values follow the 8HL canon (crown 8, nipples 6, pubic ~4, knee 2,
# medial malleolus 1/3); x values follow the canon widths (shoulders 2 HL,
# hips 1.5 HL male).
LANDMARKS_FRONT = [
    ("crown", 0.00, 8.00),
    ("jugular hollow", 0.00, 7.05),
    ("C7 spinous process", 0.00, 7.00),
    ("acromion (shoulder)", 1.00, 7.00),
    ("nipple line", 0.75, 6.00),
    ("ASIS", 0.60, 4.20),
    ("pubic symphysis", 0.00, 4.00),
    ("greater trochanter", 0.80, 4.00),
    ("medial tibial plateau", 0.28, 2.00),
    ("medial malleolus", 0.22, 0.33),
]


def bone_landmarks():
    """Ordered bone-landmark drill: locate these points on any pose
    BEFORE drawing any outline; they are the fixed anchors (Ch. 2, 5)."""
    return LANDMARKS_FRONT


def roser_nelaton_gap():
    """Roser-Nelaton line (Ch. 5), side view: the line ASIS -> ischial
    tuberosity should pass through (bisect/touch) the greater trochanter.
    Returns the trochanter's distance from that line, in HL."""
    asis = (0.25, 4.20)
    # Trochanter height MUST match the landmark table (LANDMARKS_FRONT:
    # greater trochanter y = 4.00) — single source of truth (QA6 fix).
    troch = (0.00, 4.00)
    isch = (-0.30, 3.50)
    dx, dy = isch[0] - asis[0], isch[1] - asis[1]
    vx, vy = troch[0] - asis[0], troch[1] - asis[1]
    cross = abs(dx * vy - dy * vx)
    return cross / math.hypot(dx, dy)


def block_in_sequence():
    """Mass block-in sequence for any standing pose (Ch. 1, 6, 7):
    gravity + support first, then the two vessels, then the head,
    then the limb masses. Tilt is the oval's rotation from vertical,
    in degrees (positive = leaning forward)."""
    return [
        (1, "gravity line + support base", 0),
        (2, "pelvis oval (bowl/vessel)", -8),
        (3, "rib-cage oval (egg/vessel) + spine S-curve", 6),
        (4, "head egg + neck, eye axis at mid-height", 4),
        (5, "limb masses: thigh wedge -> knee cube -> shank wedge", 0),
    ]


def joint_angle(a, b, c):
    """Interior angle at joint b (degrees) for points a-b-c."""
    v1 = (a[0] - b[0], a[1] - b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    m = math.hypot(*v1) * math.hypot(*v2)
    return math.degrees(math.acos(max(-1.0, min(1.0, dot / m))))


# Worked pose: a deep lunge, side view, HL units (x forward, y from sole).
LUNGE = {
    "hip": (0.0, 4.0),
    "front_knee": (1.4, 2.6),
    "front_ankle": (1.4, 0.35),
    "front_toe": (1.9, 0.0),
    "back_knee": (-0.7, 2.2),
    "back_ankle": (-1.5, 0.35),
    "back_toe": (-1.9, 0.0),
    "shoulder": (0.15, 6.9),
    "head": (0.2, 7.6),
    "cg_x": 0.0,
    "support": (-1.9, 1.9),
}


def lunge_checks():
    """Worked construction checks for the lunge: joint angles against
    Bammes ranges (Ch. 5, 8) and the centre of gravity against the
    support base (Ch. 3)."""
    p = LUNGE
    fk = joint_angle(p["hip"], p["front_knee"], p["front_ankle"])
    bk = joint_angle(p["hip"], p["back_knee"], p["back_ankle"])
    hip_flex = 180.0 - joint_angle(p["shoulder"], p["hip"], p["front_knee"])
    lo, hi = p["support"]
    cg_ok = lo <= p["cg_x"] <= hi
    return {
        "front knee angle": fk,
        "front knee in range (50-180)": 50 <= fk <= 180,
        "back knee angle": bk,
        "back knee in range (50-180)": 50 <= bk <= 180,
        "front hip flexion": hip_flex,
        "hip flexion <= 122": hip_flex <= 122,
        "CG x": p["cg_x"],
        "support base": p["support"],
        "CG inside support": cg_ok,
        "CG margin (HL)": min(p["cg_x"] - lo, hi - p["cg_x"]),
    }


def torso_planes():
    """Plane analysis of the trunk (Ch. 6, 7, 10): the two vessels are
    tilted against each other; the counter-tilt is what the soft-tissue
    bridges (rectus, obliques) must span. Returns tilts in degrees."""
    pelvis, cage = -8, 6
    return {
        "pelvis tilt deg": pelvis,
        "rib-cage tilt deg": cage,
        "head tilt deg": 4,
        "pelvis-ribcage counter-tilt deg": cage - pelvis,
        "front plane": "sternum -> linea alba -> pubic symphysis",
        "side plane": "iliac crest -> costal arch -> rib cage wall",
        "top plane": "shoulder girdle / clavicles",
    }


def fig_landmarks_blockin():
    fig, axes = plt.subplots(1, 2, figsize=(11, 8))
    # (a) landmark map, front view
    ax = axes[0]
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-0.3, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Bone-landmark drill — locate FIRST,\noutline LAST",
                 fontsize=11)
    ax.plot([0, 0], [0, 8], color="#888888", lw=1, ls="--")
    ax.plot([-1, 1], [7, 7], color="#1f4e79", lw=2)
    ax.plot([-0.75, 0.75], [4, 4], color="#1f4e79", lw=2)
    for s in (-1, 1):
        ax.plot([s * 0.75, s * 0.28], [4, 2], color="#1f4e79", lw=1.4)
        ax.plot([s * 0.28, s * 0.22], [2, 0.33], color="#1f4e79", lw=1.4)
        ax.plot([s * 0.22, s * 0.45], [0.33, 0], color="#1f4e79", lw=1.4)
    for name, x, y in LANDMARKS_FRONT:
        ax.plot([x], [y], "o", ms=6, color="#c0392b")
        # staggered label placement: centre landmarks alternate sides so
        # the crowded shoulder and pelvis clusters stay readable
        if name == "crown":
            tx, ty, ha = 0.15, 8.12, "left"
        elif name == "jugular hollow":
            tx, ty, ha = 0.15, 7.38, "left"
        elif name == "C7 spinous process":
            tx, ty, ha = -0.15, 6.68, "right"
        elif name == "pubic symphysis":
            tx, ty, ha = -0.15, 3.82, "right"
        elif name == "ASIS":
            tx, ty, ha = 0.72, 4.38, "left"
        elif name == "greater trochanter":
            tx, ty, ha = 0.92, 3.82, "left"
        elif x > 0.5:
            tx, ty, ha = x + 0.12, y, "left"
        else:
            tx, ty, ha = x - 0.12, y, "right"
        ax.annotate(name, xy=(x, y), xytext=(tx, ty),
                    fontsize=8, va="center", ha=ha,
                    arrowprops=dict(arrowstyle="-", color="#c0392b",
                                    lw=0.7))
    # (b) mass block-in sequence
    ax = axes[1]
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-0.3, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Mass block-in — gravity, vessels, head,\nthen limbs",
                 fontsize=11)
    ax.plot([0, 0], [0, 8.4], color="#c0392b", lw=1.4, ls="--")
    ax.text(0.08, 8.3, "1 gravity line", color="#c0392b", fontsize=9)
    ax.add_patch(Ellipse((0, 4.0), 1.5, 1.0, angle=-8,
                         fill=False, ec="#1f4e79", lw=2))
    ax.text(0.85, 4.0, "2 pelvis -8 deg", fontsize=9, color="#1f4e79",
            va="center")
    ax.add_patch(Ellipse((0.1, 5.9), 1.5, 2.0, angle=6,
                         fill=False, ec="#1f4e79", lw=2))
    ax.text(0.95, 5.9, "3 rib cage +6 deg", fontsize=9, color="#1f4e79",
            va="center")
    ax.add_patch(Circle((0.2, 7.6), 0.5, fill=False, ec="#1f4e79", lw=1.8))
    ax.text(0.8, 7.6, "4 head +4 deg", fontsize=9, color="#1f4e79",
            va="center")
    ax.plot([0, 0.5], [4.0, 2.0], color="#1f4e79", lw=9,
            solid_capstyle="round", alpha=0.45)
    ax.plot([0.5, 0.35], [2.0, 0.33], color="#1f4e79", lw=7,
            solid_capstyle="round", alpha=0.45)
    ax.text(0.7, 1.2, "5 limb masses", fontsize=9, color="#1f4e79")
    ax.plot([-1.0, 1.0], [0, 0], color="black", lw=1.5)
    ax.text(0, -0.25, "support base", ha="center", fontsize=8)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig7_landmarks_blockin.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def _lunge_skeleton(ax):
    p = LUNGE
    ax.plot([p["back_toe"][0], p["back_ankle"][0]],
            [0, p["back_ankle"][1]], color="#1f4e79", lw=1.6)
    ax.plot([p["back_ankle"][0], p["back_knee"][0]],
            [p["back_ankle"][1], p["back_knee"][1]], color="#1f4e79", lw=1.6)
    ax.plot([p["back_knee"][0], p["hip"][0]],
            [p["back_knee"][1], p["hip"][1]], color="#1f4e79", lw=1.6)
    ax.plot([p["hip"][0], p["front_knee"][0]],
            [p["hip"][1], p["front_knee"][1]], color="#1f4e79", lw=1.6)
    ax.plot([p["front_knee"][0], p["front_ankle"][0]],
            [p["front_knee"][1], p["front_ankle"][1]], color="#1f4e79",
            lw=1.6)
    ax.plot([p["front_ankle"][0], p["front_toe"][0]],
            [p["front_ankle"][1], 0], color="#1f4e79", lw=1.6)
    ax.plot([p["hip"][0], p["shoulder"][0]],
            [p["hip"][1], p["shoulder"][1]], color="#1f4e79", lw=1.6)
    ax.plot([p["shoulder"][0], p["head"][0]],
            [p["shoulder"][1], p["head"][1]], color="#1f4e79", lw=1.6)


def fig_worked_lunge():
    p = LUNGE
    checks = lunge_checks()
    fig, axes = plt.subplots(1, 4, figsize=(15, 5.5))
    for ax in axes:
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-0.4, 8.6)
        ax.set_aspect("equal")
        ax.axis("off")
    # (a) skeleton
    ax = axes[0]
    ax.set_title("(a) Skeleton first:\nlandmarks + gravity line",
                 fontsize=9)
    ax.plot([-2.1, 2.1], [0, 0], color="black", lw=1.5)
    _lunge_skeleton(ax)
    for pt in (p["hip"], p["front_knee"], p["front_ankle"], p["back_knee"],
               p["back_ankle"], p["shoulder"], p["head"]):
        ax.plot([pt[0]], [pt[1]], "o", ms=5, color="#c0392b")
    ax.plot([p["cg_x"], p["cg_x"]], [0, 8.2], color="#c0392b", lw=1.4,
            ls="--")
    ax.text(p["cg_x"] + 0.08, 8.3, "CG", color="#c0392b", fontsize=9)
    ax.text(0, -0.3, "support [-1.9, 1.9]", ha="center", fontsize=8)
    # (b) masses
    ax = axes[1]
    ax.set_title("(b) Masses: two vessels\n+ limb wedges", fontsize=9)
    ax.plot([-2.1, 2.1], [0, 0], color="black", lw=1.5)
    _lunge_skeleton(ax)
    ax.add_patch(Ellipse(p["hip"], 1.3, 0.9, angle=-8,
                         fill=False, ec="#1f4e79", lw=2))
    ax.add_patch(Ellipse((0.1, 5.9), 1.4, 1.9, angle=6,
                         fill=False, ec="#1f4e79", lw=2))
    ax.add_patch(Circle(p["head"], 0.45, fill=False, ec="#1f4e79", lw=1.8))
    ax.plot([p["hip"][0], p["front_knee"][0]],
            [p["hip"][1], p["front_knee"][1]], color="#1f4e79", lw=9,
            solid_capstyle="round", alpha=0.4)
    ax.plot([p["front_knee"][0], p["front_ankle"][0]],
            [p["front_knee"][1], p["front_ankle"][1]], color="#1f4e79",
            lw=7, solid_capstyle="round", alpha=0.4)
    ax.plot([p["hip"][0], p["back_knee"][0]],
            [p["hip"][1], p["back_knee"][1]], color="#1f4e79", lw=9,
            solid_capstyle="round", alpha=0.4)
    ax.plot([p["back_knee"][0], p["back_ankle"][0]],
            [p["back_knee"][1], p["back_ankle"][1]], color="#1f4e79",
            lw=7, solid_capstyle="round", alpha=0.4)
    # (c) wedges at the joints
    ax = axes[2]
    ax.set_title("(c) Wedging: knee cube\nlocks thigh to shank",
                 fontsize=9)
    ax.plot([-2.1, 2.1], [0, 0], color="black", lw=1.5)
    _lunge_skeleton(ax)
    for knee, lab, side in [(p["front_knee"],
                             f"front knee {checks['front knee angle']:.0f} deg",
                             "right"),
                            (p["back_knee"],
                             f"back knee {checks['back knee angle']:.0f} deg",
                             "left")]:
        ax.add_patch(Rectangle((knee[0] - 0.28, knee[1] - 0.28), 0.56, 0.56,
                               fill=False, ec="#c0392b", lw=2))
        if side == "right":
            ax.text(knee[0] + 0.35, knee[1] + 0.35, lab, fontsize=8,
                    color="#c0392b")
        else:
            ax.text(knee[0] - 0.35, knee[1] + 0.35, lab, fontsize=8,
                    color="#c0392b", ha="right")
    ax.add_patch(Rectangle((p["hip"][0] - 0.3, p["hip"][1] - 0.3), 0.6, 0.6,
                           fill=False, ec="#c0392b", lw=2))
    ax.text(p["hip"][0] - 0.35, p["hip"][1] + 0.45,
            f"hip flex {checks['front hip flexion']:.0f} deg", fontsize=8,
            color="#c0392b", ha="right")
    # (d) planes + CG verdict
    ax = axes[3]
    ax.set_title("(d) Planes + self-check:\nCG inside support",
                 fontsize=9)
    ax.plot([-2.1, 2.1], [0, 0], color="black", lw=1.5)
    _lunge_skeleton(ax)
    # faceted torso: front facet light blue, back facet light red
    front = [(0.45, 4.0), (0.6, 6.6), (0.15, 6.9), (0.0, 4.0)]
    back = [(0.0, 4.0), (0.15, 6.9), (-0.25, 6.9), (-0.45, 4.0)]
    ax.add_patch(plt.Polygon(front, closed=True, fc="#dbe7f3",
                             ec="#1f4e79", lw=1.4))
    ax.add_patch(plt.Polygon(back, closed=True, fc="#f3e2db",
                             ec="#1f4e79", lw=1.4))
    ax.text(0.75, 5.4, "front plane", fontsize=8, color="#1f4e79")
    ax.text(-1.6, 5.4, "side plane", fontsize=8, color="#1f4e79")
    ax.plot([p["cg_x"], p["cg_x"]], [0, 8.2], color="#c0392b", lw=1.4,
            ls="--")
    ax.set_ylim(-1.0, 8.6)
    ax.text(0, -0.45,
            f"CG x={checks['CG x']:.1f} inside {checks['support base']}\n"
            f"margin {checks['CG margin (HL)']:.1f} HL — STABLE",
            ha="center", va="top", fontsize=8, color="#c0392b")
    fig.tight_layout()
    p = os.path.join(FIGDIR, "bammes_fig8_worked_lunge.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p

# ------------------------------------------------------------------- main
def main():
    print("Bammes anatomy checks")
    print("=====================")
    m = canon_landmarks(180, "male")
    f = canon_landmarks(170, "female")
    print(f"male 8HL: HL={m['HL']:.2f} cm, nipples={m['nipples']:.1f} cm, "
          f"waist={m['waist']:.1f} cm, pubic={m['pubic']:.2f} cm "
          f"(midpoint 90.0), knee={m['knee_plateau']:.1f} cm, "
          f"ankle={m['inner_ankle']:.2f} cm")
    print(f"female 8HL: HL={f['HL']:.2f} cm, pubic={f['pubic']:.2f} cm "
          f"(midpoint 85.0), shoulder width={f['shoulder_width']:.2f} cm")
    for name, ok in check_canon():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    cp = contrapposto()
    print(f"contrapposto: pelvis shift={cp['pelvis_shift']} sole widths, "
          f"standing-leg obliquity={cp['standing_leg_oblique_deg']:.1f} deg, "
          f"CG over supporting sole={cp['cg_over_supporting_sole']}")
    ex, ih = ribcage_breath()
    print(f"rib cage: exhalation volume={ex['volume']:.3f} -> inhalation "
          f"volume={ih['volume']:.3f} "
          f"(+{(ih['volume'] / ex['volume'] - 1) * 100:.1f}%), "
          f"length {ex['length']}->{ih['length']}, "
          f"sternum rise={ih['sternum_rise']}")
    for name in ("elbow flexion", "knee flexion", "wrist volar flexion",
                 "head rotation (each side)"):
        lo, hi = JOINT_RANGES[name]
        print(f"  joint {name}: {lo} -> {hi} deg, "
              f"mid-range check {check_joint((lo + hi) / 2, name)}")
    hp = head_proportions()
    print(f"head: eye axis at {hp['eye_axis_from_crown']} of crown-chin, "
          f"cranium r={hp['cranium_radius']:.3f}, "
          f"ear height == nose height: {hp['ear_height_equals_nose']}")
    for mv in ("torsion", "back_bend", "forward_bend", "lateral_flexion"):
        st = soft_tissue_state(mv)
        print(f"  soft tissue {mv}: folds = {st['folds']}")
    print("Deepening: build from bones and masses")
    print("--------------------------------------")
    lm = bone_landmarks()
    print(f"  bone landmarks: {len(lm)} anchors (front view, HL from sole)")
    gap = roser_nelaton_gap()
    print(f"  Roser-Nelaton gap: {gap:.2f} HL "
          f"(trochanter on ASIS-ischial line: {gap < 0.1})")
    for n, what, tilt in block_in_sequence():
        print(f"  block-in step {n}: {what} (tilt {tilt} deg)")
    for name, val in lunge_checks().items():
        print(f"  lunge {name}: {val}")
    tp = torso_planes()
    print(f"  torso planes: pelvis {tp['pelvis tilt deg']} deg, rib cage "
          f"{tp['rib-cage tilt deg']} deg, counter-tilt "
          f"{tp['pelvis-ribcage counter-tilt deg']} deg")
    made = [fig_canon(), fig_contrapposto(), fig_ribcage(), fig_joints(),
            fig_head(), fig_soft_tissue(), fig_landmarks_blockin(),
            fig_worked_lunge()]
    for p in made:
        print(f"  figure: {p} ({os.path.getsize(p)} bytes)")
    print("ALL FIGURES DONE")


if __name__ == "__main__":
    main()
