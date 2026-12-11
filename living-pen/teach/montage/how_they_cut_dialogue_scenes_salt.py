#!/usr/bin/env python3
"""Demo for the Barry Salt dialogue-cutting lesson (W10-132).

Builds 5 figures from the paper's own numbers (Scribd doc 342206228,
lines 0-679, read in full). All figures are in frames at 24 fps.
Run:  python3 how_they_cut_dialogue_scenes_salt.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Paper data (percentages / frames, straight from the tables) -------
# film, year, L%, J%, pause(frames), reaction%, A<6%
FILMS = [
    ("It Happened One Night", 1934, 12, 2, 13, 12, 53),
    ("Mr. Smith Goes to Washington", 1939, 10, 7, 6, 21, 83),
    ("Mysterious Mr. Wong", 1939, 2, 11, 13, 38, 32),
    ("The Grapes of Wrath", 1940, 4, 2, 21, 18, 71),
    ("Casablanca", 1942, 12, 4, 12, 6, 59),
    ("Ben-Hur", 1959, 14, 5, 37, 30, 36),
    ("Too Many Crooks", 1959, 64, 5, 14, 21, 62),
    ("On the Beat", 1962, 49, 2, 15, 26, 72),
    ("Stakeout", 1987, 37, 4, 14, 32, 68),
    ("Three to Tango", 1999, 11, 12, 13, 45, 64),
    ("The Talented Mr. Ripley", 1999, 10, 10, 17, 39, 54),
    ("School of Rock", 2003, 14, 19, 10, 30, 58),
    ("Boyhood", 2014, 13, 19, 13, 24, 46),
]
# Shyamalan pause lengths vs control (frames)
SHYAMALAN = [("The Sixth Sense", 1999, 44), ("Unbreakable", 2000, 43),
             ("Signs", 2002, 37), ("What Lies Beneath", 2000, 23)]
# Average pause by era (frames) and ASL (seconds)
ERA_PAUSE = [(1939, 13.6), (1959, 24.3), (1999, 14.0)]
ERA_ASL = [(1959, 8.0), (1999, 5.0), (2014, 4.2)]


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print("wrote", path)
    return path


def fig1_ab_lengths():
    """Fig 1: the A-length / B-length (lead) geometry of a straight cut,
    plus L-cut and J-cut offsets."""
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    fig.suptitle("Dialogue cuts: A-length, B-length (lead), L-cut, J-cut  (24 fps)",
                 fontsize=12)
    specs = [
        ("Straight cut: picture and sound cut together in the pause",
         10, 8, 18),
        ("L-cut: outgoing voice runs under the incoming picture (A < 0)",
         12, 16, 20),
        ("J-cut: incoming voice starts under the outgoing picture",
         12, 8, 9),
    ]
    for ax, (title, cut_x, snd_end, snd_start) in zip(axes, specs):
        ax.set_xlim(0, 24)
        ax.set_ylim(0, 10)
        ax.set_title(title, fontsize=10, loc="left")
        ax.set_yticks([7.5, 2.5])
        ax.set_yticklabels(["picture", "sound"])
        # picture track: outgoing shot then incoming shot
        ax.barh(7.5, cut_x, left=0, height=2.2, color="#4a6fa5")
        ax.barh(7.5, 24 - cut_x, left=cut_x, height=2.2, color="#e08a3c")
        ax.text(cut_x / 2, 7.5, "speaker 1", ha="center", va="center",
                color="white", fontsize=9)
        ax.text(cut_x + (24 - cut_x) / 2, 7.5, "speaker 2", ha="center",
                va="center", color="white", fontsize=9)
        # sound track
        ax.barh(2.5, snd_end, left=0, height=2.2, color="#4a6fa5")
        ax.barh(2.5, 24 - snd_start, left=snd_start, height=2.2,
                color="#e08a3c")
        ax.text(snd_end / 2, 2.5, "voice 1", ha="center", va="center",
                color="white", fontsize=9)
        ax.text(snd_start + (24 - snd_start) / 2, 2.5, "voice 2",
                ha="center", va="center", color="white", fontsize=9)
        ax.axvline(cut_x, color="red", lw=2)
        ax.text(cut_x, 9.1, "picture cut", ha="center", fontsize=8, color="red")
        # A and B arrows between sound end / start and the cut
        ax.annotate("", xy=(cut_x, 5.0), xytext=(snd_end, 5.0),
                    arrowprops=dict(arrowstyle="<->", color="black"))
        ax.text((cut_x + snd_end) / 2, 5.9, "A", ha="center", fontsize=10)
        ax.annotate("", xy=(snd_start, 5.0), xytext=(cut_x, 5.0),
                    arrowprops=dict(arrowstyle="<->", color="black"))
        ax.text((cut_x + snd_start) / 2, 4.3, "B (lead)", ha="center",
                fontsize=10)
        ax.set_xlabel("frames (24 frames = 1 second)")
    return save(fig, "dialogue_scenes_fig1.png")


def fig2_a_under_6():
    """Fig 2: % of dialogue cuts with A-length < 6 frames, by film."""
    names = [f[0] for f in FILMS]
    vals = [f[6] for f in FILMS]
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#c0392b" if v < 50 else "#2e7d32" for v in vals]
    ax.barh(names, vals, color=colors)
    ax.axvline(50, color="black", ls="--", lw=1)
    ax.set_xlabel("% of dialogue cuts with A-length < 6 frames")
    ax.set_title("Cutting just after the speaker finishes is the norm\n"
                 "(red = below 50%)",
                 fontsize=11)
    ax.set_xlim(0, 100)
    for i, v in enumerate(vals):
        ax.text(v + 1, i, str(v), va="center", fontsize=9)
    return save(fig, "dialogue_scenes_fig2.png")


def fig3_l_vs_j():
    """Fig 3: L-edits vs J-edits (%) across the sample."""
    names = [f[0] for f in FILMS]
    l_vals = [f[2] for f in FILMS]
    j_vals = [f[3] for f in FILMS]
    x = range(len(names))
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(x, l_vals, width=0.4, label="L-edits %", color="#4a6fa5")
    ax.bar([i + 0.4 for i in x], j_vals, width=0.4, label="J-edits %",
           color="#e08a3c")
    ax.set_xticks([i + 0.2 for i in x])
    ax.set_xticklabels(names, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("% of dialogue cuts")
    ax.set_title("L-edits were used far more than J-edits until recent times\n"
                 "(Too Many Crooks: 64% L-edits; J-edits rise after 1999)",
                 fontsize=11)
    ax.legend()
    ax.set_ylim(0, 70)
    return save(fig, "dialogue_scenes_fig3.png")


def fig4_pause_and_asl():
    """Fig 4: average pause length by era and ASL decline."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    years = [p[0] for p in ERA_PAUSE]
    pauses = [p[1] for p in ERA_PAUSE]
    ax1.plot(years, pauses, "o-", color="#2e7d32", lw=2)
    for yr, pv in zip(years, pauses):
        ax1.annotate(f"{pv} frames", (yr, pv), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=9)
    ax1.set_xlabel("year")
    ax1.set_ylabel("average pause (frames)")
    ax1.set_title("Pause: ~14 fr (1939) -> ~24 fr (1959) -> ~14 fr (1999)")
    ax1.set_ylim(0, 30)
    ax1.set_xlim(1930, 2005)
    a_years = [a[0] for a in ERA_ASL]
    a_vals = [a[1] for a in ERA_ASL]
    ax2.plot(a_years, a_vals, "s-", color="#c0392b", lw=2)
    for yr, av in zip(a_years, a_vals):
        ax2.annotate(f"{av} s", (yr, av), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=9)
    ax2.set_xlabel("year")
    ax2.set_ylabel("average shot length (seconds)")
    ax2.set_title("ASL: 8 s (1959) -> 5 s (1999) -> ~4 s (today)")
    ax2.set_ylim(0, 10)
    fig.suptitle("Dialogue got slacker 1939-1959, then tight again as cutting sped up",
                 fontsize=11)
    return save(fig, "dialogue_scenes_fig4.png")


