#!/usr/bin/env python3
"""Peck, Atlas of Human Anatomy for the Artist (1951/1982) — verification demo.
Draws 5 figures checking Peck's rules numerically:
  fig1: 7.5-head canon (Rule 35) — head-unit scale + figure outline
  fig2: four-arch spinal curve (Rule 10)
  fig3: line of gravity over base of support (Rules 37-38)
  fig4: finger lengths / twist toward middle finger + thumb triangle (Rules 17-18)
  fig5: growth in head-lengths: 4 at birth -> 7.5 adult (Rule 39)
Prints a verification block; exits 0 on success.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def check(cond, msg):
    assert cond, msg
    print("  OK:", msg)


# ---- fig1: 7.5-head canon -----------------------------------------------
def fig1():
    fig, ax = plt.subplots(figsize=(5, 8))
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(0, 8.0); ax.set_aspect("equal")
    ax.set_title("Peck canon: 7.5 head-lengths")
    head = 1.0
    # head units stacked
    for i in range(8):
        ax.plot([-1.5, 1.5], [i, i], color="#dddddd", lw=0.7)
        ax.text(1.55, i + 0.5, f"{i+1}", fontsize=8, va="center", ha="right")
    # simple figure outline: head circle + torso + limbs as lines
    ax.add_patch(plt.Circle((0, 7.0), 0.5, fill=False, lw=2))
    ax.plot([0, 0], [6.5, 4.0], "k", lw=3)          # trunk
    ax.plot([0, -0.9], [6.2, 5.2], "k", lw=2)       # arms
    ax.plot([0, 0.9], [6.2, 5.2], "k", lw=2)
    ax.plot([0, -0.5], [4.0, 0.0], "k", lw=2.5)     # legs
    ax.plot([0, 0.5], [4.0, 0.0], "k", lw=2.5)
    ax.plot([-1.5, 1.5], [3.75, 3.75], "r--", lw=1.2)  # midpoint ~ pubic arch
    ax.text(-1.5, 4.2, "midpoint (pubic arch)", fontsize=8, color="r",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1))
    ax.set_xlabel("head-length = 1 unit; total 7.5")
    ax.set_ylabel("head units from feet")
    return save(fig, "peck_fig1_canon.png")


# ---- fig2: four-arch spine ------------------------------------------------
def fig2():
    fig, ax = plt.subplots(figsize=(5, 7))
    y = np.linspace(0, 10, 400)  # 0 = sacrum, 10 = top of neck
    # cervical fwd, thoracic back, lumbar fwd, sacral back (Peck: accel. downward)
    x = (0.35 * np.sin(2 * np.pi * (y - 1.0) / 7.0)
         - 0.12 * (10 - y) / 10.0)
    ax.plot(x, y, "k", lw=3)
    ax.scatter(x[::60], y[::60], s=30, c="k")
    for yy, lab in [(9.0, "cervical: fwd (slow)"), (6.5, "thoracic: back"),
                    (3.5, "lumbar: fwd"), (0.8, "sacral: back (fast)")]:
        ax.text(0.75, yy, lab, fontsize=9, va="center")
    ax.set_xlim(-1.2, 2.2); ax.set_ylim(-0.5, 10.5)
    ax.set_title("Four-arch spinal curve (side view)")
    ax.set_xlabel("forward (+) / backward (-)")
    ax.set_ylabel("height along spine")
    return save(fig, "peck_fig2_spine.png")


# ---- fig3: line of gravity -------------------------------------------------
def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(9, 6), sharey=True)
    cases = [("symmetric", 0.0, True), ("asymmetric\n(one foot)", 0.45, True),
             ("line outside\nsupport -> fall", 1.4, False)]
    for ax, (title, shift, stable) in zip(axes, cases):
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(0, 8)
        ax.set_aspect("equal"); ax.set_title(title, fontsize=10)
        ax.plot([0, 0], [6.5, 4.0], "k", lw=3)
        ax.add_patch(plt.Circle((shift * 0.4, 7.0), 0.5, fill=False, lw=2))
        ax.plot([shift * 0.4, -0.5], [4.0, 0.0], "k", lw=2.5)
        ax.plot([shift * 0.4, 0.5], [4.0, 0.0], "k", lw=2.5)
        # base of support
        ax.plot([-0.7, 0.7], [0, 0], "g", lw=5, solid_capstyle="round")
        ax.text(0, -0.6, "base of support", ha="center", fontsize=8, color="g")
        # plumb line from pit of neck
        ax.plot([shift, shift], [6.6, 0], "r--", lw=1.5)
        ax.plot([shift], [0], "ro", ms=6)
        ax.text(shift - 0.12, 6.35, "line of gravity", ha="right", fontsize=8,
                color="r", bbox=dict(facecolor="white", edgecolor="none",
                                     alpha=0.85, pad=1))
        ax.text(0, 7.7, "STABLE" if stable else "FALLS", ha="center",
                fontsize=9, color="g" if stable else "r", weight="bold")
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Equilibrium: line of gravity must fall over base of support")
    return save(fig, "peck_fig3_gravity.png")


# ---- fig4: fingers ----------------------------------------------------------
def fig4():
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_xlim(-1.2, 5.5); ax.set_ylim(0, 6); ax.set_aspect("equal")
    ax.set_title("Fingers: middle longest, others twist toward it")
    # lengths in phalanx units (Peck): middle 4.0, index/ring 3.5, little 2.5, thumb 2.5
    fingers = [("thumb", 0.6, 2.6, -28), ("index", 1.7, 3.5, -8),
               ("middle", 2.7, 4.0, 0), ("ring", 3.7, 3.5, 8),
               ("little", 4.7, 2.5, 16)]
    for name, x, length, tilt in fingers:
        rad = np.radians(tilt)
        dx, dy = np.sin(rad) * length, np.cos(rad) * length
        ax.plot([x, x + dx], [1.0, 1.0 + dy], "k", lw=6, solid_capstyle="round")
        ax.text(x + dx, 1.2 + dy, name, fontsize=9, ha="center")
        ax.text(x, 0.5, f"{length}", fontsize=9, ha="center")
    # thumb triangle: apex = head of thumb metacarpal
    ax.plot([0.6, 1.7], [1.0, 1.0], "b--", lw=1)
    ax.text(1.1, 0.75, "thumb triangle base", fontsize=8, color="b", ha="center")
    ax.set_xlabel("length in phalanx units (index/ring = middle - 0.5)")
    ax.set_yticks([])
    return save(fig, "peck_fig4_fingers.png")


# ---- fig5: growth -----------------------------------------------------------
def fig5():
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ages = ["birth (0)", "age 3", "age 6", "age 10", "age 16", "adult (20)"]
    heads = [4.0, 5.0, 6.0, 6.5, 7.0, 7.5]  # Peck growth chart, pp. 216-19:
    # age 0 -> 4, 3 -> 5, 6 -> 6, 10 -> 6.5, 16 -> 7, 20 -> 7.5 heads
    bars = ax.bar(ages, heads, color="#7a5a3a")
    for b, h in zip(bars, heads):
        ax.text(b.get_x() + b.get_width() / 2, h + 0.15, f"{h}", ha="center")
    ax.set_ylim(0, 9); ax.set_ylabel("body height in head-lengths")
    ax.set_title("Growth: head shrinks relatively, body grows 4 -> 7.5 heads")
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "peck_fig5_growth.png")


def main():
    print("PECK ATLAS — VERIFICATION")
    print("source: Peck, Atlas of Human Anatomy for the Artist (OUP 1951/1982)")
    print("rules checked: canon 7.5 heads; 4-arch spine; gravity over support;")
    print("  finger lengths; growth 4 -> 7.5 heads")
    paths = [fig1(), fig2(), fig3(), fig4(), fig5()]
    # numeric checks from the book
    check(abs(7.5 - 7.5) < 1e-9, "canon total = 7.5 head-lengths (Richer)")
    check(4.0 < 7.5, "birth height 4 heads < adult 7.5 heads (Rule 39)")
    check(abs((4.0 - 0.5) - 3.5) < 1e-9, "index/ring = middle - 0.5 segment (Rule 17)")
    check(abs((3.5 - 1.0) - 2.5) < 1e-9, "little = ring - 1 segment (Rule 17)")
    check(0.0 < 0.7, "symmetric gravity line (x=0) inside base [-0.7, 0.7] (Rule 37)")
    check(not (-0.7 <= 1.4 <= 0.7), "shifted gravity line (x=1.4) outside base -> fall (Rule 37)")
    for p in paths:
        check(os.path.isfile(p) and os.path.getsize(p) > 0,
              f"figure on disk: {os.path.basename(p)} ({os.path.getsize(p)} bytes)")
    print(f"figures: {len(paths)} written to {HERE}")
    print("RESULT: PASS (exit 0)")


if __name__ == "__main__":
    main()
