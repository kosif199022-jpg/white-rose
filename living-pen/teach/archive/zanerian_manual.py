#!/usr/bin/env python3
"""zanerian_manual.py — executable procedures from C. P. Zaner,
The Zanerian Manual of Alphabets and Engrossing (Zaner & Bloser, 1918),
re-implemented from scratch in our own code.

Rules encoded (see lesson zanerian-manual-1918.md):
  R6   roundhand down strokes: shade swells and fades, heaviest at
       half height; c, e, o, a all begin alike; oval of a = oval of o
  R9   no connective slant: up strokes on the SAME slant as down strokes
  R10  spacing: in-letter < between-letters < between-words;
       i->n compound curve rises on the main slant, not diagonally
  R12  line of beauty / compound curve: delicately curved, smoothly
       shaded, swelled well near the centre; heaviest shade at half height
  R23  broad-pen block: pen point kept at 45 deg at all times, so
       vertical and horizontal strokes are the same width
  R25  American alphabet ruling: short letters 1/2 in, capitals 7/8 in
  R26  Old English spurs extend about half the pen width (one nib)
  R27  French round writing: pen at 45 deg -> wide spacing,
       pen at 60 deg -> narrow spacing
  R28  Italian square top: pen point at 90 deg to the base line;
       down-strokes 1/4 in apart
  R31  Medial: light lines about one-third as wide as heavy lines;
       short small letters about two-thirds as tall as the tallest
  R35  shading: pencil guide lines from the corners at 45 deg;
       flat shadow = exact counterpart of the letter, removed
       slightly to the right and below
  R39  wash drawing: three separate washes, each perfectly dry
       before the next; tone deepens with each wash

Run:  python3 zanerian_manual.py
Outputs (in this directory):
  zanerian-fig1-roundhand.png  shaded ovals + compound curve + slant guides
  zanerian-fig2-broadpen.png   broad-pen block letters at 45 deg
  zanerian-fig3-spacing-shade.png  spacing ladder + 45 deg shade + wash steps
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# R6 / R12 — shade profile: a shaded down stroke is thinnest at its ends
# and heaviest at half its height.
# ---------------------------------------------------------------------------
def shade_profile(t):
    """Stroke width factor at fraction t (0..1) down a shaded stroke.

    0 at both ends, 1 at the middle (t = 0.5): the shade increases and
    diminishes at the tops and bottoms of letters.
    """
    return math.sin(math.pi * t)


def shade_width(t, w_max):
    return w_max * shade_profile(t)


# ---------------------------------------------------------------------------
# R9 — slant: up strokes on the same slant as down strokes.
# Slant is measured from the vertical, in degrees.  A stroke of height h
# leans sideways by h * tan(slant).
# ---------------------------------------------------------------------------
def slant_offset(height, slant_deg):
    return height * math.tan(math.radians(slant_deg))


# ---------------------------------------------------------------------------
# R10 — spacing ladder: space inside a letter < space between letters
# < space between words.
# ---------------------------------------------------------------------------
def spacing_model(in_letter=1.0, between_letters=1.25, between_words=2.5):
    assert in_letter < between_letters < between_words, \
        "spacing must grow: in-letter < between-letters < between-words"
    return {"in_letter": in_letter,
            "between_letters": between_letters,
            "between_words": between_words}


# ---------------------------------------------------------------------------
# R12 — compound curve (line of beauty): an S-curve whose shade is
# swelled well near the centre.  Modelled as a cubic Bezier; the shade
# width follows shade_profile along the curve, so it is heaviest
# near the middle of the stroke.
# ---------------------------------------------------------------------------
def bezier(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] \
            + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] \
            + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def compound_curve_points(width=1.0, height=2.0):
    """S-curve from top-left to bottom-right, the Zanerian line of beauty."""
    return bezier((0.0, height), (width, height),
                  (0.0, 0.0), (width, 0.0))


# ---------------------------------------------------------------------------
# R23 — broad-pen geometry.  A broad nib of width w held with its edge
# at angle A to the horizontal draws a stroke of width
# w * |sin(stroke direction - A)|.  With the pen edge at 45 deg, a
# vertical stroke (90 deg) and a horizontal stroke (0 deg) both get
# w * sin(45 deg): the same width, which is the whole point of the
# 45 deg rule.
# ---------------------------------------------------------------------------
def broad_pen_width(nib_width, pen_angle_deg, stroke_angle_deg):
    return nib_width * abs(math.sin(math.radians(stroke_angle_deg
                                                 - pen_angle_deg)))


# ---------------------------------------------------------------------------
# R25 — American alphabet ruling.
# ---------------------------------------------------------------------------
def american_ruling():
    return {"short_letters_in": 0.5, "capitals_in": 0.875}


# ---------------------------------------------------------------------------
# R26 — Old English spur: about half the pen width (one nib on small
# letters).
# ---------------------------------------------------------------------------
def old_english_spur(nib_width):
    return 0.5 * nib_width


# ---------------------------------------------------------------------------
# R27 — French round writing: pen angle controls spacing.
# 45 deg -> wide spacing, 60 deg -> narrow spacing.  Modelled as a
# spacing factor falling linearly as the pen is raised from 45 to 60.
# ---------------------------------------------------------------------------
def french_spacing_factor(pen_angle_deg):
    assert 45.0 <= pen_angle_deg <= 60.0, "French round pen angle is 45-60 deg"
    return 1.0 - (pen_angle_deg - 45.0) / 45.0  # 1.00 at 45 deg, 0.667 at 60


# ---------------------------------------------------------------------------
# R28 — Italian square top: pen at 90 deg to the base line, down-strokes
# a quarter inch apart.
# ---------------------------------------------------------------------------
def italian_square_top_spacing_in():
    return 0.25


# ---------------------------------------------------------------------------
# R31 — Medial: light lines about one-third as wide as heavy lines;
# short small letters about two-thirds as tall as the tallest letters.
# ---------------------------------------------------------------------------
def medial_ratios(heavy_width, tall_height):
    return {"light_width": heavy_width / 3.0,
            "short_height": (2.0 / 3.0) * tall_height}


# ---------------------------------------------------------------------------
# R35 — shading: guide lines from the corners at 45 deg; the flat
# shadow is the letter shifted right and down by the same amount.
# ---------------------------------------------------------------------------
def shade_offset_45(width):
    d = width * math.cos(math.radians(45.0))
    return (d, d)  # dx == dy at 45 deg


# ---------------------------------------------------------------------------
# R39 — wash drawing: three separate washes, each perfectly dry before
# the next; tone deepens monotonically.
# ---------------------------------------------------------------------------
def wash_steps():
    tones = [0.25, 0.50, 0.75]  # fraction of full colour after each wash
    steps = []
    for i, tone in enumerate(tones):
        steps.append({"wash": i + 1, "tone": tone,
                      "dry_before_next": True})
    assert all(steps[i]["tone"] < steps[i + 1]["tone"]
               for i in range(len(steps) - 1)), "each wash must deepen the tone"
    assert all(s["dry_before_next"] for s in steps), \
        "every wash must be perfectly dry before the next"
    return steps


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def draw_variable_width(ax, pts, w_max, color="black"):
    """Draw a polyline whose width follows shade_profile along its length."""
    n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        w = max(shade_width(t, w_max), 0.4)
        ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]],
                color=color, linewidth=w, solid_capstyle="round")


def oval_points(cx, cy, rx, ry, n=120):
    return [(cx + rx * math.cos(2 * math.pi * i / n),
             cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def draw_shaded_oval(ax, cx, cy, rx, ry, w_max, color="black"):
    """A roundhand oval: the down (left) side is shaded, the up (right)
    side is a hair line — the two halves of the oval are drawn with
    different widths, as the pen shades only on the down stroke."""
    pts = oval_points(cx, cy, rx, ry)
    left = [p for p in pts if p[0] <= cx + 1e-9]
    right = [p for p in pts if p[0] >= cx - 1e-9]
    # left half, top -> bottom, shaded with the swell at mid-height
    top = max(left, key=lambda p: p[1])
    left_sorted = sorted(left, key=lambda p: -p[1])
    draw_variable_width(ax, left_sorted, w_max, color=color)
    # right half, hair line
    right_sorted = sorted(right, key=lambda p: p[1])
    ax.plot([p[0] for p in right_sorted], [p[1] for p in right_sorted],
            color=color, linewidth=1.0)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def fig1_roundhand(path):
    """Roundhand: shaded ovals, the compound curve, slant guides."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_aspect("equal")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Roundhand — shaded ovals and the compound curve "
                 "(Zaner 1918, pp. 2-5)", fontsize=11)

    # head and base pencil guide lines (R7)
    for y in (1.0, 5.0):
        ax.axhline(y, color="gray", linewidth=0.8, linestyle="--")
    ax.text(0.1, 5.15, "head line", fontsize=8, color="gray")
    ax.text(0.1, 0.7, "base line", fontsize=8, color="gray")

    # slant guides, same slant for up and down strokes (R9)
    slant = 12.0  # degrees from vertical
    for x0 in (1.2, 3.4, 5.6, 7.8):
        dx = slant_offset(4.0, slant)
        ax.plot([x0, x0 + dx], [1.0, 5.0], color="#c8a020",
                linewidth=0.7, linestyle=":")
    ax.text(8.6, 5.15, "one slant\nfor up & down", fontsize=8, color="#8a6d00")

    # three shaded ovals: o, a (same oval), e (small loop downward) (R6)
    draw_shaded_oval(ax, 1.6, 3.0, 0.55, 2.0, 7.0)
    ax.text(1.6, 0.45, "o", ha="center", fontsize=12)
    draw_shaded_oval(ax, 3.8, 3.0, 0.55, 2.0, 7.0)
    ax.text(3.8, 0.45, "a  (same oval as o)", ha="center", fontsize=12)
    draw_shaded_oval(ax, 6.0, 3.0, 0.45, 2.0, 6.0)
    ax.text(6.0, 0.45, "e  (small loop down)", ha="center", fontsize=12)

    # compound curve, the line of beauty, heaviest at half height (R12)
    curve = compound_curve_points(width=1.0, height=4.0)
    curve = [(x + 7.6, y + 1.0) for x, y in curve]
    draw_variable_width(ax, curve, 8.0)
    ax.text(8.1, 0.08, "compound curve:\nheaviest at half height",
            ha="center", fontsize=9)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return os.path.getsize(path)


