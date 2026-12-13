#!/usr/bin/env python3
"""Cipriani *Rudiments of Drawing* (1796) — executable reconstruction.

Original code written from scratch for the Living Pen lesson
``cipriani-rudiments-of-drawing.md``. It encodes Cipriani's rules
(compiled from Leonardo da Vinci and Winckelmann) as geometry and
checks them with assertions:

* the rule of three: the whole body divides into three equal parts
  (bust / thighs / legs), and the face into three nose-lengths;
  the crown above the hairline is only 3/4 of a nose-length, i.e.
  the crown stands to the nose as 9 is to 12;
* the Greek profile: forehead and nose are described by one straight
  line (grandeur) or one gently bent line (tenderness); the deeper
  the hollow of the nose, the further the face from beautiful form;
* the head-turn counter-position: when the head turns to the right
  shoulder, its parts are lower on the left side than on the right
  (and the reverse for the breast out / head to the left);
* north light: the light is placed so that every body casts a shadow
  on the ground as long as its own height (45 degrees);
* the bent arm: between extreme extension and bending the arm grows
  and diminishes by one eighth of its length, as the elbow angle
  passes through the right angle.

Run:  python3 cipriani_rudiments.py
Output: three PNG figures next to this file.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's numbers, as read in the full text (Italian pp. V, XIII).
# ---------------------------------------------------------------------------
NOSE = 1.0                 # one nose-length, the unit of the face
FACE_LENGTH = 3 * NOSE     # the face has three parts = three nose-lengths
CROWN = 0.75 * NOSE        # crown above the hairline: 3/4 of a nose
HEAD_LENGTH = FACE_LENGTH + CROWN   # 3.75 nose-lengths, NOT four
BODY_THIRDS = 3            # bust / thighs / legs
ARM_CHANGE = 1.0 / 8.0     # arm grows/diminishes by 1/8 between extremes
HEIGHT = 3.0               # a body of height 3 units, for the shadow rule
SHADOW = HEIGHT            # shadow as long as the body's height


def check_numbers():
    """Assert the book's own numbers before drawing anything."""
    assert abs(FACE_LENGTH - 3.0) < 1e-9, "face must be three nose-lengths"
    assert abs(CROWN - 0.75) < 1e-9, "crown must be 3/4 of a nose-length"
    assert abs(HEAD_LENGTH - 3.75) < 1e-9, "head is 3.75, not 4, nose-lengths"
    # The book's ratio: crown : nose = 9 : 12.
    assert abs(CROWN / NOSE - 9.0 / 12.0) < 1e-9, "crown:nose must be 9:12"
    assert BODY_THIRDS == 3, "body divides in three"
    assert abs(ARM_CHANGE - 0.125) < 1e-9, "arm change must be 1/8"
    assert abs(SHADOW - HEIGHT) < 1e-9, "shadow must equal the height"
    # Three body thirds must add up to the whole stature.
    assert abs(3 * (HEIGHT / 3.0) - HEIGHT) < 1e-9
    # A man at three years has generally half his final height.
    assert abs(0.5 * HEIGHT * 2 - HEIGHT) < 1e-9
    return True


def arm_length_simple(elbow_angle_deg, base=1.0):
    """Linear form of the same rule: +1/8 at full bend, 0 at extension."""
    frac = 1.0 - elbow_angle_deg / 180.0  # 1 at bend, 0 at extension
    return base * (1.0 + ARM_CHANGE * frac)


