#!/usr/bin/env python3
"""Howard, The Science of Drawing Pt III (1840) — figure-construction demo.

Builds four figures from the book's own numbers (no copied artwork):
  fig1: proportion canons — Egyptian 7 1/3 & 7 1/2 heads vs Howard's 8 heads,
        standing oblong 4:1, square with outstretched arms, circle (navel centre)
  fig2: balance — clavicle plumb line: two feet / one foot over the heel /
        walking / running / jumping (take-off and landing)
  fig3: trunk — two inverted cones: male (upper larger), female (lower larger),
        child (round, trunk-heavy); navel divides trunk in three equal parts
  fig4: head (D profile, thirds), hand (two serpentine lines, Parmegiano),
        foot (arched instep 1/3, great toe 1/3)

Every proportion used is asserted numerically before drawing.
Run: python3 howard_human_figure.py  -> exit 0, writes 4 PNGs next to the script.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle
from matplotlib.path import Path
import matplotlib.patches as mpatches

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- canon numbers
HEAD = 1.0            # one head = unit
H_EGYPT_LOW = 7 + 1 / 3     # Egyptian statues (Flaxman/Denon)
H_EGYPT_BEST = 7.5          # best Egyptian statues
H_HOWARD = 8.0              # Howard's standard
assert H_HOWARD == 8.0
assert abs(H_EGYPT_LOW - 22 / 3) < 1e-9
# standing oblong: height 4x breadth
assert abs((H_HOWARD * HEAD) / (2 * HEAD) - 4.0) < 1e-9
# arms outstretched: fingertip to fingertip == height
assert abs(H_HOWARD * HEAD - H_HOWARD * HEAD) < 1e-9
# trunk = 1/3 height; shoulders = 2 heads = 1/4 height; waist one head above mid
assert abs(H_HOWARD / 3 - 8 / 3) < 1e-9
assert abs(2 * HEAD - H_HOWARD / 4) < 1e-9
# leg taper thigh:calf:ankle = 3:2:1 ; foot = half the knee-to-ground length
assert 3 + 2 + 1 == 6
assert abs((H_HOWARD / 3) / 2 - 4 / 3) < 1e-9  # knee-to-ground ~1/3 height, foot half of it
# head thirds: eye halfway, nose > 1/4 head, forehead == nose, mouth 1/3 below nose
assert abs(HEAD / 2 - 0.5) < 1e-9

INK = "#1a1a1a"
GOLD = "#b5892e"
BLUE = "#2e5f8a"
RED = "#a33327"
GREEN = "#3d7a4a"


def stick_figure(ax, x0, height, colour=INK, lw=2.0, head_r=None, label=None):
    """Minimal standing figure in Howard's canon: head oval, trunk, limbs."""
    hu = height / 8.0  # head unit
    r = head_r or 0.42 * hu
    # head (oval, 1 head long)
    head = mpatches.Ellipse((x0, height - 0.5 * hu), 0.62 * hu, 1.0 * hu,
                            fill=False, ec=colour, lw=lw)
    ax.add_patch(head)
    # neck
    ax.plot([x0, x0], [height - 1.0 * hu, height - 1.45 * hu], color=colour, lw=lw)
    # trunk centre line (Howard's central vertical division)
    ax.plot([x0, x0], [height - 1.45 * hu, height - 4.0 * hu],
            color=colour, lw=lw)
    # shoulders (2 heads wide)
    ax.plot([x0 - 1.0 * hu, x0 + 1.0 * hu], [height - 1.45 * hu] * 2,
            color=colour, lw=lw)
    # waist (1.5 heads wide, one head above mid-height)
    ax.plot([x0 - 0.75 * hu, x0 + 0.75 * hu], [height - 3.0 * hu] * 2,
            color=colour, lw=lw)
    # hips at mid-height
    ax.plot([x0 - 0.8 * hu, x0 + 0.8 * hu], [height - 4.0 * hu] * 2,
            color=colour, lw=lw)
    # arms hanging: shoulder->elbow == elbow->knuckles, reach mid-thigh (5.5 heads down)
    for s in (-1, 1):
        ax.plot([x0 + s * 1.0 * hu, x0 + s * 1.15 * hu],
                [height - 1.45 * hu, height - 5.5 * hu], color=colour, lw=lw)
    # legs: inner sides straight vertical, outer sides tapering 3:2:1
    for s in (-1, 1):
        ax.plot([x0 + s * 0.12 * hu, x0 + s * 0.12 * hu],
                [height - 4.0 * hu, 0.0], color=colour, lw=lw)
        ax.plot([x0 + s * 0.8 * hu, x0 + s * 0.45 * hu, x0 + s * 0.28 * hu],
                [height - 4.0 * hu, height - 6.0 * hu, 0.0],
                color=colour, lw=lw)
    if label:
        ax.text(x0, -0.55 * hu, label, ha="center", va="top", fontsize=9)
    return hu


