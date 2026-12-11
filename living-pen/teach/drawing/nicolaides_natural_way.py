#!/usr/bin/env python3
"""
nicolaides_natural_way.py — executable companion to the Living Pen lesson
on Kimon Nicolaides, *The Natural Way to Draw* (1941), Scribd doc 135531928.

Every function below is an ORIGINAL implementation of one of the book's
exercises, written from the lesson's own-words summary — no book text is
copied. The point of each routine is the book's own point: the procedure
(the order, the pressure, the continuity of the line) IS the teaching.

Exercises implemented:
  1  blind_contour      (Ex. 1  Contour Drawing)
  2  gesture_scribble   (Ex. 2  Gesture Drawing)
  3  cross_contours     (Ex. 3  Cross Contours)
  4  weight_model       (Ex. 6  Weight / Ex. 7 Modelled Drawing)
  5  drapery_hub        (Ex. 27/28 Drapery: hub + three surfaces)
  6  proportions_figure (Sec. 10 The Simple Proportions)
  7  straight_vs_curve  (Ex. 45/46 Contrasting Lines)
  8  eye_path           (Ex. 56 Straight and Curve in Frames)
  9  sustained_study    (Ex. 31/32 Extended Gesture + Sustained Study)

Run:  python3 nicolaides_natural_way.py
Figures are saved under teach/drawing/figures/ and a self-test prints
the file list with sizes.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "figures")
os.makedirs(OUT, exist_ok=True)
FIGS = {}


def _save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS[name] = path
    return path


def _new_ax():
    fig, ax = plt.subplots(figsize=(6, 7.5))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------- Ex. 1
def blind_contour(seed=11):
    """Blind contour: ONE unbroken line, drawn slowly, never looking at
    the paper. The pencil imagines it is touching the model's edge, so
    the line follows a closed figure outline with a slow hand tremor and
    no corrections at all (no lifting, no erasing, no second pass)."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi, 900)
    # Seated figure outline: a lopsided closed curve (head + torso + legs).
    r = 1.0 + 0.28 * np.sin(2 * t) + 0.15 * np.cos(3 * t + 0.7)
    x = r * np.cos(t) * 0.85
    y = r * np.sin(t) * 1.25
    # slow hand tremor, growing slightly as attention tires
    tremor = 0.02 + 0.03 * (t / (2 * np.pi))
    x = x + rng.normal(0, tremor, t.size).cumsum() * 0.02
    y = y + rng.normal(0, tremor, t.size).cumsum() * 0.02
    fig, ax = _new_ax()
    ax.plot(x, y, color="black", lw=1.1)
    ax.set_title("Ex. 1 — Blind contour: one line, never look at the paper",
                 fontsize=10)
    return _save(fig, "nicolaides_fig1_blind_contour.png")


# ---------------------------------------------------------------- Ex. 2
def gesture_scribble(seed=23):
    """Gesture: the pencil roams ceaselessly, never lifted, feeling what
    the figure is DOING. A random walk pulled toward a few pose anchors
    (head, shoulders, hips, feet) — the whole figure at once, in the
    first seconds, with no edges and no details."""
    rng = np.random.default_rng(seed)
    anchors = np.array([[0.0, 1.5], [-0.5, 0.9], [0.5, 0.9],
                        [-0.4, 0.0], [0.45, -0.1], [0.0, -1.2],
                        [-0.7, -1.5], [0.7, -1.5]])
    n = 1400
    p = np.zeros((n, 2))
    p[0] = [0.0, 1.5]
    vel = np.zeros(2)
    for i in range(1, n):
        target = anchors[rng.integers(len(anchors))]
        vel += 0.06 * (target - p[i - 1]) + rng.normal(0, 0.16, 2)
        vel *= 0.86
        p[i] = p[i - 1] + vel
    fig, ax = _new_ax()
    ax.plot(p[:, 0], p[:, 1], color="black", lw=0.7, alpha=0.85)
    ax.set_title("Ex. 2 — Gesture: draw what it is DOING, pencil never lifts",
                 fontsize=10)
    return _save(fig, "nicolaides_fig2_gesture_scribble.png")


# ---------------------------------------------------------------- Ex. 3
def cross_contours():
    """Cross contours: lines across the figure at right angles to the
    outside edge, following the roundness like a barrel hoop — dipping
    into hollows, rising over muscles. The torso is a cylinder; the
    contour is never a line on a flat thing."""
    fig, ax = _new_ax()
    xs = np.linspace(-1, 1, 300)
    # torso silhouette (cylinder, slightly tapered)
    ax.plot([-0.85, -0.7, -0.6], [ -1.4, 0.0, 1.4], color="black", lw=1.2)
    ax.plot([0.85, 0.7, 0.6], [-1.4, 0.0, 1.4], color="black", lw=1.2)
    for k, yc in enumerate(np.linspace(-1.2, 1.2, 9)):
        # dip into the hollow at the waist, rise over the chest
        bump = 0.22 * np.exp(-((yc - 0.55) ** 2) / 0.18) \
             - 0.16 * np.exp(-((yc + 0.1) ** 2) / 0.10)
        half = 0.78 - 0.10 * abs(yc)
        xx = np.linspace(-half, half, 200)
        yy = yc + bump * np.cos(np.pi * xx / (2 * half)) ** 2
        ax.plot(xx, yy, color="black", lw=0.9,
                alpha=0.95 if k % 2 == 0 else 0.7)
    ax.set_title("Ex. 3 — Cross contours: a barrel hoop around the form",
                 fontsize=10)
    return _save(fig, "nicolaides_fig3_cross_contours.png")


