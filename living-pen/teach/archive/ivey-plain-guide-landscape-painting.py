#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""John Ivey, A Plain Guide to Landscape Painting and Sketching from Nature
(1891) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson ivey-plain-guide-landscape-painting.md):
  R1  landscape is reality idealised into sentiment, not a copy
  R2  three primaries and three binaries, each with its complement
  R3  simultaneous contrast: complements heighten each other
  R4  every colour reflects its complement on the space around it
  R5  harmony table: which colours sit well together
  R6  limited palette, at most twenty colours, moist half pans
  R7  box order: yellows, reds, blues, then browns and white last
  R8  paper: Whatman Extra Stout Not, stretched flat on a board
  R9  sky brush flat and wide, plus round brushes Nos 2, 4 and 6
  R10 mix in the palette with water first for a uniform tone
  R11 discharge all colour from the brush or blotches follow
  R12 dark small markings: brush saturated only at its point
  R13 blend two tints with the same brush, not two brushes
  R14 Chinese white rubbed in with the fingertip, never the brush
  R15 sky, sea, rock, mountain and foliage combinations
  R16 foliage: character and masses, never leaf by leaf
  R17 distant foliage grey and neutral, no detail at all
  R18 middle distance subdued local colour, no intricate detail
  R19 foreground foliage: dry colour dragged with the brush side
  R20 a tree without its cast shadow looks bare and unfinished
  R21 broad wash: paper at forty five degrees, water left to right
  R22 wait two or three minutes for the paper to absorb moisture
  R23 preliminary neutral orange wash preserves the atmosphere
  R24 make wash enough for the whole sky, it cannot be matched
  R25 blotting paper touches only the lower edge of the wash
  R26 clear water between washes keeps later washes pure
  R27 graduated wash: yellow down, then reverse the board for blue
  R28 never reverse the board while the paper is wet
  R29 cloud masses: lightest tint first, deepest last in small touches
  R30 never go back over a wet wash; wait until it is quite dry
  R31 highlights left out; half lights passed over then blotted
  R32 sponge squeezed dry, turned to a clean surface each touch
  R33 taking out: water, wait seconds, blot, rub briskly with a rag
  R34 sea gulls never taken out, put in with Chinese white
  R35 scumbling: white and neutral grey rubbed in circles
  R36 glazing: transparent colours only, never an opaque colour
  R37 softening: wash with clean water, colours dry, never rub
  R38 start sketching with the simplest subjects, then advance
  R39 cardboard aperture: exact size, held at one and a half lengths
  R40 unity of effect is the highest quality of a picture

Run:  python3 ivey-plain-guide-landscape-painting.py
Outputs (in this directory):
  ivey-fig1-complements.png
  ivey-fig2-harmony.png
  ivey-fig3-graduated-sky.png
  ivey-fig4-aerial-perspective.png
  ivey-fig5-aperture.png
  ivey-fig6-tree-shadow.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["font.size"] = 13


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------- figure 1
def fig_complements(path):
    """Three primary/binary complementary pairs plus simultaneous contrast."""
    fig, axes = plt.subplots(2, 1, figsize=(9, 7))
    pairs = [
        ("أصفر", "#E8B800", "بنفسجي", "#7B4BA8"),
        ("أحمر", "#C0392B", "أخضر", "#2E7D32"),
        ("أزرق", "#1F5FBF", "برتقالي", "#E67E22"),
    ]
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    ax.set_title(ar("الألوان المكملة"), fontsize=16, pad=10)
    for i, (n1, c1, n2, c2) in enumerate(pairs):
        y = 2.6 - i * 1.05
        ax.add_patch(Rectangle((0.4, y), 2.2, 0.8, facecolor=c1, edgecolor="black"))
        ax.text(1.5, y + 0.4, ar(n1), ha="center", va="center",
                color="white", fontsize=13)
        ax.add_patch(Rectangle((2.6, y), 2.2, 0.8, facecolor=c2, edgecolor="black"))
        ax.text(3.7, y + 0.4, ar(n2), ha="center", va="center",
                color="white", fontsize=13)
        ax.text(5.4, y + 0.4, ar("يكمل أحدهما الآخر في الضوء الأبيض"),
                ha="left", va="center", fontsize=12)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title(ar("التباين المتزامن"), fontsize=16, pad=10)
    ax.add_patch(Rectangle((0.4, 0.4), 4.2, 2.4, facecolor="#C0392B", edgecolor="black"))
    ax.add_patch(Rectangle((1.7, 1.1), 1.6, 1.0, facecolor="#808080", edgecolor="black"))
    ax.add_patch(Rectangle((5.4, 0.4), 4.2, 2.4, facecolor="#2E7D32", edgecolor="black"))
    ax.add_patch(Rectangle((6.7, 1.1), 1.6, 1.0, facecolor="#808080", edgecolor="black"))
    ax.text(2.5, 0.15, ar("المربع نفسه يبدو أخضر"), ha="center", fontsize=12)
    ax.text(7.5, 0.15, ar("المربع نفسه يبدو أحمر"), ha="center", fontsize=12)
    fig.tight_layout()
    return save(fig, path)


