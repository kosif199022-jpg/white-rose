"""Framed Drawing Techniques — Marcos Mateu-Mestre (2019): executable demo.

Five original figures, each one a direct visual translation of a rule from
the lesson (warm-up, hatching, graphite blocks, 70%-opacity grayscale,
digital rain). Pure matplotlib; no book artwork is reproduced.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    OUT.append((name, os.path.getsize(path)))
    return path


# ---------------------------------------------------------------- fig 1
# Rule 5/6: warm-up zigzags + the eye-hand exercise (eyes fixed on a
# cross point while the hand draws from point to point).
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
ax = axes[0]
rng = np.random.default_rng(7)
x = np.linspace(0, 10, 60)
y = np.cumsum(rng.normal(0, 0.35, 60)) + 5
ax.plot(x, y, color="black", lw=0.8)
ax.plot(x, 5 + 1.5 * np.sin(x), color="black", lw=0.8, alpha=0.6)
ax.set_title("warm-up: loose zigzag / scribble lines", fontsize=10)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")

ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("eye-hand: eyes on X, hand A -> A'", fontsize=10)
ax.plot([2, 8], [8, 8], "k-", lw=0.7)
for (px, py, lab) in [(2, 8, "A"), (8, 8, "A'"), (2, 3, "B"), (8, 3, "B'")]:
    ax.plot(px, py, "ko", ms=6)
    ax.text(px, py + 0.7, lab, ha="center", fontsize=11)
ax.plot([5, 5], [5, 5], "rx", ms=14, mew=2)
ax.text(5, 4.2, "eyes fixed here", ha="center", fontsize=9, color="red")
ax.annotate("", xy=(8, 8), xytext=(2, 8),
            arrowprops=dict(arrowstyle="->", color="gray", lw=1.2))
ax.annotate("", xy=(8, 3), xytext=(2, 3),
            arrowprops=dict(arrowstyle="->", color="gray", lw=1.2))
save(fig, "framed_drawing_fig1_warmup_eyehand.png")

# ---------------------------------------------------------------- fig 2
# Rules 8-11: ballpoint hatching — parallel, angle-varied, crosshatch,
# and a gradient made by changing the angle of each pass.
fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
titles = ["parallel hatch", "angle varied", "crosshatch", "gradient"]
for i, ax in enumerate(axes):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titles[i], fontsize=10)
    if i == 0:
        for k in range(12):
            ax.plot([0.5 + k * 0.75, 0.5 + k * 0.75], [1, 9], "k-", lw=0.8)
    elif i == 1:
        for k in range(12):
            ang = np.deg2rad(15 + k * 6)
            cx, cy = 0.5 + k * 0.75, 5
            dx, dy = 4 * np.cos(ang), 4 * np.sin(ang)
            ax.plot([cx - dx, cx + dx], [cy - dy, cy + dy], "k-", lw=0.8)
    elif i == 2:
        for k in range(9):
            ax.plot([0.5 + k, 0.5 + k], [1, 9], "k-", lw=0.7)
            ax.plot([1, 9], [0.5 + k, 0.5 + k], "k-", lw=0.7)
    else:
        for k in range(14):
            n = 3 + k  # denser + steeper as the tone darkens
            for j in range(n):
                xx = 0.5 + k * 0.65
                ax.plot([xx, xx + 0.4], [1 + j * 0.5, 1.4 + j * 0.5], "k-", lw=0.7)
save(fig, "framed_drawing_fig2_hatching_gradient.png")

# ---------------------------------------------------------------- fig 3
# Rules 20-23: graphite block layering — three blocks mashed at the seam
# by a lighter centre block; plus the two-area light/shadow split.
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("graphite blocks: layer, mash the seam, repeat", fontsize=10)
ax.add_patch(plt.Rectangle((1, 2), 3.2, 6, facecolor="0.75", edgecolor="black"))
ax.add_patch(plt.Rectangle((5.8, 2), 3.2, 6, facecolor="0.55", edgecolor="black"))
ax.add_patch(plt.Rectangle((3.6, 2), 3.0, 6, facecolor="0.9", edgecolor="black",
                           linestyle=(0, (3, 2))))
ax.text(2.6, 8.4, "block 1\nlighter", ha="center", fontsize=9)
ax.text(7.4, 8.4, "block 2\ndarker", ha="center", fontsize=9)
ax.text(5.1, 0.9, "centre block hides the seam", ha="center", fontsize=9)
ax.annotate("", xy=(4.2, 5), xytext=(3.4, 5),
            arrowprops=dict(arrowstyle="->", lw=1.2))
ax.annotate("", xy=(6.4, 5), xytext=(6.0, 5),
            arrowprops=dict(arrowstyle="->", lw=1.2))

ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("light vs shadow: two areas only", fontsize=10)
th = np.linspace(0, 2 * np.pi, 200)
ax.fill(np.cos(th) * 3.5 + 5, np.sin(th) * 3.5 + 5, color="0.85",
        edgecolor="black")
ax.fill(np.cos(th[50:151]) * 3.5 + 5, np.sin(th[50:151]) * 3.5 + 5,
        color="0.35", edgecolor="none")
ax.text(3.2, 7.5, "LIGHT", fontsize=10)
ax.text(6.2, 3.0, "SHADOW", fontsize=10, color="white")
ax.annotate("light source", xy=(2.2, 7.8), xytext=(0.2, 9.3),
            arrowprops=dict(arrowstyle="->", lw=1.2), fontsize=9)
save(fig, "framed_drawing_fig3_graphite_blocks.png")

# ---------------------------------------------------------------- fig 4
# Rules 30-32: grayscale at 70% opacity — the same black, the same
# brush; each pass darkens, and the eyedropper picks the new gray.
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("70% black, 1-2-3-4 passes = 4 grays", fontsize=10)
for i in range(4):
    for p in range(i + 1):
        ax.add_patch(plt.Rectangle((1 + i * 2.2, 2), 1.8, 6,
                                   facecolor="black", alpha=0.30,
                                   edgecolor="none"))
    ax.text(1.9 + i * 2.2, 1.3, f"{i + 1} pass{'es' if i else ''}",
            ha="center", fontsize=9)
ax.text(5, 9.2, "same brush, same black — layers do the work",
        ha="center", fontsize=9)

ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("eyedropper chain: A -> B -> C", fontsize=10)
grays = [0.79, 0.58, 0.40, 0.24]
for i, g in enumerate(grays):
    ax.add_patch(plt.Rectangle((1 + i * 2.2, 3), 1.8, 4.5,
                               facecolor=str(g), edgecolor="black"))
    ax.text(1.9 + i * 2.2, 2.3, f"gray {'ABCD'[i]}", ha="center", fontsize=9)
    if i:
        ax.annotate("", xy=(1 + i * 2.2, 5.2), xytext=(0.9 + i * 2.2, 5.2),
                    arrowprops=dict(arrowstyle="->", lw=1.4))
ax.text(5, 9.2, "pick the new gray, paint the next area", ha="center",
        fontsize=9)
save(fig, "framed_drawing_fig4_grayscale_70pct.png")

# ---------------------------------------------------------------- fig 5
# Rules 26-28: digital weather — rain over a pool: slanted streaks with
# varied opacity, highlights on water and pavement.
fig, ax = plt.subplots(figsize=(10, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("digital rain over a pool: streaks + highlights change the meaning",
             fontsize=11)
ax.add_patch(plt.Rectangle((0, 0), 10, 2.2, facecolor="0.82",
                           edgecolor="none"))          # pavement
ax.add_patch(plt.Rectangle((1.5, 0.4), 7, 1.4, facecolor="0.55",
                           edgecolor="black"))         # pool
rng = np.random.default_rng(3)
for _ in range(90):  # rain streaks, slanted by the wind
    x0 = rng.uniform(0, 10); y0 = rng.uniform(2.2, 6)
    ax.plot([x0, x0 - 0.25], [y0, y0 - 0.7], color="0.35",
            lw=0.8, alpha=float(rng.uniform(0.25, 0.8)))
for _ in range(40):  # highlights where rain hits water / pavement
    ax.plot(rng.uniform(1.6, 8.4), rng.uniform(0.5, 1.7), "wo", ms=2.5)
    ax.plot(rng.uniform(0, 10), rng.uniform(0.1, 0.35), "wo", ms=1.8)
ax.text(5, 5.5, "same pool, sunny = calm / rainy = abandoned, tense",
        ha="center", fontsize=10)
ax.text(5, 2.6, "rain streaks: wind slant + varied opacity per line",
        ha="center", fontsize=9)
save(fig, "framed_drawing_fig5_digital_rain.png")

print("FRAMED DRAWING TECHNIQUES — demo verification")
print(f"figures: {len(OUT)}")
for name, size in OUT:
    print(f"  {name}: {size} bytes")
print("exit: 0")
