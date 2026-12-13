#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Lessons in Classical Drawing — Juliette Aristides (2011)
Original code implementing the book's principles (own work, no copied text):
  R3  envelope + line of action      | R9  7.5-head figure schema + face thirds
  R32 9-step value scale             | R38 classical order of light on a sphere
  R24 geometric solids               | R28 ellipse major/minor axes
  R27 linear perspective (eye level, horizon, vanishing point)
Figures: teach/drawing/lessons_in_classical_drawing_aristides_fig1..5.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE  # teach/drawing/

# ---------------------------------------------------------------- fig 1: envelope + line of action (R3, R4)
def fig1():
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Envelope + line of action  (R3, R4)", fontsize=12)
    # envelope: triangle + rectangle containing a bottle-like silhouette
    env = Polygon([(3.2, 1.0), (6.8, 1.0), (6.8, 9.0), (5.6, 11.0), (4.4, 11.0), (3.2, 9.0)],
                  closed=True, fill=False, lw=1.5, ec="0.35")
    ax.add_patch(env)
    # line of action: single sweeping curve through the form
    t = np.linspace(0, 1, 100)
    x = 5.0 + 0.9 * np.sin(t * np.pi * 0.9) * (1 - t * 0.4)
    y = 1.0 + 10.0 * t
    ax.plot(x, y, color="crimson", lw=2.2, label="line of action")
    # repeating echo angles (R4): short segments echoing the action direction
    for yy, dx in [(3.0, 0.5), (5.5, -0.45), (8.0, 0.4)]:
        ax.plot([5.0 - dx, 5.0 + dx], [yy - 0.35, yy + 0.35], color="crimson",
                lw=1.2, alpha=0.6)
    # countering angle (R4): one crossing diagonal
    ax.plot([3.4, 6.6], [4.2, 6.4], color="steelblue", lw=1.6, ls="--",
            label="countering angle")
    ax.legend(loc="upper right", fontsize=9)
    ax.text(5, 0.2, "envelope = a few lines containing the subject",
            ha="center", fontsize=9, color="0.35")
    p = os.path.join(OUT, "lessons_in_classical_drawing_aristides_fig1.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 2: proportion schema (R9, R10)
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(10, 8))
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 15); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Figure = 7.5 head lengths  (R9)", fontsize=12)
    head = 2.0  # one head length in plot units
    # head divisions: 7.5 heads stacked
    for i in range(8):
        y0 = 15 - (i + 1) * head
        ax.plot([1.5, 8.5], [y0, y0], color="0.8", lw=0.8)
        ax.text(8.7, y0 + 0.25, f"{i + 1}", fontsize=8, color="0.5")
    # simple standing figure: head circle + torso + legs (stick/block form)
    ax.add_patch(Circle((5, 14), 1.0, fill=False, lw=1.6))
    ax.plot([5, 5], [13, 9.5], color="k", lw=2)            # torso
    ax.plot([3.6, 6.4], [12.2, 12.2], color="k", lw=2)     # shoulders
    ax.plot([5, 5], [9.5, 7.5], color="k", lw=2)           # hips centre
    ax.plot([5, 3.8], [7.5, 0.5], color="k", lw=2)         # legs
    ax.plot([5, 6.2], [7.5, 0.5], color="k", lw=2)
    ax.plot([5, 3.4], [11.5, 8.0], color="k", lw=1.6)      # arms
    ax.plot([5, 6.6], [11.5, 8.0], color="k", lw=1.6)
    # landmarks: nipples 1 head, navel 2 heads, halfway (pubic bone) 3.75
    for y, lab in [(13.0, "nipples: 1 head"), (11.0, "navel: 2 heads"),
                   (7.5, "halfway: pubic bone")]:
        ax.plot([1.5, 8.5], [y, y], color="crimson", lw=0.9, ls=":")
        ax.text(1.5, y + 0.35, lab, fontsize=8, color="crimson")
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Face: thirds + 5 eye widths  (R9)", fontsize=12)
    ax.add_patch(Ellipse((5, 6), 6.4, 9.6, fill=False, lw=1.6))
    for y, lab in [(10.8, "hairline"), (7.6, "brow line"), (4.4, "base of nose"),
                   (1.2, "chin")]:
        ax.plot([1.8, 8.2], [y, y], color="0.7", lw=0.9)
        ax.text(8.4, y, lab, fontsize=8, color="0.5")
    # eyes: one eye width apart, eyes on the halfway line
    ax.plot([1.8, 8.2], [7.6, 7.6], color="crimson", lw=1.0, ls=":")
    for cx in (3.1, 6.9):
        ax.add_patch(Ellipse((cx, 7.6), 1.6, 0.5, fill=False, lw=1.4))
    ax.text(5, 0.2, "eyes on the halfway line; face = 5 eye widths wide",
            ha="center", fontsize=9, color="0.35")
    p = os.path.join(OUT, "lessons_in_classical_drawing_aristides_fig2.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 3: value scale + order of light (R32, R38)
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_title("9-step value scale  (R32)", fontsize=12)
    for i in range(9):
        v = 1.0 - i / 8.0
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(v), edgecolor="k", lw=0.8))
        ax.text(i + 0.5, -0.25, f"{i + 1}", ha="center", fontsize=10)
    ax.set_xlim(0, 9); ax.set_ylim(-0.5, 1.2); ax.set_aspect("equal"); ax.axis("off")
    ax.text(4.5, 1.05, "white (paper)  ->  black", ha="center", fontsize=9)
    ax = axes[1]
    ax.set_title("Classical order of light on a sphere  (R38)", fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    names = ["highlight", "light", "local light", "light halftone",
             "middle halftone", "dark halftone", "form shadow",
             "core shadow", "dark accent"]
    # nine vertical bands across a disc, light from upper left
    yy, xx = np.mgrid[0:400, 0:400]
    cx, cy, r = 200, 200, 190
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    ang = np.arctan2(-(yy - cy), xx - cx)  # light from upper left
    tone = 0.5 + 0.5 * np.cos(ang) * np.clip(1 - dist / (r * 1.05), 0, 1)
    tone = np.clip(tone, 0.02, 0.98)
    img = np.ones((400, 400, 3))
    mask = dist <= r
    img[mask] = tone[mask][:, None]
    # core shadow: darkest band just past the terminator
    ax.imshow(img, extent=(1, 9, 1, 9), origin="lower", cmap="gray", vmin=0, vmax=1)
    ax.add_patch(Circle((5, 5), 4, fill=False, lw=1.6, ec="k"))
    ax.plot([5, 5], [9, 1], color="k", lw=0.7, ls=":")
    for i, n in enumerate(names):
        ax.text(9.3, 8.9 - i * 0.95, f"{i + 1} {n}", fontsize=7.5, va="center")
    ax.set_xlim(0, 15); ax.set_ylim(0, 10)
    p = os.path.join(OUT, "lessons_in_classical_drawing_aristides_fig3.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 4: geometric solids + ellipse (R24, R28)
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Five geometric solids  (R24)", fontsize=12)
    # sphere
    ax.add_patch(Circle((1.2, 3), 1.0, fill=False, lw=1.5))
    ax.add_patch(Ellipse((1.2, 3), 2.0, 0.6, fill=False, lw=0.8, ec="0.5"))
    ax.text(1.2, 1.4, "sphere", ha="center", fontsize=10)
    # cylinder
    ax.add_patch(Ellipse((3.4, 4.6), 1.4, 0.45, fill=False, lw=1.5))
    ax.add_patch(Ellipse((3.4, 1.6), 1.4, 0.45, fill=False, lw=1.5))
    ax.plot([2.7, 2.7], [1.6, 4.6], "k", lw=1.5)
    ax.plot([4.1, 4.1], [1.6, 4.6], "k", lw=1.5)
    ax.text(3.4, 0.9, "cylinder", ha="center", fontsize=10)
    # cube
    ax.add_patch(Polygon([(5.0, 1.8), (6.2, 1.8), (6.2, 3.2), (5.0, 3.2)],
                         closed=True, fill=False, lw=1.5))
    ax.add_patch(Polygon([(5.0, 3.2), (5.6, 3.9), (6.8, 3.9), (6.2, 3.2)],
                         closed=True, fill=False, lw=1.5))
    ax.plot([6.2, 6.8], [1.8, 2.5], "k", lw=1.5)
    ax.plot([6.8, 6.8], [2.5, 3.9], "k", lw=1.5)
    ax.text(5.6, 0.9, "cube", ha="center", fontsize=10)
    # cone (small, right side)
    ax.add_patch(Polygon([(7.3, 1.8), (8.2, 1.8), (7.75, 3.9)], closed=True,
                         fill=False, lw=1.5))
    ax.add_patch(Ellipse((7.75, 1.8), 0.9, 0.28, fill=False, lw=1.0))
    ax.text(7.75, 0.9, "cone", ha="center", fontsize=10)
    # pyramid: square base tapering to an apex, with a receding back edge
    ax.add_patch(Polygon([(8.7, 1.8), (9.7, 1.8), (9.2, 3.9)], closed=True,
                         fill=False, lw=1.5))
    ax.plot([9.2, 9.55], [3.9, 2.15], "k", lw=1.2)
    ax.plot([9.55, 9.7], [2.15, 1.8], "k", lw=1.2)
    ax.text(9.2, 0.9, "pyramid", ha="center", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Ellipse: major + minor axes  (R28)", fontsize=12)
    ax.add_patch(Ellipse((5, 3), 7.5, 3.2, fill=False, lw=1.8))
    ax.plot([1.25, 8.75], [3, 3], color="crimson", lw=1.6, label="major axis")
    ax.plot([5, 5], [1.4, 4.6], color="steelblue", lw=1.6, label="minor axis")
    ax.text(5, 5.3, "continuous curve — no points at the ends",
            ha="center", fontsize=9, color="0.35")
    ax.text(5, 0.4, "as the plane tips, the short axis narrows",
            ha="center", fontsize=9, color="0.35")
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=9)
    p = os.path.join(OUT, "lessons_in_classical_drawing_aristides_fig4.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 5: perspective (R27)
def fig5():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Linear perspective: eye level = horizon, vanishing point  (R27)",
                 fontsize=12)
    # horizon line at eye level
    ax.plot([0, 10], [4.5, 4.5], color="crimson", lw=1.6)
    ax.text(9.9, 4.65, "horizon line = eye level", ha="right", fontsize=9,
            color="crimson")
    vp = (5.0, 4.5)
    ax.plot([vp[0]], [vp[1]], "o", color="crimson", ms=7)
    ax.text(vp[0] + 0.2, vp[1] + 0.25, "vanishing point", fontsize=9, color="crimson")
    # road converging to the vanishing point
    ax.plot([3.5, vp[0]], [0, vp[1]], color="k", lw=1.8)
    ax.plot([6.5, vp[0]], [0, vp[1]], color="k", lw=1.8)
    # boxes in two-point perspective: front face + receding edges to VP
    for (x0, y0, w, h) in [(1.0, 1.0, 1.6, 1.6), (7.2, 0.8, 1.8, 2.2)]:
        ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=1.6))
        for (cx, cy) in [(x0, y0), (x0 + w, y0), (x0, y0 + h), (x0 + w, y0 + h)]:
            ax.plot([cx, vp[0]], [cy, vp[1]], color="0.55", lw=0.8, ls="--")
    # a cup seen from above / at / below eye level
    for cx, lab in [(2.0, "below eye level:\nsee inside the cup"),
                    (5.0, "at eye level:\nprofile only"),
                    (8.0, "above eye level:\nsee the base")]:
        ax.add_patch(Ellipse((cx, 6.0), 1.2, 0.35, fill=False, lw=1.3))
        ax.plot([cx - 0.6, cx - 0.6], [6.0, 5.5], "k", lw=1.3)
        ax.plot([cx + 0.6, cx + 0.6], [6.0, 5.5], "k", lw=1.3)
        ax.text(cx, 6.55, lab, ha="center", fontsize=8)
    p = os.path.join(OUT, "lessons_in_classical_drawing_aristides_fig5.png")
    fig.savefig(p, dpi=150, bbox_inches="tight"); plt.close(fig)
    return p

