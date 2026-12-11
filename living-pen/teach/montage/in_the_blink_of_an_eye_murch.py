#!/usr/bin/env python3
"""Murch — In the Blink of an Eye (2nd ed.): executable editing diagrams.

Builds 5 figures from the book's procedures:
 1. the Rule of Six weights (51/23/10/7/5/4)
 2. blink rate vs. cut rate (dialogue ~6/min, fight ~25/min)
 3. combinatorial explosion: e*n! - 1 ways to assemble n shots
 4. marble vs. clay: KEM (reveal by removal) vs. Moviola (build up)
 5. quickening pace: cuts in the first 20 minutes across films

Run:  python3 in_the_blink_of_an_eye_murch.py
Output: blink_fig1.png .. blink_fig5.png (same directory)
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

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


def arrow(ax, x1, y1, x2, y2, color="#2c4a6b"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->",
                                 mutation_scale=14, color=color, lw=1.4))


# ---------------------------------------------------------------- fig 1: Rule of Six
fig, ax = plt.subplots(figsize=(9, 4.8))
labels = ["Emotion", "Story", "Rhythm", "Eye-trace", "Planarity", "3-D space"]
weights = [51, 23, 10, 7, 5, 4]
colors = ["#7a1f2b", "#b0563a", "#c98a2e", "#5b7a99", "#7a9a6b", "#8a8a8a"]
bars = ax.barh(labels[::-1], weights[::-1], color=colors[::-1])
ax.set_xlabel("Weight (%)")
ax.set_title("Fig 1 — The Rule of Six: sacrifice from the bottom, never emotion",
             fontsize=12, weight="bold")
for b, w in zip(bars, weights[::-1]):
    ax.text(b.get_width() + 1, b.get_y() + b.get_height() / 2, f"{w}%", va="center")
ax.axvline(51, color="#7a1f2b", ls="--", lw=1)
ax.text(25.5, 5, "emotion alone > all five below", color="white", fontsize=9,
        ha="center", va="center", weight="bold")
ax.set_xlim(0, 62)
fig.tight_layout()
save(fig, "blink_fig1.png")

# ---------------------------------------------------------------- fig 2: blink vs cut rate
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.set_xlim(0, 45)
ax.set_ylim(0, 3)
ax.set_yticks([0.5, 1.5, 2.5])
ax.set_yticklabels(["Blink rate\n(real life)", "Cut rate\n(dialogue)", "Cut rate\n(fight)"])
ax.set_xlabel("Events per minute")
ax.set_title("Fig 2 — The cut is a blink: cut where the audience would blink",
             fontsize=12, weight="bold")
# blink band 4..40
ax.barh(0.5, 40 - 4, left=4, height=0.5, color="#dcebe8", ec="#2c4a6b")
ax.text(22, 0.5, "4 - 40 blinks / min", ha="center", va="center")
ax.barh(1.5, 6, height=0.5, color="#5b7a99", ec="#2c4a6b")
ax.text(6.8, 1.5, "~6 cuts / min", va="center")
ax.barh(2.5, 25, height=0.5, color="#7a1f2b", ec="#2c4a6b")
ax.text(25.8, 2.5, "~25 cuts / min", va="center")
ax.axvline(40, color="#7a1f2b", ls=":", lw=1)
fig.tight_layout()
save(fig, "blink_fig2.png")

# ---------------------------------------------------------------- fig 3: combinatorial explosion
ns = list(range(2, 26))
logways = [math.log10(math.e * math.factorial(n) - 1) for n in ns]
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.plot(ns, logways, marker="o", ms=4, color="#7a1f2b")
ax.set_xlabel("Shots in the scene (n)")
ax.set_ylabel("log10 of possible assemblies  (e x n! - 1)")
ax.set_title("Fig 3 — Astronomical numbers: 25 shots -> ~10^25 versions",
             fontsize=12, weight="bold")
ax.annotate("n=25: ~4 x 10^25 ways", xy=(25, logways[-1]), xytext=(13, logways[-1] - 4),
            arrowprops=dict(arrowstyle="->", color="#2c4a6b"))
ax.annotate("n=2: 4 ways", xy=(2, logways[0]), xytext=(4, logways[0] + 3),
            arrowprops=dict(arrowstyle="->", color="#2c4a6b"))
ax.grid(True, alpha=0.3)
fig.tight_layout()
save(fig, "blink_fig3.png")

# ---------------------------------------------------------------- fig 4: marble vs clay
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title("Fig 4 — Marble and clay: KEM reveals, Moviola builds",
             fontsize=12, weight="bold")
ax.text(2.5, 4.6, "KEM — MARBLE (linear)", ha="center", weight="bold")
ax.text(7.5, 4.6, "MOVIOLA — CLAY (random-access)", ha="center", weight="bold")
# marble: big block, chips removed, statue inside
ax.add_patch(Rectangle((0.7, 1.2), 3.6, 2.8, fc="#cfd8dc", ec="#2c4a6b", lw=1.4))
ax.add_patch(Rectangle((1.6, 1.2), 1.8, 2.8, fc="#f7e8d0", ec="#7a1f2b", lw=1.4))
ax.text(2.5, 2.6, "film\ninside", ha="center", va="center", fontsize=9)
ax.text(2.5, 0.8, "leave 10-min rolls whole;\nreveal by taking away", ha="center", fontsize=9)
# clay: small pellets stacked
y = 1.2
for i, w in enumerate([3.4, 2.8, 2.2, 1.6, 1.0]):
    ax.add_patch(Rectangle((7.5 - w / 2, y), w, 0.5, fc="#e8c9a0", ec="#7a1f2b", lw=1.2))
    y += 0.55
ax.text(7.5, 0.8, "emulsify into shots;\nbuild up pellet by pellet", ha="center", fontsize=9)
arrow(ax, 4.6, 2.6, 5.4, 2.6)
ax.text(5.0, 3.0, "same\nmaterial", ha="center", fontsize=9)
fig.tight_layout()
save(fig, "blink_fig4.png")

# ---------------------------------------------------------------- fig 5: quickening pace
fig, ax = plt.subplots(figsize=(9, 4.8))
films = ["Sunset Blvd.\n1950", "The Third Man\n1949", "The Sixth Sense\n1999", "Fight Club\n(final 20 min, 1999)"]
cuts = [85, 225, 170, 375]
cols = ["#5b7a99", "#c98a2e", "#b0563a", "#7a1f2b"]
bars = ax.bar(films, cuts, color=cols)
ax.set_ylabel("Cuts in 20 minutes")
ax.set_title("Fig 5 — Films are getting faster (but pace must fit the film)",
             fontsize=12, weight="bold")
for b, c in zip(bars, cuts):
    ax.text(b.get_x() + b.get_width() / 2, c + 8, str(c), ha="center")
ax.axhline(85, color="#5b7a99", ls="--", lw=1)
ax.text(0, 100, "1950 pace", color="#5b7a99", fontsize=9, ha="center",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#5b7a99", alpha=0.9))
ax.set_ylim(0, 420)
fig.tight_layout()
save(fig, "blink_fig5.png")

print("done: 5 figures")
