#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo figures for the Ruskin lesson (The Elements of Drawing, 1857).
All figures are original code-drawn illustrations of the book's teachings:
gradation, roundness via shade, radiation of tree growth, water reflection,
and mosaic colour patches. No image from the book is reproduced.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Circle
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    im = Image.open(path).convert("L")
    a = np.asarray(im, dtype=float)
    return os.path.getsize(path), bool(a.std() > 5), a.shape


# ---------------------------------------------------------------- fig 1
# Gradation band: the even white-to-black gradation (Letter I, Ex. III),
# contrasted with a patchy, uneven band.
fig, ax = plt.subplots(1, 2, figsize=(10, 3.2))
ax[0].set_title("Even gradation: white -> black", fontsize=11)
g = np.tile(np.linspace(1, 0, 400), (60, 1))
ax[0].imshow(g, cmap="gray", vmin=0, vmax=1, aspect="auto")
ax[0].set_xticks([]); ax[0].set_yticks([])
ax[0].set_xlabel("distance across the band")
rng = np.random.default_rng(7)
patchy = np.tile(np.linspace(1, 0, 400), (60, 1))
patchy += rng.normal(0, 0.18, patchy.shape)
patchy = np.clip(patchy, 0, 1)
ax[1].set_title("Patchy gradation (beginner's fault)", fontsize=11)
ax[1].imshow(patchy, cmap="gray", vmin=0, vmax=1, aspect="auto")
ax[1].set_xticks([]); ax[1].set_yticks([])
ax[1].set_xlabel("uneven, blotchy steps")
fig.tight_layout()
save(fig, "ruskin_fig1_gradation.png")

# ---------------------------------------------------------------- fig 2
# The round stone: light side, dark side, reflected light on the dark
# side, cast shadow darker than the dark side (Letter I, Ex. VIII).
fig, ax = plt.subplots(figsize=(6, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("The round stone: light, shade, reflected light, cast shadow",
             fontsize=11)
# cast shadow on the paper (darker than the dark side of the stone)
shadow = Ellipse((7.3, 1.6), 5.2, 1.1, angle=-8, facecolor="#3a3a3a",
                 edgecolor="none", zorder=1)
ax.add_patch(shadow)
# stone body: radial shading via concentric ellipses
cx, cy, rx, ry = 4.6, 4.3, 3.0, 2.6
for t in np.linspace(1.0, 0.05, 26):
    shade = 0.92 - 0.62 * (1 - t) ** 1.6
    e = Ellipse((cx - 0.55 * (1 - t), cy + 0.25 * (1 - t)),
                2 * rx * t, 2 * ry * t,
                facecolor=str(shade), edgecolor="none", zorder=2)
    ax.add_patch(e)
# reflected light: a soft pale crescent on the dark (right) side
for t in np.linspace(0.05, 0.5, 8):
    e = Ellipse((cx + rx * 0.82, cy - 0.2), 0.55 * t + 0.15, 1.7 * t + 0.3,
                facecolor="#cfcfcf", edgecolor="none", alpha=0.35, zorder=3)
    ax.add_patch(e)
# highest light: one small spot, brighter than the rest
ax.add_patch(Ellipse((cx - 1.1, cy + 1.1), 0.9, 0.6, facecolor="white",
                     edgecolor="none", zorder=4))
ax.text(1.0, 7.4, "light side", fontsize=9)
ax.text(6.6, 7.4, "dark side", fontsize=9)
ax.text(6.9, 0.4, "cast shadow (darker than dark side)", fontsize=9)
ax.text(7.6, 4.6, "reflected\nlight", fontsize=8)
save(fig, "ruskin_fig2_stone.png")

# ---------------------------------------------------------------- fig 3
# Radiation of tree growth: boughs spring from one root, each carrying
# its spray out to one bounding curve; lower boughs droop most (Letter II/III).
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(-5, 5); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Tree radiation: one root, one bounding curve", fontsize=11)
root = np.array([0.0, 0.0])
angles = np.linspace(-75, 75, 9)
for i, ang in enumerate(angles):
    a = np.deg2rad(ang)
    # main bough: curve bending upward as it rises (fountain-like impulse)
    L = 7.2 - abs(ang) * 0.02
    t = np.linspace(0, 1, 40)
    x = root[0] + np.sin(a) * L * t + 0.35 * np.sin(a) * t ** 2 * 2
    y = root[1] + np.cos(a) * L * t ** 1.35
    ax.plot(x, y, color="#5a3d1e", lw=2.2 - abs(ang) * 0.012, solid_capstyle="round")
    # secondary spray at the tip, fanning out to the bounding curve
    tip = np.array([x[-1], y[-1]])
    for da in (-0.5, -0.25, 0.0, 0.25, 0.5):
        aa = a + da
        L2 = 1.5
        ax.plot([tip[0], tip[0] + np.sin(aa) * L2],
                [tip[1], tip[1] + np.cos(aa) * L2 * 0.9],
                color="#2e6b2e", lw=1.4, solid_capstyle="round")
    ax.plot(tip[0], tip[1], "o", color="#2e6b2e", ms=4)
# bounding curve through the tips
ts = np.linspace(-1, 1, 60)
bx = 4.4 * np.sin(ts * 1.1)
by = 6.4 + 2.6 * np.cos(ts * 1.1) - 0.4 * np.abs(ts)
ax.plot(bx, by, "--", color="#888888", lw=1.2)
ax.plot(0, 0, "o", color="#5a3d1e", ms=9)
ax.text(0.3, 0.3, "root", fontsize=9)
ax.text(-4.6, 8.9, "bounding curve", fontsize=9, color="#666666")
save(fig, "ruskin_fig3_radiation.png")

# ---------------------------------------------------------------- fig 4
# Water: the reflection is the object reversed beneath the surface;
# motion diffuses horizontal lines, vertical lines stay decisive (Letter II).
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Calm water: the picture reversed beneath the surface",
             fontsize=11)
# sky and bank above the waterline
ax.add_patch(Polygon([(0, 10), (10, 10), (10, 5.2), (0, 5.2)],
                     facecolor="#cfe3f2", edgecolor="none"))
# tree above water
ax.plot([2.0, 2.0], [5.2, 8.2], color="#5a3d1e", lw=3)
ax.add_patch(Circle((2.0, 8.6), 1.1, facecolor="#2e6b2e", edgecolor="none"))
# house above water
ax.add_patch(Polygon([(6.2, 5.2), (6.2, 7.0), (7.0, 7.8), (7.8, 7.0),
                      (7.8, 5.2)], facecolor="#b08968", edgecolor="none"))
ax.add_patch(Polygon([(6.0, 7.0), (7.0, 7.95), (8.0, 7.0)],
                     facecolor="#7a3b2e", edgecolor="none"))
# waterline
ax.plot([0, 10], [5.2, 5.2], color="#1f4d6b", lw=1.5)
# water body
ax.add_patch(Polygon([(0, 5.2), (10, 5.2), (10, 0), (0, 0)],
                     facecolor="#7fb3d5", edgecolor="none"))
rng = np.random.default_rng(3)
# reflection: tree reversed, vertical lines decisive, horizontals diffused
for k in range(14):
    y = 5.2 - 0.12 - k * 0.22
    wob = rng.normal(0, 0.12)
    ax.plot([2.0 - 0.9 + wob, 2.0 + 0.9 + wob], [y, y],
            color="#2e6b2e", lw=2.2, alpha=0.75 - k * 0.04,
            solid_capstyle="round")
ax.plot([2.0, 2.0], [5.2, 2.6], color="#5a3d1e", lw=3, alpha=0.6)
# reflection: house reversed
for k in range(10):
    y = 5.2 - 0.12 - k * 0.2
    wob = rng.normal(0, 0.15)
    ax.plot([6.2 + wob, 7.8 + wob], [y, y], color="#b08968", lw=2.4,
            alpha=0.7 - k * 0.05, solid_capstyle="round")
# ripple disturbance curves
for y0 in (3.6, 2.2, 1.1):
    xs = np.linspace(0.5, 9.5, 200)
    ys = y0 + 0.08 * np.sin(xs * 2.2 + y0)
    ax.plot(xs, ys, color="white", lw=1.0, alpha=0.55)
ax.text(0.3, 9.4, "objects above", fontsize=9)
ax.text(0.3, 0.5, "reflections below (reversed)", fontsize=9)
save(fig, "ruskin_fig4_water.png")

# ---------------------------------------------------------------- fig 5
# Colour as mosaic: separate patches fitted edge to edge, each gradated
# (Letter III: the birch trunk; every tint gradated, never flat).
fig, ax = plt.subplots(figsize=(6, 5))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Colour laid as separate fitted patches, each gradated",
             fontsize=11)
