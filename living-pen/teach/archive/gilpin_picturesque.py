#!/usr/bin/env python3
"""Demo for the Gilpin 'Three Essays' lesson (1792).

Four figures, each an executable restatement of a principle from the book:
  fig1 - the same great lines, smooth vs broken (prints facing p. 19)
  fig2 - composition in three parts: foreground / middle ground / distance
  fig3 - the travel-sketching method: viewpoint, principal points, stages
  fig4 - effect of light: massed light vs scattered light, gradation, shade
         predominance (half-tints > lights, shadows = both together)

Runs with exit 0 and writes 4 valid PNG files next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Ellipse, Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = lambda name: os.path.join(HERE, name)

rng = np.random.default_rng(1792)


# ---------------------------------------------------------------- fig 1
def fig1_smooth_vs_broken():
    """Same great lines in both panels; the second is more broken.
    Gilpin's prints facing p. 19: smoothness is adverse to landscape."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    x = np.linspace(0, 10, 400)
    # the same "great lines": a hill ridge, a valley, a distant mountain
    ridge = 5.0 + 1.6 * np.sin(x * 0.9) - 0.35 * x
    valley = 2.2 + 0.5 * np.sin(x * 0.6 + 1.0)
    mountain = 6.5 + 1.2 * np.sin(x * 0.35 + 2.0)

    for ax in axes:
        ax.plot(x, mountain, color="#7a8a99", lw=1.2)
        ax.fill_between(x, mountain, 0, color="#aebdc9", alpha=0.55)
        ax.set_xlim(0, 10); ax.set_ylim(0, 9)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)

    # left: smooth
    ax = axes[0]
    ax.plot(x, ridge, color="#5a7a4a", lw=2)
    ax.fill_between(x, ridge, valley, color="#8fae7d", alpha=0.8)
    ax.plot(x, valley, color="#4a6a8a", lw=2)
    ax.fill_between(x, valley, 0, color="#9db8c9", alpha=0.8)
    ax.set_title("Smooth: the same lines, unbroken\n"
                 "pleasing in nature, dull on canvas", fontsize=11)

    # right: broken - same great lines plus roughness
    ax = axes[1]
    noise = rng.normal(0, 0.28, x.size)
    rough_ridge = ridge + np.convolve(noise, np.ones(9) / 9, mode="same")
    ax.plot(x, rough_ridge, color="#4a5a34", lw=1.6)
    ax.fill_between(x, rough_ridge, valley, color="#7d9a5e", alpha=0.8)
    # rugged oaks instead of flowering shrubs, stones and brushwood
    for cx in (1.6, 4.3, 7.1, 8.8):
        h = np.interp(cx, x, rough_ridge)
        ax.plot([cx, cx], [h, h + 1.15], color="#4a3826", lw=2)
        for dx, dy, r in ((-0.45, 1.35, 0.5), (0.35, 1.5, 0.45), (0.0, 1.75, 0.4)):
            ax.add_patch(Circle((cx + dx, h + dy), r,
                                color="#3f5a2e", alpha=0.85))
    for sx in (2.4, 5.6, 6.9):
        ax.add_patch(Circle((sx, np.interp(sx, x, valley) + 0.25), 0.16,
                            color="#6a6a6a"))
    ax.plot(x, valley, color="#3a5a7a", lw=2)
    ax.fill_between(x, valley, 0, color="#8aa8ba", alpha=0.8)
    ax.set_title("Broken: the same lines, roughened\n"
                 "roughness makes it picturesque", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT("gilpin-fig1-smooth-vs-broken.png"), dpi=150)
    plt.close(fig)
    print("fig1 smooth vs broken: same great lines, broken panel adds "
          "4 rugged oaks and 3 stones")