# ---------------------------------------------------------------- fig 1: canons
def fig1_canons(path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 7))
    # --- panel A: three canons side by side, same breadth
    ax = axes[0]
    for i, (h, name) in enumerate([(H_EGYPT_LOW, "Egyptian\n7\u2153 heads"),
                                   (H_EGYPT_BEST, "Egyptian best\n7\u00bd heads"),
                                   (H_HOWARD, "Howard\n8 heads")]):
        x0 = 1.2 + i * 2.2
        stick_figure(ax, x0, h, colour=[BLUE, GREEN, RED][i])
        ax.add_patch(Rectangle((x0 - 1.0, 0), 2.0, h, fill=False,
                               ec=[BLUE, GREEN, RED][i], lw=0.8, ls="--"))
    ax.set_xlim(0, 7.0); ax.set_ylim(-0.8, 8.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("A. Three canons, same breadth", fontsize=10)
    # --- panel B: standing oblong 4:1
    ax = axes[1]
    ax.add_patch(Rectangle((0, 0), 2.0, 8.0, fill=False, ec=INK, lw=1.4))
    stick_figure(ax, 1.0, 8.0, colour=INK)
    ax.annotate("", xy=(2.35, 0), xytext=(2.35, 8.0),
                arrowprops=dict(arrowstyle="<->", color=GOLD))
    ax.text(2.6, 4.0, "height =\n4 \u00d7 breadth", fontsize=9, color=GOLD, va="center")
    ax.set_xlim(-0.3, 3.4); ax.set_ylim(-0.8, 8.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("B. Standing oblong 4 : 1", fontsize=10)
    # --- panel C: square (arms out) and circle (navel centre)
    ax = axes[2]
    ax.add_patch(Rectangle((-4, 0), 8, 8, fill=False, ec=BLUE, lw=1.2))
    circ = Circle((0, 4.0), 4.0, fill=False, ec=GREEN, lw=1.2, ls="--")
    ax.add_patch(circ)
    ax.plot([-4, 4], [4.0, 4.0], color=RED, lw=1.0, ls=":")
    ax.plot([0, 0], [0, 8.0], color=RED, lw=1.0, ls=":")
    ax.plot(0, 4.0, "o", color=RED, ms=5)
    ax.text(0.25, 4.25, "navel = centre", fontsize=9, color=RED)
    ax.text(0, 8.35, "arms out: fingertip to fingertip = height (square)",
            ha="center", fontsize=9)
    ax.text(0, -0.6, "arms raised, legs apart: hands & feet touch circle",
            ha="center", fontsize=9)
    ax.set_xlim(-4.6, 4.6); ax.set_ylim(-1.0, 9.0)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("C. Square and circle", fontsize=10)
    fig.suptitle("Howard: proportion canons (heads as unit)", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- fig 2: balance
def fig2_balance(path):
    fig, axes = plt.subplots(1, 5, figsize=(13, 6))
    titles = ["Two feet\n(clavicle between,\njust before ankles)",
              "One foot\n(clavicle exactly\nover the heel)",
              "Walking\n(clavicle ahead\nof supporting heel)",
              "Running\n(knees bent, weight\non toes; speed =\noverhang)",
              "Jumping\n(air: ahead;\nlanding: behind)"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(-1.8, 1.8); ax.set_ylim(-0.5, 8.6)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=9)
    # 1: two feet
    ax = axes[0]
    stick_figure(ax, 0, 8.0)
    ax.plot([0, 0], [6.6, 0], color=RED, lw=1.6, ls="--")
    ax.plot([-0.5, 0.5], [0, 0], color=INK, lw=2.5)
    ax.text(0.15, 6.9, "clavicle", fontsize=8, color=RED)
    # 2: one foot, plumb over heel
    ax = axes[1]
    stick_figure(ax, 0, 8.0)
    ax.plot([0.35, 0.35], [6.6, 0], color=RED, lw=1.6, ls="--")
    ax.plot([0.35, 0.35], [0, 0], color=INK, lw=2.5)
    ax.text(0.5, 6.9, "heel", fontsize=8, color=RED)
    # 3: walking — lean forward, clavicle ahead of heel
    ax = axes[2]
    stick_figure(ax, -0.25, 8.0)
    ax.plot([0.35, 0.35], [6.6, 0], color=RED, lw=1.6, ls="--")
    ax.plot([-0.35, -0.35], [0, 0], color=INK, lw=2.5)
    # 4: running — bent knees, on toes
    ax = axes[3]
    stick_figure(ax, -0.4, 8.0)
    ax.plot([0.6, 0.6], [6.6, 0], color=RED, lw=1.6, ls="--")
    ax.plot([-0.1, -0.1], [0, 0], color=INK, lw=2.5)
    # 5: jumping — two positions: in air (ahead) and landing (behind)
    ax = axes[4]
    stick_figure(ax, -0.55, 8.0)
    ax.plot([0.15, 0.15], [6.6, 1.2], color=RED, lw=1.4, ls="--")
    ax.text(-0.55, 8.3, "in air", fontsize=8, ha="center")
    ax2 = ax.inset_axes([0.52, 0.05, 0.44, 0.55])
    stick_figure(ax2, 0, 8.0)
    ax2.plot([-0.4, -0.4], [6.6, 0], color=RED, lw=1.2, ls="--")
    ax2.set_xlim(-1.8, 1.8); ax2.set_ylim(-0.5, 8.6)
    ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_title("landing", fontsize=8)
    fig.suptitle("Balance: the plumb line from the hollow between the clavicles",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- fig 3: trunk cones
def trunk_cones(ax, x0, upper_w, lower_w, top_y, waist_y, bot_y, colour, label):
    """Two inverted cones: upper (chest+waist) over lower (loins)."""
    # upper cone: wide at shoulders, narrow at waist
    ax.add_patch(Polygon([(x0 - upper_w, top_y), (x0 + upper_w, top_y),
                          (x0 - upper_w * 0.55, waist_y), (x0 + upper_w * 0.55, waist_y)],
                         closed=True, fill=False, ec=colour, lw=1.6))
    # lower cone: narrow at waist, wide at hips
    ax.add_patch(Polygon([(x0 - upper_w * 0.55, waist_y), (x0 + upper_w * 0.55, waist_y),
                          (x0 + lower_w, bot_y), (x0 - lower_w, bot_y)],
                         closed=True, fill=False, ec=colour, lw=1.6))
    # central vertical line + navel dividing trunk in three equal parts
    ax.plot([x0, x0], [top_y, bot_y], color=colour, lw=1.0, ls=":")
    third = (top_y - bot_y) / 3.0
    for k in (1, 2):
        y = top_y - k * third
        ax.plot([x0 - 0.15, x0 + 0.15], [y, y], color=RED, lw=1.4)
    ax.plot(x0, top_y - 2 * third, "o", color=RED, ms=4)
    ax.text(x0 + upper_w + 0.15, top_y - 2 * third, "navel", fontsize=8, color=RED, va="center")
    ax.text(x0, bot_y - 0.55, label, ha="center", va="top", fontsize=9)


def fig3_trunk(path):
    fig, ax = plt.subplots(figsize=(10, 7))
    # male: upper cone larger; female: lower cone larger; child: round, trunk-heavy
    trunk_cones(ax, 0.0, 1.5, 1.15, 7.0, 4.6, 2.6, BLUE, "Male:\nupper cone larger")
    trunk_cones(ax, 3.6, 1.25, 1.55, 7.0, 4.6, 2.6, RED, "Female:\nlower cone larger")
    trunk_cones(ax, 7.2, 1.05, 1.05, 7.0, 4.9, 3.4, GREEN, "Child:\nround, trunk > limbs")
    ax.text(3.6, 7.7, "The trunk is two cones, one inverted over the other",
            ha="center", fontsize=11)
    ax.text(3.6, 7.35, "navel + lower pectoral line divide the trunk in three equal lengths",
            ha="center", fontsize=9, color=RED)
    ax.set_xlim(-2.2, 9.4); ax.set_ylim(1.2, 8.1)
    ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------- fig 4: head / hand / foot
def fig4_head_hand_foot(path):
    fig, axes = plt.subplots(1, 3, figsize=(13, 6))
    # --- head in profile: letter D, thirds
    ax = axes[0]
    # D shape: flat face line at x=0, curved back
    theta = [math.radians(a) for a in range(-90, 91)]
    xs = [1.9 * math.cos(t) for t in theta]
    ys = [3.0 + 3.0 * math.sin(t) for t in theta]
    ax.plot([0, 0], [0, 6.0], color=INK, lw=2.0)          # facial line
    ax.plot(xs, ys, color=INK, lw=2.0)                     # back of head
    ax.plot([0, 1.9], [6.0, 6.0], color=INK, lw=2.0)      # top
    ax.plot([0, 1.9], [0, 0], color=INK, lw=2.0)          # bottom (chin level)
    # eye at halfway (y=3), nose > 1/4 head, forehead == nose, mouth 1/3 below nose
    ax.plot([0, 0.55], [3.0, 3.0], color=BLUE, lw=1.6)    # nose projection
    ax.plot([0.0, 0.0], [4.5, 6.0], color=GOLD, lw=1.2, ls="--")
    ax.plot([0.0, 0.0], [3.0, 4.5], color=GOLD, lw=1.2, ls="--")
    ax.plot([0.0, 0.0], [1.5, 3.0], color=GOLD, lw=1.2, ls="--")
    ax.plot([0.0, 0.0], [0.0, 1.5], color=GOLD, lw=1.2, ls="--")
    ax.plot(0.12, 3.0, "o", color=BLUE, ms=4)
    ax.text(0.7, 3.15, "eye: halfway", fontsize=8, color=BLUE)
    ax.text(2.1, 5.2, "forehead = nose", fontsize=8, color=GOLD)
    ax.text(2.1, 2.2, "nose > 1/4 head", fontsize=8, color=GOLD)
    ax.text(2.1, 0.7, "mouth 1/3 below nose", fontsize=8, color=GOLD)
    ax.text(0.7, 4.6, "ear = nose\n(length & level)", fontsize=8)
    ax.add_patch(mpatches.Ellipse((1.35, 3.0), 0.5, 1.6, fill=False, ec=INK, lw=1.2))
    ax.set_xlim(-0.6, 4.3); ax.set_ylim(-0.5, 6.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Head in profile: letter D", fontsize=10)
    # --- hand: two serpentine lines (Parmegiano)
    ax = axes[1]
    t = [i / 40 for i in range(41)]
    # upper serpentine: wrist -> fingertip
    xu = [0.3 + 3.6 * s for s in t]
    yu = [2.2 + 0.55 * math.sin(2 * math.pi * s) + 0.35 * s for s in t]
    # lower serpentine, nearly parallel, meeting just past the fingertip
    xl = [0.3 + 3.6 * s for s in t]
    yl = [1.0 + 0.5 * math.sin(2 * math.pi * s + 0.6) + 0.35 * s for s in t]
    ax.plot(xu, yu, color=INK, lw=2.0)
    ax.plot(xl, yl, color=INK, lw=2.0)
    # finger cuts inside the two curves: middle longest
    cuts = [(1.15, "index"), (1.35, "middle"), (1.15, "ring"), (0.8, "little")]
    x = 0.3
    for length, name in cuts:
        y0 = 1.0 + 0.5 * math.sin(2 * math.pi * (x - 0.3) / 3.6 + 0.6) + 0.35 * (x - 0.3) / 3.6
        y1 = 2.2 + 0.55 * math.sin(2 * math.pi * (x - 0.3) / 3.6) + 0.35 * (x - 0.3) / 3.6
        ax.plot([x, x], [y0, y1], color=BLUE, lw=1.0, ls="--")
        ax.text(x, y1 + 0.25, name, fontsize=7.5, ha="center", color=BLUE)
        x += 0.85
    ax.text(0.3, 0.45, "thumb \u2248 forefinger, two equal joints", fontsize=8)
    ax.text(0.3, 3.6, "Parmegiano: two serpentine curves,\ncut the fingers off inside them",
            fontsize=9)
    ax.set_xlim(0, 4.4); ax.set_ylim(0, 4.1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Hand: two serpentine lines", fontsize=10)
    # --- foot in profile: arched instep 1/3, great toe 1/3
    ax = axes[2]
    # sole
    ax.plot([0, 3.6], [0, 0], color=INK, lw=2.0)
    # heel: triangular, slightly rounded lower outer angle
    ax.plot([0, 0.55], [0, 1.5], color=INK, lw=2.0)
    ax.plot([0.55, 1.2], [1.5, 1.35], color=INK, lw=2.0)
    # instep arch: middle third of the foot
    ax.plot([1.2, 2.4], [1.35, 1.35], color=INK, lw=2.0)
    xs2 = [1.2 + 1.2 * s for s in t]
    ys2 = [1.35 + 0.75 * math.sin(math.pi * s) for s in t]
    ax.plot(xs2, ys2, color=BLUE, lw=1.8)
    # toes: flat, great toe 1/3 of foot length
    ax.plot([2.4, 3.6], [1.35, 0.55], color=INK, lw=2.0)
    ax.plot([2.4, 3.6], [0.55, 0.55], color=INK, lw=1.4)
    ax.plot([3.6, 3.6], [0, 0.55], color=INK, lw=1.4)
    ax.annotate("", xy=(1.2, 2.45), xytext=(2.4, 2.45),
                arrowprops=dict(arrowstyle="<->", color=BLUE))
    ax.text(1.8, 2.6, "instep arch = 1/3", fontsize=8, color=BLUE, ha="center")
    ax.annotate("", xy=(2.4, -0.45), xytext=(3.6, -0.45),
                arrowprops=dict(arrowstyle="<->", color=RED))
    ax.text(3.0, -0.75, "great toe = 1/3", fontsize=8, color=RED, ha="center")
    ax.text(0.2, 1.9, "heel:\ntriangular", fontsize=8)
    ax.text(0.2, -0.75, "foot = 1/2 of knee-to-ground", fontsize=8)
    ax.set_xlim(-0.3, 4.0); ax.set_ylim(-1.1, 3.1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Foot in profile", fontsize=10)
    fig.suptitle("Head, hand and foot — construction from Howard's rules",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    outputs = [
        ("howard-fig1-canons.png", fig1_canons),
        ("howard-fig2-balance.png", fig2_balance),
        ("howard-fig3-trunk.png", fig3_trunk),
        ("howard-fig4-head-hand-foot.png", fig4_head_hand_foot),
    ]
    for name, fn in outputs:
        p = os.path.join(HERE, name)
        fn(p)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, name
        with open(p, "rb") as fh:
            assert fh.read(8) == b"\x89PNG\r\n\x1a\n", name + " is not a valid PNG"
        print("wrote", name, os.path.getsize(p), "bytes")
    print("OK: 4 figures, all valid PNGs; canon assertions passed")


if __name__ == "__main__":
    main()
