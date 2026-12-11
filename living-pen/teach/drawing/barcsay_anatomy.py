#!/usr/bin/env python3
"""Barcsay, Anatomy for the Artist — executable lesson code.

Original code built from the rules distilled in
teach/drawing/barcsay-anatomy-for-the-artist.md (own words, no book text).

What it implements:
  * the 8-head and 7.5-head proportion canons (landmarks per head unit),
  * child proportions by age (head-count canon),
  * male shoulder/pelvis width canon (head + small fifths),
  * joint classification + allowed motions per joint,
  * the foot's three support points and arch-as-spring model,
  * contrapposto axis check (hip vs shoulder axes oppose),
  * centre-of-gravity / line-of-gravity balance check,
  * figures: proportion canon, head-unit ruler, contrapposto axes,
    foot tripod + arch, hinge vs ball-and-socket joints.

Run:  python3 barcsay_anatomy.py
Figures: teach/drawing/figures/barcsay_fig*.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------------------------------------------------------- canons
# Landmarks in the 8-head canon: head-unit index -> landmark (head = 1 unit).
CANON_8 = {
    0.0: "crown",
    1.0: "chin",
    2.0: "nipples",
    3.0: "navel",
    4.0: "pubic symphysis (mid-height)",
    5.0: "mid-thigh",
    6.0: "lower border of knee",
    7.0: "mid-tibia",
    8.0: "ground",
}
# Richer 7.5-head canon: four head units, then the 5th unit starts half a
# head higher, so total = 7.5 head lengths.
CANON_7P5_TOTAL = 7.5

# Child canon: (age label, body height in head lengths, mid-height landmark)
CHILD_CANON = [
    ("newborn", 4.0, "navel"),
    ("1 year", 5.0, "near navel"),
    ("5 years", 5.5, "between pubic bone and navel"),
    ("10 years", 6.0, "above pubic bone"),
    ("14 years", 7.0, "near but above pubic joint"),
    ("adult", 7.5, "pubic symphysis"),
]

# Transverse canon, male, head split into 5 small units (u = head/5):
# shoulders = 2 heads + 2u ; iliac crests = 1 head + 2u ; difference = 1 head.
SHOULDER_WIDTH_HEADS = 2 + 2 / 5
PELVIS_WIDTH_HEADS = 1 + 2 / 5


def head_unit(height_cm, canon=8.0):
    """One head length (cm) for a body of `height_cm` under a canon."""
    return height_cm / canon


def canon_landmarks(height_cm, canon=8.0):
    """Return {landmark: height above ground in cm} for the 8-head canon."""
    if canon == 8.0:
        return {name: height_cm - u * height_cm / 8.0
                for u, name in CANON_8.items()}
    # 7.5-head canon: units 0..4 as normal, then each further unit is
    # compressed so 7.5 units span the body: unit size = height/7.5.
    unit = height_cm / 7.5
    return {name: height_cm - u * unit for u, name in CANON_8.items()
            if u <= 4.0} | {
        "pubic symphysis (mid-height)": height_cm - 3.75 * unit,
        "mid-thigh": height_cm - 4.75 * unit,
        "lower border of knee": height_cm - 5.75 * unit,
        "mid-tibia": height_cm - 6.75 * unit,
        "ground": 0.0,
    }


def child_head_count(age_years):
    """Interpolated body height in head lengths for a child of given age."""
    pts = [(0, 4.0), (1, 5.0), (5, 5.5), (10, 6.0), (14, 7.0), (21, 7.5)]
    if age_years <= 0:
        return 4.0
    for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
        if a0 <= age_years <= a1:
            return h0 + (h1 - h0) * (age_years - a0) / (a1 - a0)
    return 7.5


# ---------------------------------------------------------------- joints
# joint name -> (type, allowed motions). Types from Barcsay Plate III.
JOINTS = {
    "wrist / instep (plane)": ("plane", ["sliding (small)"]),
    "elbow / knee / finger (hinge)": ("hinge", ["flexion", "extension"]),
    "radius head (pivot)": ("pivot", ["rotation about own axis"]),
    "hip (ball and socket)": ("ball-and-socket",
                              ["flexion", "extension", "abduction",
                               "adduction", "rotation", "circumduction"]),
    "thumb base (saddle)": ("saddle",
                            ["flexion", "extension", "abduction",
                             "adduction", "rotation"]),
    "temporomandibular": ("limited free",
                          ["open/close", "push/pull", "lateral"]),
}


def joint_allows(joint, motion):
    """True if the joint type permits the named motion."""
    _, motions = JOINTS[joint]
    return motion in motions


def hinge_angle_range(joint):
    """Hinge joints move in one plane only: return (min_deg, max_deg)."""
    if "hinge" not in JOINTS[joint][0]:
        raise ValueError(f"{joint} is not a hinge joint")
    return (0.0, 145.0)  # extension 0 to full flexion, degrees


# ---------------------------------------------------------------- foot
FOOT_SUPPORTS = ["calcaneal tuberosity (heel)",
                 "head of 1st metatarsal (great toe)",
                 "head of 5th metatarsal (little toe)"]


def foot_arch_deflection(load_fraction, stiffness=1.0):
    """Arch flattens under load like a spring and springs back (Hooke)."""
    return load_fraction / stiffness  # deflection in arbitrary units


def line_of_gravity_inside_base(support_polygon, gravity_x):
    """Balance check: gravity line must fall inside the support polygon."""
    lo, hi = min(support_polygon), max(support_polygon)
    return lo <= gravity_x <= hi


# ---------------------------------------------------------------- contrapposto
def contrapposto_axes(standing_leg="right"):
    """Hip axis tilts toward the standing (weight-bearing) leg; the
    shoulder axis runs the opposite way; all body axes converge.
    Returns (hip_axis_deg, shoulder_axis_deg) measured from horizontal."""
    hip = -8.0 if standing_leg == "right" else 8.0
    shoulder = -hip  # opposite direction
    return hip, shoulder


def axes_converge(axes_deg):
    """In contrapposto the body axes converge (not parallel): check that
    the spread of axis angles is non-zero but small (under 25 deg)."""
    spread = max(axes_deg) - min(axes_deg)
    return 0.0 < spread < 25.0


# ---------------------------------------------------------------- figures
def _save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_proportion_canon():
    """8-head canon stick figure with landmarks."""
    fig, ax = plt.subplots(figsize=(4.5, 9))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.3, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")
    # body centre line in head units, ground = 0, crown = 8
    xs = [0, 0]
    ax.plot(xs, [0, 8], color="#333333", lw=2)
    ax.add_patch(Circle((0, 7.5), 0.5, fill=False, lw=2, color="#333333"))
    # shoulders (2 heads + 2/5 wide) at u=1.5 approx, pelvis at u=4
    ax.plot([-SHOULDER_WIDTH_HEADS / 2, SHOULDER_WIDTH_HEADS / 2], [6.5, 6.5],
            color="#333333", lw=2)
    ax.plot([-PELVIS_WIDTH_HEADS / 2, PELVIS_WIDTH_HEADS / 2], [4, 4],
            color="#333333", lw=2)
    # arms hang to mid-thigh (u=5 -> y=3)
    ax.plot([-SHOULDER_WIDTH_HEADS / 2, -SHOULDER_WIDTH_HEADS / 2], [6.5, 3],
            color="#333333", lw=1.5)
    ax.plot([SHOULDER_WIDTH_HEADS / 2, SHOULDER_WIDTH_HEADS / 2], [6.5, 3],
            color="#333333", lw=1.5)
    # legs to ground
    ax.plot([-0.25, -0.3], [4, 0], color="#333333", lw=2)
    ax.plot([0.25, 0.3], [4, 0], color="#333333", lw=2)
    for u, name in CANON_8.items():
        y = 8 - u
        ax.plot([-1.5, 1.5], [y, y], color="#c0392b", lw=0.7, ls="--")
        ax.text(1.55, y, f"{u:g}  {name}", va="center", fontsize=8)
    ax.set_title("Barcsay: 8-head canon (head = 1 unit)", fontsize=11)
    return _save(fig, "barcsay_fig1_proportion_canon.png")


def fig_head_ruler():
    """Head divided into 5 small units; shoulder vs pelvis widths."""
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    # head ruler: 5 small units
    for i in range(5):
        ax.add_patch(Rectangle((1 + i, 2.2), 1, 0.5, fill=False, lw=1.2))
    ax.text(3.5, 2.9, "one head = 5 small units", ha="center", fontsize=9)
    # shoulder bar: 2 heads + 2 units = 12 small units
    ax.add_patch(Rectangle((0.5, 1.2), 6.0, 0.4, fc="#2e86c1", ec="none"))
    ax.text(3.5, 1.4, "shoulders (male): 2 heads + 2 units", ha="center",
            va="center", fontsize=9, color="white")
    # pelvis bar: 1 head + 2 units = 7 small units
    ax.add_patch(Rectangle((0.5, 0.4), 3.5, 0.4, fc="#c0392b", ec="none"))
    ax.text(2.25, 0.6, "iliac crests: 1 head + 2 units", ha="center",
            va="center", fontsize=9, color="white")
    ax.text(3.5, 0.05, "difference = exactly 1 head length",
            ha="center", fontsize=9)
    ax.set_title("Barcsay: transverse measures (male)", fontsize=11)
    return _save(fig, "barcsay_fig2_transverse_measures.png")


def fig_contrapposto():
    """Contrapposto: hip axis tilts to standing leg, shoulder axis opposite."""
    fig, ax = plt.subplots(figsize=(5, 8))
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.5, 8.5)
    ax.set_aspect("equal")
    ax.axis("off")
    hip_deg, sho_deg = contrapposto_axes("right")
    # standing leg right: weight on right foot
    ax.plot([0.3, 0.35], [4, 0], color="#333333", lw=3)
    ax.plot([-0.3, -0.9], [4, 0.15], color="#999999", lw=2)  # free leg bent
    ax.plot([0, 0], [4, 6.5], color="#333333", lw=2)
    ax.add_patch(Circle((0, 7.5), 0.5, fill=False, lw=2, color="#333333"))
    # hip axis (tilted toward standing leg)
    a = math.radians(hip_deg)
    ax.plot([-1.1 * math.cos(a), 1.1 * math.cos(a)],
            [4 - 1.1 * math.sin(a), 4 + 1.1 * math.sin(a)],
            color="#c0392b", lw=2.5)
    ax.text(-1.9, 3.6, "hip axis", color="#c0392b", fontsize=9)
    # shoulder axis (opposite tilt)
    b = math.radians(sho_deg)
    ax.plot([-1.1 * math.cos(b), 1.1 * math.cos(b)],
            [6.5 - 1.1 * math.sin(b), 6.5 + 1.1 * math.sin(b)],
            color="#2e86c1", lw=2.5)
    ax.text(1.25, 6.9, "shoulder axis", color="#2e86c1", fontsize=9)
    # line of gravity from suprasternal notch through standing ankle
    ax.plot([0.05, 0.35], [6.9, 0], color="#27ae60", lw=1.5, ls="--")
    ax.text(0.55, 3.4, "line of gravity", color="#27ae60", fontsize=9,
            rotation=82)
    ax.set_title("Barcsay: contrapposto — axes oppose, gravity\n"
                 "falls through the standing foot", fontsize=11)
    return _save(fig, "barcsay_fig3_contrapposto.png")


def fig_foot_tripod():
    """Foot tripod: three support points + arch as a spring."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.set_aspect("equal")
    ax.axis("off")
    # foot outline (side view) with arch
    xs = [0.5, 2.5, 5.0, 8.5, 9.5, 9.5, 8.0, 5.0, 2.0, 0.5]
    ys = [1.0, 1.0, 1.6, 1.6, 1.2, 0.6, 0.6, 1.0, 0.6, 0.6]
    ax.plot(xs, ys, color="#333333", lw=2)
    for x, label in [(1.0, "heel\n(calcaneus)"), (8.6, "1st metatarsal\n(great toe)"),
                     (7.2, "5th metatarsal")]:
        ax.plot([x], [0.5], marker="o", color="#c0392b", ms=9)
        ax.text(x, 0.05, label, ha="center", fontsize=8, color="#c0392b")
    ax.set_title("Foot: 3 support points", fontsize=10)
    ax2 = axes[1]
    loads = [0.0, 0.25, 0.5, 0.75, 1.0]
    defl = [foot_arch_deflection(l) for l in loads]
    ax2.plot(loads, defl, marker="o", color="#2e86c1")
    ax2.set_xlabel("body-weight load on instep")
    ax2.set_ylabel("arch flattening (spring)")
    ax2.set_title("Arch as a spring: flattens,\nthen springs back", fontsize=10)
    ax2.grid(True, alpha=0.3)
    fig.suptitle("Barcsay: the foot in movement", fontsize=11)
    return _save(fig, "barcsay_fig4_foot_tripod.png")


