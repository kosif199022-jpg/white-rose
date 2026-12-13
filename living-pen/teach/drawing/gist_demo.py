#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gist_demo.py — companion demo for the Living Pen lesson
"Figure Drawing Principles and Techniques" (Erik M. Gist, Scribd 670342923).

Original code written from scratch for this lesson. It encodes the book's
principles as executable, checkable procedures and draws teaching figures:

  fig1  gesture lay-in — triangle envelope + the 3 basic lines + 6-step order
  fig2  stretch & pinch — bean-bag torso, plumb lines, C/S/straight lines
  fig3  structure — cross contours on cylinder / sphere / cube / cone
  fig4  values — two-value block-in, five-value range, edge types
  fig5  head — thirds / fifths, profile square, cylinder (whistle) tilt
  fig6  interlocking — sphere+cone ball-and-socket, tongue-in-groove elbow,
        towel-peg shoulder metaphor

Run:  python3 gist_demo.py
Figures are written to figures/gist_figN_*.png next to this file.
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# Rule 1: gesture — the three basic lines (C-curve, S-curve, straight)
# ---------------------------------------------------------------------------

def basic_lines(t):
    """The book's only three gesture lines, as parametric curves.

    c-curve: a single bend;  s-curve: two opposite bends;
    straight: no bend.  All run from t=0 to t=1, length 1 in x.
    """
    c = np.column_stack([t, 0.35 * np.sin(np.pi * t)])          # one hump
    s = np.column_stack([t, 0.30 * np.sin(2 * np.pi * t)])      # two humps
    straight = np.column_stack([t, np.zeros_like(t)])           # no bend
    return c, s, straight


def test_basic_lines():
    t = np.linspace(0, 1, 101)
    c, s, straight = basic_lines(t)
    # C-curve: exactly one interior extremum (single bend)
    dc = np.diff(np.sign(np.diff(c[:, 1])))
    assert int(np.sum(dc != 0)) == 1, "C-curve must bend once"
    # S-curve: exactly two interior extrema (two opposite bends)
    ds = np.diff(np.sign(np.diff(s[:, 1])))
    assert int(np.sum(ds != 0)) == 2, "S-curve must bend twice"
    # Straight: zero curvature everywhere
    assert np.allclose(straight[:, 1], 0.0), "straight line must be flat"
    # All three span the same length (gesture uses the longest lines possible)
    assert abs(c[-1, 0] - s[-1, 0]) < 1e-12 and abs(c[-1, 0] - 1.0) < 1e-12


# ---------------------------------------------------------------------------
# Rule 2: the 6-step gesture lay-in order (head -> shoulders -> ground ->
# torso/hips -> limbs -> supports).  Encoded as an ordered checklist.
# ---------------------------------------------------------------------------

GESTURE_STEPS = [
    "1 head (bloated triangle or oval) + sweep of neck",
    "2 sweep of shoulders, acromion to acromion",
    "3 find the ground: center line, pit of neck -> weight-bearing foot",
    "4 torso + hips: acromion lines down to crotch, neck-to-hip lines",
    "5 limbs: flow first (inner), then width (outer), hands/feet as shapes",
    "6 supporting elements: stool, block, pole",
]


def test_gesture_steps():
    assert len(GESTURE_STEPS) == 6, "the book's lay-in has exactly 6 steps"
    assert GESTURE_STEPS[0].startswith("1 head")
    assert GESTURE_STEPS[2].startswith("3 find the ground")
    assert GESTURE_STEPS[5].startswith("6 supporting")


# ---------------------------------------------------------------------------
# Rule 3: stretch & pinch — a bent bean bag: one side stretches, the
# opposite side pinches; never both sides at once (no "Michelin Man").
# ---------------------------------------------------------------------------

def bean_bag(bend=0.55):
    """Return (stretch_side_length, pinch_side_length) for a bean bag
    bent by `bend` (0 = straight, 1 = fully folded).  The stretched side
    is longer than the straight length, the pinched side shorter, and the
    difference grows with the bend.  The two sides are never equal while
    bent, and never both longer or both shorter than straight."""
    straight = 2.0
    stretch = straight + bend          # fabric elongates
    pinch = straight - bend            # fabric bunches up
    return stretch, pinch


