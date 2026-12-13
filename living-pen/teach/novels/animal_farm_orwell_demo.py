#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Animal Farm — George Orwell (1945): companion demo for the Living Pen
novels track (reader W10-103, Wave 10).

Own code, written from the craft rules extracted in
teach/novels/animal-farm-orwell.md. No novel text is quoted anywhere here;
all labels are the analyst's own paraphrases in Arabic/English.

What it builds (from the analyst's own reading notes, not from novel text):
  1. Power-concentration curve across the ten chapters: an equality index
     (how equal the animals' daily life is) falling as a privilege index
     (the ruling group's special shares) rises — the novel's central arc.
  2. Commandment-erosion chart: the written law shrinking from seven rules
     to a single rule across the chapters, with the three recorded
     alterations (beds, killing, drink) marked as steps.
  3. A tiny allegory-arc validator: checks that a fable outline built with
     the extracted rules has the required beats (dream -> law -> rival ->
     scapegoat -> terror -> betrayal -> mirror ending).

Run: python3 animal_farm_orwell_demo.py
Outputs (same directory): animal_farm_power.png, animal_farm_commandments.png
Exit code 0 when all checks pass.
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Analyst's data: ten chapters, indices 0..10 (my own scoring of the arc)
# ---------------------------------------------------------------------------
CHAPTERS = list(range(1, 11))

# Equality of daily life, as scored by the reader: starts at full equality
# after the expulsion, falls chapter by chapter to near zero.
EQUALITY = [10, 10, 9, 9, 7, 5, 4, 3, 2, 1]
# Privilege of the ruling group: starts at zero (milk/apples are the first
# small exception), climbs steadily to full privilege.
PRIVILEGE = [0, 1, 2, 2, 4, 5, 6, 7, 9, 10]

# Number of written commandments still standing at the end of each chapter.
COMMANDMENTS = [7, 7, 7, 7, 7, 6, 6, 5, 5, 1]
# Chapters in which a commandment is visibly altered (reader's notes):
# Ch VI (beds), Ch VIII (killing), Ch X (collapse to one rule).
ALTERATIONS = {6: "beds", 8: "killing", 10: "collapse to one"}


def check_data() -> None:
    """Internal consistency checks on the analyst's arc data."""
    assert len(CHAPTERS) == len(EQUALITY) == len(PRIVILEGE) == len(COMMANDMENTS) == 10
    assert EQUALITY[0] >= EQUALITY[-1], "equality must fall across the arc"
    assert PRIVILEGE[0] <= PRIVILEGE[-1], "privilege must rise across the arc"
    assert all(EQUALITY[i] >= EQUALITY[i + 1] for i in range(9)), "equality monotone falling"
    assert all(PRIVILEGE[i] <= PRIVILEGE[i + 1] for i in range(9)), "privilege monotone rising"
    assert all(COMMANDMENTS[i] >= COMMANDMENTS[i + 1] for i in range(9)), "law only shrinks"
    assert COMMANDMENTS[0] == 7 and COMMANDMENTS[-1] == 1, "seven rules become one"
    assert set(ALTERATIONS) <= set(CHAPTERS)
    # The two curves meet in chapter VI and privilege overtakes in chapter VII.
    cross = [i for i in range(10) if EQUALITY[i] < PRIVILEGE[i]][0]
    assert cross == 6, f"expected crossing at chapter VII (index 6), got chapter {cross + 1}"
    print(f"[check] arc data OK: equality {EQUALITY[0]}->{EQUALITY[-1]}, "
          f"privilege {PRIVILEGE[0]}->{PRIVILEGE[-1]}, law {COMMANDMENTS[0]}->{COMMANDMENTS[-1]}, "
          f"curves cross in chapter {cross + 1}")


# ---------------------------------------------------------------------------
# 2. Figure 1: power-concentration curve (equality vs privilege)
# ---------------------------------------------------------------------------
def figure_power(path: str) -> str:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(CHAPTERS, EQUALITY, marker="o", linewidth=2, label="Equality of daily life")
    ax.plot(CHAPTERS, PRIVILEGE, marker="s", linewidth=2, label="Privilege of the rulers")
    ax.fill_between(CHAPTERS, EQUALITY, PRIVILEGE, alpha=0.12)
    ax.axvline(5.5, color="grey", linestyle="--", linewidth=1)
    ax.text(5.6, 9.2, "expulsion of the rival\n(chapter V)", fontsize=9, color="grey")
    ax.set_xticks(CHAPTERS)
    ax.set_xlabel("Chapter")
    ax.set_ylabel("Index (0-10, reader's scoring)")
    ax.set_title("Animal Farm: the arc of power — equality falls as privilege rises")
    ax.set_ylim(0, 10.5)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 3. Figure 2: erosion of the written law (seven rules -> one rule)
# ---------------------------------------------------------------------------
def figure_commandments(path: str) -> str:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.step(CHAPTERS, COMMANDMENTS, where="post", linewidth=2.5)
    ax.fill_between(CHAPTERS, COMMANDMENTS, step="post", alpha=0.15)
    for ch in CHAPTERS:
        ax.plot(ch, COMMANDMENTS[ch - 1], marker="o", color="black", markersize=4)
    for ch, what in ALTERATIONS.items():
        ax.annotate(what, (ch, COMMANDMENTS[ch - 1]),
                    textcoords="offset points", xytext=(0, 12),
                    ha="center", fontsize=9)
    ax.set_xticks(CHAPTERS)
    ax.set_yticks(range(0, 8))
    ax.set_xlabel("Chapter")
    ax.set_ylabel("Written rules still standing")
    ax.set_title("Animal Farm: the written law erodes — seven rules become one")
    ax.set_ylim(0, 8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 4. Allegory-arc validator (rule-checker built from the lesson's rules)
# ---------------------------------------------------------------------------
REQUIRED_BEATS = ["dream", "law", "rival", "scapegoat", "terror", "betrayal", "mirror"]


def validate_arc(beats: list[str]) -> list[str]:
    """Return the list of required beats missing from a fable outline."""
    missing = [b for b in REQUIRED_BEATS if b not in beats]
    order_ok = [b for b in beats if b in REQUIRED_BEATS] == [
        b for b in REQUIRED_BEATS if b in beats
    ]
    assert order_ok, "beats must appear in the canonical order"
    return missing


def check_arc_validator() -> None:
    full = ["dream", "law", "rival", "scapegoat", "terror", "betrayal", "mirror"]
    assert validate_arc(full) == [], "complete arc must validate"
    assert validate_arc(["dream", "law", "rival"]) == [
        "scapegoat", "terror", "betrayal", "mirror",
    ], "incomplete arc must name what is missing"
    try:
        validate_arc(["mirror", "dream"])
    except AssertionError:
        pass
    else:
        raise AssertionError("out-of-order beats must be rejected")
    print("[check] allegory-arc validator OK (7 beats, order enforced)")


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------
def main() -> int:
    check_data()
    check_arc_validator()
    p1 = figure_power(os.path.join(HERE, "animal_farm_power.png"))
    p2 = figure_commandments(os.path.join(HERE, "animal_farm_commandments.png"))
    for p in (p1, p2):
        size = os.path.getsize(p)
        assert size > 0, f"empty figure: {p}"
        print(f"[figure] {os.path.basename(p)}: {size} bytes")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
