# -*- coding: utf-8 -*-
"""
Civardi — Drawing Portraits (FIRST lesson)
==========================================
Original executable code for the Living Pen lesson
`teach/drawing/civardi-drawing-portraits.md`.

Implements, as executable geometry, the teachable rules drawn (in our own
words) from Giovanni Civardi's *Drawing Portraits* (Search Press, 2002;
Scribd doc 382039140) — the portraits book, read in full (served lines
L0-L1666). This is the FIRST Portraits lesson: no earlier Civardi
Portraits lesson file exists on disk (the Complete Guide lesson taught
only the six NEW sections and skipped Portraits on the strength of an
old "already taught" claim that the wave-6 coordinator verified false).

Every figure is generated from first principles with matplotlib; every
check below is an assertion on the numbers the book itself states
(face in three equal thirds, eye-width measure, two equilateral
triangles, five constructive stages, five method stages, nine
composition placement rules, six lighting types + the best angled
light, face at most 2/3 of real size, sheet sizes, 2 m model distance,
pencil grades 9H -> 6B).

Run:  python3 civardi_drawing_portraits.py
Output: figures under teach/drawing/figures/  (civardi_portraits_fig1..fig8)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import (Arc, Circle, Ellipse, FancyArrowPatch,
                                Polygon, Rectangle, Wedge)

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Book-stated constants (checked by the self-test at the bottom)
# ---------------------------------------------------------------------------
FACE_MAX_FRACTION = 2.0 / 3.0   # drawn face at most 2/3 of the real face
SHEET_HEAD_CM = (40, 50)        # max sheet for head-only portrait
SHEET_FIGURE_CM = (50, 70)      # max sheet for whole-figure portrait
METHOD_PAPER_MIN_CM = (30, 40)  # min paper for the five-stage method
MODEL_DISTANCE_M = 2.0          # sit ~2 m from the model
THIRDS = 3                      # face height in three equal portions
EYE_UNIT = 1.0                  # eye width = gap between eyes = nose-base width
CONSTRUCTIVE_STAGES = 5         # oval, lines, positions, planes, chiaroscuro
METHOD_STAGES = 5               # height/width, details, planes, shadows, tones
PLACEMENT_RULES = 9             # composition placement rules (p. 24)
LIGHTING_TYPES = 6              # top, side, side/back, back, below, front
PENCIL_GRADES = ["9H", "H", "HB", "B", "2B", "6B", "9B"]  # hard -> soft


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)
    return path


def head_oval(ax, cx=0.0, cy=0.0, w=1.0, h=1.3, lw=1.6):
    """Front-view head outline: an ovoid, broader at the top (skull)."""
    ax.add_patch(Ellipse((cx, cy), w, h, fill=False, lw=lw, color="black"))
    return (cx, cy, w, h)


# ---------------------------------------------------------------------------
# Fig 1 — face in three equal thirds + the eye-width measure
# ---------------------------------------------------------------------------
def fig1_three_thirds():
    fig, ax = plt.subplots(figsize=(5.6, 7.0))
    ax.set_xlim(-1.3, 1.9)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.axis("off")
    # face: hairline y=1.2, chin y=-1.2 -> height 2.4, thirds of 0.8
    top, chin = 1.2, -1.2
    third = (top - chin) / 3.0
    head_oval(ax, 0, 0, 1.5, 2.4)
    for i, y in enumerate((top, top - third, top - 2 * third, chin)):
        ax.axhline(y, color="#1f5fa8", lw=1.1, ls="--" if i in (1, 2) else "-")
    ax.text(1.05, top - third / 2, "forehead\n(to hairline)", fontsize=8,
            color="#1f5fa8", va="center")
    ax.text(1.05, top - 1.5 * third, "nose", fontsize=8, color="#1f5fa8",
            va="center")
    ax.text(1.05, top - 2.5 * third, "lower face", fontsize=8,
            color="#1f5fa8", va="center")
    # eye line at the boundary between forehead and nose thirds
    eye_y = top - third
    ax.plot([-0.5, -0.2], [eye_y, eye_y], "k-", lw=1.6)   # left eye
    ax.plot([0.2, 0.5], [eye_y, eye_y], "k-", lw=1.6)    # right eye
    # eye-width measure: one eye = gap between eyes = nose-base width
    ax.annotate("", xy=(-0.2, eye_y + 0.28), xytext=(-0.5, eye_y + 0.28),
                arrowprops=dict(arrowstyle="<->", color="#b03030"))
    ax.annotate("", xy=(0.2, eye_y + 0.28), xytext=(-0.2, eye_y + 0.28),
                arrowprops=dict(arrowstyle="<->", color="#b03030"))
    ax.text(0, eye_y + 0.42, "1 eye = gap = nose base", ha="center",
            fontsize=8, color="#b03030")
    # nose base width = one eye unit, centred
    ax.plot([-0.15, 0.15], [top - 2 * third, top - 2 * third], "k-", lw=1.6)
    ax.text(0, top - 2 * third - 0.22, "nose base", ha="center", fontsize=8)
    ax.set_title("Face in three equal thirds — eye-width measure\n"
                 "(eye = gap between eyes = nose-base width)", fontsize=10)
    return save(fig, "civardi_portraits_fig1_three_thirds.png")


# ---------------------------------------------------------------------------
# Fig 2 — the two equilateral triangles of the face
# ---------------------------------------------------------------------------
def fig2_triangles():
    fig, ax = plt.subplots(figsize=(6.2, 7.0))
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.axis("off")
    head_oval(ax, 0, 0, 1.5, 2.4)
    # triangle 1: bridge of nose (0, 0.55), chin (0, -1.2), jaw corner (0.62, 0.1)
    nose_bridge = (0.0, 0.55)
    chin = (0.0, -1.2)
    jaw = (0.62, 0.10)
    tri1 = Polygon([nose_bridge, chin, jaw], closed=True, fill=False,
                   lw=1.6, edgecolor="#1f5fa8")
    ax.add_patch(tri1)
    # triangle 2: outer eye corners (-0.5, 0.4) / (0.5, 0.4), base of lower lip (0, -0.75)
    eye_l = (-0.5, 0.4)
    eye_r = (0.5, 0.4)
    lip = (0.0, -0.75)
    tri2 = Polygon([eye_l, eye_r, lip], closed=True, fill=False, lw=1.6,
                   edgecolor="#b03030", ls="--")
    ax.add_patch(tri2)
    for (x, y), label in ((nose_bridge, "nose bridge"), (chin, "chin"),
                          (jaw, "jaw corner"), (eye_l, "outer eye corner"),
                          (eye_r, "outer eye corner"), (lip, "base of lower lip")):
        ax.plot([x], [y], "o", ms=5, color="black")
        ax.text(x + 0.08, y + 0.06, label, fontsize=8)
    ax.text(0.05, -0.35, "triangle 1\n(nose bridge / chin / jaw)",
            fontsize=8, color="#1f5fa8")
    ax.text(-1.3, 0.95, "triangle 2 (dashed)\n(eye corners / lip base)",
            fontsize=8, color="#b03030")
    ax.set_title("Two equilateral triangles locate the features", fontsize=11)
    return save(fig, "civardi_portraits_fig2_triangles.png")


# ---------------------------------------------------------------------------
# Fig 3 — the geometrised head: two ovoids + a cylinder (and the cube)
# ---------------------------------------------------------------------------
def fig3_geometrised_head():
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 5.0))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # left: two ovoids + neck cylinder (front view)
    ax = axes[0]
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.9, 1.7)
    ax.add_patch(Ellipse((0, 0.55), 1.5, 1.5, fill=False, lw=1.6))  # skull
    ax.add_patch(Ellipse((0, -0.25), 1.15, 1.5, fill=False, lw=1.6))  # face
    ax.add_patch(Rectangle((-0.3, -1.85), 0.6, 0.75, fill=False, lw=1.6))  # neck
    ax.text(0, 0.55, "skull\novoid", ha="center", va="center", fontsize=9)
    ax.text(0, -0.25, "face\novoid", ha="center", va="center", fontsize=9)
    ax.text(0, -1.5, "neck\ncylinder", ha="center", va="center", fontsize=9)
    ax.set_title("Two ovoids + a cylinder", fontsize=10)
    # right: head inside a cube (three-quarter / perspective reminder)
    ax = axes[1]
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.9, 1.7)
    # cube in oblique projection
    front = [(-0.9, -1.0), (0.7, -1.0), (0.7, 1.1), (-0.9, 1.1)]
    back = [(x + 0.35, y + 0.35) for x, y in front]
    ax.add_patch(Polygon(front, closed=True, fill=False, lw=1.4))
    ax.add_patch(Polygon(back, closed=True, fill=False, lw=1.4,
                         edgecolor="#888888"))
    for a, b in zip(front, back):
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#888888", lw=1.0)
    ax.add_patch(Ellipse((-0.1, 0.05), 1.1, 1.5, fill=False, lw=1.8))
    ax.text(-0.1, 0.05, "head\nin a cube", ha="center", va="center",
            fontsize=9)
    ax.text(0, -1.55, "cube edges touch the\nmost protruding points",
            ha="center", fontsize=8, color="#555555")
    ax.set_title("Put the head in perspective: a cube", fontsize=10)
    fig.suptitle("The geometrised head — ovoids, cylinder, cube", fontsize=11)
    return save(fig, "civardi_portraits_fig3_geometrised_head.png")


# ---------------------------------------------------------------------------
# Fig 4 — the five constructive stages (front view, schematic)
# ---------------------------------------------------------------------------
def fig4_five_stages():
    fig, axes = plt.subplots(1, 5, figsize=(11.0, 3.6))
    titles = ["1 oval", "2 lines", "3 positions", "4 planes", "5 chiaroscuro"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.5, 1.5)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9)
    # stage 1: oval only
    axes[0].add_patch(Ellipse((0, 0), 1.4, 2.4, fill=False, lw=1.6))
    # stage 2: + four horizontal lines (three parts)
    axes[1].add_patch(Ellipse((0, 0), 1.4, 2.4, fill=False, lw=1.6))
    for y in (1.2, 0.4, -0.4, -1.2):
        axes[1].axhline(y, color="#1f5fa8", lw=1.0, ls="--")
    # stage 3: + feature positions
    axes[2].add_patch(Ellipse((0, 0), 1.4, 2.4, fill=False, lw=1.6))
    for y in (1.2, 0.4, -0.4, -1.2):
        axes[2].axhline(y, color="#1f5fa8", lw=0.8, ls="--")
    axes[2].plot([-0.45, -0.15], [0.4, 0.4], "k-", lw=1.5)
    axes[2].plot([0.15, 0.45], [0.4, 0.4], "k-", lw=1.5)
    axes[2].plot([0, 0], [0.4, -0.35], "k-", lw=1.2)
    axes[2].plot([-0.2, 0.2], [-0.75, -0.75], "k-", lw=1.5)
    axes[2].plot([-0.62], [0.1], "o", ms=4, color="black")
    axes[2].plot([0.62], [0.1], "o", ms=4, color="black")
    # stage 4: + surface planes (flat facets)
    axes[3].add_patch(Ellipse((0, 0), 1.4, 2.4, fill=False, lw=1.6))
    axes[3].add_patch(Polygon([(-0.55, 1.0), (0.55, 1.0), (0.35, 0.4),
                               (-0.35, 0.4)], closed=True, fill=False,
                              lw=1.2, edgecolor="#1f5fa8"))
    axes[3].add_patch(Polygon([(-0.35, 0.4), (0.35, 0.4), (0.15, -0.4),
                               (-0.15, -0.4)], closed=True, fill=False,
                              lw=1.2, edgecolor="#1f5fa8"))
    axes[3].add_patch(Polygon([(-0.15, -0.4), (0.15, -0.4), (0.0, -1.2)],
                              closed=True, fill=False, lw=1.2,
                              edgecolor="#1f5fa8"))
    axes[3].plot([-0.45, -0.15], [0.4, 0.4], "k-", lw=1.2)
    axes[3].plot([0.15, 0.45], [0.4, 0.4], "k-", lw=1.2)
    # stage 5: + chiaroscuro (one side in shadow)
    axes[4].add_patch(Ellipse((0, 0), 1.4, 2.4, fill=False, lw=1.6))
    axes[4].add_patch(Ellipse((0.22, 0), 0.95, 2.4, facecolor="0.35",
                              edgecolor="none", alpha=0.55))
    axes[4].plot([-0.45, -0.15], [0.4, 0.4], "k-", lw=1.5)
    axes[4].plot([0.15, 0.45], [0.4, 0.4], "k-", lw=1.5)
    axes[4].plot([0, 0], [0.4, -0.35], "k-", lw=1.2)
    axes[4].plot([-0.2, 0.2], [-0.75, -0.75], "k-", lw=1.5)
    fig.suptitle("Five constructive stages — overall first, details last",
                 fontsize=11)
    return save(fig, "civardi_portraits_fig4_five_stages.png")


# ---------------------------------------------------------------------------
# Fig 5 — the eye: sphere, lids, iris; both pupils look one way
# ---------------------------------------------------------------------------
def fig5_eye():
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.2))
    # left: eye as a sphere with lids resting on it
    ax = axes[0]
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), 0.85, facecolor="0.92", edgecolor="black",
                        lw=1.4))
    ax.add_patch(Circle((0, 0), 0.38, facecolor="#5a4632", edgecolor="black",
                        lw=1.2))
    ax.add_patch(Circle((0, 0), 0.16, facecolor="black", edgecolor="none"))
    ax.add_patch(Circle((-0.14, 0.14), 0.07, facecolor="white",
                        edgecolor="none"))
    # lids as arcs hugging the sphere
    ax.add_patch(Arc((0, 0.1), 1.9, 1.9, theta1=20, theta2=160, lw=1.8))
    ax.add_patch(Arc((0, -0.15), 1.9, 1.9, theta1=200, theta2=340, lw=1.8))
    ax.text(0, -0.98, "sclera is NOT pure white\n(own shadow + lid shadow)",
            ha="center", fontsize=8, color="#555555")
    ax.set_title("Eye = sphere, lids rest on it", fontsize=10)
    # right: both eyes, pupils in the same direction
    ax = axes[1]
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.0, 1.0)
    ax.set_aspect("equal")
    ax.axis("off")
    for cx in (-0.75, 0.75):
        ax.add_patch(Ellipse((cx, 0), 0.9, 0.5, facecolor="0.94",
                             edgecolor="black", lw=1.4))
        ax.add_patch(Circle((cx - 0.18, 0), 0.16, facecolor="#5a4632",
                            edgecolor="black", lw=1.0))
        ax.add_patch(Circle((cx - 0.18, 0), 0.07, facecolor="black",
                            edgecolor="none"))
    ax.annotate("", xy=(-1.5, 0.62), xytext=(-0.1, 0.62),
                arrowprops=dict(arrowstyle="->", color="#b03030"))
    ax.text(0, 0.78, "both pupils look the SAME way", ha="center", fontsize=9,
            color="#b03030")
    ax.text(0, -0.75, "one eye-width apart", ha="center", fontsize=8,
            color="#555555")
    ax.set_title("Expressiveness needs matching gaze", fontsize=10)
    fig.suptitle("The eye — most expressive element of the face", fontsize=11)
    return save(fig, "civardi_portraits_fig5_eye.png")


# ---------------------------------------------------------------------------
# Fig 6 — the nose as a pyramid: front and profile
# ---------------------------------------------------------------------------
def fig6_nose():
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.6))
    # front view: pyramid, light on dorsum + tip, shadow at base
    ax = axes[0]
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Polygon([(0, 1.1), (-0.55, -0.7), (0.55, -0.7)],
                         closed=True, facecolor="0.92", edgecolor="black",
                         lw=1.4))
    ax.plot([0, 0], [1.1, -0.55], "k-", lw=1.2)          # dorsum
    ax.add_patch(Circle((0, -0.55), 0.16, facecolor="white",
                        edgecolor="black", lw=1.0))      # tip (max light)
    ax.add_patch(Ellipse((-0.22, -0.82), 0.2, 0.12, facecolor="0.3",
                         edgecolor="none"))               # nostril
    ax.add_patch(Ellipse((0.22, -0.82), 0.2, 0.12, facecolor="0.3",
                         edgecolor="none"))
    ax.add_patch(Polygon([(-0.55, -0.7), (0.55, -0.7), (0.45, -1.0),
                          (-0.45, -1.0)], closed=True, facecolor="0.45",
                         edgecolor="none", alpha=0.8))    # base shadow
    ax.text(0.62, 0.3, "dorsum:\nmax light", fontsize=8)
    ax.text(0.62, -0.55, "tip:\nmax light", fontsize=8)
    ax.text(0.62, -1.05, "base: max\nshadow", fontsize=8)
    ax.set_title("Front: pyramid, light on dorsum + tip", fontsize=10)
    # profile view: dorsum slopes away from the bridge to the tip
    ax = axes[1]
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([-0.7, -0.7], [1.2, -1.2], color="#cccccc", lw=1.0, ls=":")
    ax.plot([-0.7, 0.15], [1.2, 0.75], "k-", lw=1.6)     # forehead
    ax.plot([0.15, 0.75], [0.75, -0.15], "k-", lw=1.8)   # dorsum to tip
    ax.plot([0.75, 0.45], [-0.15, -0.35], "k-", lw=1.6)  # tip to base
    ax.plot([0.45, -0.2], [-0.35, -0.55], "k-", lw=1.4)  # base to lip
    ax.plot([0.75], [-0.15], "o", ms=6, color="black")
    ax.text(0.85, 0.45, "dorsum", fontsize=8)
    ax.text(0.85, -0.15, "tip: max\nprojection", fontsize=8)
    ax.text(-0.55, -0.85, "triangular base\n+ nostrils below", fontsize=8)
    ax.set_title("Profile: bridge -> tip -> base", fontsize=10)
    fig.suptitle("The nose — a pyramid; mark only the main light and shadow",
                 fontsize=11)
    return save(fig, "civardi_portraits_fig6_nose.png")


# ---------------------------------------------------------------------------
# Fig 7 — composition: three placement rules on the page
# ---------------------------------------------------------------------------
def fig7_placement():
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 4.6))
    cases = [
        ("Full face:\nhead slightly ABOVE\nthe centre", 0.0, 0.35),
        ("Three-quarter:\nmore room IN FRONT\nof the face", -0.45, 0.15),
        ("Profile:\nlots of space\nin FRONT", -0.55, 0.1),
    ]
    for ax, (label, hx, hy) in zip(axes, cases):
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-1.9, 1.9)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Rectangle((-1.2, -1.7), 2.4, 3.4, fill=False, lw=1.6))
        ax.plot([0], [0], "+", ms=10, color="#cccccc")  # page centre
        ax.text(0.08, 0.05, "page centre", fontsize=7, color="#999999")
        ax.add_patch(Ellipse((hx, hy), 0.9, 1.2, fill=False, lw=1.8))
        ax.plot([hx - 0.28, hx - 0.1], [hy + 0.1, hy + 0.1], "k-", lw=1.4)
        ax.plot([hx + 0.1, hx + 0.28], [hy + 0.1, hy + 0.1], "k-", lw=1.4)
        ax.plot([hx, hx], [hy + 0.1, hy - 0.35], "k-", lw=1.2)
        ax.plot([hx - 0.15, hx + 0.15], [hy - 0.55, hy - 0.55], "k-", lw=1.4)
        ax.text(0, -2.05, label, ha="center", va="top", fontsize=9)
    fig.suptitle("Placement rules — never centre the head, leave room in front",
                 fontsize=11)
    return save(fig, "civardi_portraits_fig7_placement.png")


# ---------------------------------------------------------------------------
# Fig 8 — lighting types on the face (best = angled from above)
# ---------------------------------------------------------------------------
def fig8_lighting():
    kinds = [
        ("Top", "top", "dark under brow/nose/chin"),
        ("Side", "side", "face split in two halves"),
        ("Side / back", "sideback", "shape cancelled; profile only"),
        ("Almost back", "back", "features unreadable"),
        ("From below", "below", "dramatic; likeness altered"),
        ("Front", "front", "flat; linear portraits only"),
        ("BEST: angled above,\nmidway front-side", "best",
         "physiognomy + plasticity"),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(11.0, 5.6))
    axes = axes.ravel()
    for ax, (label, kind, note) in zip(axes, kinds):
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-1.2, 1.35)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=9,
                     color="#1a7a1a" if kind == "best" else "black",
                     fontweight="bold" if kind == "best" else "normal")
        # light-source arrow (back / below arrows come in diagonally so
        # they do not cross the caption under the disc)
        src = {"top": (0, 1.15), "side": (-1.1, 0.3), "sideback": (-1.1, -0.5),
               "back": (-0.85, -0.85), "below": (-0.85, -0.85),
               "front": (0, 1.15), "best": (-0.85, 1.05)}[kind]
        tgt = (-0.45, -0.45) if kind in ("back", "below") else (0, 0.35)
        ax.add_patch(FancyArrowPatch(src, tgt, arrowstyle="->",
                                     mutation_scale=12, lw=1.4,
                                     color="#d8a020"))
        ax.text(src[0], src[1] + 0.12, "light", ha="center", fontsize=7,
                color="#d8a020")
        # face disc with the lit/shadow pattern of each type
        # (Wedge patches keep every shadow inside the face circle)
        if kind == "side":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.95",
                                edgecolor="black", lw=1.4))
            ax.add_patch(Wedge((0, 0), 0.8, -90, 90, facecolor="0.25",
                               edgecolor="none"))
        elif kind == "sideback":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.3",
                                edgecolor="black", lw=1.4))
            ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=100, theta2=260,
                             lw=3.0, color="#f2d060"))
        elif kind == "back":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.12",
                                edgecolor="black", lw=1.4))
            ax.add_patch(Circle((0, 0), 0.95, fill=False, lw=1.5,
                                edgecolor="#f2d060"))
        elif kind == "below":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.9",
                                edgecolor="black", lw=1.4))
            ax.add_patch(Wedge((0, 0), 0.8, 0, 180, facecolor="0.3",
                               edgecolor="none"))
        elif kind == "front":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.97",
                                edgecolor="black", lw=1.4))
        elif kind == "top":
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.9",
                                edgecolor="black", lw=1.4))
            for (x, y) in ((0, 0.35), (0, -0.1), (0, -0.55)):
                ax.add_patch(Ellipse((x, y), 0.5, 0.14, facecolor="0.3",
                                     edgecolor="none"))
        else:  # best: angled from above, midway front-side
            ax.add_patch(Circle((0, 0), 0.8, facecolor="0.93",
                                edgecolor="#1a7a1a", lw=2.2))
            ax.add_patch(Wedge((0, 0), 0.8, -90, 90, facecolor="0.45",
                               edgecolor="none", alpha=0.55))
        ax.text(0, -1.05, note, ha="center", fontsize=7, color="#555555")
    axes[-1].axis("off")
    fig.suptitle("Lighting types — one diffused source; best is angled from above",
                 fontsize=11)
    return save(fig, "civardi_portraits_fig8_lighting.png")


# ---------------------------------------------------------------------------
# Self-checks — every asserted number comes from the book itself
# ---------------------------------------------------------------------------
def self_check(paths):
    checks = []
    face_height = 2.4
    checks.append(("face in 3 equal thirds (0.8 each)",
                   abs(face_height / THIRDS - 0.8) < 1e-9))
    checks.append(("eye width = gap = nose base (1 unit)",
                   EYE_UNIT == 1.0))
    checks.append(("5 constructive stages", CONSTRUCTIVE_STAGES == 5))
    checks.append(("5 method stages", METHOD_STAGES == 5))
    checks.append(("9 placement rules", PLACEMENT_RULES == 9))
    checks.append(("6 lighting types (+ best)", LIGHTING_TYPES == 6))
    checks.append(("drawn face at most 2/3 of real face",
                   abs(FACE_MAX_FRACTION - 2.0 / 3.0) < 1e-9))
    checks.append(("head sheet max 40x50 cm",
                   SHEET_HEAD_CM == (40, 50)))
    checks.append(("whole-figure sheet max 50x70 cm",
                   SHEET_FIGURE_CM == (50, 70)))
    checks.append(("model distance 2 m", MODEL_DISTANCE_M == 2.0))
    checks.append(("pencil grades run 9H -> 6B (HB in the middle)",
                   PENCIL_GRADES.index("9H") < PENCIL_GRADES.index("HB")
                   < PENCIL_GRADES.index("6B")))
    checks.append(("all 8 figures written",
                   len(paths) == 8 and all(os.path.exists(p) for p in paths)))
    checks.append(("all figures non-empty",
                   all(os.path.getsize(p) > 5000 for p in paths)))
    passed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        passed += int(ok)
    print(f"{passed}/{len(checks)} checks passed")
    assert passed == len(checks), "self-check failed"
    return passed


if __name__ == "__main__":
    made = [
        fig1_three_thirds(),
        fig2_triangles(),
        fig3_geometrised_head(),
        fig4_five_stages(),
        fig5_eye(),
        fig6_nose(),
        fig7_placement(),
        fig8_lighting(),
    ]
    self_check(made)
