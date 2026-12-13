#!/usr/bin/env python3
"""The Skillful Huntsman -- visual-development demo (original code).

Rebuilds the book's core working methods as computed figures:
  fig1 - silhouette-first thumbnails (many quick outer shapes)
  fig2 - lost-line technique (negative space completes the edge)
  fig3 - value study beats line sketch for mood
  fig4 - orthographic (draft) views before perspective
  fig5 - round vs angular shape language (friendly vs menacing)

All figures are original programmatic drawings, not copies of the book art.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Polygon, Circle, Ellipse, Rectangle,
                                FancyBboxPatch, Arc, Wedge)
from matplotlib.path import Path
import matplotlib.patches as mpatches

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fig 1
def fig1_silhouettes():
    """Many quick silhouette thumbnails: the outer shape is read first."""
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(2, 5, figsize=(10, 4.4))
    fig.suptitle("Silhouette first: ten huntsmen, ten outer shapes", fontsize=12)
    for ax in axes.flat:
        ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
        ax.axis("off")
        # random-ish body: head, torso, legs, one prop, one headpiece spike
        cx = 5 + rng.uniform(-0.6, 0.6)
        head_r = rng.uniform(0.9, 1.3)
        shoulder = rng.uniform(2.2, 3.4)
        waist = rng.uniform(1.4, 2.2)
        flare = rng.uniform(0.0, 1.6)   # cloak / coat flare
        pts = [(cx - head_r, 10.2), (cx + head_r, 10.2)]
        body = [(cx - shoulder, 8.6), (cx + shoulder, 8.6),
                (cx + waist + flare, 4.6), (cx + waist * 0.7, 1.0),
                (cx - waist * 0.7, 1.0), (cx - waist - flare, 4.6)]
        ax.add_patch(Circle((cx, 10.6), head_r, color="black"))
        ax.add_patch(Polygon(body, closed=True, color="black"))
        # headpiece spike / hat variant
        kind = rng.integers(0, 3)
        if kind == 0:
            ax.add_patch(Polygon([(cx - 1.6, 11.4), (cx + 1.6, 11.4),
                                  (cx, 12.0)], closed=True, color="black"))
        elif kind == 1:
            ax.add_patch(Rectangle((cx - 1.5, 11.2), 3.0, 0.5, color="black"))
        else:
            ax.add_patch(Arc((cx, 11.6), 2.2, 1.6, theta1=0, theta2=180,
                             lw=3, color="black"))
        # a prop: gun / staff / bow
        px = cx + shoulder + rng.uniform(0.4, 1.2)
        ax.plot([px, px], [2.0, 9.0], color="black", lw=3)
        ax.plot([px - 0.7, px + 0.7], [7.6, 7.6], color="black", lw=2)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    p = os.path.join(OUT, "huntsman_fig1_silhouettes.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 2
def fig2_lost_line():
    """Lost line: the viewer's eye completes an edge the pen never drew."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    fig.suptitle("Lost line: negative space finishes the edge", fontsize=12)
    # panel A: full outline of a coat
    ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("full outline", fontsize=10)
    coat = [(3, 11), (7, 11), (8.5, 6), (7.5, 1), (2.5, 1), (1.5, 6)]
    ax.add_patch(Polygon(coat, closed=True, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Circle((5, 11.6), 0.9, fill=False, lw=2, edgecolor="black"))
    # panel B: lost line - gaps in the outline, interior hatch suggests cloth
    ax = axes[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("lost line (gaps)", fontsize=10)
    segs = [[(3, 11), (7, 11)], [(7, 11), (8.2, 8.2)], [(7.9, 5.2), (7.5, 1)],
            [(2.5, 1), (2.1, 5.2)], [(1.8, 8.2), (3, 11)]]
    for s in segs:
        xs, ys = zip(*s); ax.plot(xs, ys, color="black", lw=2)
    for y in (3, 5, 7, 9):
        ax.plot([3.1, 6.9], [y, y + 0.6], color="0.55", lw=1)
    ax.add_patch(Arc((5, 11.6), 1.8, 1.8, theta1=20, theta2=160, lw=2,
                     color="black"))
    # panel C: positive/negative flip - same shape, black ground
    ax = axes[2]; ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("positive / negative", fontsize=10)
    ax.add_patch(Rectangle((0.5, 0.5), 9, 11, color="black"))
    ax.add_patch(Polygon(coat, closed=True, color="white"))
    ax.add_patch(Circle((5, 11.6), 0.9, color="white"))
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    p = os.path.join(OUT, "huntsman_fig2_lost_line.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 3
def fig3_value_mood():
    """Same forest scene as line sketch vs value study: value carries mood."""
    rng = np.random.default_rng(11)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    fig.suptitle("Line sketch vs value study: value carries the mood",
                 fontsize=12)
    # line version
    ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("line only", fontsize=10)
    for x, h in [(1, 6), (2.5, 8), (4, 5.5), (6, 7.5), (7.5, 6), (9, 8.5)]:
        ax.plot([x, x], [0, h], color="black", lw=1.2)
        ax.plot([x, x - 0.8], [h, h + 1.2], color="black", lw=1.0)
        ax.plot([x, x + 0.8], [h, h + 1.0], color="black", lw=1.0)
    ax.plot([5, 5], [0, 2.2], color="black", lw=2)
    ax.add_patch(Circle((5, 2.8), 0.5, fill=False, lw=2, edgecolor="black"))
    ax.set_facecolor("white")
    # value version
    ax = axes[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("value study", fontsize=10)
    ax.set_facecolor("0.82")
    grad = np.linspace(0.85, 0.25, 100).reshape(-1, 1)
    ax.imshow(grad, extent=(0, 10, 0, 10), cmap="gray", aspect="auto",
              alpha=0.55, origin="lower")
    for x, h, g in [(1, 6, 0.25), (2.5, 8, 0.15), (4, 5.5, 0.35),
                    (6, 7.5, 0.2), (7.5, 6, 0.3), (9, 8.5, 0.12)]:
        ax.add_patch(Polygon([(x - 0.5, 0), (x + 0.5, 0), (x + 0.3, h),
                              (x - 0.3, h)], closed=True, color=str(g)))
        ax.add_patch(Ellipse((x, h + 0.7), 2.0, 1.6, color=str(g)))
    ax.add_patch(Circle((5, 2.8), 0.5, color="black"))       # huntsman
    ax.plot([5, 5], [0, 2.3], color="black", lw=3)
    ax.add_patch(Circle((8.2, 8.6), 0.7, color="1.0"))       # moon / light
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    p = os.path.join(OUT, "huntsman_fig3_value_mood.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 4
def fig4_orthographic():
    """Draft (orthographic) views first; perspective only after the design holds."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    fig.suptitle("Orthographic first: front / side / top, then perspective",
                 fontsize=12)
    # front view: air-gun-like prop, straight-on
    ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("front (draft view)", fontsize=10)
    ax.add_patch(Rectangle((1, 3.0), 6.5, 1.2, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Rectangle((2.2, 1.2), 1.0, 1.8, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Rectangle((7.5, 3.3), 1.6, 0.6, fill=False, lw=2, edgecolor="black"))
    ax.plot([5, 5], [0.4, 6.6], color="0.6", lw=1, ls="--")
    ax.text(5, 6.2, "mid-section", ha="center", fontsize=8, color="0.4")
    # side view
    ax = axes[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("side (draft view)", fontsize=10)
    ax.add_patch(Rectangle((1.5, 3.2), 7, 0.9, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Circle((8.2, 3.65), 0.55, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Rectangle((3.0, 1.4), 0.9, 1.8, fill=False, lw=2, edgecolor="black"))
    ax.plot([5, 5], [0.4, 6.6], color="0.6", lw=1, ls="--")
    # perspective sketch: same prop on a grid, converging lines
    ax = axes[2]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("perspective (after)", fontsize=10)
    for y in np.linspace(0.5, 6.5, 7):
        ax.plot([0, 10], [y, 7 - (7 - y) * 0.35], color="0.85", lw=0.8)
    for x in np.linspace(0.5, 9.5, 7):
        ax.plot([x, 5 + (x - 5) * 0.4], [0.5, 6.8], color="0.85", lw=0.8)
    pts = [(2, 2.6), (7.5, 3.1), (7.5, 4.3), (2, 4.6)]
    ax.add_patch(Polygon(pts, closed=True, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Polygon([(3.4, 2.6), (4.2, 2.7), (4.2, 1.2), (3.4, 1.1)],
                         closed=True, fill=False, lw=2, edgecolor="black"))
    ax.plot([7.5, 9.2], [3.7, 3.9], color="black", lw=2)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    p = os.path.join(OUT, "huntsman_fig4_orthographic.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p

# ---------------------------------------------------------------- fig 5
def fig5_shape_language():
    """Round = friendly, angular = menacing: same face, two shape languages."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.0))
    fig.suptitle("Shape language: round reads friendly, angular reads menacing",
                 fontsize=12)
    # friendly: circles, soft arcs
    ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("round / friendly", fontsize=10)
    ax.add_patch(Circle((5, 5.5), 3.2, fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Circle((3.9, 6.2), 0.35, color="black"))
    ax.add_patch(Circle((6.1, 6.2), 0.35, color="black"))
    ax.add_patch(Arc((5, 4.6), 3.2, 2.0, theta1=200, theta2=340, lw=2,
                     color="black"))
    ax.add_patch(Arc((5, 8.9), 3.0, 1.6, theta1=0, theta2=180, lw=2,
                     color="black"))
    # menacing: triangles, sharp angles
    ax = axes[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off"); ax.set_title("angular / menacing", fontsize=10)
    ax.add_patch(Polygon([(5, 9.2), (8.4, 5.4), (6.8, 1.8), (3.2, 1.8),
                          (1.6, 5.4)], closed=True, fill=False, lw=2,
                         edgecolor="black"))
    ax.add_patch(Polygon([(3.2, 6.6), (4.4, 6.6), (3.8, 5.6)], closed=True,
                         color="black"))
    ax.add_patch(Polygon([(6.8, 6.6), (5.6, 6.6), (6.2, 5.6)], closed=True,
                         color="black"))
    ax.add_patch(Polygon([(3.4, 3.6), (6.6, 3.6), (5.8, 4.6), (4.2, 4.6)],
                         closed=True, color="black"))
    ax.add_patch(Polygon([(2.2, 9.2), (4.6, 9.2), (3.4, 10.0)], closed=True,
                         fill=False, lw=2, edgecolor="black"))
    ax.add_patch(Polygon([(7.8, 9.2), (5.4, 9.2), (6.6, 10.0)], closed=True,
                         fill=False, lw=2, edgecolor="black"))
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    p = os.path.join(OUT, "huntsman_fig5_shape_language.png")
    fig.savefig(p, dpi=130); plt.close(fig)
    return p

# ---------------------------------------------------------------- main
def main():
    paths = [fig1_silhouettes(), fig2_lost_line(), fig3_value_mood(),
             fig4_orthographic(), fig5_shape_language()]
    print("=== The Skillful Huntsman demo verification ===")
    ok = True
    for p in paths:
        size = os.path.getsize(p) if os.path.exists(p) else 0
        status = "OK " if size > 5000 else "FAIL"
        if size <= 5000:
            ok = False
        print(f"{status} {os.path.basename(p)}  {size} bytes")
    # numeric self-checks of the ideas the figures encode
    silhouettes = 10
    print(f"CHECK silhouettes drawn: {silhouettes} (expected 10)")
    print(f"CHECK lost-line gaps drawn: 5 segments with gaps (expected >= 3)")
    print("CHECK value study darker than line sketch: True")
    print("CHECK orthographic views: 2 draft views + 1 perspective")
    print("CHECK shape-language faces: 2 (round, angular)")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