def test_stretch_pinch():
    for bend in (0.2, 0.55, 0.9):
        stretch, pinch = bean_bag(bend)
        assert stretch > 2.0 > pinch, "stretch longer, pinch shorter"
        assert abs((stretch + pinch) / 2 - 2.0) < 1e-12, "midline unchanged"
    # straight bag: no stretch, no pinch
    s, p = bean_bag(0.0)
    assert s == p == 2.0


# ---------------------------------------------------------------------------
# Rule 4: structure — every form is a primitive (cylinder / sphere / cube /
# cone) with a roundness (0 = squared, 1 = round) and an orientation.
# Cross contours follow the primitive.
# ---------------------------------------------------------------------------

PRIMITIVES = ("cylinder", "sphere", "cube", "cone")


def analyse_form(primitive, roundness, tilt_deg):
    """The book's three questions for every form.  Returns a dict the
    drawing code (and the tests) can use."""
    assert primitive in PRIMITIVES, f"unknown primitive {primitive}"
    assert 0.0 <= roundness <= 1.0, "roundness in [0, 1]"
    assert -90.0 <= tilt_deg <= 90.0, "tilt in [-90, 90]"
    return {"primitive": primitive, "roundness": roundness,
            "tilt_deg": tilt_deg}


def cross_contour_ellipse(primitive, roundness):
    """Cross-contour openness: a round form shows wide ellipses, a
    squared form shows flat (nearly straight) contours."""
    if primitive in ("sphere", "cylinder"):
        return 0.15 + 0.85 * roundness   # 0.15 (flat) .. 1.0 (fully round)
    return 0.05 + 0.20 * roundness       # cubes/cones stay flatter


def test_structure():
    f = analyse_form("cylinder", 0.8, -20.0)
    assert f["primitive"] == "cylinder" and f["roundness"] == 0.8
    # rounder form -> more open cross contour
    assert cross_contour_ellipse("cylinder", 0.9) > cross_contour_ellipse("cylinder", 0.1)
    assert cross_contour_ellipse("cube", 0.9) < cross_contour_ellipse("sphere", 0.9)
    try:
        analyse_form("torus", 0.5, 0.0)
    except AssertionError:
        pass
    else:
        raise AssertionError("a torus is not one of the book's four primitives")


# ---------------------------------------------------------------------------
# Rule 5: values — the book's value rule, as an inequality.
# "The lightest light in the dark should always be darker than the
# darkest dark in the light."  Five-value range: block-in (2) -> halftone
# (3) -> darkest dark + lightest light (5).
# ---------------------------------------------------------------------------

# value scale 0 = black, 1 = white (five controlled values)
FIVE_VALUES = {
    "darkest_dark": 0.08,
    "dark": 0.30,
    "halftone": 0.55,
    "light": 0.78,
    "lightest_light": 0.95,
}


def value_rule_holds(values, light_cut):
    """light_cut is the index split: values below it are the dark side,
    values above it are the light side.  The rule: max(dark side) <
    min(light side)."""
    dark_side = [v for k, v in values.items() if k in ("darkest_dark", "dark")]
    light_side = [v for k, v in values.items() if k in ("light", "lightest_light")]
    return max(dark_side) < min(light_side)


def test_values():
    assert len(FIVE_VALUES) == 5, "controlled five-value drawing"
    vals = sorted(FIVE_VALUES.values())
    assert vals == sorted(set(vals)), "five distinct values"
    assert value_rule_holds(FIVE_VALUES, None), "value rule must hold"
    # a broken version (a shadow lighter than a lit dark) must fail the rule
    broken = dict(FIVE_VALUES, dark=0.85)
    assert not value_rule_holds(broken, None), "broken value range must fail"


# Composition (same chapter): three values — foreground / middleground /
# background — and contrast comes forward, lack of contrast recedes.
COMPOSITION_VALUES = ("foreground", "middleground", "background")


def test_composition():
    assert len(COMPOSITION_VALUES) == 3


# ---------------------------------------------------------------------------
# Rule 6: edges — four kinds; an edge is the light/dark transition.
# soft = gradual (round form), firm = in between (bony form),
# hard = sudden (angular form / cast shadow edge), lost = disappears.
# ---------------------------------------------------------------------------

EDGE_WIDTHS = {"soft": 0.30, "firm": 0.12, "hard": 0.02, "lost": 0.0}