# ---------------------------------------------------------- figure 2
def fig_harmony(path):
    """Six rows from Ivey's table of harmony of colours."""
    rows = [
        ("قرمزي", "#DC143C", ["أزرق", "أخضر"], ["#1F5FBF", "#2E7D32"]),
        ("ذهبي", "#DAA520", ["أزرق", "بنفسجي"], ["#1F5FBF", "#7B4BA8"]),
        ("بنفسجي", "#7B4BA8", ["أخضر فاتح", "أصفر"], ["#7CB342", "#E8B800"]),
        ("أزرق", "#1F5FBF", ["أصفر", "أحمر"], ["#E8B800", "#C0392B"]),
        ("وردي", "#F48FB1", ["أزرق فاتح", "أصفر"], ["#64B5F6", "#E8B800"]),
        ("برتقالي", "#E67E22", ["بنفسجي", "أزرق"], ["#7B4BA8", "#1F5FBF"]),
    ]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    ax.set_title(ar("جدول تناسق الألوان"), fontsize=16, pad=12)
    for i, (name, col, partners, pcols) in enumerate(rows):
        y = 6.2 - i * 1.0
        ax.add_patch(Rectangle((0.4, y), 2.0, 0.8, facecolor=col, edgecolor="black"))
        ax.text(1.4, y + 0.4, ar(name), ha="center", va="center",
                color="white", fontsize=13)
        ax.text(2.7, y + 0.4, ar("مع"), ha="center", va="center", fontsize=13)
        for j, (pn, pc) in enumerate(zip(partners, pcols)):
            x = 3.2 + j * 2.9
            ax.add_patch(Rectangle((x, y), 2.6, 0.8, facecolor=pc, edgecolor="black"))
            ax.text(x + 1.3, y + 0.4, ar(pn), ha="center", va="center",
                    color="white", fontsize=13)
    fig.tight_layout()
    return save(fig, path)


# ---------------------------------------------------------- figure 3
def fig_graduated_sky(path):
    """Graduated wash: neutral orange base, cobalt above, yellow near the
    horizon, soft purple clouds; lightest cloud tint first."""
    h, w = 420, 700
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    # top cobalt blue fading down into pale yellow then orange at horizon
    top = np.array([0.12, 0.37, 0.75])
    mid = np.array([0.98, 0.92, 0.72])
    bot = np.array([0.95, 0.62, 0.25])
    t1 = np.clip(yy[:, 0] / 0.45, 0, 1)
    rows = top[None, :] * (1 - t1)[:, None] + mid[None, :] * t1[:, None]
    t2 = np.clip((yy[:, 0] - 0.45) / 0.35, 0, 1)
    rows = np.where((yy[:, 0] >= 0.45)[:, None],
                    mid[None, :] * (1 - t2)[:, None] + bot[None, :] * t2[:, None],
                    rows)
    rows = np.where((yy[:, 0] >= 0.8)[:, None], bot[None, :], rows)
    img = np.broadcast_to(rows[:, None, :], (h, w, 3)).copy()
    # soft purple clouds in the upper sky
    rng = np.random.default_rng(7)
    for cx, cy, rx, ry in [(0.25, 0.22, 0.16, 0.05), (0.62, 0.15, 0.20, 0.06),
                           (0.80, 0.30, 0.12, 0.04), (0.45, 0.33, 0.14, 0.045)]:
        dist = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        mask = np.exp(-dist * 2.5)
        cloud = np.array([0.62, 0.45, 0.72])
        img = img * (1 - mask[..., None] * 0.55) + cloud[None, None, :] * mask[..., None] * 0.55
    # distant hill silhouette
    hill = 0.88 + 0.03 * np.sin(xx[0] * 9.0)
    for x in range(w):
        y0 = int(hill[x] * h)
        img[y0:, x, :] = np.array([0.45, 0.38, 0.42])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.imshow(img)
    ax.axis("off")
    ax.set_title(ar("غسلة متدرجة للسماء"), fontsize=16, pad=10)
    ax.text(60, 30, ar("أزرق كوبالت في الأعلى"), color="white", fontsize=13)
    ax.text(430, 210, ar("أصفر شاحب"), color="#5A3A00", fontsize=13)
    ax.text(430, 340, ar("برتقالي قرب الأفق"), color="white", fontsize=13)
    ax.text(60, 55, ar("غيوم بنفسجية ناعمة"), color="white", fontsize=13)
    fig.tight_layout()
    return save(fig, path)


