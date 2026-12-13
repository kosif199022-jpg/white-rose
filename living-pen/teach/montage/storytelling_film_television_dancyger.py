#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Executable demo for: Ken Dancyger, Storytelling for Film and Television
(Routledge, 2019) — lesson teach/montage/storytelling-film-television-dancyger.md

Draws 5 story-structure diagrams (the book's core procedures, executed):
  fig1  Three-act structure: critical moment, catalytic event, midpoint,
        act breaks, resolution (Ch. 2; Glossary: 90% of features).
  fig2  Premise as two opposing choices + character population
        (helpers / harmers, 6-10 characters) (Ch. 2).
  fig3  Character arc in three points: emotional state at the crisis,
        change by the end, and how (Ch. 2).
  fig4  Shot-size ladder: emotional intensity vs. shot scale, from
        extreme long shot to extreme close-up (Ch. 10).
  fig5  Pace curve of a set piece: fast cutting that slows to signal
        the end (Ch. 10, Greengrass/Bourne model).

Run:  python3 storytelling_film_television_dancyger.py
Exit 0 on success; writes 5 PNG figures next to this file.
"""

import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")
    return path


# ---------------------------------------------------------------- fig 1
def fig_three_act():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_title("Three-Act Structure (Dancyger Ch. 2)", fontsize=13)
    # tension curve: rise, fall at midpoint pivot, rise to climax, resolve
    x = [0, 5, 10, 25, 40, 50, 60, 75, 85, 95, 100]
    y = [1, 2, 4, 5, 4, 6, 7, 8, 9.5, 9, 2]
    ax.plot(x, y, color="#7b1e26", lw=2.5)
    ax.fill_between(x, y, color="#7b1e26", alpha=0.10)
    # act boundaries: Act I 0-25, Act II 25-75, Act III 75-100
    for bx, label in ((25, "Act I break"), (75, "Act II break")):
        ax.axvline(bx, color="gray", ls="--", lw=1)
        ax.text(bx, 0.5, label, ha="center", fontsize=9, color="gray")
    ax.text(12.5, 11.0, "ACT I — setup", ha="center", fontsize=10, fontweight="bold")
    ax.text(50, 11.0, "ACT II — confrontation (2x length)", ha="center", fontsize=10, fontweight="bold")
    ax.text(87.5, 11.0, "ACT III — resolution", ha="center", fontsize=10, fontweight="bold")
    marks = [
        (2, 1.6, "critical moment\n(opening)", (24, 14)),
        (10, 4.6, "catalytic event\n(~10 min in)", (0, 14)),
        (50, 6.6, "midpoint:\npremise pivots", (0, 14)),
        (85, 10.1, "climax:\nthe choice forced", (0, -30)),
        (98, 2.6, "resolution", (0, 14)),
    ]
    for mx, my, text, xytext in marks:
        ax.plot([mx], [my - 0.4], "o", color="#7b1e26")
        ax.annotate(text, (mx, my - 0.4), textcoords="offset points",
                    xytext=xytext, ha="center", fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 11.5)
    ax.set_xlabel("screen time (%)")
    ax.set_ylabel("dramatic tension")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", alpha=0.25)
    return save(fig, "storytelling_film_television_dancyger_fig1_three_act.png")


# ---------------------------------------------------------------- fig 2
def fig_premise_population():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_title("Premise: Two Opposing Choices + Character Population (Ch. 2)", fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    # premise fork
    ax.annotate("", xy=(8.6, 3.6), xytext=(1.4, 3.6),
                arrowprops=dict(arrowstyle="->", lw=2, color="#7b1e26"))
    ax.text(1.4, 3.9, "PREMISE (the spine, in every scene)", fontsize=10,
            fontweight="bold", color="#7b1e26", va="bottom")
    ax.text(1.4, 3.3, "main character faces two opposing choices", fontsize=9.5, va="top")
    # two options
    for x, label, color in ((3.0, "OPTION A: grow\n(transform)", "#2e6b34"),
                            (7.0, "OPTION B: shrivel\n(refuse change)", "#8a5a00")):
        ax.add_patch(plt.Rectangle((x - 1.15, 1.9), 2.3, 0.9, fc=color, alpha=0.15,
                                   ec=color, lw=1.5))
        ax.text(x, 2.35, label, ha="center", va="center", fontsize=9.5, color=color,
                fontweight="bold")
    ax.annotate("", xy=(3.0, 2.8), xytext=(4.6, 3.6),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#2e6b34",
                                connectionstyle="arc3,rad=0.25"))
    ax.annotate("", xy=(7.0, 2.8), xytext=(5.4, 3.6),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#8a5a00",
                                connectionstyle="arc3,rad=-0.25"))
    # population
    ax.text(5, 1.45, "CHARACTER POPULATION: 6–10 people, split into", ha="center",
            fontsize=10, fontweight="bold")
    ax.text(2.6, 0.55, "HELPERS\npush toward Option A", ha="center", fontsize=9.5, color="#2e6b34")
    ax.text(5.0, 0.55, "MAIN CHARACTER\nis their own antagonist too", ha="center",
            fontsize=9.5, color="#7b1e26", fontweight="bold")
    ax.text(7.4, 0.55, "HARMERS\npush toward Option B", ha="center", fontsize=9.5, color="#8a5a00")
    ax.text(5, 0.05, "two key relationships embody the two premise options", ha="center",
            fontsize=8.5, style="italic", color="gray")
    return save(fig, "storytelling_film_television_dancyger_fig2_premise_population.png")


# ---------------------------------------------------------------- fig 3
def fig_character_arc():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_title("Character Arc in Three Points (Ch. 2)", fontsize=13)
    x = [0, 25, 50, 75, 90, 100]
    # emotional state: starts confident, crisis dips low, change rises past start
    y = [6, 5, 2.5, 4, 8, 8.5]
    ax.plot(x, y, color="#1f4e79", lw=2.5, marker="o")
    ax.fill_between(x, y, color="#1f4e79", alpha=0.08)
    for bx in (25, 75):
        ax.axvline(bx, color="gray", ls="--", lw=1)
    ax.annotate("POINT 1: emotional state\nat the crisis (lowest point)", (50, 2.5),
                textcoords="offset points", xytext=(0, -52), ha="center", fontsize=9)
    ax.annotate("POINT 2: change by the end\n(transformed state)", (100, 8.5),
                textcoords="offset points", xytext=(-8, 10), ha="right", fontsize=9)
    ax.annotate("POINT 3: HOW — a transformative\nrelationship and/or plot pressure",
                (75, 4), textcoords="offset points", xytext=(30, 26), ha="left",
                fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#1f4e79"))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10.5)
    ax.set_xlabel("screen time (%)")
    ax.set_ylabel("emotional state / growth")
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", alpha=0.25)
    return save(fig, "storytelling_film_television_dancyger_fig3_character_arc.png")


# ---------------------------------------------------------------- fig 4
def fig_shot_scale():
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_title("Shot Scale Ladder: Closer Camera = Stronger Feeling (Ch. 10)", fontsize=13)
    scales = ["ELS\n(extreme\nlong shot)", "LS\n(long shot)", "MS\n(medium shot)",
              "MCU\n(medium\nclose-up)", "CU\n(close-up)", "ECU\n(extreme\nclose-up)"]
    # emotional intensity rises as the shot tightens
    intensity = [1, 2, 4, 6, 8, 10]
    # frame width shrinks as the shot tightens
    widths = [9.5, 7.5, 5.5, 4.0, 2.6, 1.4]
    colors = ["#d9d9d9", "#c9c9c9", "#a8c4d4", "#7ba7c4", "#4a7ba6", "#7b1e26"]
    ax.bar(range(6), intensity, width=0.62, color=colors, edgecolor="black", lw=0.5)
    for i, (w, inten) in enumerate(zip(widths, intensity)):
        if i == 5:
            # ECU bar is dark red: label inside it in white (D3); value is
            # illustrative, not from the book (D6) — three short lines so the
            # white text stays on the dark bar (a one-line label spilled
            # past the bar edges and read as truncated white-on-white)
            ax.text(i, inten - 1.2, "frame width\n~1.4\n(illustrative)", ha="center",
                    va="center", fontsize=7.5, color="white")
        else:
            ax.text(i, inten + 0.5, f"frame width ~{w} (illustrative)", ha="center",
                    fontsize=8, color="gray")
    ax.set_xticks(range(6))
    ax.set_xticklabels(scales, fontsize=9)
    ax.set_ylabel("emotional intensity / dramatic emphasis")
    ax.set_ylim(0, 11.5)
    ax.text(0.02, 0.96, "ELS: establish place + tone   |   LS: follow action, transitions",
            transform=ax.transAxes, fontsize=8.5, va="top")
    ax.text(0.02, 0.90, "MS: conversations + subtext   |   CU/ECU: emotion + specificity",
            transform=ax.transAxes, fontsize=8.5, va="top")
    # caption below the axes (was a right-aligned note at (0.98, 0.90) that
    # collided with the ECU bar label and rendered black-on-dark-red)
    ax.text(0.5, -0.30, "reaction shot = subtext  |  cutaway = plant a payoff",
            transform=ax.transAxes, fontsize=8.5, va="top", ha="center")
    ax.grid(axis="y", alpha=0.25)
    return save(fig, "storytelling_film_television_dancyger_fig4_shot_scale.png")


# ---------------------------------------------------------------- fig 5
def fig_pace():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_title("Pace of a Set Piece: Fast Cutting That Slows to Signal the End (Ch. 10)",
                 fontsize=13)
    # shot duration (seconds) across a 12-minute chase/set piece
    t = list(range(0, 13))
    dur = [6.0, 4.5, 3.0, 2.2, 1.8, 1.5, 1.2, 1.0, 1.1, 1.6, 3.0, 6.5, 12.0]
    ax.plot(t, dur, color="#7b1e26", lw=2.5, marker="o")
    ax.fill_between(t, dur, color="#7b1e26", alpha=0.10)
    ax.axhline(2.0, color="gray", ls=":", lw=1)
    ax.text(12.2, 2.1, "fast-cut zone", ha="right", fontsize=8.5, color="gray")
    ax.annotate("opening: longer shots\nestablish the geography", (0, 6.0),
                textcoords="offset points", xytext=(18, 8), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7b1e26"))
    ax.annotate("climax: shortest shots\n(maximum energy)", (7, 1.0),
                textcoords="offset points", xytext=(0, 18), ha="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7b1e26"))
    ax.annotate("slowing pace signals\nthe end (Bourne model)", (12, 12.0),
                textcoords="offset points", xytext=(-12, 10), ha="right", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#7b1e26"))
    ax.set_xlim(-0.3, 12.3)
    ax.set_ylim(0, 14)
    ax.set_xlabel("minutes into the set piece")
    ax.set_ylabel("average shot duration (seconds)")
    ax.grid(axis="y", alpha=0.25)
    return save(fig, "storytelling_film_television_dancyger_fig5_pace.png")


def main():
    paths = [
        fig_three_act(),
        fig_premise_population(),
        fig_character_arc(),
        fig_shot_scale(),
        fig_pace(),
    ]
    assert len(paths) == 5 and all(os.path.getsize(p) > 0 for p in paths)
    print("ALL FIGURES WRITTEN: 5/5")


if __name__ == "__main__":
    main()
