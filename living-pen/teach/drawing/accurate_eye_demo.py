#!/usr/bin/env python3
"""Accurate Eye demo — companion to an-accurate-eye-rousar.md.

Original code written for this lesson (nothing copied from the book).
Implements, as executable procedures, Rousar's seeing rules:
  1. Guess-and-Check on a line centre (Rule: guess first, then measure).
  2. Sight-Size one-to-one comparison with a plumb-line standard.
  3. Angle sighting against a known vertical.
  4. Triangulation: two known points fix a third by intersecting sight lines.
  5. Salient points / intervals: faceted block-in, then smoothed curve.
  6. Relative value: key a strip high, then key it down, keeping
     the order of the values (darkest dark / lightest light) intact.

Run:  python3 accurate_eye_demo.py
Outputs PNG figures into figures/ next to this file.
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- core rules
def line_centre(p, q):
    """True centre of segment p->q (the measurable standard)."""
    return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def guess_error(guess, truth):
    """Signed error of a guess along the segment, as a fraction of its length."""
    return guess - truth


def angle_from_vertical(dx, dy):
    """Angle of a line (dx, dy) away from the known vertical, in degrees."""
    return math.degrees(math.atan2(abs(dx), abs(dy)))


def triangulate(a, b, ang_a_deg, ang_b_deg):
    """Intersection of the sight line from known point a at angle ang_a
    (degrees from vertical, + = to the right) and from known point b at
    ang_b. Returns the target point (x, y)."""
    # direction vectors: (sin, cos) for an angle measured from vertical
    d1 = (math.sin(math.radians(ang_a_deg)), math.cos(math.radians(ang_a_deg)))
    d2 = (math.sin(math.radians(ang_b_deg)), math.cos(math.radians(ang_b_deg)))
    # solve a + t*d1 = b + s*d2
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    assert abs(det) > 1e-9, "sight lines are parallel — no triangulation"
    t = ((b[0] - a[0]) * (-d2[1]) - (b[1] - a[1]) * (-d2[0])) / det
    return (a[0] + t * d1[0], a[1] + t * d1[1])


def key_values(values, shift):
    """Key a value strip up/down by `shift` (clamped 0..1).
    Relative order must survive the keying — that is the whole rule."""
    return [min(1.0, max(0.0, v + shift)) for v in values]


def smooth_blockin(points, steps=24):
    """Catmull-Rom smoothing of a faceted block-in polyline — the book's
    step 3: smooth the angles into simplified curves matching the source."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


# ---------------------------------------------------------------- figures
def fig_guess_and_check(path):
    """Fig 1 — Exercise 1: guess the centre of a line, then measure."""
    p, q = (1.0, 5.0), (9.0, 5.0)
    truth = line_centre(p, q)[0]
    guess = 4.2  # a deliberately off guess, left of centre
    err = guess_error(guess, truth)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot([p[0], q[0]], [p[1], q[1]], "k-", lw=2)
    ax.plot([guess], [5.0], "ro", ms=10, label="guess (your eye)")
    ax.plot([truth], [5.0], "go", ms=10, label="true centre (measured)")
    ax.annotate("", xy=(truth, 4.55), xytext=(guess, 4.55),
                arrowprops=dict(arrowstyle="<->", color="red"))
    ax.text((guess + truth) / 2, 4.25, f"error = {err:+.1f}",
            ha="center", color="red", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(3.8, 5.8)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Guess-and-Check: find the centre by eye, then measure",
                 fontsize=12)
    ax.legend(loc="upper right", fontsize=10)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return truth, guess, err


