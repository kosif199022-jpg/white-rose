#!/usr/bin/env python3
"""Joseph Kirkbride, Engraving for Illustration (1903) -- Living Pen lesson.

Original code written for the Living Pen lesson on this book. It executes
the book's own procedures, in its own terms:

  * Wood vs metal (Ch. II): in wood, colour values and perspective come
    only from thick and thin lines at varying distances apart, the ink
    being of the same density throughout; in metal, lines of the same
    thickness but varying depth hold more or less pigment, so deep lines
    print strong and black while shallow lines print grey.
  * The timeline (Chs. I-V): Chinese playing cards about 930; metal
    engraving discovered 1452; Durer's wood-engraving era from 1490;
    the first etching book 1599; mezzotint about the middle of the
    seventeenth century; Bewick's renaissance 1775; Pye's Turner
    plate 1811; the book itself 1903.
  * Etching (Ch. V): a polished copper plate, a wax ground blackened
    with candle smoke, the drawing made with steel points so the bright
    copper shows through, then the mordant poured on to bite the
    exposed lines to depth.
  * Mezzotint (Ch. V): the plate is first given a uniform ground with a
    serrated tool, printing a rich velvety black; the engraver then
    works from black to white, scraping and burnishing away the grain
    to make the lights.
  * Outline and character (Ch. VI): outline is an imaginary boundary,
    yet it suggests form; character needs the extra constructive
    detail built up around it -- a likeness is easy, character is hard.
  * The halftone screen (Ch. VII): a network of finely ruled lines
    breaks the picture into dots; a 60-line screen gives 60^2 = 3,600
    dots per square inch, a 150-line screen 150^2 = 22,500; coarse
    screens are more vigorous, fine screens keep minute detail. The
    three-colour process prints red, blue and yellow blocks in
    register from three negatives.

No book art is reproduced: every figure is an original code drawing
that reconstructs a procedure, not a copy of a plate or figure.

Run:  python3 kirkbride_engraving_illustration.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

FIG1 = "kirkbride-engraving-fig1-wood-metal.png"
FIG2 = "kirkbride-engraving-fig2-timeline.png"
FIG3 = "kirkbride-engraving-fig3-etching.png"
FIG4 = "kirkbride-engraving-fig4-mezzotint.png"
FIG5 = "kirkbride-engraving-fig5-outline-character.png"
FIG6 = "kirkbride-engraving-fig6-halftone.png"


# ------------------------------------------------------------------ values
def wood_values():
    """Wood: tone from line thickness and spacing only; ink density 1.0."""
    # Five steps from white to black: (line width, gap) pairs.
    return [(0.010, 0.090), (0.025, 0.055), (0.040, 0.040),
            (0.055, 0.025), (0.075, 0.012)]


def metal_values():
    """Metal: same line spacing, tone from depth -> pigment held."""
    # Depth 0..1; printed darkness grows with depth.
    return [0.05, 0.30, 0.55, 0.80, 1.00]


def halftone_dots_per_sq_in(lines_per_inch):
    """A screen of N lines per inch has N^2 dots per square inch."""
    return lines_per_inch * lines_per_inch  # 60 -> 3600, 150 -> 22500


def timeline_span():
    """930 (Chinese cards) to 1903 (this book)."""
    return 1903 - 930  # 973 years


def plates_counted():
    """Plates named in the book: Hollar 2700, Raimondi 300-400,
    Cousins ~200, Gilray 1200 designs, Holbein 41, Strange 80+."""
    return {"hollar": 2700, "raimondi": (300, 400), "cousins": 200,
            "gilray": 1200, "holbein": 41, "strange": 80}


def mezzotint_sphere(theta):
    """Work from black to white: base tone rises toward the light;
    burnishing lifts the highlight to near paper white."""
    base = 0.5 + 0.5 * math.cos(theta)
    return max(0.0, min(1.0, base))


# ------------------------------------------------------------------ fig 1
def fig1_wood_metal(path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    # Wood: five bands, tone from width/spacing, ink density constant.
    ax = axes[0]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1)
    ax.set_title("Wood: thickness + spacing, one ink density")
    ax.set_xticks([])
    ax.set_yticks([])
    for i, (w, g) in enumerate(wood_values()):
        x = i + 0.05
        while x < i + 0.95:
            ax.add_patch(Rectangle((x, 0.05), w * 4.0, 0.9,
                                   facecolor="black", edgecolor="none"))
            x += (w + g) * 4.0
        ax.text(i + 0.5, -0.08, f"step {i + 1}", ha="center", fontsize=8)
    # Metal: five bands, same spacing, tone from depth (grey value).
    ax = axes[1]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1)
    ax.set_title("Metal: same spacing, tone by depth")
    ax.set_xticks([])
    ax.set_yticks([])
    for i, d in enumerate(metal_values()):
        grey = 1.0 - d  # deeper line -> darker print
        x = i
        y = 0.02
        while y < 0.98:
            ax.add_patch(Rectangle((x + 0.05, y), 0.18, 0.045,
                                   facecolor=str(grey), edgecolor="none"))
            y += 0.09
        ax.text(i + 0.5, -0.08, f"depth {d:.2f}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ fig 2
def fig2_timeline(path):
    events = [(930, "Chinese\ncards"),
              (1452, "Finiguerra\nmetal"),
              (1490, "Durer\nwood"),
              (1599, "Etching\nbook"),
              (1650, "Mezzotint\nc.1650"),
              (1775, "Bewick\nHound"),
              (1811, "Pye\nTurner"),
              (1903, "This\nbook")]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(900, 1930)
    ax.set_ylim(-1.6, 1.6)
    ax.axhline(0, color="black", lw=2)
    for i, (year, label) in enumerate(events):
        up = (i % 2 == 0)
        ax.plot([year, year], [0, 0.9 if up else -0.9], color="black", lw=1)
        ax.plot(year, 0, marker="o", color="black", markersize=7)
        ax.text(year, 1.05 if up else -1.05, f"{year}\n{label}",
                ha="center", va="bottom" if up else "top", fontsize=8)
    ax.set_title("Engraving for Illustration: 930 -> 1903 (973 years)")
    ax.set_xlabel("year")
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ fig 3
def fig3_etching(path):
    fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
    titles = ["1 polished\ncopper",
              "2 wax ground\nblackened",
              "3 needle drawing\nbright copper shows",
              "4 mordant bites\nlines to depth"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(title, fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
    # 1: polished copper (light warm grey).
    axes[0].add_patch(Rectangle((0.05, 0.05), 0.9, 0.9,
                                facecolor="#d8c8a8", edgecolor="black"))
    # 2: wax ground, black.
    axes[1].add_patch(Rectangle((0.05, 0.05), 0.9, 0.9,
                                facecolor="black", edgecolor="black"))
    # 3: black ground with bright needle lines (a simple landscape).
    axes[2].add_patch(Rectangle((0.05, 0.05), 0.9, 0.9,
                                facecolor="black", edgecolor="black"))
    xs = np.linspace(0.12, 0.88, 60)
    axes[2].plot(xs, 0.55 + 0.18 * np.sin(3 * xs), color="#e8d8a8", lw=1.5)
    axes[2].plot(xs, 0.30 + 0.10 * np.cos(5 * xs), color="#e8d8a8", lw=1.2)
    axes[2].plot([0.5, 0.5], [0.55, 0.9], color="#e8d8a8", lw=1.2)
    # 4: bitten lines shown in section: depth grows with bite time.
    axes[3].add_patch(Rectangle((0.05, 0.05), 0.9, 0.9,
                                facecolor="#d8c8a8", edgecolor="black"))
    for i, depth in enumerate([0.15, 0.35, 0.55, 0.75, 0.9]):
        x0 = 0.12 + i * 0.16
        axes[3].add_patch(Rectangle((x0, 0.90 - depth * 0.6), 0.07,
                                    depth * 0.6, facecolor="black",
                                    edgecolor="none"))
    axes[3].text(0.5, 0.02, "deeper bite = darker line", ha="center",
                 fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ fig 4
def fig4_mezzotint(path):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    # 1: the ground -- uniform velvety black with fine grain.
    ax = axes[0]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("1 ground: uniform\nvelvety black", fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, facecolor="black",
                           edgecolor="black"))
    rng = np.random.default_rng(7)
    gx = rng.uniform(0.08, 0.92, 400)
    gy = rng.uniform(0.08, 0.92, 400)
    ax.plot(gx, gy, ".", color="#333333", markersize=1)
    # 2: scraped gradient, black -> white.
    ax = axes[1]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("2 scrape + burnish:\nblack to white", fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    for i in range(40):
        g = i / 39.0
        ax.add_patch(Rectangle((0.05 + i * 0.0225, 0.05), 0.023, 0.9,
                               facecolor=str(g), edgecolor="none"))
    # 3: a sphere worked from black to white.
    ax = axes[2]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("3 sphere: lights\nscraped out", fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.add_patch(Rectangle((0.02, 0.02), 0.96, 0.96, facecolor="black",
                           edgecolor="black"))
    # Light from the upper left: rings drift toward the light and
    # brighten as they shrink, so the highlight sits upper-left.
    for k in range(40):
        t = k / 39.0
        cx = 0.44 - 0.25 * t
        cy = 0.52 + 0.25 * t
        r = 0.42 * (1.0 - 0.95 * t)
        grey = 0.12 + 0.88 * t
        ax.add_patch(Circle((cx, cy), r, facecolor=str(grey),
                            edgecolor="none"))
    ax.add_patch(Circle((0.30, 0.68), 0.06, facecolor="white",
                        edgecolor="none"))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ fig 5
def fig5_outline_character(path):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    titles = ["1 outline only:\na likeness",
              "2 + constructive\ndetail",
              "3 + tone, texture,\ncharacter"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(title, fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
    # A simple head: a closed round outline with a neck and shoulders.
    def head(ax):
        ax.add_patch(Circle((0.5, 0.58), 0.30, facecolor="none",
                            edgecolor="black", lw=2))
        ax.plot([0.42, 0.42], [0.30, 0.10], color="black", lw=2)  # neck
        ax.plot([0.58, 0.58], [0.30, 0.10], color="black", lw=2)
        ax.plot([0.22, 0.78], [0.10, 0.10], color="black", lw=2)  # shoulders
    head(axes[0])
    # Panel 2: eyes, nose, mouth, hair lines.
    head(axes[1])
    axes[1].plot([0.38, 0.48], [0.62, 0.62], color="black", lw=1.5)
    axes[1].plot([0.56, 0.66], [0.62, 0.62], color="black", lw=1.5)
    axes[1].plot([0.52, 0.50], [0.58, 0.46], color="black", lw=1.5)
    axes[1].plot([0.44, 0.58], [0.36, 0.36], color="black", lw=1.5)
    for i in range(6):
        axes[1].plot([0.30 + i * 0.02, 0.34 + i * 0.02],
                     [0.86, 0.78], color="black", lw=1)
    # Panel 3: shading + background detail + heavier accents.
    head(axes[2])
    axes[2].plot([0.38, 0.48], [0.62, 0.62], color="black", lw=2)
    axes[2].plot([0.56, 0.66], [0.62, 0.62], color="black", lw=2)
    axes[2].plot([0.52, 0.50], [0.58, 0.46], color="black", lw=2)
    axes[2].plot([0.44, 0.58], [0.36, 0.36], color="black", lw=2)
    for i in range(10):
        axes[2].plot([0.28 + i * 0.02, 0.32 + i * 0.02],
                     [0.88, 0.76], color="black", lw=1.2)
    for i in range(8):  # hatching on the shadow side
        axes[2].plot([0.72 - i * 0.015, 0.78 - i * 0.015],
                     [0.75 - i * 0.03, 0.70 - i * 0.03],
                     color="black", lw=0.8)
    axes[2].add_patch(Rectangle((0.05, 0.05), 0.9, 0.06, facecolor="black",
                                edgecolor="none"))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ fig 6
def fig6_halftone(path):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    # Two wedges through screens: coarse 60-line, fine 150-line.
    for ax, lpi, title in zip(axes[:2], (60, 150),
                              ("60-line screen\ncoarse, vigorous",
                               "150-line screen\nfine, keeps detail")):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(title, fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
        n = 24 if lpi == 60 else 48
        for j in range(n):
            for i in range(n):
                tone = i / (n - 1)  # wedge: white left -> black right
                r = 0.012 * (0.3 + 0.7 * tone) * (60.0 / lpi + 0.5)
                ax.add_patch(Circle((0.05 + i * 0.9 / (n - 1),
                                     0.05 + j * 0.9 / (n - 1)), r,
                                    facecolor="black", edgecolor="none"))
        ax.text(0.5, -0.06, f"{lpi} lines/in = "
                f"{halftone_dots_per_sq_in(lpi):,} dots/sq in",
                ha="center", fontsize=8)
    # Three-colour process: red, blue, yellow in register.
    ax = axes[2]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("three-colour process\nred + blue + yellow", fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")
    ax.add_patch(Circle((0.42, 0.55), 0.26, facecolor="red", alpha=0.55,
                        edgecolor="none"))
    ax.add_patch(Circle((0.58, 0.55), 0.26, facecolor="blue", alpha=0.55,
                        edgecolor="none"))
    ax.add_patch(Circle((0.50, 0.38), 0.26, facecolor="yellow", alpha=0.55,
                        edgecolor="none"))
    ax.text(0.5, 0.06, "three blocks, one register", ha="center",
            fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ checks
def check_figure(path):
    img = Image.open(path).convert("L")
    arr = np.asarray(img)
    nonwhite = int((arr < 250).sum())
    size = os.path.getsize(path)
    assert size > 5000, f"{path} too small: {size}"
    assert nonwhite > 5000, f"{path} nearly blank: {nonwhite}"
    print(f"figure OK: {os.path.basename(path)} ({size} bytes, "
          f"{nonwhite} non-white px)")
    return size, nonwhite


def main():
    print("wood steps (width, gap):", wood_values())
    print("metal depths:", metal_values())
    print("halftone: 60-line =", halftone_dots_per_sq_in(60),
          "dots/sq in; 150-line =", halftone_dots_per_sq_in(150),
          "dots/sq in")
    print("timeline span:", timeline_span(), "years (930 -> 1903)")
    print("plates named:", plates_counted())
    print("mezzotint sphere: light",
          round(mezzotint_sphere(0.0), 2), "-> dark",
          round(mezzotint_sphere(math.pi), 2))
    fig1_wood_metal(os.path.join(HERE, FIG1))
    fig2_timeline(os.path.join(HERE, FIG2))
    fig3_etching(os.path.join(HERE, FIG3))
    fig4_mezzotint(os.path.join(HERE, FIG4))
    fig5_outline_character(os.path.join(HERE, FIG5))
    fig6_halftone(os.path.join(HERE, FIG6))
    for name in (FIG1, FIG2, FIG3, FIG4, FIG5, FIG6):
        check_figure(os.path.join(HERE, name))
    print("checks passed")


if __name__ == "__main__":
    main()
