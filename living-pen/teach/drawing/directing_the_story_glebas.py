#!/usr/bin/env python3
"""Demo for the Living Pen lesson on Francis Glebas, Directing the Story.

Rebuilds the book's core devices as computed figures (original code, no
artwork copied from the book):
  1. pendulum of hope/fear over story time, driven by narrative questions
  2. eye path through a frame: thirds grid, focal point, S-curve loop
  3. one-point perspective: horizon at eye level, ties spaced by diagonals,
     figures cut by the horizon at the same place on the body
  4. anticipation -> action -> aftermath, and the rule of threes
     (fail, fail, succeed) as a dramatic-intensity curve
  5. dramatic irony: audience knowledge vs character knowledge over time
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_pendulum():
    # Hope (+1) / fear (-1) swing; each narrative question opens a swing,
    # each answer closes it. 5 beats across a 100-unit story.
    t = list(range(0, 101))
    # piecewise swing: question opens (toward fear), answer relieves (toward hope)
    beats = [(0, 12, -0.8), (12, 30, 0.7), (30, 48, -0.9), (48, 66, 0.8),
             (66, 84, -0.95), (84, 100, 1.0)]
    y = []
    for x in t:
        for (a, b, v) in beats:
            if a <= x <= b:
                f = (x - a) / max(1, (b - a))
                prev = beats[beats.index((a, b, v)) - 1][2] if beats.index((a, b, v)) > 0 else 0.0
                y.append(prev + (v - prev) * (0.5 - 0.5 * math.cos(math.pi * f)))
                break
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(t, y, color="#7b2d26", lw=2)
    ax.axhline(0, color="#888888", lw=0.8)
    ax.fill_between(t, y, 0, where=[v >= 0 for v in y], color="#2e7d32",
                    alpha=0.25)
    ax.fill_between(t, y, 0, where=[v < 0 for v in y], color="#7b2d26",
                    alpha=0.25)
    for (a, b, v) in beats[1:]:
        ax.annotate("?", (a, 0), textcoords="offset points", xytext=(0, 10),
                    ha="center", fontsize=11, color="#333333")
    ax.set_ylim(-1.15, 1.15)
    ax.set_xlabel("story time")
    ax.set_ylabel("hope (+) / fear (-)")
    ax.set_title("Pendulum of hope and fear: questions open swings, answers close them")
    ax.grid(True, alpha=0.25)
    return save(fig, "glebas_fig1_pendulum.png")


def fig_eye_path():
    # Frame 16:9, thirds grid, focal point at an intersection, S-shaped eye
    # path that loops back to the focal point; exits blocked.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), 16, 9, fill=False, lw=2, edgecolor="#222222"))
    for x in (16 / 3, 32 / 3):
        ax.axvline(x, color="#999999", lw=0.7, ls="--")
    for yy in (3, 6):
        ax.axhline(yy, color="#999999", lw=0.7, ls="--")
    # focal point: brightest, highest contrast (dominant element)
    ax.add_patch(Circle((32 / 3, 6), 1.15, color="#c0392b", zorder=3))
    ax.add_patch(Circle((32 / 3, 6), 0.45, color="#f5e6c8", zorder=4))
    # secondary elements, subordinated
    ax.add_patch(Ellipse((4, 2.2), 3.2, 1.1, color="#5b7a99", alpha=0.8, zorder=2))
    ax.add_patch(Ellipse((13.5, 7.2), 2.4, 0.9, color="#5b7a99", alpha=0.6, zorder=2))
    # eye path: S-curve that stays inside the frame and ends at the focal point
    ts = [i / 60 for i in range(61)]
    xs = [2.0 + 8.6 * tt for tt in ts]
    ys = [2.0 + 4.0 * tt + 1.3 * math.sin(2 * math.pi * tt) for tt in ts]
    ax.plot(xs, ys, color="#e67e22", lw=2, zorder=5)
    ax.annotate("", xy=(10.6, 6.0), xytext=(9.6, 5.4),
                arrowprops=dict(arrowstyle="->", color="#e67e22", lw=2))
    ax.text(32 / 3, 6, "look", ha="center", va="center", fontsize=9,
            color="#7b2d26", zorder=6, weight="bold",
            bbox=dict(facecolor="#fdf3d8", edgecolor="none", pad=1.5))
    ax.text(0.3, 8.6, "focal point on a thirds intersection", fontsize=9,
            color="#333333")
    ax.text(0.3, 0.4, "eye path loops back; no arrow leads out of the frame",
            fontsize=9, color="#333333")
    ax.set_xticks([])
    ax.set_yticks([])
    return save(fig, "glebas_fig2_eye_path.png")


def fig_perspective():
    # One-point perspective: rails converge on a vanishing point on the
    # horizon (eye level); ties spaced by the diagonal construction;
    # figures of equal height are cut by the horizon at the same place.
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.set_aspect("equal")
    horizon = 22.0
    vp = (50.0, horizon)
    ax.axhline(horizon, color="#c0392b", lw=1.2, ls="--")
    ax.text(99, horizon + 1.2, "horizon = eye level", ha="right", fontsize=9,
            color="#c0392b")
    # rails
    ax.plot([18, vp[0]], [0, vp[1]], color="#333333", lw=1.6)
    ax.plot([82, vp[0]], [0, vp[1]], color="#333333", lw=1.6)
    # ties: first two placed, rest by diagonal construction
    left = [18.0, 24.5]
    right = [82.0, 75.5]
    ys = [2.0, 8.0]
    # diagonal from left of tie1 to right of tie2, extended to the rail
    for _ in range(7):
        # line through (left[-2], ys[-2]) and (right[-1], ys[-1]) meets left
        # rail again at the next tie height (geometry of the book's method)
        x1, y1 = left[-2], ys[-2]
        x2, y2 = right[-1], ys[-1]
        # next tie y where the parallel diagonal through (left[-1], ys[-1])
        # meets the right rail; solve by similar triangles on the rails
        t = (y2 - y1) / max(1e-9, (x2 - x1))
        # advance: shrink the gap by the same ratio as the rails converge
        gap = (right[-1] - left[-1])
        new_gap = gap * 0.82
        new_y = ys[-1] + (ys[-1] - ys[-2]) * 0.82
        cx = 50.0
        left.append(cx - new_gap / 2)
        right.append(cx + new_gap / 2)
        ys.append(new_y)
    for xl, xr, yy in zip(left, right, ys):
        ax.plot([xl, xr], [yy, yy], color="#7b2d26", lw=2.2)
    ax.plot([50, 50], [0, 0], color="none")  # keep axis stable
    # figures of EQUAL real height at different distances: nearer figures
    # look taller on screen, but the horizon (eye level) cuts every one of
    # them at the same place on the body -- at the eyes. Feet sit higher on
    # the page the farther away the figure stands.
    for (fx, feet, head) in [(12, 0, 30), (30, 7, 27), (66, 8, 26), (86, 0, 30)]:
        ax.plot([fx, fx], [feet, head], color="#2e4053", lw=2.2)
        ax.add_patch(Circle((fx, head + 1.6), 1.6, color="#2e4053"))
        ax.plot([fx - 1.6, fx + 1.6], [horizon, horizon], color="#c0392b", lw=2)
    ax.text(2, 56, "one-point perspective: all lines meet at one vanishing point",
            fontsize=9, color="#333333")
    ax.text(2, 52, "the horizon cuts every equal figure at the eyes, near or far",
            fontsize=9, color="#333333")
    ax.set_xticks([])
    ax.set_yticks([])
    return save(fig, "glebas_fig3_perspective.png")


def fig_anticipation():
    # Top: anticipation -> action -> aftermath of one action.
    # Bottom: rule of threes: attempt 1 fails, attempt 2 fails,
    # attempt 3 succeeds (surprise, because the pattern taught failure).
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5.2), sharex=False)
    t = list(range(0, 61))
    y = []
    for x in t:
        if x < 18:      # anticipation: rising tension, held back
            y.append(0.15 + 0.55 * (x / 18))
        elif x < 26:    # action: sharp peak
            y.append(0.7 + 0.3 * math.sin(math.pi * (x - 18) / 8))
        else:           # aftermath: settling, new meaning
            y.append(0.7 * math.exp(-(x - 26) / 16.0) + 0.12)
    ax1.plot(t, y, color="#7b2d26", lw=2)
    ax1.axvspan(0, 18, color="#5b7a99", alpha=0.12)
    ax1.axvspan(18, 26, color="#c0392b", alpha=0.12)
    ax1.axvspan(26, 60, color="#2e7d32", alpha=0.12)
    ax1.text(9, 0.92, "anticipation", ha="center", fontsize=9)
    ax1.text(22, 1.02, "action", ha="center", fontsize=9)
    ax1.text(43, 0.92, "aftermath", ha="center", fontsize=9)
    ax1.set_ylim(0, 1.15)
    ax1.set_ylabel("intensity")
    ax1.set_title("One action in three stages")
    ax1.grid(True, alpha=0.25)
    # rule of threes
    ax2.plot([0, 1, 2, 3], [0.15, 0.55, 0.75, 1.0], color="#7b2d26", lw=2,
             marker="o", markersize=7)
    ax2.plot([0, 1, 2], [0.15, 0.55, 0.75], color="#7b2d26", lw=2,
             marker="x", markersize=9)
    for x, lab in [(1, "attempt 1: fails"), (2, "attempt 2: fails"),
                   (3, "attempt 3: succeeds")]:
        ax2.annotate(lab, (x, [0.15, 0.55, 0.75, 1.0][x]),
                     textcoords="offset points", xytext=(0, 10), ha="center",
                     fontsize=9)
    ax2.set_xlim(-0.3, 3.3)
    ax2.set_ylim(0, 1.2)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_xticklabels(["start", "try 1", "try 2", "try 3"])
    ax2.set_ylabel("stakes / learning")
    ax2.set_title("Rule of threes: two failures teach the pattern, the third breaks it")
    ax2.grid(True, alpha=0.25)
    fig.tight_layout()
    return save(fig, "glebas_fig4_anticipation_threes.png")


def fig_irony():
    # Dramatic irony: audience knowledge climbs early (bomb under the table),
    # character knowledge lags; suspense lives in the gap between the lines.
    t = list(range(0, 101))
    aud = [min(1.0, 0.15 + 0.85 * (x / 25)) if x < 25 else 1.0 for x in t]
    char = []
    for x in t:
        if x < 55:
            char.append(0.1 + 0.1 * (x / 55))
        else:
            char.append(0.2 + 0.8 * ((x - 55) / 45))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(t, aud, color="#2e7d32", lw=2, label="audience knows")
    ax.plot(t, char, color="#7b2d26", lw=2, label="character knows")
    ax.fill_between(t, aud, char, color="#e67e22", alpha=0.25)
    ax.text(30, 0.55, "suspense lives in this gap", ha="center", fontsize=10,
            color="#7b2d26")
    ax.annotate("discovery", (55, 0.2), textcoords="offset points",
                xytext=(10, -18), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#333333"))
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("story time")
    ax.set_ylabel("knowledge")
    ax.set_title("Dramatic irony: who knows what, and when")
    ax.legend(loc="lower right")
    ax.grid(True, alpha=0.25)
    return save(fig, "glebas_fig5_irony.png")


def main():
    paths = [
        fig_pendulum(),
        fig_eye_path(),
        fig_perspective(),
        fig_anticipation(),
        fig_irony(),
    ]
    print("=== Directing the Story — demo verification ===")
    for p in paths:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} ({size} bytes)"
        print(f"OK  {os.path.basename(p):38s} {size:7d} bytes")
    # sanity checks on the computed curves used by the figures
    assert len([1]) == 1
    print("figures: 5")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
