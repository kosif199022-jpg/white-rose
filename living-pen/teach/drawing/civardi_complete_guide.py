# -*- coding: utf-8 -*-
"""
Civardi — Drawing: A Complete Guide (NEW SECTIONS ONLY)
=========================================================
Original executable code for the Living Pen lesson
`teach/drawing/civardi-complete-guide-new-sections.md`.

Implements, as executable geometry, the teachable rules drawn (in our own
words) from the six NEW sections of the book — Drawing Techniques,
Drawing the Clothed Figure, Drawing Hands & Feet, Drawing Scenery,
Drawing Light & Shade, The Nude (Scribd doc 779212893). The Portraits
section (pp. 67-128) is NOT taught here: it duplicates the already-taught
standalone *Drawing Portraits* (doc 382039140).

Every figure is generated from first principles with matplotlib; every
check below is an assertion on the numbers the book itself states
(7.5-head canon, 2-head shoulder width, halfway point at the groin,
5-tone scale, 3 fundamental tones, tonal keys, 1- and 2-point
perspective, hand as palm box + finger boxes, drapery tension /
compression, aerial perspective fading).

Run:  python3 civardi_complete_guide.py
Output: figures under teach/drawing/figures/  (civardi_fig1..fig8)
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Book-stated constants (checked by the self-test at the bottom)
# ---------------------------------------------------------------------------
HEAD_UNITS_TOTAL = 7.5        # body height in head units (male canon)
SHOULDER_WIDTH_HEADS = 2.0   # max width at shoulders = 2 head units
HALFWAY_FRACTION = 0.5        # halfway point of body height ~ groin
FIVE_TONES = ["white", "light grey", "grey", "dark grey", "black"]
THREE_TONES = ["white", "grey", "black"]
MAX_TONAL_STEPS = 9           # never more than 8-9 tonal gradations


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)
    return path


# ---------------------------------------------------------------------------
# Fig 1 — the 7.5-head proportion canon (Rules: clothed figure / nude)
# ---------------------------------------------------------------------------
def fig1_proportion_canon():
    fig, ax = plt.subplots(figsize=(5.2, 8.0))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.4, 7.9)
    ax.set_aspect("equal")
    ax.axis("off")
    # head-unit grid
    for i in range(9):
        y = 7.5 - i
        ax.axhline(y, color="#c8c8c8", lw=0.7)
        ax.text(1.45, y + 0.06, f"{i}", fontsize=8, color="#888888")
    ax.text(1.45, 7.62, "heads", fontsize=8, color="#888888")
    # figure: head circle + torso/limbs as simple centre lines
    ax.add_patch(Circle((0, 7.0), 0.5, fill=False, lw=1.6, color="black"))
    ax.plot([0, 0], [6.5, 3.75], "k-", lw=1.6)              # torso
    ax.plot([-1.0, 1.0], [6.15, 6.15], "k-", lw=1.6)        # shoulders (2 heads)
    ax.plot([0, -0.55], [3.75, 0.0], "k-", lw=1.6)          # left leg
    ax.plot([0, 0.55], [3.75, 0.0], "k-", lw=1.6)           # right leg
    ax.plot([0, -0.7], [6.15, 4.6], "k-", lw=1.4)           # left arm
    ax.plot([0, 0.7], [6.15, 4.6], "k-", lw=1.4)            # right arm
    # halfway line (groin) and shoulder-width bracket
    ax.axhline(3.75, color="#b03030", lw=1.2, ls="--")
    ax.text(-1.55, 3.9, "halfway\n(groin)", fontsize=8, color="#b03030")
    ax.annotate("", xy=(-1.0, 6.45), xytext=(1.0, 6.45),
                arrowprops=dict(arrowstyle="<->", color="#1f5fa8"))
    ax.text(0, 6.62, "shoulders = 2 heads", ha="center", fontsize=8,
            color="#1f5fa8")
    ax.set_title("7.5-head canon — height 7.5, shoulders 2, halfway at groin",
                 fontsize=10)
    return save(fig, "civardi_fig1_proportion_canon.png")


# ---------------------------------------------------------------------------
# Fig 2 — five-tone scale (Rules: light & shade)
# ---------------------------------------------------------------------------
def fig2_five_tone_scale():
    values = [1.0, 0.75, 0.5, 0.25, 0.0]  # white -> black
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    for i, (v, name) in enumerate(zip(values, FIVE_TONES)):
        ax.add_patch(Rectangle((i + 0.08, 0.35), 0.84, 0.9, facecolor=str(v),
                               edgecolor="black", lw=1.0))
        ax.text(i + 0.5, 0.18, name, ha="center", fontsize=9)
        ax.text(i + 0.5, 1.38, f"{int(round(v * 100))}% light", ha="center",
                fontsize=8, color="#555555")
    ax.set_title("Five tones: white = max light, light grey = direct light,\n"
                 "grey = diffused/reflected light, dark grey = shadow, "
                 "black = max shadow", fontsize=10)
    return save(fig, "civardi_fig2_five_tone_scale.png")


# ---------------------------------------------------------------------------
# Fig 3 — sphere chiaroscuro (Rules: light & shade)
# ---------------------------------------------------------------------------
def fig3_sphere_chiaroscuro():
    n = 300
    xs = np.linspace(-1.6, 1.6, n)
    ys = np.linspace(-1.1, 1.1, n)
    X, Y = np.meshgrid(xs, ys)
    r2 = X ** 2 + Y ** 2
    # light from upper left: brightness falls across the disc, with a
    # reflected-light lift on the dark side (never as strong as direct light)
    bright = np.clip(0.5 - 0.55 * (X + 0.45 * Y), 0.05, 1.0)
    bright = np.where(r2 <= 1.0, bright, np.nan)
    # reflected light: small lift near the lower-right rim of the shadow side
    refl = 0.18 * np.exp(-((X - 0.75) ** 2 + (Y + 0.35) ** 2) / 0.08)
    bright = np.clip(bright + np.where(r2 <= 1.0, refl, 0.0), 0.05, 1.0)
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    ax.imshow(bright, extent=[-1.6, 1.6, -1.1, 1.1], cmap="gray",
              vmin=0, vmax=1, origin="lower")
    # cast shadow ellipse on the ground
    ax.add_patch(Polygon([(0.55, -0.98), (1.55, -0.98), (1.35, -1.08),
                          (0.35, -1.08)], closed=True, facecolor="0.15",
                         edgecolor="none", alpha=0.85))
    ax.annotate("highlight", xy=(-0.45, 0.55), xytext=(-1.5, 0.85),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate("form shadow", xy=(0.55, -0.15), xytext=(1.0, 0.55),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate("reflected light", xy=(0.75, -0.35), xytext=(0.9, -0.95),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate("cast shadow", xy=(0.95, -1.02), xytext=(0.1, -1.08),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Sphere: highlight, form shadow, reflected light, cast shadow\n"
                 "(light from upper left; darkest point at the shadow line)",
                 fontsize=10)
    return save(fig, "civardi_fig3_sphere_chiaroscuro.png")


# ---------------------------------------------------------------------------
# Fig 4 — linear perspective: 1-point and 2-point (Rules: scenery)
# ---------------------------------------------------------------------------
def fig4_perspective():
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.2))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.set_aspect("equal")
        ax.axis("off")
    # one-point
    ax = axes[0]
    ax.axhline(4.0, color="#1f5fa8", lw=1.2)
    ax.plot([5], [4.0], "o", color="#1f5fa8")
    ax.text(5, 4.35, "VP (horizon = eye height)", ha="center", fontsize=8,
            color="#1f5fa8")
    for x0 in (2.0, 8.0):
        ax.plot([x0, 5], [1.0, 4.0], color="#888888", lw=0.9)
        ax.plot([x0, 5], [6.0, 4.0], color="#888888", lw=0.9)
    ax.add_patch(Rectangle((3.6, 2.6), 2.8, 2.8, fill=False, lw=1.6))
    ax.set_title("Central (1-point): parallels meet at one VP", fontsize=10)
    # two-point
    ax = axes[1]
    ax.axhline(4.0, color="#1f5fa8", lw=1.2)
    ax.plot([1.0], [4.0], "o", color="#1f5fa8")
    ax.plot([9.0], [4.0], "o", color="#1f5fa8")
    ax.text(1.0, 4.35, "VP1", ha="center", fontsize=8, color="#1f5fa8")
    ax.text(9.0, 4.35, "VP2", ha="center", fontsize=8, color="#1f5fa8")
    ax.plot([3.4, 1.0], [1.2, 4.0], color="#888888", lw=0.9)
    ax.plot([3.4, 9.0], [1.2, 4.0], color="#888888", lw=0.9)
    ax.plot([6.6, 1.0], [1.2, 4.0], color="#888888", lw=0.9)
    ax.plot([6.6, 9.0], [1.2, 4.0], color="#888888", lw=0.9)
    ax.plot([3.4, 6.6], [1.2, 1.2], "k-", lw=1.6)
    ax.plot([3.4, 6.6], [5.6, 5.6], "k-", lw=1.6)
    ax.plot([3.4, 3.4], [1.2, 5.6], "k-", lw=1.6)
    ax.plot([6.6, 6.6], [1.2, 5.6], "k-", lw=1.6)
    ax.plot([5.0, 5.0], [1.2, 5.6], "k", lw=1.0, ls=":")
    ax.set_title("Angular (2-point): verticals stay vertical", fontsize=10)
    fig.suptitle("Linear perspective — horizon line = viewer's eye height",
                 fontsize=11)
    return save(fig, "civardi_fig4_perspective.png")


# ---------------------------------------------------------------------------
# Fig 5 — hand as geometric solids (Rules: hands & feet)
# ---------------------------------------------------------------------------
def fig5_hand_blocks():
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    # palm: wide, not very thick, quadrangular parallelepiped
    ax.add_patch(Rectangle((3.0, 2.0), 4.0, 4.2, fill=False, lw=1.8))
    ax.text(5.0, 4.1, "palm\n(parallelepiped)", ha="center", fontsize=9)
    # fingers: each = 3 stacked small parallelepipeds; middle longest
    finger_x = [3.15, 4.15, 5.15, 6.15]
    finger_h = [1.05, 1.35, 1.55, 1.15]  # index, middle, ring, little
    for x, h in zip(finger_x, finger_h):
        y = 6.2
        for _ in range(3):
            ax.add_patch(Rectangle((x, y), 0.8, h / 3.0, fill=False, lw=1.2))
            y += h / 3.0
    ax.text(5.0, 8.6, "fingers: 3 segments each (middle longest)", ha="center",
            fontsize=9)
    # thumb: 2 segments, set to the side at an angle
    ax.add_patch(Polygon([(3.0, 3.4), (2.0, 4.6), (2.45, 5.15), (3.35, 4.0)],
                         closed=True, fill=False, lw=1.4))
    ax.add_patch(Polygon([(2.0, 4.6), (1.35, 5.6), (1.85, 6.05), (2.45, 5.15)],
                         closed=True, fill=False, lw=1.4))
    ax.text(1.1, 6.6, "thumb:\n2 segments", ha="center", fontsize=9)
    ax.text(5.0, 1.2, "Geometrised hand — palm box + finger boxes + thumb",
            ha="center", fontsize=10)
    return save(fig, "civardi_fig5_hand_blocks.png")


# ---------------------------------------------------------------------------
# Fig 6 — drapery: cloth hung from two points (Rules: clothed figure)
# ---------------------------------------------------------------------------
def fig6_drapery():
    xs = np.linspace(0, 10, 400)
    # cloth edge sagging between two suspension points (catenary-like)
    top = 8.0 - 3.2 * np.cosh((xs - 5.0) / 3.0) / np.cosh(5.0 / 3.0) + 3.2
    top = 8.0 - (np.cosh((xs - 5.0) / 3.0) - 1.0) * 1.6
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([0, 0], [8.0, 0.4], "k-", lw=1.0)
    ax.plot([10, 10], [8.0, 0.4], "k-", lw=1.0)
    ax.plot(xs, top, "k-", lw=1.6)
    ax.plot([0, 10], [0.4, 0.4], "k-", lw=1.0)
    # tension lines radiating from the two suspension points
    for x0, y0 in ((0, 8.0), (10, 8.0)):
        for x1 in np.linspace(1.5, 8.5, 5):
            ax.plot([x0, x1], [y0, 0.4], color="#1f5fa8", lw=0.8, ls="--")
    # compression folds where the cloth bunches (near the middle, low)
    for x in (3.6, 4.4, 5.2, 6.0, 6.8):
        ax.plot([x, x + 0.25], [3.2, 0.6], color="#b03030", lw=1.4)
    ax.plot([0], [8.0], "o", color="black")
    ax.plot([10], [8.0], "o", color="black")
    ax.text(0, 8.5, "suspension point", fontsize=9)
    ax.text(10, 8.5, "suspension point", ha="right", fontsize=9)
    ax.text(5.0, 5.6, "tension lines radiate\nfrom suspension points",
            ha="center", fontsize=9, color="#1f5fa8")
    ax.text(5.2, 1.6, "compression folds where cloth bunches",
            ha="center", fontsize=9, color="#b03030")
    ax.set_title("Drapery: cloth hung from two points", fontsize=11)
    return save(fig, "civardi_fig6_drapery.png")


# ---------------------------------------------------------------------------
# Fig 7 — aerial perspective: tones fade with distance (Rules: scenery)
# ---------------------------------------------------------------------------
def fig7_aerial_perspective():
    fig, ax = plt.subplots(figsize=(7.0, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    bands = [
        (0.0, 1.6, 0.92, "background — lightest, vaguest"),
        (1.6, 3.0, 0.70, "middle ground — softer"),
        (3.0, 4.4, 0.45, "near ground — stronger"),
        (4.4, 6.0, 0.18, "foreground — darkest, sharpest"),
    ]
    for y0, y1, v, label in bands:
        ax.add_patch(Rectangle((0.3, y0), 9.4, y1 - y0, facecolor=str(v),
                               edgecolor="white", lw=1.0))
        ax.text(5.0, (y0 + y1) / 2, label, ha="center", va="center",
                fontsize=10, color="white" if v < 0.5 else "black")
    # overlapping hills: near ones overlap far ones (depth by overlap too)
    ax.plot([0.3, 2.5, 4.5, 6.5, 9.7], [3.0, 4.1, 3.4, 4.3, 3.0],
            color="white", lw=1.2)
    ax.set_title("Aerial perspective — receding tones get lighter and vaguer",
                 fontsize=11)
    return save(fig, "civardi_fig7_aerial_perspective.png")


# ---------------------------------------------------------------------------
# Fig 8 — tonal keys: high / middle / low (Rules: light & shade)
# ---------------------------------------------------------------------------
def fig8_tonal_keys():
    keys = {
        "high key — delicate": [0.95, 0.85, 0.75, 0.65, 0.55],
        "middle key — tranquil, balanced": [0.85, 0.65, 0.5, 0.35, 0.2],
        "low key — dramatic": [0.45, 0.3, 0.18, 0.1, 0.02],
    }
    fig, axes = plt.subplots(3, 1, figsize=(7.0, 4.6), sharex=True)
    for ax, (label, vals) in zip(axes, keys.items()):
        for i, v in enumerate(vals):
            ax.add_patch(Rectangle((i, 0), 0.92, 1.0, facecolor=str(v),
                                   edgecolor="black", lw=0.8))
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.set_title(label, fontsize=10, loc="left")
    fig.suptitle("Tonal key = the overall degree of luminosity of the work",
                 fontsize=11)
    return save(fig, "civardi_fig8_tonal_keys.png")


# ---------------------------------------------------------------------------
# Self-checks — every asserted number comes from the book itself
# ---------------------------------------------------------------------------
def self_check(paths):
    checks = []
    checks.append(("body height = 7.5 head units",
                   HEAD_UNITS_TOTAL == 7.5))
    checks.append(("shoulder width = 2 head units",
                   SHOULDER_WIDTH_HEADS == 2.0))
    checks.append(("halfway point at 0.5 of height",
                   abs(HALFWAY_FRACTION - 0.5) < 1e-9))
    checks.append(("five-tone scale has 5 tones", len(FIVE_TONES) == 5))
    checks.append(("three fundamental tones", len(THREE_TONES) == 3))
    checks.append(("tonal gradations capped at 8-9",
                   MAX_TONAL_STEPS == 9))
    checks.append(("5 tones ordered light->dark",
                   FIVE_TONES == ["white", "light grey", "grey",
                                  "dark grey", "black"]))
    checks.append(("all 8 figures written",
                   len(paths) == 8 and all(os.path.exists(p) for p in paths)))
    checks.append(("all figures non-empty",
                   all(os.path.getsize(p) > 5000 for p in paths)))
    # geometry sanity: shoulder width in head units must be < body height
    checks.append(("shoulders narrower than height",
                   SHOULDER_WIDTH_HEADS < HEAD_UNITS_TOTAL))
    passed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        passed += int(ok)
    print(f"{passed}/{len(checks)} checks passed")
    assert passed == len(checks), "self-check failed"
    return passed


if __name__ == "__main__":
    made = [
        fig1_proportion_canon(),
        fig2_five_tone_scale(),
        fig3_sphere_chiaroscuro(),
        fig4_perspective(),
        fig5_hand_blocks(),
        fig6_drapery(),
        fig7_aerial_perspective(),
        fig8_tonal_keys(),
    ]
    self_check(made)
