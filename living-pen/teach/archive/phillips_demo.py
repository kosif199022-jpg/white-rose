#!/usr/bin/env python3
"""Demo for the Phillips lesson: effect and colour in landscape painting.

Produces 4 PNG figures:
 1. tonal keys — proportions of light / middle tint / dark for three effects
 2. colour harmony — primaries, complements, tertiaries (Phillips Fig. 1)
 3. light-and-shade massing — breadth, opposition, harmony in a landscape
 4. distance fading — aerial perspective: warm saturated foreground
    to pale cool distance
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Wedge
import numpy as np
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fig 1: keys
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
keys = [
    ("Daylight\n(open, light key)", 0.55, 0.30, 0.15),
    ("Reynolds' norm\n(1/4 - 1/2 - 1/4)", 0.25, 0.50, 0.25),
    ("Storm / twilight\n(gloom, sentiment)", 0.12, 0.48, 0.40),
]
for ax, (title, light, mid, dark) in zip(axes, keys):
    ax.barh([0], [light], color="#f5edd6", edgecolor="black")
    ax.barh([0], [mid], left=[light], color="#9a8f7a", edgecolor="black")
    ax.barh([0], [dark], left=[light + mid], color="#2e2a26", edgecolor="black")
    ax.set_xlim(0, 1)
    ax.set_title(title, fontsize=11)
    ax.set_yticks([])
    ax.set_xticks([0, 0.5, 1.0])
    ax.text(light / 2, 0, f"light\n{light:.0%}", ha="center", va="center", fontsize=9)
    ax.text(light + mid / 2, 0, f"middle\n{mid:.0%}", ha="center", va="center",
            fontsize=9, color="white")
    ax.text(light + mid + dark / 2, 0, f"dark\n{dark:.0%}", ha="center",
            va="center", fontsize=9, color="white")
fig.suptitle("Phillips: the key of a picture is its light / middle / dark proportion",
             fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(os.path.join(OUT, "phillips-fig1-tonal-keys.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------- fig 2: colour wheel
fig, ax = plt.subplots(figsize=(6.5, 6.5))
ax.set_xlim(-1.25, 1.25)
ax.set_ylim(-1.25, 1.25)
ax.set_aspect("equal")
ax.axis("off")
# primaries at 90, 210, 330 deg; secondaries opposite them
prim = [("RED", "#c1272d", 90), ("YELLOW", "#e8b400", 210),
        ("BLUE", "#2456a8", 330)]
sec = [("GREEN", "#3d8b40", 270), ("PURPLE", "#7b4a9e", 30),
       ("ORANGE", "#e67e22", 150)]
for name, col, ang in prim + sec:
    a = np.deg2rad(ang)
    w = Wedge((0, 0), 1.0, ang - 28, ang + 28, width=0.42,
              facecolor=col, edgecolor="white", linewidth=2)
    ax.add_patch(w)
    ax.text(0.79 * np.cos(a), 0.79 * np.sin(a), name, ha="center",
            va="center", fontsize=8, color="white", weight="bold")
# tertiaries as inner ring segments between secondaries
tert = [("OLIVE", "#6b7c2e"), ("RUSSET", "#8a4b2d"), ("Citrine", "#9a8f3a")]
for i, (name, col) in enumerate(tert):
    a0 = 30 + i * 120
    w = Wedge((0, 0), 0.52, a0 - 55, a0 + 55, width=0.30,
              facecolor=col, edgecolor="white", linewidth=1.5)
    ax.add_patch(w)
    a = np.deg2rad(a0)
    ax.text(0.37 * np.cos(a), 0.37 * np.sin(a), name, ha="center",
            va="center", fontsize=7, color="white")
ax.add_patch(plt.Circle((0, 0), 0.20, facecolor="#8a7f70",
                        edgecolor="white", linewidth=1.5))
ax.text(0, 0, "neutral\ncentre", ha="center", va="center", fontsize=7,
        color="white")
for (n1, _, a1), (n2, _, a2) in zip(prim, sec):
    x1, y1 = 1.12 * np.cos(np.deg2rad(a1)), 1.12 * np.sin(np.deg2rad(a1))
    x2, y2 = 1.12 * np.cos(np.deg2rad(a2)), 1.12 * np.sin(np.deg2rad(a2))
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=1))
ax.set_title("Phillips Fig. 1, redrawn: primaries vs. their harmonious opposites\n"
             "red-green, yellow-purple, blue-orange; tertiaries olive, russet, citrine",
             fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "phillips-fig2-colour-harmony.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------- fig 3: massing
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.5)
ax.axis("off")
# sky: one broad light mass, almost undisturbed
ax.add_patch(mpatches.Rectangle((0, 3.2), 10, 2.3, facecolor="#f2ead2",
                                edgecolor="none"))
ax.add_patch(mpatches.Rectangle((0, 3.2), 10, 2.3, facecolor="none",
                                edgecolor="#333333"))
# a few thin clouds (light mass kept broad)
for x, w in [(1.0, 2.2), (5.5, 2.6)]:
    ax.add_patch(mpatches.Ellipse((x + w / 2, 4.6), w, 0.45,
                                  facecolor="#ffffff", edgecolor="#b9ac8f"))
# dark foliage mass (one broad dark mass, right)
ax.add_patch(mpatches.Ellipse((7.8, 3.3), 3.6, 1.9, facecolor="#2f4a2a",
                              edgecolor="none"))
ax.add_patch(mpatches.Ellipse((8.6, 2.9), 2.2, 1.2, facecolor="#243d20",
                              edgecolor="none"))
# dark mill / building mass against the light sky (opposition)
ax.add_patch(mpatches.Rectangle((1.2, 1.6), 1.5, 1.8, facecolor="#4a3a28",
                                edgecolor="black"))
ax.add_patch(mpatches.Polygon([[1.2, 3.4], [2.7, 3.4], [1.95, 4.1]],
                              closed=True, facecolor="#3a2d1e", edgecolor="black"))
# middle ground: middle tint band (harmony bridge)
ax.add_patch(mpatches.Rectangle((0, 1.1), 10, 0.9, facecolor="#8f8672",
                                edgecolor="none"))
# foreground: dark mass, with SMALL light accents only
ax.add_patch(mpatches.Rectangle((0, 0), 10, 1.1, facecolor="#3d332a",
                                edgecolor="none"))
for x in (3.6, 4.3, 6.9):  # small light sheep / figures: opposition, kept small
    ax.add_patch(mpatches.Ellipse((x, 0.55), 0.5, 0.3, facecolor="#f5f0dc",
                                  edgecolor="#333333"))
ax.add_patch(mpatches.Ellipse((5.6, 1.55), 0.9, 0.35, facecolor="#e8dfc0",
                              edgecolor="#333333"))  # light boat / sand
ax.text(5, 5.25, "SKY — one broad light mass (kept almost undisturbed)",
        ha="center", fontsize=10)
ax.text(8.0, 4.05, "dark foliage\nmass", ha="center", fontsize=8, color="white")
ax.text(1.95, 1.35, "dark mill\nagainst light", ha="center", fontsize=8,
        color="white")
ax.text(5, 0.18, "foreground dark mass — small light accents only (breadth preserved)",
        ha="center", fontsize=9, color="white")
ax.set_title("Breadth + Opposition + Harmony: masses first, details second",
             fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "phillips-fig3-massing.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------- fig 4: aerial perspective
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6),
                               gridspec_kw={"width_ratios": [3, 2]})
# left: three bands, foreground -> distance
bands = [
    ("FOREGROUND\nwarm, saturated, dark + sharp", "#7a4a22", "#a8642e"),
    ("MIDDLE GROUND\ncooler, greyer, softer", "#7d7a5e", "#9a9378"),
    ("DISTANCE\npale, cool blue-grey, lost detail", "#a8b4c0", "#c3ccd4"),
]
y = 3
for label, c1, c2 in bands:
    grad = np.linspace(0, 1, 100).reshape(1, -1)
    ax1.imshow(grad, extent=(0, 10, y - 1, y), aspect="auto",
               cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
                   "g", [c1, c2]))
    ax1.text(5, y - 0.5, label, ha="center", va="center", fontsize=9,
             color="white" if y == 3 else "#222222")
    y -= 1
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 3)
ax1.set_xticks([])
ax1.set_yticks([])
ax1.set_title("Aerial perspective: colour fades with distance", fontsize=11)
# right: value + saturation fall with distance
d = np.array([0, 1, 2])
ax2.plot(d, [0.85, 0.55, 0.25], "o-", color="#c1272d", label="saturation")
ax2.plot(d, [0.35, 0.60, 0.85], "s-", color="#2456a8", label="lightness / paleness")
ax2.plot(d, [0.9, 0.6, 0.3], "^-", color="#3d3d3d", label="detail / sharpness")
ax2.set_xticks(d)
ax2.set_xticklabels(["foreground", "middle", "distance"])
ax2.set_ylim(0, 1)
ax2.set_ylabel("relative strength")
ax2.legend(fontsize=9)
ax2.set_title("As distance grows: saturation and detail fall,\nlightness rises",
             fontsize=11)
ax2.grid(alpha=0.3)
fig.suptitle("Phillips: positive warm colour belongs in the foreground — "
             "it is never found in the distance", fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig(os.path.join(OUT, "phillips-fig4-distance-fading.png"), dpi=150)
plt.close(fig)

print("figures written:")
for f in sorted(os.listdir(OUT)):
    if f.startswith("phillips-fig") and f.endswith(".png"):
        print(" ", f, os.path.getsize(os.path.join(OUT, f)), "bytes")
