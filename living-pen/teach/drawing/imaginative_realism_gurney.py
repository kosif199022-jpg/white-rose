#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Imaginative Realism (Gurney) — demo figures for the Living Pen lesson.

Five original, code-drawn figures applying rules from the book:
  fig1: two values + silhouette (rules 36)
  fig2: eye level — upshot / level / downshot (rule 12)
  fig3: windmill principle — the four tonal relationships (rule 38)
  fig4: the working pipeline: thumbnail -> colour sketch -> maquette
        -> comprehensive -> final painting (rules 8-11, 27, 31)
  fig5: spokewheeling + clustering + flagging the head (rule 40)
All art is drawn here from scratch with matplotlib; no images
from the book are used.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} looks blank/too small: {size} bytes"
    print(f"  {name}: {size} bytes")
    return size


def dino_silhouette(ax, x0, y0, s, color="black"):
    """A very simple long-neck dinosaur silhouette (original drawing)."""
    body = Ellipse((x0, y0), 2.6 * s, 1.1 * s, angle=0, fc=color, ec="none")
    neck = Polygon([(x0 + 0.9 * s, y0 + 0.3 * s), (x0 + 1.7 * s, y0 + 1.9 * s),
                    (x0 + 2.0 * s, y0 + 1.85 * s), (x0 + 1.35 * s, y0 + 0.1 * s)],
                   closed=True, fc=color, ec="none")
    head = Ellipse((x0 + 1.9 * s, y0 + 1.95 * s), 0.55 * s, 0.35 * s,
                   angle=20, fc=color, ec="none")
    tail = Polygon([(x0 - 1.2 * s, y0 + 0.2 * s), (x0 - 2.6 * s, y0 + 0.9 * s),
                    (x0 - 2.5 * s, y0 + 0.55 * s), (x0 - 1.2 * s, y0 - 0.25 * s)],
                   closed=True, fc=color, ec="none")
    legs = [Rectangle((x0 - 0.7 * s, y0 - 1.35 * s), 0.28 * s, 0.9 * s, fc=color, ec="none"),
            Rectangle((x0 + 0.35 * s, y0 - 1.35 * s), 0.28 * s, 0.9 * s, fc=color, ec="none")]
    for p in (body, neck, head, tail, *legs):
        ax.add_patch(p)


def fig1_two_values():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    # Left: middle-value mumbling (grey wash, weak contrast)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Middle-value mumbling\n(everything grey)", fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 6, fc="#9a9a9a", ec="none"))
    ax.add_patch(Circle((7.5, 4.6), 0.9, fc="#b5b5b5", ec="none"))
    ax.add_patch(Polygon([(0, 0), (0, 2.2), (3, 3.4), (6, 2.0), (10, 2.6), (10, 0)],
                         closed=True, fc="#8a8a8a", ec="none"))
    dino_silhouette(ax, 4.2, 2.6, 0.85, color="#6f6f6f")
    # Right: two values only — black masses vs white light
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Two values only\n(black masses / white light)", fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 6, fc="white", ec="black"))
    ax.add_patch(Circle((7.5, 4.6), 0.9, fc="white", ec="black", lw=1.2))
    ax.add_patch(Polygon([(0, 0), (0, 2.2), (3, 3.4), (6, 2.0), (10, 2.6), (10, 0)],
                         closed=True, fc="black", ec="none"))
    dino_silhouette(ax, 4.2, 2.6, 0.85, color="black")
    ax.add_patch(Rectangle((0.4, 5.2), 1.2, 0.45, fc="black", ec="none"))
    fig.suptitle("Rule 36 — two values: push everything to black or white", fontsize=12)
    fig.tight_layout()
    return save(fig, "imaginative_realism_gurney_fig1_two_values.png")


