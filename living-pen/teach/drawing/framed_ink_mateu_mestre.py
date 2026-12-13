#!/usr/bin/env python3
"""Framed Ink (Mateu-Mestre) — demo figures for the Living Pen lesson.

Five original, code-generated figures applying the book's rules:
1. Rule of thirds + light/dark mass thumbnail + tension lines.
2. The three lenses: wide / 50mm / long on the same scene.
3. Downshot diminishes, upshot empowers (horizon + eye level).
4. Ramping up to a climax in six abstract shapes.
5. Keeping the focal point across a cut, staying on the same side of the line.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []
CHECKS = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size}"
    OUT.append((name, size))
    return path


def person(ax, x, y, s, color, head_r=0.16):
    """Simple standing figure: head + body + legs, centred at (x, y)."""
    ax.add_patch(Circle((x, y + 0.85 * s), head_r * s, color=color, zorder=5))
    ax.add_patch(Rectangle((x - 0.14 * s, y + 0.15 * s), 0.28 * s, 0.62 * s,
                           color=color, zorder=5))
    ax.plot([x - 0.10 * s, x - 0.13 * s], [y + 0.15 * s, y - 0.45 * s],
            color=color, lw=2.5 * s, solid_capstyle="round", zorder=5)
    ax.plot([x + 0.10 * s, x + 0.13 * s], [y + 0.15 * s, y - 0.45 * s],
            color=color, lw=2.5 * s, solid_capstyle="round", zorder=5)


# ---------------------------------------------------------------- fig 1
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
# (a) rule of thirds grid with focal points on intersections
ax = axes[0]
ax.set_xlim(0, 3); ax.set_ylim(0, 2); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3, 2, fc="#f4ead8", ec="black"))
for v in (1, 2):
    ax.axvline(v, color="#b00", ls="--", lw=1)
    ax.axhline(v * 2 / 3, color="#b00", ls="--", lw=1)
person(ax, 2.0, 0.25, 0.55, "#222")
person(ax, 0.55, 0.45, 0.32, "#555")
ax.add_patch(Circle((1, 4 / 3), 0.09, color="#b00", zorder=6))
ax.set_title("Rule of thirds:\nfocal points on intersections", fontsize=10)
# (b) light/dark mass thumbnail (oppressive template)
ax = axes[1]
ax.set_xlim(0, 3); ax.set_ylim(0, 2); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3, 2, fc="white", ec="black"))
ax.add_patch(Rectangle((0, 0), 3, 0.55, fc="black"))
ax.add_patch(Rectangle((0, 1.45), 3, 0.55, fc="black"))
ax.add_patch(Rectangle((0.15, 0.55), 0.55, 0.9, fc="black"))
ax.add_patch(Rectangle((2.3, 0.55), 0.55, 0.9, fc="black"))
ax.add_patch(Rectangle((1.05, 0.75), 0.9, 0.5, fc="white", ec="black"))
person(ax, 1.5, 0.55, 0.30, "#222")
ax.set_title("Mass thumbnail first:\ndark frame squeezes the hero", fontsize=10)
# (c) tension lines: fence + hill + shadow point at the hero
ax = axes[2]
ax.set_xlim(0, 3); ax.set_ylim(0, 2); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3, 2, fc="#f4ead8", ec="black"))
ax.plot([0, 1.5], [0.4, 1.0], color="#222", lw=2)
ax.plot([3, 1.5], [0.6, 1.0], color="#222", lw=2)
ax.plot([0.2, 1.5], [1.9, 1.0], color="#888", lw=1.5, ls=":")
person(ax, 1.5, 0.55, 0.42, "#222")
ax.add_patch(Circle((1.5, 1.35), 0.09, color="#b00", zorder=6))
ax.set_title("Tension lines converge\non the hero", fontsize=10)
fig.suptitle("Fig 1 — Thumbnail first: masses, thirds, tension lines (Rules 7, 9, 10, 11)",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "framed_ink_fig1_thirds_masses.png")
CHECKS.append("fig1: thirds grid + mass thumbnail + tension lines drawn")

# ---------------------------------------------------------------- fig 2
fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
scenes = [
    ("A — Wide-angle lens\nclose + distorted, deep",
     1.55, 1.05, 1.25, 1.05),
    ("B — 50 mm lens\nnatural, like the eye",
     1.10, 0.80, 0.85, 0.80),
    ("C — Long lens\nflat, hero glued to building",
     0.75, 0.62, 0.62, 0.62),
]
for ax, (title, hs, ws, ps, bs) in zip(axes, scenes):
    ax.set_xlim(0, 3); ax.set_ylim(0, 2.4); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 3, 2.4, fc="#eef2f5", ec="black"))
    # building facade behind
    ax.add_patch(Rectangle((1.7, 0.35), 1.1, 1.55 * bs, fc="#9aa7b0", ec="black"))
    ax.add_patch(Rectangle((2.0, 0.35), 0.5, 0.9 * bs, fc="#5c6b76", ec="black"))
    # hero in front
    person(ax, 1.05, 0.35, ps, "#222")
    ax.set_title(title, fontsize=10)
fig.suptitle("Fig 2 — Same spot, three lenses: wide exaggerates depth, long flattens (Rule 15)",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "framed_ink_fig2_lenses.png")
CHECKS.append("fig2: wide/50mm/long lens comparison drawn")

# ---------------------------------------------------------------- fig 3
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
# downshot: horizon high, hero small below it
ax = axes[0]
ax.set_xlim(0, 3); ax.set_ylim(0, 2.4); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3, 2.4, fc="#e8e0d0", ec="black"))
ax.axhline(1.85, color="#b00", lw=1.5)
ax.text(0.05, 1.92, "horizon (high)", color="#b00", fontsize=9)
ax.add_patch(Polygon([[0, 0], [3, 0], [3, 0.9], [0, 1.2]], closed=True,
                     fc="#7a8a6a", ec="none", alpha=0.6))
person(ax, 1.5, 0.55, 0.5, "#222")
for ex, ey in [(0.8, 1.55), (2.2, 1.55)]:
    ax.add_patch(Circle((ex, ey), 0.13, color="#444", zorder=5))
ax.set_title("Downshot: hero small,\neyes above him — diminished", fontsize=10)
# upshot: horizon low, hero huge, out of frame
ax = axes[1]
ax.set_xlim(0, 3); ax.set_ylim(0, 2.4); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 3, 2.4, fc="#dfe6ee", ec="black"))
ax.axhline(0.35, color="#b00", lw=1.5)
ax.text(0.05, 0.42, "horizon (low)", color="#b00", fontsize=9)
person(ax, 1.5, 0.35, 1.15, "#222")
ax.set_title("Upshot: hero towers,\ndoes not fit the frame — empowered", fontsize=10)
fig.suptitle("Fig 3 — Camera height changes power: down = small, up = towering (Rule 19)",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "framed_ink_fig3_up_down_shot.png")
CHECKS.append("fig3: downshot vs upshot with horizon lines drawn")

# ---------------------------------------------------------------- fig 4
fig, axes = plt.subplots(1, 6, figsize=(13, 3.6), sharey=True)
steps = [
    ("1 flat line", [0.2, 2.8], [1.0, 1.0]),
    ("2 uneven", [0.2, 1.0, 1.8, 2.8], [0.8, 1.3, 0.9, 1.2]),
    ("3 diagonals", [0.2, 2.8], [0.5, 1.6]),
    ("4 closer", [0.2, 2.8], [0.4, 1.7]),
    ("5 looming", [0.2, 2.8], [0.2, 1.9]),
    ("6 closest!", [0.2, 2.8], [0.1, 2.0]),
]
for ax, (title, xs, ys) in zip(axes, steps):
    ax.set_xlim(0, 3); ax.set_ylim(0, 2.2); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 3, 2.2, fc="white", ec="black"))
    ax.plot(xs, ys, color="#222", lw=3, solid_capstyle="round")
    ax.add_patch(Circle((1.5, 1.1), 0.12, color="#b00", zorder=5))
    ax.set_title(title, fontsize=9)
fig.suptitle("Fig 4 — Ramping up to a climax: same camera, abstract shapes grow (Rule 35)",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "framed_ink_fig4_ramp_climax.png")
CHECKS.append("fig4: six-step ramp from flat line to closest diagonal drawn")

# ---------------------------------------------------------------- fig 5
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
for ax, title in zip(axes, ["Shot 1 — focus at (2.0, 1.4)",
                            "Shot 2 — focus at the SAME spot"]):
    ax.set_xlim(0, 3); ax.set_ylim(0, 2.2); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 3, 2.2, fc="#f4ead8", ec="black"))
    ax.add_patch(Rectangle((0, 0), 3, 2.2, fc="none", ec="black"))
    # the line between the two main elements, camera stays on one side
    ax.plot([0.4, 2.6], [0.5, 0.5], color="#888", lw=1.5, ls="--")
    ax.text(0.1, 0.62, "the line", color="#888", fontsize=8)
    ax.text(0.1, 1.95, "camera side", color="#888", fontsize=8)
    person(ax, 0.7, 0.55, 0.5, "#222")
    person(ax, 2.35, 0.55, 0.38, "#555")
    ax.add_patch(Circle((2.0, 1.4), 0.12, color="#b00", zorder=6))
    ax.add_patch(Circle((2.0, 1.4), 0.22, color="#b00", fill=False, lw=1.5, zorder=6))
    ax.set_title(title, fontsize=10)
fig.suptitle("Fig 5 — Focal point kept across the cut; camera stays on the same side of the line (Rules 9, 30, 38)",
             fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "framed_ink_fig5_focal_line.png")
CHECKS.append("fig5: focal point + line diagram across two shots drawn")

print("Framed Ink demo — OK")
for name, size in OUT:
    print(f"  {name}: {size} bytes")
for c in CHECKS:
    print(f"  check: {c}")
print(f"figures: {len(OUT)}")
