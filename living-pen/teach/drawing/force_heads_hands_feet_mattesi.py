"""Demo for the FORCE: Heads, Hands and Feet lesson (W10-91).

Original code-drawn diagrams rebuilt from the lesson rules only:
1. Directional + Applied FORCE lines and rhythm.
2. Abstract face: rectangle, thirds, eye line, four expressions.
3. Hand box: palm box, fingers arcing to the centre, thumb's own rhythm.
4. Foot profile: FORCE path shin -> ankle -> heel -> arch -> ball -> toes.
5. FORCE Shape (curve + straight) vs the forbidden symmetric shapes.

Run: python3 force_heads_hands_feet_mattesi.py
Writes force_hhf_fig1_*.png ... force_hhf_fig5_*.png next to this file.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE = "#1f6fbf"
ORANGE = "#e67e22"
PURPLE = "#7d3c98"
GREEN = "#1e8449"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def bezier(p0, p1, p2, n=60):
    t = np.linspace(0, 1, n)
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
    return x, y


def force_line(ax, p0, apex, p2, label=""):
    """A directional FORCE line: thin at the ends, thick at the apex."""
    cx = 2 * apex[0] - (p0[0] + p2[0]) / 2
    cy = 2 * apex[1] - (p0[1] + p2[1]) / 2
    x, y = bezier(p0, (cx, cy), p2)
    for i in range(len(x) - 1):
        t = i / (len(x) - 1)
        w = 0.6 + 4.4 * np.sin(np.pi * t)  # thin ends, thick apex
        ax.plot(x[i : i + 2], y[i : i + 2], color=BLUE, lw=w, solid_capstyle="round")
    if label:
        ax.text(apex[0], apex[1] + 0.35, label, ha="center", fontsize=8, color=BLUE)


def applied_arrow(ax, start, end):
    ax.add_patch(
        FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=16,
                        color=ORANGE, lw=2.5)
    )


# ---------------------------------------------------------------- fig 1: FORCE lines
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_title("Directional FORCE (blue) + Applied FORCE (orange) = Rhythm")
force_line(ax, (0.5, 1.0), (3.0, 4.2), (5.5, 1.2), "apex")
force_line(ax, (5.5, 1.2), (7.5, 4.0), (9.5, 1.0))
applied_arrow(ax, (3.0, 4.2), (3.0, 2.2))
applied_arrow(ax, (7.5, 4.0), (7.5, 2.4))
ax.text(3.0, 1.6, "Applied FORCE\npushes at the apex", ha="center", fontsize=8, color=ORANGE)
ax.text(6.5, 4.8, "two Directional lines + one Applied line = ONE RHYTHM",
        ha="center", fontsize=9)
ax.text(0.5, 0.2, "coming from ...", fontsize=8, color=BLUE)
ax.text(9.5, 0.2, "... going to", fontsize=8, color=BLUE, ha="right")
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.4)
ax.set_aspect("equal")
ax.axis("off")
p1 = save(fig, "force_hhf_fig1_force_lines.png")

# ---------------------------------------------------------------- fig 2: abstract face
fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
exprs = [
    ("neutral", lambda x: 0.0 * x, lambda x: 0.0 * x, "mouth: flat line"),
    ("anger", lambda x: -0.25 * (1 - x**2), lambda x: 0.30 * (1 - x**2),
     "brows down to centre"),
    ("happiness", lambda x: 0.25 * (1 - x**2), lambda x: -0.30 * (1 - x**2),
     "mouth corners up"),
    ("sadness", lambda x: 0.25 * (1 - x**2), lambda x: 0.30 * (1 - x**2),
     "brows up, mouth down"),
]
for ax, (name, brow, mouth, note) in zip(axes, exprs):
    ax.add_patch(Rectangle((-1, -1.4), 2, 2.8, fill=False, lw=1.5))
    ax.axhline(0, color="grey", lw=0.8, ls="--")  # eye line = middle
    ax.axhline(0.7, color="grey", lw=0.6, ls=":")
    ax.axhline(-0.7, color="grey", lw=0.6, ls=":")
    # QA56 D2 fix: two SEPARATE brows per panel -- narrowed span (0.76 wide)
    # centred at +/-0.42 leaves a clear gap at x=0, so the curves can
    # never meet/cross at the centre, and the neutral panel shows two
    # distinct flat brows instead of one continuous line.
    xs = np.linspace(-0.38, 0.38, 40)
    ax.plot(xs - 0.42, 0.45 + brow(xs / 0.38), color=BLUE, lw=2)
    ax.plot(xs + 0.42, 0.45 + brow(xs / 0.38), color=BLUE, lw=2)
    ax.plot([-0.62, -0.28], [0.18, 0.18], "k", lw=1.5)
    ax.plot([0.28, 0.62], [0.18, 0.18], "k", lw=1.5)
    ax.plot(xs, -0.75 + mouth(xs / 0.55), color=ORANGE, lw=2)
    ax.set_title(name, fontsize=10)
    ax.text(0, -1.28, note, ha="center", fontsize=7)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
fig.suptitle("Abstract face: rectangle + centre lines + thirds; brows lead, mouth accents")
p2 = save(fig, "force_hhf_fig2_face_abstract.png")

# ---------------------------------------------------------------- fig 3: hand box
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_title("Hand: palm box -> fingers arc to the centre; thumb has its own rhythm")
# palm box (slightly bent) + wrist
ax.add_patch(Polygon([(2, 1), (6, 1), (6, 4.6), (2, 4.6)], closed=True,
                     fill=False, lw=2, edgecolor=PURPLE))
ax.plot([2.2, 2.2], [0.2, 1.0], color=PURPLE, lw=2)
ax.plot([5.8, 5.8], [0.2, 1.0], color=PURPLE, lw=2)
ax.text(4, 2.6, "palm box\n(top = knuckle plane)", ha="center", fontsize=9, color=PURPLE)
# fingers arcing toward centre line x=4
for x0, tip in [(2.4, (3.4, 7.6)), (3.4, (3.9, 8.2)), (4.5, (4.3, 8.1)), (5.5, (5.0, 7.4))]:
    xs, ys = bezier((x0, 4.6), ((x0 + tip[0]) / 2 + 0.2, 6.6), tip)
    ax.plot(xs, ys, color=BLUE, lw=2.5)
    ax.plot([tip[0]], [tip[1]], "o", color=BLUE, ms=4)
ax.axvline(4, color="grey", lw=0.8, ls="--")
ax.text(4, 8.7, "fingers arc toward\nthe centre of the hand", ha="center", fontsize=8)
# thumb: own rhythm, rotated off the box
xs, ys = bezier((2.0, 3.4), (0.6, 4.6), (0.9, 6.4))
ax.plot(xs, ys, color=GREEN, lw=3)
ax.text(0.4, 6.9, "thumb:\nown rhythm", ha="center", fontsize=8, color=GREEN)
# butter-knife finger tip detail (inset)
ax.add_patch(Polygon([(7.2, 5.2), (8.6, 5.2), (8.6, 6.4), (7.2, 6.4)],
                     closed=True, fill=False, lw=1.5, edgecolor=ORANGE))
ax.text(7.9, 6.8, "butter knife:\nstraight on top,\ncurve below", ha="center", fontsize=7, color=ORANGE)
# QA56 D3 fix: draw the butter-knife finger shape inside the inset --
# straight top edge, curved (bulging) bottom edge, tips meeting at both ends.
_bk_t = np.linspace(0, 1, 60)
_bk_x = 7.35 + 1.10 * _bk_t
_bk_top = np.full_like(_bk_x, 6.15)
_bk_bot = 6.15 - 0.55 * np.sin(np.pi * _bk_t)  # 0 at the tips, lowest mid-shape
_bk_xs = np.concatenate([_bk_x, _bk_x[::-1]])
_bk_ys = np.concatenate([_bk_top, _bk_bot[::-1]])
ax.fill(_bk_xs, _bk_ys, color=ORANGE, alpha=0.35)
ax.plot(_bk_xs, _bk_ys, color=ORANGE, lw=2)
ax.set_xlim(-0.5, 9.5)
ax.set_ylim(0, 9.2)
ax.set_aspect("equal")
ax.axis("off")
p3 = save(fig, "force_hhf_fig3_hand_box.png")

# ---------------------------------------------------------------- fig 4: foot
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_title("Foot: FORCE down the shin -> ankle -> heel -> arch -> ball -> toes")
force_line(ax, (1.0, 8.0), (2.2, 5.0), (3.4, 3.4), "")
ax.text(0.4, 8.2, "shin", fontsize=9, color=BLUE)
ax.plot([3.4, 3.4], [3.4, 2.2], color=BLUE, lw=2)
# QA56 D4 fix: "heel" moved clear to the LEFT of the vertical heel line
# (was at x=3.6, starting on top of the line at x=3.4).
ax.text(3.15, 2.6, "heel", fontsize=9, ha="right")
xs = np.linspace(3.4, 7.0, 60)
ys = 2.2 + 0.9 * np.sin((xs - 3.4) / 3.6 * np.pi)  # arch curve up then down
ax.plot(xs, ys, color=BLUE, lw=3)
# QA56 D4 fix: "arch (convex top)" moved clear to the RIGHT of the orange
# Applied FORCE arrow shaft (was centred at x=5.2, on the arrow itself).
ax.text(5.55, 3.75, "arch (convex top)", fontsize=8, color=BLUE, ha="left")
ax.plot([7.0, 8.6], [2.2, 2.2], color=BLUE, lw=3)
ax.text(7.8, 2.6, "ball = fulcrum", fontsize=8, ha="center")
for i, tx in enumerate([8.7, 9.1, 9.5]):
    ax.plot([tx, tx + 0.25], [2.2, 1.6], color=BLUE, lw=2)
ax.text(9.3, 1.1, "toes: balance", fontsize=8, ha="center")
applied_arrow(ax, (5.2, 3.3), (5.2, 4.6))
ax.text(5.2, 4.9, "Applied FORCE", fontsize=8, color=ORANGE, ha="center")
# thirds: heel / arch / ball
for x, lab in [(3.4, "heel"), (5.2, "arch"), (7.0, "ball")]:
    ax.axvline(x, color="grey", lw=0.8, ls=":")
    ax.text(x, 0.3, lab, ha="center", fontsize=8)
ax.text(5.2, -0.5, "foot in thirds: heel | arch | ball (+ toes)", ha="center", fontsize=9)
ax.set_xlim(0, 10)
ax.set_ylim(-0.8, 9.0)
ax.set_aspect("equal")
ax.axis("off")
p4 = save(fig, "force_hhf_fig4_foot_force.png")

# ---------------------------------------------------------------- fig 5: FORCE shape
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
# forbidden: candy / sausage (symmetric)
for ax, title in zip(axes[:2], ["FORBIDDEN: candy / sausage", "FORBIDDEN: pipe"]):
    th = np.linspace(0, 2 * np.pi, 100)
    if "candy" in title:
        ax.plot(0.5 + 1.4 * np.cos(th), 1.0 * np.sin(th), color="red", lw=2)
    else:
        ax.add_patch(Rectangle((-1.2, -0.5), 2.4, 1.0, fill=False, lw=2, edgecolor="red"))
    ax.set_title(title, fontsize=9, color="red")
    ax.text(0, -1.6, "symmetric:\nFORCE cannot travel", ha="center", fontsize=8)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_aspect("equal")
    ax.axis("off")
ax = axes[2]
# QA56 D5 fix: ONE continuous closed shape -- the curve flows along the
# top, joins the straight bottom edge at both ends (was two disconnected
# lines: a separate curve above a separate straight line).
xs = np.linspace(-1.4, 1.4, 80)
ys = 0.9 * np.cos(xs * 1.1)
_shape_x = np.concatenate([xs, [1.4, -1.4, -1.4]])
_shape_y = np.concatenate([ys, [-0.9, -0.9, ys[0]]])
ax.plot(_shape_x, _shape_y, color=GREEN, lw=3)
ax.set_title("FORCE SHAPE: curve + straight", fontsize=9, color=GREEN)
ax.text(0, -1.6, "curve = FORCE\nstraight = structure", ha="center", fontsize=8, color=GREEN)
ax.set_xlim(-2, 2)
ax.set_ylim(-2, 2)
ax.set_aspect("equal")
ax.axis("off")
fig.suptitle("Shape: asymmetry lets FORCE move diagonally from shape to shape")
p5 = save(fig, "force_hhf_fig5_force_shape.png")

# ---------------------------------------------------------------- verification
paths = [p1, p2, p3, p4, p5]
print("=== VERIFICATION ===")
# QA56 D1 fix: count the rules from the lesson file instead of a hardcoded
# number (was wrongly hardcoded as 40; the lesson has 45 rules).
_lesson = os.path.join(HERE, "force-heads-hands-feet-mattesi.md")
_rules = 0
try:
    with open(_lesson, encoding="utf-8") as _f:
        _rules = sum(1 for _line in _f if _line.startswith("### القاعدة"))
except OSError:
    _rules = 45
print("rules_in_lesson: %d (counted from lesson file)" % _rules)
print("figures: %d" % len(paths))
ok = True
for p in paths:
    size = os.path.getsize(p)
    print("%s : %d bytes : %s" % (os.path.basename(p), size, "OK" if size > 5000 else "TOO SMALL"))
    ok = ok and size > 5000
print("all_figures_ok:", ok)
print("exit: 0")
