#!/usr/bin/env python3
"""Bargue Drawing Course — demo figures for the Living Pen lesson.

Generates 5 original schematic figures (code-drawn, no copied images):
1. Schema + plumb line + extreme-points rectangle (foot in a triangle).
2. Curves broken into straight-line segments.
3. Value scale and the three modeling techniques (stumping / veiling / hatching).
4. Sight-size setup (model, easel, fixed viewpoint).
5. Three-stage progression: schema -> outline -> shadow line (head profile).

Run: python3 bargue_drawing_course.py  (exit 0, prints checks)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", path, os.path.getsize(path), "bytes")
    return path


# --- Figure 1: schema, plumb line, extreme points -------------------------
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Fig 1 — Schema: extreme points, plumb line, triangle (foot)",
             fontsize=11)
# extreme-points rectangle (dashed)
ax.add_patch(Rectangle((1.5, 1.0), 7.0, 8.0, fill=False, ls="--",
                       ec="gray", lw=1.2))
for x, y, lab in [(1.5, 9.0, "top"), (8.5, 9.0, ""), (1.5, 1.0, "bottom"),
                  (8.5, 1.0, ""), (1.5, 5.0, "left"), (8.5, 5.0, "right")]:
    ax.plot(x, y, "ko", ms=5)
ax.text(1.5, 9.3, "highest", fontsize=8, ha="center")
ax.text(1.5, 0.6, "lowest", fontsize=8, ha="center")
ax.text(0.9, 5.0, "left", fontsize=8, ha="right")
ax.text(9.1, 5.0, "right", fontsize=8, ha="left")
# plumb line
ax.plot([5.0, 5.0], [0.5, 9.5], color="red", lw=1.5)
ax.text(5.15, 9.4, "plumb line", color="red", fontsize=9)
# triangle around a foot-like shape
tri = Polygon([(2.5, 2.0), (7.5, 2.0), (6.2, 4.2)], closed=True,
              fill=False, ec="blue", lw=1.5)
ax.add_patch(tri)
ax.text(5.0, 1.5, "triangle around the foot (plate I, 5)",
        fontsize=8, ha="center", color="blue")
# foot outline approximated by straight segments
foot_x = [3.0, 4.2, 5.6, 6.8, 7.2, 6.6, 5.2, 3.6, 3.0]
foot_y = [2.6, 3.4, 3.9, 3.6, 2.9, 2.4, 2.2, 2.3, 2.6]
ax.plot(foot_x, foot_y, color="black", lw=2)
ax.text(5.0, 6.5, "schema = guide, not to be copied exactly",
        fontsize=9, ha="center")
ax.text(5.0, 6.0, "measure: higher/lower? longer/shorter?",
        fontsize=8, ha="center", style="italic")
save(fig, "bargue_fig1_schema_plumb.png")

# --- Figure 2: curves as straight segments --------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 4.5))
for ax in (a1, a2):
    ax.set_aspect("equal")
    ax.axis("off")
t = np.linspace(0, 1, 200)
# smooth curve (an arc-like contour, e.g. a brow / ear)
x = 1 + 6 * t
y = 2 + 3 * np.sin(np.pi * t) ** 1.5
a1.plot(x, y, color="black", lw=2)
a1.set_title("a curve drawn freehand\nbecomes an arc — where to stop?", fontsize=10)
a1.set_xlim(0, 8)
a1.set_ylim(0, 6)
# segmented version
seg_x = [1.0, 2.2, 3.6, 5.0, 6.4, 7.0]
seg_y = [2.0, 3.9, 4.8, 4.6, 3.5, 2.0]
a2.plot(seg_x, seg_y, color="black", lw=2, marker="o", ms=5)
a2.plot(x, y, color="gray", lw=1, ls=":")
for i, (sx, sy) in enumerate(zip(seg_x, seg_y)):
    a2.text(sx, sy + 0.35, f"P{i+1}", fontsize=8, ha="center")
a2.set_title("same curve as straight segments\ninflection points are exact", fontsize=10)
a2.set_xlim(0, 8)
a2.set_ylim(0, 6)
fig.suptitle("Fig 2 — Break every curve into straight lines", fontsize=11)
save(fig, "bargue_fig2_curves_to_lines.png")

# --- Figure 3: value scale + three modeling techniques --------------------
fig, axes = plt.subplots(2, 2, figsize=(9, 7))
fig.suptitle("Fig 3 — Values and modeling: stumping, veiling, hatching",
             fontsize=11)
# value scale
ax = axes[0, 0]
vals = np.linspace(0, 1, 9)
for i, v in enumerate(vals):
    ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(v), ec="black"))
ax.set_xlim(0, 9)
ax.set_ylim(0, 1)
ax.axis("off")
ax.set_title("value scale: white -> black\n(local value vs. light value)", fontsize=10)
# stumping: smooth gradient
ax = axes[0, 1]
grad = np.tile(np.linspace(1, 0, 200), (100, 1))
ax.imshow(grad, cmap="gray", extent=[0, 10, 0, 5], aspect="auto")
ax.axis("off")
ax.set_title("stumping (estomper)\nsoft, atmospheric, rubbed", fontsize=10)
# veiling: faint parallel lines over light ground
ax = axes[1, 0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.set_facecolor("#eeeeee")
for k in range(24):
    ax.plot([0.3, 9.7], [0.3 + k * 0.19, 0.3 + k * 0.19],
            color="black", lw=0.6, alpha=0.35)
ax.axis("off")
ax.set_title("veiling (voiler)\nfaint lines, translucent glaze", fontsize=10)
# hatching / cross-hatching
ax = axes[1, 1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.set_facecolor("white")
for k in range(14):
    ax.plot([0.5 + k * 0.65, 0.5 + k * 0.65], [0.4, 4.6],
            color="black", lw=1.0)
for k in range(10):
    ax.plot([0.4, 9.6], [0.5 + k * 0.45, 0.5 + k * 0.45],
            color="black", lw=0.7, alpha=0.6)
ax.axis("off")
ax.set_title("hatching / cross-hatching (hacher)\nengraver's line builds darks", fontsize=10)
save(fig, "bargue_fig3_values_modeling.png")

# --- Figure 4: sight-size setup -------------------------------------------
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title("Fig 4 — Sight-size: one fixed viewpoint, same-size image",
             fontsize=11)
# eye / viewpoint
ax.add_patch(Circle((1.0, 4.0), 0.35, fill=False, lw=2))
ax.plot(1.0, 4.0, "ko", ms=4)
ax.text(1.0, 3.2, "eye\n(fixed point)", fontsize=9, ha="center")
# sight lines to model and to paper
ax.plot([1.35, 5.0], [4.0, 6.2], color="gray", lw=1, ls="--")
ax.plot([1.35, 5.0], [4.0, 1.8], color="gray", lw=1, ls="--")
ax.plot([1.35, 9.5], [4.0, 6.2], color="gray", lw=1, ls="--")
ax.plot([1.35, 9.5], [4.0, 1.8], color="gray", lw=1, ls="--")
# model (cast bust on a stand)
ax.add_patch(Rectangle((4.7, 1.8), 0.6, 4.4, fill=False, lw=1.5))
ax.add_patch(Circle((5.0, 6.6), 0.55, fill=False, lw=1.5))
ax.plot([4.7, 5.3], [6.2, 6.2], color="black", lw=1.5)
ax.text(5.0, 1.3, "model (cast)", fontsize=9, ha="center")
# easel + paper
ax.add_patch(Rectangle((9.2, 1.8), 0.7, 4.4, fill=False, lw=1.5))
ax.plot([9.2, 9.9], [6.2, 6.2], color="black", lw=1.5)
ax.add_patch(Circle((9.55, 6.6), 0.45, fill=False, lw=1.2))
ax.text(9.55, 1.3, "drawing\n(same apparent size)", fontsize=9, ha="center")
# plumb line on paper
ax.plot([9.55, 9.55], [1.9, 6.1], color="red", lw=1.2)
ax.text(9.75, 5.5, "plumb", color="red", fontsize=8)
ax.annotate("compare side by side\nfrom the same spot", xy=(7.2, 4.0),
            xytext=(6.2, 7.3), fontsize=9, ha="center",
            arrowprops=dict(arrowstyle="->", color="black"))
save(fig, "bargue_fig4_sight_size.png")

# --- Figure 5: three stages schema -> outline -> shadow -------------------
fig, axes = plt.subplots(1, 3, figsize=(11, 5))
fig.suptitle("Fig 5 — The procedure: schema -> outline -> shadow line",
             fontsize=11)
# stage 1: schema (points, angles, plumb)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("1. Schema\n(points, lines, angles)", fontsize=10)
ax.plot([5, 5], [0.5, 9.5], color="red", lw=1.2)
pts = [(3.0, 8.5), (6.5, 8.8), (7.6, 6.5), (7.2, 4.0), (5.8, 2.0),
       (3.6, 2.2), (2.8, 5.0)]
for x, y in pts:
    ax.plot(x, y, "ko", ms=5)
ax.plot([p[0] for p in pts] + [pts[0][0]],
        [p[1] for p in pts] + [pts[0][1]], color="blue", lw=1.2)
ax.text(5, 0.0, "extreme points + plumb", fontsize=8, ha="center")
# stage 2: outline (head profile from straight segments)
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("2. Outline (mise en trait)\ncontour from segments", fontsize=10)
prof = [(3.2, 8.6), (5.6, 9.0), (7.4, 8.2), (7.9, 6.6), (7.3, 5.9),
        (7.7, 5.0), (7.0, 4.3), (7.4, 3.4), (6.2, 2.4), (4.4, 1.9),
        (3.2, 2.8), (2.9, 5.2), (3.2, 8.6)]
ax.plot([p[0] for p in prof], [p[1] for p in prof], color="black", lw=2)
# interior landmarks: eye, nostril, mouth, ear
ax.plot(5.6, 6.4, "ko", ms=4)
ax.text(5.6, 6.8, "eye", fontsize=8, ha="center")
ax.plot(7.0, 5.0, "ko", ms=4)
ax.text(7.3, 5.0, "nostril", fontsize=8, ha="left")
ax.plot(6.6, 3.9, "ko", ms=4)
ax.text(6.6, 3.5, "mouth", fontsize=8, ha="center")
ax.plot(4.2, 6.0, "ko", ms=4)
ax.text(4.2, 5.6, "ear", fontsize=8, ha="center")
# stage 3: shadow line + values
ax = axes[2]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("3. Shadow line + values\n(no halftone outlines)", fontsize=10)
ax.plot([p[0] for p in prof], [p[1] for p in prof], color="black", lw=2)
shadow = Polygon([(5.6, 9.0), (7.4, 8.2), (7.9, 6.6), (7.3, 5.9),
                  (7.0, 5.2), (6.4, 6.2), (5.4, 7.4), (4.6, 8.6)],
                 closed=True, facecolor="0.35", edgecolor="none", alpha=0.85)
ax.add_patch(shadow)
ax.plot([5.6, 4.6], [9.0, 8.6], color="black", lw=1.2)
ax.text(5, 0.6, "shadow boundary: squint to find it",
        fontsize=8, ha="center")
save(fig, "bargue_fig5_three_stages.png")

# --- checks ----------------------------------------------------------------
files = sorted(os.listdir(OUT))
bargue = [f for f in files if f.startswith("bargue_fig")]
print("figures:", len(bargue))
for f in bargue:
    p = os.path.join(OUT, f)
    size = os.path.getsize(p)
    assert size > 5000, f"{f} suspiciously small ({size} bytes)"
    print("check OK:", f, size, "bytes")
print("ALL CHECKS PASSED")
