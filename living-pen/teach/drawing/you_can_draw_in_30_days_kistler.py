#!/usr/bin/env python3
"""Living Pen — demo for Mark Kistler, You Can Draw in 30 Days (W10-03).

Original code: draws the book's core constructions with matplotlib only.
Fig 1: sphere — light source, blended shading, hot spot, cast shadow, horizon.
Fig 2: cube — foreshortened square, guide dots, compass directions, cast shadow.
Fig 3: cylinders — size / placement / overlapping, nook-and-cranny shadow.
Fig 4: two-point-perspective tower — horizon, two vanishing points, capstone.
Fig 5: rose — spiralling foreshortened circles, peeking lines, S-curve stem.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    ok = size > 1000 and im.std() > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


# ---------------------------------------------------------------- fig 1: sphere
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 1 — The Sphere: light, blended shading, hot spot, cast shadow", fontsize=10)
# horizon line
ax.plot([0.5, 9.5], [2.2, 2.2], color="black", lw=1.2)
ax.text(9.4, 2.35, "horizon", ha="right", fontsize=8)
# light source (top right)
ax.plot([8.6], [8.6], marker=(8, 1, 0), markersize=26, color="#f2b705", markeredgecolor="black")
ax.text(8.6, 7.9, "light", ha="center", fontsize=8)
# blended shading: radial gradient dark (far from light) -> light (near light)
yy, xx = np.mgrid[0:400, 0:400]
cx, cy, r = 200, 200, 190
dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
# light direction: from top-right; brightness grows toward top-right
along = ((xx - cx) + (yy - cy)) / (2 * r)
shade = np.clip(0.15 + 0.75 * (0.5 + 0.5 * along), 0, 1)
shade = np.where(dist <= r, shade, np.nan)
ax.imshow(shade, extent=(2.5, 7.5, 3.0, 8.0), cmap="gray", origin="lower",
          vmin=0, vmax=1, interpolation="bilinear")
ax.add_patch(Circle((5.0, 5.5), 2.5, fill=False, edgecolor="black", lw=1.5))
# hot spot: crisp white where light hits most directly
ax.add_patch(Circle((6.1, 6.6), 0.45, facecolor="white", edgecolor="black", lw=0.8))
ax.text(6.1, 6.6, "hot", ha="center", va="center", fontsize=7)
# cast shadow opposite the light (down-left), anchored on the ground
ax.add_patch(Ellipse((3.4, 1.9), 3.4, 0.55, facecolor="0.25", edgecolor="black", lw=0.8))
ax.text(3.4, 1.35, "cast shadow", ha="center", fontsize=8)
ax.text(5.0, 0.4, "Draw the object — identify the light — shade opposite it.",
        ha="center", fontsize=8, style="italic")
save(fig, "kistler_fig1_sphere_laws.png")

# ---------------------------------------------------------------- fig 2: cube
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 2 — The Cube: foreshortened square, guide dots, compass", fontsize=10)
# guide dots for the foreshortened square
dots = [(3.0, 7.0), (7.0, 7.0), (3.6, 6.2), (6.4, 6.2)]
for x, y in dots:
    ax.plot([x], [y], "o", color="red", markersize=7)
ax.text(5.0, 7.6, "guide dots", ha="center", fontsize=8, color="red")
# foreshortened top square (middle dots close together!)
ax.add_patch(Polygon([(3.0, 7.0), (7.0, 7.0), (6.4, 6.2), (3.6, 6.2)],
                     closed=True, fill=False, edgecolor="black", lw=1.5))
# vertical sides + middle line (longer and lower = closer)
ax.plot([3.0, 3.0], [7.0, 4.0], color="black", lw=1.5)
ax.plot([7.0, 7.0], [7.0, 4.0], color="black", lw=1.5)
ax.plot([5.0, 5.0], [6.2, 3.4], color="black", lw=1.5)
ax.text(3.6, 2.55, "middle line: longer + lower", ha="center", fontsize=8)
# bottom faces
ax.plot([3.0, 5.0], [4.0, 3.4], color="black", lw=1.5)
ax.plot([7.0, 5.0], [4.0, 3.4], color="black", lw=1.5)
# single-value shading on the face away from the light (top right): flat, no blending
ax.add_patch(Polygon([(5.0, 6.2), (7.0, 7.0), (7.0, 4.0), (5.0, 3.4)],
                     closed=True, facecolor="0.75", edgecolor="black", lw=1.2))
# compass directions
for (x, y, lab) in [(1.2, 8.8, "NW"), (8.8, 8.8, "NE"), (1.2, 1.2, "SW"), (8.8, 1.2, "SE")]:
    ax.annotate(lab, xy=(x, y), fontsize=9, ha="center",
                arrowprops=dict(arrowstyle="->", color="gray"))
ax.text(5.0, 9.3, "Drawing Direction Reference Cube: NW / NE / SW / SE",
        ha="center", fontsize=8, style="italic")
# cast shadow using the extended bottom-right line as reference
ax.plot([7.0, 9.0], [4.0, 3.1], color="gray", lw=1.0, ls="--")
ax.add_patch(Polygon([(5.2, 3.3), (7.2, 3.3), (9.0, 2.4), (7.0, 2.4)],
                     closed=True, facecolor="0.3", edgecolor="black", lw=0.8))
ax.text(7.1, 2.0, "cast shadow", ha="center", fontsize=8)
save(fig, "kistler_fig2_foreshortened_cube.png")

# ---------------------------------------------------------------- fig 3: cylinders
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 3 — Cylinders: size, placement, overlapping", fontsize=10)
ax.plot([0.5, 9.5], [2.0, 2.0], color="black", lw=1.2)
ax.text(9.4, 2.15, "horizon", ha="right", fontsize=8)


def cylinder(cx, top, w, h, shade, label, label_y=None):
    # sides
    ax.add_patch(Rectangle((cx - w / 2, top - h), w, h, facecolor=shade,
                           edgecolor="black", lw=1.2))
    # top foreshortened circle
    ax.add_patch(Ellipse((cx, top), w, w * 0.32, facecolor="white",
                         edgecolor="black", lw=1.2))
    # bottom curve: more curved than the top (closer / lower)
    ax.add_patch(Ellipse((cx, top - h), w, w * 0.42, facecolor=shade,
                         edgecolor="black", lw=1.2))
    ax.text(cx, label_y if label_y is not None else top - h - 0.55, label,
            ha="center", fontsize=8)


# back cylinders first (smaller, higher, tucked behind), near one last
cylinder(3.2, 7.6, 2.2, 3.6, "0.85", "far: smaller + higher")
cylinder(6.8, 7.2, 2.0, 3.2, "0.80", "far: tucked behind")
# nook-and-cranny shadow where the near cylinder overlaps the far ones
ax.add_patch(Polygon([(4.6, 4.6), (5.4, 4.6), (5.4, 6.4), (4.6, 6.4)],
                     closed=True, facecolor="0.15", edgecolor="none"))
cylinder(5.0, 6.6, 3.0, 4.2, "0.70", "NEAR: larger + lower + in front", label_y=1.0)
# cast shadows opposite the (top-right) light
for (x, y, w) in [(3.0, 1.75, 2.6), (6.6, 1.75, 2.4), (4.6, 1.55, 3.4)]:
    ax.add_patch(Ellipse((x, y), w, 0.4, facecolor="0.3", edgecolor="black", lw=0.7))
ax.text(5.0, 0.5, "Overlapping beats size: the near cylinder wins even though others are tall.",
        ha="center", fontsize=8, style="italic")
save(fig, "kistler_fig3_cylinders_depth.png")

# ---------------------------------------------------------------- fig 4: two-point tower
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 14); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 4 — Two-point perspective tower: horizon + two vanishing points", fontsize=10)
# horizon line across the whole page
ax.plot([0.3, 13.7], [5.5, 5.5], color="black", lw=1.2)
ax.text(13.6, 5.65, "horizon = eye level", ha="right", fontsize=8)
# vanishing points at the edges
vp_l, vp_r = (0.6, 5.5), (13.4, 5.5)
for vp, lab in [(vp_l, "VP left"), (vp_r, "VP right")]:
    ax.plot([vp[0]], [vp[1]], "o", color="red", markersize=8)
    ax.text(vp[0], 5.0, lab, ha="center", fontsize=8, color="red")
# center vertical of the tower (half above, half below eye level)
ax.plot([7.0, 7.0], [1.2, 9.2], color="black", lw=1.5)
# light guide lines from the VPs to the tower top and bottom
for vp in (vp_l, vp_r):
    ax.plot([vp[0], 7.0], [vp[1], 9.2], color="gray", lw=0.8, ls="--")
    ax.plot([vp[0], 7.0], [vp[1], 1.2], color="gray", lw=0.8, ls="--")
# tower body: thickness via two verticals
ax.plot([5.6, 5.6], [2.4, 8.4], color="black", lw=1.5)
ax.plot([8.4, 8.4], [2.4, 8.4], color="black", lw=1.5)
ax.plot([5.6, 7.0], [8.4, 9.2], color="black", lw=1.5)
ax.plot([8.4, 7.0], [8.4, 9.2], color="black", lw=1.5)
ax.plot([5.6, 7.0], [2.4, 1.2], color="black", lw=1.5)
ax.plot([8.4, 7.0], [2.4, 1.2], color="black", lw=1.5)
# capstone (top) and pedestal (bottom): faces away from the light shaded flat
ax.add_patch(Polygon([(5.6, 8.4), (7.0, 9.2), (8.4, 8.4), (8.4, 7.6), (5.6, 7.6)],
                     closed=True, facecolor="0.8", edgecolor="black", lw=1.2))
ax.add_patch(Polygon([(5.6, 2.4), (7.0, 1.2), (8.4, 2.4), (8.4, 3.2), (5.6, 3.2)],
                     closed=True, facecolor="0.65", edgecolor="black", lw=1.2))
# right face shaded (away from top-right light is the left face here; keep simple)
ax.add_patch(Polygon([(7.0, 9.2), (8.4, 8.4), (8.4, 2.4), (7.0, 1.2)],
                     closed=True, facecolor="0.85", edgecolor="black", lw=1.0))
# cast shadow: extend the bottom-right edge toward the south-west
ax.plot([8.4, 10.6], [2.4, 1.6], color="gray", lw=1.0, ls="--")
ax.add_patch(Polygon([(7.0, 1.2), (8.4, 2.4), (10.8, 1.5), (9.4, 0.6)],
                     closed=True, facecolor="0.3", edgecolor="black", lw=0.8))
ax.text(8.85, 1.05, "cast shadow (SW)", ha="center", fontsize=8, color="white")
ax.text(7.0, 0.15, "VPs far apart = calm perspective; VPs close together = fishbowl distortion.",
        ha="center", fontsize=8, style="italic")
save(fig, "kistler_fig4_two_point_tower.png")

# ---------------------------------------------------------------- fig 5: rose spiral
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Fig 5 — The Rose: spiralling foreshortened circles + peeking lines", fontsize=10)
# spiralling squished foreshortened circles (outer -> inner)
for i, (w, h) in enumerate([(5.2, 1.9), (4.2, 1.55), (3.2, 1.2), (2.2, 0.85), (1.3, 0.5)]):
    t = np.linspace(0, 2 * np.pi, 200)
    x = 5.0 + (w / 2) * np.cos(t) + 0.12 * i
    y = 6.6 + (h / 2) * np.sin(t) - 0.10 * i
    ax.plot(x, y, color="black", lw=1.4 - 0.15 * i)
# peeking thickness lines tucked behind the near petal edges
for (x0, y0, x1, y1) in [(6.9, 6.9, 7.5, 6.5), (3.4, 6.2, 2.9, 5.8), (5.8, 5.5, 6.3, 5.1)]:
    ax.plot([x0, x1], [y0, y1], color="black", lw=2.0)
ax.text(7.7, 6.5, "peeking lines", fontsize=8)
# stem: S curve; leaves with S curves; thorns
t = np.linspace(0, 1, 100)
ax.plot(5.0 + 0.5 * np.sin(3 * t), 5.6 - 3.6 * t, color="black", lw=1.5)
for (x, y) in [(5.2, 4.6), (4.9, 3.8)]:
    ax.plot([x, x + 0.35], [y, y - 0.25], color="black", lw=1.2)
leaf1 = Polygon([(4.6, 4.4), (3.2, 4.9), (4.6, 5.2)], closed=True,
                fill=False, edgecolor="black", lw=1.2)
leaf2 = Polygon([(5.4, 3.6), (6.9, 3.1), (5.5, 2.9)], closed=True,
                fill=False, edgecolor="black", lw=1.2)
ax.add_patch(leaf1); ax.add_patch(leaf2)
ax.text(5.0, 1.3, "Keep the circles squished: distortion is the 3-D rosebud.",
        ha="center", fontsize=8, style="italic")
ax.text(5.0, 0.7, "Peeking lines = the BAM moment.", ha="center", fontsize=8, style="italic")
save(fig, "kistler_fig5_rose_spiral.png")

# ---------------------------------------------------------------- checks
print(f"figures: {len(FIGS)}")
all_ok = True
for p in FIGS:
    all_ok = check(p) and all_ok
print("ALL CHECKS PASSED" if all_ok else "SOME CHECKS FAILED")
raise SystemExit(0 if all_ok else 1)