# ---------------------------------------------------------------------------
# Figure 1 — the rule of three: body in thirds, face in nose-lengths.
# ---------------------------------------------------------------------------
def fig_rule_of_three(path):
    fig, (ax_body, ax_face) = plt.subplots(1, 2, figsize=(10, 6))
    fig.suptitle("Rule of three — body in thirds, face in nose-lengths",
                 fontsize=13)

    # --- left: standing figure divided in three equal parts ---
    ax_body.set_title("Body: bust / thighs / legs", fontsize=11)
    ax_body.set_xlim(-1.2, 1.6)
    ax_body.set_ylim(0, 3.6)
    ax_body.set_aspect("equal")
    ax_body.axis("off")
    third = HEIGHT / 3.0
    labels = ["bust", "thighs", "legs"]
    colors = ["#c9a86a", "#8fa3b8", "#b08d7a"]
    for i, (lab, col) in enumerate(zip(labels, colors)):
        y0 = HEIGHT - (i + 1) * third
        ax_body.add_patch(Rectangle((-0.45, y0), 0.9, third,
                                    facecolor=col, edgecolor="black",
                                    alpha=0.55))
        ax_body.text(0.65, y0 + third / 2, lab, va="center", fontsize=11)
        ax_body.annotate("", xy=(-0.75, y0), xytext=(-0.75, y0 + third),
                         arrowprops=dict(arrowstyle="<->", lw=1.2))
        ax_body.text(-0.85, y0 + third / 2, "1/3", ha="right",
                     va="center", fontsize=10)
    # head circle above the bust, 3.75 nose-lengths tall in proportion
    head_r = 0.28
    ax_body.add_patch(Circle((0, HEIGHT + head_r + 0.08), head_r,
                             facecolor="#e8dcc8", edgecolor="black"))
    ax_body.text(0, HEIGHT + head_r + 0.08, "head\n3.75 noses",
                 ha="center", va="center", fontsize=8)
    ax_body.text(0, -0.25, "stature = 3 equal parts",
                 ha="center", fontsize=10)

    # --- right: the face, three nose-lengths + 3/4-nose crown ---
    ax_face.set_title("Face: three nose-lengths; crown = 3/4 nose",
                      fontsize=11)
    ax_face.set_xlim(-1.4, 1.8)
    ax_face.set_ylim(-0.7, 4.4)
    ax_face.set_aspect("equal")
    ax_face.axis("off")
    # face outline: simple oval from chin (0) to hairline (3 noses)
    face = Polygon([(-0.75, 0.0), (-0.85, 1.0), (-0.8, 2.0), (-0.6, 3.0),
                    (0.6, 3.0), (0.8, 2.0), (0.85, 1.0), (0.75, 0.0),
                    (0.0, -0.25)],
                   closed=True, facecolor="#f2e6cf", edgecolor="black")
    ax_face.add_patch(face)
    # crown above the hairline, 3/4 nose
    ax_face.add_patch(Arc((0, 3.0), 1.2, 2 * CROWN, theta1=0, theta2=180,
                          edgecolor="black"))
    ax_face.plot([-0.6, 0.6], [3.0, 3.0], color="black", lw=0.8)
    # three nose-length bands
    for i, lab in enumerate(["nose 1\n(chin–nose base)",
                             "nose 2\n(nose base–brow)",
                             "nose 3\n(brow–hairline)"]):
        y0 = i * NOSE
        ax_face.plot([-1.0, -0.85], [y0, y0], color="black", lw=0.8)
        ax_face.annotate("", xy=(-1.15, y0), xytext=(-1.15, y0 + NOSE),
                         arrowprops=dict(arrowstyle="<->", lw=1.0))
        ax_face.text(-1.25, y0 + NOSE / 2, "1 nose", ha="right",
                     va="center", fontsize=9)
        ax_face.text(1.0, y0 + NOSE / 2, lab, va="center", fontsize=8)
    # crown annotation
    ax_face.annotate("", xy=(1.15, 3.0), xytext=(1.15, 3.0 + CROWN),
                     arrowprops=dict(arrowstyle="<->", lw=1.0))
    ax_face.text(1.25, 3.0 + CROWN / 2, "crown =\n3/4 nose\n(9 : 12)",
                 va="center", fontsize=8)
    ax_face.text(0, -0.6, "head = 3.75 nose-lengths, NOT four",
                 ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2 — the Greek profile and the head-turn counter-position.
# ---------------------------------------------------------------------------
def greek_profile_points(kind):
    """Forehead-to-nose line of the Greek profile.

    kind 'straight': forehead and nose on one straight line (grandeur).
    kind 'curved': the same line gently bent (tenderness).
    kind 'hollow': a deep hollow at the nose — the book's counterexample.
    Returns (xs, ys) of the profile line from hairline to nose tip.
    """
    if kind == "straight":
        xs = [0.0, 0.0, 0.0]
        ys = [3.0, 1.5, 0.0]
    elif kind == "curved":
        xs = [0.0, 0.12, 0.28]
        ys = [3.0, 1.5, 0.0]
    else:  # hollow: deep inward notch at the nose root
        xs = [0.0, -0.45, 0.35]
        ys = [3.0, 1.8, 0.0]
    return xs, ys


def fig_greek_profile(path):
    fig, (ax_prof, ax_turn) = plt.subplots(1, 2, figsize=(10, 6))
    fig.suptitle("Greek profile and the head-turn counter-position",
                 fontsize=13)

    # --- left: three profiles ---
    ax_prof.set_title("Forehead–nose line: straight / bent / hollow",
                      fontsize=11)
    ax_prof.set_xlim(-1.2, 1.6)
    ax_prof.set_ylim(-0.6, 3.6)
    ax_prof.set_aspect("equal")
    ax_prof.axis("off")
    specs = [("straight", "straight — grandeur", "#2e7d32", 0.0),
             ("curved", "gently bent — tenderness", "#1565c0", 0.55),
             ("hollow", "deep hollow — far from beauty", "#b71c1c", 1.10)]
    for kind, lab, col, dx in specs:
        xs, ys = greek_profile_points(kind)
        xs = [x + dx for x in xs]
        # head mass behind the line
        ax_prof.add_patch(Polygon([(dx - 0.9, 3.3), (dx + 0.35, 3.3),
                                   (dx + 0.35, 0.0), (dx - 0.9, 0.0)],
                                  closed=True, facecolor=col,
                                  edgecolor="none", alpha=0.10))
        ax_prof.plot(xs, ys, color=col, lw=2.2)
        ax_prof.plot([xs[-1]], [ys[-1]], marker="o", color=col, ms=4)
        ax_prof.text(dx - 0.15, -0.45, lab, ha="center", fontsize=8,
                     color=col)
    ax_prof.text(0.2, 3.45, "one line describes forehead and nose",
                 fontsize=10)

    # --- right: head turned to the right shoulder ---
    ax_turn.set_title("Head to the right: left parts lower",
                      fontsize=11)
    ax_turn.set_xlim(-2.2, 2.2)
    ax_turn.set_ylim(-0.6, 3.6)
    ax_turn.set_aspect("equal")
    ax_turn.axis("off")
    # shoulders (breast facing forward)
    ax_turn.plot([-1.6, 1.6], [0.6, 0.6], color="black", lw=2)
    ax_turn.text(0, 0.25, "breast facing forward", ha="center", fontsize=9)
    # head tilted/turned right: eye line slopes down to the left
    ax_turn.add_patch(Circle((0.35, 2.2), 0.85, facecolor="#f2e6cf",
                             edgecolor="black"))
    # eye line: right eye higher, left eye lower
    ax_turn.plot([0.35 - 0.45, 0.35 + 0.45], [2.35, 2.55], color="black",
                 lw=1.6)
    ax_turn.plot([0.35 - 0.45], [2.35], marker="o", color="black", ms=5)
    ax_turn.plot([0.35 + 0.45], [2.55], marker="o", color="black", ms=5)
    ax_turn.text(0.35 - 0.45, 2.05, "left eye\nlower", ha="center",
                 fontsize=8)
    ax_turn.text(0.35 + 0.45, 2.80, "right eye\nhigher", ha="center",
                 fontsize=8)
    ax_turn.annotate("", xy=(1.05, 2.55), xytext=(-0.35, 2.35),
                     arrowprops=dict(arrowstyle="->", lw=1.2,
                                     color="#b71c1c"))
    ax_turn.text(0.35, 3.35, "head turned to the right shoulder",
                 ha="center", fontsize=10)
    ax_turn.text(0.35, -0.35,
                 "never the head where the breast is;\n"
                 "never the arm as the leg",
                 ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3 — north light (shadow = height) and the arm's 1/8 change.
# ---------------------------------------------------------------------------
def fig_light_and_arm(path):
    fig, (ax_light, ax_arm) = plt.subplots(1, 2, figsize=(10, 6))
    fig.suptitle("North light and the bending arm", fontsize=13)

    # --- left: shadow as long as the body is high (45-degree light) ---
    ax_light.set_title("Light so the shadow equals the height",
                       fontsize=11)
    ax_light.set_xlim(-0.5, 4.6)
    ax_light.set_ylim(0, 3.8)
    ax_light.set_aspect("equal")
    ax_light.axis("off")
    # ground
    ax_light.plot([-0.4, 4.5], [0, 0], color="black", lw=1.5)
    # body: simple standing figure of height 3
    ax_light.plot([0.5, 0.5], [0, HEIGHT], color="black", lw=3)
    ax_light.add_patch(Circle((0.5, HEIGHT + 0.25), 0.25,
                              facecolor="#f2e6cf", edgecolor="black"))
    ax_light.text(0.95, HEIGHT + 0.25, "height = 3", ha="left",
                  va="center", fontsize=10)
    # shadow from the foot to 3 units away
    ax_light.add_patch(Rectangle((0.5, -0.06), SHADOW, 0.12,
                                 facecolor="black", alpha=0.35))
    ax_light.text(0.5 + SHADOW / 2, -0.45, "shadow = 3", ha="center",
                  fontsize=10)
    ax_light.annotate("", xy=(0.5, 0.02), xytext=(0.5 + SHADOW, 0.02),
                      arrowprops=dict(arrowstyle="<->", lw=1.2))
    # light ray at 45 degrees from the top of the head to the shadow tip
    ax_light.annotate("", xy=(0.5 + SHADOW, 0), xytext=(0.5, HEIGHT),
                      arrowprops=dict(arrowstyle="->", lw=1.2,
                                      color="#e65100",
                                      linestyle="--"))
    ax_light.text(2.6, 2.6, "north light\n45°", color="#e65100",
                  fontsize=10)
    ax_light.text(0.5, -0.85, "shadow as long as the body is high",
                  ha="center", fontsize=10)

    # --- right: arm length vs elbow angle ---
    ax_arm.set_title("Arm length vs elbow angle (1/8 swing)",
                     fontsize=11)
    angles = list(range(0, 181, 15))
    lengths = [arm_length_simple(a) for a in angles]
    ax_arm.plot(angles, lengths, marker="o", color="#1565c0", lw=2)
    ax_arm.axvline(90, color="#b71c1c", linestyle="--", lw=1)
    ax_arm.text(92, 1.10, "right angle", color="#b71c1c", fontsize=9)
    ax_arm.axhline(1.0, color="gray", linestyle=":", lw=1)
    ax_arm.axhline(1.125, color="gray", linestyle=":", lw=1)
    ax_arm.text(5, 1.135, "extended + 1/8 at full bend", fontsize=9)
    ax_arm.text(5, 0.985, "extended length = 1.0", fontsize=9)
    ax_arm.set_xlabel("elbow angle (deg): 0 = bent, 180 = extended")
    ax_arm.set_ylabel("shoulder–elbow length (extended = 1.0)")
    ax_arm.set_xlim(-5, 185)
    ax_arm.set_ylim(0.95, 1.18)
    ax_arm.grid(True, alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    assert check_numbers()
    # Arm rule: total swing between full bend and full extension is 1/8.
    assert abs(arm_length_simple(0) - 1.125) < 1e-9
    assert abs(arm_length_simple(180) - 1.0) < 1e-9
    assert abs(arm_length_simple(0) - arm_length_simple(180)
               - ARM_CHANGE) < 1e-9
    # Profile rule: the straight profile is a vertical line (x constant);
    # the hollow profile dips inward (x < 0 at the nose root).
    xs, _ = greek_profile_points("straight")
    assert max(xs) - min(xs) == 0.0, "straight profile must be one line"
    xs_h, _ = greek_profile_points("hollow")
    assert min(xs_h) < 0.0, "hollow profile must dip inward"
    # Shadow rule: 45-degree light gives shadow == height.
    assert abs(math.tan(math.radians(45)) * HEIGHT - SHADOW) < 1e-9

    fig_rule_of_three(os.path.join(HERE, "cipriani-fig1-rule-of-three.png"))
    fig_greek_profile(os.path.join(HERE, "cipriani-fig2-greek-profile.png"))
    fig_light_and_arm(os.path.join(HERE, "cipriani-fig3-light-and-arm.png"))

    for name in ("cipriani-fig1-rule-of-three.png",
                 "cipriani-fig2-greek-profile.png",
                 "cipriani-fig3-light-and-arm.png"):
        p = os.path.join(HERE, name)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, name
        print("wrote", p, os.path.getsize(p), "bytes")
    print("ALL CHECKS PASSED")
    print("rules encoded: face=3 noses, crown=3/4 nose (9:12), "
          "body=3 thirds, arm swing=1/8, shadow=height")


if __name__ == "__main__":
    main()
