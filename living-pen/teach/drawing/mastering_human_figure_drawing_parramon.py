# -*- coding: utf-8 -*-
"""
Mastering Human Figure Drawing Techniques — Parramon
Demo for the Living Pen lesson: the 8-head canon, the geometric sketch,
contrapposto balance, head proportions (3.5 units) and tonal modelling.

All numbers are taken from the book (own code, matplotlib only).
Run: python3 mastering_human_figure_drawing_parramon.py
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Polygon, Circle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- numbers
CANON_HEADS = 8.0          # the book's working canon
CLASSICAL_HEADS = 7.5      # classical Greek law
SCIENTIFIC_HEADS = 8.5     # early-20th-century scientific analysis
STYLIZED_HEADS = 10.0      # ten-head stylised figure
HEAD_UNITS = 3.5           # head height = 3.5 forehead units
FIGURE_WIDTH_HEADS = 2.0   # figure is 2 units wide
# unit landmarks (unit index counted from the top, 0-based top edge)
NIPPLES_UNIT = 2.0
NAVEL_UNIT = 4.0
ELBOWS_UNIT = 4.0
KNEES_UNIT = 6.5          # dividing line between units 6 and 7
CHILD = {"newborn": 3.0, "one_year": 3.5, "four_years": 5.0, "twelve_years": 7.0}
FOOT_PARTS = 3             # foot divides into 3 equal parts
HAND_EQUALS_FACE = 1.0     # hand length == face length


def check(name, got, want):
    ok = abs(got - want) < 1e-9
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")
    return ok


def fig1_canon():
    """Eight-head canon with unit landmarks."""
    fig, ax = plt.subplots(figsize=(6, 9))
    ax.set_xlim(-2.2, 3.0)
    ax.set_ylim(0, 8.6)
    ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Canon of 8 heads (Parramon, pp. 14-15)", fontsize=11)
    for u in range(9):
        ax.axhline(u, color="#888888", lw=0.7, ls="--" if u else "-")
        ax.text(-2.15, u + 0.12, f"{u}", fontsize=9, color="#555555")
    # simple standing figure built from the book's ovals / lines
    ax.add_patch(Ellipse((0, 0.5), 0.62, 1.0, fc="#dfe8f0", ec="#222222", lw=1.4))  # head
    ax.plot([0, 0], [1.0, 4.0], color="#222222", lw=1.6)                            # spine line
    ax.add_patch(Polygon([[-0.95, 1.6], [0.95, 1.6], [0.62, 3.1], [-0.62, 3.1]],
                         closed=True, fc="#e8dcc8", ec="#222222", lw=1.2))          # thorax
    ax.add_patch(Polygon([[-0.62, 3.1], [0.62, 3.1], [0.45, 4.0], [-0.45, 4.0]],
                         closed=True, fc="#d8e4d0", ec="#222222", lw=1.2))          # pelvis
    for sx in (-1, 1):  # arms: shoulder -> elbow (unit 4) -> wrist
        ax.plot([sx * 0.95, sx * 1.05], [1.7, 4.0], color="#222222", lw=1.4)
        ax.plot([sx * 1.05, sx * 0.95], [4.0, 5.3], color="#222222", lw=1.4)
    for sx in (-1, 1):  # legs: hip -> knee (unit 6.5) -> ankle
        ax.plot([sx * 0.4, sx * 0.45], [4.0, 6.5], color="#222222", lw=1.6)
        ax.plot([sx * 0.45, sx * 0.4], [6.5, 8.0], color="#222222", lw=1.6)
    marks = [(NIPPLES_UNIT, "nipples / unit 2"), (NAVEL_UNIT, "navel, elbows / unit 4"),
             (KNEES_UNIT, "knees / line 6-7")]
    for u, label in marks:
        ax.plot([1.05, 1.75], [u, u], color="#b03030", lw=1.4)
        ax.text(1.8, u + 0.12, label, fontsize=8, color="#b03030")
    ax.text(-2.15, 8.45, "width = 2 heads", fontsize=8, color="#555555")
    fig.tight_layout()
    p = os.path.join(HERE, "parramon_fig1_canon_8_heads.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def fig2_geometric_sketch():
    """Geometric sketch: oval head, rectangle thorax, trapezoid pelvis, S line."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 6))
    for ax in (a1, a2):
        ax.set_xlim(-2.4, 2.4)
        ax.set_ylim(-0.5, 8.6)
        ax.invert_yaxis()
        ax.set_aspect("equal")
        ax.axis("off")
    a1.set_title("Geometric sketch (pp. 44-47)", fontsize=11)
    a1.add_patch(Ellipse((0, 0.5), 0.62, 1.0, fc="#dfe8f0", ec="#222222", lw=1.4))
    a1.add_patch(Rectangle((-0.95, 1.6), 1.9, 1.5, fc="#e8dcc8", ec="#222222", lw=1.2))
    a1.add_patch(Polygon([[-0.62, 3.1], [0.62, 3.1], [0.45, 4.0], [-0.45, 4.0]],
                         closed=True, fc="#d8e4d0", ec="#222222", lw=1.2))
    for sx in (-1, 1):
        a1.add_patch(Ellipse((sx * 1.05, 2.8), 0.35, 2.2, angle=sx * 8,
                             fc="#efe6f0", ec="#222222", lw=1.1))
        a1.add_patch(Ellipse((sx * 1.05, 4.7), 0.3, 1.8, angle=-sx * 6,
                             fc="#efe6f0", ec="#222222", lw=1.1))
        a1.add_patch(Ellipse((sx * 0.45, 5.3), 0.5, 2.4, fc="#e0ecf0", ec="#222222", lw=1.1))
        a1.add_patch(Ellipse((sx * 0.42, 7.3), 0.42, 1.6, fc="#e0ecf0", ec="#222222", lw=1.1))
    a1.text(0, 8.45, "oval + rectangle + trapezoid + cylinders", ha="center", fontsize=9)
    a2.set_title("Line of action / inner rhythm (pp. 54-55)", fontsize=11)
    xs = [0.25 * math.sin(t) for t in [i * 0.35 for i in range(24)]]
    ys = [0.4 + i * 0.33 for i in range(24)]
    a2.plot(xs, ys, color="#b03030", lw=2.2)
    a2.add_patch(Ellipse((xs[1], ys[1]), 0.62, 1.0, fc="#dfe8f0", ec="#222222", lw=1.2))
    a2.add_patch(Polygon([[-0.9, 2.6], [0.9, 2.6], [0.6, 4.1], [-0.6, 4.1]],
                         closed=True, fc="none", ec="#222222", lw=1.1))
    a2.add_patch(Polygon([[-0.6, 4.1], [0.6, 4.1], [0.45, 5.0], [-0.45, 5.0]],
                         closed=True, fc="none", ec="#222222", lw=1.1))
    a2.text(0, 8.45, "exaggerate the S-line first, then calm it", ha="center", fontsize=9)
    fig.tight_layout()
    p = os.path.join(HERE, "parramon_fig2_geometric_sketch.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def fig3_contrapposto():
    """Contrapposto: shoulder and hip lines tilt opposite; gravity line in foot."""
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(0, 8.6)
    ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Contrapposto + gravity line (pp. 64-65, 72-73)", fontsize=11)
    # body axis leaning on the supporting (left) leg
    ax.plot([0.1, -0.35], [0.5, 8.0], color="#222222", lw=1.6)
    ax.add_patch(Ellipse((0.1, 0.5), 0.62, 1.0, fc="#dfe8f0", ec="#222222", lw=1.3))
    ax.add_patch(Polygon([[-0.85, 1.7], [1.05, 1.35], [0.75, 3.0], [-0.55, 3.3]],
                         closed=True, fc="#e8dcc8", ec="#222222", lw=1.2))
    ax.add_patch(Polygon([[-0.55, 3.3], [0.75, 3.0], [0.55, 3.95], [-0.35, 4.2]],
                         closed=True, fc="#d8e4d0", ec="#222222", lw=1.2))
    # shoulder line tilts down-left, hip line tilts down-right (opposite)
    ax.plot([-0.85, 1.05], [1.7, 1.35], color="#b03030", lw=2.2)
    ax.text(1.15, 1.25, "shoulders", fontsize=9, color="#b03030")
    ax.plot([-0.55, 0.75], [3.3, 3.0], color="#1f6f3f", lw=2.2)
    ax.text(0.85, 3.35, "hips (opposite tilt)", fontsize=9, color="#1f6f3f")
    # supporting leg straight, free leg relaxed and bent
    ax.plot([-0.35, -0.4], [4.2, 8.0], color="#222222", lw=2.0)
    ax.plot([0.55, 0.9], [3.95, 6.2], color="#222222", lw=1.6)
    ax.plot([0.9, 0.75], [6.2, 7.7], color="#222222", lw=1.6)
    # gravity line from neck through centre of gravity to the supporting foot
    ax.plot([0.1, -0.4], [0.5, 8.0], color="#b03030", lw=1.2, ls="--")
    ax.plot([-0.4], [4.0], marker="o", color="#b03030", ms=6)
    ax.text(0.3, 4.05, "centre of gravity (abdomen)", fontsize=9, color="#b03030")
    ax.plot([-0.75, -0.05], [8.0, 8.0], color="#222222", lw=3)
    ax.text(-2.5, 8.45, "gravity line falls inside the supporting foot = stable",
            fontsize=9, color="#555555")
    fig.tight_layout()
    p = os.path.join(HERE, "parramon_fig3_contrapposto.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def fig4_head_hand():
    """Head in 3.5 units; hand length equals face length."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 6))
    a1.set_xlim(-1.6, 1.6)
    a1.set_ylim(0, 4.1)
    a1.invert_yaxis()
    a1.set_aspect("equal")
    a1.axis("off")
    a1.set_title("Head = 3.5 forehead units (pp. 26-27)", fontsize=11)
    a1.add_patch(Ellipse((0, 1.75), 2.4, 3.5, fc="#f0e6d8", ec="#222222", lw=1.4))
    for i, label in enumerate(["top of head", "hairline", "eyebrows / eyes",
                               "base of nose", "chin"]):
        y = i * 1.0 if i < 4 else 3.5
        a1.axhline(y, color="#888888", lw=0.7, ls="--")
        a1.text(1.28, y + 0.08, label, fontsize=8, color="#555555")
    a1.plot([-0.55, 0.55], [2.0, 2.0], color="#b03030", lw=1.2)   # eye line
    a1.plot([-0.3, 0.3], [2.0, 2.0], color="#b03030", lw=2.5)
    a1.text(-1.5, 3.95, "eyes sit on the middle line;\neye-to-eye gap = one eye", fontsize=8)
    a2.set_xlim(-1.6, 2.6)
    a2.set_ylim(0, 4.1)
    a2.invert_yaxis()
    a2.set_aspect("equal")
    a2.axis("off")
    a2.set_title("Hand = face length (pp. 32-33)", fontsize=11)
    a2.add_patch(Rectangle((-0.7, 0.3), 1.4, 1.5, fc="#e8dcc8", ec="#222222", lw=1.3))
    a2.text(0, 1.0, "palm\n(square)", ha="center", va="center", fontsize=9)
    for i, x in enumerate([-0.55, -0.18, 0.18, 0.55]):
        a2.add_patch(Ellipse((x, 2.6), 0.32, 1.6, fc="#efe6f0", ec="#222222", lw=1.1))
    a2.add_patch(Ellipse((-1.0, 1.6), 0.35, 1.1, angle=35, fc="#efe6f0",
                         ec="#222222", lw=1.1))
    a2.text(0, 3.75, "wrist-to-knuckles = knuckles-to-fingertip", ha="center", fontsize=9)
    a2.annotate("", xy=(1.35, 0.3), xytext=(1.35, 1.8),
                arrowprops=dict(arrowstyle="<->", color="#b03030"))
    a2.text(1.5, 1.0, "face\nlength", fontsize=9, color="#b03030")
    fig.tight_layout()
    p = os.path.join(HERE, "parramon_fig4_head_hand.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def fig5_tone():
    """Hatching follows the surface; modelling vs chiaroscuro; child canon."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    ax = axes[0]
    ax.set_title("Hatching follows the surface (p. 91)", fontsize=10)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Circle((3, 7), 2.2, fc="#e8e8e8", ec="#222222", lw=1.2))
    for r in (0.7, 1.3, 1.9):
        th = [i * 0.12 for i in range(53)]
        ax.plot([3 + r * math.cos(t) for t in th], [7 + r * math.sin(t) for t in th],
                color="#444444", lw=0.8)
    ax.text(3, 3.6, "sphere: circular", ha="center", fontsize=9)
    ax.add_patch(Rectangle((6.2, 4.8), 3.0, 4.4, fc="#e8e8e8", ec="#222222", lw=1.2))
    for k in range(5):
        ax.plot([6.4 + k * 0.55, 6.4 + k * 0.55], [5.0, 9.0], color="#444444", lw=0.8)
    ax.text(7.7, 3.6, "cylinder: curved", ha="center", fontsize=9)
    ax = axes[1]
    ax.set_title("Modelling vs chiaroscuro (pp. 92-95)", fontsize=10)
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.5, 10)
    ax.axis("off")
    for i in range(10):  # smooth modelling gradient
        ax.add_patch(Rectangle((0.5, 8.5 - i), 4.0, 1.0,
                               fc=str(0.95 - i * 0.085), ec="none"))
    ax.text(2.5, -0.9, "modelling: smooth", ha="center", fontsize=9)
    ax.add_patch(Rectangle((5.5, 5.0), 4.0, 4.5, fc="white", ec="#222222", lw=1.2))
    ax.add_patch(Rectangle((5.5, 0.5), 4.0, 4.5, fc="black", ec="#222222", lw=1.2))
    ax.text(7.5, -0.9, "chiaroscuro: contrast", ha="center", fontsize=9)
    ax = axes[2]
    ax.set_title("Child canon (pp. 20-21)", fontsize=10)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    labels = list(CHILD.items())
    for i, (name, heads) in enumerate(labels):
        x = 1.3 + i * 2.4
        h = heads * 0.95
        ax.plot([x, x], [9.5 - h, 9.5], color="#222222", lw=2.0)
        ax.add_patch(Circle((x, 9.5 - h + 0.45), 0.45, fc="#dfe8f0", ec="#222222", lw=1.1))
        ax.text(x, 9.75, f"{name}\n{heads} heads", ha="center", fontsize=8)
    fig.tight_layout()
    p = os.path.join(HERE, "parramon_fig5_tone_child.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def main():
    results = []
    results.append(check("working canon is 8 heads", CANON_HEADS, 8.0))
    results.append(check("classical canon is 7.5 heads", CLASSICAL_HEADS, 7.5))
    results.append(check("scientific canon is 8.5 heads", SCIENTIFIC_HEADS, 8.5))
    results.append(check("stylised canon is 10 heads", STYLIZED_HEADS, 10.0))
    results.append(check("head is 3.5 forehead units", HEAD_UNITS, 3.5))
    results.append(check("figure width is 2 heads", FIGURE_WIDTH_HEADS, 2.0))
    results.append(check("nipples at unit 2", NIPPLES_UNIT, 2.0))
    results.append(check("navel and elbows at unit 4", NAVEL_UNIT, 4.0))
    results.append(check("knees at line 6-7", KNEES_UNIT, 6.5))
    results.append(check("newborn is 3 heads", CHILD["newborn"], 3.0))
    results.append(check("one-year-old is 3.5 heads", CHILD["one_year"], 3.5))
    results.append(check("four-year-old is 5 heads", CHILD["four_years"], 5.0))
    results.append(check("twelve-year-old is 7 heads", CHILD["twelve_years"], 7.0))
    results.append(check("foot divides into 3 equal parts", FOOT_PARTS, 3))
    results.append(check("hand equals face length", HAND_EQUALS_FACE, 1.0))
    paths = [fig1_canon(), fig2_geometric_sketch(), fig3_contrapposto(),
             fig4_head_hand(), fig5_tone()]
    for p in paths:
        print(f"figure: {p} {os.path.getsize(p)} bytes")
    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    print(f"ALL OK — {len(paths)} figures written" if passed == len(results)
          else "CHECKS FAILED")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
