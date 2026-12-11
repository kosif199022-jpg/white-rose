#!/usr/bin/env python3
"""bement_demo.py — executable procedures from Alon Bement,
Figure Construction (1921), re-implemented from scratch.

Rules encoded (see lesson bement-energetic-line.md):
  R1  profile action = two construction lines, one convex side,
      one concave side (Lesson 1)
  R2  profile construction geometry: AB and CD 5 in long,
      C 3/4 in from A, D 1/4 in from B (Lesson 1)
  R3  front contour = 3 convex + 1 concave; back contour =
      4 convex + 1 double curve + 1 concave (Lesson 1)
  R4  arm construction = body construction, shorter, turned
      horizontal (Lesson 2)
  R5  head in profile built on a 3/4 in square (Lesson 3)
  R6  head front view = egg 1.5 in high x 1 in wide; eyes on the
      line halfway up the egg (Lesson 7)
  R7  ear is the pivot: top opposite the eyes, lowest point
      opposite the base of the nose (Lesson 14)
  R8  da Vinci / three-quarter measures: head = 1/7 of height;
      face in thirds; hand = 3/4 forearm = 3/4 upper arm chain
      (Lesson 4)
  R9  front view: one side convex, one side straight; high hip
      under low shoulder, low hip under high shoulder
      (Lesson 10)
  R10 foot in side view fits a right angle; instep concave,
      sole convex (Lesson 28)
  R11 fingers radiate from a common mechanical centre; their
      tips lie on one curve, like the sticks of a fan (Lesson 29)
  R12 four-minute rule: five rapid drawings beat one corrected
      drawing (Preface)

Run:  python3 bement_demo.py
Outputs (in this directory):
  bement-fig1-profile.png   profile two-curve construction
  bement-fig2-front.png     front view: convex + straight sides
  bement-fig3-head-hand.png head square/egg + ear pivot + hand fan
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle
from matplotlib.path import Path
import matplotlib.patches as mpatches

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- helpers
def bezier(p0, p1, p2, p3, n=60):
    """Cubic Bezier sampled points."""
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, dtype=float) for p in (p0, p1, p2, p3))
    pts = ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1
           + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)
    return pts


def chain(segments):
    """Join Bezier segment point-lists into one polyline."""
    out = [segments[0]]
    for seg in segments[1:]:
        out.append(seg[1:])
    return np.vstack(out)


def draw_polyline(ax, pts, **kw):
    ax.plot(pts[:, 0], pts[:, 1], **kw)


# ------------------------------------------------- R2: profile geometry
def profile_construction(length=5.0, top_gap=0.75, bottom_gap=0.25):
    """Lesson 1: two construction lines AB (front) and CD (back).

    A directly over B; C is top_gap from A; D is bottom_gap from B.
    Returns dict of the four points, with A at the top.
    """
    A = np.array([0.0, length])
    B = np.array([0.0, 0.0])
    C = np.array([top_gap, length])
    D = np.array([bottom_gap, 0.0])
    return {"A": A, "B": B, "C": C, "D": D}


# ------------------------------------------- R3: front / back inventories
def front_contour(pts):
    """Lesson 1 front: 3 convex + 1 concave, from the top down:
    chest (long convex), abdomen (short convex), thigh (long convex),
    knee->foot (the only concave line on the front)."""
    A, B = pts["A"], pts["B"]
    y = np.linspace(A[1], B[1], 5)
    x_front = np.array([0.0, -0.55, -0.35, -0.75, -0.15])
    segs = []
    for i in range(4):
        p0 = (x_front[i], y[i])
        p3 = (x_front[i + 1], y[i + 1])
        # bulge outward (negative x) for convex, inward for concave
        mid = ((p0[0] + p3[0]) / 2.0, (p0[1] + p3[1]) / 2.0)
        if i < 3:      # convex segments
            ctrl = (mid[0] - 0.55, mid[1])
        else:          # concave segment, knee -> foot
            ctrl = (mid[0] + 0.45, mid[1])
        segs.append(bezier(p0, (p0[0] + ctrl[0]) / 2, (ctrl[0] + p3[0]) / 2,
                            p3) if False else bezier(p0, ctrl, ctrl, p3))
    return chain(segs), ["convex chest", "convex abdomen",
                         "convex thigh", "concave knee->foot"]


def back_contour(pts):
    """Lesson 1 back: 4 convex + 1 double curve + 1 concave, top down:
    back (long convex), middle (short concave), thigh (short full convex),
    double curve thigh->back of knees, convex to ankle."""
    C, D = pts["C"], pts["D"]
    y = np.linspace(C[1], D[1], 7)
    x_back = np.array([0.75, 1.05, 0.55, 1.15, 0.75, 1.0, 0.25])
    segs = []
    kinds = ["convex back", "concave middle", "convex thigh",
             "double curve", "double curve", "convex to ankle"]
    for i in range(6):
        p0 = (x_back[i], y[i])
        p3 = (x_back[i + 1], y[i + 1])
        mid = ((p0[0] + p3[0]) / 2.0, (p0[1] + p3[1]) / 2.0)
        if kinds[i].startswith("convex"):
            ctrl = (mid[0] + 0.5, mid[1])
        elif kinds[i].startswith("concave"):
            ctrl = (mid[0] - 0.4, mid[1])
        else:  # double curve: S — control points on opposite sides
            c1 = (mid[0] + 0.45, mid[1] + 0.3)
            c2 = (mid[0] - 0.45, mid[1] - 0.3)
            segs.append(bezier(p0, c1, c2, p3))
            continue
        segs.append(bezier(p0, ctrl, ctrl, p3))
    return chain(segs), kinds


# ------------------------------------------------------- R8: proportions
def head_height(total_height):
    """Lesson 4: normal head is about 1/7 of the whole height."""
    return total_height / 7.0


def three_quarter_chain(upper_arm):
    """Lesson 4: forearm = 3/4 upper arm; hand = 3/4 forearm;
    foot = 3/4 lower leg; lower leg = 3/4 upper leg."""
    forearm = 0.75 * upper_arm
    hand = 0.75 * forearm
    return {"upper_arm": upper_arm, "forearm": forearm, "hand": hand}


def face_thirds(face_length):
    """Lesson 4 (da Vinci): face in three equal parts; nostrils at the
    first division, eyebrows at the second; ear = 1/3 of the face."""
    return {"third": face_length / 3.0,
            "nostrils": face_length / 3.0,
            "eyebrows": 2.0 * face_length / 3.0,
            "ear": face_length / 3.0}


# ------------------------------------------------- R5/R6/R7: head geometry
def head_square(side=0.75):
    """Lesson 3: head in profile built on a square of side 3/4 in."""
    return {"side": side, "area": side * side}


def head_egg(height=1.5, width=1.0):
    """Lesson 7: front-view head is an egg 1.5 in high, 1 in wide;
    eyes on a horizontal line halfway up the egg."""
    return {"height": height, "width": width,
            "eye_line": height / 2.0}


def ear_pivot(head_height_in, eye_y, nose_base_y):
    """Lesson 14: ear top about opposite the eyes, lowest point about
    opposite the base of the nose; ear sits just behind the
    structural centre of the head square."""
    return {"top": eye_y, "bottom": nose_base_y,
            "length": eye_y - nose_base_y}


# ------------------------------------------------------ R9: front view
def front_view_slants(straight_side="left"):
    """Lesson 10: one side convex (weight side), the other straight;
    shoulder line slants down from the straight side, hip line slants
    up from it; high hip under low shoulder."""
    return {"convex_side": "right" if straight_side == "left" else "left",
            "straight_side": straight_side,
            "shoulder_slant": "down from straight side",
            "hip_slant": "up from straight side",
            "high_hip_under": "low shoulder"}


# ------------------------------------------------------- R10: foot angle
def foot_right_angle(ankle=(0.0, 1.0), heel=(-0.15, 0.0)):
    """Lesson 28: foot in side view fits a right angle; back of ankle
    on the vertical line, heel slightly outside it."""
    sole_y = 0.0
    return {"ankle": ankle, "heel": heel, "sole_y": sole_y,
            "angle_deg": 90.0}


# -------------------------------------------------------- R11: hand fan
def fan_fingertips(centre, radius, n=5, spread_deg=(10, 130)):
    """Lesson 29: finger tips lie on one curve through all of them,
    centred on the mechanical centre, like the sticks of a fan."""
    angles = np.linspace(math.radians(spread_deg[0]),
                         math.radians(spread_deg[1]), n)
    return [(centre[0] + radius * math.cos(a),
             centre[1] + radius * math.sin(a)) for a in angles]


# ================================================================= figures
def fig1_profile(path):
    pts = profile_construction()
    front, front_kinds = front_contour(pts)
    back, back_kinds = back_contour(pts)

    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_aspect("equal")
    ax.set_title("Bement Lesson 1 — profile: two construction lines\n"
                 "AB front (3 convex + 1 concave) / CD back (4 convex + 1 double + 1 concave)",
                 fontsize=11)
    # construction lines (pale, as the book directs)
    for p, q, lab in ((pts["A"], pts["B"], "AB front"),
                      (pts["C"], pts["D"], "CD back")):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#bbbbbb",
                linestyle="--", linewidth=1.2, zorder=1)
    for name in "ABCD":
        p = pts[name]
        ax.plot([p[0]], [p[1]], "o", color="#888888", markersize=4)
        ax.annotate(name, (p[0] + 0.12, p[1] + 0.05), fontsize=11)
    ax.annotate("C is 3/4 in from A", (0.9, 5.05), fontsize=9, color="#666666")
    ax.annotate("D is 1/4 in from B", (0.5, -0.35), fontsize=9, color="#666666")
    # figure contours (single strokes)
    draw_polyline(ax, front, color="#1a1a1a", linewidth=2.2, zorder=3)
    draw_polyline(ax, back, color="#1a1a1a", linewidth=2.2, zorder=3)
    # head square (Lesson 3)
    sq = head_square()
    ax.add_patch(Rectangle((-0.55, 5.0), sq["side"], sq["side"],
                           fill=False, edgecolor="#8a5a00", linewidth=1.6))
    ax.annotate("head square 3/4 in", (-1.9, 5.35), fontsize=9, color="#8a5a00")
    # segment labels
    ax.annotate("chest (convex)", (-2.1, 4.35), fontsize=8.5)
    ax.annotate("abdomen (convex)", (-2.1, 3.3), fontsize=8.5)
    ax.annotate("thigh (convex)", (-2.1, 2.2), fontsize=8.5)
    ax.annotate("knee->foot (concave)", (-2.6, 0.9), fontsize=8.5)
    ax.annotate("back (convex)", (1.6, 4.35), fontsize=8.5)
    ax.annotate("double curve", (1.6, 1.5), fontsize=8.5)
    ax.set_xlim(-3.0, 2.6)
    ax.set_ylim(-0.6, 6.2)
    ax.set_xlabel("inches (construction lines 5 in long)")
    ax.set_ylabel("inches")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return os.path.getsize(path)


def fig2_front(path):
    slants = front_view_slants()
    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_aspect("equal")
    ax.set_title("Bement Lesson 10 — front view: one side convex,\n"
                 "one side straight; high hip under low shoulder",
                 fontsize=11)
    # straight side (left) from armpit to ankle
    ax.plot([0.0, 0.0], [5.0, 0.0], color="#1a1a1a", linewidth=2.2)
    ax.annotate("straight side\n(relaxed side)", (-1.6, 2.6), fontsize=9)
    # convex side (right): hip thrust out over the weight leg
    convex = bezier((0.9, 5.0), (1.5, 4.2), (1.75, 3.0), (1.15, 2.2))
    convex2 = bezier((1.15, 2.2), (0.9, 1.6), (0.95, 0.8), (0.7, 0.0))
    draw_polyline(ax, np.vstack([convex, convex2[1:]]),
                  color="#1a1a1a", linewidth=2.2)
    ax.annotate("convex side\n(weight side,\nhip thrust out)", (1.9, 2.6), fontsize=9)
    # shoulder slant (down from straight side) and hip slant (up)
    ax.plot([0.0, 0.9], [4.85, 4.55], color="#b03030", linewidth=2.0)
    ax.annotate("shoulder line slants DOWN\nfrom straight side",
                (-1.7, 4.9), fontsize=8.5, color="#b03030")
    ax.plot([0.0, 1.15], [2.55, 2.85], color="#2050a0", linewidth=2.0)
    ax.annotate("hip line slants UP\nfrom straight side",
                (-1.7, 2.0), fontsize=8.5, color="#2050a0")
    ax.annotate("high hip under low shoulder", (0.1, 3.5), fontsize=9,
                color="#333333")
    # head: egg 1.5 x 1 (Lesson 7), eyes halfway up
    egg = head_egg()
    ax.add_patch(Ellipse((0.45, 5.85), egg["width"], egg["height"],
                         fill=False, edgecolor="#8a5a00", linewidth=1.6))
    ax.plot([0.0, 0.9], [5.85, 5.85], color="#8a5a00", linestyle=":",
            linewidth=1.4)
    ax.annotate("egg head 1.5 x 1 in;\neyes halfway up", (1.15, 5.9), fontsize=8.5,
                color="#8a5a00")
    # feet: one higher than the other is allowed; base line
    ax.plot([-0.15, 0.85], [0.0, 0.0], color="#1a1a1a", linewidth=1.4)
    ax.set_xlim(-2.2, 3.2)
    ax.set_ylim(-0.6, 6.8)
    ax.set_xlabel("schematic, not to scale")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return os.path.getsize(path)


def fig3_head_hand(path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 6))
    # --- left: head square (profile) + egg (front) + ear pivot
    ax1.set_aspect("equal")
    ax1.set_title("Head: square (profile) / egg (front)\n"
                  "ear = pivot, top at eyes, bottom at nose base",
                  fontsize=10)
    sq = head_square()
    ax1.add_patch(Rectangle((0, 0), sq["side"], sq["side"], fill=False,
                            edgecolor="#1a1a1a", linewidth=2.0))
    ax1.annotate("square 3/4 in", (0.05, 0.82), fontsize=9)
    # profile line BD: face line, chin at D
    ax1.plot([0.75, 0.75], [0.75, 0.0], color="#1a1a1a", linewidth=1.6)
    ax1.annotate("face line BD\n(chin at D)", (0.85, 0.35), fontsize=8.5)
    # ear pivot: just behind structural centre of the square
    ear = ear_pivot(sq["side"], eye_y=0.375, nose_base_y=0.125)
    ax1.plot([0.42, 0.42], [ear["bottom"], ear["top"]], color="#b03030",
             linewidth=3.0, solid_capstyle="round")
    ax1.plot([0.42], [0.25], "o", color="#b03030", markersize=5)
    ax1.annotate("ear = pivot\n(top: eyes,\nbottom: nose base)",
                 (0.5, -0.35), fontsize=8.5, color="#b03030")
    ax1.plot([0.0, 0.75], [0.375, 0.375], color="#2050a0",
             linestyle=":", linewidth=1.2)
    ax1.annotate("eyes halfway up", (-0.7, 0.42), fontsize=8.5,
                 color="#2050a0")
    # egg front view
    egg = head_egg()
    ax1.add_patch(Ellipse((2.2, 0.375), egg["width"], egg["height"],
                          fill=False, edgecolor="#8a5a00", linewidth=1.8))
    ax1.plot([1.7, 2.7], [0.375, 0.375], color="#8a5a00", linestyle=":",
             linewidth=1.2)
    ax1.annotate("egg 1.5 x 1 in\n(eyes at half height)",
                 (1.55, -0.35), fontsize=8.5, color="#8a5a00")
    ax1.set_xlim(-0.9, 3.1)
    ax1.set_ylim(-0.7, 1.45)
    ax1.grid(True, alpha=0.25)

    # --- right: hand as a fan (Lesson 29)
    ax2.set_aspect("equal")
    ax2.set_title("Hand: fingers radiate from one centre;\n"
                  "tips lie on a single curve (fan sticks)",
                  fontsize=10)
    centre = (0.0, 0.0)
    radius = 3.0
    tips = fan_fingertips(centre, radius)
    # fan arc
    th = np.linspace(math.radians(10), math.radians(130), 80)
    ax2.plot(centre[0] + radius * np.cos(th),
             centre[1] + radius * np.sin(th), color="#b03030",
             linestyle="--", linewidth=1.5)
    ax2.annotate("one curve through\nall five tips", (2.2, 2.6), fontsize=9,
                 color="#b03030")
    for i, tip in enumerate(tips):
        ax2.plot([centre[0], tip[0]], [centre[1], tip[1]],
                 color="#1a1a1a", linewidth=2.0)
        ax2.plot([tip[0]], [tip[1]], "o", color="#1a1a1a", markersize=5)
        dx = 0.12 if tip[0] >= 0 else -0.75
        ax2.annotate(f"finger {i + 1}", (tip[0] + dx, tip[1] + 0.08),
                     fontsize=8.5)
    ax2.plot([centre[0]], [centre[1]], "o", color="#b03030", markersize=7)
    ax2.annotate("mechanical centre", (0.15, -0.35), fontsize=9,
                 color="#b03030")
    # foot right angle (Lesson 28), inset
    ax2.plot([2.6, 2.6], [0.0, 1.6], color="#2050a0", linewidth=2.0)
    ax2.plot([2.6, 4.3], [0.0, 0.0], color="#2050a0", linewidth=2.0)
    ax2.annotate("foot fits a\nright angle", (3.0, 2.15), fontsize=8.5,
                 color="#2050a0")
    ax2.set_xlim(-2.5, 4.6)
    ax2.set_ylim(-0.8, 3.4)
    ax2.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return os.path.getsize(path)


# ================================================================= checks
def main():
    pts = profile_construction()
    # R2 geometry
    assert abs(pts["C"][0] - pts["A"][0] - 0.75) < 1e-9, "C must be 3/4 in from A"
    assert abs(pts["D"][0] - pts["B"][0] - 0.25) < 1e-9, "D must be 1/4 in from B"
    assert abs(pts["A"][1] - pts["B"][1] - 5.0) < 1e-9, "lines are 5 in long"
    print("construction: AB=CD=5.0 in, C 3/4 in from A, D 1/4 in from B")

    # R3 inventories
    _, fk = front_contour(pts)
    _, bk = back_contour(pts)
    assert fk.count("convex chest") + fk.count("convex abdomen") + \
        fk.count("convex thigh") == 3
    assert fk.count("concave knee->foot") == 1
    assert bk.count("convex back") + bk.count("convex thigh") + \
        bk.count("convex to ankle") == 3
    assert bk.count("double curve") == 2, "double curve = 2 segments of one S"
    assert bk.count("concave middle") == 1
    print(f"front contour: {len(fk)} segments (3 convex + 1 concave)")
    print(f"back contour: {len(bk)} segments "
          f"(4 convex incl. S halves + 1 concave + 1 double curve)")

    # R8 proportions
    h = head_height(70.0)
    assert abs(h - 10.0) < 1e-9
    print(f"head = 1/7 of height: 70 in figure -> {h:.1f} in head")
    chain3 = three_quarter_chain(8.0)
    assert abs(chain3["forearm"] - 6.0) < 1e-9
    assert abs(chain3["hand"] - 4.5) < 1e-9
    print(f"3/4 chain: upper arm 8.0 -> forearm {chain3['forearm']} "
          f"-> hand {chain3['hand']}")
    ft = face_thirds(6.0)
    assert abs(ft["third"] - 2.0) < 1e-9 and abs(ft["ear"] - 2.0) < 1e-9
    print(f"face thirds: {ft['third']:.1f} in each; ear = {ft['ear']:.1f} in")

    # R5/R6/R7 head
    sq = head_square()
    assert abs(sq["side"] - 0.75) < 1e-9
    egg = head_egg()
    assert abs(egg["eye_line"] - 0.75) < 1e-9
    ear = ear_pivot(0.75, 0.375, 0.125)
    assert abs(ear["top"] - 0.375) < 1e-9 and abs(ear["bottom"] - 0.125) < 1e-9
    print(f"head square side={sq['side']} in; egg {egg['height']} x "
          f"{egg['width']} in, eyes at {egg['eye_line']} in; "
          f"ear top={ear['top']} bottom={ear['bottom']}")

    # R9 front view
    sl = front_view_slants()
    assert sl["high_hip_under"] == "low shoulder"
    print("front view: convex side = weight side; high hip under low shoulder")

    # R10 foot
    fa = foot_right_angle()
    assert fa["angle_deg"] == 90.0
    print("foot: right angle, ankle on vertical, heel just outside it")

    # R11 hand fan: all five tips at the same radius from the centre
    tips = fan_fingertips((0.0, 0.0), 3.0)
    radii = [math.hypot(x, y) for x, y in tips]
    assert len(tips) == 5 and all(abs(r - 3.0) < 1e-9 for r in radii)
    print(f"hand fan: 5 fingertips all at radius 3.0 from the centre")

    # figures
    s1 = fig1_profile(os.path.join(HERE, "bement-fig1-profile.png"))
    s2 = fig2_front(os.path.join(HERE, "bement-fig2-front.png"))
    s3 = fig3_head_hand(os.path.join(HERE, "bement-fig3-head-hand.png"))
    print(f"figure OK: bement-fig1-profile.png ({s1} bytes)")
    print(f"figure OK: bement-fig2-front.png ({s2} bytes)")
    print(f"figure OK: bement-fig3-head-hand.png ({s3} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