rng = np.random.default_rng(11)
# sky patch
ax.add_patch(Polygon([(0, 10), (10, 10), (10, 0), (0, 0)],
                     facecolor="#a8c8e8", edgecolor="none"))
# trunk: vertical strips, each a gradated patch
x0, x1 = 4.2, 5.8
strips = [(4.2, 4.55, "#e8d5c4"), (4.55, 4.9, "#c9a98e"),
          (4.9, 5.25, "#8f7a6a"), (5.25, 5.8, "#5d4a3c")]
for xa, xb, col in strips:
    ax.add_patch(Polygon([(xa, 0), (xb, 0), (xb, 10), (xa, 10)],
                         facecolor=col, edgecolor="white", lw=0.8))
# black bark strips and moss spots, fitted in
for y in np.linspace(0.8, 9.2, 6):
    ax.add_patch(Polygon([(4.35, y), (5.65, y + 0.12), (5.65, y + 0.3),
                          (4.35, y + 0.18)], facecolor="#1c1c1c",
                         edgecolor="none"))
for (mx, my, r) in [(4.7, 2.2, 0.28), (5.3, 5.6, 0.22), (4.6, 7.8, 0.2),
                    (5.4, 8.9, 0.16)]:
    ax.add_patch(Circle((mx, my), r, facecolor="#4d7a3a", edgecolor="white",
                        lw=0.7))
# ground patches
ax.add_patch(Polygon([(0, 0), (4.2, 0), (4.2, 1.6), (0, 2.2)],
                     facecolor="#7a9a5a", edgecolor="none"))
ax.add_patch(Polygon([(5.8, 0), (10, 0), (10, 2.0), (5.8, 1.6)],
                     facecolor="#6b8f4e", edgecolor="none"))
ax.text(0.4, 9.4, "sky patch", fontsize=9)
ax.text(6.4, 9.4, "trunk: light / shade patches", fontsize=9)
ax.text(0.4, 0.4, "ground patch", fontsize=9)
save(fig, "ruskin_fig5_mosaic.png")

# ---------------------------------------------------------------- checks
print("figures:")
ok = True
for p in FIGS:
    size, nonblank, shape = check(p)
    print(f"  {os.path.basename(p)}  {size} bytes  {shape[1]}x{shape[0]}  non-blank={nonblank}")
    ok = ok and nonblank and size > 5000
print("all figures non-blank:", ok)
print("figure count:", len(FIGS))
assert ok and len(FIGS) >= 4
print("CHECKS PASSED")
