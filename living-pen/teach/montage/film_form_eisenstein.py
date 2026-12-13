#!/usr/bin/env python3
"""Film Form — Eisenstein: executable montage procedures.

Lesson: teach/montage/film-form-eisenstein.md
Source: Sergei Eisenstein, Film Form (1949), ed./trans. Jay Leyda,
archive.org item in.ernet.dli.2015.234226 (full _djvu.txt, 14,456 lines).

Produces 5 figures in teach/montage/:
  fig1 five methods ladder (metric -> rhythmic -> tonal -> overtonal -> intellectual)
  fig2 metric vs rhythmic shot-length plans
  fig3 tonal montage: light-vibration curves (fog vs harvest)
  fig4 collision: shot as montage cell, ideogram product
  fig5 intellectual montage + Potemkin five-act structure with caesurae

Run: python3 film_form_eisenstein.py   (exit 0; prints figure paths + sizes)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

plt.rcParams.update({"font.size": 10, "axes.titlesize": 12,
                     "figure.dpi": 150})


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"{name}: {os.path.getsize(path)} bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_ladder():
    methods = [
        ("1  METRIC", "absolute shot lengths\nsimple ratios 3:2, 2:1\ntension = shorten, keep proportions"),
        ("2  RHYTHMIC", "content inside the frame\nco-decides the length\noff-beat violation accelerates"),
        ("3  TONAL", "dominant emotional sound\nof the piece (light, graphic)\ntension = intensify the dominant"),
        ("4  OVERTONAL", "ALL stimuli of the shot\ncalculated together\nphysiological total feeling"),
        ("5  INTELLECTUAL", "conflict of intellectual\novertones; a chain of images\nthat reasons, step by step"),
    ]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("The five methods of montage — each grows out of the conflict of the one below it",
                 fontsize=12, pad=12)
    for i, (title, body) in enumerate(methods):
        y = 5.15 - i * 1.0
        ax.add_patch(Rectangle((0.3, y - 0.39), 9.4, 0.78, facecolor="#f4ead8",
                               edgecolor="#7a1f1f", linewidth=1.6))
        ax.text(0.55, y, title, ha="left", va="center",
                fontsize=10, fontweight="bold", color="#7a1f1f")
        ax.text(2.9, y, body, ha="left", va="center", fontsize=8.5)
    ax.text(5, 0.25, "metric -> rhythmic: length vs. movement in frame  |  "
            "rhythmic -> tonal: rhythm vs. tone  |  tonal -> overtonal: dominant vs. overtone",
            ha="center", fontsize=8.5, style="italic")
    return save(fig, "film_form_fig1_methods.png")


# ---------------------------------------------------------------- fig 2
def fig2_metric_vs_rhythmic():
    # Metric: 3:2:1 pattern, shortened proportionally (march-time acceleration)
    metric = [12, 8, 4, 12, 8, 4, 6, 4, 2, 6, 4, 2]
    # Rhythmic (Odessa steps): metric base violated by off-beat drum of feet,
    # then transfer to a new intensity level (baby carriage)
    rhythmic = [12, 8, 4, 10, 7, 5, 9, 6, 3, 14, 11, 8]
    x = np.arange(len(metric))
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 5.4), sharex=True)
    axes[0].bar(x, metric, color="#7a1f1f")
    axes[0].set_title("METRIC montage: absolute lengths, formula 3:2:1, shortened in proportion")
    axes[0].set_ylabel("shot length (frames)")
    axes[0].set_ylim(0, 16)
    for i, v in enumerate(metric):
        axes[0].text(i, v + 0.4, str(v), ha="center", fontsize=8)
    axes[1].bar(x, rhythmic, color="#1f4d7a")
    axes[1].bar([9, 10, 11], [14, 11, 8], color="#c98a1b")
    axes[1].set_title("RHYTHMIC montage (Odessa steps): off-beat feet violate the meter, "
                      "then the baby carriage takes over as accelerator")
    axes[1].set_ylabel("shot length (frames)")
    axes[1].set_xlabel("shot number in the sequence")
    axes[1].set_ylim(0, 18)
    axes[1].annotate("transfer to a new intensity:\nrolling descent",
                     xy=(9, 14), xytext=(6.2, 16.5),
                     arrowprops=dict(arrowstyle="->", color="#c98a1b"),
                     fontsize=9, color="#8a5a00")
    fig.tight_layout()
    return save(fig, "film_form_fig2_metric_rhythmic.png")


# ---------------------------------------------------------------- fig 3
def fig3_tonal():
    t = np.linspace(0, 1, 60)
    # Fog sequence (Potemkin): dark grey -> misty white, rising light vibration
    fog = 0.25 + 0.65 * t ** 1.4
    # Harvest sequence (Old and New): light grey -> leaden black, falling
    harvest = 0.75 - 0.60 * t ** 1.2
    # Wind/rain secondary rhythmic dominant in the harvest: dissonance
    wind = 0.15 + 0.55 * t
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(t, fog, color="#5a7a8a", linewidth=2.4,
            label="fog sequence (Potemkin): dark grey -> misty white  |  lyrical minor, consonance")
    ax.plot(t, harvest, color="#3a3a3a", linewidth=2.4,
            label="harvest sequence (Old and New): light grey -> leaden black  |  tragic minor")
    ax.plot(t, wind, color="#c98a1b", linewidth=1.6, linestyle="--",
            label="secondary dominant: wind -> rain (rising dynamics, dissonance vs. darkening sky)")
    ax.set_xlabel("progress through the sequence")
    ax.set_ylabel("light vibration (relative brightness)")
    ax.set_title("TONAL montage: cut on the emotional sound of the piece, not on its length")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    ax.grid(alpha=0.3)
    return save(fig, "film_form_fig3_tonal.png")


# ---------------------------------------------------------------- fig 4
def fig4_collision():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6))
    # Left: conflicts inside the frame
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Conflict INSIDE the shot\n(potential montage)")
    ax.add_patch(Rectangle((1, 1), 8, 8, fill=False, edgecolor="black", linewidth=2))
    ax.annotate("", xy=(8.5, 8.5), xytext=(1.5, 1.5),
                arrowprops=dict(arrowstyle="->", color="#7a1f1f", lw=2))
    ax.annotate("", xy=(1.5, 8.5), xytext=(8.5, 1.5),
                arrowprops=dict(arrowstyle="->", color="#1f4d7a", lw=2))
    ax.add_patch(Rectangle((3.2, 3.2), 1.2, 1.2, facecolor="#7a1f1f"))
    ax.add_patch(Rectangle((5.8, 5.8), 2.4, 2.4, facecolor="#1f4d7a", alpha=0.55))
    ax.text(5, 1.6, "graphic directions / scales /\nvolumes / masses / depths",
            ha="center", fontsize=9)
    # Right: two shots collide -> concept (ideogram)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Collision of two shots -> a CONCEPT\n(the ideogram: product, not sum)")
    ax.add_patch(Rectangle((0.4, 5.6), 3.6, 3.2, facecolor="#dce8f2",
                           edgecolor="#1f4d7a", linewidth=1.6))
    ax.text(2.2, 7.2, "WATER", ha="center", fontweight="bold", color="#1f4d7a")
    ax.add_patch(Rectangle((6.0, 5.6), 3.6, 3.2, facecolor="#f2dcd8",
                           edgecolor="#7a1f1f", linewidth=1.6))
    ax.text(7.8, 7.2, "EYE", ha="center", fontweight="bold", color="#7a1f1f")
    ax.text(5, 6.6, "+", ha="center", fontsize=18, fontweight="bold")
    ax.add_patch(FancyArrowPatch((5, 5.2), (5, 3.4), arrowstyle="-|>",
                                 mutation_scale=18, color="black", linewidth=1.8))
    ax.add_patch(Rectangle((2.2, 0.6), 5.6, 2.2, facecolor="#f4ead8",
                           edgecolor="black", linewidth=1.6))
    ax.text(5, 1.7, "TO WEEP", ha="center", fontsize=13, fontweight="bold")
    fig.tight_layout()
    return save(fig, "film_form_fig4_collision.png")


# ---------------------------------------------------------------- fig 5
def fig5_structure():
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 5.6))
    # Top: Potemkin five acts, each split in two halves by a caesura
    ax = axes[0]
    acts = ["I\nMen and\nMaggots", "II\nDrama on the\nQuarterdeck",
            "III\nAppeal from\nthe Dead", "IV\nThe Odessa\nSteps",
            "V\nMeeting the\nSquadron"]
    halves = [("exposition", "ferment"), ("tarpaulin", "mutiny"),
              ("mourning", "fury"), ("fraternity", "shooting"),
              ("waiting", "triumph")]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("POTEMKIN: five acts, each cut in two halves by a caesura — "
                 "every transition leaps to the OPPOSITE quality")
    for i, (a, (h1, h2)) in enumerate(zip(acts, halves)):
        x = 0.2 + i * 1.96
        ax.add_patch(Rectangle((x, 0.9), 0.92, 1.5, facecolor="#dce8f2",
                               edgecolor="#1f4d7a"))
        ax.add_patch(Rectangle((x + 0.94, 0.9), 0.92, 1.5, facecolor="#f2dcd8",
                               edgecolor="#7a1f1f"))
        ax.text(x + 0.46, 1.65, h1, ha="center", fontsize=8)
        ax.text(x + 1.40, 1.65, h2, ha="center", fontsize=8)
        ax.text(x + 0.93, 2.75, a, ha="center", fontsize=8.5, fontweight="bold")
        ax.plot([x + 0.93, x + 0.93], [0.9, 2.4], color="#7a1f1f",
                linewidth=2, linestyle="--")
    ax.text(5, 0.35, "caesura in the middle of the whole film: the dead Vakulinchuk + harbour mists — "
            "a dead halt before the second half",
            ha="center", fontsize=9, style="italic")
    # Bottom: intellectual montage — the "gods" of October, descending scale
    ax = axes[1]
    gods = ["Baroque\nChrist", "Orthodox\nikon", "Hindu\nidol", "Buddha", "Eskimo\nidol", "wooden\nfetish"]
    y = [10, 8.4, 6.6, 5.0, 3.4, 1.8]
    ax.plot(range(len(gods)), y, "o-", color="#7a1f1f", linewidth=2.2, markersize=8)
    ax.set_xticks(range(len(gods)))
    ax.set_xticklabels(gods, fontsize=8.5)
    ax.set_ylabel("agreement with the concept of 'God'")
    ax.set_title("INTELLECTUAL montage (October, 'gods'): same denotation, "
                 "images disagree more at each step — the spectator deduces the idea")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "film_form_fig5_structure.png")


def main():
    figs = [fig1_ladder(), fig2_metric_vs_rhythmic(), fig3_tonal(),
            fig4_collision(), fig5_structure()]
    print(f"OK: {len(figs)} figures written to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
