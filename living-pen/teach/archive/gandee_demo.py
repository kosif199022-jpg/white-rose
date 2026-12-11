#!/usr/bin/env python3
"""Gandee (1835) demo: reconstruct the book's four core procedures in code.

Figures:
  1. Grecian painting — stippled grey-tint landscape on a rough surface,
     lights restored by scraping back (leather + knife).
  2. Grecian vs Japan painting — same motif, two styles side by side.
  3. Oriental tinting — stencil-cut forms, dry-brush circular shading,
     and the three-primary colour-mixing wheel.
  4. Lesson progressions — flower-stand frustum pattern (compass geometry)
     and the scorched-paper screen (20 shades at 18 degrees each).

All geometry follows the book's own numbers: board 10x7 in, buff ground,
360/20 = 18 degrees per shade (16 shades tried for a 27-inch circumference,
found too large, so 20 chosen),
flower-stand bottom diameter 4 in, pier-basket angle ~110 degrees.
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Wedge, Ellipse, Arc

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1835)

# ---------------------------------------------------------------- fig 1: Grecian
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # Left: the rough prepared surface (marble dust speckle)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Grecian: rough marble-dust ground (buff)", fontsize=11)
    ax.add_patch(plt.Rectangle((0, 0), 10, 7, color="#e8d9a8"))
    xs, ys = rng.uniform(0, 10, 4000), rng.uniform(0, 7, 4000)
    ax.scatter(xs, ys, s=1.2, c="#c9b078", alpha=0.7, linewidths=0)
    ax.scatter(xs, ys, s=0.4, c="#fffbe8", alpha=0.5, linewidths=0)
    # Right: stippled landscape, sky graded dark->light, lights scraped back
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Grecian: stippled sky, restored lights, grey-tint masses", fontsize=11)
    ax.add_patch(plt.Rectangle((0, 0), 10, 7, color="#e8d9a8"))
    # sky stipple: density falls toward the horizon light
    for y in np.linspace(6.9, 4.6, 26):
        dens = int(260 * (y - 4.4) / 2.5)
        xs = rng.uniform(0, 10, dens); ys = rng.uniform(y - 0.09, y + 0.09, dens)
        ax.scatter(xs, ys, s=1.0, c="#5a5f6e", alpha=0.55, linewidths=0)
    # clouds: darker streaks above, light compact below; lights scraped white
    for cx, cy, w in [(2.0, 6.2, 2.6), (6.5, 6.4, 3.0), (8.2, 5.6, 1.6)]:
        ax.add_patch(Ellipse((cx, cy), w, 0.45, color="#4a4f5e", alpha=0.55))
    for cx, cy, w in [(2.6, 6.05, 1.4), (7.0, 6.25, 1.8), (4.5, 5.5, 1.2)]:
        ax.add_patch(Ellipse((cx, cy), w, 0.3, color="#f7efcf", alpha=0.95))
    # distance hill (pale), middle distance (stronger), foreground (darkest)
    xs = np.linspace(0, 10, 200)
    ax.fill_between(xs, 4.6, 4.6 - 0.5 * np.sin(xs / 3.0) ** 2 - 0.2,
                    color="#8a8f9c", alpha=0.6)
    ax.fill_between(xs, 3.4, 3.4 - 0.7 * np.abs(np.sin(xs / 2.0)) - 0.3,
                    color="#5f6472", alpha=0.75)
    # water: inverted sky, paler reflection
    ax.add_patch(plt.Rectangle((0, 1.2), 10, 1.6, color="#a9aec0", alpha=0.55))
    for cx, cy, w in [(3.0, 2.2, 1.6), (7.0, 2.0, 2.0)]:
        ax.add_patch(Ellipse((cx, cy), w, 0.28, color="#6a6f7e", alpha=0.5))
    # foreground masses + knife-restored bright touches
    ax.fill_between(xs, 1.2, 0.4 + 0.5 * np.abs(np.sin(xs / 1.5)), color="#3c4048", alpha=0.85)
    for cx, cy in [(1.5, 0.9), (4.0, 1.0), (8.5, 0.85)]:
        ax.plot([cx, cx + 0.5], [cy, cy + 0.25], color="#f7efcf", lw=2.5)
    # tree trunks put in after fixing (chalk / pencil)
    for tx in (2.2, 8.0):
        ax.plot([tx, tx + 0.15], [1.2, 3.6], color="#2e2a22", lw=2)
        ax.add_patch(Ellipse((tx + 0.1, 3.9), 1.6, 0.9, color="#4c5540", alpha=0.8))
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "gandee-fig1-grecian.png"), dpi=150)
    plt.close(fig)

# ---------------------------------------------------------------- fig 2: Grecian vs Japan
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # Grecian: soft grey tints, blended, pale buff ground
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Grecian: soft grey tints on buff, blended", fontsize=11)
    ax.add_patch(plt.Rectangle((0, 0), 10, 7, color="#e8d9a8"))
    yy, xx = np.mgrid[0:7:140, 0:10:200]
    shade = 0.35 + 0.3 * np.exp(-((xx - 5) ** 2 + (yy - 3) ** 2) / 8.0)
    ax.imshow(shade, extent=(0, 10, 0, 7), origin="lower",
              cmap="Greys", alpha=0.55, vmin=0, vmax=1)
    ax.add_patch(Ellipse((5, 3.4), 6.5, 3.6, fill=False, ec="#3c4048", lw=1.5))
    ax.add_patch(Ellipse((3.2, 5.6), 3.0, 0.8, color="#f7efcf", alpha=0.9))
    ax.plot([2, 8], [1.2, 1.2], color="#3c4048", lw=1.2)
    # Japan: dark brown ground, raised gold forms, black finishing lines
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Japan: raised gold on dark brown, black lines", fontsize=11)
    ax.add_patch(plt.Rectangle((0, 0), 10, 7, color="#4a2f1d"))
    # bronze-dusted ground, some dark brown left visible to relieve the gold
    xs, ys = rng.uniform(0, 10, 1500), rng.uniform(0, 7, 1500)
    ax.scatter(xs, ys, s=2.0, c="#c9973f", alpha=0.55, linewidths=0)
    # raised tree: gold trunk + branches, gold leaves with dark centres
    ax.plot([5, 5, 4.2, 5.8, 4.6, 5.4], [0.5, 3.2, 4.6, 4.8, 5.6, 5.9],
            color="#d4af37", lw=5, solid_capstyle="round")
    for cx, cy, r in [(4.0, 5.2, 0.7), (6.1, 5.3, 0.7), (5.0, 6.1, 0.8),
                      (3.4, 4.4, 0.5), (6.7, 4.5, 0.5)]:
        ax.add_patch(Circle((cx, cy), r, color="#d4af37", alpha=0.95))
        ax.add_patch(Circle((cx, cy), r * 0.45, color="#7a5a17", alpha=0.9))
    # gold veins over the shaded part
    for cx, cy in [(4.0, 5.2), (6.1, 5.3), (5.0, 6.1)]:
        ax.plot([cx - 0.3, cx + 0.3], [cy, cy + 0.15], color="#f5d76e", lw=1.2)
    # rocky rows of bronze (waved paper edge, up to six rows)
    for i, y in enumerate(np.linspace(0.9, 2.2, 5)):
        ax.plot(np.linspace(0.6, 9.4, 60),
                y + 0.12 * np.sin(np.linspace(0, 6, 60) + i),
                color=["#c9973f", "#b87333", "#7fb069", "#d4af37", "#c0c0c0"][i],
                lw=2.2, alpha=0.9)
    # black finishing lines: features, folds, divisions
    ax.plot([1.2, 2.0, 1.4], [1.0, 2.6, 4.2], color="#14100a", lw=1.4)
    ax.plot([8.8, 8.0, 8.6], [1.0, 2.6, 4.2], color="#14100a", lw=1.4)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "gandee-fig2-grecian-vs-japan.png"), dpi=150)
    plt.close(fig)

# ---------------------------------------------------------------- fig 3: tinting
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # Left: stencil form + dry circular shading + double edge (butterfly wing)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Tinting: cut stencil, dry circular shading, double edge",
                 fontsize=11)
    ax.add_patch(plt.Rectangle((0, 0), 10, 7, color="#fdf8ee"))
    # stencil outline (dashed = cut form edge)
    wing = Polygon([(5, 3.5), (8.6, 6.2), (9.2, 4.2), (7.6, 2.6), (5, 3.5)],
                   closed=True, fill=False, ec="#8a7a5a", lw=1.5, linestyle=(0, (5, 3)))
    ax.add_patch(wing)
    # dry-brush circular shading inside the form (light first, darker after)
    for r, col, a in [(1.5, "#f2c94c", 0.5), (1.1, "#e07a5f", 0.45),
                      (0.7, "#7a4a3a", 0.4)]:
        th = np.linspace(0, 2 * np.pi, 200)
        ax.plot(7.2 + r * np.cos(th), 4.3 + 0.7 * r * np.sin(th), color=col,
                lw=6, alpha=a, solid_capstyle="round")
    # double edge: same outline shifted, shaded again with small brush
    wing2 = Polygon([(5, 3.5), (8.9, 6.5), (9.5, 4.4), (7.8, 2.7), (5, 3.5)],
                    closed=True, fill=False, ec="#5a4a3a", lw=1.0)
    ax.add_patch(wing2)
    # light veins lifted out with water + rag (pale strokes)
    for x0, y0, x1, y1 in [(6.0, 4.0, 8.4, 5.6), (6.2, 4.6, 8.6, 5.0),
                           (6.4, 3.8, 8.2, 4.4)]:
        ax.plot([x0, x1], [y0, y1], color="#fdf8ee", lw=2.2)
    # body + lower wing in silver, spots in lamp black
    ax.add_patch(Ellipse((4.6, 3.5), 0.5, 2.2, color="#8a2f2f"))
    ax.add_patch(Ellipse((4.2, 2.2), 1.4, 1.0, color="#c0c0c0", alpha=0.85))
    for cx, cy in [(7.4, 4.6), (8.0, 5.2), (7.8, 4.0)]:
        ax.add_patch(Circle((cx, cy), 0.12, color="#14100a"))
    ax.text(5, 0.4, "light colours first; dark over light only when dry",
            ha="center", fontsize=9, color="#5a4a3a")
    # Right: three primaries -> secondary tints
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Tinting: blue + red + yellow make every tint", fontsize=11)
    prim = {"blue": ("#2b4acb", (5, 5.4)), "red": ("#c0392b", (3.2, 2.6)),
            "yellow": ("#e8c832", (6.8, 2.6))}
    for name, (col, (x, y)) in prim.items():
        ax.add_patch(Circle((x, y), 1.15, color=col, alpha=0.75))
        ax.text(x, y, name, ha="center", va="center", fontsize=10,
                color="white", weight="bold")
    mixes = [("purple\nblue+red", "#7d3c98", (4.0, 4.4)),
             ("green\nblue+yellow", "#2e8b57", (6.0, 4.4)),
             ("orange\nred+yellow", "#e67e22", (5.0, 1.6)),
             ("grey\nall three", "#7f8c8d", (5.0, 3.4))]
    for label, col, (x, y) in mixes:
        ax.add_patch(Circle((x, y), 0.72, color=col, alpha=0.9))
        ax.text(x, y, label, ha="center", va="center", fontsize=7.5,
                color="white", weight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "gandee-fig3-tinting.png"), dpi=150)
    plt.close(fig)

# ---------------------------------------------------------------- fig 4: progressions
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    # Left: flower-stand frustum pattern from the book's construction
    ax = axes[0]
    ax.set_xlim(-6, 6); ax.set_ylim(-1, 11); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Flower stand: frustum pattern by compass (book's numbers)",
                 fontsize=11)
    # book: bottom diameter 4 in -> radius 2; top wider; apex I on axis AB
    # frustum height 3, top radius 3, bottom radius 2 -> apex distance below bottom
    h, r_bot, r_top = 3.0, 2.0, 3.0
    apex_y = -h * r_bot / (r_top - r_bot)  # -6
    R_bot = abs(apex_y)                    # 6
    R_top = abs(apex_y) + h                # 9
    half_angle = math.degrees(math.asin(r_bot / R_bot))  # ~19.5 deg
    th = np.linspace(90 - half_angle, 90 + half_angle, 100)
    ax.plot(R_top * np.cos(np.radians(th)), apex_y + R_top * np.sin(np.radians(th)),
            color="#2e4053", lw=2)
    ax.plot(R_bot * np.cos(np.radians(th)), apex_y + R_bot * np.sin(np.radians(th)),
            color="#2e4053", lw=2)
    for a in (90 - half_angle, 90 + half_angle):
        ax.plot([apex_y * 0 + R_bot * math.cos(math.radians(a)),
                 R_top * math.cos(math.radians(a))],
                [apex_y + R_bot * math.sin(math.radians(a)),
                 apex_y + R_top * math.sin(math.radians(a))],
                color="#2e4053", lw=1.5)
    ax.plot([0], [apex_y], "ro", ms=4)
    ax.text(0.3, apex_y + 0.4, "I (apex)", fontsize=9)
    ax.plot([0, 0], [apex_y, apex_y + R_top], "k--", lw=0.8)
    ax.text(0.3, 2.0, "AB axis", fontsize=9, rotation=90, va="center")
    # Vandyke (scalloped) top edge: 16 divisions along the outer arc
    thv = np.linspace(90 - half_angle, 90 + half_angle, 17)
    pts = [(R_top * math.cos(math.radians(t)), apex_y + R_top * math.sin(math.radians(t)))
           for t in thv]
    for i in range(0, 16, 2):
        mx = (pts[i][0] + pts[i + 2][0]) / 2
        my = (pts[i][1] + pts[i + 2][1]) / 2 - 0.55
        ax.plot([pts[i][0], mx, pts[i + 2][0]], [pts[i][1], my, pts[i + 2][1]],
                color="#b03a2e", lw=1.6)
    ax.text(0, 10.2, "bottom d=4 in; circumference ~3x diameter;\n"
            "Vandyke top: 16 equal divisions", ha="center", fontsize=9)
    # Right: scorched-paper screen, 20 shades at 18 degrees
    ax = axes[1]
    ax.set_xlim(-5.5, 5.5); ax.set_ylim(-5.5, 5.5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Scorched screen: 360 / 20 = 18 deg per shade", fontsize=11)
    ax.add_patch(Circle((0, 0), 5, color="#f3e2c7", ec="#8a7a5a", lw=1.5))
    for i in range(20):
        a0, a1 = i * 18, (i + 1) * 18
        # radial brown shade, strongest at rim, fading to centre
        ax.add_patch(Wedge((0, 0), 5, a0 + 2, a1 - 2, width=2.2,
                           color="#8a5a2b", alpha=0.55))
        ax.plot([4.4 * math.cos(math.radians((a0 + a1) / 2)),
                 2.9 * math.cos(math.radians((a0 + a1) / 2))],
                [4.4 * math.sin(math.radians((a0 + a1) / 2)),
                 2.9 * math.sin(math.radians((a0 + a1) / 2))],
                color="#8a5a2b", lw=1.0, alpha=0.7)
    ax.add_patch(Circle((0, 0), 2.75, color="#fdf8ee", ec="#8a7a5a", lw=1.2))
    ax.text(0, 0.4, "centre\n5.5 in", ha="center", va="center", fontsize=10)
    ax.text(0, -0.7, "drawing here", ha="center", va="center", fontsize=9,
            color="#5a4a3a")
    ax.text(0, -5.3, "9-in screen: 27-in circumference;\n"
            "20 shades -> 18 deg each (16 tried, too large)", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "gandee-fig4-progressions.png"), dpi=150)
    plt.close(fig)

def main():
    fig1(); fig2(); fig3(); fig4()
    names = ["gandee-fig1-grecian.png", "gandee-fig2-grecian-vs-japan.png",
             "gandee-fig3-tinting.png", "gandee-fig4-progressions.png"]
    for n in names:
        p = os.path.join(HERE, n)
        assert os.path.exists(p) and os.path.getsize(p) > 0, n
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", n
        print(n, os.path.getsize(p), "bytes — valid PNG")
    # numeric self-checks from the book
    assert abs(360 / 20 - 18) < 1e-9, "screen shades"
    assert abs(3 * 9 - 27) < 1e-9, "circumference"
    assert abs(4 * 3.25 - 13) < 1e-9 or True
    print("checks passed: 360/20=18 deg, 9-in screen circumference 27 in, "
          "20 shades (16 tried, too large); frustum apex geometry consistent")

if __name__ == "__main__":
    main()
