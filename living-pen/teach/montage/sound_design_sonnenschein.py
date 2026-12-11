#!/usr/bin/env python3
"""Sonnenschein — Sound Design: The Expressive Power of Music, Voice, and
Sound Effects in Cinema (2001): executable sound-design diagrams.

Builds 5 figures from the book's procedures (all values computed, not drawn
by hand):
 1. sound envelope: impulsive gunshot vs reverberant wind (attack-body-decay)
 2. hearing range: log frequency landmarks 20-20,000 Hz + decibel ladder
 3. visual map: bipolar curves over story time (clock 4/4 death vs
    heartbeat 3/4 life, after the Negociacao Mortal example)
 4. sound map draft 1: sequences x categories (concrete / musical / music /
    voice) grid
 5. auditory hierarchy (3 levels, max 2 figures at once) + sonata tension
    arc (exposition - development - recapitulation)

Run:  python3 sound_design_sonnenschein.py
Output: sound_design_fig1.png .. sound_design_fig5.png (same directory)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "figure.dpi": 150})

NAVY = "#2c4a6b"
TEAL = "#2e7d6b"
RUST = "#b3543f"
GOLD = "#c08a2d"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")
    return path


# ---------------------------------------------------------------- fig 1
# Envelope = attack / body / decay. Impulsive: fast attack, fast decay.
# Reverberant: slow rise, long decay. Computed as analytic envelopes.
t = np.linspace(0, 3.0, 600)
impulsive = np.exp(-6.0 * t) * (t < 0.4) + np.exp(-6.0 * 0.4) * np.exp(-8 * (t - 0.4)) * (t >= 0.4)
impulsive = np.where(t < 0.05, t / 0.05, impulsive)  # near-instant attack
impulsive = impulsive / impulsive.max()
reverb = (1 - np.exp(-1.2 * t)) * np.exp(-0.8 * t)
reverb = reverb / reverb.max()

fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(t, impulsive, color=RUST, lw=2, label="Impulsive: gunshot in open air (fast attack, fast decay)")
ax.plot(t, reverb, color=TEAL, lw=2, label="Reverberant: wind howling through a tunnel (slow rise, long decay)")
ax.fill_between(t, impulsive, alpha=0.12, color=RUST)
ax.fill_between(t, reverb, alpha=0.12, color=TEAL)
ax.annotate("ATTACK", xy=(0.05, 1.0), xytext=(0.35, 1.05), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=NAVY))
ax.annotate("BODY", xy=(1.1, 0.62), xytext=(1.35, 0.85), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=NAVY))
ax.annotate("DECAY", xy=(2.5, 0.14), xytext=(2.15, 0.45), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=NAVY))
ax.set_xlim(0, 3.0); ax.set_ylim(0, 1.18)
ax.set_xlabel("Time (seconds)"); ax.set_ylabel("Relative amplitude")
ax.set_title("Fig 1 — Sound SHAPE (envelope): attack - body - decay", fontsize=12, weight="bold")
ax.legend(loc="upper right", fontsize=9); ax.grid(alpha=0.25)
save(fig, "sound_design_fig1_envelope.png")

# ---------------------------------------------------------------- fig 2
# Log-frequency landmarks from Table 3-3 + decibel ladder from Table 3-2.
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6.4), sharex=False)
freqs = [10, 20, 27, 50, 80, 263, 400, 1000, 4186, 10000, 20000]
labels = ["10 Hz\nearthquake", "20 Hz\nhearing floor", "27 Hz\nlowest piano",
          "50 Hz\nlow singing", "80 Hz\nlow male voice", "263 Hz\nmiddle C",
          "400 Hz\nhigh speech", "1 kHz\nhigh singing", "4,186 Hz\nhighest piano",
          "10 kHz\nconsonant hiss", "20 kHz\nhearing ceiling"]
ax1.set_xscale("log"); ax1.set_xlim(8, 30000)
ax1.hlines(1, 8, 30000, color=NAVY, lw=2)
# (xoffset, yoffset) per label: three staggered levels in the dense left
# cluster (10/20/27 Hz sit only ~0.4 dex apart) so no two labels share a
# row; the 10 Hz label is also nudged right so it is not clipped by the
# left edge, and the 4,186 Hz label sits a level above 10 kHz.
offsets = [(24, 26), (10, 64), (-6, 88), (12, 64), (0, 26),
           (0, 26), (0, 64), (0, 26), (0, 64), (0, 26), (-8, 64)]
for f, lab, (dx, dy) in zip(freqs, labels, offsets):
    ax1.plot([f], [1], "o", color=RUST, ms=6)
    ax1.annotate(lab, xy=(f, 1), xytext=(dx, dy), textcoords="offset points",
                 ha="center", fontsize=7.5,
                 arrowprops=dict(arrowstyle="-", color="#888888", lw=0.7))
ax1.axvspan(20, 20000, color=TEAL, alpha=0.07)
# Banner BELOW the line (was at y=1.18, striking through the labels):
# the label row lives above y=1, so the banner sits clear underneath.
ax1.text(200, 0.78, "human hearing 20 - 20,000 Hz", fontsize=9, color=TEAL, weight="bold")
ax1.set_ylim(0.7, 1.78); ax1.set_yticks([])
ax1.set_title("Fig 2a — PITCH: frequency landmarks (log scale)", fontsize=12, weight="bold")
ax1.grid(axis="x", alpha=0.25, which="both")

db = [0, 10, 30, 40, 60, 70, 80, 90, 100, 110, 120, 130]
db_lab = ["threshold", "rustling leaves", "whisper", "quiet home", "conversation",
          "film dialogue", "loudest TV", "analog film peaks", "shouting / jackhammer",
          "rock music / digital peaks", "jet take-off", "threshold of pain"]
colors = plt.cm.YlOrRd(np.linspace(0.15, 0.95, len(db)))
ax2.barh(db_lab, db, color=colors, edgecolor="white")
for i, v in enumerate(db):
    ax2.text(v + 2, i, f"{v} dB", va="center", fontsize=8)
ax2.set_xlim(0, 150); ax2.set_xlabel("Decibels (log scale: +10 dB = 10x energy)")
ax2.set_title("Fig 2b — INTENSITY: the decibel ladder (Table 3-2)", fontsize=12, weight="bold")
ax2.grid(axis="x", alpha=0.25)
save(fig, "sound_design_fig2_spectrum.png")

# ---------------------------------------------------------------- fig 3
# Visual map (Ch.1, Figs 1-2/1-3): two bipolar curves over story time.
# Death/clock: high, mechanical, constant 4/4 — rises to dominate at the
# kidnapping, dips, then peaks at the final seduction. Life/heartbeat: low,
# organic, varying 3/4 — suppressed early, rises as Mario resists.
x = np.linspace(0, 100, 400)
death = 0.55 + 0.45 * np.sin(np.linspace(0, np.pi, 400)) ** 0.7
death = death * (0.55 + 0.45 * (x / 100))  # grows toward the climax
life = 0.75 - 0.55 * np.sin(np.linspace(0, np.pi, 400)) ** 0.8
life = life * (0.45 + 0.55 * (1 - x / 100)) + 0.12 * np.sin(x / 6.0)
life = np.clip(life, 0.05, 1.0)

fig, ax = plt.subplots(figsize=(9, 4.6))
ax.plot(x, death, color=RUST, lw=2.5, label="DEATH — clock: high, mechanical, constant 4/4 beat")
ax.plot(x, life, color=TEAL, lw=2.5, label="LIFE — heartbeat: low, organic, varying 3/4 beat")
ax.fill_between(x, death, alpha=0.10, color=RUST)
ax.fill_between(x, life, alpha=0.10, color=TEAL)
for xp, lab in [(8, "Mario meets\nDeath (7-year\nprophecy)"), (48, "kidnapped,\nhooded,\ncabin"),
                (82, "Death reveals\nherself"), (97, "final seduction\nCLIMAX")]:
    ax.axvline(xp, color="#999999", ls=":", lw=1)
    ax.text(xp, 1.06, lab, ha="center", fontsize=8)
ax.set_xlim(0, 100); ax.set_ylim(0, 1.25)
ax.set_xlabel("Story time (film timeline)")
ax.set_ylabel("Dominance of the theme")
ax.set_title("Fig 3 — VISUAL MAP: two bipolar curves crossing to one climax", fontsize=12, weight="bold")
# Legend moved OUTSIDE the plot, below the axes: the old "upper left"
# legend covered the top-left plot-point annotations.
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), fontsize=9)
ax.grid(alpha=0.25)
save(fig, "sound_design_fig3_bipolar_map.png")

# ---------------------------------------------------------------- fig 4
# Sound map draft 1 (Ch.1, Fig 1-4): sequences (rows) x 4 categories.
seqs = ["1. Cornfield\nnight", "2. Fence /\nbulldog", "3. Horse race\ncrowd", "4. Restaurant\nrevelation", "5. Cabin\nseduction"]
cats = ["CONCRETE\n(diegetic)", "MUSICAL SOUNDS\n(dissociated)", "MUSIC\n(score)", "VOICE\n(all mouth sounds)"]
cells = [
    ["cornstalk\nrustle", "single frog\ncroak (low)", "—", "held breath"],
    ["chain clink\nfence creak", "dog growl\ncrescendo", "—", "boy's forced\nbreathing"],
    ["hooves pound\ncrowd chant", "—", "driving beat", "Frank hoots\nPeter growls"],
    ["silverware\nmurmur fades", "magical\nvacuum", "theme drops\nout", "whispered\nconfession"],
    ["clock tick\n4/4", "heartbeat\n3/4 triplets", "clock vs heart\ncounterpoint", "Death's\nlow murmur"],
]
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.set_xlim(0, 4); ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title("Fig 4 — SOUND MAP (draft 1): time runs down, sound runs across",
             fontsize=12, weight="bold", pad=12)
palette = ["#f7e8d0", "#dcebe8", "#dbe7f5", "#e6dcf0"]
for j, c in enumerate(cats):
    ax.add_patch(FancyBboxPatch((j, 4.15), 0.92, 0.7,
                                boxstyle="round,pad=0.02,rounding_size=0.03",
                                fc=NAVY, ec=NAVY))
    ax.text(j + 0.46, 4.5, c, ha="center", va="center", fontsize=9,
            color="white", weight="bold")
for i, s in enumerate(seqs):
    y = 3.15 - i * 0.8
    ax.text(-0.08, y + 0.35, s, ha="right", va="center", fontsize=9, weight="bold")
    for j in range(4):
        fc = palette[j] if cells[i][j] != "—" else "#f2f2f2"
        ax.add_patch(FancyBboxPatch((j, y), 0.92, 0.7,
                                    boxstyle="round,pad=0.02,rounding_size=0.03",
                                    fc=fc, ec="#888888", lw=0.9))
        ax.text(j + 0.46, y + 0.35, cells[i][j], ha="center", va="center", fontsize=8.5)
save(fig, "sound_design_fig4_soundmap.png")

# ---------------------------------------------------------------- fig 5
# (a) Auditory hierarchy: 3 levels; max 2 figures at once (Murch).
# (b) Sonata tension arc: exposition - development - recapitulation.
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.6))
levels = [("LEVEL 1 — FIGURE", "consciously heard\n(dialogue / key sound)", "#b3543f"),
          ("LEVEL 2 — SUPPORT", "heard, not commanding\n(ambience / music bed)", "#c08a2d"),
          ("LEVEL 3 — GROUND", "unnoticed, builds reality\n(room tone / keynote)", "#2e7d6b")]
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.axis("off")
ax1.set_title("Fig 5a — Auditory hierarchy\n(max 2 figures at once)", fontsize=11, weight="bold")
widths = [9.0, 6.5, 4.0]
y = 8.2
for (title, sub, col), w in zip(levels, widths):
    ax1.add_patch(Rectangle(((10 - w) / 2, y), w, 2.2, fc=col, ec="white", lw=1.5))
    ax1.text(5, y + 1.45, title, ha="center", va="center", fontsize=9,
             color="white", weight="bold")
    ax1.text(5, y + 0.6, sub, ha="center", va="center", fontsize=8, color="white")
    y -= 2.7
ax1.text(5, 0.3, "sounds jump between levels as the mix pulls them up / down",
         ha="center", fontsize=8, style="italic")

xx = np.linspace(0, 100, 500)
# exposition: two themes stated, low tension; development: rising, jagged;
# recapitulation: return home, resolution.
tension = np.piecewise(
    xx,
    [xx < 30, (xx >= 30) & (xx < 70), xx >= 70],
    [lambda v: 0.30 + 0.10 * np.sin(v / 3.0),
     lambda v: 0.30 + 0.65 * ((v - 30) / 40) + 0.12 * np.sin(v * 1.7),
     lambda v: 0.95 - 0.65 * ((v - 70) / 30) + 0.05 * np.sin(v / 2.0)])
ax2.plot(xx, tension, color=NAVY, lw=2)
ax2.fill_between(xx, tension, alpha=0.12, color=NAVY)
ax2.axvspan(0, 30, color=TEAL, alpha=0.10)
ax2.axvspan(30, 70, color=RUST, alpha=0.10)
ax2.axvspan(70, 100, color=GOLD, alpha=0.14)
ax2.text(15, 0.12, "EXPOSITION\ntwo themes", ha="center", fontsize=8.5, weight="bold")
ax2.text(50, 0.12, "DEVELOPMENT\ntension / key changes", ha="center", fontsize=8.5, weight="bold")
ax2.text(85, 0.12, "RECAPITULATION\nreturn home", ha="center", fontsize=8.5, weight="bold")
ax2.set_xlim(0, 100); ax2.set_ylim(0, 1.15)
ax2.set_xlabel("Story / musical time"); ax2.set_ylabel("Tension")
ax2.set_title("Fig 5b — Sonata arc = hero's journey", fontsize=11, weight="bold")
ax2.grid(alpha=0.25)
fig.suptitle("Fig 5 — Hierarchy of attention + dramatic evolution", fontsize=12, weight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "sound_design_fig5_hierarchy.png")

print("ALL FIGURES DONE")
