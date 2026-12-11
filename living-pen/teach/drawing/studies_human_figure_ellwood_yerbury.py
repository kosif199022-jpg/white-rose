#!/usr/bin/env python3
"""Studies of the Human Figure demo -- companion to
studies-human-figure-ellwood-yerbury.md.

Original code written for this lesson (nothing copied from the book).
Implements, as executable procedures, Ellwood & Yerbury's figure rules:
  1. Large fact first: two crossing lines (body line + arms line) are the
     scaffold on which every smaller fact hangs (Rule 10).
  2. Pelvis and femora: thigh bones, wide apart above at the hip joints,
     slope inwards to proximity at the knees (Rule 15).
  3. Neck: the two sterno-mastoids diverge from the breast bone into a V;
     the hollow between them is the pit of the neck (Rule 25).
  4. Pronation / supination: the radius rotates over the ulna through a
     half-circle, palm up to palm down (Rule 36).
  5. Thigh groups: the four extensors in front meet in the patella and
     straighten the knee; the hamstrings behind flex it (Rule 32).

Run:  python3 studies_human_figure_ellwood_yerbury.py
Outputs 5 PNG figures next to this file (ellwood_fig1_*.png ...).
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- core rules
def crossing_scaffold(body_angle_deg, arms_angle_deg):
    """Two crossing lines for a standing figure with outstretched arms.

    body_angle_deg: tilt of the body line from vertical (degrees).
    arms_angle_deg: tilt of the arms line from horizontal (degrees).
    Returns the crossing angle between the two lines in degrees.
    """
    body = math.radians(90.0 - body_angle_deg)   # from horizontal
    arms = math.radians(arms_angle_deg)          # from horizontal
    return abs(math.degrees(body - arms))


def femur_slope(pelvis_half_width, knee_half_gap, femur_length):
    """Inward slope of the femur from hip joint to knee, in degrees.

    The thigh bones are wide apart above (pelvis width) and slope inwards
    to proximity at the knees. Returns the slope angle from vertical.
    """
    drop = pelvis_half_width - knee_half_gap
    return math.degrees(math.atan2(drop, femur_length))


def neck_pit_v(half_angle_deg, length):
    """The V of the two sterno-mastoids: half-angle from the midline and
    the width of the pit of the neck at the top of the V."""
    half = math.radians(half_angle_deg)
    return 2.0 * length * math.tan(half)


def pronation_arc(start_deg=0.0, end_deg=180.0):
    """Rotation of the hand from supination (palm up, 0 deg) to full
    pronation (palm down, 180 deg): a half-circle arc."""
    return abs(end_deg - start_deg)


def knee_moment(extensor_force, patella_lever, hamstring_force, hamstring_lever):
    """Net knee moment: extensors straighten (+), hamstrings flex (-)."""
    return extensor_force * patella_lever - hamstring_force * hamstring_lever


# ---------------------------------------------------------------- figures
def fig1_crossing_lines(path):
    """Rule 10: the large fact first -- two crossing lines."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.6))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # Left: the two lines alone (the scaffold).
    ax = axes[0]
    ax.set_title("The scaffold: two crossing lines", fontsize=11)
    ax.plot([0, 0.25], [0, 2.2], color="#7a1f1f", lw=3)          # body line
    ax.plot([-1.0, 1.0], [1.55, 1.85], color="#1f3a5f", lw=3)    # arms line
    ax.plot([0.06], [1.66], "o", color="#b58900", ms=9)
    ax.annotate("body line", (0.25, 2.2), (0.55, 2.35), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7a1f1f"))
    ax.annotate("arms line", (1.0, 1.85), (1.05, 2.1), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#1f3a5f"))
    ax.annotate("crossing = the large fact", (0.06, 1.66), (-1.15, 0.35),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="#b58900"))
    ax.set_xlim(-1.3, 1.6)
    ax.set_ylim(-0.1, 2.6)
    # Right: smaller facts hung on the scaffold.
    ax = axes[1]
    ax.set_title("Smaller facts hung on the scaffold", fontsize=11)
    ax.plot([0, 0.25], [0, 2.2], color="#7a1f1f", lw=2)
    ax.plot([-1.0, 1.0], [1.55, 1.85], color="#1f3a5f", lw=2)
    ax.add_patch(Ellipse((0.28, 2.38), 0.42, 0.5, fc="#e8dcc8", ec="#333"))
    ax.plot([-1.0, -1.25], [1.55, 0.9], color="#333", lw=2)   # left forearm
    ax.plot([1.0, 1.2], [1.85, 1.2], color="#333", lw=2)      # right forearm
    ax.plot([0, -0.15], [0, -0.9], color="#333", lw=2)        # left leg
    ax.plot([0, 0.35], [0, -0.9], color="#333", lw=2)         # right leg
    ax.annotate("head", (0.28, 2.38), (0.7, 2.5), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("limbs", (1.2, 1.2), (1.15, 0.4), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("muscles last", (-1.25, 0.9), (-1.25, 0.25), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-1.5, 1.7)
    ax.set_ylim(-1.2, 2.8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig2_pelvis_femur(path):
    """Rules 14-16: pelvis basin, hip joints, femora sloping inward."""
    fig, ax = plt.subplots(figsize=(5.2, 6.0))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Pelvis + femora: wide above, close at the knees", fontsize=11)
    # Pelvic basin (schematic): sacrum wedge + two haunch bones.
    ax.add_patch(Polygon([(-0.55, 1.55), (0.55, 1.55), (0.35, 1.05),
                          (-0.35, 1.05)], closed=True, fc="#d9c7a7", ec="#333"))
    ax.add_patch(Polygon([(-0.95, 1.55), (-0.55, 1.55), (-0.35, 1.05),
                          (-0.85, 0.95)], closed=True, fc="#e8dcc8", ec="#333"))
    ax.add_patch(Polygon([(0.95, 1.55), (0.55, 1.55), (0.35, 1.05),
                          (0.85, 0.95)], closed=True, fc="#e8dcc8", ec="#333"))
    ax.annotate("sacrum (5 vertebrae)", (0, 1.3), (1.15, 1.75), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("pelvis: the bony basin", (-0.95, 1.55), (-2.15, 1.9),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    # Hip joints (acetabulum) and femora sloping inward to knees.
    for side in (-1, 1):
        ax.plot([side * 0.8], [1.0], "o", color="#7a1f1f", ms=10)
        ax.plot([side * 0.8, side * 0.18], [1.0, -0.9], color="#7a1f1f", lw=4)
        ax.plot([side * 0.18], [-0.9], "s", color="#1f3a5f", ms=9)
    ax.annotate("acetabulum\n(hip joint)", (-0.8, 1.0), (-2.2, 0.55), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("femur: longest bone", (0.55, 0.1), (1.3, 0.1), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("knees close together", (0.18, -0.9), (1.15, -1.15),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    # Tibia / fibula below the knee, foot arches.
    for side in (-1, 1):
        ax.plot([side * 0.18, side * 0.18], [-0.9, -2.0], color="#333", lw=3)
        ax.plot([side * 0.18, side * 0.45], [-2.0, -2.0], color="#333", lw=3)
    ax.annotate("tibia + fibula", (-0.18, -1.5), (-2.1, -1.7), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("foot arches", (0.45, -2.0), (1.3, -2.2), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-2.5, 2.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig3_neck_v(path):
    """Rule 25: the sterno-mastoid V and the pit of the neck."""
    fig, ax = plt.subplots(figsize=(5.2, 5.4))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("The neck: sterno-mastoid V + pit of the neck", fontsize=11)
    # Head + jaw.
    ax.add_patch(Ellipse((0, 2.35), 1.1, 1.3, fc="#e8dcc8", ec="#333"))
    ax.add_patch(Ellipse((0.05, 1.75), 0.55, 0.3, fc="#e8dcc8", ec="#333"))
    ax.annotate("mastoid process\n(behind the ear)", (0.55, 2.3), (1.35, 2.6),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    # Two sterno-mastoids: from mastoid down-inward to the breast bone.
    ax.plot([0.5, 0.12], [2.25, 0.55], color="#7a1f1f", lw=7, solid_capstyle="round")
    ax.plot([-0.5, -0.12], [2.25, 0.55], color="#7a1f1f", lw=7, solid_capstyle="round")
    ax.plot([0, 0], [0.55, 0.1], color="#7a1f1f", lw=2, ls=":")
    ax.annotate("sterno-mastoid", (0.45, 1.4), (1.5, 1.35), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    # Pit of the neck (the V hollow) and trapezius behind.
    ax.add_patch(Ellipse((0, 0.62), 0.34, 0.22, fc="#f4ead2", ec="#b58900"))
    ax.annotate("pit of the neck (V)", (0, 0.62), (-1.9, 0.35), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#b58900"))
    ax.plot([-0.55, -1.5], [2.2, 0.0], color="#1f3a5f", lw=3, alpha=0.55)
    ax.plot([0.55, 1.5], [2.2, 0.0], color="#1f3a5f", lw=3, alpha=0.55)
    ax.annotate("trapezius behind\n(the tippet)", (-1.5, 0.0), (-2.35, -0.85),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="#1f3a5f"))
    # Chest.
    ax.add_patch(Rectangle((-1.1, -1.6), 2.2, 1.6, fc="#e8dcc8", ec="#333"))
    ax.annotate("breast bone", (0, -0.8), (1.45, -1.15), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-1.9, 3.2)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig4_pronation(path):
    """Rule 36: radius crossing over ulna -- supination to pronation."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # Supination: radius and ulna parallel, palm up.
    ax = axes[0]
    ax.set_title("Supination: palm up, bones parallel", fontsize=11)
    ax.plot([0, 0], [0, 2.2], color="#1f3a5f", lw=6, solid_capstyle="round")
    ax.plot([0.45, 0.45], [0, 2.2], color="#7a1f1f", lw=6, solid_capstyle="round")
    ax.add_patch(Ellipse((0.22, 2.55), 1.0, 0.45, fc="#e8dcc8", ec="#333"))
    ax.annotate("ulna (inner)", (0, 1.1), (-1.05, 1.5), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#1f3a5f"))
    ax.annotate("radius (outer)", (0.45, 1.1), (1.25, 1.5), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7a1f1f"))
    ax.annotate("palm up", (0.22, 2.55), (0.22, 3.15), fontsize=9, ha="center")
    ax.set_xlim(-1.5, 1.6)
    ax.set_ylim(-0.3, 3.4)
    # Pronation: radius crossed over ulna, palm down (half-circle turn).
    ax = axes[1]
    ax.set_title("Pronation: palm down, radius crossed over", fontsize=11)
    ax.plot([0, 0.45], [0, 2.2], color="#1f3a5f", lw=6, solid_capstyle="round")
    ax.plot([0.45, 0], [0, 2.2], color="#7a1f1f", lw=6, solid_capstyle="round")
    ax.add_patch(Ellipse((0.22, 2.55), 1.0, 0.45, fc="#d9c7a7", ec="#333"))
    ax.annotate("radius crosses over", (0.22, 1.4), (1.35, 1.9), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7a1f1f"))
    ax.annotate("half-circle turn: 180 deg", (0.22, 2.55), (0.22, 3.15),
                fontsize=9, ha="center")
    ax.add_patch(FancyArrowPatch((1.35, 2.55), (1.35, 2.55),
                                 connectionstyle="arc3,rad=0.9",
                                 arrowstyle="-|>", mutation_scale=14,
                                 color="#b58900"))
    ax.set_xlim(-1.5, 1.9)
    ax.set_ylim(-0.3, 3.4)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig5_thigh_groups(path):
    """Rules 31-32: extensors in front, hamstrings behind, patella."""
    fig, ax = plt.subplots(figsize=(5.2, 6.0))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Thigh: extensors front, hamstrings back", fontsize=11)
    # Front view (left) and back view (right) of one thigh.
    for cx, label, front in ((-0.85, "FRONT", True), (0.85, "BACK", False)):
        ax.add_patch(Ellipse((cx, 0.2), 1.15, 3.6, fc="#e8dcc8", ec="#333"))
        ax.text(cx, 2.35, label, ha="center", fontsize=10, weight="bold")
        # Knee / patella.
        ax.plot([cx], [-1.35], "s", color="#1f3a5f", ms=12)
    ax.annotate("patella (front)", (-0.85, -1.35), (-2.45, -1.75),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate("knee, back view", (0.85, -1.35), (2.45, -1.75),
                fontsize=9, ha="left", arrowprops=dict(arrowstyle="->"))
    # Extensors: four muscles converging on the patella (front).
    for dx in (-0.3, -0.1, 0.1, 0.3):
        ax.plot([-0.85 + dx, -0.85], [1.6, -1.3], color="#7a1f1f", lw=3)
    # Sartorius diagonal across the front (drawn BEFORE the left-side
    # labels so the gold dashed line never strikes through any letter).
    ax.plot([-1.12, -0.58], [1.5, -1.2], color="#b58900", lw=2.5, ls="--")
    ax.annotate("4 extensors\n(rectus + vasti + crureus)\nstraighten the knee",
                (-0.85, 1.0), (-2.35, 1.0), fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.5),
                arrowprops=dict(arrowstyle="->", color="#7a1f1f"))
    ax.annotate("sartorius: longest muscle,\ndiagonal across the thigh",
                (-0.95, 0.4), (-2.45, -0.35), fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=1.5),
                arrowprops=dict(arrowstyle="->", color="#b58900"))
    # Hamstrings: three muscles down the back.
    for dx in (-0.3, 0.0, 0.3):
        ax.plot([0.85 + dx, 0.85 + dx * 0.4], [1.6, -1.3], color="#1f3a5f", lw=3)
    ax.annotate("3 hamstrings\n(biceps femoris +\nsemi-tendinosus +\nsemi-membranosus)\nflex the knee",
                (0.85, 1.0), (2.45, 1.0), fontsize=9, ha="left",
                arrowprops=dict(arrowstyle="->", color="#1f3a5f"))
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-2.0, 2.7)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- checks
def main():
    checks = []

    angle = crossing_scaffold(body_angle_deg=8.0, arms_angle_deg=12.0)
    checks.append(("crossing angle between body and arms lines (deg)",
                   60.0 < angle < 120.0, round(angle, 1)))

    slope = femur_slope(pelvis_half_width=0.80, knee_half_gap=0.18,
                        femur_length=1.90)
    checks.append(("femur inward slope (deg, must be > 0)", slope > 0,
                   round(slope, 2)))

    pit = neck_pit_v(half_angle_deg=14.0, length=1.7)
    checks.append(("pit-of-neck V width (units, must be > 0)", pit > 0,
                   round(pit, 2)))

    arc = pronation_arc()
    checks.append(("pronation arc is a half circle (deg)", arc == 180.0, arc))

    moment = knee_moment(extensor_force=100.0, patella_lever=0.05,
                         hamstring_force=60.0, hamstring_lever=0.04)
    checks.append(("net knee moment extends the knee (N m)", moment > 0,
                   round(moment, 2)))

    figs = {
        "ellwood_fig1_crossing_lines.png": fig1_crossing_lines,
        "ellwood_fig2_pelvis_femur.png": fig2_pelvis_femur,
        "ellwood_fig3_neck_v.png": fig3_neck_v,
        "ellwood_fig4_pronation.png": fig4_pronation,
        "ellwood_fig5_thigh_groups.png": fig5_thigh_groups,
    }
    made = []
    for name, fn in figs.items():
        path = os.path.join(HERE, name)
        fn(path)
        ok = os.path.isfile(path) and os.path.getsize(path) > 0
        made.append(ok)
        checks.append((f"figure {name} on disk and non-empty", ok,
                       os.path.getsize(path) if ok else 0))
    checks.append(("all 5 figures generated", all(made), f"{sum(made)}/5"))

    print("Studies of the Human Figure -- verification")
    print("=" * 52)
    all_ok = True
    for label, ok, value in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}: {value}")
        all_ok = all_ok and ok
    print("=" * 52)
    print("ALL CHECKS PASSED" if all_ok else "SOME CHECKS FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
