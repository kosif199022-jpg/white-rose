#!/usr/bin/env python3
"""Karen Everett — Documentary Editing (NewDocEditing, 2019): executable diagrams.

Builds 5 figures from the book's procedures:
 1. Doc Plot Map: ideal three-act arc (peaks at 24 / 54 / 80 / 95 % of TRT)
    against a flawed rough-cut arc (slow start, early low climax, long tail).
 2. Postproduction ladder: allowed length of each cut for a 60-minute film
    (assembly <= +40%, rough cut +/-10%, fine cut +/-3%, locked = 100%).
 3. DOVES compass: Outcome / Vision / Editorial statements feeding one compass.
 4. Story-potential score: 3 + 3 + 2 + 2 = 10 (character, desire, obstacles, climax).
 5. Fundraising trailer: setup -> obstacle -> unresolved ending + contact card.

Run:  python3 documentary_editing_everett.py
Output: documentary_editing_fig1.png .. documentary_editing_fig5.png (same directory)
"""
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


def fig1_plot_map():
    """Doc Plot Map: ideal arc vs flawed rough-cut arc (60-min film)."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    t_ideal = [0, 14.4, 18, 32.4, 36, 48, 52, 57, 60]
    y_ideal = [2, 6, 3, 8, 5, 9, 6, 10, 4]
    t_real = [0, 20, 24, 33, 38, 42, 50, 60]
    y_real = [2, 3, 5, 7, 5, 6, 5, 3]
    ax.plot(t_ideal, y_ideal, "o-", color="#1f6f4a", lw=2, label="Ideal arc (Doc Plot Map)")
    ax.plot(t_real, y_real, "s--", color="#b03a2e", lw=2, label="Flawed rough cut")
    for x, lab in [(14.4, "Act 1 climax\n24%"), (32.4, "Midpoint\n54%"),
                   (48, "Act 2 climax\n80%"), (57, "Act 3 climax\n95%")]:
        ax.axvline(x, color="#888888", lw=0.8, ls=":")
        ax.text(x, 10.7, lab, ha="center", va="bottom", fontsize=8,
                bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2))
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 12.5)
    ax.set_xlabel("Film time (minutes of a 60-minute film)")
    ax.set_ylabel("Emotional intensity")
    ax.set_title("Fig 1 — Doc Plot Map: ideal peaks vs a flawed rough cut")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), fontsize=9, ncol=2)
    ax.grid(True, alpha=0.3)
    save(fig, "documentary_editing_fig1.png")


def fig2_ladder():
    """Postproduction ladder: allowed length of each cut (TRT = 60 min)."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    stages = ["Assembly", "Rough cut", "Fine cut", "Locked picture"]
    lo = [0, 54, 58.2, 60]
    hi = [84, 66, 61.8, 60]
    mid = [(a + b) / 2 for a, b in zip(lo, hi)]
    ax.barh(stages, [b - a for a, b in zip(lo, hi)], left=lo,
            color=["#7fb3d5", "#5499c7", "#2e86c1", "#1a5276"], edgecolor="white")
    for i, (a, b, m) in enumerate(zip(lo, hi, mid)):
        label = f"{a:g}–{b:g} min" if b > a else "60 min exactly"
        if b - a >= 6:
            # wide bar: label inside, white on colour
            ax.text(m, i, label, ha="center", va="center", color="white",
                    fontsize=10, fontweight="bold")
        elif b > a:
            # narrow bar: label to the right of the bar, dark text
            ax.text(b + 1, i, label, ha="left", va="center", color="#1a5276",
                    fontsize=10, fontweight="bold")
        else:
            # zero-width bar: visible diamond marker at 60 + dark label outside
            ax.plot([60], [i], marker="D", color="#b03a2e", markersize=9, zorder=5)
            ax.text(61.5, i, label, ha="left", va="center", color="#1a5276",
                    fontsize=10, fontweight="bold")
    ax.axvline(60, color="#b03a2e", lw=1.5, ls="--")
    ax.text(60.7, 3.55, "TRT = 60 min", color="#b03a2e", fontsize=9)
    ax.set_xlim(0, 90)
    ax.set_xlabel("Cut length (minutes)")
    ax.set_title("Fig 2 — Postproduction ladder: assembly +40%, rough ±10%, fine ±3%, locked 100%")
    ax.invert_yaxis()
    ax.grid(True, axis="x", alpha=0.3)
    save(fig, "documentary_editing_fig2.png")


