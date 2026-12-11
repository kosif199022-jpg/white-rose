#!/usr/bin/env python3
"""Vilppu Drawing Manual -- executable demo of the extracted rules.

Original code written from scratch for this lesson (Living Pen teaching
program). It encodes Vilppu's procedures as geometry, checks them with
assertions, and draws three figures. No text or image from the book is
copied; the figures are programmatic reconstructions of the procedures.

Run:  python3 vilppu_demo.py
Figures are written next to this file.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- rules
# Rule: gesture is 4 steps (head oval -> spine line -> legs -> arms),
# done in at most 30 s, average 10-15 s.
GESTURE_STEPS = ["head oval + axis", "neck/spine line to hips",
                 "legs", "arms + hands"]
GESTURE_MAX_SECONDS = 30
GESTURE_AVG_SECONDS = (10, 15)

# Rule: proportions -- male 7.75 heads, female 7.5 heads; ideal 8 (Michelangelo),
# Richter 7.5; cartoon children 3 heads; fashion/superheroes 10 heads.
PROPORTIONS = {"male": 7.75, "female": 7.5, "michelangelo_ideal": 8.0,
               "richter": 7.5, "cartoon_child": 3.0, "fashion_hero": 10.0}

# Rule: modeling tone -- what faces you is in light, what turns away is
# in tone; value depends on the angle of the plane to the viewer, not on
# distance. value = 1 - |angle|/90 for a plane turned 0..90 deg away.
def modeling_value(plane_angle_deg):
    """Lightness 1.0 (facing viewer) -> 0.0 (turned 90 deg away)."""
    a = abs(plane_angle_deg)
    assert 0.0 <= a <= 90.0, "plane angle must be 0..90 deg"
    return 1.0 - a / 90.0

# Rule: atmospheric perspective -- contrast and detail fall as distance
# grows; nearer forms: darks darker, lights lighter.
def atmospheric_contrast(distance, base_contrast=1.0, k=0.12):
    """Contrast at a given distance (arbitrary depth units)."""
    assert distance >= 0
    return base_contrast / (1.0 + k * distance)

# Rule: cylinder -- two ellipses joined by straight lines; each ellipse
# is at right angles to the cylinder axis.
def cylinder_ends(axis_angle_deg, length, radius):
    """Return (start, end, ellipse_angle): ellipses perpendicular to axis."""
    a = math.radians(axis_angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    start = (0.0, 0.0)
    end = (length * dx, length * dy)
    ellipse_angle = axis_angle_deg + 90.0  # right angle to the axis
    return start, end, ellipse_angle, radius

# Rule: pinch/stretch (accordion) -- one side compresses, the other
# stretches by the same amount.
def accordion(bend_deg, half_width=1.0):
    """Return (compressed_side, stretched_side) widths for a bend."""
    s = math.sin(math.radians(bend_deg)) * half_width * 0.5
    return half_width - s, half_width + s

# Rule: elbow -- three points (ulna tip + two epicondyles) make a straight
# line when the arm is straight; the ulna tip drops when the arm bends.
def elbow_points(bend_deg):
    """Three joint points; collinear at 0 deg, ulna tip drops with bend."""
    drop = math.sin(math.radians(bend_deg)) * 0.6
    return {"ulna_tip": (0.0, -drop), "epicondyle_1": (-0.5, 0.0),
            "epicondyle_2": (0.5, 0.0)}

# Rule: head is the measuring unit; measuring needs a straight arm so the
# hand-to-eye distance never changes.
def measure_in_heads(total_height, head_height):
    assert head_height > 0
    return total_height / head_height

# ---------------------------------------------------------------- checks
def run_checks():
    assert len(GESTURE_STEPS) == 4, "gesture has exactly 4 steps"
    assert GESTURE_MAX_SECONDS == 30
    assert GESTURE_AVG_SECONDS == (10, 15)
    assert PROPORTIONS["male"] == 7.75 and PROPORTIONS["female"] == 7.5
    assert PROPORTIONS["michelangelo_ideal"] == 8.0
    assert PROPORTIONS["cartoon_child"] == 3.0
    assert PROPORTIONS["fashion_hero"] == 10.0
    # modeling tone: facing viewer is lightest, 90 deg away is darkest
    assert modeling_value(0) == 1.0
    assert modeling_value(90) == 0.0
    assert modeling_value(30) > modeling_value(60) > modeling_value(75)
    # atmospheric perspective: contrast strictly decreases with distance
    cs = [atmospheric_contrast(d) for d in (0, 1, 2, 5, 10)]
    assert all(b < a for a, b in zip(cs, cs[1:])), cs
    assert atmospheric_contrast(0) == 1.0
    # cylinder: ellipse angle is axis + 90 deg
    s, e, ea, r = cylinder_ends(35, 4.0, 0.8)
    assert ea == 125.0
    assert math.isclose(math.hypot(e[0] - s[0], e[1] - s[1]), 4.0)
    # accordion: compression + stretch conserve total width
    c, st = accordion(20)
    assert math.isclose(c + st, 2.0) and c < 1.0 < st
    # elbow: straight at 0 deg, ulna drops when bent
    p0 = elbow_points(0)
    assert p0["ulna_tip"][1] == 0.0
    assert elbow_points(45)["ulna_tip"][1] < 0.0
    # head-unit measuring
    assert math.isclose(measure_in_heads(7.75, 1.0), 7.75)
    assert math.isclose(measure_in_heads(15.0, 2.0), 7.5)
    print("gesture steps:", len(GESTURE_STEPS),
          "max", GESTURE_MAX_SECONDS, "s avg", GESTURE_AVG_SECONDS)
    print("proportions (heads): male", PROPORTIONS["male"],
          "female", PROPORTIONS["female"],
          "ideal", PROPORTIONS["michelangelo_ideal"])
    print("modeling tone: 0deg=%.2f 30deg=%.2f 60deg=%.2f 90deg=%.2f"
          % tuple(modeling_value(a) for a in (0, 30, 60, 90)))
    print("atmospheric contrast d=0..10:",
          [round(c, 3) for c in cs])
    print("cylinder: axis 35deg, ellipse angle", ea, "length 4.0")
    print("accordion 20deg: compressed=%.3f stretched=%.3f" % (c, st))
    print("elbow: straight ulna y=0.0, bent 45deg ulna y=%.3f"
          % elbow_points(45)["ulna_tip"][1])
    print("checks passed")

# ---------------------------------------------------------------- figures
def fig_gesture(path):
    """Fig 1: the four gesture steps, left to right."""
    fig, axes = plt.subplots(1, 4, figsize=(12, 4))
    fig.suptitle("Vilppu gesture: 4 steps, max 30 s (avg 10-15 s)")
    # step 1: head oval + axis + dot
    ax = axes[0]
    ax.add_patch(Ellipse((0.5, 0.7), 0.34, 0.44, angle=18,
                         fill=False, lw=2))
    ax.plot([0.5, 0.62], [0.5, 0.9], "k--", lw=1)
    ax.plot([0.56], [0.92], "ko", ms=4)  # dot: head tilting toward viewer
    ax.add_patch(Ellipse((0.5, 0.72), 0.22, 0.07, angle=18,
                         fill=False, lw=1))
    ax.set_title("1 head oval + axis")
    # step 2: spine line head -> hips
    ax = axes[1]
    ax.add_patch(Ellipse((0.5, 0.82), 0.24, 0.3, angle=12,
                         fill=False, lw=2))
    xs = [0.5, 0.46, 0.44, 0.5, 0.56]
    ys = [0.78, 0.6, 0.42, 0.28, 0.14]
    ax.plot(xs, ys, "k-", lw=2)
    ax.set_title("2 spine line to hips")
    # step 3: legs
    ax = axes[2]
    ax.add_patch(Ellipse((0.5, 0.82), 0.24, 0.3, angle=12,
                         fill=False, lw=2))
    ax.plot(xs, ys, "k-", lw=2)
    ax.plot([0.56, 0.42, 0.38], [0.14, 0.05, 0.0], "k-", lw=2)
    ax.plot([0.56, 0.68, 0.74], [0.14, 0.06, 0.0], "k-", lw=2)
    ax.set_title("3 legs")
    # step 4: arms
    ax = axes[3]
    ax.add_patch(Ellipse((0.5, 0.82), 0.24, 0.3, angle=12,
                         fill=False, lw=2))
    ax.plot(xs, ys, "k-", lw=2)
    ax.plot([0.56, 0.42, 0.38], [0.14, 0.05, 0.0], "k-", lw=2)
    ax.plot([0.56, 0.68, 0.74], [0.14, 0.06, 0.0], "k-", lw=2)
    ax.plot([0.47, 0.28, 0.18], [0.55, 0.45, 0.5], "k-", lw=2)
    ax.plot([0.47, 0.66, 0.78], [0.55, 0.62, 0.55], "k-", lw=2)
    ax.set_title("4 arms + hands")
    for ax in axes:
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)

def fig_forms(path):
    """Fig 2: sphere overlap, tumbling box, cylinder (axis + ellipses)."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Vilppu tools: sphere, box, cylinder")
    ax = axes[0]
    ax.add_patch(Circle((0.42, 0.55), 0.28, fill=False, lw=2))
    ax.add_patch(Circle((0.62, 0.45), 0.28, fill=False, lw=2))
    ax.annotate("overlap:\nwhich line wins\nsets depth", (0.62, 0.85),
                ha="center", fontsize=9)
    ax.set_title("spheres: overlap = space")
    ax = axes[1]
    # a box in 3/4 view: front face + receding edges
    front = [(0.3, 0.3), (0.62, 0.3), (0.62, 0.62), (0.3, 0.62)]
    back = [(0.42, 0.42), (0.74, 0.42), (0.74, 0.74), (0.42, 0.74)]
    ax.add_patch(Polygon(front, closed=True, fill=False, lw=2))
    ax.add_patch(Polygon(back, closed=True, fill=False, lw=1.5))
    for f, b in zip(front, back):
        ax.plot([f[0], b[0]], [f[1], b[1]], "k-", lw=1)
    ax.set_title("box: right-angle corners,\nforeshortened sides")
    ax = axes[2]
    s, e, ea, r = cylinder_ends(30, 0.55, 0.16)
    cx, cy = 0.5, 0.5
    dx, dy = math.cos(math.radians(30)), math.sin(math.radians(30))
    px, py = -dy, dx  # perpendicular
    ax.plot([cx - 0.28 * dx, cx + 0.28 * dx],
            [cy - 0.28 * dy, cy + 0.28 * dy], "k--", lw=1)
    ax.add_patch(Ellipse((cx - 0.28 * dx, cy - 0.28 * dy), 0.16, 0.32,
                         angle=ea, fill=False, lw=2))
    ax.add_patch(Ellipse((cx + 0.28 * dx, cy + 0.28 * dy), 0.16, 0.32,
                         angle=ea, fill=False, lw=2))
    ax.plot([cx - 0.28 * dx + px * 0.08, cx + 0.28 * dx + px * 0.08],
            [cy - 0.28 * dy + py * 0.08, cy + 0.28 * dy + py * 0.08],
            "k-", lw=2)
    ax.plot([cx - 0.28 * dx - px * 0.08, cx + 0.28 * dx - px * 0.08],
            [cy - 0.28 * dy - py * 0.08, cy + 0.28 * dy - py * 0.08],
            "k-", lw=2)
    ax.set_title("cylinder: axis + ellipses\nat right angles to it")
    for ax in axes:
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)