def block_letter(ax, x, y, w, h, sw, kind):
    """Very small block-letter builder from uniform strokes (R23/R32)."""
    if kind == "H":
        ax.add_patch(Rectangle((x, y), sw, h, color="black"))
        ax.add_patch(Rectangle((x + w - sw, y), sw, h, color="black"))
        ax.add_patch(Rectangle((x, y + h / 2 - sw / 2), w, sw, color="black"))
    elif kind == "E":
        ax.add_patch(Rectangle((x, y), sw, h, color="black"))
        for yy in (y + h - sw, y + h / 2 - sw / 2, y):
            ax.add_patch(Rectangle((x, yy), w, sw, color="black"))
    elif kind == "A":
        ax.add_patch(Rectangle((x, y), sw, h, color="black"))
        ax.add_patch(Rectangle((x + w - sw, y), sw, h, color="black"))
        ax.add_patch(Rectangle((x, y + h - sw), w, sw, color="black"))
        ax.add_patch(Rectangle((x, y + h / 2 - sw / 2), w, sw, color="black"))
    elif kind == "B":
        ax.add_patch(Rectangle((x, y), sw, h, color="black"))
        for yy in (y + h - sw, y + h / 2 - sw / 2, y):
            ax.add_patch(Rectangle((x, yy), w, sw, color="black"))
        ax.add_patch(Rectangle((x + w - sw, y + h / 2), sw, h / 2, color="black"))
        ax.add_patch(Rectangle((x + w - sw, y), sw, h / 2, color="black"))


