#!/usr/bin/env python3
"""Solomon, The Practice of Oil Painting (1911) — executable lesson demo.

Original code written for this lesson (nothing copied from the book).
Implements, in numbers and pictures, Solomon's working rules:

  * draw by the "spaces left" (negative space) — the round reduced to flat
  * the head as standard of measurement (7 1/4 heads in the plate figure)
  * the ear as axis of the head; the eye as lids over a globe
  * tone: the facet parallel to the light predominates; one dominant light
  * the monochrome (grisaille) pipeline: ground -> middle tone -> shadows
    -> half-tones -> lights -> glaze/scumble

Run:  python3 solomon_practice_oil_painting.py
Figures land in ./figures/solomon_fig*.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------- helpers
def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small ({size} bytes)"
    print(f"figure OK: {name} ({size} bytes)")
    return path

# ---------------------------------------------------------------- rule math
def head_unit(figure_height_in=24.0, heads=7.25):
    """Ch. II: the head (top of hair to chin) is the standard of measure.
    The plate figure is 7 1/4 head-lengths in a 24-inch drawing."""
    head = figure_height_in / heads
    assert abs(head * heads - figure_height_in) < 1e-9
    return head

def ear_axis(face_pitch_deg):
    """Ch. III: the ear is the axis of the head; it is about the length
    of the nose. Face lowered -> ear raised; face raised -> ear lowered.
    Model: ear top sits at brow line when the face is level; it shifts
    by roughly half the nose length over a 45-degree pitch."""
    nose = 1.0                      # nose length = ear length (unit)
    shift = 0.5 * nose * math.sin(math.radians(face_pitch_deg))
    # pitch > 0 = face lowered -> ear relatively raised
    return {"ear_length": nose, "ear_top_shift": shift}

def eye_globe(pupil_x):
    """Ch. III: the lids open and shut over a globe; the pupil is a
    swelling on the ball, so the lids are widest apart where the pupil
    is. Lid gap follows the globe: gap = 2*sqrt(R^2 - x^2) scaled."""
    R = 1.0
    x = max(-0.9, min(0.9, pupil_x))
    gap = 2.0 * math.sqrt(R * R - x * x)
    return gap

def facet_tone(angle_deg, light_angle_deg=0.0):
    """Ch. VI: the facet parallel with the source of light predominates;
    facets recede in tone as they turn away from the light."""
    d = math.radians(angle_deg - light_angle_deg)
    tone = max(0.0, math.cos(d))    # 1.0 = full light, 0.0 = turned away
    return tone

def tone_scale():
    """Ch. VIII: no more than four or five tones from shadow to bright
    light; subtler shades are modified in the final brushwork."""
    return [0.10, 0.30, 0.50, 0.70, 0.92]

def grisaille_pipeline():
    """Ch. VIII + XIV: monochrome stages, then colour by glaze/scumble."""
    return ["background tone", "middle tone", "shadows (definite shapes)",
            "half-tones", "lights (thick)", "glaze + scumble (colour)"]

def max_coats():
    """Ch. VII: no sense of freshness can be preserved after three, or
    at the utmost four, coats of a similar tint laid solidly over each
    other."""
    return 4

# ---------------------------------------------------------------- checks
def run_checks():
    head = head_unit()
    print(f"head unit: 24 in / 7.25 heads = {head:.3f} in per head")
    assert abs(head - 3.310) < 0.01

    e_level = ear_axis(0)
    e_down = ear_axis(45)     # face lowered 45 deg -> ear raised
    e_up = ear_axis(-45)      # face raised 45 deg -> ear lowered
    print(f"ear: level shift {e_level['ear_top_shift']:.2f}, "
          f"face lowered +{e_down['ear_top_shift']:.2f} (raised), "
          f"face raised {e_up['ear_top_shift']:.2f} (lowered)")
    assert e_down["ear_top_shift"] > 0 > e_up["ear_top_shift"]
    assert e_level["ear_length"] == 1.0  # ear = nose length

    g_centre = eye_globe(0.0)
    g_side = eye_globe(0.8)
    print(f"eye lid gap: pupil centred {g_centre:.2f}, pupil aside {g_side:.2f}")
    assert g_centre > g_side > 0

    tones = [facet_tone(a) for a in (0, 30, 60, 90)]
    print(f"facet tones at 0/30/60/90 deg from light: "
          f"{[round(t, 2) for t in tones]}")
    assert tones[0] > tones[1] > tones[2] > tones[3] and abs(tones[3]) < 1e-9

    scale = tone_scale()
    print(f"monochrome tone scale: {len(scale)} tones {scale}")
    assert len(scale) == 5 and scale == sorted(scale)

    pipe = grisaille_pipeline()
    print(f"grisaille pipeline: {len(pipe)} stages")
    assert len(pipe) == 6

    coats = max_coats()
    print(f"max coats of one tint before freshness is lost: {coats}")
    assert coats == 4

    # Ch. XII composition: no two quantities equal (artistic inequalities)
    groups = [0.30, 0.45, 0.25]     # unequal group widths
    assert len(set(groups)) == 3
    print(f"composition groups (unequal): {groups}")
    return True

# ---------------------------------------------------------------- figures
def fig1_spaces_left():
    """Ch. I: the round reduced to the flat. A foreshortened vase against
    a book: draw first the 'spaces left' A (either side), B (under the
    book edge), and the cast shadow — the object is evolved from them."""
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Fig 1 — Draw by the spaces left (Ch. I): the round reduced to the flat",
                 fontsize=11)
    # book (background block)
    ax.add_patch(Rectangle((1.0, 1.0), 8.0, 7.0, facecolor="#d8d2c4",
                           edgecolor="black", lw=1.2))
    ax.text(5.0, 7.6, "book (flat background block)", ha="center", fontsize=9)
    # vase silhouette (the object, drawn as a flat mass)
    xs = np.array([4.2, 4.0, 4.3, 4.9, 5.1, 5.7, 6.0, 5.8, 5.6, 4.4])
    ys = np.array([1.0, 3.0, 5.0, 6.2, 6.6, 6.2, 5.0, 3.0, 1.6, 1.0])
    ax.add_patch(Polygon(np.column_stack([xs, ys]), closed=True,
                         facecolor="#7a6a58", edgecolor="black", lw=1.4))
    ax.text(5.0, 3.6, "vase", ha="center", fontsize=10, color="white")
    # spaces left A (either side of the vase)
    ax.annotate("A — space left\n(draw this first)", xy=(2.2, 4.0),
                xytext=(0.15, 5.2), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1.2))
    ax.annotate("A — space left", xy=(7.8, 4.0), xytext=(8.0, 5.2),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.2))
    # space B under the book edge
    ax.annotate("B — shape between book edge\nand vase (draw second)",
                xy=(4.6, 1.35), xytext=(0.3, 0.25), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1.2))
    # cast shadow
    ax.add_patch(Polygon([[5.9, 1.0], [8.6, 1.0], [8.2, 1.7], [6.0, 1.7]],
                         closed=True, facecolor="#3a352e", alpha=0.75))
    ax.text(7.3, 0.55, "cast shadow", ha="center", fontsize=9)
    # centre line
    ax.plot([5.0, 5.0], [0.8, 8.4], ls="--", color="grey", lw=1)
    ax.text(5.15, 8.35, "centre line", fontsize=8, color="grey")
    ax.text(5.0, 9.4, "Squint (eyes nearly closed): see masses, not outlines.",
            ha="center", fontsize=9, style="italic")
    return save(fig, "solomon_fig1_spaces_left.png")

def fig2_head_proportions():
    """Ch. II + III: head as unit (7 1/4 heads); the ear as axis of the
    head — raised when the face is lowered, lowered when it is raised;
    the eye as lids over a globe."""
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 5.6))
    # --- panel 1: 7 1/4 heads
    ax = axes[0]
    ax.set_xlim(0, 4); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("7 1/4 heads\n(24 in figure)", fontsize=10)
    head = 24.0 / 7.25
    # figure as stacked head units
    for i in range(7):
        ax.add_patch(Rectangle((1.5, i * head / 3.31), 1.0, head / 3.31,
                               facecolor="#e8e2d4", edgecolor="black", lw=0.8))
    ax.add_patch(Rectangle((1.5, 7 * head / 3.31), 1.0, 0.25 * head / 3.31,
                           facecolor="#e8e2d4", edgecolor="black", lw=0.8))
    ax.text(2.0, 7.6, "head", ha="center", fontsize=9)
    ax.text(2.0, 0.4, "feet", ha="center", fontsize=9)
    ax.annotate("head = unit\n3.31 in", xy=(2.55, 4.0), xytext=(3.0, 4.0),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.0))
    # --- panel 2: ear axis, three head pitches
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("Ear = axis of the head\n(length of the nose)", fontsize=10)
    for j, (label, shift) in enumerate([("face lowered", 0.7),
                                        ("level", 0.0),
                                        ("face raised", -0.7)]):
        cx = 1.8 + j * 3.3
        # head circle
        ax.add_patch(Ellipse((cx, 5.0), 2.4, 3.0, facecolor="#f2ead8",
                             edgecolor="black", lw=1.1))
        # nose line
        ax.plot([cx + 1.2, cx + 1.7], [5.0, 5.0], color="black", lw=1.2)
        # ear: top at brow line when level; shifted by pitch
        ey = 5.0 + shift
        ax.add_patch(Ellipse((cx - 1.05, ey), 0.55, 1.4, facecolor="#c98f4e",
                             edgecolor="black", lw=1.0))
        ax.text(cx, 2.6, label, ha="center", fontsize=8.5)
        ax.text(cx, 1.7, f"ear shift {shift:+.1f}", ha="center", fontsize=8)
    ax.text(5, 9.2, "top of ear at brow line; lobe opposite nostrils",
            ha="center", fontsize=8.5, style="italic")
    # --- panel 3: eye globe
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("Eye: lids over a globe\n(widest at the pupil)", fontsize=10)
    for j, px in enumerate([0.0, 0.8]):
        cx = 2.5 + j * 5.0
        gap = eye_globe(px)
        # globe (faint, behind the lids)
        ax.add_patch(Ellipse((cx, 6.0), 3.0, 3.0, facecolor="#fdf6e3",
                             edgecolor="#bbbbbb", lw=0.8, ls="--"))
        # pupil swelling on the ball
        ax.add_patch(Ellipse((cx + px * 1.2, 6.0), 0.7, 0.9,
                             facecolor="#222222", edgecolor="none"))
        # lids as almond arcs hugging the globe: gap follows the pupil
        t = np.linspace(-1, 1, 60)
        half = gap * 0.75
        almond = half * (1.0 - np.abs(t)) ** 0.6
        ax.plot(cx + 1.5 * t, 6.0 + almond, color="black", lw=1.8)
        ax.plot(cx + 1.5 * t, 6.0 - almond, color="black", lw=1.8)
        ax.text(cx, 3.6, f"pupil x={px}", ha="center", fontsize=9)
        ax.text(cx, 2.8, f"lid gap {gap:.2f}", ha="center", fontsize=9)
    ax.text(5, 9.2, "lids widest apart where the pupil is",
            ha="center", fontsize=8.5, style="italic")
    fig.suptitle("Fig 2 — Construction of the figure and the head (Ch. II–III)",
                 fontsize=11)
    return save(fig, "solomon_fig2_head_proportions.png")

def fig3_tone_facets():
    """Ch. VI: facet models — the facet parallel to the light predominates;
    tone falls as facets turn away. One predominating light; breadth is
    every part taking its right relative position."""
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 5.2))
    # --- panel 1: facet model (octagon of planes, light from the left)
    ax = axes[0]
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Facet model: light from the left", fontsize=10)
    n = 8
    verts = [(math.cos(2 * math.pi * i / n + math.pi / 8),
              math.sin(2 * math.pi * i / n + math.pi / 8)) for i in range(n)]
    for i in range(n):
        a = verts[i]
        b = verts[(i + 1) % n]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        # outward normal angle vs light direction (180 deg = from the left)
        ang = math.degrees(math.atan2(mid[1], mid[0]))
        tone = facet_tone(ang, 180.0)
        grey = 0.08 + 0.87 * tone   # tone = lightness: 1.0 -> near-white
        ax.add_patch(Polygon([(0, 0), a, b], closed=True,
                             facecolor=str(grey), edgecolor="black", lw=0.8))
        ax.text(mid[0] * 0.55, mid[1] * 0.55, f"{tone:.2f}",
                ha="center", va="center", fontsize=8,
                color="white" if tone < 0.5 else "black")
    ax.annotate("light", xy=(-1.05, 0.35), xytext=(-1.55, 1.35), fontsize=10,
                arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.text(0, -1.45, "facet parallel to light = 1.00 (predominates)",
            ha="center", fontsize=8.5, style="italic")
    # --- panel 2: tone scale + squint ranking
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("Four or five tones only (Ch. VIII)", fontsize=10)
    scale = tone_scale()
    labels = ["shadow", "half-tone", "middle tone", "light", "bright light"]
    for i, (t, lab) in enumerate(zip(scale, labels)):
        y = 8.0 - i * 1.5
        ax.add_patch(Rectangle((1.0, y - 0.55), 3.2, 1.1,
                               facecolor=str(t), edgecolor="black", lw=0.8))
        ax.text(4.6, y, f"{lab}: {t:.2f}", va="center", fontsize=9)
    ax.text(5, 0.6, "Two lights that look equal? Squint until one is lost —\n"
                    "that one is the lesser. One light must predominate.",
            ha="center", fontsize=8.5, style="italic")
    fig.suptitle("Fig 3 — Light and shade: tone relations are the modelling (Ch. VI)",
                 fontsize=11)
    return save(fig, "solomon_fig3_tone_facets.png")

def fig4_grisaille():
    """Ch. VIII + XIV: the monochrome pipeline and the palette order.
    Background first, then middle tone over the whole, shadows in
    definite shapes, half-tones, thick lights; then glaze/scumble colour
    over the dry grisaille (several tones lighter than nature)."""
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 5.4))
    # --- panel 1: pipeline strips
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(-1.2, 10); ax.axis("off")
    ax.set_title("Grisaille pipeline (Ch. VIII, XIV)", fontsize=10)
    stages = grisaille_pipeline()
    tones = [0.45, 0.55, 0.20, 0.38, 0.90, 0.65]   # lightness values
    for i, (st, t) in enumerate(zip(stages, tones)):
        y = 8.6 - i * 1.45
        ax.add_patch(Rectangle((0.4, y - 0.55), 3.4, 1.1,
                               facecolor=str(t), edgecolor="black", lw=0.8))
        ax.text(4.1, y, f"{i + 1}. {st}", va="center", fontsize=8.8)
    ax.text(5, -0.55, "Paint into paint, all wet together —\n"
                    "only then do planes melt into each other.",
            ha="center", fontsize=8.5, style="italic")
    # --- panel 2: palette order + danger list
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(-1.2, 10); ax.axis("off")
    ax.set_title("Palette, light to dark (Ch. VII)", fontsize=10)
    palette = [("Kremser / flake white", "#f5f2e8"),
               ("yellow ochre", "#c9a227"),
               ("light red", "#b65c3f"),
               ("vermilion", "#d9381e"),
               ("rose madder", "#b03060"),
               ("cobalt", "#2f5fb3"),
               ("emerald oxide", "#2e7d5b"),
               ("raw / burnt umber", "#6b4a2f"),
               ("ivory black", "#1a1a1a")]
    for i, (name, col) in enumerate(palette):
        y = 8.6 - i * 0.92
        ax.add_patch(Rectangle((0.4, y - 0.32), 1.2, 0.64,
                               facecolor=col, edgecolor="black", lw=0.7))
        ax.text(1.9, y, name, va="center", fontsize=8.8)
    ax.text(5, -0.55, "Beware: bitumen / sepia thick (never dries, cracks),\n"
                    "chromes, emerald green; madders fade.",
            ha="center", fontsize=8.5, style="italic")
    fig.suptitle("Fig 4 — Painting: materials, palette, monochrome method (Ch. VII–VIII, XIV)",
                 fontsize=11)
    return save(fig, "solomon_fig4_grisaille.png")

# ---------------------------------------------------------------- main
def main():
    assert run_checks(), "checks failed"
    fig1_spaces_left()
    fig2_head_proportions()
    fig3_tone_facets()
    fig4_grisaille()
    print("checks passed")

if __name__ == "__main__":
    main()