# ---------------------------------------------------------------- Ex. 6/7
def weight_model(seed=37):
    """Weight / modelled drawing: start at the CORE (the imagined centre
    inside the form) and work outward, like a sculptor building clay.
    No lines, no light and shade: a solid dark mass, darkest where the
    form goes furthest back. Darkness = depth, not shadow."""
    rng = np.random.default_rng(seed)
    # core-centred mass: density falls off from the centre
    n = 9000
    ang = rng.uniform(0, 2 * np.pi, n)
    rad = np.abs(rng.normal(0, 0.42, n))
    x = rad * np.cos(ang) * 0.8
    y = rad * np.sin(ang) * 1.25
    # depth: points further back (left side here) are darker
    depth = np.clip(0.5 - 0.55 * x + 0.25 * np.abs(y), 0.05, 1.0)
    fig, ax = _new_ax()
    ax.scatter(x, y, s=2.2, c=depth, cmap="Greys", vmin=0, vmax=1,
               alpha=0.55, linewidths=0)
    # core marker: the imagined centre the whole form grows from
    ax.plot([0], [0.15], marker="o", ms=5, color="black")
    ax.set_title("Ex. 6/7 — Weight: from the core outward; dark = far back",
                 fontsize=10)
    return _save(fig, "nicolaides_fig4_weight_core.png")


# ---------------------------------------------------------------- Ex. 27/28
def drapery_hub(seed=41):
    """Drapery: wherever the cloth is held, that point is a HUB from
    which the folds radiate. Every fold has three surfaces (top white,
    two sides grey) and the undercut is a black line. Four tones only:
    white, light grey, dark grey, black."""
    rng = np.random.default_rng(seed)
    fig, ax = _new_ax()
    hubs = [(-0.55, 1.35), (0.55, 1.35), (0.0, 0.55)]
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.6, 1.6)
    for hx, hy in hubs:
        for a in np.linspace(-1.15, 1.15, 7):
            # a fold radiating from the hub, sagging with gravity
            t = np.linspace(0, 1, 120)
            x = hx + a * t * 1.1
            y = hy - 2.6 * t ** 1.7 + 0.18 * np.sin(6 * t + a * 3)
            shade = 0.25 + 0.5 * abs(np.sin(a * 4))
            ax.plot(x, y, color=str(1 - shade), lw=2.6, alpha=0.9)
            # the undercut: a black line where the fold turns under
            ax.plot(x + 0.03, y - 0.05, color="black", lw=0.8, alpha=0.5)
    for hx, hy in hubs:
        ax.plot([hx], [hy], marker="o", ms=7, color="black")
    ax.set_title("Ex. 27/28 — Drapery: folds radiate from the hub",
                 fontsize=10)
    return _save(fig, "nicolaides_fig5_drapery_hub.png")


# ---------------------------------------------------------------- Sec. 10
def proportions_figure():
    """The simple proportions: the torso is two equal halves
    (shoulders->waist, waist->thigh) and that half-torso is the UNIT.
    Shoulder width = 1 unit; neck = 1/3 unit; shoulder->elbow = 1;
    elbow->wrist = 1; collarbone->top of head ~ 1; knee splits the
    leg into 1.5 + 1.5. The diagram is a map, not a drawing."""
    u = 1.0  # the unit: half a torso
    fig, ax = plt.subplots(figsize=(6, 7.5))
    ax.set_aspect("equal")
    ax.axis("off")
    # stick figure with the unit grid
    shoulder_y, waist_y, thigh_y = 2 * u, 1 * u, 0.0
    head_top = 3 * u
    knee_y, foot_y = -1.5 * u, -3.0 * u
    # torso (two equal halves) and head
    ax.plot([0, 0], [thigh_y, shoulder_y], color="black", lw=2)
    ax.add_patch(plt.Circle((0, 2.5 * u), 0.5 * u, fill=False, lw=1.5))
    ax.plot([-0.5 * u, 0.5 * u], [shoulder_y, shoulder_y], color="black", lw=2)
    ax.plot([-0.5 * u, -0.55 * u], [shoulder_y, waist_y], color="black", lw=1.2)
    ax.plot([0.5 * u, 0.55 * u], [shoulder_y, waist_y], color="black", lw=1.2)
    ax.plot([-0.45 * u, -0.4 * u], [thigh_y, knee_y], color="black", lw=1.2)
    ax.plot([0.45 * u, 0.4 * u], [thigh_y, knee_y], color="black", lw=1.2)
    ax.plot([-0.4 * u, -0.4 * u], [knee_y, foot_y], color="black", lw=1.2)
    ax.plot([0.4 * u, 0.4 * u], [knee_y, foot_y], color="black", lw=1.2)
    # unit grid on the right
    for i, (y0, y1, lab) in enumerate([
            (shoulder_y, waist_y, "1 = half torso"),
            (waist_y, thigh_y, "1 = half torso"),
            (2 * u, head_top, "head ~1"),
            (knee_y, foot_y, "1.5"),
            (thigh_y, knee_y, "1.5")]):
        ax.plot([1.1 * u, 1.7 * u], [y0, y0], color="grey", lw=0.8,
                linestyle="--")
        ax.plot([1.1 * u, 1.7 * u], [y1, y1], color="grey", lw=0.8,
                linestyle="--")
        ax.text(1.8 * u, (y0 + y1) / 2, lab, fontsize=9, va="center")
    ax.text(-0.6 * u, shoulder_y + 0.15, "shoulders = 1 unit",
            fontsize=9, ha="center")
    ax.text(0, -3.5 * u, "Sec. 10 — The simple proportions (a map, not a drawing)",
            fontsize=10, ha="center")
    ax.set_xlim(-2.2, 4.2)
    ax.set_ylim(-3.9, 3.6)
    return _save(fig, "nicolaides_fig6_proportions.png")