# ---------------------------------------------------------- figure 4
def fig_aerial(path):
    """Aerial perspective: foreground strong and warm, middle distance warm
    and subdued, extreme distance bluish grey."""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("المنظور الجوي"), fontsize=16, pad=10)
    # sky
    ax.add_patch(Rectangle((0, 4.2), 10, 1.8, facecolor="#BFD9F2", edgecolor="none"))
    # distant mountains: bluish grey, no detail
    ax.add_patch(Polygon([(0, 4.2), (2, 5.2), (4, 4.5), (6, 5.4), (8, 4.6),
                          (10, 5.0), (10, 4.2)], closed=True,
                         facecolor="#8FA3B8", edgecolor="none"))
    ax.text(5, 5.5, ar("البعيد أزرق رمادي بلا تفصيل"), ha="center",
            color="#33475E", fontsize=13)
    # middle distance: warm yellow ochre and Vandyke brown
    ax.add_patch(Polygon([(0, 4.2), (0, 3.0), (3, 3.4), (5, 2.9), (7, 3.3),
                          (10, 2.8), (10, 4.2)], closed=True,
                         facecolor="#C9A86A", edgecolor="none"))
    ax.text(5, 3.95, ar("الوسط دافئ خافت"), ha="center", color="#4A3410", fontsize=13)
    # foreground: strong, broken warm colours (top edge drawn above the
    # middle band's lower edge so no white gap shows between the bands)
    ax.add_patch(Polygon([(0, 3.7), (2, 3.5), (4, 3.8), (6, 3.4), (8, 3.6),
                          (10, 3.4), (10, 0), (0, 0)], closed=True,
                         facecolor="#6B7A2A", edgecolor="none"))
    ax.add_patch(Polygon([(0, 1.2), (3, 1.5), (6, 1.0), (10, 1.3), (10, 0), (0, 0)],
                         closed=True, facecolor="#8A5A2B", edgecolor="none"))
    ax.text(5, 0.6, ar("المقدمة قوية بألوان محلية"), ha="center",
            color="white", fontsize=13)
    # a near tree with dark touches
    ax.add_patch(Rectangle((1.1, 1.6), 0.25, 1.0, facecolor="#4A3410", edgecolor="none"))
    ax.add_patch(Circle((1.25, 2.9), 0.75, facecolor="#2E5A1E", edgecolor="none"))
    ax.add_patch(Circle((0.75, 2.5), 0.45, facecolor="#3E6B24", edgecolor="none"))
    ax.add_patch(Circle((1.75, 2.5), 0.45, facecolor="#24471A", edgecolor="none"))
    fig.tight_layout()
    return save(fig, path)


