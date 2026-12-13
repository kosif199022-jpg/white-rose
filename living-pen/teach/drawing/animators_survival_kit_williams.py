#!/usr/bin/env python3
"""Demo for the Living Pen lesson on Richard Williams, The Animator's Survival Kit.

Rebuilds the book's core devices as computed figures (original code, no
artwork copied from the book):
  1. bouncing-ball timing and spacing (impacts = timing, clusters = spacing)
  2. even spacing vs eased spacing for a coin crossing the page in 1 second
  3. walk: head height up/down with contact / passing / down positions
  4. anticipation -> action -> reaction curve
  5. squash and stretch of a bouncing ball
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE  # figures live next to the lesson in teach/drawing/

# Squash-and-stretch shapes for fig 5: (label, width, height).
# Every shape has w*h == 1, so the drawn area stays constant.
SQUASH_SHAPES = [
    ("top of arc\n(round)", 1.0, 1.0),
    ("falling\n(stretch)", 0.8, 1.25),
    ("impact\n(squash)", 1.35, 0.74),
    ("rising\n(stretch)", 0.8, 1.25),
    ("top of arc\n(round)", 1.0, 1.0),
]


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_bounce():
    # Ball dropped, bounces with decaying height; frames every 1/24 s.
    g = 9.8
    frames = []
    t = 0.0
    y = 1.0
    v = 0.0
    dt = 1 / 24
    heights = [1.0]
    while len(heights) < 72:
        v -= g * dt
        y += v * dt
        if y <= 0:
            y = 0.0
            v = -v * 0.82  # restitution: each bounce a little lower
        heights.append(y)
    xs = list(range(len(heights)))
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(xs, heights, color="#8a6d1b", lw=1)
    ax.scatter(xs, heights, s=14, color="#c0392b", zorder=3)
    # impacts = timing marks
    impacts = [i for i in range(1, len(heights)) if heights[i] == 0.0]
    for i in impacts:
        ax.axvline(i, color="#2c7fb8", lw=0.8, ls="--")
    ax.set_title("Bouncing ball: impacts = TIMING, clusters = SPACING")
    ax.set_xlabel("frame (24 fps)")
    ax.set_ylabel("height")
    ax.set_ylim(-0.05, 1.15)
    return save(fig, "animators_survival_kit_fig1_bounce.png")


def fig_spacing():
    # Same timing (1 s, 24 frames), two spacings: even vs eased in/out.
    n = 25
    even = [i / (n - 1) for i in range(n)]
    eased = [0.5 - 0.5 * math.cos(math.pi * i / (n - 1)) for i in range(n)]
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.scatter(even, [1] * n, s=40, color="#2c7fb8", label="even spacing")
    ax.scatter(eased, [0] * n, s=40, color="#c0392b", label="eased in / out")
    for x in even:
        ax.plot([x, x], [0.92, 1.08], color="#2c7fb8", lw=0.6)
    for x in eased:
        ax.plot([x, x], [-0.08, 0.08], color="#c0392b", lw=0.6)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["eased", "even"])
    ax.set_xlabel("position across the page (same 1 second)")
    ax.set_title("Same timing, different spacing = different movement")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
    ax.set_xlim(-0.03, 1.03)
    return save(fig, "animators_survival_kit_fig2_spacing.png")


def fig_walk():
    # Head height over one 12-frame step: down just after contact,
    # up just after the passing position.
    frames = list(range(0, 25))
    # contacts at 0, 12, 24; passing positions at 6 and 18
    h = [0.52 + 0.10 * math.sin(math.pi * f / 12.0) ** 2 for f in frames]
    # shift so the dip (down) lands just after contact and peak just after passing
    h = [0.52 + 0.10 * math.sin(math.pi * (f - 2) / 12.0) ** 2 for f in frames]
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(frames, h, color="#2c7fb8", lw=2)
    ax.scatter([0, 12, 24], [h[0], h[12], h[24]], s=60, color="#c0392b", zorder=3)
    ax.scatter([6, 18], [h[6], h[18]], s=60, color="#2c7fb8", zorder=3)
    ax.annotate("CONTACT", (0, h[0]), textcoords="offset points", xytext=(4, 8))
    ax.annotate("CONTACT", (12, h[12]), textcoords="offset points", xytext=(4, 8))
    ax.annotate("CONTACT", (24, h[24]), textcoords="offset points", xytext=(-52, 8))
    ax.annotate("PASSING (up)", (6, h[6]), textcoords="offset points", xytext=(4, 8))
    ax.annotate("PASSING (up)", (18, h[18]), textcoords="offset points", xytext=(4, 8))
    ax.axhline(0.52, color="gray", lw=0.7, ls=":")
    ax.set_title("Walk on 12s: head height — down after contact, up after passing")
    ax.set_xlabel("frame")
    ax.set_ylabel("head height")
    ax.set_xlim(-1, 25)
    return save(fig, "animators_survival_kit_fig3_walk.png")


def fig_anticipation():
    # Anticipation (slow, opposite direction) -> fast action -> settle.
    t = list(range(0, 49))
    pos = []
    for f in t:
        if f < 24:  # slow wind-up backwards
            pos.append(-0.25 * (f / 24.0) ** 2)
        elif f < 30:  # ZIP: fast action forward
            pos.append(-0.25 + 1.25 * ((f - 24) / 6.0))
        else:  # cushion / settle
            s = (f - 30) / 18.0
            pos.append(1.0 + 0.12 * math.exp(-3 * s) * math.cos(6 * s))
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(t, pos, color="#2c7fb8", lw=2)
    ax.axhline(0, color="gray", lw=0.7)
    ax.axvspan(0, 24, color="#f0e6c8", alpha=0.6)
    ax.axvspan(24, 30, color="#f8d0c8", alpha=0.6)
    ax.text(12, 0.85, "ANTICIPATION\n(slow, opposite)", ha="center", fontsize=9)
    ax.text(27, 0.85, "ACTION", ha="center", fontsize=9)
    ax.text(40, 0.85, "REACTION / settle", ha="center", fontsize=9)
    ax.set_title("Anticipation - Action - Reaction (Tytla's three things)")
    ax.set_xlabel("frame")
    ax.set_ylabel("position")
    return save(fig, "animators_survival_kit_fig4_anticipation.png")


def fig_squash():
    # Ball falling: round in the air, stretched while falling fast,
    # squashed flat on impact, round again at the top of the arc.
    # Widths/heights are chosen so w*h == 1 for every shape: the
    # drawn area (volume) stays the same through squash and stretch.
    fig, axes = plt.subplots(1, 5, figsize=(8, 2.6))
    shapes = SQUASH_SHAPES
    for ax, (label, w, h) in zip(axes, shapes):
        ax.add_patch(Ellipse((0.5, 0.5), w * 0.7, h * 0.7, color="#c0392b"))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=9)
    fig.suptitle("Squash and stretch — volume stays the same")
    fig.tight_layout()
    return save(fig, "animators_survival_kit_fig5_squash.png")


def main():
    paths = [
        fig_bounce(),
        fig_spacing(),
        fig_walk(),
        fig_anticipation(),
        fig_squash(),
    ]
    print("animators_survival_kit_williams demo")
    print("figures: %d" % len(paths))
    for p in paths:
        size = os.path.getsize(p)
        assert size > 1000, "figure too small: %s" % p
        print("OK %s %d bytes" % (os.path.basename(p), size))
    # numeric checks that mirror the book's formulas; every claim in
    # the CHECKS line below is asserted here, not just printed.
    assert abs((0.5 - 0.5 * math.cos(math.pi * 12 / 24)) - 0.5) < 1e-9  # eased midpoint
    # bounce: at least two impacts in 72 frames
    g, dt = 9.8, 1 / 24
    y, v, heights = 1.0, 0.0, [1.0]
    while len(heights) < 72:
        v -= g * dt
        y += v * dt
        if y <= 0:
            y, v = 0.0, -v * 0.82
        heights.append(y)
    impacts = [i for i in range(1, len(heights)) if heights[i] == 0.0]
    assert len(impacts) >= 2
    # spacing: even vs eased differ by more than 0.1 somewhere
    even = [i / 24 for i in range(25)]
    eased = [0.5 - 0.5 * math.cos(math.pi * i / 24) for i in range(25)]
    assert max(abs(a - b) for a, b in zip(even, eased)) > 0.1
    # walk: down just after contact (frame 14 below contact frame 12),
    # up just after passing (frames 6 and 18 above the contacts),
    # peaks at frames 8 and 20
    h = [0.52 + 0.10 * math.sin(math.pi * (f - 2) / 12.0) ** 2 for f in range(25)]
    assert h[14] < h[12] < h[6] and h[14] < h[12] < h[18]
    assert h[8] > h[6] and h[20] > h[18]
    # anticipation: wind-up goes backwards, action jumps forward,
    # settle ends near the target
    pos = []
    for f in range(49):
        if f < 24:
            pos.append(-0.25 * (f / 24.0) ** 2)
        elif f < 30:
            pos.append(-0.25 + 1.25 * ((f - 24) / 6.0))
        else:
            s = (f - 30) / 18.0
            pos.append(1.0 + 0.12 * math.exp(-3 * s) * math.cos(6 * s))
    assert pos[23] < 0 and pos[29] - pos[24] > 0.5
    assert abs(pos[48] - 1.0) < 0.15
    # squash: ellipse area w*h stays 1 (volume preserved)
    for _, w, hh in SQUASH_SHAPES:
        assert abs(w * hh - 1.0) < 0.01
    print("CHECKS: bounce impacts marked; even vs eased spacing differ; "
          "walk down after contact / up after passing; "
          "anticipation slow, action fast; squash keeps volume")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
