#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Great Expectations -- narrative-arc demo (Living Pen, Wave 10, novels track).

Builds two figures from the novel's structure (own analysis, no quotation):
  1. great_expectations_tension.png -- tension per chapter (59 chapters).
  2. great_expectations_arc.png -- ambition vs guilt vs humility across
     the story (the narrator's inner arc).

Run:  python3 great_expectations_demo.py
Exit: 0 on success, prints ALL CHECKS PASSED.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Data: tension 0-100 per chapter, scored from the story's own turning points.
# Volume I: ch 1-19 (marshes, forge, Satis House, the summons to London)
# Volume II: ch 20-39 (London, debts, the benefactor revealed)
# Volume III: ch 40-59 (flight, trial, illness, return)
# ---------------------------------------------------------------------------
CHAPTERS = list(range(1, 60))
TENSION = [
    55, 45, 50, 40, 60, 45, 55,          # 1-7   marshes, forge, first visit
    65, 70, 55, 60, 50, 55, 60, 75,      # 8-15  Satis House, fight, attack
    60, 55, 70, 65,                      # 16-19 summons, departure
    55, 60, 55, 60, 55, 60, 55, 65,      # 20-27 London, Joe's visit
    60, 70, 55, 60, 65, 60,              # 28-33 Estella returns, Newgate
    65, 75, 60, 70, 75,                  # 34-38 debts, death, coming of age
    95, 90, 85, 80, 85, 80, 85,          # 39-45 benefactor revealed
    80, 75, 85, 90, 85, 80, 85,          # 46-52 hiding, fire, letter
    100, 100,                            # 53-54 trap, river escape, capture
    90, 85,                              # 55-56 trial, sentence, death
    55, 45,                              # 57-58 illness, Joe, wedding
    35,                                  # 59    ruined garden, reunion
]

# Inner arc: 11 checkpoints across the story (percent of the way through).
PROGRESS = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
AMBITION = [10, 30, 55, 70, 80, 85, 60, 40, 25, 15, 10]
GUILT = [20, 40, 45, 50, 60, 70, 90, 95, 85, 60, 30]
HUMILITY = [30, 35, 30, 25, 30, 35, 50, 60, 75, 85, 95]


def volume_of(chapter):
    """Return the volume (1, 2 or 3) holding a chapter number."""
    if 1 <= chapter <= 19:
        return 1
    if 20 <= chapter <= 39:
        return 2
    if 40 <= chapter <= 59:
        return 3
    raise ValueError("chapter out of range: %r" % (chapter,))


def tension_at(chapter):
    """Tension score (0-100) of a chapter."""
    if not 1 <= chapter <= 59:
        raise ValueError("chapter out of range: %r" % (chapter,))
    return TENSION[chapter - 1]


def peak_chapters():
    """Chapters at maximum tension (the twin climax)."""
    top = max(TENSION)
    return [c for c, t in zip(CHAPTERS, TENSION) if t == top], top


def check_data():
    assert len(CHAPTERS) == 59, "need 59 chapters"
    assert len(TENSION) == 59, "need 59 tension values"
    assert all(0 <= t <= 100 for t in TENSION), "tension out of range"
    assert len(PROGRESS) == len(AMBITION) == len(GUILT) == len(HUMILITY)
    assert volume_of(1) == 1 and volume_of(19) == 1
    assert volume_of(20) == 2 and volume_of(39) == 2
    assert volume_of(40) == 3 and volume_of(59) == 3
    peaks, top = peak_chapters()
    assert peaks == [53, 54] and top == 100, (peaks, top)
    assert tension_at(39) == 95, "benefactor reveal must spike"
    assert tension_at(59) == 35, "ending must release tension"
    assert AMBITION[5] > AMBITION[0], "ambition must rise first"
    assert HUMILITY[-1] > HUMILITY[0], "humility must end highest"
    assert GUILT[7] == max(GUILT), "guilt peaks at the trial chapters"


def plot_tension(path):
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(CHAPTERS, TENSION, color="#7a1f2b", linewidth=2)
    ax.fill_between(CHAPTERS, TENSION, color="#7a1f2b", alpha=0.12)
    for edge, label in ((19.5, "Vol. I"), (39.5, "Vol. II")):
        ax.axvline(edge, color="#888888", linestyle="--", linewidth=1)
        ax.text(edge + 0.4, 104, label, fontsize=9, color="#555555")
    ax.text(40.0, 104, "Vol. III", fontsize=9, color="#555555")
    peaks, top = peak_chapters()
    for c in peaks:
        ax.plot(c, top, "o", color="#b8860b", markersize=7)
    ax.annotate("twin climax: trap + river escape (53-54)",
                xy=(53.5, 100), xytext=(30, 92),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="#555555"))
    ax.annotate("benefactor revealed (39)",
                xy=(39, 95), xytext=(24, 97),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="#555555"))
    ax.set_xlim(1, 59)
    ax.set_ylim(0, 110)
    ax.set_xlabel("Chapter")
    ax.set_ylabel("Tension (0-100)")
    ax.set_title("Great Expectations - tension curve across 59 chapters")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_arc(path):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(PROGRESS, AMBITION, label="ambition", color="#7a1f2b",
            linewidth=2, marker="o", markersize=4)
    ax.plot(PROGRESS, GUILT, label="guilt", color="#2b4a7a",
            linewidth=2, marker="s", markersize=4)
    ax.plot(PROGRESS, HUMILITY, label="humility / acceptance",
            color="#2b7a3d", linewidth=2, marker="^", markersize=4)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Story progress (%)")
    ax.set_ylabel("Strength (0-100)")
    ax.set_title("Great Expectations - the narrator's inner arc")
    ax.legend(loc="center left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    check_data()
    tension_path = os.path.join(HERE, "great_expectations_tension.png")
    arc_path = os.path.join(HERE, "great_expectations_arc.png")
    plot_tension(tension_path)
    plot_arc(arc_path)
    for path in (tension_path, arc_path):
        size = os.path.getsize(path)
        assert size > 5000, "%s too small: %d bytes" % (path, size)
        print("wrote %s (%d bytes)" % (os.path.basename(path), size))
    peaks, top = peak_chapters()
    print("chapters: 59 | volumes: 3 | peak tension %d at chapters %s"
          % (top, peaks))
    print("mean tension: %.1f" % (sum(TENSION) / len(TENSION),))
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