def fig5_reactions_and_shyamalan():
    """Fig 5: reaction shots rise with coverage; Shyamalan pauses."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    names = [f[0] for f in FILMS]
    react = [f[5] for f in FILMS]
    yrs = [f[1] for f in FILMS]
    ax1.scatter(yrs, react, s=70, color="#4a6fa5")
    for yr, rv, nm in zip(yrs, react, names):
        ax1.annotate(nm.split()[-1], (yr, rv), fontsize=7,
                     textcoords="offset points", xytext=(3, 3))
    ax1.set_xlabel("year")
    ax1.set_ylabel("reaction shots (% of dialogue-scene shots)")
    ax1.set_title("Reaction shots increase with coverage\n"
                  "(highest in this sample: Three to Tango 45%)")
    ax1.set_ylim(0, 65)
    s_names = [s[0] for s in SHYAMALAN]
    s_vals = [s[2] for s in SHYAMALAN]
    colors = ["#c0392b", "#c0392b", "#c0392b", "#2e7d32"]
    ax2.bar(s_names, s_vals, color=colors)
    ax2.set_xticklabels(s_names, rotation=20, ha="right")
    ax2.set_ylabel("average pause (frames)")
    ax2.set_title("Shyamalan's long pauses (~1.5 s) vs control\n"
                  "(What Lies Beneath: 23 frames)")
    ax2.set_ylim(0, 50)
    for i, v in enumerate(s_vals):
        ax2.text(i, v + 1, str(v), ha="center", fontsize=10)
    fig.suptitle("Reaction shots and the director-driven pause", fontsize=11)
    return save(fig, "dialogue_scenes_fig5.png")


def main():
    paths = [fig1_ab_lengths(), fig2_a_under_6(), fig3_l_vs_j(),
             fig4_pause_and_asl(), fig5_reactions_and_shyamalan()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
    print("OK: 5 figures, exit 0")


if __name__ == "__main__":
    main()