# ---------------------------------------------------------- figure 5
def fig_aperture(path):
    """Cardboard aperture method: aperture the exact size of the drawing,
    held at one and a half times its length from the eye, with threads
    dividing it into squares."""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("طريقة اللوح المثقوب"), fontsize=16, pad=10)
    # eye
    ax.add_patch(Circle((0.7, 3.0), 0.28, facecolor="#F2C9A0", edgecolor="black"))
    ax.add_patch(Circle((0.78, 3.08), 0.09, facecolor="black", edgecolor="none"))
    ax.text(0.7, 2.3, ar("العين"), ha="center", fontsize=13)
    # sight lines to the aperture corners
    ax.add_patch(FancyArrowPatch((1.0, 3.15), (4.6, 4.6), arrowstyle="-",
                                 color="#555555", linewidth=1.2))
    ax.add_patch(FancyArrowPatch((1.0, 2.85), (4.6, 1.4), arrowstyle="-",
                                 color="#555555", linewidth=1.2))
    # cardboard with aperture
    ax.add_patch(Rectangle((4.6, 0.9), 0.35, 4.2, facecolor="#C9A86A",
                           edgecolor="black"))
    ax.add_patch(Rectangle((4.6, 1.4), 0.35, 3.2, facecolor="white",
                           edgecolor="black"))
    # threads dividing the aperture into squares
    for y in [2.2, 3.0, 3.8]:
        ax.plot([4.6, 4.95], [y, y], color="black", linewidth=0.8)
    ax.plot([4.78, 4.78], [1.4, 4.6], color="black", linewidth=0.8)
    ax.text(4.8, 5.5, ar("لوح مثقوب"), ha="center", fontsize=13)
    ax.text(2.6, 5.5, ar("المسافة مرة ونصف طول اللوحة"), ha="center", fontsize=13)
    # landscape beyond: mountain, tree, cottage
    ax.add_patch(Polygon([(6.2, 1.0), (7.6, 4.6), (9.2, 1.0)], closed=True,
                         facecolor="#8FA3B8", edgecolor="none"))
    ax.add_patch(Rectangle((6.6, 1.0), 0.22, 1.1, facecolor="#4A3410", edgecolor="none"))
    ax.add_patch(Circle((6.7, 2.4), 0.55, facecolor="#2E5A1E", edgecolor="none"))
    ax.add_patch(Rectangle((8.2, 1.0), 0.9, 0.6, facecolor="#D8C9A0", edgecolor="black"))
    ax.add_patch(Polygon([(8.1, 1.6), (8.65, 2.1), (9.2, 1.6)], closed=True,
                         facecolor="#A33B2A", edgecolor="black"))
    ax.text(7.7, 0.4, ar("المنظر من خلال الفتحة"), ha="center", fontsize=13)
    fig.tight_layout()
    return save(fig, path)


# ---------------------------------------------------------- figure 6
def fig_tree_shadow(path):
    """A tree without its cast shadow looks bare; with the shadow it comes
    to life. Two panels, same tree, shadow wash added on the right."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 6))
    for ax, with_shadow, title in [
            (axes[0], False, "شجرة بلا ظل"),
            (axes[1], True, "شجرة مع ظلها")]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(ar(title), fontsize=15, pad=8)
        # sky and ground
        ax.add_patch(Rectangle((0, 5.5), 10, 4.5, facecolor="#BFD9F2", edgecolor="none"))
        ax.add_patch(Rectangle((0, 0), 10, 5.5, facecolor="#C9B078", edgecolor="none"))
        # cast shadow wash
        if with_shadow:
            ax.add_patch(Ellipse((7.2, 2.6), 6.0, 1.6, angle=18,
                                 facecolor="#3A4A6B", alpha=0.55, edgecolor="none"))
            ax.add_patch(Ellipse((7.0, 2.4), 4.2, 1.0, angle=18,
                                 facecolor="#2E3A55", alpha=0.55, edgecolor="none"))
        # trunk and foliage masses
        ax.add_patch(Rectangle((4.6, 2.2), 0.8, 3.4, facecolor="#5A3A22", edgecolor="none"))
        ax.add_patch(Circle((5.0, 6.6), 2.1, facecolor="#2E5A1E", edgecolor="none"))
        ax.add_patch(Circle((3.4, 5.6), 1.3, facecolor="#3E6B24", edgecolor="none"))
        ax.add_patch(Circle((6.6, 5.6), 1.3, facecolor="#24471A", edgecolor="none"))
        ax.add_patch(Circle((5.0, 7.6), 1.1, facecolor="#4A7A2E", edgecolor="none"))
        ax.text(5.0, 0.7, ar("تبدو ناقصة") if not with_shadow else ar("تدب فيها الحياة"),
                ha="center", fontsize=13)
    fig.tight_layout()
    return save(fig, path)


def main():
    made = [
        fig_complements("ivey-fig1-complements.png"),
        fig_harmony("ivey-fig2-harmony.png"),
        fig_graduated_sky("ivey-fig3-graduated-sky.png"),
        fig_aerial("ivey-fig4-aerial-perspective.png"),
        fig_aperture("ivey-fig5-aperture.png"),
        fig_tree_shadow("ivey-fig6-tree-shadow.png"),
    ]
    for p in made:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} {size}"
        print(f"{os.path.basename(p)} {size} bytes")
    print("OK exit 0")


if __name__ == "__main__":
    main()
