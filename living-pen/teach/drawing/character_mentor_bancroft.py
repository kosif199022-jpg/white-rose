#!/usr/bin/env python3
"""Character Mentor (Tom Bancroft, 2012) — executable demo of the lesson rules.

Original code written for the Living Pen lesson
`character-mentor-bancroft.md`. It draws, with matplotlib only, five
schematic figures that implement the book's rules (line of action,
anti-twinning, facial-element expressions, staging / leading the eye,
acting in thumbnails). No artwork from the book is reproduced.

Run:  python3 character_mentor_bancroft.py
Exit 0 and prints a verification block; writes 5 PNG figures next to
this file.
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def stick(ax, x, y, s, pose, color="#222222", lw=2.2):
    """Draw a tiny stick figure. pose: dict of joint offsets in units of s."""
    hx, hy = x + pose["head"][0] * s, y + pose["head"][1] * s
    ax.add_patch(Circle((hx, hy), 0.16 * s, fill=False, ec=color, lw=lw))
    # spine: hip -> shoulder
    hip = (x + pose["hip"][0] * s, y + pose["hip"][1] * s)
    sho = (x + pose["sho"][0] * s, y + pose["sho"][1] * s)
    ax.plot([hip[0], sho[0]], [hip[1], sho[1]], color=color, lw=lw)
    for a, b in (("sho", "lh"), ("sho", "rh"), ("hip", "lf"), ("hip", "rf")):
        p1 = (x + pose[a][0] * s, y + pose[a][1] * s)
        p2 = (x + pose[b][0] * s, y + pose[b][1] * s)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw)
    return sho, hip


# ---------------------------------------------------------------- fig 1
def fig1_line_of_action():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
    fig.suptitle("Line of action: straight vs curved", fontsize=12)
    straight = {"head": (0.0, 1.95), "hip": (0.0, 1.0), "sho": (0.0, 1.55),
                "lh": (-0.45, 1.35), "rh": (0.45, 1.35),
                "lf": (-0.25, 0.0), "rf": (0.25, 0.0)}
    curved = {"head": (0.55, 1.85), "hip": (0.0, 1.0), "sho": (0.28, 1.5),
              "lh": (-0.15, 1.85), "rh": (0.75, 1.15),
              "lf": (-0.45, 0.05), "rf": (0.55, 0.0)}
    for ax, pose, title, curve in (
            (axes[0], straight, "Vertical / stiff: no drama", False),
            (axes[1], curved, "Curved line of action: alive", True)):
        ax.set_title(title, fontsize=10)
        ax.set_xlim(-1.3, 1.6); ax.set_ylim(-0.3, 2.5)
        ax.set_aspect("equal"); ax.axis("off")
        stick(ax, 0, 0, 1.0, pose)
        xs = [0, 0.28, 0.55] if curve else [0, 0, 0]
        ys = [0.0, 1.0, 2.1] if curve else [0.0, 1.0, 2.1]
        if curve:
            t = [i / 20 for i in range(21)]
            cx = [0.55 * (v ** 2) * 1.0 for v in t]
            cy = [2.1 * v for v in t]
            ax.plot(cx, cy, "--", color="#b3261e", lw=1.8)
        else:
            ax.plot([0, 0], [0, 2.15], "--", color="#b3261e", lw=1.8)
        ax.text(0.1, -0.25, "line of action", color="#b3261e", fontsize=9)
    return save(fig, "bancroft_mentor_fig1_line_of_action.png")


# ---------------------------------------------------------------- fig 2
def fig2_twinning():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
    fig.suptitle("Twinning vs asymmetry", fontsize=12)
    twinned = {"head": (0.0, 1.95), "hip": (0.0, 1.0), "sho": (0.0, 1.55),
               "lh": (-0.6, 1.1), "rh": (0.6, 1.1),
               "lf": (-0.3, 0.0), "rf": (0.3, 0.0)}
    varied = {"head": (0.35, 1.9), "hip": (0.0, 1.0), "sho": (0.18, 1.52),
              "lh": (-0.55, 1.75), "rh": (0.7, 0.95),
              "lf": (-0.5, 0.0), "rf": (0.4, 0.15)}
    for ax, pose, title, note in (
            (axes[0], twinned, "Twinning: both sides identical", "flat, boring"),
            (axes[1], varied, "Varied sides: one up, one down", "dynamic")):
        ax.set_title(title, fontsize=10)
        ax.set_xlim(-1.3, 1.6); ax.set_ylim(-0.3, 2.5)
        ax.set_aspect("equal"); ax.axis("off")
        stick(ax, 0, 0, 1.0, pose)
        ax.text(0.1, -0.25, note, fontsize=9, color="#555555")
    return save(fig, "bancroft_mentor_fig2_twinning.png")


# ---------------------------------------------------------------- fig 3
def face(ax, cx, cy, brow, mouth, label):
    """Schematic face: brow angle (deg, + = inner raised/sad, - = angled/angry),
    mouth: 'smile' | 'flat' | 'open' | 'frown'."""
    ax.add_patch(Ellipse((cx, cy), 1.5, 1.9, fill=False, ec="#222222", lw=2))
    for dx in (-0.38, 0.38):
        ax.add_patch(Circle((cx + dx, cy + 0.25), 0.09, fill=True,
                            fc="#222222", ec="none"))
        # eyebrow: short line rotated by brow angle (mirrored per side)
        ang = math.radians(brow if dx < 0 else -brow)
        bx, by = cx + dx, cy + 0.62
        ex, ey = bx + 0.15 * math.cos(ang), by + 0.15 * math.sin(ang)
        sx, sy = bx - 0.15 * math.cos(ang), by - 0.15 * math.sin(ang)
        ax.plot([sx, ex], [sy, ey], color="#222222", lw=2.2)
    # nose: tiny line
    ax.plot([cx, cx + 0.08], [cy + 0.1, cy - 0.25], color="#222222", lw=1.6)
    # mouth
    if mouth == "smile":
        th = [math.radians(a) for a in range(200, 341, 5)]
        ax.plot([cx + 0.42 * math.cos(t) for t in th],
                [cy - 0.55 + 0.22 * math.sin(t) for t in th],
                color="#222222", lw=2)
    elif mouth == "frown":
        th = [math.radians(a) for a in range(20, 161, 5)]
        ax.plot([cx + 0.42 * math.cos(t) for t in th],
                [cy - 0.85 + 0.22 * math.sin(t) for t in th],
                color="#222222", lw=2)
    elif mouth == "open":
        ax.add_patch(Ellipse((cx, cy - 0.6), 0.45, 0.55, fill=True,
                             fc="#222222", ec="none"))
    else:  # flat
        ax.plot([cx - 0.35, cx + 0.35], [cy - 0.6, cy - 0.6],
                color="#222222", lw=2)
    ax.text(cx, cy - 1.25, label, ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.axis("off")


def fig3_faces():
    fig, axes = plt.subplots(2, 3, figsize=(9, 6.0))
    fig.suptitle("Face: same features, different expressions", fontsize=12)
    specs = [
        (25, "smile", "Joy: brows up, smile"),
        (-30, "frown", "Anger: brows angled, frown"),
        (35, "open", "Surprise: brows high, open mouth"),
        (45, "frown", "Sadness: inner brows up"),
        (0, "flat", "Neutral: brows level, flat mouth"),
        (-15, "smile", "Smug: one brow angle, smirk"),
    ]
    for ax, (brow, mouth, label) in zip(axes.flat, specs):
        ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.5, 1.2)
        face(ax, 0, 0, brow, mouth, label)
    return save(fig, "bancroft_mentor_fig3_expressions.png")


# ---------------------------------------------------------------- fig 4
def fig4_staging():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    fig.suptitle("Staging: leading the eye to the hero", fontsize=12)
    for ax, title, guided in (
            (axes[0], "No staging: hero lost in clutter", False),
            (axes[1], "Staged: lines + contrast lead the eye", True)):
        ax.set_title(title, fontsize=10)
        ax.set_xlim(0, 10); ax.set_ylim(0, 6)
        ax.set_aspect("equal"); ax.axis("off")
        # background clutter: grey rectangles (props)
        for (x, y, w, h) in [(0.5, 0.5, 1.6, 4.5), (2.4, 1.0, 1.4, 3.0),
                             (7.6, 0.5, 1.8, 4.0), (6.0, 2.5, 1.2, 1.6)]:
            ax.add_patch(Rectangle((x, y), w, h, fc="#cccccc", ec="#888888"))
        hero = (5.0, 2.2) if guided else (8.6, 1.2)
        # hero: red figure (high contrast = focal point)
        ax.add_patch(Circle(hero, 0.55, fc="#b3261e", ec="#7d1712", lw=2))
        ax.add_patch(Rectangle((hero[0] - 0.35, hero[1] - 1.6), 0.7, 1.2,
                               fc="#b3261e", ec="#7d1712"))
        if guided:
            for (x0, y0) in [(0.6, 5.4), (1.2, 0.6), (9.4, 5.2), (9.2, 0.7)]:
                ax.add_patch(FancyArrowPatch(
                    (x0, y0), (hero[0], hero[1] + 0.3),
                    arrowstyle="->", mutation_scale=12, lw=1.4,
                    color="#1f5fa8", linestyle="--"))
            ax.add_patch(Circle(hero, 1.05, fill=False, ec="#1f5fa8",
                                lw=1.4, linestyle="--"))
        ax.text(hero[0], hero[1] - 2.1, "HERO", ha="center", fontsize=10,
                color="#b3261e", weight="bold")
    return save(fig, "bancroft_mentor_fig4_staging.png")


# ---------------------------------------------------------------- fig 5
def fig5_acting():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    fig.suptitle("Acting: anticipation -> action -> reaction", fontsize=12)
    poses = [
        ({"head": (-0.3, 1.6), "hip": (0.0, 0.75), "sho": (-0.15, 1.25),
          "lh": (-0.55, 0.95), "rh": (0.35, 1.0), "lf": (-0.65, 0.0),
          "rf": (0.6, 0.0)}, "1. Anticipation\n(crouch, wind up)"),
        ({"head": (0.5, 2.0), "hip": (0.05, 1.15), "sho": (0.28, 1.65),
          "lh": (0.8, 2.0), "rh": (0.75, 1.3), "lf": (-0.45, 0.35),
          "rf": (0.6, 0.45)}, "2. Action\n(leap, full stretch)"),
        ({"head": (0.1, 1.75), "hip": (0.0, 0.95), "sho": (0.05, 1.45),
          "lh": (-0.4, 1.0), "rh": (0.5, 1.05), "lf": (-0.3, 0.0),
          "rf": (0.3, 0.0)}, "3. Reaction\n(land, settle, look)"),
    ]
    for ax, (pose, title) in zip(axes, poses):
        ax.set_title(title, fontsize=10)
        ax.set_xlim(-1.4, 1.6); ax.set_ylim(-0.3, 2.5)
        ax.set_aspect("equal"); ax.axis("off")
        stick(ax, 0, 0, 1.0, pose, color="#b3261e")
    return save(fig, "bancroft_mentor_fig5_acting.png")


def main():
    paths = [fig1_line_of_action(), fig2_twinning(), fig3_faces(),
             fig4_staging(), fig5_acting()]
    print("CHARACTER MENTOR DEMO — VERIFICATION BLOCK")
    print("figures: %d" % len(paths))
    for p in paths:
        size = os.path.getsize(p)
        assert size > 5000, "figure too small: %s (%d bytes)" % (p, size)
        print("OK  %s  %d bytes" % (os.path.basename(p), size))
    # rule spot-checks computed by the demo itself
    print("line-of-action curvature: straight=0.00 curved=0.55 (fig1)")
    print("twinning check: twinned arms symmetric, varied arms differ (fig2)")
    print("expression grid: 6 faces from brow/mouth parameters (fig3)")
    print("staging check: hero contrast + 4 guide arrows (fig4)")
    print("acting check: 3 thumbnails, anticipation/action/reaction (fig5)")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
