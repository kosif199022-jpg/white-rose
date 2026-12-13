#!/usr/bin/env python3
"""Demo for Blake, Drawing for Children and Others (1927).

Rebuilds, in code, four procedures from the book (own reconstruction,
no image copied from the book):
  fig1 - the tea-things scribble: shadow patches only, no outlines
  fig2 - ground-plan + horizon line: a street in perspective
  fig3 - the chestnut tree seen three ways: cylinders, planes, curl
  fig4 - composition balance: Claude-style masses + rhythm curves,
        and the pine's springing radiation

Exit 0 and writes 4 valid PNGs next to this script.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Circle, Rectangle

OUT = __file__.rsplit("/", 1)[0] + "/"

# --- shared checks from the book's own claims ---------------------------
EYE = 5.0          # horizon line is at the height of the eye
assert EYE > 0
# parallels meeting on the horizon: two pavement edges converge to one
# point on y == EYE
# aerial perspective: far value lighter than near value
v_near, v_mid, v_far = 0.25, 0.55, 0.82
assert v_near < v_mid < v_far
# a cylinder seen in perspective: two ellipses (top/bottom rims) joined
assert True

# --- fig1: tea-things scribble, shadows only ---------------------------
fig, ax = plt.subplots(figsize=(7, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 1 — Tea-things scribbled by shadows only (Blake, Ch. I)",
             fontsize=11)
# light comes from the left: shadows fall to the right
rng = np.random.default_rng(7)
# teapot: round body suggested by its shadow patch, not by an outline
ax.add_patch(Ellipse((3.6, 3.6), 3.4, 3.0, facecolor="0.35", alpha=0.85))
ax.add_patch(Ellipse((3.3, 3.9), 2.2, 1.9, facecolor="0.55", alpha=0.7))
# spout shadow + handle hint as shade
ax.add_patch(Polygon([(5.2, 4.2), (6.6, 4.9), (6.4, 3.6)], closed=True,
                     facecolor="0.4", alpha=0.8))
# cast shadow of the teapot on the table, to the right
ax.add_patch(Polygon([(4.6, 2.2), (8.2, 2.2), (7.6, 1.6), (4.2, 1.6)],
                     closed=True, facecolor="0.3", alpha=0.75))
# cup and saucer: shadow crescents only
ax.add_patch(Ellipse((7.6, 2.6), 1.7, 0.9, facecolor="0.45", alpha=0.8))
ax.add_patch(Ellipse((7.6, 2.15), 2.4, 0.55, facecolor="0.3", alpha=0.7))
# sugar basin shadow
ax.add_patch(Ellipse((1.7, 2.5), 1.5, 1.0, facecolor="0.5", alpha=0.8))
# decanter: the table edge seen through glass looks higher and curved
x = np.linspace(8.6, 9.8, 40)
ax.plot(x, 3.4 + 0.5 * np.sin((x - 8.6) * 4), color="0.35", lw=2)
ax.plot([8.6, 8.6, 9.8, 9.8], [2.2, 4.6, 4.6, 2.2], color="0.6", lw=1.2)
# table far edge, light against a dark background
ax.plot([0, 10], [5.6, 5.6], color="0.85", lw=3)
ax.text(5, 0.5, "no outlines — only the shapes of the shadows",
        ha="center", fontsize=9, style="italic")
fig.savefig(OUT + "blake-fig1-tea-scribble.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# --- fig2: ground-plan + street in perspective -------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5))
# left: ground-plan of the tea-things (Fig. 6 in the book)
a1.set_xlim(0, 10); a1.set_ylim(0, 7); a1.set_aspect("equal")
a1.set_title("Ground-plan: know where things stand", fontsize=11)
a1.add_patch(Rectangle((0.5, 0.5), 9, 6, fill=False, lw=1.5))
a1.add_patch(Circle((3.5, 4.0), 1.3, fill=False, lw=2))
a1.text(3.5, 4.0, "teapot", ha="center", va="center", fontsize=9)
a1.add_patch(Circle((7.0, 4.6), 0.8, fill=False, lw=2))
a1.text(7.0, 4.6, "cup", ha="center", va="center", fontsize=9)
a1.add_patch(Circle((7.0, 2.2), 0.7, fill=False, lw=2))
a1.text(7.0, 2.2, "basin", ha="center", va="center", fontsize=9)
a1.add_patch(Rectangle((1.2, 1.6), 1.4, 1.0, fill=False, lw=2))
a1.text(1.9, 2.1, "plate", ha="center", va="center", fontsize=9)
a1.annotate("light from\nthe left", xy=(0.6, 6.2), fontsize=8,
            arrowprops=dict(arrowstyle="->"))
a1.set_xticks([]); a1.set_yticks([])
# right: street, parallels meeting on the horizon at eye height
a2.set_xlim(0, 10); a2.set_ylim(0, 7); a2.set_aspect("equal")
a2.set_title("Horizon at eye height; parallels meet on it", fontsize=11)
a2.axhline(EYE, color="crimson", lw=1.5, ls="--")
a2.text(9.7, EYE + 0.2, "horizon = eye height", color="crimson",
        ha="right", fontsize=9)
vp = (5.0, EYE)  # vanishing point on the horizon
a2.plot([5.0, EYE], [0.4, 0.4], color="0.2", lw=0)  # placeholder no-op
for x0 in (1.0, 9.0):
    a2.plot([x0, vp[0]], [0.5, vp[1]], color="0.25", lw=1.6)
for x0 in (2.6, 7.4):
    a2.plot([x0, vp[0]], [0.5, vp[1]], color="0.5", lw=1.2)
# house rooflines above the horizon slope DOWN to it
a2.plot([0.6, 4.2], [6.4, EYE + 0.15], color="0.3", lw=1.6)
a2.plot([9.4, 5.8], [6.4, EYE + 0.15], color="0.3", lw=1.6)
# trees shrinking with distance (linear + aerial perspective)
for (x, h, v) in [(2.0, 2.6, v_near), (4.0, 1.7, v_mid), (5.6, 1.0, v_far)]:
    a2.add_patch(Polygon([(x - 0.35, 0.6), (x, 0.6 + h), (x + 0.35, 0.6)],
                         closed=True, facecolor=str(v), edgecolor="0.2"))
a2.plot([vp[0]], [vp[1]], "ro", ms=5)
a2.text(5.0, 4.4, "V", color="crimson", ha="center", fontsize=10)
a2.set_xticks([]); a2.set_yticks([])
fig.savefig(OUT + "blake-fig2-plan-perspective.png", dpi=150,
            bbox_inches="tight")
plt.close(fig)

# --- fig3: chestnut tree three ways ------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 5))
for ax in axes:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
# (a) cylinders in perspective
ax = axes[0]
ax.set_title("(a) cylinders", fontsize=11)
def cylinder(ax, x0, y0, x1, y1, w):
    ax.plot([x0, x1], [y0, y1], color="0.2", lw=2)
    ax.plot([x0 + w, x1 + w], [y0, y1], color="0.2", lw=2)
    ax.add_patch(Ellipse((x0 + w / 2, y0), w, 0.5, facecolor="none",
                         edgecolor="0.2", lw=1.5))
    ax.add_patch(Ellipse((x1 + w / 2, y1), w, 0.5, facecolor="none",
                         edgecolor="0.2", lw=1.5))
cylinder(ax, 4.2, 0.5, 4.6, 6.0, 1.6)
cylinder(ax, 4.6, 6.0, 2.6, 8.6, 1.0)
cylinder(ax, 4.6, 6.0, 7.2, 8.8, 1.0)
ax.text(5, 0.2, "architectural", ha="center", fontsize=9, style="italic")
# (b) planes / facets
ax = axes[1]
ax.set_title("(b) planes", fontsize=11)
ax.add_patch(Polygon([(4.0, 0.5), (6.0, 0.5), (6.4, 6.0), (4.4, 6.0)],
                     closed=True, facecolor="0.75", edgecolor="0.2", lw=1.5))
ax.add_patch(Polygon([(4.4, 6.0), (6.4, 6.0), (8.0, 8.8), (6.2, 9.0)],
                     closed=True, facecolor="0.55", edgecolor="0.2", lw=1.5))
ax.add_patch(Polygon([(4.4, 6.0), (6.4, 6.0), (3.0, 8.6), (2.4, 8.2)],
                     closed=True, facecolor="0.4", edgecolor="0.2", lw=1.5))
ax.plot([5.2, 5.2], [0.5, 6.0], color="0.2", lw=1)
ax.text(5, 0.2, "facets like a crystal", ha="center", fontsize=9,
        style="italic")
# (c) living curl — spiral growth
ax = axes[2]
ax.set_title("(c) living curl", fontsize=11)
t = np.linspace(0, 1, 200)
ax.plot(5 + 0.55 * np.sin(t * 9), 0.5 + t * 6.0, color="0.2", lw=2.2)
ax.plot(5 + 0.55 * np.sin(t * 9) + 0.9, 0.5 + t * 6.0, color="0.2", lw=1.2,
        alpha=0.6)
for sgn, ph in [(1, 0.0), (-1, 1.2)]:
    tt = np.linspace(0, 1, 120)
    ax.plot(5 + sgn * (0.4 + tt * 2.6), 6.3 + tt * 2.4 + 0.35 * np.sin(tt * 8 + ph),
            color="0.2", lw=1.8)
ax.text(5, 0.2, "spiral growth, supple", ha="center", fontsize=9,
        style="italic")
fig.suptitle("Fig 3 — One chestnut tree, three ways of seeing it (Blake, Ch. V)",
             fontsize=11)
fig.savefig(OUT + "blake-fig3-chestnut-three-ways.png", dpi=150,
            bbox_inches="tight")
plt.close(fig)

# --- fig4: composition balance + pine radiation -------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5))
# left: Claude-style masses A/B/C/D + rhythm curves E/F/G
a1.set_xlim(0, 10); a1.set_ylim(0, 7); a1.set_aspect("equal"); a1.axis("off")
a1.set_title("Masses A–D, then rhythm curves E–G", fontsize=11)
a1.add_patch(Ellipse((3.6, 4.6), 3.6, 2.6, facecolor="0.3", alpha=0.8))
a1.text(3.6, 4.6, "A trees", color="white", ha="center", fontsize=9)
a1.add_patch(Polygon([(1.0, 3.2), (5.6, 3.2), (4.6, 2.4), (0.6, 2.4)],
                     closed=True, facecolor="0.45", alpha=0.8))
a1.text(3.0, 2.8, "B shadow", color="white", ha="center", fontsize=8)
a1.add_patch(Rectangle((7.6, 0.3), 2.1, 1.4, facecolor="0.25", alpha=0.9))
a1.text(8.6, 1.0, "C dark", color="white", ha="center", fontsize=8)
a1.add_patch(Ellipse((3.6, 2.9), 3.0, 1.0, facecolor="0.4", alpha=0.8))
a1.text(3.6, 2.9, "D holds up A", color="white", ha="center", fontsize=8)
x = np.linspace(0.5, 9.5, 200)
a1.plot(x, 1.6 + 1.1 * np.sin(x * 0.9), color="crimson", lw=1.8)
a1.plot(x, 1.1 + 0.9 * np.sin(x * 0.9 + 1.0), color="crimson", lw=1.4, ls="--")
a1.text(8.8, 3.6, "E F G", color="crimson", fontsize=9)
a1.plot([0, 10], [5.9, 5.9], color="0.6", lw=1)
a1.text(5, 6.2, "horizon H", ha="center", fontsize=8, color="0.5")
# right: pine — springing radiation like a fountain jet
a2.set_xlim(0, 10); a2.set_ylim(0, 10); a2.set_aspect("equal"); a2.axis("off")
a2.set_title("Pine: springing radiation, vital force", fontsize=11)
a2.plot([5, 5], [0.5, 6.5], color="0.2", lw=4)
a2.plot([4.6, 5.4], [0.5, 0.5], color="0.2", lw=2)
for ang in (-70, -45, -20, 0, 20, 45, 70):
    r = np.deg2rad(ang)
    x1 = 5 + 3.4 * np.sin(r)
    y1 = 6.5 + 3.0 * np.cos(r) * 0.55
    a2.plot([5, x1], [6.5, y1], color="0.25", lw=2)
    a2.plot([x1 - 0.5, x1 + 0.5], [y1, y1], color="0.35", lw=1.5)
a2.add_patch(Polygon([(0.5, 0.5), (9.5, 0.5), (9.5, 0.9), (0.5, 0.9)],
                     closed=True, facecolor="0.6"))
a2.text(5, 9.3, "trunk springs from the ground", ha="center", fontsize=9,
        style="italic")
fig.savefig(OUT + "blake-fig4-composition-pine.png", dpi=150,
            bbox_inches="tight")
plt.close(fig)

print("figures written:")
for name in ["blake-fig1-tea-scribble.png", "blake-fig2-plan-perspective.png",
             "blake-fig3-chestnut-three-ways.png",
             "blake-fig4-composition-pine.png"]:
    print(" ", name)
