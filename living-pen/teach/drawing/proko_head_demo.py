#!/usr/bin/env python3
"""Proko / Loomis head construction — companion demo for the Living Pen lesson.

Original code written for this lesson from the article's own procedure
(Stan Prokopenko, "How to Draw the Head from Any Angle", 2012, Scribd
doc 481357882). Nothing copied from Proko or Loomis: the geometry below
is our own implementation of the six steps the article describes.

The article's procedure (in our words):
  1. Circle for the cranium (a perfect circle).
  2. Oval for the flat side plane: height is always 2/3 of the circle's
     height; its top is found by dividing the centre-to-top distance
     into thirds (top of the oval = 2/3 of the radius above centre),
     same at the bottom. Its width depends on the left/right turn.
  3. Up/down tilt shown by an angle along the side plane (ear-to-brow).
  4. Brow curve; the same curve at the base of the vertical line gives
     the bottom of the nose; the same curve from the top of the oval
     gives the hairline.
  5. Face in thirds (hairline / brow / nose / chin): double the
     brow-to-nose distance to find the chin.
  6. Attach the jaw: major angles from the brow to the side plane,
     ending about halfway into the oval.

  Anchoring (reconstruction, see Honesty Notes in the lesson): the
  brow line sits on the ball's centre line, so with one third = R/2
  the hairline is at +R/2, the nose at -R/2 and the chin at -R, the
  bottom of the ball. The article's prose states only the relative
  rules (thirds, doubling, oval = 2/3); the absolute anchoring is the
  standard Loomis layout the article's video demonstrates.

Outputs (next to this script):
  proko-head-fig1-construction.png  — the full construction, 3/4 view
  proko-head-fig2-tilt.png          — up / level / down tilt
  proko-head-fig3-box.png           — head as an elongated box
  proko-head-fig4-six-steps.png     — the six steps as a strip
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
R = 1.0  # cranium radius; every other length is derived from it


# ---------------------------------------------------------------- geometry
def oval_geometry():
    """Side-plane oval: height = 2/3 of the circle height.

    Centre-to-top is R; divided into thirds, the top of the oval sits
    one third down from the top, i.e. at y = +2R/3. Same at the bottom.
    """
    top = 2 * R / 3
    bottom = -2 * R / 3
    return top, bottom, top - bottom  # height = 4R/3 = 2/3 of diameter 2R


def face_thirds(brow_y, nose_y):
    """Hairline / brow / nose / chin in (nearly) perfect thirds.

    Article: draw the nose curve at the base of the vertical line, then
    double that (brow-to-nose) distance to find the chin; the same curve
    from the top of the oval gives the hairline.
    """
    d = nose_y - brow_y  # negative: nose is below the brow
    chin_y = brow_y + 2 * d
    hair_y = brow_y - d  # one third above the brow
    return hair_y, brow_y, nose_y, chin_y


def draw_construction(ax, turn=0.45, tilt_deg=-8.0, show_labels=True):
    """Draw one Loomis/Proko head construction.

    turn: 0 = front view (side plane a sliver at the edge),
          1 = full profile (side plane takes the whole head).
    tilt_deg: negative = head tilted down, positive = tilted up.
    """
    tilt = math.radians(tilt_deg)
    oval_top, oval_bottom, oval_h = oval_geometry()

    # --- 1. cranium: a perfect circle -----------------------------------
    ax.add_patch(Circle((0, 0), R, fill=False, lw=2.0, color="#1a1a1a"))

    # --- 2. side-plane oval ----------------------------------------------
    # Width grows with the turn; the oval's near edge sits at the
    # forehead corner (front plane meets side plane).
    oval_rx = 0.12 + 0.55 * turn
    oval_cx = R - oval_rx - 0.15 * (1 - turn)
    ax.add_patch(
        Ellipse((oval_cx, 0), 2 * oval_rx, oval_h,
                fill=False, lw=1.6, color="#b3261e")
    )
    # centre line of the head (vertical axis, tilted with the head)
    dx = math.sin(tilt) * R
    dy = math.cos(tilt) * R
    ax.plot([-dx, dx], [dy, -dy], color="#1a1a1a", lw=1.2, ls="--")

    # --- 3. tilt angle: ear-to-brow line along the side plane -----------
    ear = (oval_cx, -0.25)
    brow_end = (oval_cx - 0.10 * math.cos(tilt),
                0.05 + 0.10 * math.sin(tilt))
    ax.plot([ear[0], brow_end[0]], [ear[1], brow_end[1]],
            color="#7a4a00", lw=2.0)
    ax.annotate("", xy=brow_end, xytext=ear,
                arrowprops=dict(arrowstyle="->", color="#7a4a00", lw=1.4))
    ax.plot([ear[0]], [ear[1]], marker="o", ms=3.5, color="#7a4a00")
    if show_labels:
        ax.text(1.02, -0.62, "tilt: ear→brow\nangle (up/down)",
                fontsize=7.5, color="#7a4a00", va="center")

    # --- 4+5. brow / nose / hairline curves and the chin ----------------
    # Brow on the ball's centre line; one third = R/2, so the nose is
    # one third below the brow, the hairline one third above, and the
    # chin (double the brow-to-nose distance) at the ball's bottom.
    brow_y = 0.0
    nose_y = brow_y - R / 2
    hair_y, brow_y, nose_y, chin_y = face_thirds(brow_y, nose_y)

    def curve(y, label=None, color="#1a1a1a", lw=1.6):
        # A shallow curve across the front plane, following the tilt.
        # Kept inside the ball (amplitude 0.85) so it never sticks out.
        xs = []
        ys = []
        for t in range(-48, 49, 4):
            a = math.radians(t)
            x0 = math.sin(a) * 0.85
            y0 = y - 0.08 * (1 - math.cos(a))
            x = x0 * math.cos(tilt) - (y0 - y) * math.sin(tilt)
            yy = x0 * math.sin(tilt) + (y0 - y) * math.cos(tilt) + y
            xs.append(x)
            ys.append(yy)
        ax.plot(xs, ys, color=color, lw=lw)
        if label and show_labels:
            ax.text(1.02, y, label, fontsize=7.5, va="center")

    curve(hair_y, "hairline", color="#31572c")
    curve(brow_y, "brow", color="#1a1a1a", lw=2.0)
    curve(nose_y, "nose bottom", color="#1a1a1a")
    ax.plot([0], [chin_y], marker="o", ms=4, color="#b3261e")
    if show_labels:
        ax.text(1.02, chin_y, "chin\n(2× brow→nose)", fontsize=7.5,
                va="center", color="#b3261e")

    # --- thirds brackets on the left -------------------------------------
    for y0, y1, name in ((hair_y, brow_y, "⅓"), (brow_y, nose_y, "⅓"),
                         (nose_y, chin_y, "⅓")):
        ax.plot([-1.28, -1.28], [y0, y1], color="#31572c", lw=1.2)
        ax.text(-1.34, (y0 + y1) / 2, name, fontsize=7,
                ha="right", va="center", color="#31572c")

    # --- 6. jaw: major angles from brow to the side plane ----------------
    # Front edge: brow corner down the cheek to the chin. Back edge:
    # chin up to the jaw angle, ending about halfway into the oval,
    # then a short line up the side plane toward the ear.
    jaw_front = [(-0.88, brow_y + 0.02), (-0.68, -0.62), (0.0, chin_y)]
    jaw_back = [(0.0, chin_y), (oval_cx - 0.05, -0.72), (oval_cx + 0.05, -0.35)]
    ax.plot([p[0] for p in jaw_front], [p[1] for p in jaw_front],
            color="#1a1a1a", lw=1.8)
    ax.plot([p[0] for p in jaw_back], [p[1] for p in jaw_back],
            color="#1a1a1a", lw=1.8)
    if show_labels:
        ax.text(-1.28, chin_y - 0.30, "jaw ends ~halfway\ninto the oval",
                fontsize=7, color="#1a1a1a")

    ax.set_aspect("equal")
    ax.set_xlim(-1.55, 1.85)
    ax.set_ylim(-1.75, 1.45)
    ax.axis("off")
    return dict(oval_top=oval_top, oval_bottom=oval_bottom, oval_h=oval_h,
                hair_y=hair_y, brow_y=brow_y, nose_y=nose_y, chin_y=chin_y)


# ---------------------------------------------------------------- figures
def fig_construction(path):
    fig, ax = plt.subplots(figsize=(7.2, 7.6))
    g = draw_construction(ax, turn=0.45, tilt_deg=-8.0)
    ax.set_title("Proko / Loomis head — full construction (3/4 view, slight down tilt)",
                 fontsize=11)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return g


def fig_tilt(path):
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 4.2))
    for ax, (tilt, title) in zip(axes, ((-14, "tilted down"),
                                        (0, "level"),
                                        (14, "tilted up"))):
        draw_construction(ax, turn=0.35, tilt_deg=tilt, show_labels=False)
        ax.set_title(f"{title}  ({tilt:+d}° ear→brow)", fontsize=10)
    fig.suptitle("Up / down tilt = the angle of the ear-to-brow line",
                 fontsize=11)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_box(path):
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    # Elongated box: front plane (face) + side plane, in perspective.
    front = [(-0.7, 1.0), (0.7, 1.0), (0.7, -1.3), (-0.7, -1.3)]
    side = [(0.7, 1.0), (1.25, 0.72), (1.25, -1.05), (0.7, -1.3)]
    top = [(-0.7, 1.0), (0.7, 1.0), (1.25, 0.72), (-0.15, 0.72)]
    ax.add_patch(Polygon(front, closed=True, fill=False, lw=2.0,
                         color="#1a1a1a"))
    ax.add_patch(Polygon(side, closed=True, fill=False, lw=1.6,
                         color="#b3261e"))
    ax.add_patch(Polygon(top, closed=True, fill=False, lw=1.2,
                         color="#31572c"))
    # Front-plane angles (hairline, brow, nose, lips, chin) all parallel.
    for y, name in ((0.62, "hairline"), (0.22, "brow"), (-0.28, "nose"),
                    (-0.72, "lips"), (-1.12, "chin")):
        ax.plot([-0.7, 0.7], [y, y - 0.18], color="#1a1a1a", lw=1.4)
        ax.text(-0.78, y, name, fontsize=8, ha="right", va="center")
    # Side-plane angle: brow-to-ear, same angle as the box's side edge.
    ax.plot([0.7, 1.25], [0.22, 0.02], color="#b3261e", lw=2.2)
    ax.text(1.32, 0.12, "brow→ear =\nside-plane angle",
            fontsize=8, color="#b3261e", va="center")
    ax.text(0.0, 1.35, "Think of the head as a simple elongated box",
            fontsize=11, ha="center")
    ax.set_aspect("equal")
    ax.set_xlim(-1.9, 2.3)
    ax.set_ylim(-1.6, 1.6)
    ax.axis("off")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_steps(path):
    fig, axes = plt.subplots(2, 3, figsize=(11, 7.4))
    titles = ["1. Circle (cranium)", "2. Oval (side plane)",
              "3. Tilt angle", "4. Brow → nose curve",
              "5. Double it → chin", "6. Attach the jaw"]
    for i, ax in enumerate(axes.flat):
        if i >= 1:
            ax.add_patch(Circle((0, 0), R, fill=False, lw=1.6,
                                color="#1a1a1a"))
        if i >= 2:
            ot, ob, oh = oval_geometry()
            ax.add_patch(Ellipse((0.55, 0), 0.9, oh, fill=False, lw=1.4,
                                 color="#b3261e"))
        if i >= 3:
            ax.plot([0.55, 0.45], [-0.25, 0.05], color="#7a4a00", lw=2.0)
        if i >= 4:
            ax.plot([-0.9, 0.9], [0.0, 0.0], color="#1a1a1a", lw=1.6)
            ax.plot([-0.9, 0.9], [-0.5, -0.5], color="#1a1a1a", lw=1.6)
        if i >= 5:
            ax.plot([0], [-1.0], marker="o", ms=4, color="#b3261e")
            ax.plot([-0.88, -0.68, 0.0], [0.02, -0.62, -1.0],
                    color="#1a1a1a", lw=1.4)
            ax.plot([0.0, 0.50, 0.60], [-1.0, -0.72, -0.35],
                    color="#1a1a1a", lw=1.4)
        ax.set_aspect("equal")
        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-1.5, 1.4)
        ax.axis("off")
        ax.set_title(titles[i], fontsize=10)
    fig.suptitle("The six steps, in order — big shapes first, details last",
                 fontsize=12)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------- main
def main():
    g = fig_construction(os.path.join(HERE, "proko-head-fig1-construction.png"))
    fig_tilt(os.path.join(HERE, "proko-head-fig2-tilt.png"))
    fig_box(os.path.join(HERE, "proko-head-fig3-box.png"))
    fig_steps(os.path.join(HERE, "proko-head-fig4-six-steps.png"))

    # ---- assertions: the article's own measurements, checked ----------
    ot, ob, oh = oval_geometry()
    assert abs(oh - (2.0 / 3.0) * (2 * R)) < 1e-9, "oval height != 2/3 circle height"
    assert abs(ot - 2 * R / 3) < 1e-9, "oval top != 2R/3"
    assert abs(ob + 2 * R / 3) < 1e-9, "oval bottom != -2R/3"
    # thirds: hairline-brow == brow-nose == nose-chin
    d1 = g["hair_y"] - g["brow_y"]
    d2 = g["brow_y"] - g["nose_y"]
    d3 = g["nose_y"] - g["chin_y"]
    assert abs(d1 - d2) < 1e-9 and abs(d2 - d3) < 1e-9, "face thirds not equal"
    # chin = double the brow-to-nose distance below the brow
    assert abs(g["chin_y"] - (g["brow_y"] - 2 * (g["brow_y"] - g["nose_y"]))) < 1e-9
    print(f"oval: top={ot:.3f} bottom={ob:.3f} height={oh:.3f} "
          f"(2/3 of circle height {2 * R:.3f} = {4 * R / 3:.3f})")
    print(f"thirds: hairline {g['hair_y']:.3f} brow {g['brow_y']:.3f} "
          f"nose {g['nose_y']:.3f} chin {g['chin_y']:.3f} "
          f"(each third = {d1:.3f})")
    for name in ("proko-head-fig1-construction.png",
                 "proko-head-fig2-tilt.png",
                 "proko-head-fig3-box.png",
                 "proko-head-fig4-six-steps.png"):
        p = os.path.join(HERE, name)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"missing {name}"
        print(f"figure OK: {name} ({os.path.getsize(p)} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