def fig3_doves():
    """DOVES compass: three statements, one guiding document."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    box(ax, 0.4, 4.2, 2.9, 1.3, "OUTCOME\nMeasurable goals:\naudience, dates,\nfestivals, outlets", fc="#eafaf1", fs=9)
    box(ax, 3.55, 4.2, 2.9, 1.3, "VISION\nIdeal viewer +\nfeeling at credits\n+ action after", fc="#fef9e7", fs=9)
    box(ax, 6.7, 4.2, 2.9, 1.3, "EDITORIAL\nGenre, quest,\nstructure, central\nquestion, length", fc="#fdedec", fs=9)
    box(ax, 3.1, 1.2, 3.8, 1.6, "DOVES COMPASS\nOne page, emailed\nto the team, posted\nover every desk,\nread daily", fc="#eef3f8", fs=10)
    for x in (1.85, 5.0, 8.15):
        ax.add_patch(FancyArrowPatch((x, 4.2), (5.0, 2.9),
                                     arrowstyle="->", mutation_scale=14,
                                     color="#2c4a6b", lw=1.4))
    ax.set_title("Fig 3 — DOVES: Director's Outcome, Vision and Editorial Statement")
    save(fig, "documentary_editing_fig3.png")


def fig4_score():
    """Story-potential score: 3 + 3 + 2 + 2 = 10."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    parts = [("Interesting\ncharacter", 3, "#1f6f4a"),
             ("Specific\ndesire", 3, "#2e86c1"),
             ("Three\nobstacles", 2, "#d4ac0d"),
             ("Intense climax\nscene", 2, "#b03a2e")]
    left = 0
    for label, value, color in parts:
        ax.barh(["Story potential (max 10)"], [value], left=left,
                color=color, edgecolor="white", height=0.5)
        ax.text(left + value / 2, 0, f"+{value}", ha="center", va="center",
                color="white", fontsize=12, fontweight="bold")
        ax.text(left + value / 2, -0.55, label, ha="center", va="top", fontsize=9)
        left += value
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.1, 0.8)
    ax.set_xlabel("Points")
    ax.set_title("Fig 4 — Rating your doc's story potential: 3 + 3 + 2 + 2 = 10")
    ax.grid(True, axis="x", alpha=0.3)
    save(fig, "documentary_editing_fig4.png")


def fig5_trailer():
    """Fundraising trailer (3–7 min): setup -> obstacle -> unresolved ending."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    segments = [
        (0, 30, "#1f6f4a", "SETUP (0–30%)\nWho? What do they want?\nBest shots in first 60 sec\nTitle card explains the film"),
        (30, 58, "#d4ac0d", "OBSTACLE (~50%)\nA twist blocks the quest\nor challenges the thesis\nOne character / one issue"),
        (58, 82, "#b03a2e", "UNRESOLVED ENDING\nSuspense, not solution\nAsk a bigger question\nMake them want more"),
        (82, 100, "#2c4a6b", "CONTACT\nCall to action\nWork-in-progress\n+ copyright"),
    ]
    for x0, x1, color, text in segments:
        ax.add_patch(Rectangle((x0, 3.5), x1 - x0, 4.5, fc=color, ec="white", lw=1.5))
        ax.text((x0 + x1) / 2, 5.75, text, ha="center", va="center",
                color="white", fontsize=7.5, fontweight="bold")
        ax.text((x0 + x1) / 2, 3.0, f"{x0}–{x1}%", ha="center", va="top", fontsize=9)
    ax.annotate("", xy=(99, 8.6), xytext=(1, 8.6),
                arrowprops=dict(arrowstyle="->", color="#2c4a6b", lw=2))
    ax.text(50, 9.2, "Fundraising trailer, 3–7 minutes — linear, simple, no back-story",
            ha="center", fontsize=10, fontweight="bold")
    ax.text(50, 1.2, "Rule: no poorly lit, shaky or inaudible shot — ever.",
            ha="center", fontsize=9, style="italic")
    save(fig, "documentary_editing_fig5.png")


if __name__ == "__main__":
    fig1_plot_map()
    fig2_ladder()
    fig3_doves()
    fig4_score()
    fig5_trailer()
    print("All 5 figures written.")