def fig_proportions_tone(path):
    """Fig 3: 7.75-head male figure + modeling-tone scale + atmosphere."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    fig.suptitle("Vilppu: proportions (head unit) + modeling tone + atmosphere")
    ax = axes[0]
    heads = PROPORTIONS["male"]
    total = heads
    y = total
    # head oval + 7.75 head divisions
    ax.add_patch(Ellipse((0.575, total - 0.5), 0.62, 0.95, fill=False, lw=2))
    for i in range(int(heads) + 1):
        ax.plot([0.2, 0.95], [total - i, total - i], "k:", lw=0.7)
    ax.plot([0.575, 0.575], [total - 1, 0.1], "k-", lw=1.5)  # center line
    ax.plot([0.575, 0.49], [total - 1, total - 2.2], "k-", lw=1.5)
    ax.plot([0.575, 0.66], [total - 1, total - 2.2], "k-", lw=1.5)
    ax.plot([0.49, 0.45], [total - 2.2, 0.1], "k-", lw=1.5)
    ax.plot([0.66, 0.70], [total - 2.2, 0.1], "k-", lw=1.5)
    ax.annotate("7.75 heads\n(male)", (0.98, total / 2), fontsize=9)
    ax.set_title("proportions: head unit")
    ax.set_xlim(0, 1.15); ax.set_ylim(0, total + 0.3)
    ax.set_aspect("equal"); ax.axis("off")
    ax = axes[1]
    # modeling tone: five planes turned 0..90 deg, value = 1 - angle/90
    for i, ang in enumerate([0, 22.5, 45, 67.5, 90]):
        v = modeling_value(ang)
        ax.add_patch(Rectangle((0.1 + i * 0.18, 0.3), 0.15, 0.5,
                               facecolor=str(v), edgecolor="black"))
        ax.text(0.175 + i * 0.18, 0.2, "%d deg" % ang, ha="center",
                fontsize=8)
    ax.set_title("modeling tone:\nfaces you = light,\nturns away = tone")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax = axes[2]
    # atmospheric perspective: same sphere, contrast falling with depth
    for i, d in enumerate([0, 2, 5, 10]):
        c = atmospheric_contrast(d)
        shade = 0.5 + 0.5 * (1 - c)  # nearer = darker darks
        ax.add_patch(Circle((0.2 + i * 0.2, 0.6), 0.08, facecolor=str(shade),
                            edgecolor="black", lw=1 + 2 * c))
        ax.text(0.2 + i * 0.2, 0.42, "d=%d\nc=%.2f" % (d, c),
                ha="center", fontsize=8)
    ax.set_title("atmosphere: nearer =\nsharper, more contrast")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)

def main():
    run_checks()
    figs = []
    for name, fn in [("vilppu-fig1-gesture.png", fig_gesture),
                     ("vilppu-fig2-forms.png", fig_forms),
                     ("vilppu-fig3-proportions-tone.png",
                      fig_proportions_tone)]:
        p = os.path.join(HERE, name)
        fn(p)
        size = os.path.getsize(p)
        assert size > 5000, (name, size)
        print("figure OK: %s (%d bytes)" % (name, size))
        figs.append(p)
    print("checks passed")

if __name__ == "__main__":
    main()