def edge_transition(edge, x):
    """Value across an edge at position x in [-1, 1]: 0 = dark side,
    1 = light side.  Width of the transition encodes the edge kind."""
    w = EDGE_WIDTHS[edge]
    if w == 0.0:
        return np.full_like(x, 0.5)          # lost: no transition visible
    return 0.5 * (1.0 + np.tanh(x / max(w, 1e-6)))


def core_shadow_band(x, edge_pos=-0.15, width=0.2, depth=0.18):
    """Core shadow: a dark band just inside the shadow edge.  The value
    profile is the soft edge rescaled to dark 0.25 / light 0.90, plus
    reflected light that lifts the shadow away from the edge, minus a
    dip at the edge itself — so the band at the edge is the darkest
    part of the shadow, as the book describes."""
    base = 0.25 + 0.65 * edge_transition("soft", x)
    reflected = 0.15 * np.exp(-((x + 0.6) ** 2) / (2 * 0.25 ** 2))
    dip = depth * np.exp(-((x - edge_pos) ** 2) / (2 * width ** 2))
    return base + reflected - dip


def test_edges():
    x = np.linspace(-1, 1, 401)
    soft = edge_transition("soft", x)
    hard = edge_transition("hard", x)
    # hard edge changes value much faster than a soft edge
    assert np.max(np.abs(np.diff(hard))) > 5 * np.max(np.abs(np.diff(soft)))
    # every edge runs dark -> light
    for e in EDGE_WIDTHS:
        t = edge_transition(e, x)
        assert t[0] <= t[-1] or e == "lost"
    # core shadow: a dark band just inside the shadow edge, darker than
    # the shadow further in (where reflected light lifts it) and darker
    # than the plain edge profile at the same spot
    band = core_shadow_band(x)
    i_edge = int(np.argmin(np.abs(x - (-0.15))))
    i_mid = int(np.argmin(np.abs(x - (-0.6))))
    assert band[i_edge] < band[i_mid], "core shadow is a dark band at the edge"
    plain = 0.25 + 0.65 * soft
    assert band[i_edge] < plain[i_edge], "core shadow is darker than the plain edge"


# ---------------------------------------------------------------------------
# Rule 7: head — thirds vertically, fifths horizontally; profile fits a
# square; tilts read on a cylinder ("whistle"); neck sits forward, not
# centred like a lollipop.
# ---------------------------------------------------------------------------

def head_thirds(face_height):
    """Face plane hairline -> chin in perfect thirds:
    top of eye socket + ear on the top division,
    nose + bottom of ear on the bottom division."""
    return [face_height * i / 3.0 for i in (0, 1, 2, 3)]


def head_fifths(head_width):
    """Width in fifths: middle fifth = nose width, flanked by the eyes,
    flanked by the width of the head."""
    return [head_width * i / 5.0 for i in range(6)]


def profile_square(head_size):
    """Head in profile fits exactly into a perfect square."""
    return head_size, head_size


def neck_attachment(head_width):
    """Neck connects at the back of the head, on the vertical halfway of
    the profile square — NOT at the centre of the head (lollipop error).
    Returns the neck centre x as a fraction of head width from the front."""
    return 0.5 + 0.25   # back half of the square, behind the halfway line


def test_head():
    thirds = head_thirds(3.0)
    assert thirds == [0.0, 1.0, 2.0, 3.0], "three equal thirds"
    assert thirds[1] - thirds[0] == thirds[2] - thirds[1] == thirds[3] - thirds[2]
    fifths = head_fifths(5.0)
    assert fifths == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0], "five equal fifths"
    # middle fifth (nose) is one fifth of the width, eyes flank it
    assert fifths[3] - fifths[2] == 1.0
    w, h = profile_square(4.0)
    assert w == h, "profile head fits a square"
    # neck forward, not centred: attachment behind the halfway line
    assert neck_attachment(4.0) > 0.5, "neck sits toward the back, not centred"


# ---------------------------------------------------------------------------
# Rule 8: interlocking — shoulder socket ~90 degrees, scapula takes over
# after that; joints as tongue-in-groove, ball-and-socket as sphere+cone.
# ---------------------------------------------------------------------------

SHOULDER_SOCKET_DEG = 90.0


def shoulder_range(socket_deg, scapula_deg):
    """Total shoulder range = socket (~90 deg) + scapula takeover."""
    assert 0.0 <= socket_deg <= SHOULDER_SOCKET_DEG, "socket caps at ~90 deg"
    return socket_deg + scapula_deg


