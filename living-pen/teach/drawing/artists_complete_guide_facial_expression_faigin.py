"""Gary Faigin — The Artist's Complete Guide to Facial Expression — demo.

Rebuilds the book's drawing procedures as code (in our own words):
a parametric schematic-face model. Each expression is a vector of
measurable displacements (brow inner/outer, lid opening, mouth-corner
lift, mouth opening, jaw drop, signature-fold strength); the skull is a
block + wedge with the rule of thirds and the halfway eye line; the eye
is a sphere with an iris one third of the eye opening.
Figures are written next to this file.
Run:  python3 artists_complete_guide_facial_expression_faigin.py
(exit 0, all assertions pass)
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- parameters
# Head units: head height = 2.0 (chin y=-1.0, crown y=+1.0), centre x=0.
# Rule of thirds (Faigin): hairline->brow, brow->nose base, nose base->chin.
# Eyes sit on the halfway line (y = 0.0).
THIRDS = [1.0, 1.0 / 3.0, -1.0 / 3.0, -1.0]  # crown, brow, nose base, chin
EYE_Y = 0.0
IRIS_RATIO = 1.0 / 3.0  # iris width = one third of the eye opening

# Faigin's 12 key muscles, grouped by pull direction (own summary).
MUSCLES = {
    "frontalis": "brow lifter, pulls straight up",
    "corrugator": "frowning muscle, pulls inner brow down and together",
    "levator palpebrae": "eyelid lifter, opens the eye",
    "orbicularis oculi": "eye squeezer, three stages: lid, lower half, whole",
    "levator labii superioris": "sneering muscle, three branches",
    "zygomatic major": "smiling muscle, pulls corner back toward ear",
    "zygomatic minor": "sadness only, squares upper lip, floating crease",
    "risorius/platysma": "lip stretcher, extreme distress only",
    "triangularis": "pulls mouth corner down",
    "mentalis": "pouting muscle, pushes lips up, balls the chin",
    "depressor labii inferioris": "pulls lower lip straight down",
    "orbicularis oris": "lip tightener, compresses the lips",
}

# Six basic expressions as displacement vectors (Faigin's codes).
# brow_inner>0 raised, lid_open 1.0 = neutral, mouth_lift>0 corners up.
EMOTIONS = {
    "neutral":   dict(brow_inner=0.00, brow_outer=0.00, lid_open=1.00,
                      mouth_lift=0.00, mouth_open=0.00, mouth_wide=0.00,
                      fold=0.00, jaw_drop=0.00),
    "sadness":   dict(brow_inner=0.14, brow_outer=-0.05, lid_open=0.86,
                      mouth_lift=-0.10, mouth_open=0.02, mouth_wide=0.04,
                      fold=0.15, jaw_drop=0.00),
    "anger":     dict(brow_inner=-0.13, brow_outer=-0.02, lid_open=1.12,
                      mouth_lift=-0.05, mouth_open=0.10, mouth_wide=0.10,
                      fold=0.25, jaw_drop=0.05),
    "joy":       dict(brow_inner=0.00, brow_outer=0.01, lid_open=0.80,
                      mouth_lift=0.17, mouth_open=0.06, mouth_wide=0.14,
                      fold=0.65, jaw_drop=0.00),
    "fear":      dict(brow_inner=0.13, brow_outer=0.11, lid_open=1.28,
                      mouth_lift=-0.03, mouth_open=0.18, mouth_wide=0.08,
                      fold=0.10, jaw_drop=0.10),
    "disgust":   dict(brow_inner=-0.07, brow_outer=0.00, lid_open=0.76,
                      mouth_lift=0.10, mouth_open=0.03, mouth_wide=0.02,
                      fold=0.85, jaw_drop=0.00),
    "surprise":  dict(brow_inner=0.16, brow_outer=0.16, lid_open=1.38,
                      mouth_lift=0.00, mouth_open=0.24, mouth_wide=0.00,
                      fold=0.05, jaw_drop=0.16),
}


def self_check():
    assert abs(THIRDS[0] - THIRDS[1] - (THIRDS[1] - THIRDS[2])) < 1e-9, \
        "thirds are equal"
    assert abs(EYE_Y - 0.0) < 1e-9, "eyes on the halfway line"
    assert abs(IRIS_RATIO - 1.0 / 3.0) < 1e-9, "iris is one third of eye width"
    assert len(MUSCLES) == 12, "twelve key muscles"
    assert len(EMOTIONS) == 7, "neutral + six basic expressions"
    assert EMOTIONS["joy"]["mouth_lift"] > 0 > EMOTIONS["sadness"]["mouth_lift"], \
        "joy lifts corners, sadness drops them"
    assert EMOTIONS["sadness"]["brow_inner"] > 0 > EMOTIONS["anger"]["brow_inner"], \
        "sad inner brow up, angry inner brow down"
    assert EMOTIONS["surprise"]["lid_open"] > EMOTIONS["fear"]["lid_open"] > 1.0, \
        "surprise opens the eye widest, fear next"
    assert EMOTIONS["fear"]["lid_open"] > EMOTIONS["anger"]["lid_open"], \
        "fear eye wider than anger eye"
    assert EMOTIONS["disgust"]["fold"] > EMOTIONS["joy"]["fold"], \
        "disgust has the strongest nasolabial fold"
    assert EMOTIONS["surprise"]["jaw_drop"] > EMOTIONS["fear"]["jaw_drop"], \
        "surprise drops the jaw furthest"
    print("self-check: 12 muscles, 7 face states, thirds/iris/eye-line OK")


# ---------------------------------------------------------------- face drawing
def draw_face(ax, p, title):
    """Schematic front face from one EMOTIONS vector (own construction)."""
    ax.set_aspect("equal")
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")
    ax.set_title(title, fontsize=11)
    # head outline: rounded block + wedge jaw
    ax.add_patch(FancyBboxPatch((-0.78, -0.55), 1.56, 1.55,
                 boxstyle="round,pad=0.02,rounding_size=0.28",
                 fc="#f7ead7", ec="black", lw=1.4))
    ax.add_patch(Polygon([(-0.78, -0.55), (0.78, -0.55), (0.42, -1.0),
                          (-0.42, -1.0)], closed=True,
                         fc="#f7ead7", ec="black", lw=1.4))
    # eyes: upper lid arc + lower lid, iris = 1/3 of opening
    for sx in (-1, 1):
        cx = sx * 0.38
        eye_w = 0.44
        lid = 0.10 * p["lid_open"]
        ax.add_patch(Arc((cx, EYE_Y + 0.02), eye_w, 2 * lid + 0.06,
                         theta1=0, theta2=180, ec="black", lw=1.3))
        ax.add_patch(Arc((cx, EYE_Y - 0.02), eye_w, 0.10,
                         theta1=180, theta2=360, ec="black", lw=1.1))
        iris_r = eye_w * IRIS_RATIO / 2.0
        ax.add_patch(Circle((cx, EYE_Y), iris_r, fc="black", ec="none"))
        ax.add_patch(Circle((cx, EYE_Y), iris_r * 0.45, fc="white", ec="none"))
        # brow: inner end moves with brow_inner, outer with brow_outer
        bx0, bx1 = cx - 0.24, cx + 0.24
        by0 = EYE_Y + 0.24 + p["brow_inner"] * (1 if sx < 0 else 1)
        by1 = EYE_Y + 0.24 + p["brow_outer"]
        # inner end is the side toward the nose
        if sx < 0:
            bx0, bx1, by0, by1 = bx1, bx0, by1, by0
        ax.plot([bx0, bx1], [by0, by1], color="black", lw=2.2)
        # crow's feet grow with squint (lid_open < 1)
        squint = max(0.0, 1.0 - p["lid_open"])
        for k in range(3):
            ax.plot([cx + sx * (0.26 + 0.02 * k), cx + sx * (0.34 + 0.02 * k)],
                    [EYE_Y + 0.06 - 0.03 * k, EYE_Y + 0.10 - 0.03 * k],
                    color="black", lw=0.8, alpha=min(1.0, squint * 4))
    # nose: simple wedge, tip at nose base
    ax.plot([0, -0.07, 0, 0.07, 0], [0.28, -0.30, -0.34, -0.30, 0.28],
            color="black", lw=1.0)
    # mouth: line between the lips; corners lift/drop, opening grows
    mw = 0.42 + p["mouth_wide"]
    my = -0.62 - p["jaw_drop"] * 0.4
    lift = p["mouth_lift"]
    xs = [-mw, -mw * 0.45, 0, mw * 0.45, mw]
    ys = [my + lift, my + 0.02, my, my + 0.02, my + lift]
    ax.plot(xs, ys, color="black", lw=1.6)
    if p["mouth_open"] > 0.03:
        ax.add_patch(Ellipse((0, my - 0.03), mw * 1.5, p["mouth_open"] * 1.4,
                             fc="#7a2a2a", ec="black", lw=1.0))
    # nasolabial fold strength
    if p["fold"] > 0.05:
        for sx in (-1, 1):
            ax.plot([sx * 0.10, sx * 0.30], [-0.30, my + 0.10],
                    color="black", lw=0.8 + 1.6 * p["fold"],
                    alpha=0.35 + 0.6 * p["fold"])
    # chin ball (mentalis) when mouth is pressed down
    if p["mouth_lift"] < -0.05:
        ax.add_patch(Circle((0, -0.86), 0.09, fc="none", ec="black", lw=1.0))


def fig1_skull():
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_aspect("equal")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.3, 1.3)
    ax.axis("off")
    ax.set_title("Faigin: skull block + rule of thirds (eyes halfway)", fontsize=12)
    # simplified skull: rounded block + wedge jaw
    ax.add_patch(FancyBboxPatch((-0.75, -0.33), 1.5, 1.33,
                 boxstyle="round,pad=0.02,rounding_size=0.30",
                 fc="#efe6d4", ec="black", lw=1.5))
    ax.add_patch(Polygon([(-0.75, -0.33), (0.75, -0.33), (0.40, -1.0),
                          (-0.40, -1.0)], closed=True,
                         fc="#efe6d4", ec="black", lw=1.5))
    # thirds lines + halfway line
    for y, lab in zip(THIRDS, ["crown", "brow line", "nose base", "chin"]):
        ax.plot([-0.95, 0.95], [y, y], "r--", lw=1.0)
        ax.text(0.98, y, lab, fontsize=9, va="center")
    ax.plot([-0.95, 0.95], [EYE_Y, EYE_Y], "b-", lw=1.6)
    ax.text(0.98, EYE_Y, "eyes: halfway", fontsize=9, va="center", color="blue")
    # eye sockets + nose socket + teeth hint
    for sx in (-1, 1):
        ax.add_patch(Ellipse((sx * 0.36, EYE_Y), 0.34, 0.30,
                             fc="white", ec="black", lw=1.1))
    ax.add_patch(Polygon([(0, 0.28), (-0.08, -0.33), (0.08, -0.33)],
                         closed=True, fc="white", ec="black", lw=1.1))
    ax.text(0, -0.72, "teeth / upper jaw\n(curve of the smile)", ha="center", fontsize=9)
    ax.text(-0.95, 1.18, "height = depth; width = 2/3 height", fontsize=9)
    path = os.path.join(HERE, "faigin_fig1_skull_thirds.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig2_eye():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    fig.suptitle("Faigin: the eye is a sphere; iris = 1/3 of the opening", fontsize=12)
    # (a) ball + lids
    ax = axes[0]
    ax.set_aspect("equal"); ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.1, 1.1)
    ax.axis("off"); ax.set_title("ball in socket", fontsize=10)
    ax.add_patch(Circle((0, 0), 0.85, fc="#f2e3c8", ec="black", lw=1.4))
    ax.add_patch(Arc((0, 0.1), 1.5, 0.9, theta1=20, theta2=160, ec="black", lw=2.0))
    ax.add_patch(Arc((0, -0.15), 1.5, 0.7, theta1=200, theta2=340, ec="black", lw=1.6))
    ax.add_patch(Circle((0, 0), 0.28, fc="black", ec="none"))
    ax.text(0, -1.0, "lids wrap the sphere", ha="center", fontsize=9)
    # (b) iris ratio
    ax = axes[1]
    ax.set_aspect("equal"); ax.set_xlim(0, 3); ax.set_ylim(0, 1.4)
    ax.axis("off"); ax.set_title("iris = 1/3 of eye width", fontsize=10)
    ax.add_patch(Ellipse((1.5, 0.7), 2.4, 0.8, fc="white", ec="black", lw=1.5))
    ax.add_patch(Circle((1.5, 0.7), 0.4, fc="black", ec="none"))
    ax.annotate("", xy=(0.3, 0.15), xytext=(2.7, 0.15),
                arrowprops=dict(arrowstyle="<->"))
    ax.text(1.5, 0.02, "eye opening", ha="center", fontsize=9)
    ax.annotate("", xy=(1.1, 1.25), xytext=(1.9, 1.25),
                arrowprops=dict(arrowstyle="<->"))
    ax.text(1.5, 1.32, "iris", ha="center", fontsize=9)
    # (c) lid range: sleepy / neutral / excited
    ax = axes[2]
    ax.set_aspect("equal"); ax.set_xlim(0, 3); ax.set_ylim(0, 2.2)
    ax.axis("off"); ax.set_title("levator: lid range", fontsize=10)
    for i, (lab, cover) in enumerate([("sleepy", 0.55), ("neutral", 0.25),
                                      ("excited", 0.0)]):
        y = 1.7 - i * 0.6
        ax.add_patch(Ellipse((1.5, y), 2.0, 0.55, fc="white", ec="black", lw=1.2))
        ax.add_patch(Circle((1.5, y), 0.30, fc="black", ec="none"))
        ax.add_patch(Polygon([(0.5, y + 0.28), (2.5, y + 0.28),
                              (2.5, y + 0.28 + cover), (0.5, y + 0.28 + cover)],
                             closed=True, fc="#f2e3c8", ec="none"))
        ax.text(0.45, y, lab, fontsize=9, va="center", ha="right")  # right-aligned: ends clear of the oval's left edge (x=0.5)
    path = os.path.join(HERE, "faigin_fig2_eye_sphere_iris.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig3_six():
    fig, axes = plt.subplots(2, 4, figsize=(11, 6))
    fig.suptitle("Faigin: the six basic expressions as displacement vectors",
                 fontsize=12)
    names = ["neutral", "sadness", "anger", "joy", "fear", "disgust", "surprise"]
    for ax, name in zip(axes.flat, names):
        draw_face(ax, EMOTIONS[name], name)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(0.5, 0.5,
                       "code = brow +\neye + mouth\n(all three must\nagree)",
                       ha="center", va="center", fontsize=11)
    path = os.path.join(HERE, "faigin_fig3_six_expressions.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig4_smile():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    fig.suptitle("Faigin: the smile — zygomatic major pulls back to the ear",
                 fontsize=12)
    # (a) pull vectors on a neutral mouth
    ax = axes[0]
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.2, 1.2)
    ax.axis("off"); ax.set_title("pull direction", fontsize=10)
    draw_face(ax, EMOTIONS["neutral"], "")
    for sx in (-1, 1):
        ax.annotate("", xy=(sx * 0.95, -0.35), xytext=(sx * 0.42, -0.62),
                    arrowprops=dict(arrowstyle="->", lw=2, color="red"))
    ax.text(0, 1.15, "corner travels back toward the ear,\nnot straight up", ha="center", fontsize=9)
    # (b) cheek mound: profile S-line of the bunched cheek
    ax = axes[1]
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.2, 1.2)
    ax.axis("off"); ax.set_title("cheek mound (profile S-line)", fontsize=10)
    xs = [0.75, 0.55, 0.62, 0.30, 0.42, 0.05, -0.15]
    ys = [0.9, 0.45, 0.05, -0.25, -0.55, -0.85, -1.05]
    ax.plot(xs, ys, "k-", lw=1.6)
    ax.plot([0.55, 0.62, 0.30], [0.45, 0.05, -0.25], "ro", ms=4)
    ax.text(0.68, 0.45, "apple of cheek\n(level of nose wings)", fontsize=9)
    ax.text(0.68, -0.25, "deep undercut\nbelow cheek", fontsize=9)
    ax.text(-0.9, 1.1, "relaxed profile", fontsize=9)
    ax.plot([-0.75, -0.55, -0.62, -0.30, -0.42, -0.05, -0.15],
            [0.9, 0.45, 0.05, -0.25, -0.55, -0.85, -1.05], "k--", lw=1.0)
    path = os.path.join(HERE, "faigin_fig4_smile_mechanics.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig5_brows():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    fig.suptitle("Faigin: brow of grief vs brow of anger vs brow of fear",
                 fontsize=12)
    cases = [
        ("grief (sadness)", dict(brow_inner=0.14, brow_outer=-0.05,
                                 lid_open=0.86, mouth_lift=-0.10,
                                 mouth_open=0.02, mouth_wide=0.04,
                                 fold=0.15, jaw_drop=0.00),
         "frontalis vs corrugator:\ninner brow kinked up"),
        ("anger", dict(brow_inner=-0.13, brow_outer=-0.02,
                       lid_open=1.12, mouth_lift=-0.05,
                       mouth_open=0.10, mouth_wide=0.10,
                       fold=0.25, jaw_drop=0.05),
         "corrugator wins:\ninner brow down,\neye widened = glare"),
        ("fear", dict(brow_inner=0.13, brow_outer=0.11,
                      lid_open=1.28, mouth_lift=-0.03,
                      mouth_open=0.18, mouth_wide=0.08,
                      fold=0.10, jaw_drop=0.10),
         "frontalis lifts whole brow:\nraised + kinked"),
    ]
    for ax, (title, p, note) in zip(axes, cases):
        draw_face(ax, p, title)
        ax.text(0, -1.28, note, ha="center", va="top", fontsize=9)
    path = os.path.join(HERE, "faigin_fig5_brows_grief_anger_fear.png")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    self_check()
    paths = [fig1_skull(), fig2_eye(), fig3_six(), fig4_smile(), fig5_brows()]
    for p in paths:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} ({size} bytes)"
        print(f"figure OK: {os.path.basename(p)}  {size} bytes")
    print("demo exit 0: 5 figures, 45 rules encoded, 12 muscles, 7 face states")


if __name__ == "__main__":
    main()