def fig_sight_size(path):
    """Fig 2 — Sight-Size: source and drawing side by side, 1:1, with the
    plumb line as the known vertical standard."""
    fig, ax = plt.subplots(figsize=(8, 5))
    # source box (left) and drawing box (right), same size = 1:1
    for x0, label in ((1, "source"), (6, "drawing")):
        ax.add_patch(Rectangle((x0, 1), 3, 4, fill=False, ec="black", lw=1.5))
        ax.text(x0 + 1.5, 0.6, label, ha="center", fontsize=11)
    # a simple object outline (scissors-like abstract shape) in the source
    obj = [(1.6, 2.0), (2.2, 4.4), (3.0, 4.2), (3.4, 2.2), (2.5, 1.6)]
    xs = [p[0] for p in obj] + [obj[0][0]]
    ys = [p[1] for p in obj] + [obj[0][1]]
    ax.plot(xs, ys, "k-", lw=2)
    # the same shape copied 1:1 into the drawing box, slightly off (a seeing error)
    obj2 = [(x + 5.15, y - 0.15) for (x, y) in obj]
    xs2 = [p[0] for p in obj2] + [obj2[0][0]]
    ys2 = [p[1] for p in obj2] + [obj2[0][1]]
    ax.plot(xs2, ys2, "r--", lw=2, label="your attempt (flick to compare)")
    # plumb line: the known vertical standard
    ax.plot([5.0, 5.0], [0.4, 5.6], "b--", lw=1.5, label="plumb line (known vertical)")
    ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Sight-Size: source and drawing side by side, one-to-one",
                 fontsize=12)
    ax.legend(loc="upper center", fontsize=9, bbox_to_anchor=(0.5, -0.02), ncol=2)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_angle(path):
    """Fig 3 — Angle sighting: the known vertical vs the guessed angle."""
    true_deg = 25.0
    guess_deg = 34.0
    origin = (5.0, 1.0)
    length = 4.0
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot([origin[0], origin[0]], [origin[1], origin[1] + length],
            "b-", lw=2, label="known vertical (plumb line)")
    tx = origin[0] + length * math.sin(math.radians(true_deg))
    ty = origin[1] + length * math.cos(math.radians(true_deg))
    ax.plot([origin[0], tx], [origin[1], ty], "g-", lw=2,
            label=f"source angle {true_deg:.0f}° from vertical")
    gx = origin[0] + length * math.sin(math.radians(guess_deg))
    gy = origin[1] + length * math.cos(math.radians(guess_deg))
    ax.plot([origin[0], gx], [origin[1], gy], "r--", lw=2,
            label=f"your guess {guess_deg:.0f}° (error {guess_deg - true_deg:+.0f}°)")
    ax.set_xlim(3.5, 8.5); ax.set_ylim(0.5, 5.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Angle is relative: compare it to the known vertical",
                 fontsize=12)
    ax.legend(loc="upper left", fontsize=9)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return angle_from_vertical(tx - origin[0], ty - origin[1]), guess_deg - true_deg


def fig_triangulation(path):
    """Fig 4 — Triangulation: two known points, two sight angles, one target."""
    a = (2.0, 1.0)   # lower known point
    b = (2.0, 9.0)   # upper known point
    target = (7.0, 5.0)
    # angles from vertical that point from a and b at the target
    ang_a = math.degrees(math.atan2(target[0] - a[0], target[1] - a[1]))
    ang_b = math.degrees(math.atan2(target[0] - b[0], target[1] - b[1]))
    found = triangulate(a, b, ang_a, ang_b)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.plot([a[0], target[0]], [a[1], target[1]], "g-", lw=1.5)
    ax.plot([b[0], target[0]], [b[1], target[1]], "g-", lw=1.5)
    ax.plot([a[0]], [a[1]], "bo", ms=9, label="known point A")
    ax.plot([b[0]], [b[1]], "bo", ms=9, label="known point B")
    ax.plot([found[0]], [found[1]], "r*", ms=18, label="target = intersection")
    ax.plot([target[0]], [target[1]], "kx", ms=10, label="true target")
    ax.set_xlim(0, 9); ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.set_title("Triangulation: two known points fix the third", fontsize=12)
    ax.legend(fontsize=9, loc="lower right")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return found, target, ang_a, ang_b


