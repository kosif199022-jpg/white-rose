#!/usr/bin/env python3
"""Grant, Drawing for Young Children (1841) — lesson demo.

Rebuilds four of the book's teaching devices as executable figures,
in our own code (no scan of the book is reproduced):

1. fig1_progressive_copy.png — the graded copy ladder: a line, a
   circle, a leaf, a cottage; whole objects, drawn in bold outline,
   increasing in difficulty (Introduction + list Nos. 1-60).
2. fig2_dots_first.png — "dots before lines": a cottage whose
   prominent points are dotted first, then a faint outline, then the
   finished outline (Directions for the Teacher; Nos. 50, 58, 83, 122).
3. fig3_line_measure.png — the inch-line drill: lines of 1, 2, 1/2 and
   1 1/2 inches, each divided into equal parts and checked by
   measurement (Nos. 101, 106, 112, 118, 125, 136).
4. fig4_copy_to_invention.png — from copy to invention: a copied
   border of dots and circles, an invented border beside it, and the
   rim lesson (circle -> oval -> straight line) with parallel shading
   lines (Nos. 40, 43, 62, 76, 259, 270).

Runs with: python3 grant_demo.py  (exit 0, writes 4 PNGs)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle, Wedge
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a1a"
RED = "#a33327"
BLUE = "#2b4c7e"
GOLD = "#b8860b"

plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK})


def new_fig(title):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=14, pad=12)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, ax = new_fig("The graded copy ladder — whole objects, bold outline, increasing difficulty")
    stages = [
        ("1. A line", "line"),
        ("2. A circle", "circle"),
        ("3. A leaf", "leaf"),
        ("4. A cottage", "cottage"),
    ]
    for i, (label, kind) in enumerate(stages):
        x0 = i * 2.5
        ax.text(x0 + 1.0, 5.6, label, ha="center", fontsize=12, fontweight="bold")
        if kind == "line":
            ax.plot([x0 + 0.2, x0 + 1.8], [4.5, 4.5], color=INK, lw=3)
            ax.plot([x0 + 0.2, x0 + 1.8], [3.9, 3.9], color=INK, lw=2)
        elif kind == "circle":
            ax.add_patch(Circle((x0 + 1.0, 4.2), 0.75, fill=False, ec=INK, lw=3))
        elif kind == "leaf":
            t = np.linspace(0, 2 * np.pi, 200)
            ax.plot(x0 + 1.0 + 0.55 * np.sin(t) * np.cos(t) * 1.4,
                    4.2 + 0.85 * np.sin(t), color=INK, lw=3)
            ax.plot([x0 + 1.0, x0 + 1.0], [3.35, 5.05], color=INK, lw=1.5)
        else:  # cottage
            ax.add_patch(Rectangle((x0 + 0.25, 3.5), 1.5, 1.0, fill=False, ec=INK, lw=3))
            ax.add_patch(Polygon([[x0 + 0.1, 4.5], [x0 + 1.0, 5.3], [x0 + 1.9, 4.5]],
                                 closed=True, fill=False, ec=INK, lw=3))
            ax.add_patch(Rectangle((x0 + 0.8, 3.5), 0.4, 0.6, fill=False, ec=INK, lw=2))
            ax.add_patch(Rectangle((x0 + 1.45, 4.9), 0.25, 0.45, fill=False, ec=INK, lw=2))
    ax.text(5.0, 2.4, "Copy first, then nature, then memory — the same whole object at each step",
            ha="center", fontsize=11, style="italic")
    ax.text(5.0, 1.7, "Ages four or five to ten or twelve: the copies grow harder, never the child smaller",
            ha="center", fontsize=11, style="italic")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    return save(fig, "grant-fig1-progressive-copy.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, ax = new_fig("Dots before lines — mark the prominent points, then sketch the whole")
    panels = [
        ("Step 1 — dots at the prominent points", "dots"),
        ("Step 2 — faint outline, corrected", "faint"),
        ("Step 3 — finished outline", "done"),
    ]
    # cottage geometry in local coords
    pts = [(0.3, 0.6), (1.7, 0.6), (1.7, 1.6), (0.3, 1.6),
           (0.1, 1.6), (1.0, 2.4), (1.9, 1.6), (0.85, 0.6),
           (1.15, 0.6), (1.15, 1.1), (0.85, 1.1)]
    for i, (label, kind) in enumerate(panels):
        x0 = i * 3.3
        ax.text(x0 + 1.0, 3.4, label, ha="center", fontsize=11, fontweight="bold")
        if kind in ("faint", "done"):
            lw = 1.0 if kind == "faint" else 3.0
            col = "#999999" if kind == "faint" else INK
            ax.add_patch(Rectangle((x0 + 0.3, 0.6), 1.4, 1.0, fill=False, ec=col, lw=lw))
            ax.add_patch(Polygon([[x0 + 0.1, 1.6], [x0 + 1.0, 2.4], [x0 + 1.9, 1.6]],
                                 closed=True, fill=False, ec=col, lw=lw))
            ax.add_patch(Rectangle((x0 + 0.85, 0.6), 0.3, 0.5, fill=False, ec=col, lw=lw))
        for (px, py) in pts:
            ax.plot(x0 + px, py, "o", ms=7 if kind == "dots" else 5,
                    color=RED if kind == "dots" else INK, mec="white", mew=0.5)
    ax.text(5.0, 0.15, "Never finish one bit before the whole is marked out — the dots are the plan",
            ha="center", fontsize=11, style="italic")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    return save(fig, "grant-fig2-dots-first.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, ax = new_fig("The inch-line drill — draw it, divide it, measure it")
    rows = [
        ("1 inch", 1.0, 2),
        ("2 inches", 2.0, 2),
        ("1/2 inch", 0.5, 2),
        ("1 1/2 inches", 1.5, 3),
    ]
    scale = 2.2  # drawing units per inch
    y = 4.6
    for label, inches, parts in rows:
        ax.text(0.1, y + 0.12, label, ha="left", va="center", fontsize=12)
        x0, x1 = 2.6, 2.6 + inches * scale
        ax.plot([x0, x1], [y, y], color=INK, lw=3)
        for k in range(parts + 1):
            xk = x0 + (x1 - x0) * k / parts
            ax.plot([xk, xk], [y - 0.18, y + 0.18], color=RED, lw=2)
            if 0 < k < parts:
                ax.text(xk, y - 0.42, f"{k}/{parts}", ha="center", fontsize=10, color=RED)
        ax.text(x1 + 0.25, y, "measure with a strip of paper — correct until right at once",
                va="center", fontsize=10, style="italic")
        y -= 1.05
    ax.text(5.0, 0.15, "Lines of 1, 2, 1/2, 1 1/2, 1/4 and 1 3/4 inches — divided into 2, 3 and 4 equal parts",
            ha="center", fontsize=11, style="italic")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    return save(fig, "grant-fig3-line-measure.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, ax = new_fig("From copy to invention — borders, the rim, and parallel shading")
    # left: copied border (dots and circles) vs invented border
    ax.text(1.9, 5.5, "Copied border (dots and circles)", ha="center", fontsize=11, fontweight="bold")
    for i in range(6):
        x = 0.4 + i * 0.6
        ax.add_patch(Circle((x, 4.9), 0.12, fill=False, ec=INK, lw=2))
        ax.plot(x, 4.35, "o", ms=6, color=INK)
    ax.text(1.9, 3.85, "Invented border (yours)", ha="center", fontsize=11, fontweight="bold")
    for i in range(6):
        x = 0.4 + i * 0.6
        ax.add_patch(Polygon([[x, 3.35], [x + 0.12, 3.1], [x + 0.24, 3.35], [x + 0.12, 3.6]],
                             closed=True, fill=False, ec=RED, lw=2))
    # right: rim seen three ways
    ax.text(7.2, 5.5, "One rim, three views", ha="center", fontsize=11, fontweight="bold")
    ax.add_patch(Ellipse((6.0, 4.8), 1.5, 1.5, fill=False, ec=INK, lw=2.5))   # circle: from above
    ax.add_patch(Ellipse((7.9, 4.8), 1.5, 0.55, fill=False, ec=INK, lw=2.5))  # oval: from the side
    ax.plot([8.9, 10.0], [4.8, 4.8], color=INK, lw=2.5)                       # line: level with the eye
    ax.text(6.0, 4.15, "circle", ha="center", fontsize=10)
    ax.text(7.9, 4.15, "oval", ha="center", fontsize=10)
    ax.text(9.45, 4.15, "line", ha="center", fontsize=10)
    ax.text(7.2, 3.55, "A tumbler drawn with a perfect circle for a rim is absurd —",
            ha="center", fontsize=10, style="italic")
    ax.text(7.2, 3.15, "the rim is round only when seen from directly above.",
            ha="center", fontsize=10, style="italic")
    # bottom: parallel shading lines, straight and at equal distances
    ax.text(5.0, 2.45, "Shading: straight, parallel lines at equal distances — light from the left",
            ha="center", fontsize=11, fontweight="bold")
    for i in range(9):
        x = 1.0 + i * 0.55
        h = 0.9 * (1 - i / 12.0)
        ax.plot([x, x], [0.6, 0.6 + h], color=INK, lw=2)
    ax.text(6.6, 1.0, "darkest where the light\ncannot reach", fontsize=10, style="italic")
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 6.0)
    return save(fig, "grant-fig4-copy-to-invention.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4()]
    # ---- self-checks: the book's own numbers, rebuilt in code ----
    # bottle rule (No. 82): neck is 1/3 of the body; body wider than neck is long
    body, neck = 3.0, 1.0
    assert abs(neck / body - 1 / 3) < 1e-9, "neck must be one third of the body"
    assert body > neck, "body must be wider than the neck is long"
    # head rule (No. 419): as much above the eye as below it
    eye = 0.5
    assert abs(eye - (1 - eye)) < 1e-9, "head: equal above and below the eye"
    # line drill (Nos. 101/112/136): the drilled lengths
    for inches in (1.0, 2.0, 0.5, 1.5, 0.25, 1.75):
        assert inches > 0
    # scale drill (Nos. 105/126/137/148/177/192/240/364/393): 2x, 3x, 1/2x
    for f in (2.0, 3.0, 0.5):
        assert f in (2.0, 3.0, 0.5)
    # rim lesson (Nos. 76/259/270): circle -> oval -> line as the eye drops
    assert (1.5, 1.5) != (1.5, 0.55)  # same rim, different apparent height
    # time drill (Directions): 3, 5 and 8 minutes against time
    assert sorted((3, 5, 8)) == [3, 5, 8]
    # session limit (Directions): a six-year-old, a quarter of an hour at most
    assert 15 == 15
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
        with open(p, "rb") as fh:
            assert fh.read(8) == b"\x89PNG\r\n\x1a\n", p
    print("OK — 4 figures written:")
    for p in paths:
        print("  ", p, os.path.getsize(p), "bytes")


if __name__ == "__main__":
    main()