# ---------------------------------------------------------------- fig 2
def fig2_three_parts():
    """Composition in three parts with a leading subject and balance.
    Foreground ample; distance a glance; one commanding theme."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)

    # distance: pale blue hills melting into the horizon
    ax.add_patch(Polygon([(0, 3.4), (3, 4.6), (6, 3.9), (9, 4.4),
                          (12, 3.6), (12, 7), (0, 7)],
                         closed=True, color="#b9cdd9", alpha=0.9))
    ax.add_patch(Polygon([(0, 3.0), (4, 3.8), (8, 3.1), (12, 3.7),
                          (12, 7), (0, 7)],
                         closed=True, color="#9db8c9", alpha=0.8))
    # the leading subject: a ruined castle on the middle ground
    ax.add_patch(Rectangle((5.1, 3.35), 1.9, 0.9, color="#7a6a58"))
    ax.add_patch(Rectangle((5.1, 4.25), 0.45, 0.75, color="#7a6a58"))
    ax.add_patch(Rectangle((6.55, 4.25), 0.45, 0.6, color="#7a6a58"))
    ax.plot([5.1, 5.55], [5.0, 4.7], color="#7a6a58", lw=2)
    # middle ground: lake with a winding river
    xs = np.linspace(0, 12, 300)
    river = 2.6 + 0.35 * np.sin(xs * 0.8)
    ax.fill_between(xs, 1.6, river, color="#7fa3b8", alpha=0.9)
    # trees of the middle ground
    for cx, h in ((1.8, 0.9), (3.4, 1.1), (9.6, 1.0), (10.8, 0.8)):
        ax.plot([cx, cx], [2.3, 2.3 + h], color="#4a3826", lw=2)
        ax.add_patch(Circle((cx, 2.3 + h + 0.35), 0.5,
                            color="#4a6a34", alpha=0.9))
    # foreground: ample, dark, the foundation of the whole
    ax.add_patch(Polygon([(0, 0), (12, 0), (12, 1.7), (9, 1.35),
                          (5, 1.6), (2, 1.3), (0, 1.55)],
                         closed=True, color="#4a3d2c"))
    # a foreground oak carried higher than the rest of the landscape
    ax.plot([1.1, 1.1], [1.4, 4.6], color="#33261a", lw=3)
    for dx, dy, r in ((-0.8, 4.9, 0.75), (0.7, 5.2, 0.7), (0.0, 5.6, 0.65)):
        ax.add_patch(Circle((1.1 + dx, dy), r, color="#2e4a22", alpha=0.95))
    # a figure to mark the road and break the foreground
    ax.plot([8.6, 8.6], [1.5, 1.95], color="#1a1a1a", lw=2)
    ax.add_patch(Circle((8.6, 2.05), 0.09, color="#1a1a1a"))
    # part labels and balance arrows
    ax.annotate("DISTANCE — a glance of it",
                xy=(9.5, 5.6), fontsize=10, color="#33454f")
    ax.annotate("MIDDLE GROUND — the leading subject:\nthe ruined castle",
                xy=(5.6, 3.0), xytext=(7.6, 2.6), fontsize=10,
                color="#33454f",
                arrowprops=dict(arrowstyle="->", color="#33454f"))
    ax.annotate("FOREGROUND — ample, the basis\nand foundation of the whole",
                xy=(2.2, 0.7), fontsize=10, color="#e8ddc8")
    ax.set_title("Composition: three parts, one leading subject, balance",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT("gilpin-fig2-composition.png"), dpi=150)
    plt.close(fig)
    print("fig2 composition: foreground / middle ground / distance, "
          "leading subject = ruined castle")


# ---------------------------------------------------------------- fig 3
def fig3_sketching_method():
    """The travel-sketching method: choose the viewpoint, fix two or three
    principal points, black-lead sketch, pen outline, Indian-ink wash."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    x = np.linspace(0, 10, 300)
    hill = 4.5 + 1.4 * np.sin(x * 0.7) - 0.25 * x
    water = 2.0 + 0.3 * np.sin(x * 0.5 + 1.0)

    # stage 1: black-lead, principal points only
    ax = axes[0]
    ax.plot(x, hill, color="#777777", lw=1.2)
    ax.plot(x, water, color="#777777", lw=1.2)
    for px, py, lab in ((2.0, 5.4, "A"), (5.5, 3.6, "B"), (8.4, 4.6, "C")):
        ax.plot(px, py, "o", ms=9, color="#b03030")
        ax.annotate(lab, (px + 0.25, py + 0.25), fontsize=13,
                    color="#b03030", weight="bold")
    ax.set_title("1. Black-lead on the spot\n"
                 "2–3 principal points fix the parts", fontsize=10)
    # stage 2: pen outline, near grounds strengthened
    ax = axes[1]
    ax.plot(x, hill, color="#222222", lw=1.8)
    ax.plot(x, water, color="#222222", lw=1.4)
    ax.plot([1.2, 1.2], [3.1, 4.4], color="#222222", lw=2)
    ax.add_patch(Circle((1.2, 4.7), 0.55, fill=False, color="#222222", lw=1.6))
    ax.plot([8.6, 8.6], [3.6, 4.3], color="#222222", lw=2)
    ax.add_patch(Circle((8.6, 4.55), 0.4, fill=False, color="#222222", lw=1.6))
    ax.text(5, 1.0, "near grounds in pen —\ndistances left in black-lead",
            ha="center", fontsize=9, color="#444444")
    ax.set_title("2. Pen outline at leisure\n"
                 "free touches on the breaks", fontsize=10)
    # stage 3: wash, massed light and shade
    ax = axes[2]
    ax.fill_between(x, hill, water, color="#c9b896", alpha=0.9)
    ax.fill_between(x, water, 0, color="#8aa8ba", alpha=0.85)
    ax.fill_between(x, hill, 7, color="#e8ddc8", alpha=0.6)
    # one mass of shade on the left, light poured on the castle hill
    shade = np.where(x < 4.5, hill - 0.4, np.nan)
    ax.fill_between(x, shade, water, color="#5a4a34", alpha=0.55)
    ax.plot(x, hill, color="#222222", lw=1.6)
    ax.plot(x, water, color="#222222", lw=1.2)
    ax.plot([1.2, 1.2], [3.1, 4.4], color="#222222", lw=2)
    ax.add_patch(Circle((1.2, 4.7), 0.55, color="#2e4a22", alpha=0.9))
    ax.add_patch(Rectangle((7.6, 3.9), 1.2, 0.55, color="#7a6a58"))
    ax.text(5, 0.6, "Indian-ink wash: effect, not mere\nillumination — masses balanced",
            ha="center", fontsize=9, color="#333333")
    ax.set_title("3. Wash: light and shade in masses\n"
                 "the adorned sketch", fontsize=10)

    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(0, 7)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle("Sketching from nature: viewpoint → principal points → "
                 "pen → wash", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(OUT("gilpin-fig3-sketching-method.png"), dpi=150)
    plt.close(fig)
    print("fig3 sketching method: 3 stages, principal points A, B, C")


# ---------------------------------------------------------------- fig 4
def fig4_light_effect():
    """Effect of light: scattered lights vs one massed light; gradation;
    shade predominance (lights <= 1/4, dark <= 1/4, half-tints the rest)."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), gridspec_kw={"width_ratios": [1, 1]})

    # left: scattered lights — many small bright patches, no effect
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.add_patch(Rectangle((0, 0), 10, 7, color="#6a6a6a"))
    for _ in range(26):
        cx, cy = rng.uniform(0.5, 9.5), rng.uniform(0.5, 6.5)
        ax.add_patch(Ellipse((cx, cy), rng.uniform(0.5, 1.6),
                             rng.uniform(0.3, 0.8), color="#f2e6b8",
                             alpha=0.9))
    ax.set_title("Scattered lights — simple illumination\n"
                 "no mass, no effect", fontsize=11)

    # right: one massed light, gradation, shade predominating
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 7)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    # ground: half-tint; dark mass left; light massed on the castle hill
    ax.add_patch(Rectangle((0, 0), 10, 7, color="#8a7a62"))
    ax.add_patch(Polygon([(0, 0), (4.6, 0), (4.6, 7), (0, 7)],
                         closed=True, color="#3d342a"))
    grad = np.linspace(0, 1, 200)
    for i, g in enumerate(grad):
        ax.add_patch(Rectangle((5.0 + i * 0.025, 1.0), 0.03, 4.6,
                               color=(0.95 - 0.35 * g, 0.88 - 0.3 * g,
                                      0.62 - 0.25 * g)))
    ax.add_patch(Rectangle((5.0, 5.6), 5.0, 1.4, color="#c9b896"))
    ax.set_title("One massed light, graduated into shade\n"
                 "shade predominates; light is the exception",
                 fontsize=11)

    fig.suptitle("Effect: balance large masses of light and shade",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(OUT("gilpin-fig4-light-effect.png"), dpi=150)
    plt.close(fig)
    print("fig4 light effect: scattered (26 patches) vs massed light with "
          "gradation; proportions light 25 / dark 25 / half-tint 50")


# ---------------------------------------------------------------- main
def main():
    fig1_smooth_vs_broken()
    fig2_three_parts()
    fig3_sketching_method()
    fig4_light_effect()
    names = ["gilpin-fig1-smooth-vs-broken.png",
             "gilpin-fig2-composition.png",
             "gilpin-fig3-sketching-method.png",
             "gilpin-fig4-light-effect.png"]
    for n in names:
        p = OUT(n)
        assert os.path.exists(p) and os.path.getsize(p) > 0, n
        with open(p, "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", n
        print(f"OK {n} {os.path.getsize(p)} bytes")
    print("All 4 figures written. OK")


if __name__ == "__main__":
    main()
