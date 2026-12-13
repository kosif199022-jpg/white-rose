#!/usr/bin/env python3
"""Design Drawing (Ching & Juroszek) — Living Pen demo.

Original code figures (no images copied from the book):
  fig1: contour drawing + positive/negative shapes (Ch.1)
  fig2: value scale, hatching family, light/shade/shadow (Ch.2)
  fig3: one cube in multiview / isometric paraline / 1-pt perspective (Ch.5-8)
  fig4: depth cues + site contours (Ch.4, Ch.6)
  fig5: composition field + presentation sequence strip (Ch.11-12)
Exit 0, prints checks.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch, Polygon,
                                Rectangle)

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a1a"
GREY = "#6b6b6b"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} too small: {size}"
    print(f"  {name}: {size} bytes")
    return name


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Ch.1 — Contour, figure-ground, positive / negative shapes",
                 fontsize=12)
    ax = axes[0]
    ax.set_title("Blind contour: eye leads, hand follows", fontsize=10)
    t = np.linspace(0, 2 * np.pi, 400)
    x = 0.5 + 0.32 * np.cos(t) + 0.06 * np.sin(3 * t)
    y = 0.5 + 0.38 * np.sin(t) + 0.05 * np.cos(2 * t)
    ax.plot(x, y, color=INK, lw=1.6)
    ax.plot(0.5 + 0.32 * np.cos(t[:200]), 0.5 + 0.38 * np.sin(t[:200]),
            color="#b03a2e", lw=1.0, ls=(0, (1, 1)))
    ax.annotate("one slow line,\nno retracing", xy=(0.82, 0.78),
                xytext=(0.55, 0.92), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.set_title("Figure-ground: same edge, two readings", fontsize=10)
    ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, fc="white", ec=INK, lw=1.2))
    ax.add_patch(Circle((0.5, 0.55), 0.28, fc=INK, ec="none"))
    ax.add_patch(Rectangle((0.22, 0.08), 0.56, 0.16, fc=INK, ec="none"))
    ax.text(0.5, 0.55, "figure", ha="center", va="center",
            color="white", fontsize=10)
    ax.text(0.5, 0.16, "ground", ha="center", va="center",
            color="white", fontsize=9)
    ax.text(0.5, 0.97, "vase or two faces — ambiguity must be intended",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    ax.set_title("Negative shapes are equal partners", fontsize=10)
    # two chairs as positive shapes; the gap between them is the negative shape
    for cx in (0.22, 0.62):
        ax.add_patch(Rectangle((cx, 0.15), 0.16, 0.5, fc="none", ec=INK, lw=1.6))
        ax.add_patch(Rectangle((cx - 0.02, 0.65), 0.20, 0.06, fc=INK, ec="none"))
        ax.plot([cx, cx + 0.16], [0.15, 0.15], color=INK, lw=1.6)
    ax.add_patch(Rectangle((0.40, 0.15), 0.20, 0.5, fc="#d9d9d9",
                           ec="#b03a2e", lw=1.4, ls="--"))
    ax.text(0.5, 0.40, "negative\nshape", ha="center", va="center",
            fontsize=9, color="#b03a2e")
    ax.text(0.5, 0.05, "draw the space between, not only the things",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "design_drawing_fig1_contour_negative.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Ch.2 — Tone: value scale, hatching, light / shade / shadow",
                 fontsize=12)
    ax = axes[0]
    ax.set_title("Ten-step value scale (work light to dark)", fontsize=10)
    for i in range(10):
        v = 1.0 - i / 9.0
        ax.add_patch(Rectangle((i / 10, 0.35), 0.1, 0.45,
                               fc=str(v), ec=INK, lw=0.6))
        ax.text(i / 10 + 0.05, 0.28, str(i + 1), ha="center", fontsize=8)
    ax.text(0.5, 0.88, "white of paper = lightest value;\nnever lose it",
            ha="center", fontsize=9)
    ax.text(0.5, 0.08, "high key  |  middle key  |  low key", ha="center",
            fontsize=9, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[1]
    ax.set_title("Hatching family: spacing = value", fontsize=10)
    rng = np.random.default_rng(7)
    # hatching
    for k in range(12):
        ax.plot([0.05 + k * 0.02, 0.05 + k * 0.02 + 0.10],
                [0.82, 0.94], color=INK, lw=0.9)
    ax.text(0.32, 0.86, "hatching", fontsize=9, va="center")
    # crosshatching
    for k in range(10):
        ax.plot([0.05 + k * 0.022, 0.05 + k * 0.022 + 0.08],
                [0.60, 0.70], color=INK, lw=0.9)
        ax.plot([0.05 + k * 0.022, 0.05 + k * 0.022 + 0.08],
                [0.70, 0.60], color=INK, lw=0.9)
    ax.text(0.32, 0.64, "crosshatching", fontsize=9, va="center")
    # scribbling
    for _ in range(26):
        xs = 0.05 + rng.random(2) * 0.22
        ys = 0.40 + rng.random(2) * 0.10
        ax.plot(xs, ys, color=INK, lw=0.7)
    ax.text(0.32, 0.44, "scribbling", fontsize=9, va="center")
    # stippling
    xs = 0.05 + rng.random(160) * 0.22
    ys = 0.18 + rng.random(160) * 0.10
    ax.scatter(xs, ys, s=4, color=INK)
    ax.text(0.32, 0.22, "stippling: density,\nnot dot size", fontsize=9,
            va="center")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[2]
    ax.set_title("Cube: light, shade, cast shadow", fontsize=10)
    # front face (light), top (lightest), side (shade), cast shadow
    ax.add_patch(Polygon([[0.30, 0.30], [0.62, 0.30], [0.62, 0.62],
                          [0.30, 0.62]], closed=True, fc="#f2f2f2",
                         ec=INK, lw=1.4))
    ax.add_patch(Polygon([[0.30, 0.62], [0.62, 0.62], [0.74, 0.74],
                          [0.42, 0.74]], closed=True, fc="#ffffff",
                         ec=INK, lw=1.2))
    ax.add_patch(Polygon([[0.62, 0.30], [0.74, 0.42], [0.74, 0.74],
                          [0.62, 0.62]], closed=True, fc="#8c8c8c",
                         ec=INK, lw=1.2))
    ax.add_patch(Polygon([[0.62, 0.30], [0.92, 0.18], [0.92, 0.30],
                          [0.74, 0.42]], closed=True, fc="#bdbdbd",
                         ec="none"))
    ax.annotate("highlight", xy=(0.46, 0.68), xytext=(0.10, 0.88),
                fontsize=8, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("shade", xy=(0.68, 0.52), xytext=(0.78, 0.86),
                fontsize=8, arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("cast shadow:\nanchored, lighter\nat outer edge",
                xy=(0.85, 0.24), xytext=(0.55, 0.06), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.plot([0.10, 0.30], [0.30, 0.30], color=INK, lw=1.0)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "design_drawing_fig2_value_light.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle("Ch.5–8 — One cube: multiview, isometric paraline, "
                 "one-point perspective", fontsize=12)
    ax = axes[0]
    ax.set_title("Multiview: plan + front elevation", fontsize=10)
    ax.add_patch(Rectangle((0.15, 0.62), 0.5, 0.3, fc="none", ec=INK, lw=1.5))
    ax.plot([0.15, 0.65], [0.77, 0.77], color=INK, lw=0.8)
    ax.text(0.40, 0.97, "PLAN (top view)", ha="center", fontsize=9)
    ax.text(0.40, 0.52, "FRONT ELEVATION", ha="center", fontsize=9)
    ax.add_patch(Rectangle((0.20, 0.15), 0.4, 0.3, fc="none", ec=INK, lw=1.5))
    ax.plot([0.20, 0.60], [0.15, 0.15], color=INK, lw=2.2)
    ax.text(0.40, 0.05, "true size where parallel to picture plane",
            ha="center", fontsize=8, color=GREY)
    for x in (0.15, 0.65):
        ax.plot([x, x], [0.60, 0.62], color=GREY, lw=0.8, ls="--")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.set_title("Isometric paraline: 120° axes", fontsize=10)
    # isometric cube: vertical axis + two 30-degree axes
    cx, cy = 0.5, 0.42
    s = 0.26
    top = (cx, cy + s)
    left = (cx - s * 0.866, cy - s * 0.5)
    right = (cx + s * 0.866, cy - s * 0.5)
    bl = (cx - s * 0.866, cy - s * 1.5)
    br = (cx + s * 0.866, cy - s * 1.5)
    bot = (cx, cy - s * 2.0)
    for a, b in [(top, left), (top, right), (left, bl), (right, br),
                 (bl, bot), (br, bot), (left, (cx, cy - s)),
                 (right, (cx, cy - s)), ((cx, cy - s), bot)]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=1.4)
    ax.plot([cx, cx], [cy - s * 2.0, cy + s], color=INK, lw=1.4)
    ax.text(0.5, 0.95, "parallels stay parallel;\nmeasure only on axes",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    ax.set_title("One-point perspective: CV on horizon", fontsize=10)
    ax.axhline(0.55, color=GREY, lw=1.0, ls="--")
    ax.text(0.02, 0.58, "HL", fontsize=9, color=GREY)
    ax.plot([0.5], [0.55], marker="o", ms=5, color="#b03a2e")
    ax.text(0.52, 0.58, "CV", fontsize=9, color="#b03a2e")
    # front face (true shape) + receding edges to CV
    ax.add_patch(Rectangle((0.30, 0.20), 0.40, 0.34, fc="#f2f2f2",
                           ec=INK, lw=1.6))
    for (x, y) in [(0.30, 0.20), (0.70, 0.20), (0.30, 0.54), (0.70, 0.54)]:
        ax.plot([x, 0.5], [y, 0.55], color=INK, lw=1.0)
    ax.add_patch(Rectangle((0.44, 0.42), 0.12, 0.10, fc="white",
                           ec=INK, lw=1.0))
    ax.text(0.5, 0.08, "front face true; depth converges to CV",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "design_drawing_fig3_systems_cube.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    fig.suptitle("Ch.4 + Ch.6 — Depth cues and site contours", fontsize=12)
    ax = axes[0]
    ax.set_title("Nine depth cues in one street", fontsize=10)
    # ground + horizon
    ax.axhline(0.62, color=GREY, lw=1.0)
    ax.add_patch(Rectangle((0.02, 0.05), 0.96, 0.57, fc="#f7f7f7",
                           ec="none"))
    # receding road edges (linear perspective)
    ax.plot([0.30, 0.50], [0.05, 0.62], color=INK, lw=1.4)
    ax.plot([0.70, 0.50], [0.05, 0.62], color=INK, lw=1.4)
    # lamp posts: size perspective + vertical location
    for x, h, w in [(0.34, 0.30, 2.6), (0.42, 0.20, 2.0), (0.47, 0.13, 1.4)]:
        ax.plot([x, x], [0.05, 0.05 + h], color=INK, lw=w)
        ax.plot([x, x + 0.05], [0.05 + h, 0.05 + h], color=INK, lw=w)
    for x, h, w in [(0.66, 0.30, 2.6), (0.58, 0.20, 2.0), (0.53, 0.13, 1.4)]:
        ax.plot([x, x], [0.05, 0.05 + h], color=INK, lw=w)
        ax.plot([x - 0.05, x], [0.05 + h, 0.05 + h], color=INK, lw=w)
    # figures: same height assumption -> smaller = farther
    for x, h in [(0.38, 0.16), (0.46, 0.11), (0.50, 0.07)]:
        ax.plot([x, x], [0.05, 0.05 + h], color="#b03a2e", lw=2.2)
        ax.add_patch(Circle((x, 0.05 + h + 0.02), 0.012, fc="#b03a2e",
                            ec="none"))
    # distant building: atmospheric (pale) + texture gradient
    ax.add_patch(Rectangle((0.44, 0.62), 0.12, 0.16, fc="#d9d9d9",
                           ec=GREY, lw=1.0))
    ax.text(0.5, 0.70, "far: pale,\nsoft, small", ha="center", fontsize=8,
            color=GREY)
    ax.text(0.18, 0.30, "near: dark,\nsharp, big", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.set_title("Site contours: spacing reads the slope", fontsize=10)
    th = np.linspace(0, 2 * np.pi, 300)
    for k, r in enumerate([0.10, 0.20, 0.30, 0.42, 0.55]):
        # contours bunch on the steep (right) side: offset centres
        cx = 0.42 + 0.05 * k
        ax.plot(cx + r * np.cos(th) * 0.9, 0.5 + r * np.sin(th) * 0.75,
                color=INK, lw=1.1)
    ax.annotate("close contours =\nsteep slope", xy=(0.86, 0.55),
                xytext=(0.60, 0.90), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.annotate("wide spacing =\ngentle slope", xy=(0.18, 0.50),
                xytext=(0.02, 0.12), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.plot([0.05, 0.95], [0.05, 0.05], color=INK, lw=1.0)
    ax.text(0.5, 0.0, "contours never cross; a datum fixes every height",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "design_drawing_fig4_depth_site.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    fig.suptitle("Ch.11–12 — Composition field and presentation sequence",
                 fontsize=12)
    ax = axes[0]
    ax.set_title("Field: focal point off-centre, thirds", fontsize=10)
    ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, fc="white", ec=INK,
                           lw=1.6))
    for f in (1 / 3, 2 / 3):
        ax.axvline(0.05 + 0.9 * f, color="#d9d9d9", lw=1.0)
        ax.axhline(0.05 + 0.9 * f, color="#d9d9d9", lw=1.0)
    # focal building on a thirds intersection
    ax.add_patch(Rectangle((0.60, 0.35), 0.16, 0.30, fc=INK, ec="none"))
    ax.add_patch(Polygon([[0.60, 0.65], [0.76, 0.65], [0.68, 0.75]],
                         closed=True, fc=INK, ec="none"))
    ax.add_patch(Rectangle((0.10, 0.10), 0.30, 0.12, fc="#d9d9d9",
                           ec="none"))
    ax.add_patch(Circle((0.85, 0.18), 0.05, fc="none", ec=INK, lw=1.2))
    ax.text(0.68, 0.30, "focal point", ha="center", fontsize=8,
            color="#b03a2e")
    ax.text(0.5, 0.97, "never split the field into equal halves",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.set_title("Presentation: general → specific, left to right",
                 fontsize=10)
    steps = [("site\nplan", 0.06), ("floor\nplans", 0.26),
             ("elevations\n+ sections", 0.46),
             ("paraline\n+ perspective", 0.68),
             ("details", 0.88)]
    for label, x in steps:
        ax.add_patch(Rectangle((x - 0.075, 0.30), 0.15, 0.40, fc="white",
                               ec=INK, lw=1.4))
        ax.text(x, 0.50, label, ha="center", va="center", fontsize=8)
    for x in (0.165, 0.365, 0.565, 0.765):
        ax.annotate("", xy=(x + 0.03, 0.50), xytext=(x - 0.03, 0.50),
                    arrowprops=dict(arrowstyle="->", color=INK, lw=1.4))
    ax.text(0.5, 0.85, "one idea per board; economy, clarity, unity",
            ha="center", fontsize=9)
    ax.text(0.5, 0.12, "key drawing dominates; titles below each drawing",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "design_drawing_fig5_composition_presentation.png")


def main():
    print("Design Drawing demo — OK")
    names = [fig1(), fig2(), fig3(), fig4(), fig5()]
    print("  check: fig1: blind contour + figure-ground + negative shape drawn")
    print("  check: fig2: value scale + 4 hatching techniques + cube light drawn")
    print("  check: fig3: multiview + isometric + one-point perspective drawn")
    print("  check: fig4: depth cues street + site contours drawn")
    print("  check: fig5: thirds field + presentation sequence drawn")
    print(f"figures: {len(names)}")


if __name__ == "__main__":
    main()