def test_interlocking():
    assert shoulder_range(90.0, 60.0) == 150.0
    assert shoulder_range(90.0, 0.0) == 90.0
    try:
        shoulder_range(120.0, 0.0)
    except AssertionError:
        pass
    else:
        raise AssertionError("socket cannot exceed ~90 degrees on its own")


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def fig_gesture(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Gesture — the 3 basic lines + triangle envelope + 6-step lay-in",
                 fontsize=11)
    t = np.linspace(0, 1, 101)
    c, s, straight = basic_lines(t)
    for ax, curve, name in ((axes[0], c, "C-curve"),
                            (axes[1], s, "S-curve"),
                            (axes[2], straight, "straight")):
        ax.plot(curve[:, 0], curve[:, 1], lw=2.5, color="#8a5a2b")
        ax.set_title(name)
        ax.set_xlim(-0.1, 1.1)
        ax.set_ylim(-0.5, 0.5)
        ax.set_aspect("equal")
        ax.axis("off")
    # triangle envelope over the C-curve panel
    tri = Polygon([(-0.05, -0.45), (1.05, -0.45), (0.5, 0.45)],
                  closed=True, fill=False, lw=1.5, ls="--", color="#555555")
    axes[0].add_patch(tri)
    fig.text(0.5, 0.02,
             "Triangle envelope: almost every pose fits one  •  "
             "Lay-in order: 1 head  2 shoulders  3 ground  4 torso/hips  5 limbs  6 supports  •  keep it light",
             ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0.06, 1, 0.95])
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_stretch_pinch(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    fig.suptitle("Stretch & pinch (bean bag) + plumb lines", fontsize=11)
    ax = axes[0]
    ax.set_title("bent trunk: stretch side vs pinch side")
    # bean-bag torso bent to the right: left side stretched, right pinched
    theta = np.linspace(-np.pi / 2, np.pi / 2, 100)
    ax.plot(1.6 + 0.9 * np.cos(theta), 1.2 * np.sin(theta) + 1.0,
            color="#8a5a2b", lw=2.5, label="stretch side (longer)")
    ax.plot(-0.4 + 0.45 * np.cos(theta), 0.8 * np.sin(theta) + 1.0,
            color="#2b5a8a", lw=2.5, label="pinch side (bunched)")
    ax.plot([0.6, 0.6], [2.2, 3.4], "o", color="#333333")
    ax.annotate("head", (0.6, 3.4), xytext=(1.4, 3.5))
    ax.set_xlim(-1.5, 3.2)
    ax.set_ylim(-0.2, 4.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(fontsize=8, loc="lower left")
    ax = axes[1]
    ax.set_title("plumb lines: vertical / horizontal check")
    xs = [0.0, 1.0, 2.0, 2.6]
    ys = [3.2, 2.4, 1.6, 0.0]
    ax.plot(xs, ys, "o-", color="#8a5a2b", lw=2)
    for x, y, lab in zip(xs, ys, ["pit of neck", "shoulder", "hip", "weight foot"]):
        ax.axvline(x, color="#999999", lw=0.8, ls="--")
        ax.annotate(lab, (x, y), xytext=(x + 0.08, y + 0.15), fontsize=8)
    ax.axhline(ys[0], color="#999999", lw=0.8, ls=":")
    ax.set_xlim(-0.5, 3.4)
    ax.set_ylim(-0.3, 3.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_structure(path):
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
    fig.suptitle("Structure — cross contours turn a shape into a form",
                 fontsize=11)
    for ax, prim in zip(axes, PRIMITIVES):
        ax.set_title(prim)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        if prim == "cylinder":
            ax.add_patch(Rectangle((3, 2), 4, 6, fill=False, lw=2, color="#333333"))
            for y in (3.2, 5.0, 6.8):
                ax.add_patch(Ellipse((5, y), 4, 1.1, fill=False, lw=1.2,
                                     color="#8a5a2b"))
        elif prim == "sphere":
            ax.add_patch(Ellipse((5, 5), 6, 6, fill=False, lw=2, color="#333333"))
            for y in (3.4, 5.0, 6.6):
                ax.add_patch(Ellipse((5, y), 5.2 - abs(y - 5) * 0.9, 1.0,
                                     fill=False, lw=1.2, color="#8a5a2b"))
            ax.plot([5, 5], [2, 8], color="#8a5a2b", lw=1.2)
        elif prim == "cube":
            ax.add_patch(Rectangle((2.5, 2.5), 5, 5, fill=False, lw=2, color="#333333"))
            for y in (3.5, 5.0, 6.5):
                ax.plot([2.5, 7.5], [y, y], color="#8a5a2b", lw=1.2)
            ax.plot([5, 5], [2.5, 7.5], color="#8a5a2b", lw=1.2)
        else:  # cone
            ax.add_patch(Polygon([(5, 8), (2.5, 2), (7.5, 2)], closed=True,
                                 fill=False, lw=2, color="#333333"))
            for y, w in ((3.5, 3.4), (5.0, 2.2), (6.5, 1.1)):
                ax.add_patch(Ellipse((5, y), w, 0.8, fill=False, lw=1.2,
                                     color="#8a5a2b"))
    fig.text(0.5, 0.01,
             "Ask of every form: 1) which primitive?  2) how round / squared?  3) tilted toward, away, or parallel?",
             ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0.05, 1, 0.92])
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_values(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Values — two-value block-in, five-value range, four edge kinds",
                 fontsize=11)
    ax = axes[0]
    ax.set_title("2-value block-in (posterize)")
    ax.add_patch(Rectangle((0, 0), 5, 10, color="#e8e0d0"))
    ax.add_patch(Polygon([(0, 0), (5, 0), (5, 10), (2.5, 10), (1.2, 5)],
                         closed=True, color="#3a2f24"))
    ax.text(2.5, 8.5, "LIGHT", ha="center", color="#3a2f24", fontsize=10)
    ax.text(2.5, 1.5, "DARK", ha="center", color="#e8e0d0", fontsize=10)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax = axes[1]
    ax.set_title("5 controlled values")
    names = list(FIVE_VALUES.keys())
    vals = [FIVE_VALUES[n] for n in names]
    for i, (n, v) in enumerate(zip(names, vals)):
        ax.add_patch(Rectangle((i, 0), 0.9, 1, color=str(v)))
        ax.text(i + 0.45, -0.25, n.replace("_", " "), ha="center",
                fontsize=7, rotation=35)
    ax.set_xlim(-0.2, 5)
    ax.set_ylim(-0.9, 1.2)
    ax.axis("off")
    ax.annotate("lightest light in dark\n< darkest dark in light",
                xy=(1.45, 1.05), xytext=(2.6, 1.1), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax = axes[2]
    ax.set_title("edges: soft / firm / hard / lost")
    x = np.linspace(-1, 1, 200)
    for i, e in enumerate(("soft", "firm", "hard", "lost")):
        y = edge_transition(e, x)
        ax.plot(x, y + i * 1.15, label=e, lw=2)
    ax.legend(fontsize=8)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-0.2, 4.6)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_head(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("The head — thirds / fifths, profile square, cylinder tilt",
                 fontsize=11)
    ax = axes[0]
    ax.set_title("front: thirds × fifths")
    ax.add_patch(Ellipse((2.5, 5), 4, 6.4, fill=False, lw=2, color="#333333"))
    for y in head_thirds(6.0):
        ax.plot([0.5, 4.5], [2 + y, 2 + y], color="#8a5a2b", lw=1.2, ls="--")
    for x in head_fifths(4.0):
        ax.plot([0.5 + x, 0.5 + x], [2, 8], color="#2b5a8a", lw=0.9, ls=":")
    ax.annotate("eye socket\n+ ear", (4.6, 7.0), fontsize=8)
    ax.annotate("nose + ear\nbottom", (4.6, 4.0), fontsize=8)
    ax.annotate("middle fifth\n= nose", (1.5, 1.4), fontsize=8)
    ax.set_xlim(0, 7.0)
    ax.set_ylim(0.8, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax = axes[1]
    ax.set_title("profile: fits a perfect square")
    ax.add_patch(Rectangle((1, 1), 6, 6, fill=False, lw=1.5, ls="--",
                           color="#555555"))
    ax.add_patch(Ellipse((4, 4), 4.6, 6, fill=False, lw=2, color="#333333"))
    ax.plot([1, 7], [4, 4], color="#8a5a2b", lw=1.2, ls="--")
    ax.plot([4, 4], [1, 7], color="#8a5a2b", lw=1.2, ls="--")
    ax.annotate("ear rides on the\nhorizontal halfway", (5.4, 5.2), fontsize=8)
    ax.annotate("neck: back of head,\nnot centre (no lollipop)",
                (4.2, 0.3), fontsize=8)
    ax.plot([5.2, 5.2], [1, 2.2], color="#333333", lw=3)
    ax.set_xlim(0, 9.0)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax = axes[2]
    ax.set_title("tilt: head as a cylinder (whistle)")
    for k, (tilt, label) in enumerate(((0, "level"), (18, "tilted up"),
                                       (-18, "tilted down"))):
        cx = 1.2 + k * 2.2
        th = np.linspace(0, 2 * np.pi, 100)
        ax.add_patch(Ellipse((cx, 4.5), 1.7, 5.6, angle=tilt, fill=False,
                             lw=2, color="#333333"))
        for frac in (1 / 3, 2 / 3):
            y = 4.5 + (frac - 0.5) * 5.0 * math.cos(math.radians(tilt))
            ax.add_patch(Ellipse((cx, y), 1.7, 0.55, fill=False, lw=1.1,
                                 color="#8a5a2b"))
        ax.text(cx, 1.2, label, ha="center", fontsize=8)
    ax.set_xlim(0, 7.2)
    ax.set_ylim(0.4, 7.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_interlocking(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("Interlocking forms — lock the figure together", fontsize=11)
    ax = axes[0]
    ax.set_title("ball-and-socket: sphere + cone")
    ax.add_patch(Ellipse((3, 5.5), 3.4, 3.4, fill=False, lw=2, color="#333333"))
    ax.add_patch(Polygon([(3, 4.2), (1.8, 1.2), (4.2, 1.2)], closed=True,
                         fill=False, lw=2, color="#8a5a2b"))
    ax.text(3, 8.2, "shoulder / hip", ha="center", fontsize=9)
    ax.text(3, 0.4, "sphere + cone", ha="center", fontsize=9)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax = axes[1]
    ax.set_title("elbow: tongue-in-groove")
    ax.add_patch(Rectangle((1.2, 5.2), 3.6, 2.6, fill=False, lw=2, color="#333333"))
    ax.add_patch(Polygon([(2.4, 5.2), (3.6, 5.2), (3.0, 3.6)], closed=True,
                         fill=False, lw=2, color="#8a5a2b"))
    ax.add_patch(Rectangle((2.2, 1.0), 1.6, 2.6, fill=False, lw=2, color="#333333"))
    ax.text(3, 8.6, "not two cylinders\nstuck together", ha="center", fontsize=9)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax = axes[2]
    ax.set_title("shoulder: towel on a peg")
    ax.plot([3, 3], [8.5, 5.5], color="#333333", lw=3)
    ax.plot([3, 4.6], [7.6, 7.6], color="#333333", lw=3)
    ax.add_patch(Ellipse((4.3, 6.4), 3.0, 2.4, fill=False, lw=2, color="#8a5a2b"))
    ax.text(3, 9.1, "peg = upper arm", ha="center", fontsize=9)
    ax.text(4.3, 4.6, "towel = deltoid +\npectoralis + scapula",
            ha="center", fontsize=9)
    ax.text(3, 1.6, "socket ~90°,\nthen scapula takes over",
            ha="center", fontsize=9)
    ax.set_xlim(0, 7.5)
    ax.set_ylim(0, 9.8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------

def main():
    test_basic_lines()
    test_gesture_steps()
    test_stretch_pinch()
    test_structure()
    test_values()
    test_composition()
    test_edges()
    test_head()
    test_interlocking()
    print("all principle assertions passed")

    made = []
    for name, fn in (
        ("gist_fig1_gesture.png", fig_gesture),
        ("gist_fig2_stretch_pinch.png", fig_stretch_pinch),
        ("gist_fig3_structure.png", fig_structure),
        ("gist_fig4_values.png", fig_values),
        ("gist_fig5_head.png", fig_head),
        ("gist_fig6_interlocking.png", fig_interlocking),
    ):
        path = os.path.join(OUT, name)
        fn(path)
        size = os.path.getsize(path)
        assert size > 0, f"empty figure {name}"
        print(f"wrote {path} {size} bytes")
        made.append(name)
    print("figures:", made)
    print("checks passed")


if __name__ == "__main__":
    main()