def fig2_broadpen(path):
    """Broad-pen block at 45 deg: vertical = horizontal stroke width."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Broad-pen block — 45 deg pen\nvertical = horizontal width",
                 fontsize=11)
    # pen-angle diagram: vertical and horizontal strokes, same width
    nib = 1.0
    wv = broad_pen_width(nib, 45.0, 90.0)
    wh = broad_pen_width(nib, 45.0, 0.0)
    ax.add_patch(Rectangle((1.0, 0.8), wv, 3.4, color="black"))
    ax.add_patch(Rectangle((3.0, 3.4), 3.4, wh, color="black"))
    ax.add_patch(Rectangle((3.0, 0.8), 3.4, wh, color="black"))
    ax.text(1.5, 0.3, f"vertical {wv:.3f}", ha="center", fontsize=9)
    ax.text(4.7, 0.3, f"horizontal {wh:.3f}", ha="center", fontsize=9)
    ax.text(5.0, 4.6, "pen edge at 45 deg", ha="center", fontsize=9,
            color="#8a6d00")
    # 45 deg pen edge indicator
    ax.plot([7.6, 8.6], [4.0, 3.0], color="#c8a020", linewidth=4)
    ax.text(8.1, 4.6, "nib edge", ha="center", fontsize=8, color="#8a6d00")

    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Block letters — equal strokes,\ncondensed vs extended",
                 fontsize=11)
    # condensed H E (narrow) and extended A B (wide), same stroke width
    sw = 0.45
    block_letter(ax, 0.6, 1.0, 1.2, 3.0, sw, "H")
    block_letter(ax, 2.2, 1.0, 1.2, 3.0, sw, "E")
    ax.text(2.0, 0.5, "condensed", ha="center", fontsize=9)
    block_letter(ax, 4.6, 1.0, 2.2, 3.0, sw, "A")
    block_letter(ax, 7.4, 1.0, 2.2, 3.0, sw, "B")
    ax.text(7.1, 0.5, "extended", ha="center", fontsize=9)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return os.path.getsize(path)


def fig3_spacing_shade(path):
    """Spacing ladder, 45 deg flat shadow, and three wash steps."""
    fig, axes = plt.subplots(3, 1, figsize=(10, 8))
    # --- spacing ladder (R10) ---
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2)
    ax.axis("off")
    ax.set_title("Spacing — in-letter < between-letters < between-words",
                 fontsize=11)
    sp = spacing_model()
    x = 0.5
    for label, key, color in (("in-letter", "in_letter", "black"),
                              ("between-letters", "between_letters", "#444444"),
                              ("between-words", "between_words", "#888888")):
        ax.add_patch(Rectangle((x, 0.8), 0.8, 0.6, color="black"))
        x += 0.8 + sp[key] * 0.5
        ax.add_patch(Rectangle((x, 0.8), 0.8, 0.6, color="black"))
        ax.text(x - sp[key] * 0.25 - 0.4, 0.35, label, ha="center", fontsize=9)
        x += 0.8 + 1.2
    # --- 45 deg flat shadow (R35) ---
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.set_title("Flat shadow — guide lines at 45 deg, shadow shifted "
                 "right and down by the same amount", fontsize=11)
    dx, dy = shade_offset_45(0.6)
    ax.add_patch(Rectangle((1.0, 0.7), 1.6, 1.6, fill=False,
                           edgecolor="black", linewidth=2))
    ax.add_patch(Rectangle((1.0 + dx, 0.7 - dy), 1.6, 1.6, fill=False,
                           edgecolor="#888888", linewidth=2))
    for cx, cy in ((1.0, 2.3), (2.6, 2.3), (1.0, 0.7), (2.6, 0.7)):
        ax.plot([cx, cx + dx * 1.6], [cy, cy - dy * 1.6],
                color="#c8a020", linewidth=1, linestyle="--")
    ax.text(5.0, 2.0, f"45 deg guides\ndx = dy = {dx:.3f}", fontsize=10)
    ax.text(5.0, 0.9, "shadow = exact counterpart,\nremoved right and below",
            fontsize=10)
    # --- wash steps (R39) ---
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2)
    ax.axis("off")
    ax.set_title("Wash drawing — three washes, each dry before the next",
                 fontsize=11)
    for i, step in enumerate(wash_steps()):
        gray = 1.0 - step["tone"]
        ax.add_patch(Rectangle((0.6 + i * 3.2, 0.7), 2.6, 0.9,
                               color=(gray, gray, gray)))
        ax.text(1.9 + i * 3.2, 0.35,
                f"wash {step['wash']}: tone {step['tone']:.2f} — dry",
                ha="center", fontsize=9)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return os.path.getsize(path)


# ---------------------------------------------------------------------------
# Main: assert every encoded rule, then draw the figures.
# ---------------------------------------------------------------------------
def main():
    # R6/R12 shade profile: 0 at the ends, 1 at half height
    assert abs(shade_profile(0.0)) < 1e-9
    assert abs(shade_profile(1.0)) < 1e-9
    assert abs(shade_profile(0.5) - 1.0) < 1e-9
    assert shade_profile(0.25) > shade_profile(0.1), \
        "shade must swell toward the middle"
    print("shade profile: 0 at ends, heaviest (1.0) at half height")

    # R9 one slant for up and down strokes
    off = slant_offset(4.0, 12.0)
    assert abs(off - 4.0 * math.tan(math.radians(12.0))) < 1e-9
    print(f"slant: one slant (12 deg) for up and down strokes, offset {off:.3f}")

    # R10 spacing ladder
    sp = spacing_model()
    assert sp["in_letter"] < sp["between_letters"] < sp["between_words"]
    print(f"spacing ladder: in {sp['in_letter']} < between "
          f"{sp['between_letters']} < words {sp['between_words']}")

    # R12 compound curve: S-shape, starts left, ends right, crosses middle
    curve = compound_curve_points()
    assert curve[0][0] < curve[-1][0], "compound curve runs left to right"
    mid = curve[len(curve) // 2]
    assert 0.3 < mid[0] < 0.7, "compound curve passes near the centre"
    print("compound curve: S-curve, heaviest shade at its centre")

    # R23 broad pen at 45 deg: vertical == horizontal stroke width
    wv = broad_pen_width(1.0, 45.0, 90.0)
    wh = broad_pen_width(1.0, 45.0, 0.0)
    assert abs(wv - wh) < 1e-9, "45 deg pen must make vertical = horizontal"
    assert abs(wv - math.sin(math.radians(45.0))) < 1e-9
    print(f"broad pen 45 deg: vertical {wv:.4f} == horizontal {wh:.4f}")

    # R25 American ruling
    am = american_ruling()
    assert am["short_letters_in"] == 0.5 and am["capitals_in"] == 0.875
    print("American ruling: short letters 1/2 in, capitals 7/8 in")

    # R26 Old English spur = half the pen width
    assert abs(old_english_spur(2.0) - 1.0) < 1e-9
    print("Old English spur: half the pen width (one nib)")

    # R27 French round: 45 deg wider than 60 deg
    f45 = french_spacing_factor(45.0)
    f60 = french_spacing_factor(60.0)
    assert f45 > f60 and abs(f45 - 1.0) < 1e-9
    print(f"French round spacing: 45 deg factor {f45:.3f} > "
          f"60 deg factor {f60:.3f}")

    # R28 Italian square top: 1/4 in between down-strokes
    assert italian_square_top_spacing_in() == 0.25
    print("Italian square top: down-strokes 1/4 in apart, pen at 90 deg")

    # R31 Medial ratios
    med = medial_ratios(heavy_width=3.0, tall_height=3.0)
    assert abs(med["light_width"] - 1.0) < 1e-9, "light = one-third of heavy"
    assert abs(med["short_height"] - 2.0) < 1e-9, "short = two-thirds of tall"
    print("Medial: light line = 1/3 heavy; short letters = 2/3 tallest")

    # R35 45 deg shade offset: dx == dy
    dx, dy = shade_offset_45(0.6)
    assert abs(dx - dy) < 1e-9
    print(f"shading: 45 deg guides, dx = dy = {dx:.3f}")

    # R39 wash steps deepen monotonically, each dry before the next
    steps = wash_steps()
    assert [s["tone"] for s in steps] == [0.25, 0.50, 0.75]
    print("wash drawing: 3 washes, tones 0.25 -> 0.50 -> 0.75, each dry")

    # figures
    s1 = fig1_roundhand(os.path.join(HERE, "zanerian-fig1-roundhand.png"))
    s2 = fig2_broadpen(os.path.join(HERE, "zanerian-fig2-broadpen.png"))
    s3 = fig3_spacing_shade(os.path.join(HERE, "zanerian-fig3-spacing-shade.png"))
    print(f"figure OK: zanerian-fig1-roundhand.png ({s1} bytes)")
    print(f"figure OK: zanerian-fig2-broadpen.png ({s2} bytes)")
    print(f"figure OK: zanerian-fig3-spacing-shade.png ({s3} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
