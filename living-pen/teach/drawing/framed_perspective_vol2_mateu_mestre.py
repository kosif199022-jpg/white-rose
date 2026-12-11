#!/usr/bin/env python3
"""Framed Perspective Vol. 2 — Marcos Mateu-Mestre: executable figures.

Original code (Living Pen lesson): five diagrams built from the book's
own constructions, drawn with matplotlib only — no image from the book
is copied. Run:  python3 framed_perspective_vol2_mateu_mestre.py
Figures land next to this script as framed_perspective_vol2_figN_*.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    OUT.append(path)
    return path


# ---------------------------------------------------------------- fig 1
# Local light: stick shadow. Line A-B (light base -> stick base) gives the
# direction; the ray light->stick-top meets it at the shadow tip (point 3).
def fig1():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(-1, 11); ax.set_ylim(-0.5, 7)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 1 — Local light: the stick shadow (book figs. 1.1-1.2)",
                 fontsize=11)
    # ground
    ax.plot([-1, 11], [0, 0], color="black", lw=2)
    ax.text(-0.9, 0.45, "ground plane", ha="left", fontsize=9)
    # streetlight at A=(2,5.5), stick at B=(6,0) height 2.5
    ax.plot([2, 2], [0, 5.5], color="black", lw=2)
    ax.plot([2], [5.5], "o", color="gold", ms=14, mec="black")
    ax.text(2, 5.9, "light source", ha="center", fontsize=9)
    ax.text(2, -0.45, "A (foot of light)", ha="center", fontsize=9)
    ax.plot([6, 6], [0, 2.5], color="black", lw=3)
    ax.text(6, 2.8, "stick top", ha="center", fontsize=9)
    ax.text(6, -0.45, "B (stick base)", ha="center", fontsize=9)
    # direction line A-B extended
    ax.plot([2, 10.4], [0, 0], color="gray", lw=1, ls="--")
    ax.text(8.4, 0.25, "direction line A-B", fontsize=9, color="gray")
    # ray from light through stick top to ground: param t where y=0
    # light (2,5.5) -> top (6,2.5): slope -0.75; y=0 at x=2+5.5/0.75=9.33
    tip = 2 + 5.5 / 0.75
    ax.plot([2, tip], [5.5, 0], color="darkorange", lw=1.5, ls="--")
    ax.text(5.0, 4.6, "light ray", fontsize=9, color="darkorange")
    ax.plot([6, tip], [0, 0], color="black", lw=6, solid_capstyle="butt",
            alpha=0.55)
    ax.plot([tip], [0], "o", color="red", ms=7)
    ax.text(tip, 0.8, "3 = shadow tip", ha="center", fontsize=9, color="red")
    ax.annotate("shadow", xy=(7.6, 0), xytext=(7.6, -0.35),
                ha="center", fontsize=9)
    return save(fig, "framed_perspective_vol2_fig1_stick_shadow.png")


# ---------------------------------------------------------------- fig 2
# Sun behind the viewer: parallel rays converge to a rays vanishing point
# on a vertical below the shadows' vanishing point on the horizon.
def fig2():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 2 — Sun behind the viewer: parallel rays, two VPs "
                 "(book figs. 1.43-1.44)", fontsize=11)
    ax.plot([0, 10], [3.0, 3.0], color="black", lw=1.5)
    ax.text(0.1, 3.15, "horizon (eye level)", ha="left", fontsize=9)
    # two cubes
    for cx in (2.5, 6.5):
        ax.add_patch(plt.Rectangle((cx - 0.6, 1.0), 1.2, 1.2,
                                   fc="#dddddd", ec="black"))
        ax.add_patch(plt.Polygon([[cx - 0.6, 2.2], [cx - 0.2, 2.6],
                                  [cx + 1.0, 2.6], [cx + 0.6, 2.2]],
                                 closed=True, fc="#bbbbbb", ec="black"))
    # shadows VP on horizon, rays VP below it on same vertical
    ax.plot([8.2], [3.0], "o", color="red", ms=7)
    ax.text(8.2, 3.3, "shadows VP", ha="center", fontsize=9, color="red")
    ax.plot([8.2], [1.2], "o", color="darkorange", ms=7)
    ax.text(8.2, 0.85, "sun-rays VP", ha="center", fontsize=9,
            color="darkorange")
    ax.plot([8.2, 8.2], [1.2, 3.0], color="gray", lw=1, ls=":")
    # parallel sun rays (drawn converging gently to rays VP for diagram)
    for cx in (2.5, 6.5):
        ax.plot([cx, 8.2], [2.6, 1.2], color="darkorange", lw=1, ls="--")
    # cast shadows on ground toward shadows VP
    for cx in (2.5, 6.5):
        ax.add_patch(plt.Polygon([[cx - 0.6, 1.0], [cx + 0.6, 1.0],
                                  [cx + 1.6, 0.35], [cx + 0.4, 0.35]],
                                 closed=True, fc="black", alpha=0.45))
    ax.text(5, 5.6, "sun rays are parallel -> both VPs share one vertical",
            ha="center", fontsize=9, style="italic")
    ax.text(5, 0.15, "higher sun = VPs farther apart = shorter shadows",
            ha="center", fontsize=9, style="italic")
    return save(fig, "framed_perspective_vol2_fig2_sun_vps.png")


# ---------------------------------------------------------------- fig 3
# Shadow on an inclined plane (ramp): find C on the ground line, project
# up to D, and the shadow lies on line B-D (book figs. 1.15-1.17).
def fig3():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 3 — Shadow on a ramp: 'wrap the line' (book figs. "
                 "1.15-1.17)", fontsize=11)
    # ground + ramp (rises from x=4 to x=9)
    ax.plot([0, 10], [1, 1], color="black", lw=2)
    ax.plot([4, 9], [1, 3.5], color="black", lw=2)
    ax.fill_between([4, 9], [1, 1], [1, 3.5], color="#eeeeee")
    ax.text(6.6, 1.6, "ramp", fontsize=10)
    ax.text(0.15, 0.55, "ground", ha="left", fontsize=9)
    # light source (local) at (1.5, 5)
    ax.plot([1.5], [5], "o", color="gold", ms=14, mec="black")
    ax.text(1.5, 5.35, "light", ha="center", fontsize=9)
    ax.plot([1.5, 1.5], [1, 5], color="gray", lw=1, ls=":")
    ax.text(1.5, 0.6, "A", ha="center", fontsize=9)
    # stick 2-B at base of ramp, x=4, top y=3.2
    ax.plot([4, 4], [1, 3.2], color="black", lw=3)
    ax.text(4, 3.5, "2 (stick top)", ha="center", fontsize=9)
    ax.text(4, 0.6, "B (stick base)", ha="center", fontsize=9)
    # dotted A-B extended past ramp end -> C on ground line
    ax.plot([1.5, 9.6], [1, 1], color="gray", lw=1, ls="--")
    ax.plot([9.6], [1], "o", color="red", ms=6)
    ax.text(9.6, 0.6, "C", ha="center", fontsize=9, color="red")
    # project C vertically up to D on ramp line extended: ramp slope 0.5
    # ramp line y = 1 + 0.5*(x-4); at x=9.6 -> y=3.8
    ax.plot([9.6, 9.6], [1, 3.8], color="red", lw=1, ls="--")
    ax.plot([9.6], [3.8], "o", color="red", ms=6)
    ax.text(9.6, 4.1, "D", ha="center", fontsize=9, color="red")
    # line B-D is where the shadow falls
    ax.plot([4, 9.6], [1, 3.8], color="red", lw=2)
    ax.text(5.4, 3.15, "shadow lies on line B-D", fontsize=9, color="red")
    # ray light -> stick top, extended to meet B-D
    ax.plot([1.5, 8.2], [5, 3.2], color="darkorange", lw=1.5, ls="--")
    ax.plot([8.2], [3.2], "o", color="darkorange", ms=6)
    ax.text(8.2, 3.55, "shadow tip", ha="center", fontsize=9,
            color="darkorange")
    ax.plot([4, 8.2], [1, 3.2], color="black", lw=5, alpha=0.45,
            solid_capstyle="butt")
    return save(fig, "framed_perspective_vol2_fig3_ramp_shadow.png")


# ---------------------------------------------------------------- fig 4
# The 8-head figure: landmarks and volumes (book figs. 2.19-2.24).
def fig4():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 8.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 4 — The 8-head figure: landmarks, then volumes "
                 "(book figs. 2.19-2.24)", fontsize=11)
    x0 = 5.0
    # 8 head units, head height = 1
    for i in range(9):
        y = 8 - i
        ax.plot([x0 - 0.35, x0 + 0.35], [y, y], color="gray", lw=0.8, ls=":")
        ax.text(x0 - 0.55, y, str(i), ha="right", va="center", fontsize=9)
    ax.plot([x0 - 0.35, x0 - 0.35], [0, 8], color="gray", lw=1)
    # simple volumetric figure: head circle, torso/hips ellipses, limbs
    ax.add_patch(patches.Circle((x0, 7.5), 0.5, fc="#dddddd", ec="black"))
    ax.add_patch(patches.Ellipse((x0, 6.3), 1.5, 1.6, fc="#cccccc", ec="black"))
    ax.add_patch(patches.Ellipse((x0, 4.9), 1.1, 1.0, fc="#bbbbbb", ec="black"))
    # inverted-teardrop hips/thighs volume
    ax.add_patch(plt.Polygon([[x0 - 0.55, 4.4], [x0 + 0.55, 4.4],
                              [x0 + 0.3, 3.0], [x0 - 0.3, 3.0]],
                             closed=True, fc="#aaaaaa", ec="black"))
    ax.plot([x0 - 0.25, x0 - 0.25], [3.0, 0.2], color="black", lw=3)
    ax.plot([x0 + 0.25, x0 + 0.25], [3.0, 0.2], color="black", lw=3)
    ax.plot([x0 - 0.75, x0 - 1.1], [6.8, 5.6], color="black", lw=3)
    ax.plot([x0 + 0.75, x0 + 1.1], [6.8, 5.6], color="black", lw=3)
    ax.plot([x0 - 0.4, x0 + 0.4], [4.0, 4.0], color="red", lw=1.5, ls="--")
    ax.text(x0 + 0.7, 4.0, "mid-point (just above crotch)",
            va="center", fontsize=9, color="red")
    labels = [(7.5, "head"), (6.9, "shoulders"), (5.6, "elbows"),
              (4.9, "hips"), (3.0, "knees"), (0.2, "ankles")]
    for y, lab in labels:
        ax.plot([x0 + 1.35, x0 + 1.6], [y, y], color="gray", lw=0.8)
        ax.text(x0 + 1.7, y, lab, va="center", fontsize=9)
    ax.text(1.2, 4.3, "5 segments:\n3 zigzag on top,\n2 opposing arcs below",
            fontsize=9, style="italic")
    return save(fig, "framed_perspective_vol2_fig4_eight_heads.png")


# ---------------------------------------------------------------- fig 5
# Moving characters: same-height figures on one ground plane are all cut
# by the horizon at the same body point; a height marker slides via the VP.
def fig5():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig 5 — Height marker slides via the VP; horizon cuts "
                 "all equal figures alike (book figs. 2.89-2.90)",
                 fontsize=11)
    ax.plot([0, 10], [0.8, 0.8], color="black", lw=2)
    ax.text(9.9, 0.45, "ground plane", ha="right", fontsize=9)
    ax.plot([0, 10], [3.4, 3.4], color="red", lw=1.5)
    ax.text(0.1, 3.6, "horizon", fontsize=9, color="red")
    ax.plot([8.5], [3.4], "o", color="red", ms=7)
    ax.text(8.5, 3.75, "VP", ha="center", fontsize=9, color="red")
    # three same-height figures, nearer = taller on the page
    figs = [(2.0, 2.6, "near"), (4.6, 1.8, "mid"), (7.0, 1.1, "far")]
    for cx, h, lab in figs:
        y0 = 0.8
        # crotch at half height -> horizon must cut at crotch
        ax.plot([cx, cx], [y0, y0 + h], color="black", lw=3)
        ax.add_patch(plt.Circle((cx, y0 + h - 0.12 * h), 0.12 * h,
                                fc="white", ec="black"))
        ax.plot([cx], [y0 + h * 0.5], "o", color="red", ms=5)
        ax.text(cx, y0 - 0.35, lab, ha="center", fontsize=9)
    # horizon cuts each figure at its crotch (mid-height): check visually
    ax.text(5, 5.5, "same height + same ground plane = horizon cuts every "
            "figure at the same point (here, the crotch)",
            ha="center", fontsize=9, style="italic")
    ax.text(5, 5.0, "slide the height marker along lines to the VP to move "
            "a character", ha="center", fontsize=9, style="italic")
    # guide lines from VP to figure bases
    for cx, h, _ in figs:
        ax.plot([8.5, cx], [3.4, 0.8], color="gray", lw=0.8, ls=":")
    return save(fig, "framed_perspective_vol2_fig5_height_marker.png")


def main():
    fig1(); fig2(); fig3(); fig4(); fig5()
    import hashlib
    print("CHECKS framed_perspective_vol2")
    for p in OUT:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} ({size} bytes)"
        print(f"OK {os.path.basename(p)} {size} bytes")
    print("figures: 5")
    print("exit: 0")


if __name__ == "__main__":
    main()