# ---------------------------------------------------------------- Ex. 45/46/56
def straight_vs_curve():
    """Design: the greatest contrast in line is straight vs curve.
    A line has no character by itself — only in comparison. The
    contour alternates straight and curved segments, and the eye is
    led along a diagonal path through the frame (Ex. 56)."""
    fig, ax = _new_ax()
    # frame
    ax.plot([-1.3, 1.3, 1.3, -1.3, -1.3], [-1.7, -1.7, 1.7, 1.7, -1.7],
            color="black", lw=1.6)
    # alternating straight / curved contour around a figure
    th = np.linspace(0.15, 2 * np.pi - 0.4, 240)
    x = 0.85 * np.cos(th)
    y = 1.35 * np.sin(th)
    ax.plot(x, y, color="black", lw=1.4)
    # straight chords cutting across (the straight answer to the curve)
    ax.plot([-0.85, 0.85], [0.9, 0.45], color="black", lw=2.2)
    ax.plot([-0.8, 0.75], [-0.9, -1.15], color="black", lw=2.2)
    # the path for the eye: a diagonal through the frame
    ax.plot([-1.3, 1.3], [-1.7, 1.7], color="grey", lw=1.0,
            linestyle="--")
    ax.annotate("", xy=(1.25, 1.6), xytext=(-1.25, -1.6),
                arrowprops=dict(arrowstyle="->", color="grey", lw=1.2))
    ax.set_title("Ex. 45/46/56 — Straight vs curve; the eye's diagonal path",
                 fontsize=10)
    return _save(fig, "nicolaides_fig7_straight_curve.png")


# ---------------------------------------------------------------- Ex. 31/32
def sustained_study(seed=53):
    """The sustained study, in three layers on three sheets:
    (1) extended gesture, light; (2) contour over it on tracing paper;
    (3) modelling — the lightest part is now actually the lightest,
    the darkest actually the darkest (unlike the modelled drawing,
    where dark meant 'far back')."""
    rng = np.random.default_rng(seed)
    fig, ax = _new_ax()
    t = np.linspace(0, 2 * np.pi, 500)
    x = 0.8 * np.cos(t)
    y = 1.3 * np.sin(t)
    # layer 1: gesture (light grey scribble)
    gx = x + rng.normal(0, 0.12, t.size)
    gy = y + rng.normal(0, 0.12, t.size)
    ax.plot(gx, gy, color="0.75", lw=0.8, alpha=0.9)
    # layer 2: contour (black, drawn only while looking at the model)
    ax.plot(x, y, color="black", lw=1.3)
    # layer 3: modelling — dark where the form turns away, light kept
    n = 2600
    ang = rng.uniform(0, 2 * np.pi, n)
    rad = np.abs(rng.normal(0, 0.35, n))
    mx = rad * np.cos(ang) * 0.75
    my = rad * np.sin(ang) * 1.2
    dark = np.clip(0.15 + 0.8 * (mx < -0.1), 0, 1)
    ax.scatter(mx, my, s=2.0, c=dark, cmap="Greys", vmin=0, vmax=1,
               alpha=0.5, linewidths=0)
    ax.set_title("Ex. 31/32 — Sustained study: gesture, contour, modelling",
                 fontsize=10)
    return _save(fig, "nicolaides_fig8_sustained_study.png")


def main():
    blind_contour()
    gesture_scribble()
    cross_contours()
    weight_model()
    drapery_hub()
    proportions_figure()
    straight_vs_curve()
    sustained_study()
    print("Nicolaides — figures generated:")
    for name in sorted(FIGS):
        p = FIGS[name]
        print(f"  {name}: {os.path.getsize(p)} bytes")
    return FIGS


if __name__ == "__main__":
    main()
