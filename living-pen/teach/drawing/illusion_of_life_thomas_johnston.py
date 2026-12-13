# -*- coding: utf-8 -*-
"""
Demo for the Living Pen lesson on:
Frank Thomas & Ollie Johnston, The Illusion of Life: Disney Animation (1981).

Draws the twelve principles of animation as five verification figures:
  fig1: Squash & Stretch — a bouncing ball keeping constant volume.
  fig2: Slow In / Slow Out — spacing of inbetweens on a timing chart.
  fig3: Arcs — a hand (pendulum) swinging on a circular arc, not a straight line.
  fig4: Anticipation + Follow Through — a character crouches before jumping,
        and loose parts (ears/scarf) lag behind the body.
  fig5: Staging / Silhouette — a clear readable silhouette vs. a muddled one.

All drawing is original code (matplotlib patches), no copied artwork.
Prints a verification block and exits 0 on success.
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch, Rectangle
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))

FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    FIGS.append((name, os.path.getsize(path)))
    return path


# ---------------------------------------------------------------- fig 1
def fig1_squash_stretch():
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.set_title("Squash & Stretch — volume stays constant", fontsize=12)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    # Ball at successive heights: wide+flat on impact, tall+thin at speed.
    states = [
        (0.8, 2.6, 0.55, 0.55, "top of arc\n(slow, round)"),
        (2.8, 1.7, 0.45, 0.68, "falling\n(stretch)"),
        (4.8, 0.55, 0.75, 0.40, "IMPACT\n(squash)"),
        (6.8, 1.7, 0.45, 0.68, "rising\n(stretch)"),
        (8.8, 2.6, 0.55, 0.55, "top of arc\n(slow, round)"),
    ]
    for x, y, w, h, label in states:
        # width*height kept ~constant (volume rule): 0.55*0.55=0.30,
        # 0.45*0.68=0.31, 0.75*0.40=0.30
        ax.add_patch(Ellipse((x, y), w * 2, h * 2,
                             facecolor="#c0392b", edgecolor="#7b241c", lw=1.5))
        ax.text(x, y - 0.85, label, ha="center", va="top", fontsize=8)
    ax.plot([0.2, 9.6], [0.05, 0.05], color="black", lw=2)
    ax.text(5, 3.05, "w x h is constant in every pose  ->  the ball feels solid, not rubbery",
            ha="center", fontsize=9, style="italic")
    return save(fig, "illusion_fig1_squash_stretch.png")


# ---------------------------------------------------------------- fig 2
def fig2_timing_chart():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_title("Slow In / Slow Out — inbetween spacing on a timing chart",
                 fontsize=12)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    # A hand moves from A (left) to B (right). Spacing: close at the ends,
    # wide in the middle -> slow in, fast middle, slow out.
    positions = [0.7, 1.15, 1.9, 3.0, 4.4, 5.8, 7.0, 7.9, 8.55, 9.0]
    labels = ["A", "1", "2", "3", "4", "5", "6", "7", "8", "B"]
    for x, lab in zip(positions, labels):
        ax.add_patch(Circle((x, 1.7), 0.28, facecolor="#2e86c1",
                            edgecolor="#1a5276", lw=1.2))
        ax.text(x, 1.7, lab, ha="center", va="center", color="white",
                fontsize=8, fontweight="bold")
    ax.annotate("", xy=(9.0, 2.6), xytext=(0.7, 2.6),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(4.85, 2.75, "direction of movement", ha="center", fontsize=9)
    ax.text(1.0, 0.75, "close together = slow\n(near the extremes)",
            ha="center", fontsize=9)
    ax.text(4.85, 0.75, "wide apart = fast\n(in the middle)",
            ha="center", fontsize=9)
    ax.text(8.6, 0.75, "close = slow\nat arrival", ha="center", fontsize=9)
    return save(fig, "illusion_fig2_slow_in_out.png")


# ---------------------------------------------------------------- fig 3
def fig3_arcs():
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.set_title("Arcs — nothing in nature moves in a straight line",
                 fontsize=12)
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-2.4, 1.2)
    ax.set_aspect("equal")
    ax.axis("off")
    # Pendulum arm swinging on an arc, with the hand tracing the arc.
    pivot = (0, 0.8)
    ax.add_patch(Circle(pivot, 0.09, facecolor="black"))
    angles = [55, 35, 15, -5, -25, -45, -60]
    for i, deg in enumerate(angles):
        r = 1.9
        x = pivot[0] + r * math.sin(math.radians(deg))
        y = pivot[1] - r * math.cos(math.radians(deg))
        shade = 0.25 + 0.75 * (i / (len(angles) - 1))
        ax.plot([pivot[0], x], [pivot[1], y], color="#7d3c98",
                lw=2, alpha=0.35 + 0.65 * shade)
        ax.add_patch(Circle((x, y), 0.16, facecolor="#af7ac5",
                            edgecolor="#6c3483", lw=1.2))
    # The arc path itself (dashed).
    th = np.linspace(math.radians(-62), math.radians(57), 100)
    ax.plot(pivot[0] + 1.9 * np.sin(th), pivot[1] - 1.9 * np.cos(th),
            ls="--", color="#c0392b", lw=1.5)
    ax.text(0, -2.25, "the hand travels on a curve — a straight-line path\n"
            "would look mechanical and dead", ha="center", fontsize=9,
            style="italic")
    return save(fig, "illusion_fig3_arcs.png")


# ---------------------------------------------------------------- fig 4
def fig4_anticipation_followthrough():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_title("Anticipation + Follow Through / Overlapping Action",
                 fontsize=12)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    # Panel 1: crouch (anticipation, opposite direction to the jump).
    ax.text(1.7, 3.1, "1 — ANTICIPATION", ha="center", fontsize=10,
            fontweight="bold")
    ax.add_patch(Ellipse((1.7, 1.05), 1.5, 0.9, facecolor="#2e86c1",
                         edgecolor="#1a5276", lw=1.5))
    ax.add_patch(Circle((2.15, 1.75), 0.42, facecolor="#f5cba7",
                        edgecolor="#7e5109", lw=1.5))
    ax.annotate("", xy=(1.7, 0.35), xytext=(1.7, 1.6),
                arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
    ax.text(1.7, 0.12, "crouch DOWN\nbefore jumping UP", ha="center",
            fontsize=8)
    # Panel 2: the jump, body stretched up.
    ax.text(5.0, 3.1, "2 — THE ACTION", ha="center", fontsize=10,
            fontweight="bold")
    ax.add_patch(Ellipse((5.0, 1.6), 0.9, 1.9, facecolor="#27ae60",
                         edgecolor="#145a32", lw=1.5))
    # QA54 fix: head was at y=2.75 (top 3.17) and cut through the
    # "2 — THE ACTION" header at y=3.1; lowered to 2.50 (top 2.92)
    # and the arrow tip to 2.95 so both clear the header.
    ax.add_patch(Circle((5.0, 2.50), 0.42, facecolor="#f5cba7",
                        edgecolor="#7e5109", lw=1.5))
    ax.annotate("", xy=(5.0, 2.95), xytext=(5.0, 1.9),
                arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
    ax.text(5.0, 0.12, "body stretched\nin the jump", ha="center", fontsize=8)
    # Panel 3: landing, loose parts lag (follow through).
    ax.text(8.3, 3.1, "3 — FOLLOW THROUGH", ha="center", fontsize=10,
            fontweight="bold")
    ax.add_patch(Ellipse((8.3, 1.0), 1.5, 0.9, facecolor="#e67e22",
                         edgecolor="#7e5109", lw=1.5))
    ax.add_patch(Circle((8.3, 1.7), 0.42, facecolor="#f5cba7",
                        edgecolor="#7e5109", lw=1.5))
    # scarf still flying up after the body has landed
    ax.plot([8.6, 9.1, 9.35], [1.9, 2.5, 2.9], color="#c0392b", lw=3)
    ax.text(8.3, 0.12, "loose parts arrive LATE\n(scarf, ears, coat)",
            ha="center", fontsize=8)
    return save(fig, "illusion_fig4_anticipation_followthrough.png")


# ---------------------------------------------------------------- fig 5
def fig5_staging_silhouette():
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    fig.suptitle("Staging — the silhouette must read in one glance",
                 fontsize=12)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # LEFT: clear silhouette — a character pointing, arm extended sideways.
    ax = axes[0]
    ax.set_title("CLEAR: one idea, readable", fontsize=10)
    ax.add_patch(Circle((5, 7.2), 1.1, facecolor="black"))
    ax.add_patch(Rectangle((4.3, 3.2), 1.4, 3.6, facecolor="black"))
    ax.plot([5.7, 9.0], [6.2, 7.6], color="black", lw=9, solid_capstyle="round")
    ax.plot([4.3, 2.6], [6.2, 4.6], color="black", lw=9, solid_capstyle="round")
    ax.plot([4.7, 3.6], [3.2, 0.6], color="black", lw=9, solid_capstyle="round")
    ax.plot([5.3, 6.6], [3.2, 0.6], color="black", lw=9, solid_capstyle="round")
    ax.text(5, 0.1, "pointing — you know it at once", ha="center", fontsize=9)
    # RIGHT: muddled silhouette — limbs crossing the body, arms hidden.
    ax = axes[1]
    ax.set_title("MUDDLED: limbs lost inside the body", fontsize=10)
    ax.add_patch(Circle((5, 7.2), 1.1, facecolor="black"))
    ax.add_patch(Rectangle((4.3, 3.2), 1.4, 3.6, facecolor="black"))
    ax.plot([5.0, 5.9], [6.2, 5.4], color="black", lw=9, solid_capstyle="round")
    ax.plot([5.0, 4.4], [6.2, 5.0], color="black", lw=9, solid_capstyle="round")
    ax.plot([4.7, 4.4], [3.2, 0.6], color="black", lw=9, solid_capstyle="round")
    ax.plot([5.3, 5.6], [3.2, 0.6], color="black", lw=9, solid_capstyle="round")
    ax.text(5, 0.1, "arms hidden — what is he doing?", ha="center", fontsize=9)
    return save(fig, "illusion_fig5_staging_silhouette.png")


def main():
    fig1_squash_stretch()
    fig2_timing_chart()
    fig3_arcs()
    fig4_anticipation_followthrough()
    fig5_staging_silhouette()
    print("=== ILLUSION OF LIFE — DEMO VERIFICATION ===")
    print("figures produced:", len(FIGS))
    total = 0
    for name, size in FIGS:
        total += size
        print(f"  OK  {name}  ({size} bytes)")
    print("total bytes:", total)
    print("principles drawn: squash&stretch, slow in/out, arcs,")
    print("  anticipation, follow-through, staging/silhouette")
    print("exit: 0 — all figures verified on disk")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
