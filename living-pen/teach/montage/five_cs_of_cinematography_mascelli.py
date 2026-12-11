#!/usr/bin/env python3
"""Mascelli — The Five C's of Cinematography: executable diagrams.

Builds 5 figures from the book's procedures:
 1. subject-size scale: extreme long shot -> extreme close-up, each with its job
 2. the action axis and the 180-degree rule: correct vs crossing camera setups
 3. the triple-take technique: action overlap across three shots, safe cut point
 4. rule of thirds: the four strong points, eyes on an upper intersection
 5. informal balance: a big dark mass on the left balanced by a small bright
    mass on the right, with the book's weight factors

Run:  python3 five_cs_of_cinematography_mascelli.py
Output: five_cs_fig1.png .. five_cs_fig5.png (same directory)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch, Rectangle,
                                Circle, Polygon)

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "figure.dpi": 150})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")
    return path


def box(ax, x, y, w, h, text, fc="#eef3f8", ec="#2c4a6b", fs=10):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                       fc=fc, ec=ec, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)
    return p


def arrow(ax, x1, y1, x2, y2, color="#2c4a6b", style="->", lw=1.4):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=14, color=color, lw=lw))


# ---------------------------------------------------------------- fig 1
fig, ax = plt.subplots(figsize=(11, 5.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 5.5); ax.axis("off")
ax.set_title("Fig 1 — Subject sizes: every size has a dramatic job",
             fontsize=12, weight="bold")
# NOTE (QA110 D1): every label is wrapped so no line is wider than its box.
# Titles stay on one line (<=17 chars in a 1.6-wide box); subtitles are
# split across two short lines, each well inside the box.
sizes = [
    ("EXTREME LONG SHOT", "place dwarfs\nthe person", 0.95, "#e6dcf0"),
    ("LONG SHOT", "fixes the\ngeography", 1.10, "#dbe7f5"),
    ("MEDIUM SHOT", "whole body\nin action", 1.25, "#dcebe8"),
    ("TWO-SHOT", "interaction\nbetween players", 1.40, "#f7e8d0"),
    ("CLOSE-UP", "face and\nemotion", 1.55, "#f3d9d9"),
    ("EXTREME CLOSE-UP", "one detail =\nthe whole meaning", 1.70, "#e8c9c9"),
]
x = 0.35
for title, job, h, fc in sizes:
    box(ax, x, 1.2, 1.6, h, f"{title}\n{job}", fc=fc, fs=8)
    x += 1.75
arrow(ax, 0.6, 0.8, 10.4, 0.8, color="#2c4a6b")
ax.text(5.5, 0.45, "camera moves CLOSER  ->  image grows, intimacy grows",
        ha="center", fontsize=10)
ax.text(5.5, 5.1, "Rule 3: choose the size by the meaning, not by habit",
        ha="center", fontsize=10, style="italic")
save(fig, "five_cs_fig1.png")

# ---------------------------------------------------------------- fig 2
fig, ax = plt.subplots(figsize=(10, 5.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.5); ax.axis("off")
ax.set_title("Fig 2 — The action axis and the 180-degree rule",
             fontsize=12, weight="bold")
# axis line (horizontal, players A left, B right)
ax.plot([1.5, 8.5], [2.6, 2.6], color="#b03a2e", lw=2.5, ls="--")
ax.text(5, 2.85, "ACTION AXIS", ha="center", fontsize=10, color="#b03a2e",
        weight="bold")
for px, name in ((2.0, "A"), (8.0, "B")):
    ax.add_patch(Circle((px, 2.6), 0.35, fc="#2c4a6b", ec="black"))
    ax.text(px, 2.6, name, ha="center", va="center", color="white",
            weight="bold")
    ax.text(px, 2.05, "player", ha="center", fontsize=9)
# correct camera (same side, below axis)
ax.add_patch(Polygon([[5, 1.2], [4.7, 0.7], [5.3, 0.7]], fc="#2e7d32"))
ax.text(5, 0.35, "CAMERA 1 — same side: looks stay matched  ✓", ha="center",
        fontsize=10, color="#2e7d32", weight="bold")
ax.plot([5, 2.3], [1.2, 2.4], color="#2e7d32", lw=1.2, ls=":")
ax.plot([5, 7.7], [1.2, 2.4], color="#2e7d32", lw=1.2, ls=":")
# crossing camera (opposite side, above axis)
ax.add_patch(Polygon([[5, 4.6], [4.7, 5.1], [5.3, 5.1]], fc="#b03a2e"))
ax.text(5, 5.25, "CAMERA 2 — crossed the axis: screen direction REVERSES  ✗",
        ha="center", fontsize=10, color="#b03a2e", weight="bold")
ax.plot([5, 2.3], [4.6, 2.85], color="#b03a2e", lw=1.2, ls=":")
ax.plot([5, 7.7], [4.6, 2.85], color="#b03a2e", lw=1.2, ls=":")
# look arrows between players
arrow(ax, 2.45, 2.6, 7.55, 2.6, color="#2c4a6b", lw=1.0)
save(fig, "five_cs_fig2.png")

# ---------------------------------------------------------------- fig 3
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.5); ax.axis("off")
ax.set_title("Fig 3 — Triple-take: overlap the action, cut inside the overlap",
             fontsize=12, weight="bold")
shots = [
    (1, "SHOT 1 — wide", 0.0, 6.0, "#dbe7f5"),
    (2, "SHOT 2 — medium", 4.0, 10.0, "#dcebe8"),
    (3, "SHOT 3 — close-up", 7.0, 10.0, "#f7e8d0"),
]
y = 4.0
for n, label, x0, x1, fc in shots:
    ax.add_patch(Rectangle((x0, y), x1 - x0, 0.7, fc=fc, ec="#2c4a6b", lw=1.4))
    ax.text((x0 + x1) / 2, y + 0.35, label, ha="center", va="center",
            fontsize=10, weight="bold")
    y -= 1.15
# action curve across the timeline
xs = [i * 0.1 for i in range(101)]
ys = [3.6 - 0.28 * i * 0.1 + 0.02 * (i * 0.1) ** 2 for i in range(101)]
ax.plot(xs, ys, color="#b03a2e", lw=2)
ax.text(5, 0.55, "action filmed to completion in every shot — cut on the move, inside the overlap",
        ha="center", fontsize=10, style="italic")
for cx in (5.0, 8.0):
    ax.plot([cx, cx], [0.9, 4.7], color="#2e7d32", lw=1.6, ls="--")
    ax.text(cx, 4.95, "SAFE CUT", ha="center", fontsize=9, color="#2e7d32",
            weight="bold")
ax.text(5, 0.1, "Rule 11 + Rule 19: never cut a movement in the middle",
        ha="center", fontsize=10, style="italic")
save(fig, "five_cs_fig3.png")

# ---------------------------------------------------------------- fig 4
fig, ax = plt.subplots(figsize=(8.5, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); ax.axis("off")
ax.set_title("Fig 4 — Rule of thirds: one centre of interest, on a strong point",
             fontsize=12, weight="bold")
ax.add_patch(Rectangle((1, 0.6), 8, 4.8, fc="#f7f3ea", ec="#2c4a6b", lw=2))
for gx in (1 + 8 / 3, 1 + 16 / 3):
    ax.plot([gx, gx], [0.6, 5.4], color="#2c4a6b", lw=1.0, ls="--")
for gy in (0.6 + 4.8 / 3, 0.6 + 9.6 / 3):
    ax.plot([1, 9], [gy, gy], color="#2c4a6b", lw=1.0, ls="--")
# four strong points
for px, py in ((1 + 8 / 3, 0.6 + 9.6 / 3), (1 + 16 / 3, 0.6 + 9.6 / 3),
               (1 + 8 / 3, 0.6 + 4.8 / 3), (1 + 16 / 3, 0.6 + 4.8 / 3)):
    ax.add_patch(Circle((px, py), 0.22, fc="#b03a2e", ec="black"))
# player: head on upper-left strong point, body below
hx, hy = 1 + 8 / 3, 0.6 + 9.6 / 3
ax.add_patch(Circle((hx, hy), 0.55, fc="#e8c9a0", ec="black", lw=1.4))
ax.add_patch(Circle((hx - 0.18, hy + 0.1), 0.08, fc="black"))
ax.add_patch(Circle((hx + 0.18, hy + 0.1), 0.08, fc="black"))
ax.add_patch(Rectangle((hx - 0.7, 0.6), 1.4, hy - 0.55 - 0.6,
                       fc="#7a9cc6", ec="black", lw=1.2))
ax.text(5, 5.75, "eyes on an upper intersection — never the centre",
        ha="center", fontsize=10, style="italic")
ax.text(5, 0.25, "horizon on the 1/3 or 2/3 line — never the middle (Rules 34, 37)",
        ha="center", fontsize=10, style="italic")
save(fig, "five_cs_fig4.png")

# ---------------------------------------------------------------- fig 5
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.5); ax.axis("off")
ax.set_title("Fig 5 — Informal balance: weight is not size alone",
             fontsize=12, weight="bold")
# seesaw
ax.plot([1, 9], [2.2, 2.2], color="#2c4a6b", lw=3)
# NOTE (QA110 D2): fulcrum triangle shortened so its base (y=1.6) stays
# well clear of the factor lines below it (y=1.25 and y=0.8); no text
# is drawn over or under the triangle any more.
ax.add_patch(Polygon([[5, 2.2], [4.65, 1.6], [5.35, 1.6]], fc="#2c4a6b"))
# big dark mass, left, close to fulcrum
box(ax, 1.6, 2.35, 2.2, 1.5, "BIG + DARK\n(left, near fulcrum)", fc="#5b6b7a",
    ec="#2c4a6b", fs=10)
# small bright mass, right, far from fulcrum
box(ax, 7.0, 2.35, 1.6, 1.0, "SMALL + BRIGHT\n(right, far out)", fc="#f7e8a0",
    ec="#2c4a6b", fs=10)
ax.text(5, 4.6, "balanced:  weight  =  size × tone × colour × position × movement",
        ha="center", fontsize=11, weight="bold")
ax.text(5, 1.25, "moving > still · nearer camera > farther · upper > lower · right attracts more",
        ha="center", fontsize=10)
ax.text(5, 0.8, "bright > dark · warm > cold · large / regular / compact / isolated / vertical > small",
        ha="center", fontsize=10)
ax.text(5, 0.35, "Rule 36 — formal balance is static; informal balance is dynamic",
        ha="center", fontsize=10, style="italic")
save(fig, "five_cs_fig5.png")

print("done: 5 figures")