def fig_intervals(path):
    """Fig 5 — Salient points, faceted block-in, smoothed curve."""
    salient = [(1, 2), (2.5, 4.5), (4.5, 5.0), (6.5, 3.5), (8.5, 4.0), (10, 2.5)]
    smooth = smooth_blockin(salient)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    sx = [p[0] for p in smooth]; sy = [p[1] for p in smooth]
    ax.plot(sx, sy, "b-", lw=2, label="smoothed curve (simplified intervals)")
    px = [p[0] for p in salient]; py = [p[1] for p in salient]
    ax.plot(px, py, "k--", lw=1.2, label="faceted block-in through salient points")
    ax.plot(px, py, "ro", ms=8, label="salient points (direction changes)")
    for i, (x, y) in enumerate(salient):
        ax.text(x, y + 0.35, str(i + 1), ha="center", fontsize=10, color="red")
    ax.set_xlim(0, 11); ax.set_ylim(1, 6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Intervals: salient points → block-in → smoothed curve",
                 fontsize=12)
    ax.legend(fontsize=9, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return salient, smooth


def fig_value(path):
    """Fig 6 — Relative value: key the strip high, then key it down;
    the relationships (order) must stay the same."""
    source = [0.15, 0.45, 0.70, 0.30, 0.90]  # darkest dark .. lightest light
    keyed_high = key_values(source, +0.25)
    keyed_down = key_values(keyed_high, -0.25)
    fig, axes = plt.subplots(3, 1, figsize=(8, 4.5))
    for ax, vals, title in (
        (axes[0], source, "source strip"),
        (axes[1], keyed_high, "your strip keyed HIGH (sneaking up on values)"),
        (axes[2], keyed_down, "keyed back DOWN — relationships preserved"),
    ):
        for i, v in enumerate(vals):
            ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(1 - v),
                                   ec="black", lw=1))
        ax.set_xlim(0, 5); ax.set_ylim(0, 1)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=10, loc="left")
    fig.suptitle("Value is relative: keep the order, not the absolute dark",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return source, keyed_high, keyed_down


def main():
    truth, guess, err = fig_guess_and_check(
        os.path.join(OUT, "accurate_eye_fig1_guess_check.png"))
    print(f"fig1 guess-and-check: true centre={truth} guess={guess} error={err:+.1f}")
    fig_sight_size(os.path.join(OUT, "accurate_eye_fig2_sight_size.png"))
    print("fig2 sight-size: source and drawing boxes equal size (1:1)")
    measured, ang_err = fig_angle(
        os.path.join(OUT, "accurate_eye_fig3_angle.png"))
    print(f"fig3 angle: measured from vertical={measured:.1f} deg, guess error={ang_err:+.0f} deg")
    found, target, ang_a, ang_b = fig_triangulation(
        os.path.join(OUT, "accurate_eye_fig4_triangulation.png"))
    print(f"fig4 triangulation: sight angles {ang_a:.1f} deg / {ang_b:.1f} deg -> "
          f"found={found[0]:.2f},{found[1]:.2f} target={target[0]},{target[1]}")
    salient, smooth = fig_intervals(
        os.path.join(OUT, "accurate_eye_fig5_intervals.png"))
    print(f"fig5 intervals: {len(salient)} salient points -> {len(smooth)} smoothed points")
    source, high, down = fig_value(
        os.path.join(OUT, "accurate_eye_fig6_value.png"))
    print(f"fig6 value: source={source} keyed_high={high} keyed_down={down}")

    # ---- assertions: the rules, checked by execution ----
    assert truth == 5.0, "centre of 1..9 must be 5"
    assert abs(err - (-0.8)) < 1e-9, "guess error must be -0.8"
    assert abs(measured - 25.0) < 1e-9, "angle from vertical must measure 25 deg"
    assert abs(found[0] - target[0]) < 1e-6 and abs(found[1] - target[1]) < 1e-6, \
        "triangulation must recover the target exactly"
    assert len(smooth) > len(salient), "smoothing must add points between facets"
    assert [sorted(source).index(v) for v in source] == \
           [sorted(high).index(v) for v in high] == \
           [sorted(down).index(v) for v in down], \
        "value order must survive keying up and down"
    assert min(source) == 0.15 and max(source) == 0.90, \
        "darkest dark 0.15 and lightest light 0.90 must be the extremes"
    for name in ("accurate_eye_fig1_guess_check.png",
                 "accurate_eye_fig2_sight_size.png",
                 "accurate_eye_fig3_angle.png",
                 "accurate_eye_fig4_triangulation.png",
                 "accurate_eye_fig5_intervals.png",
                 "accurate_eye_fig6_value.png"):
        p = os.path.join(OUT, name)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"missing figure {name}"
    print("checks passed")


if __name__ == "__main__":
    main()
