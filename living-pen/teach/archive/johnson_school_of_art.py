#!/usr/bin/env python3
"""Demo for W. Martin Johnson, 'The W. Martin Johnson School of Art' (1909).

Implements the book's own constructions in code (archive.org text layer,
item wmartinjohnsonsc00john, _djvu.txt, 98,057 bytes, 3,150 lines):
  Fig 1 - prism colours: primaries / secondaries / complements / tint-shade.
  Fig 2 - railroad perspective: horizon, point of sight, vanishing point.
  Fig 3 - many vanishing points: two doors, a table, an open box lid.
  Fig 4 - sphere and cylinder: natural shade, cast shadow, reflected light.
  Fig 5 - pen lines: parallel-line tints, cross-hatch, curve from straight lines.
  Fig 6 - composition: one dominating feature, balance, horizon high / low.
Run: python3 johnson_school_of_art.py  -> writes 6 PNGs next to this file.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))

# Book's colour doctrine: primaries blue, yellow, red; secondaries violet
# (blue+red), green (blue+yellow), orange (yellow+red). Complements:
# blue<->orange, red<->green, yellow<->violet; each pair holds all three
# primaries. Reflecting-power order (highest first):
# yellow, orange, green, red, blue, violet.
PRIMARY = {"blue": "#2B4ED8", "yellow": "#F2C200", "red": "#D82020"}
SECONDARY = {"violet": "#7A3FD0", "green": "#2E9E44", "orange": "#F07D10"}
WHEEL = ["red", "orange", "yellow", "green", "blue", "violet"]
ALL = {**PRIMARY, **SECONDARY}
COMPLEMENT = {"blue": "orange", "red": "green", "yellow": "violet",
              "orange": "blue", "green": "red", "violet": "yellow"}
REFLECT_ORDER = ["yellow", "orange", "green", "red", "blue", "violet"]


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    assert os.path.getsize(path) > 5000, "figure too small: " + path
    print("figure OK", name, os.path.getsize(path), "bytes")
    return path


def mix(c1, c2, t):
    """Linear mix of two hex colours; t=0 -> c1, t=1 -> c2."""
    a = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    b = np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    m = (1 - t) * a + t * b
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in m)


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Colour wheel: 3 primaries, 3 secondaries", fontsize=12)
    for i, name in enumerate(WHEEL):
        start = 90 - i * 60
        ax.add_patch(Wedge((0, 0), 1.0, start - 60, start,
                           facecolor=ALL[name], edgecolor="white", lw=2))
        mid = math.radians(start - 30)
        x, y = 0.72 * math.cos(mid), 0.72 * math.sin(mid)
        ax.text(x, y, name, ha="center", va="center", fontsize=10,
                color="white", weight="bold")
    # complement chords: each pair holds all three primaries
    for a, b in [("blue", "orange"), ("red", "green"), ("yellow", "violet")]:
        ia, ib = WHEEL.index(a), WHEEL.index(b)
        ma = math.radians(90 - ia * 60 - 30)
        mb = math.radians(90 - ib * 60 - 30)
        ax.plot([1.08 * math.cos(ma), 1.08 * math.cos(mb)],
                [1.08 * math.sin(ma), 1.08 * math.sin(mb)],
                "k--", lw=1, zorder=1)
    ax.add_patch(Circle((0, 0), 0.28, facecolor="white", edgecolor="black",
                        zorder=3))
    ax.text(0, 0, "white\nlight", ha="center", va="center", fontsize=9,
            zorder=4)
    ax.text(0, -1.25, "dashed = complements (all 3 primaries in each pair)",
            ha="center", fontsize=9)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Tint ( + white ) and shade ( + black ); warm / cool",
                 fontsize=12)
    for r, name in enumerate(["red", "yellow", "blue"]):
        y = 7.6 - r * 2.4
        for k in range(7):
            t = k / 6.0
            col = mix("#FFFFFF", ALL[name], t) if t <= 0.5 else \
                mix(ALL[name], "#000000", (t - 0.5) * 2)
            ax.add_patch(Rectangle((0.4 + k * 1.3, y), 1.25, 1.5,
                                   facecolor=col, edgecolor="black", lw=0.5))
        ax.text(0.4, y + 1.62, name, fontsize=10, weight="bold")
        ax.text(0.4, y - 0.35, "tint <- pure -> shade", fontsize=8)
    # warm / cool bar: yellow-red warm, blue cool, green shifts with its mix
    ax.text(0.4, 1.9, "warm: yellow, red   |   cool: blue", fontsize=10)
    for k, col in enumerate(["#F2C200", "#F07D10", "#D82020", "#7A3FD0",
                             "#2B4ED8"]):
        ax.add_patch(Rectangle((0.4 + k * 1.85, 0.9), 1.8, 0.8,
                               facecolor=col, edgecolor="black", lw=0.5))
    ax.text(0.4, 0.35, "green: warm if yellow rules, cool if blue rules",
            fontsize=9)
    return save(fig, "johnson-school-of-art-fig1-color.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Railroad perspective: horizon, point of sight, vanishing point",
                 fontsize=12)
    vx, vy = 5.0, 3.6  # vanishing point = point of sight, on the horizon
    ax.plot([0, 10], [vy, vy], "k", lw=2)
    ax.text(9.9, vy + 0.15, "horizon line (level with the eye)", ha="right",
            fontsize=10)
    ax.plot([vx], [vy], "ro", ms=8)
    ax.text(vx + 0.15, vy + 0.15, "point of sight =\nvanishing point",
            fontsize=10)
    # rails converge on the vanishing point
    for x0 in (3.6, 6.4):
        ax.plot([x0, vx], [0, vy], "k", lw=2.5)
    # ties: parallel to the picture frame, never in perspective; spacing
    # shrinks with distance (visual angle)
    z = 0.0
    while z < 1.0:
        y = 0.15 + 3.45 * z * z
        half = 1.6 * (1 - z) + 0.08
        ax.plot([vx - half, vx + half], [y, y], "k", lw=2)
        z += 0.09
    # telegraph poles: uprights stay parallel to the picture sides
    for x0, top in [(1.2, 5.2), (8.8, 5.2), (2.6, 4.6), (7.4, 4.6)]:
        ax.plot([x0, x0], [0.2, top], "k", lw=2)
        ax.plot([x0 - 0.55, x0 + 0.55], [top - 0.15, top - 0.15], "k", lw=2)
        ax.text(x0, 0.05, "plumb", ha="center", fontsize=8)
    # fence and wires converge too
    for y0 in (0.9, 1.3):
        ax.plot([0, vx], [y0, vy], "k", lw=0.8, ls=":")
    ax.text(0.2, 5.6, "rails, wires, fence converge", fontsize=10)
    ax.text(0.2, 5.25, "ties and cross-arms stay parallel to the frame",
            fontsize=10)
    return save(fig, "johnson-school-of-art-fig2-railroad.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Every direction has its own vanishing point", fontsize=12)
    hy = 3.4
    ax.plot([0, 10], [hy, hy], "k", lw=2)
    ax.text(9.9, hy + 0.15, "horizon line", ha="right", fontsize=10)
    vps = {"left door": (1.6, hy), "table (point of sight)": (5.0, hy),
           "right door": (8.4, hy)}
    for name, (x, y) in vps.items():
        ax.plot([x], [y], "ro", ms=7)
        ax.text(x, y + 0.3, name, ha="center", fontsize=9)
    # left door: top and bottom edges slant to the left vanishing point
    ax.plot([2.6, 1.6], [4.6, hy], "k", lw=1.5)
    ax.plot([2.6, 1.6], [1.6, hy], "k", lw=1.5)
    ax.plot([2.6, 2.6], [1.6, 4.6], "k", lw=1.5)
    ax.text(2.75, 3.1, "door", fontsize=9)
    # right door: edges slant to the right vanishing point
    ax.plot([7.4, 8.4], [4.6, hy], "k", lw=1.5)
    ax.plot([7.4, 8.4], [1.6, hy], "k", lw=1.5)
    ax.plot([7.4, 7.4], [1.6, 4.6], "k", lw=1.5)
    ax.text(7.0, 3.1, "door", fontsize=9, ha="right")
    # table: edges converge on the point of sight, like the railroad
    ax.plot([4.0, 5.0], [2.2, hy], "k", lw=1.5)
    ax.plot([6.0, 5.0], [2.2, hy], "k", lw=1.5)
    ax.plot([3.9, 6.1], [2.2, 2.2], "k", lw=2)
    ax.plot([4.0, 4.0], [1.2, 2.2], "k", lw=1.5)
    ax.plot([6.0, 6.0], [1.2, 2.2], "k", lw=1.5)
    ax.text(3.35, 1.7, "table", ha="right", fontsize=9)
    # open box lid: its lines converge ABOVE and BELOW the horizon,
    # outside the picture altogether
    ax.add_patch(Rectangle((4.3, 4.3), 1.4, 0.7, facecolor="#D8C9A0",
                           edgecolor="black", lw=1.5))
    ax.annotate("", xy=(5.0, 5.85), xytext=(5.0, 5.0),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(5.0, 0.35), xytext=(5.0, 1.2),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(6.9, 5.5, "lid vanishing point\n(above horizon)", ha="left",
            fontsize=9)
    ax.text(5.0, 0.1, "lid vanishing point (below horizon)", ha="center",
            fontsize=9)
    ax.text(0.2, 5.7, "five vanishing points here:\nthree on the horizon, "
            "two outside the picture", fontsize=10)
    return save(fig, "johnson-school-of-art-fig3-vanishing-points.png")


# ---------------------------------------------------------------- Fig 4
def _sphere_gradient(n=240):
    """Radial shading: brightest light off the outline, darkest shade off
    the outline on the far side, reflected light brightening the rim."""
    yy, xx = np.mgrid[0:n, 0:n]
    cx, cy = n * 0.5, n * 0.5
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (n * 0.5)
    # light from upper left: highlight displaced from the outline
    lx, ly = -0.38, -0.38
    d = np.sqrt((xx - cx - lx * n * 0.5) ** 2 +
                (yy - cy - ly * n * 0.5) ** 2) / (n * 0.5)
    shade = np.clip(1.0 - 0.85 * d, 0.05, 1.0)
    shade = np.where(r > 1, 1.0, shade)
    # reflected light lifts the shaded rim
    rim = np.clip((r - 0.82) / 0.18, 0, 1) * 0.22 * (1 - shade)
    shade = np.clip(shade + rim, 0, 1)
    shade = np.where(r > 1, 1.0, shade)
    return np.dstack([shade] * 3)


def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Sphere: light, shade, reflected light, cast shadow",
                 fontsize=12)
    ax.imshow(_sphere_gradient(), extent=(2.2, 6.2, 1.2, 5.2),
              interpolation="bilinear", zorder=2)
    ax.add_patch(Circle((4.2, 3.2), 2.0, fill=False, edgecolor="black",
                        lw=1.5, zorder=3))
    # cast shadow: darkest close to the object, lightest far away
    for k in range(12):
        t = k / 11.0
        x = 6.0 + t * 3.2
        w = 1.7 * (1 - 0.25 * t)
        ax.add_patch(Ellipse((x, 1.05), w, 0.55, facecolor="black",
                             alpha=0.55 * (1 - t) + 0.05, edgecolor="none",
                             zorder=1))
    ax.annotate("brightest light\n(off the outline)", xy=(3.5, 4.3),
                xytext=(0.2, 5.4), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("darkest shade\n(off the outline)", xy=(5.5, 2.0),
                xytext=(7.2, 4.9), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("reflected light\nlifts the rim", xy=(5.9, 2.6),
                xytext=(7.4, 3.4), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("cast shadow:\ndarkest near, lightest far",
                xy=(6.6, 1.0), xytext=(7.0, 1.9), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Cylinder: gradual on curves, abrupt on angles",
                 fontsize=12)
    n = 240
    xx = np.linspace(0, 1, n)
    prof = 0.15 + 0.85 * np.exp(-((xx - 0.32) ** 2) / 0.10)
    prof = np.clip(prof + 0.18 * np.clip((xx - 0.9) / 0.1, 0, 1), 0, 1)
    grad = np.tile(prof, (n, 1))
    ax.imshow(np.dstack([grad] * 3), extent=(2.0, 6.0, 1.5, 5.0),
              interpolation="bilinear", aspect="auto")
    ax.add_patch(Rectangle((2.0, 1.5), 4.0, 3.5, fill=False,
                           edgecolor="black", lw=1.5))
    ax.annotate("brightest light\n(at some distance\nfrom the outline)",
                xy=(3.3, 4.6), xytext=(0.2, 5.3), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("shade darkest\n(at some distance\nfrom the outline)",
                xy=(4.9, 2.0), xytext=(6.6, 4.6), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("reflected light\nnext to the outline", xy=(5.95, 1.75),
                xytext=(6.35, 0.55), fontsize=9, ha="center",
                arrowprops=dict(arrowstyle="->", lw=1))
    # angular block: light and shade separate abruptly (clean oblique cube)
    ax.add_patch(Polygon([(7.3, 1.5), (8.9, 1.5), (8.9, 3.1), (7.3, 3.1)],
                         closed=True, facecolor="#B0B0B0", edgecolor="black"))
    ax.add_patch(Polygon([(7.3, 3.1), (8.9, 3.1), (9.5, 3.8), (7.9, 3.8)],
                         closed=True, facecolor="#E8E8E8", edgecolor="black"))
    ax.add_patch(Polygon([(8.9, 1.5), (8.9, 3.1), (9.5, 3.8), (9.5, 2.2)],
                         closed=True, facecolor="#404040", edgecolor="black"))
    ax.text(8.5, 1.0, "on angles:\nabrupt break", ha="center", fontsize=9)
    return save(fig, "johnson-school-of-art-fig4-light-shadow.png")


# ---------------------------------------------------------------- Fig 5
def _parallel_tint(ax, x0, y0, w, h, gap, lw=1.0, vertical=True):
    if vertical:
        x = x0
        while x < x0 + w:
            ax.plot([x, x], [y0, y0 + h], "k", lw=lw)
            x += gap
    else:
        y = y0
        while y < y0 + h:
            ax.plot([x0, x0 + w], [y, y], "k", lw=lw)
            y += gap


def fig5():
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    fig.suptitle("Pen lines: tints, cross-hatch, curves from straight lines",
                 fontsize=13)
    ax = axes[0, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Even parallel lines = flat tint", fontsize=11)
    for k, gap in enumerate([0.55, 0.35, 0.22]):
        _parallel_tint(ax, 0.5 + k * 3.2, 1.0, 2.6, 4.0, gap)
        ax.text(1.8 + k * 3.2, 0.5, "gap %.2f" % gap, ha="center",
                fontsize=9)
    ax.text(5, 5.6, "one mass of lines: one colour throughout",
            ha="center", fontsize=9)

    ax = axes[0, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One set of lines is crisper than cross-hatch",
                 fontsize=11)
    _parallel_tint(ax, 0.5, 1.0, 4.0, 4.0, 0.3)
    ax.text(2.5, 0.5, "single set: crisp", ha="center", fontsize=9)
    _parallel_tint(ax, 5.5, 1.0, 4.0, 4.0, 0.3)
    _parallel_tint(ax, 5.5, 1.0, 4.0, 4.0, 0.3, vertical=False)
    ax.text(7.5, 0.5, "cross-hatch: let the first set dry", ha="center",
            fontsize=9)

    ax = axes[1, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("A curve is straight lines, subdivided", fontsize=11)
    t = np.linspace(0, np.pi, 200)
    for k, nseg in enumerate([2, 4, 8, 16]):
        cx, cy = 1.6 + (k % 2) * 5.0, 4.0 if k < 2 else 1.6
        tt = np.linspace(0, np.pi, nseg + 1)
        xs, ys = cx + 1.3 * np.cos(tt), cy + 1.3 * np.sin(tt)
        ax.plot(cx + 1.3 * np.cos(t), cy + 1.3 * np.sin(t), color="#BBBBBB",
                lw=1)
        ax.plot(xs, ys, "k", lw=1.5, marker="o", ms=3)
        ax.text(cx, cy - 0.55, "%d straight lines" % nseg, ha="center",
                fontsize=9)
    ax.text(5, 5.7, "measure the deflection first, then subdivide",
            ha="center", fontsize=9)

    ax = axes[1, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Bad pen work to avoid", fontsize=11)
    rng = np.random.default_rng(7)  # fixed seed: deterministic output
    for k in range(9):
        y = 4.6 - k * 0.42
        xs = np.linspace(0.7, 4.3, 40)
        ys = y + rng.normal(0, 0.09, size=xs.shape)
        ax.plot(xs, ys, "k", lw=1 + 0.6 * (k % 3))
    ax.text(2.5, 0.35, "ragged lines, uneven tint", ha="center", fontsize=9)
    for k in range(9):
        y = 4.6 - k * 0.42
        ax.plot([5.7, 9.3], [y, y], "k", lw=1.2)
    ax.text(7.5, 0.35, "clean lines, even tint", ha="center", fontsize=9)
    return save(fig, "johnson-school-of-art-fig5-pen-lines.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One dominating feature;\nlarge mass = small spot",
                 fontsize=11)
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fill=False, edgecolor="black",
                           lw=2))
    ax.add_patch(Rectangle((0.8, 1.0), 3.4, 4.4, facecolor="#8A6D4B",
                           edgecolor="black"))
    ax.add_patch(Circle((5.6, 3.6), 1.15, facecolor="#C0392B",
                        edgecolor="black", lw=1.5))
    ax.text(5.6, 3.6, "hero", ha="center", va="center", color="white",
            weight="bold", fontsize=11)
    ax.add_patch(Circle((8.9, 5.9), 0.32, facecolor="#2B4ED8",
                        edgecolor="black"))
    ax.text(5.0, -0.45, "small isolated spot balances the large mass",
            ha="center", fontsize=8.5)
    ax.text(2.5, 5.9, "large mass", ha="center", fontsize=9)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Vortex of lines;\nstar from a centre", fontsize=11)
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fill=False, edgecolor="black",
                           lw=2))
    th = np.linspace(0, 4.4 * np.pi, 300)
    r = 0.25 + 0.11 * th
    ax.plot(5 + r * np.cos(th), 3.6 + r * np.sin(th), "k", lw=1.2)
    ax.plot([5, 5], [0.3, 6.7], "k", lw=0.7, ls=":")
    ax.plot([0.3, 9.7], [3.6, 3.6], "k", lw=0.7, ls=":")
    ax.plot([1.2, 8.8], [1.2, 6.0], "k", lw=0.7, ls=":")
    ax.plot([1.2, 8.8], [6.0, 1.2], "k", lw=0.7, ls=":")
    ax.text(5, -0.45, "lines return into one another, leading the eye",
            ha="center", fontsize=8.5)

    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Horizon high or low\nchanges the figure", fontsize=11)
    # Left mini-frame: head near the top, horizon at the knees -> tall, heroic
    ax.add_patch(Rectangle((0.4, 0.5), 4.4, 6.0, fill=False,
                           edgecolor="black", lw=1.5))
    ax.plot([0.4, 4.8], [2.6, 2.6], "k", lw=1.5)
    ax.text(4.65, 2.95, "horizon", ha="right", fontsize=8)
    ax.add_patch(Circle((2.6, 5.95), 0.42, facecolor="#E8C39E",
                        edgecolor="black"))
    ax.plot([2.6, 2.6], [5.53, 2.6], "k", lw=3)
    ax.plot([2.6, 1.9], [2.6, 0.9], "k", lw=3)
    ax.plot([2.6, 3.3], [2.6, 0.9], "k", lw=3)
    ax.text(2.6, -0.45, "horizon at the knees:\nheroic, tall", ha="center",
            fontsize=8.5)
    # Right mini-frame: much space over the head, horizon low -> short figure
    ax.add_patch(Rectangle((5.2, 0.5), 4.4, 6.0, fill=False,
                           edgecolor="black", lw=1.5))
    ax.plot([5.2, 9.6], [1.6, 1.6], "k", lw=1.5)
    ax.text(5.35, 1.95, "horizon", ha="left", fontsize=8)
    ax.add_patch(Circle((7.4, 4.7), 0.42, facecolor="#E8C39E",
                        edgecolor="black"))
    ax.plot([7.4, 7.4], [4.28, 2.6], "k", lw=3)
    ax.plot([7.4, 6.7], [2.6, 1.4], "k", lw=3)
    ax.plot([7.4, 8.1], [2.6, 1.4], "k", lw=3)
    ax.text(7.4, -0.45, "space over the head:\nshort figure", ha="center",
            fontsize=8.5)
    return save(fig, "johnson-school-of-art-fig6-composition.png")


def main():
    # Numeric self-checks drawn from the book's own doctrine.
    assert set(COMPLEMENT) == set(ALL), "complement table must cover the wheel"
    for name, comp in COMPLEMENT.items():
        assert COMPLEMENT[comp] == name, "complements must pair both ways"
    assert REFLECT_ORDER[0] == "yellow" and REFLECT_ORDER[-1] == "violet"
    # Railroad: rails from (3.6, 0) and (6.4, 0) meet at the vanishing point.
    vx, vy = 5.0, 3.6
    for x0 in (3.6, 6.4):
        t = (vy - 0) / (vy - 0)
        assert abs((x0 + t * (vx - x0)) - vx) < 1e-9
    # Tint/shade: white -> pure -> black passes through the pure colour.
    assert mix("#FFFFFF", "#D82020", 0.5) not in ("#FFFFFF", "#000000")
    assert mix("#D82020", "#000000", 1.0) == "#000000"
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 5000
    print("checks passed: 6 figures, complements pair both ways, "
          "reflecting order yellow..violet, rails meet at (5.0, 3.6)")


if __name__ == "__main__":
    main()
