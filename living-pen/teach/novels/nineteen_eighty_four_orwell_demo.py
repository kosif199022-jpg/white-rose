#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1984 — George Orwell (1949): companion demo for the Living Pen
novels track (reader W10-102, Wave 10).

Own code, written from the craft rules extracted in
teach/novels/nineteen-eighty-four-orwell.md. No novel text is quoted
anywhere here; all labels are the analyst's own paraphrases in
Arabic/English.

What it builds (from the analyst's own reading notes, not from novel text):
  1. Hope-vs-control arc across seven beats of the novel: the hero's hope
     index rises through the love/sanctuary section and then collapses,
     while the regime's control index climbs without interruption — the
     two curves cross at the arrest.
  2. Newspeak vocabulary shrinkage: the appendix's idea that the
     language's vocabulary grows smaller every year, drawn as an
     analyst's illustration from 1984 to the projected full adoption
     in 2050 (illustrative values, not figures from the novel).
  3. A dystopia-arc validator: checks that a dystopia outline built with
     the extracted rules has the required beats (awakening -> sanctuary
     -> trap -> interrogation -> worst fear -> conversion) in order.

Run: python3 nineteen_eighty_four_orwell_demo.py
Outputs (same directory): nineteen_eighty_four_arc.png,
nineteen_eighty_four_newspeak.png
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
# 1. Analyst's data: seven beats, indices 0..6 (my own scoring of the arc)
# ---------------------------------------------------------------------------
BEATS = [
    "diary",
    "love note",
    "the room",
    "arrest",
    "interrogation",
    "Room 101",
    "the cafe",
]
N = len(BEATS)

# The hero's hope, as scored by the reader: small at first, rising through
# love and the sanctuary, collapsing at the arrest, gone by the end.
HOPE = [2, 5, 9, 3, 2, 0, 0]
# The regime's control over the hero: low while he is unnoticed, rising
# steeply once he is inside the trap, total at the end.
CONTROL = [1, 3, 4, 8, 9, 10, 10]


def check_data() -> None:
    """Internal consistency checks on the analyst's arc data."""
    assert len(BEATS) == len(HOPE) == len(CONTROL) == 7
    assert HOPE[2] == max(HOPE), "hope must peak at the sanctuary (the room)"
    assert HOPE[-1] == 0, "hope must reach zero by the final beat"
    assert all(HOPE[i] >= HOPE[i + 1] for i in range(2, 6)), \
        "hope must fall after the sanctuary"
    assert all(CONTROL[i] <= CONTROL[i + 1] for i in range(6)), \
        "control must rise monotonically"
    assert CONTROL[-1] == 10, "control must be total at the end"
    # The two curves cross at the arrest (index 3): hope falls below control.
    cross = [i for i in range(N) if HOPE[i] < CONTROL[i]][0]
    assert cross == 3, f"expected crossing at the arrest (index 3), got {cross}"
    print(f"[check] arc data OK: hope {HOPE[0]}->{HOPE[-1]} (peak {max(HOPE)}), "
          f"control {CONTROL[0]}->{CONTROL[-1]}, curves cross at '{BEATS[cross]}'")


# ---------------------------------------------------------------------------
# 2. Figure 1: hope vs control across the seven beats
# ---------------------------------------------------------------------------
def figure_arc(path: str) -> str:
    x = list(range(N))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, HOPE, marker="o", linewidth=2, label="Hero's hope (reader's scoring)")
    ax.plot(x, CONTROL, marker="s", linewidth=2, label="Regime's control (reader's scoring)")
    ax.fill_between(x, HOPE, CONTROL, alpha=0.12)
    ax.axvline(3, color="grey", linestyle="--", linewidth=1)
    ax.text(3.1, 9.2, "the arrest\ncurves cross", fontsize=9, color="grey")
    ax.set_xticks(x)
    ax.set_xticklabels(BEATS, rotation=20, ha="right")
    ax.set_ylabel("Index (0-10, reader's scoring)")
    ax.set_title("1984: the arc of hope and control — hope peaks in the sanctuary, then collapses")
    ax.set_ylim(0, 10.5)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="center left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 3. Figure 2: Newspeak vocabulary shrinking (appendix idea, illustrative)
# ---------------------------------------------------------------------------
YEARS = [1984, 1990, 2000, 2010, 2020, 2030, 2040, 2050]
# Illustrative relative vocabulary size (100 = the 1984 level), drawn from
# the appendix's statement that the vocabulary grows smaller every year
# until full adoption in 2050 — the reader's own illustration, not novel data.
VOCAB = [100, 92, 80, 66, 52, 38, 24, 10]


def figure_newspeak(path: str) -> str:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(YEARS, VOCAB, marker="o", linewidth=2.5)
    ax.fill_between(YEARS, VOCAB, alpha=0.15)
    ax.annotate("full adoption\n(appendix target)", (2050, 10),
                textcoords="offset points", xytext=(-70, 25),
                ha="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="grey"))
    ax.set_xlabel("Year")
    ax.set_ylabel("Relative vocabulary size (illustrative, 1984 = 100)")
    ax.set_title("1984 appendix: Newspeak vocabulary shrinks every year")
    ax.set_ylim(0, 110)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 4. Dystopia-arc validator (rule-checker built from the lesson's rules)
# ---------------------------------------------------------------------------
REQUIRED_BEATS = ["awakening", "sanctuary", "trap", "interrogation",
                  "worst fear", "conversion"]


def validate_arc(beats: list[str]) -> list[str]:
    """Return the list of required beats missing from a dystopia outline."""
    missing = [b for b in REQUIRED_BEATS if b not in beats]
    order_ok = [b for b in beats if b in REQUIRED_BEATS] == [
        b for b in REQUIRED_BEATS if b in beats
    ]
    assert order_ok, "beats must appear in the canonical order"
    return missing


def check_arc_validator() -> None:
    full = ["awakening", "sanctuary", "trap", "interrogation",
            "worst fear", "conversion"]
    assert validate_arc(full) == [], "complete arc must validate"
    assert validate_arc(["awakening", "sanctuary"]) == [
        "trap", "interrogation", "worst fear", "conversion",
    ], "incomplete arc must name what is missing"
    try:
        validate_arc(["conversion", "awakening"])
    except AssertionError:
        pass
    else:
        raise AssertionError("out-of-order beats must be rejected")
    print("[check] dystopia-arc validator OK (6 beats, order enforced)")


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------
def main() -> int:
    check_data()
    check_arc_validator()
    p1 = figure_arc(os.path.join(HERE, "nineteen_eighty_four_arc.png"))
    p2 = figure_newspeak(os.path.join(HERE, "nineteen_eighty_four_newspeak.png"))
    for p in (p1, p2):
        size = os.path.getsize(p)
        assert size > 0, f"empty figure: {p}"
        print(f"[figure] {os.path.basename(p)}: {size} bytes")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
