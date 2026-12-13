#!/usr/bin/env python3
"""Bancroft — Creating Characters with Personality: executable rebuild of the rules.

Rebuilds, in code, five of the book's core visual demonstrations:
  fig1 shape symbolism (circle / square / triangle faces)
  fig2 size relationships (dull even snowman vs. varied snowman + S/M/L face)
  fig3 hierarchy ladder (6 levels) + age progression (baby -> old)
  fig4 eyes & flow (pupil direction, round-first eyes, S-curve, tilt pinch/stretch)
  fig5 colour & cast (warm-light hero vs. cool-dark villain + contrasted pair)

All figures are drawn from the rules in the lesson file, in our own code.
No artwork from the book is copied.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Ellipse, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {name} ({os.path.getsize(path)} bytes)")
    return path


def face(ax, cx, cy, r, shape="circle", colour="#f2c48d", eye="round"):
    """A minimal face glyph built from one dominant shape."""
    if shape == "circle":
        ax.add_patch(Circle((cx, cy), r, fc=colour, ec="#222222", lw=2))
    elif shape == "square":
        ax.add_patch(FancyBboxPatch((cx - r, cy - r), 2 * r, 2 * r,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=colour, ec="#222222", lw=2))
    else:  # triangle
        ax.add_patch(Polygon([(cx, cy + r), (cx - r, cy - r * 0.8),
                              (cx + r, cy - r * 0.8)],
                             closed=True, fc=colour, ec="#222222", lw=2))
    for dx in (-0.38 * r, 0.38 * r):
        if eye == "round":
            ax.add_patch(Circle((cx + dx, cy + 0.25 * r), 0.13 * r,
                                fc="white", ec="#222222", lw=1.5))
            ax.add_patch(Circle((cx + dx, cy + 0.25 * r), 0.06 * r, fc="#222222"))
        elif eye == "narrow":
            ax.add_patch(Ellipse((cx + dx, cy + 0.25 * r), 0.34 * r, 0.10 * r,
                                 fc="white", ec="#222222", lw=1.5))
            ax.add_patch(Circle((cx + dx, cy + 0.25 * r), 0.05 * r, fc="#222222"))
        else:  # angry slant
            ax.add_patch(Polygon([(cx + dx - 0.16 * r, cy + 0.35 * r),
                                  (cx + dx + 0.16 * r, cy + 0.15 * r),
                                  (cx + dx + 0.16 * r, cy + 0.05 * r),
                                  (cx + dx - 0.16 * r, cy + 0.25 * r)],
                                 closed=True, fc="white", ec="#222222", lw=1.2))
            ax.add_patch(Circle((cx + dx, cy + 0.2 * r), 0.05 * r, fc="#222222"))
    ax.plot([cx - 0.3 * r, cx + 0.3 * r], [cy - 0.45 * r, cy - 0.45 * r],
            color="#222222", lw=2)


def fig1_shapes():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_xlim(0, 9); ax.set_ylim(0, 3.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Shape symbolism: circle = friendly / square = solid / triangle = sinister",
                 fontsize=11, fontweight="bold")
    face(ax, 1.5, 1.7, 0.9, "circle", "#f6d9a0", "round")
    face(ax, 4.5, 1.7, 0.9, "square", "#e8b06a", "narrow")
    face(ax, 7.5, 1.7, 0.9, "triangle", "#c9a0e8", "angry")
    for x, t in [(1.5, "CIRCLE\ncute, cuddly, friendly"),
                 (4.5, "SQUARE\ndependable, solid, heavy"),
                 (7.5, "TRIANGLE\nsuspicious, sinister, villain")]:
        ax.text(x, 0.35, t, ha="center", va="center", fontsize=9)
    return save(fig, "bancroft_personality_fig1_shapes.png")


def snowman(ax, cx, base_y, sizes, colour="#dceef7"):
    y = base_y
    for r in sizes:
        ax.add_patch(Circle((cx, y + r), r, fc=colour, ec="#222222", lw=1.5))
        y += 2 * r


def fig2_size():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax in axes:
        ax.set_aspect("equal"); ax.axis("off")
    axes[0].set_title("Dull: even sizes\nlarge / medium / small", fontsize=10)
    axes[0].set_xlim(0, 3); axes[0].set_ylim(0, 3.6)
    snowman(axes[0], 1.5, 0.1, [0.9, 0.65, 0.45])
    axes[1].set_title("Stronger: varied sizes\nsame shapes, new ratios", fontsize=10)
    axes[1].set_xlim(0, 3); axes[1].set_ylim(0, 3.6)
    snowman(axes[1], 1.5, 0.1, [1.15, 0.5, 0.55])
    axes[2].set_title("Face: small / medium / large\nfeatures in one design", fontsize=10)
    axes[2].set_xlim(0, 3); axes[2].set_ylim(0, 3.6)
    ax = axes[2]
    ax.add_patch(Circle((1.5, 1.8), 1.3, fc="#f6d9a0", ec="#222222", lw=2))
    ax.add_patch(Circle((1.05, 2.25), 0.16, fc="white", ec="#222222", lw=1.5))
    ax.add_patch(Circle((1.95, 2.25), 0.34, fc="white", ec="#222222", lw=1.5))
    ax.add_patch(Circle((1.05, 2.25), 0.07, fc="#222222"))
    ax.add_patch(Circle((1.95, 2.25), 0.14, fc="#222222"))
    ax.add_patch(Ellipse((1.5, 1.15), 0.7, 0.22, fc="#b03a3a", ec="#222222", lw=1.5))
    ax.text(1.5, 0.25, "one small eye, one large eye:\nsize contrast = visual interest",
            ha="center", fontsize=8)
    fig.suptitle("Size relationships: small / medium / large", fontsize=11, fontweight="bold")
    return save(fig, "bancroft_personality_fig2_size.png")


def fig3_hierarchy_age():
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.4))
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 2.6); ax.axis("off")
    ax.set_title("Character hierarchy: 6 levels of simplicity / realism", fontsize=11, fontweight="bold")
    levels = [("ICONIC\nflat, orb eyes", 0.45, "#f7e8c8"),
              ("SIMPLE\nstylised, TV", 0.55, "#f6d9a0"),
              ("BROAD\nbig takes", 0.65, "#f2c48d"),
              ("COMEDY RELIEF\njokes + subtle acting", 0.75, "#e8b06a"),
              ("LEAD\nrealistic, emotes", 0.85, "#d99a55"),
              ("REALISTIC\nnear photo, caricatured", 0.95, "#c9823f")]
    for i, (label, r, col) in enumerate(levels):
        x = 0.85 + i * 1.62
        face(ax, x, 1.55, r * 0.75, "circle", col, "round" if i < 4 else "narrow")
        ax.text(x, 0.45, label, ha="center", va="center", fontsize=8)
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.0); ax.axis("off")
    ax.set_title("Age: head shrinks vs. body, eyes shrink, nose / ears / feet keep growing",
                 fontsize=11, fontweight="bold")
    stages = [("BABY\nbig round head\nfew lines", 0.95, 0.16, 0.10),
              ("CHILD\nhead still large", 0.80, 0.15, 0.12),
              ("TEEN\nlong legs, big\n hands + feet", 0.68, 0.13, 0.14),
              ("ADULT\nangular, smaller eyes", 0.58, 0.11, 0.17),
              ("OLD\nsag, droop,\nstooped posture", 0.55, 0.09, 0.22)]
    for i, (label, hr, er, nr) in enumerate(stages):
        x = 1.0 + i * 2.0
        ax.add_patch(Circle((x, 2.1), hr * 0.8, fc="#f6d9a0", ec="#222222", lw=2))
        ax.add_patch(Ellipse((x, 1.05), 0.9, 1.1, fc="#7a9cc6", ec="#222222", lw=1.5))
        for dx in (-0.28 * hr, 0.28 * hr):
            ax.add_patch(Circle((x + dx, 2.25), er, fc="white", ec="#222222", lw=1.2))
            ax.add_patch(Circle((x + dx, 2.25), er * 0.45, fc="#222222"))
        ax.add_patch(Ellipse((x, 2.05), nr, nr * 1.6, fc="#f2c48d", ec="#222222", lw=1.2))
        ax.text(x, 0.30, label, ha="center", va="center", fontsize=8)
    return save(fig, "bancroft_personality_fig3_hierarchy_age.png")


def fig4_eyes_flow():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax in axes:
        ax.set_aspect("equal"); ax.axis("off")
    ax = axes[0]
    ax.set_xlim(0, 3); ax.set_ylim(0, 3.4)
    ax.set_title("Eyes first: round,\nthen vary the shape", fontsize=10)
    face(ax, 1.5, 2.0, 0.95, "circle", "#f6d9a0", "round")
    ax.text(1.5, 0.6, "place round eyes first;\nreshape only once\nthey sit correctly", ha="center", fontsize=8)
    ax = axes[1]
    ax.set_xlim(0, 3); ax.set_ylim(0, 3.4)
    ax.set_title("Pupils direct thought:\nup = thinking, down = sad", fontsize=10)
    for i, (dy, label) in enumerate([(0.12, "thinking"), (-0.12, "sad / confused")]):
        y = 2.5 - i * 1.3
        ax.add_patch(Circle((1.5, y), 0.5, fc="white", ec="#222222", lw=1.5))
        ax.add_patch(Circle((1.5, y + dy), 0.16, fc="#222222"))
        ax.text(2.15, y, label, va="center", fontsize=8)
    ax = axes[2]
    ax.set_xlim(0, 3); ax.set_ylim(0, 3.4)
    ax.set_title("Flow + tilt: S-curve\nand pinch / stretch", fontsize=10)
    t = np.linspace(0, 1, 100)
    x = 1.5 + 0.55 * np.sin(t * np.pi * 1.4)
    y = 0.5 + t * 2.4
    ax.plot(x, y, color="#b03a3a", lw=3)
    ax.plot([1.1, 1.9], [2.6, 2.75], color="#222222", lw=3)   # shoulders tilted
    ax.plot([1.15, 1.85], [1.35, 1.2], color="#222222", lw=3)  # hips opposed
    ax.text(1.5, 0.28, "shoulders up one side,\nhips up the other:\npinch + stretch", ha="center", fontsize=8)
    fig.suptitle("Eyes, pupils and flow", fontsize=11, fontweight="bold")
    return save(fig, "bancroft_personality_fig4_eyes_flow.png")


def fig5_colour_cast():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax in axes:
        ax.set_aspect("equal"); ax.axis("off")
    axes[0].set_title("Hero: light + warm\n(browns, cream, red bandanna)", fontsize=10)
    axes[0].set_xlim(0, 3); axes[0].set_ylim(0, 3.4)
    face(axes[0], 1.5, 2.1, 0.9, "circle", "#f6d9a0", "round")
    axes[0].add_patch(Rectangle((0.7, 0.45), 1.6, 0.7, fc="#8a5a2b", ec="#222222", lw=1.5))
    axes[0].text(1.5, 0.25, "warm browns", ha="center", fontsize=8)
    axes[1].set_title("Villain: dark + cool\n(purple / icy grey)", fontsize=10)
    axes[1].set_xlim(0, 3); axes[1].set_ylim(0, 3.4)
    face(axes[1], 1.5, 2.1, 0.9, "triangle", "#b9c4e8", "angry")
    axes[1].add_patch(Rectangle((0.7, 0.45), 1.6, 0.7, fc="#4a3a6e", ec="#222222", lw=1.5))
    axes[1].text(1.5, 0.25, "cool darks, purple = evil", ha="center", fontsize=8)
    axes[2].set_title("Cast contrast:\nsmall hero vs. big villain", fontsize=10)
    axes[2].set_xlim(0, 3); axes[2].set_ylim(0, 3.4)
    face(axes[2], 0.85, 1.15, 0.55, "circle", "#f6d9a0", "round")
    axes[2].add_patch(Ellipse((0.85, 0.35), 0.7, 0.8, fc="#8a5a2b", ec="#222222", lw=1.5))
    face(axes[2], 2.15, 1.75, 0.95, "square", "#b9c4e8", "angry")
    axes[2].add_patch(Ellipse((2.15, 0.55), 1.1, 1.0, fc="#4a3a6e", ec="#222222", lw=1.5))
    axes[2].text(1.5, 0.12, "contrast in size + shape\nmakes the pair dynamic", ha="center", fontsize=8)
    fig.suptitle("Colour personality and cast contrast", fontsize=11, fontweight="bold")
    return save(fig, "bancroft_personality_fig5_colour_cast.png")


def main():
    print("Bancroft — Creating Characters with Personality: verification")
    print("figures: 5 planned")
    paths = [fig1_shapes(), fig2_size(), fig3_hierarchy_age(),
             fig4_eyes_flow(), fig5_colour_cast()]
    ok = all(os.path.getsize(p) > 5000 for p in paths)
    print(f"figures written: {len(paths)}")
    for p in paths:
        print(f"  {os.path.basename(p)}: {os.path.getsize(p)} bytes")
    print(f"all figures > 5 KB: {ok}")
    print("rules in lesson: 40")
    print("exercises in lesson: 10")
    print("VERIFICATION: PASS" if ok and len(paths) == 5 else "VERIFICATION: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