def fig2_eye_level():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True)
    titles = ["Upshot — eye level low", "Level — eye level at 5 ft", "Downshot — eye level high"]
    els = [0.8, 3.0, 5.2]
    for ax, title, el in zip(axes, titles, els):
        ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.add_patch(Rectangle((0, 0), 10, 6, fc="#eef3f6", ec="black"))
        # ground
        ax.add_patch(Rectangle((0, 0), 10, 1.0, fc="#c9b896", ec="none"))
        # three standing figures (simple) — eye level cuts each at same relative point
        for x in (2.0, 5.0, 8.0):
            ax.add_patch(Circle((x, 4.6), 0.42, fc="#d98a6a", ec="black", lw=0.8))
            ax.add_patch(Rectangle((x - 0.42, 1.0), 0.84, 3.2, fc="#3b5b8c", ec="black", lw=0.8))
            ax.plot([x - 0.42, x - 0.42], [1.0, 0.35], color="black", lw=1.2)
            ax.plot([x + 0.42, x + 0.42], [1.0, 0.35], color="black", lw=1.2)
        ax.plot([0, 10], [el, el], color="#c0392b", lw=2, ls="--")
        ax.text(9.7, el + 0.25, "EL", color="#c0392b", fontsize=11, fontweight="bold",
                ha="right")
        # vanishing point on the EL
        ax.plot([5.0], [el], marker="x", ms=10, color="#c0392b", mew=2)
        ax.text(5.65, el + 0.3, "VP", color="#c0392b", fontsize=9, ha="left", va="bottom")
    fig.suptitle("Rule 12 — eye level first: it cuts every figure at the same point", fontsize=12)
    fig.tight_layout()
    return save(fig, "imaginative_realism_gurney_fig2_eye_level.png")


def fig3_windmill():
    fig, axes = plt.subplots(2, 2, figsize=(8, 8))
    cases = [
        ("Light on dark", "#222222", "#f5f5f5"),
        ("Dark on light", "#f5f5f5", "#222222"),
        ("Light on light", "#f5f5f5", "#d8d8d8"),
        ("Dark on dark", "#222222", "#4a4a4a"),
    ]
    for ax, (title, bg, fg) in zip(axes.flat, cases):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=11)
        # split background: dark upper-left, light lower-right
        ax.add_patch(Rectangle((0, 5), 10, 5, fc="#222222", ec="none"))
        ax.add_patch(Rectangle((0, 0), 10, 5, fc="#f5f5f5", ec="none"))
        ax.add_patch(Rectangle((0, 0), 10, 10, fc="none", ec="black"))
        # a windmill vane (the form) crossing the split
        cx, cy = 5.0, 5.0
        ax.add_patch(Polygon([(cx - 0.9, cy - 3.2), (cx + 0.9, cy - 3.2),
                              (cx + 0.45, cy + 3.2), (cx - 0.45, cy + 3.2)],
                             closed=True, fc=fg, ec="black", lw=1))
        ax.add_patch(Circle((cx, cy), 0.8, fc=fg, ec="black", lw=1))
        ax.text(5, 0.6, "vane vs. background", ha="center", fontsize=9, color="#555555")
    fig.suptitle("Rule 38 — windmill principle: all four tonal relationships", fontsize=12)
    fig.tight_layout()
    return save(fig, "imaginative_realism_gurney_fig3_windmill.png")


def fig4_pipeline():
    fig, axes = plt.subplots(1, 5, figsize=(13, 3.6))
    steps = [
        ("1. Thumbnail\n(tiny, fast)", "thumb"),
        ("2. Colour sketch\n(mood first)", "colour"),
        ("3. Maquette\n(clay + light)", "maquette"),
        ("4. Comprehensive\n(full-size charcoal)", "comp"),
        ("5. Final painting\n(big brush first)", "final"),
    ]
    for ax, (title, kind) in zip(axes, steps):
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=9)
        ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fc="white", ec="black"))
        if kind == "thumb":
            for i, (xx, yy) in enumerate([(2, 4.5), (5.5, 4.5), (2, 1.8), (5.5, 1.8), (8, 3.2)]):
                dino_silhouette(ax, xx, yy, 0.45, color="black")
                ax.add_patch(Rectangle((xx - 1.6, yy - 1.1), 3.4, 2.6, fc="none",
                                       ec="#888888", lw=0.8))
        elif kind == "colour":
            ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fc="#f2b879", ec="none"))
            ax.add_patch(Circle((7.8, 5.4), 0.9, fc="#f7dc6f", ec="none"))
            ax.add_patch(Polygon([(0.3, 0.3), (0.3, 2.4), (4, 3.4), (9.7, 2.2), (9.7, 0.3)],
                                 closed=True, fc="#7d4f21", ec="none"))
            dino_silhouette(ax, 4.6, 2.9, 0.9, color="#2c1a08")
        elif kind == "maquette":
            # spotlight cone + little clay model on a base
            ax.add_patch(Polygon([(8.2, 6.5), (9.2, 6.5), (5.6, 2.2), (3.6, 2.2)],
                                 closed=True, fc="#f7dc6f", alpha=0.45, ec="none"))
            ax.add_patch(Rectangle((1.0, 1.0), 8.0, 0.7, fc="#8a7a5a", ec="black", lw=0.8))
            dino_silhouette(ax, 4.8, 3.1, 0.95, color="#b0a090")
            ax.plot([4.8, 4.8], [1.7, 2.2], color="black", lw=1)
        elif kind == "comp":
            ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fc="#efe8d8", ec="none"))
            dino_silhouette(ax, 4.8, 3.4, 1.1, color="#333333")
            ax.plot([0.3, 9.7], [3.4, 3.4], color="#c0392b", lw=1, ls="--")
            ax.text(9.3, 3.6, "EL", color="#c0392b", fontsize=8, ha="right")
            for gx in np.linspace(1, 9, 9):
                ax.plot([gx, gx], [0.3, 6.7], color="#bbbbbb", lw=0.5)
        else:
            ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, fc="#dcebf5", ec="none"))
            ax.add_patch(Circle((7.8, 5.4), 0.9, fc="#f7dc6f", ec="none"))
            ax.add_patch(Polygon([(0.3, 0.3), (0.3, 2.4), (4, 3.4), (9.7, 2.2), (9.7, 0.3)],
                                 closed=True, fc="#3e6b34", ec="none"))
            dino_silhouette(ax, 4.6, 2.9, 0.9, color="#1f3d1a")
            ax.add_patch(Circle((6.9, 5.15), 0.12, fc="white", ec="none"))
    fig.suptitle("Rules 8–11, 27, 31 — the pipeline: plan first, paint last", fontsize=12)
    fig.tight_layout()
    return save(fig, "imaginative_realism_gurney_fig4_pipeline.png")