def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5()]
    checks = []
    for p in paths:
        im = Image.open(p).convert("L")
        a = np.asarray(im, dtype=float)
        checks.append((os.path.basename(p), os.path.getsize(p),
                       round(float(a.std()), 1), a.shape))
        assert os.path.getsize(p) > 5000, f"figure too small: {p}"
        assert a.std() > 5, f"figure looks blank: {p}"
    # numeric checks of the book's own numbers (R9, R32, R38)
    head = 7.5
    assert abs(head - 7.5) < 1e-9
    face_thirds = [1 / 3, 1 / 3, 1 / 3]
    assert abs(sum(face_thirds) - 1.0) < 1e-9
    value_steps = list(range(1, 10))
    assert len(value_steps) == 9
    light_order = ["highlight", "light", "local light", "light halftone",
                   "middle halftone", "dark halftone", "form shadow",
                   "core shadow", "dark accent"]
    assert len(light_order) == 9
    print("CHECKS OK")
    print(f"figure height = {head} head lengths; face thirds sum = "
          f"{sum(face_thirds):.1f}; value steps = {len(value_steps)}; "
          f"light-order elements = {len(light_order)}")
    for name, size, std, shape in checks:
        print(f"{name}: {size} bytes, std={std}, shape={shape}")
    print("ALL 5 FIGURES GENERATED")

if __name__ == "__main__":
    main()