def fig_joints():
    """Hinge (one plane) vs ball-and-socket (cone of movement)."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    ax = axes[0]
    ax.set_xlim(-2, 2)
    ax.set_ylim(-0.5, 3.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 1.5), 0.55, fill=False, lw=2))
    ax.plot([0, 0], [1.5, 3.2], color="#333333", lw=3)
    ax.plot([0, 1.4], [1.5, 0.2], color="#c0392b", lw=3)
    ax.annotate("", xy=(1.55, 0.35), xytext=(0.9, 1.15),
                arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.text(0, -0.3, "hinge (elbow/knee):\none plane only", ha="center",
            fontsize=9)
    ax2 = axes[1]
    ax2.set_xlim(-2, 2)
    ax2.set_ylim(-0.5, 3.5)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.add_patch(Circle((0, 2.6), 0.6, fill=False, lw=2))
    for ang in (-50, -20, 10, 40):
        r = math.radians(ang)
        ax2.plot([0, 1.7 * math.sin(r)], [2.6, 2.6 - 1.7 * math.cos(r)],
                 color="#2e86c1", lw=1.6)
    ax2.text(0, -0.3, "ball-and-socket (hip/shoulder):\ncone of movement",
             ha="center", fontsize=9)
    fig.suptitle("Barcsay: joint geometry decides the movement", fontsize=11)
    return _save(fig, "barcsay_fig5_joints.png")


# ---------------------------------------------------------------- tests
def run_tests():
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))
        print(("PASS" if cond else "FAIL"), "-", name)

    # canon landmarks
    lm = canon_landmarks(180.0, 8.0)
    check("8-head: mid-height at pubic symphysis (90 cm of 180)",
          abs(lm["pubic symphysis (mid-height)"] - 90.0) < 1e-9)
    check("8-head: nipples at 2 heads (135 cm above ground)",
          abs(lm["nipples"] - 135.0) < 1e-9)
    check("8-head: navel at 3 heads (112.5 cm)",
          abs(lm["navel"] - 112.5) < 1e-9)
    check("8-head: head unit = height/8 (22.5 cm)",
          abs(head_unit(180.0, 8.0) - 22.5) < 1e-9)
    check("7.5-head canon total is 7.5", CANON_7P5_TOTAL == 7.5)
    check("7.5-head: head unit larger than 8-head unit",
          head_unit(180.0, 7.5) > head_unit(180.0, 8.0))
    # child canon
    check("newborn ~4 heads", abs(child_head_count(0) - 4.0) < 1e-9)
    check("10-year-old is 6 heads (canon anchor)",
          abs(child_head_count(10) - 6.0) < 1e-9)
    check("just past 10 years the body exceeds 6 heads",
          child_head_count(11) > 6.0)
    check("child head count grows with age",
          child_head_count(1) < child_head_count(5) < child_head_count(14))
    # transverse canon
    check("male shoulder-pelvis difference is exactly 1 head",
          abs((SHOULDER_WIDTH_HEADS - PELVIS_WIDTH_HEADS) - 1.0) < 1e-9)
    # joints
    check("hinge allows flexion, not rotation",
          joint_allows("elbow / knee / finger (hinge)", "flexion")
          and not joint_allows("elbow / knee / finger (hinge)", "rotation"))
    check("ball-and-socket allows circumduction",
          joint_allows("hip (ball and socket)", "circumduction"))
    check("saddle (thumb) allows rotation",
          joint_allows("thumb base (saddle)", "rotation"))
    check("plane joint only slides",
          JOINTS["wrist / instep (plane)"][1] == ["sliding (small)"])
    lo, hi = hinge_angle_range("elbow / knee / finger (hinge)")
    check("hinge range starts at extension 0", lo == 0.0)
    try:
        hinge_angle_range("hip (ball and socket)")
        check("hinge range rejects ball-and-socket", False)
    except ValueError:
        check("hinge range rejects ball-and-socket", True)
    # foot
    check("foot has exactly 3 support points", len(FOOT_SUPPORTS) == 3)
    check("arch deflection grows with load",
          foot_arch_deflection(0.2) < foot_arch_deflection(0.8))
    check("arch springs back when load removed",
          foot_arch_deflection(0.0) == 0.0)
    check("gravity inside support base = balanced",
          line_of_gravity_inside_base([0.0, 10.0], 5.0))
    check("gravity outside support base = falling",
          not line_of_gravity_inside_base([0.0, 10.0], 12.0))
    # contrapposto
    hip, sho = contrapposto_axes("right")
    check("contrapposto: hip and shoulder axes oppose",
          (hip > 0) != (sho > 0))
    check("contrapposto axes converge (spread 0-25 deg)",
          axes_converge([hip, sho, 0.0, 4.0]))
    check("contrapposto axes are not parallel",
          not axes_converge([5.0, 5.0, 5.0]))
    # figures
    paths = [fig_proportion_canon(), fig_head_ruler(), fig_contrapposto(),
             fig_foot_tripod(), fig_joints()]
    for p in paths:
        check(f"figure exists and non-empty: {os.path.basename(p)}",
              os.path.exists(p) and os.path.getsize(p) > 1000)
    n_pass = sum(1 for _, ok in results if ok)
    print(f"\n{n_pass}/{len(results)} checks passed.")
    return n_pass, len(results)


if __name__ == "__main__":
    n, total = run_tests()
    raise SystemExit(0 if n == total else 1)