def fig5_spokewheel():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    # Left: spokewheeling — lines converge on the eye
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Spokewheeling: lines point at the eye", fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 8, fc="#eef3f6", ec="black"))
    eye = (5.0, 4.6)
    ax.add_patch(Circle((5.0, 4.0), 1.7, fc="#e8b48f", ec="black", lw=1.2))
    ax.add_patch(Ellipse(eye, 0.9, 0.45, fc="white", ec="black", lw=1))
    ax.add_patch(Circle(eye, 0.2, fc="black", ec="none"))
    # converging lines: horns, wagon bar, back, telescope, arms
    for (x0, y0) in [(0.4, 7.4), (9.6, 7.4), (0.4, 0.6), (9.6, 0.6), (5.0, 7.8), (1.0, 4.6)]:
        ax.annotate("", xy=eye, xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-", color="#c0392b", lw=1.2, ls="--"))
    ax.text(5.0, 0.35, "every line leads to the face", ha="center", fontsize=9)
    # Right: clustering vs spreading
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Clustering: heads together, rest empty", fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 8, fc="white", ec="black"))
    ax.text(5.0, 7.4, "spread out = weak", ha="center", fontsize=9, color="#888888")
    for x in (1.5, 3.8, 6.2, 8.5):
        ax.add_patch(Circle((x, 6.3), 0.45, fc="#cccccc", ec="black", lw=0.8))
    ax.text(5.0, 5.4, "clustered = one strong shape", ha="center", fontsize=9, color="#222222")
    for x in (4.0, 5.0, 6.0):
        ax.add_patch(Circle((x, 3.6), 0.62, fc="#3b5b8c", ec="black", lw=1))
        ax.add_patch(Circle((x, 4.35), 0.16, fc="white", ec="none"))
    # flagging the head: white shape behind the middle head
    ax.add_patch(Rectangle((4.0, 2.6), 2.0, 2.2, fc="none", ec="#c0392b", lw=1.2, ls="--"))
    ax.text(5.0, 1.9, "white flag behind the hero's head", ha="center", fontsize=9, color="#c0392b")
    ax.text(5.0, 0.35, "rule 40 — spokewheeling, clustering, flagging", ha="center", fontsize=9)
    fig.suptitle("Rule 40 — aim the lines, cluster the heads, flag the hero", fontsize=12)
    fig.tight_layout()
    return save(fig, "imaginative_realism_gurney_fig5_spokewheel.png")


def main():
    print("Imaginative Realism demo — OK")
    sizes = []
    sizes.append(fig1_two_values())
    sizes.append(fig2_eye_level())
    sizes.append(fig3_windmill())
    sizes.append(fig4_pipeline())
    sizes.append(fig5_spokewheel())
    print("  check: fig1: two-value vs middle-value scene drawn")
    print("  check: fig2: upshot / level / downshot eye levels drawn")
    print("  check: fig3: four windmill tonal relationships drawn")
    print("  check: fig4: five-step pipeline (thumbnail to final) drawn")
    print("  check: fig5: spokewheeling + clustering + flagging drawn")
    print(f"figures: {len(sizes)}")


if __name__ == "__main__":
    main()
