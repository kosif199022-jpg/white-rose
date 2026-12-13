"""Demo figures for the Living Pen lesson on Rex Vicat Cole,
"Perspective for Artists" (1921).

Original code: draws six perspective constructions from the book's
rules, using only matplotlib + PIL. No image from the book is copied.
Run:  python3 perspective_for_artists_cole.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    FIGS.append(path)
    return path


def horizon(ax, y=0.55, label="HORIZON"):
    ax.axhline(y, color="#7a4a2b", lw=1.2, ls="--")
    ax.text(0.98, y + 0.02, label, transform=ax.transAxes, ha="right",
            va="bottom", fontsize=8, color="#7a4a2b")


# ---------------------------------------------------------------- fig 1
# Visual rays / tracing on glass + one-point room (Ch. I-II, Rules I-II)
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 1 — Tracing on glass: rays to the eye, horizon and P.V.P.",
             fontsize=11)
# glass pane (canvas) as vertical line, eye, two posts
ax.plot([4, 4], [0.4, 5.6], color="#2b5d8a", lw=2)
ax.text(4, 5.75, "glass / canvas", ha="center", fontsize=8, color="#2b5d8a")
ax.plot([8.2, 8.2], [0.6, 4.2], color="#333", lw=3)
ax.plot([6.6, 6.6], [0.6, 3.2], color="#333", lw=3)
ax.text(8.2, 4.4, "far post", ha="center", fontsize=8)
ax.text(6.6, 3.4, "near post", ha="center", fontsize=8)
ax.plot(1.2, 3.0, "o", ms=9, color="#b03a2e")
ax.text(1.2, 2.6, "eye", ha="center", fontsize=9, color="#b03a2e")
for (x0, y0) in [(8.2, 4.2), (8.2, 0.6), (6.6, 3.2), (6.6, 0.6)]:
    ax.plot([1.2, x0], [3.0, y0], color="#b03a2e", lw=0.8, alpha=0.65)
ax.text(5.0, 0.15, "Equal posts: the farther one traces shorter on the glass —\n"
        "rays converge, so equal things look smaller farther away.",
        ha="center", fontsize=8, style="italic")
save(fig, "perspective_for_artists_cole_fig1_glass.png")

# ---------------------------------------------------------------- fig 2
# Depths by diagonals + D.V.P. (Ch. III): receding posts, checkerboard
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax.set_title("Fig 2 — Depths by diagonals: a row of posts and a pavement",
             fontsize=11)
pvp = (5.0, 4.6)
ax.plot([0, 10], [4.6, 4.6], color="#7a4a2b", lw=1.2, ls="--")
ax.text(9.9, 4.75, "horizon", ha="right", fontsize=8, color="#7a4a2b")
ax.plot(*pvp, "o", ms=6, color="#b03a2e")
ax.text(pvp[0] + 0.15, pvp[1] + 0.1, "P.V.P.", fontsize=9, color="#b03a2e")
dvp = (8.6, 4.6)
ax.plot(*dvp, "s", ms=6, color="#2b5d8a")
ax.text(dvp[0] - 0.1, dvp[1] + 0.15, "D.V.P.", ha="right", fontsize=9,
        color="#2b5d8a")
# receding scale: three lines to PVP from post 1
for y in (0.8, 2.0, 3.2):
    ax.plot([1.0, 5.0], [y, 4.6], color="#555", lw=0.8)
# posts placed by diagonal through centre of post 2
posts_x = [1.0, 2.05, 2.85, 3.5, 4.0, 4.35]
posts_h = [2.4, 1.85, 1.45, 1.15, 0.92, 0.76]
for x, h in zip(posts_x, posts_h):
    ax.plot([x, x], [0.8, 0.8 + h], color="#222", lw=2.2)
ax.plot([1.0, 4.35], [3.2, 1.56], color="#2b5d8a", lw=1.0, ls=":")
ax.text(2.6, 2.55, "diagonal fixes each next post", fontsize=8,
        color="#2b5d8a", rotation=-14)
# pavement: receding lines + diagonal to DVP fixing row depths
for i, x in enumerate(np.linspace(0.4, 9.6, 9)):
    ax.plot([x, 5.0], [0.8, 4.6], color="#999", lw=0.6, alpha=0.7)
ax.plot([0.4, 8.6], [0.8, 4.6], color="#2b5d8a", lw=1.0, ls="--")
ax.text(5.0, 0.15, "One diagonal to the D.V.P. fixes the depth of every "
        "equal square of the pavement.", ha="center", fontsize=8,
        style="italic")
save(fig, "perspective_for_artists_cole_fig2_diagonals.png")

# ---------------------------------------------------------------- fig 3
# Circle in a foreshortened square (Ch. VII): 8 guiding points
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 3 — A circle inside its foreshortened square (8 points)",
             fontsize=11)
pvp = (5.0, 5.2)
ax.plot([0, 10], [5.2, 5.2], color="#7a4a2b", lw=1.0, ls="--")
ax.plot(*pvp, "o", ms=5, color="#b03a2e")
ax.text(5.2, 5.35, "P.V.P.", fontsize=8, color="#b03a2e")
# foreshortened square: near edge wide, far edge narrow
sq = Polygon([(1.5, 1.0), (8.5, 1.0), (6.8, 4.2), (3.2, 4.2)],
             closed=True, fill=False, ec="#222", lw=1.6)
ax.add_patch(sq)
# diagonals
ax.plot([1.5, 6.8], [1.0, 4.2], color="#999", lw=0.8, ls=":")
ax.plot([8.5, 3.2], [1.0, 4.2], color="#999", lw=0.8, ls=":")
# ellipse: the true perspective image of the circle inscribed in the
# square. The homography square -> trapezoid sends the circle to an
# axis-aligned ellipse, centre (5.0, 2.6), semi-axes 2.51 x 1.6:
# tangent to the near/far edges at A/B and to the sloping sides at
# C'/D' (2.62, 3.11) / (7.38, 3.11) -- the images of the square's
# side-midpoints, on the horizontal through the diagonal crossing.
# (The old 6.4-wide ellipse crossed the sloping sides; this one only
# touches them.) It stays inside the trapezoid by construction.
ell = Ellipse((5.0, 2.6), 5.02, 3.2, angle=0, fill=False, ec="#2b5d8a",
              lw=2.0)
ax.add_patch(ell)
for (x, y, lab) in [(5.0, 1.0, "A"), (5.0, 4.2, "B"), (2.62, 3.11, "C"),
                    (7.38, 3.11, "D")]:
    ax.plot(x, y, "o", ms=5, color="#b03a2e")
    ax.text(x, y - 0.35, lab, ha="center", fontsize=8, color="#b03a2e")
ax.text(5.0, 0.25, "The circle touches the square at the middle of each "
        "side; four more points come from the diagonals.\n"
        "Seen from above it is an ellipse whose longest diameter lies "
        "slightly below the centre line.", ha="center", fontsize=8,
        style="italic")
save(fig, "perspective_for_artists_cole_fig3_circle.png")

# ---------------------------------------------------------------- fig 4
# Inclined planes: steps + uphill road (Ch. V-VI, Rule III)
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax.set_title("Fig 4 — Inclined planes: steps and a road running uphill",
             fontsize=11)
ax.plot([0, 10], [3.0, 3.0], color="#7a4a2b", lw=1.2, ls="--")
ax.text(9.9, 3.15, "horizon", ha="right", fontsize=8, color="#7a4a2b")
lvp = (5.0, 3.0)
uvp = (5.0, 5.3)
ax.plot(*lvp, "o", ms=6, color="#b03a2e")
ax.text(5.15, 2.75, '"level" V.P.', fontsize=8, color="#b03a2e")
ax.plot(*uvp, "^", ms=8, color="#2b5d8a")
ax.text(5.15, 5.35, '"uphill" V.P. (directly above the level V.P.)',
        fontsize=8, color="#2b5d8a")
# steps: sloping scale lines to uphill VP
for y0 in (0.7, 1.5):
    ax.plot([0.8, 5.0], [y0, 5.3], color="#2b5d8a", lw=1.0)
# step blocks
steps = [(0.8, 0.7, 1.3), (1.9, 1.35, 1.15), (2.9, 1.95, 1.0),
         (3.8, 2.5, 0.85)]
for x, y, w in steps:
    ax.add_patch(Rectangle((x, y), w, 0.55, fill=False, ec="#222", lw=1.4))
ax.plot([0.8, 5.0], [1.25, 5.3], color="#2b5d8a", lw=0.8, ls=":")
# road uphill on the right
ax.plot([6.2, 5.0], [0.7, 5.3], color="#333", lw=1.6)
ax.plot([9.4, 5.0], [0.7, 5.3], color="#333", lw=1.6)
ax.plot([7.8, 5.0], [0.7, 5.3], color="#999", lw=0.8, ls=":")
ax.text(7.8, 1.6, "road", ha="center", fontsize=8)
ax.text(5.0, 0.15, "A plane tipped up tends to a point straight above the "
        "one it would use if level (Rule III);\ntipped down, straight "
        "below it (Rule IV).", ha="center", fontsize=8, style="italic")
save(fig, "perspective_for_artists_cole_fig4_steps.png")

# ---------------------------------------------------------------- fig 5
# Reflections in still water (Ch. XIV, Rules A-E)
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 5 — Reflection in still water: as far below as above",
             fontsize=11)
ax.axhline(3.0, color="#2b5d8a", lw=2)
ax.text(0.15, 3.15, "water surface", fontsize=8, color="#2b5d8a")
ax.add_patch(Rectangle((0, 0), 10, 3.0, facecolor="#dcebf5",
                       edgecolor="none", alpha=0.7))
# post above water
ax.plot([3.0, 3.0], [3.0, 5.2], color="#222", lw=3)
ax.plot([3.0, 3.0], [3.0, 0.8], color="#2b5d8a", lw=3, alpha=0.75)
ax.plot(3.0, 5.2, "o", ms=5, color="#b03a2e")
ax.plot(3.0, 0.8, "o", ms=5, color="#b03a2e")
ax.annotate("", xy=(3.45, 0.8), xytext=(3.45, 3.0),
            arrowprops=dict(arrowstyle="<->", color="#555", lw=0.8))
ax.annotate("", xy=(3.45, 3.0), xytext=(3.45, 5.2),
            arrowprops=dict(arrowstyle="<->", color="#555", lw=0.8))
ax.text(3.6, 4.1, "height above", fontsize=8)
ax.text(3.6, 1.9, "same depth below", fontsize=8)
# leaning post + arch reflection
ax.plot([6.5, 7.3], [3.0, 5.0], color="#222", lw=2.5)
ax.plot([6.5, 5.7], [3.0, 1.0], color="#2b5d8a", lw=2.5, alpha=0.75)
th = np.linspace(0, np.pi, 60)
ax.plot(8.6 + 1.1 * np.cos(th), 3.0 + 1.1 * np.sin(th), color="#222", lw=2)
ax.plot(8.6 + 1.1 * np.cos(th), 3.0 - 1.1 * np.sin(th), color="#2b5d8a",
        lw=2, alpha=0.75)
ax.text(8.6, 4.5, "arch", ha="center", fontsize=8)
ax.text(5.0, 0.15, "Rule C: each reflected point lies on a vertical under "
        "itself, as far below the surface as the point is above it.\n"
        "Rule E: a level line and its reflection tend to the same "
        "vanishing point.", ha="center", fontsize=8, style="italic")
save(fig, "perspective_for_artists_cole_fig5_reflection.png")

# ---------------------------------------------------------------- fig 6
# Shadows: sun in front (rays radiate from sun) + artificial light
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.6))
for ax in (ax1, ax2):
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax1.set_title("Sun in front: rays radiate from the sun", fontsize=10)
sun = (5.0, 5.4)
ax1.plot(*sun, "o", ms=14, color="#e0a030")
ax1.text(5.0, 5.75, "SUN", ha="center", fontsize=9, color="#a06a00")
ax1.axhline(1.6, color="#7a4a2b", lw=1.2, ls="--")
ax1.text(9.9, 1.75, "horizon", ha="right", fontsize=8, color="#7a4a2b")
ax1.plot(5.0, 1.6, "x", ms=8, color="#b03a2e")
ax1.text(5.0, 1.25, '"shadow" V.P.\n(directly under the sun)',
         ha="center", fontsize=7, color="#b03a2e")
# wall + shadow
ax1.add_patch(Rectangle((3.6, 1.6), 2.2, 2.2, facecolor="#ccc",
                        edgecolor="#222", lw=1.4))
for x in (3.6, 5.8):
    ax1.plot([5.0, x], [5.4, 3.8], color="#e0a030", lw=0.9, ls=":")
ax1.plot([5.0, 2.2], [1.6, 1.6], color="#555", lw=0.8)
ax1.add_patch(Polygon([(3.6, 1.6), (5.8, 1.6), (7.6, 0.7), (5.2, 0.7)],
                      closed=True, facecolor="#888", alpha=0.45))
ax1.plot([3.6, 5.2], [1.6, 0.7], color="#555", lw=0.8)
ax1.plot([5.8, 7.6], [1.6, 0.7], color="#555", lw=0.8)
ax1.text(5.0, 0.35, "Shadow edges run to the V.P.\nunder the sun; rays cut them off.",
         ha="center", fontsize=8, style="italic")
ax2.set_title("Artificial light: shadow V.P. under the lamp", fontsize=10)
ax2.plot(5.0, 5.0, "o", ms=12, color="#e0a030")
ax2.text(5.0, 5.4, "lamp", ha="center", fontsize=9, color="#a06a00")
ax2.axhline(1.2, color="#555", lw=1.5)
ax2.text(0.2, 1.35, "table", fontsize=8)
ax2.plot(5.0, 1.2, "x", ms=8, color="#b03a2e")
ax2.text(5.0, 0.75, '"shadow" V.P. on the table,\nexactly under the flame',
         ha="center", fontsize=7, color="#b03a2e")
ax2.add_patch(Rectangle((3.4, 1.2), 1.6, 1.8, facecolor="#ccc",
                        edgecolor="#222", lw=1.4))
for x in (3.4, 5.0):
    ax2.plot([5.0, x], [5.0, 3.0], color="#e0a030", lw=0.9, ls=":")
ax2.add_patch(Polygon([(3.4, 1.2), (5.0, 1.2), (8.4, 0.45), (6.6, 0.45)],
                      closed=True, facecolor="#888", alpha=0.45))
ax2.plot([3.4, 6.6], [1.2, 0.45], color="#555", lw=0.8)
ax2.plot([5.0, 8.4], [1.2, 0.45], color="#555", lw=0.8)
ax2.text(5.0, 0.15, "", ha="center", fontsize=8)
fig.suptitle("Fig 6 — Shadows: the sun's shadow-V.P. and the lamp's",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "perspective_for_artists_cole_fig6_shadows.png")

# ---------------------------------------------------------------- checks
print("figures:", len(FIGS))
for p in FIGS:
    from PIL import Image
    im = Image.open(p).convert("L")
    arr = np.asarray(im)
    dark = int((arr < 128).sum())
    print(os.path.basename(p), os.path.getsize(p), "bytes, dark px:",
          dark)
    assert os.path.getsize(p) > 5000, p
    assert dark > 1000, p
print("checks passed")
