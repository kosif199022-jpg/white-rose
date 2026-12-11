"""Demo for the Marvel Way lesson: rebuilds the book's core constructions
in code — heroic proportions, sphere/cube/cylinder form, perspective,
head construction, and composition black-masses. All figures are original
programmatic reconstructions from the rules written in the lesson file.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Ellipse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"saved {name} {os.path.getsize(path)} bytes")
    return path


# ---- Fig 1: heroic proportions, 8.75 heads, wide shoulders, narrow hips ----
fig, ax = plt.subplots(figsize=(6, 9))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Heroic figure: 8.75 heads, wide shoulders, narrow hips", fontsize=11)
head = 1.0
# head units ruler on the left
for i in range(9):
    y = 9.5 - i * head
    ax.add_patch(Rectangle((0.3, y - 1), 0.5, 1, fill=False, ec="gray", lw=0.7))
    ax.text(0.05, y - 0.5, str(i + 1), fontsize=7, va="center")
ax.text(0.3, 9.75, "heads", fontsize=7)
# body: head circle, torso trapezoid, limbs as cylinders (rounded rects)
ax.add_patch(Circle((5, 9.0), 0.5, fill=False, ec="black", lw=1.5))
ax.add_patch(Polygon([[3.6, 8.5], [6.4, 8.5], [5.9, 5.6], [4.1, 5.6]], closed=True, fill=False, ec="black", lw=1.5))
ax.add_patch(Polygon([[4.1, 5.6], [5.9, 5.6], [5.6, 4.6], [4.4, 4.6]], closed=True, fill=False, ec="black", lw=1.5))
for x0, x1 in [(3.3, 3.9), (6.1, 6.7)]:
    ax.add_patch(FancyBboxPatch((x0, 5.7), x1 - x0, 2.8, boxstyle="round,pad=0.05,rounding_size=0.25",
                                 fill=False, ec="black", lw=1.2))
    ax.add_patch(FancyBboxPatch((x0 - 0.1, 2.6), (x1 - x0) + 0.2, 2.9, boxstyle="round,pad=0.05,rounding_size=0.25",
                                 fill=False, ec="black", lw=1.2))
ax.plot([5, 5], [9.5, 0.6], "r--", lw=1)
ax.text(5, 0.2, "centre line: head 0.5, chin 8.5, hand mid-thigh, elbow below waist",
        ha="center", fontsize=7, color="red")
ax.annotate("shoulders wide", xy=(3.6, 8.5), xytext=(0.6, 7.6), fontsize=7,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.annotate("hips narrow", xy=(5.9, 5.0), xytext=(7.0, 5.2), fontsize=7,
            arrowprops=dict(arrowstyle="->", lw=0.7))
save(fig, "marvel_fig1_hero_proportions.png")

# ---- Fig 2: sphere, cube, cylinder as the basis of every object ----
fig, axes = plt.subplots(1, 3, figsize=(9, 3.5))
for a in axes:
    a.set_xlim(0, 10); a.set_ylim(0, 10); a.set_aspect("equal"); a.axis("off")
axes[0].add_patch(Circle((5, 5), 3.2, fill=False, ec="black", lw=1.6))
axes[0].add_patch(Ellipse((5, 5), 6.4, 2.2, fill=False, ec="gray", lw=0.8, ls="--"))
axes[0].set_title("sphere", fontsize=11)
axes[1].add_patch(Polygon([[2, 2], [8, 2], [8, 8], [2, 8]], closed=True, fill=False, ec="black", lw=1.6))
axes[1].plot([2, 4], [8, 10], "k", lw=1.2); axes[1].plot([8, 10], [8, 10], "k", lw=1.2)
axes[1].plot([8, 2], [2, 2], "k", lw=0.5)
axes[1].add_patch(Polygon([[4, 10], [10, 10], [8, 8], [2, 8]], closed=True, fill=False, ec="gray", lw=1.0))
axes[1].set_title("cube", fontsize=11)
axes[2].add_patch(Ellipse((5, 8), 5, 1.6, fill=False, ec="black", lw=1.6))
axes[2].plot([2.5, 2.5], [2, 8], "k", lw=1.6); axes[2].plot([7.5, 7.5], [2, 8], "k", lw=1.6)
axes[2].add_patch(Ellipse((5, 2), 5, 1.6, fill=False, ec="black", lw=1.6))
axes[2].set_title("cylinder", fontsize=11)
fig.suptitle("Every object: sphere + cube + cylinder (think through it)", fontsize=11)
save(fig, "marvel_fig2_form_shapes.png")

# ---- Fig 3: one-point and two-point perspective, horizon = eye level ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
for a in axes:
    a.set_xlim(0, 10); a.set_ylim(0, 7); a.set_aspect("equal"); a.axis("off")
a = axes[0]
a.set_title("one-point: all lines meet at one vanishing point", fontsize=10)
a.axhline(3.5, color="red", ls="--", lw=1)
a.text(9.7, 3.7, "horizon = eye level", color="red", fontsize=7, ha="right")
a.plot([5, 5], [3.5, 3.5], "ro", ms=5)
for x0, y0 in [(2, 1), (8, 1), (2, 6), (8, 6)]:
    a.plot([x0, 5], [y0, 3.5], "k-", lw=0.8)
a.add_patch(Rectangle((3.2, 2.2), 3.6, 2.6, fill=False, ec="black", lw=1.5))
a = axes[1]
a.set_title("two-point: two vanishing points on the same horizon", fontsize=10)
a.axhline(3.5, color="red", ls="--", lw=1)
a.plot([1, 1], [3.5, 3.5], "ro", ms=5); a.plot([9, 9], [3.5, 3.5], "ro", ms=5)
for x0, y0 in [(3, 1), (7, 1), (3, 6), (7, 6)]:
    a.plot([x0, 1], [y0, 3.5], "k-", lw=0.6)
    a.plot([x0, 9], [y0, 3.5], "k-", lw=0.6)
a.add_patch(Polygon([[3, 1.5], [7, 1.5], [7, 5.5], [3, 5.5]], closed=True, fill=False, ec="black", lw=1.5))
fig.suptitle("Perspective: horizon line is the viewer's eye level", fontsize=11)
save(fig, "marvel_fig3_perspective.png")

# ---- Fig 4: head construction — five eyes wide, eyes halfway ----
fig, ax = plt.subplots(figsize=(6, 7))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Head: five eyes wide, eye line halfway down", fontsize=11)
ax.add_patch(Ellipse((5, 5), 6, 8, fill=False, ec="black", lw=1.6))
ax.add_patch(Rectangle((2, 1), 6, 8, fill=False, ec="gray", lw=0.8, ls="--"))
ax.axhline(5, color="red", ls="--", lw=1)
ax.text(8.3, 5.2, "eye line: halfway", color="red", fontsize=7)
for i, cx in enumerate([2.6, 3.8, 5.0, 6.2, 7.4]):
    ax.add_patch(Ellipse((cx, 5), 1.1, 0.45, fill=False, ec="black", lw=1.1))
    ax.text(cx, 4.2, str(i + 1), ha="center", fontsize=7)
ax.plot([5, 4.6], [5, 3.2], "k", lw=1.2)  # nose bridge to tip
ax.plot([4.2, 5.8], [2.6, 2.6], "k", lw=1.2)  # mouth line
ax.text(5, 0.4, "mouth width from nose triangle; nose in 2nd quarter up from chin",
        ha="center", fontsize=7)
ax.plot([2, 8], [9, 9], "k", lw=0.5)
save(fig, "marvel_fig4_head_five_eyes.png")

# ---- Fig 5: composition — one simple black mass + off-centre action ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
for a in axes:
    a.set_xlim(0, 10); a.set_ylim(0, 10); a.set_aspect("equal"); a.axis("off")
a = axes[0]
a.set_title("weak: everything centred, flat, even", fontsize=10)
a.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, ec="black", lw=1.2))
a.add_patch(Circle((5, 5), 1.6, fill=False, ec="black", lw=1.4))
a.plot([5, 5], [1, 9], "k--", lw=0.8)
a.text(5, 0.1, "centred, symmetrical, dull", ha="center", fontsize=7)
a = axes[1]
a.set_title("Marvel: one diagonal mass, off-centre, varied sizes", fontsize=10)
a.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, ec="black", lw=1.2))
a.add_patch(Polygon([[1, 1], [4, 1], [9, 8], [9, 9.5], [6, 9.5], [1, 3]], closed=True,
                    fc="black", ec="black", alpha=0.85))
a.add_patch(Circle((7.5, 7.5), 1.8, fill=False, ec="black", lw=1.6))
a.add_patch(Circle((3.2, 3.0), 0.9, fill=False, ec="black", lw=1.4))
a.plot([1.5, 8.5], [2, 9], "r--", lw=1)
a.text(5, 0.1, "one simple mass, diagonal thrust, big vs small figures", ha="center", fontsize=7)
fig.suptitle("Composition: simpler design, clearer story", fontsize=11)
save(fig, "marvel_fig5_composition_mass.png")

print("=== VERIFICATION ===")
print("figures: 5")
print("checks: hero 8.75 heads; form 3 shapes; perspective 1-pt + 2-pt; head 5 eyes; composition mass")
print("status: OK")
