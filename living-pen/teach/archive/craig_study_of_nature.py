#!/usr/bin/env python3
"""Craig (1793) — Study of Nature in Drawing Landscape: 4 demo figures.

Rules embodied: part-as-scale (R18-20), landscape from nature without
invention (R2, R8, R17), distant masses keep the near line character
(R25-26) with diagonal shadow hatching right-to-left (R30-32), and a
different touch per material vs one shared sign (R5-6, R28-29).
Runs with matplotlib only; writes 4 PNGs into figures/ next to this file.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

INK = "#2b2118"
PALE = "#8a7d6b"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)
    print(f"wrote {name}")


# ---- Fig 1: part as scale -------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
ax.set_title("Fig 1 — One small part, drawn exactly, becomes the scale",
             fontsize=11, color=INK)
# the accurately drawn small part: one branch, boxed and measured
ax.annotate("", xy=(2.0, 4.6), xytext=(2.0, 5.6),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2))
ax.text(2.15, 5.1, "1 unit", fontsize=9, color=INK)
rng = np.random.default_rng(7)
bx, by = 2.0, 4.0
for dx, dy in [(0, 1.2), (-0.5, 0.9), (0.5, 0.9), (-0.9, 0.5), (0.9, 0.5)]:
    ax.plot([bx, bx + dx], [by, by + dy], color=INK, lw=1.6)
    ax.add_patch(Circle((bx + dx, by + dy), 0.22, fc="#5d7a4a",
                        ec=INK, lw=0.8))
ax.add_patch(plt.Rectangle((1.2, 3.6), 1.6, 2.6, fill=False,
                           ec="#a33", lw=1.5, ls="--"))
ax.text(2.0, 3.35, "PART drawn first,\nclear final lines", ha="center",
        fontsize=9, color="#a33")
# the rest of the tree built from that unit (3 units tall, 2 wide)
ax.plot([5.5, 5.5], [0.6, 3.0], color=INK, lw=3)
for i, (dx, dy, r) in enumerate([(-1.2, 3.4, 0.9), (1.1, 3.6, 0.8),
                                 (0, 4.6, 1.0), (-0.6, 5.4, 0.6),
                                 (0.7, 5.5, 0.6)]):
    ax.add_patch(Circle((5.5 + dx, dy), r, fc="#5d7a4a", ec=INK,
                        lw=0.8, alpha=0.85))
ax.annotate("", xy=(7.6, 0.6), xytext=(7.6, 3.6),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2))
ax.text(7.75, 2.0, "3 units", fontsize=9, color=INK)
ax.text(5.5, 0.25, "whole tree measured from the part", ha="center",
        fontsize=9, color=INK)
ax.text(5, 6.6, "Rules 18–20: draw one small part exactly; it becomes the scale",
        ha="center", fontsize=8.5, color=PALE)
save(fig, "fig1_part_as_scale.png")

# ---- Fig 2: landscape from nature ----------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax.set_title("Fig 2 — A landscape drawn as seen: one oak, one rock, one river",
             fontsize=11, color=INK)
# sky + distant hills (pale, few lines)
ax.add_patch(Polygon([(0, 3.4), (2.5, 4.6), (5, 3.8), (7.5, 4.5), (10, 3.6),
                      (10, 6), (0, 6)], closed=True, fc="#cfd6dd", ec="none"))
ax.plot([0, 2.5, 5, 7.5, 10], [3.4, 4.6, 3.8, 4.5, 3.6], color=PALE, lw=1.2)
# river meandering through the valley
xs = np.linspace(4.2, 6.2, 100)
ys = np.linspace(0, 3.4, 100)
xs = xs + 0.8 * np.sin(ys * 1.8)
ax.fill_betweenx(ys, xs - 0.35, xs + 0.35, color="#7fa8c9", alpha=0.9)
# foreground: single oak (left) and broken ground / rock (right)
ax.plot([1.6, 1.6], [0.4, 2.6], color=INK, lw=4)
for dx, dy, r in [(-0.9, 3.0, 0.8), (0.8, 3.1, 0.75), (0, 3.9, 0.9),
                  (-0.5, 4.5, 0.55), (0.6, 4.6, 0.55)]:
    ax.add_patch(Circle((1.6 + dx, dy), r, fc="#4e6e3e", ec=INK,
                        lw=0.8, alpha=0.9))
ax.add_patch(Polygon([(7.6, 0.4), (8.2, 1.6), (9.3, 1.4), (9.7, 0.4)],
                     closed=True, fc="#9a938a", ec=INK, lw=1.2))
ax.plot([8.0, 8.6], [0.9, 1.3], color=INK, lw=1)
ax.plot([8.6, 9.1], [1.3, 0.8], color=INK, lw=1)
ax.text(1.6, 0.1, "one oak", ha="center", fontsize=9, color=INK)
ax.text(8.65, 0.1, "one rock", ha="center", fontsize=9, color=INK)
ax.text(5.2, 1.6, "one river", ha="center", fontsize=9, color="#2c4a63")
ax.text(5, 5.7, "no mountain raised, no tree planted, no river turned  (Rules 2, 8, 17)",
        ha="center", fontsize=8.5, color=PALE)
save(fig, "fig2_landscape_from_nature.png")

# ---- Fig 3: diagonal shadow + distance -----------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8, 4.5))
fig.suptitle("Fig 3 — Diagonal shadow (right to left) and distance by line character",
             fontsize=11, color=INK)
# left: diagonal hatching
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
ax.set_title("shadow hatching: right → left", fontsize=10, color=INK)
ax.add_patch(Polygon([(2, 1), (6, 1), (6, 5), (2, 5)], closed=True,
                     fc="#e8e2d6", ec=INK, lw=1.5))
for i in range(14):
    x0 = 2.4 + i * 0.28
    ax.plot([x0, x0 - 1.1], [1.2, 4.8], color=INK, lw=1.1, alpha=0.75)
ax.text(4, 5.6, "parallel diagonal lines = unity", ha="center", fontsize=9,
        color=INK)
ax.text(4, 0.4, "shadow memoranda, R30–32", ha="center", fontsize=9,
        color=PALE)
# right: same line character near and far
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
ax.set_title("near parts → distant masses, same line", fontsize=10, color=INK)
# near tree: individual branches
for dx, dy in [(0, 1.4), (-0.6, 1.0), (0.6, 1.0), (-0.3, 1.8), (0.3, 1.8)]:
    ax.plot([3, 3 + dx], [2.2, 2.2 + dy], color=INK, lw=1.4)
    ax.add_patch(Circle((3 + dx, 2.2 + dy), 0.3, fc="#5d7a4a", ec=INK, lw=0.7))
ax.plot([3, 3], [0.6, 2.2], color=INK, lw=2.5)
ax.text(3, 0.2, "near: parts", ha="center", fontsize=9, color=INK)
# distant wood: same character, merged masses, paler
for cx in (7.0, 8.2, 7.6):
    ax.add_patch(Circle((cx, 4.6), 0.55, fc="#9db08a", ec=PALE, lw=0.8))
ax.plot([7.6, 7.6], [3.2, 4.1], color=PALE, lw=1.5)
ax.text(7.6, 2.6, "far: masses", ha="center", fontsize=9, color=PALE)
ax.text(7.6, 0.2, "eye leads, not memory (R25–26)", ha="center", fontsize=9,
        color=PALE)
fig.tight_layout()
save(fig, "fig3_diagonal_shadow.png")

# ---- Fig 4: one touch per material vs one shared sign --------------------
fig, axes = plt.subplots(1, 2, figsize=(8, 4.5))
fig.suptitle("Fig 4 — A different touch for each material (Craig) vs one sign for all (the fault)",
             fontsize=10.5, color=INK)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.set_title("RIGHT: rock / tree / water", fontsize=10, color=INK)
# rock: angular facets
ax.add_patch(Polygon([(1, 7), (3.5, 8.5), (5, 7), (4, 5.5), (1.5, 5.5)],
                     closed=True, fc="#b0a89c", ec=INK, lw=1.4))
ax.plot([2.2, 3.4], [7.6, 6.4], color=INK, lw=1)
ax.plot([3.4, 2.6], [6.4, 5.7], color=INK, lw=1)
ax.text(3, 4.9, "rock: angles", ha="center", fontsize=9, color=INK)
# tree: clustered masses
for dx, dy, r in [(-0.8, 0, 0.7), (0.8, 0, 0.7), (0, 0.8, 0.8), (0, -0.6, 0.6)]:
    ax.add_patch(Circle((7 + dx, 7 + dy), r, fc="#4e6e3e", ec=INK, lw=0.8))
ax.plot([7, 7], [4.9, 6.2], color=INK, lw=2)
ax.text(7, 4.3, "tree: clusters", ha="center", fontsize=9, color=INK)
# water: horizontal lines
for i, y in enumerate([2.6, 2.1, 1.6, 1.1]):
    ax.plot([1.5, 8.5], [y, y], color="#3f6d8e", lw=1.6 - i * 0.25,
            alpha=0.9 - i * 0.12)
ax.text(5, 0.5, "water: horizontals", ha="center", fontsize=9, color=INK)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.set_title("WRONG: one zig-zag for everything", fontsize=10, color="#a33")
rng = np.random.default_rng(3)
for row, y0, label in [(0, 7.5, "rock?"), (1, 4.8, "tree?"), (2, 2.1, "water?")]:
    x = np.linspace(1.5, 8.5, 24)
    y = y0 + 0.35 * np.sign(np.sin(x * 4 + row))
    ax.plot(x, y, color="#a33", lw=1.4)
    ax.text(5, y0 - 0.9, label, ha="center", fontsize=9, color="#a33")
ax.text(5, 9.3, "the same sign fits all —\nso it represents none (R5–6)",
        ha="center", fontsize=9, color="#a33")
fig.tight_layout()
save(fig, "fig4_material_touches.png")

print("All 4 figures written. OK")
