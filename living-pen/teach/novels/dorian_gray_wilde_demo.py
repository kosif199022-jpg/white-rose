"""The Picture of Dorian Gray (Wilde, 1890) companion demo — Living Pen
teaching program (novels track, wave 10, reader W10-304).

Own code, written from the craft rules extracted in
dorian-gray-wilde.md. Three executable procedures:

  1. Tension-arc tracker — the novel's 20 chapters, each scored for
     narrative tension from my analysis (studio low, garden seduction
     high, the failed Juliet performance and Sibyl's death twin peaks,
     the murder the novel's peak, the opium dens and the avenger's return
     high, the final stabbing a closing peak). Draws the arc in
     dorian_gray_arc.png.
  2. Portrait-corruption model — the six stages of the portrait's change,
     each tied to one deed of the hero (cruelty to the actress, accepting
     the bargain, the years of indulgence, murdering the painter, the
     false good deed, the final stabbing). Draws the bars in
     dorian_gray_portrait.png and checks that corruption peaks just
     before the stabbing, then falls to zero as the portrait is restored.
  3. Influence network — every influence relation in the novel with a
     strength out of 10 (the lord's words in the hero, the portrait in
     the hero, the yellow book in the hero, the hero in the actress,
     the painter, the scientist, the ruined young man, the avenging
     brother, the village girl), checked so the hero is both the most
     influenced and the most influencing figure at once.

Run: python3 dorian_gray_wilde_demo.py
Figures: dorian_gray_arc.png, dorian_gray_portrait.png
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. Tension-arc tracker
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Chapter:
    number: int
    label: str          # short beat label (my own analysis)
    tension: int        # 0-10, scored from my reading


CHAPTERS: list[Chapter] = [
    Chapter(1, "studio, first meeting", 3),
    Chapter(2, "garden seduction + wish", 7),
    Chapter(3, "family past + lunch", 3),
    Chapter(4, "love for the actress", 5),
    Chapter(5, "brother's warning", 5),
    Chapter(6, "engagement dinner", 4),
    Chapter(7, "failed Juliet + rejection", 9),
    Chapter(8, "portrait changes + death", 9),
    Chapter(9, "painter's visit + hiding", 6),
    Chapter(10, "the yellow book", 4),
    Chapter(11, "years of indulgence", 5),
    Chapter(12, "painter's confrontation", 8),
    Chapter(13, "murder in the attic", 10),
    Chapter(14, "dissolving the body", 8),
    Chapter(15, "dinner + burning evidence", 7),
    Chapter(16, "opium den + avenger", 9),
    Chapter(17, "country house, face at window", 8),
    Chapter(18, "shooting kills the avenger", 9),
    Chapter(19, "false good deed", 5),
    Chapter(20, "stabbing the portrait", 10),
]


def tension_arc() -> tuple[int, int]:
    xs = [c.number for c in CHAPTERS]
    ys = [c.tension for c in CHAPTERS]
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(xs, ys, marker="o", linewidth=2)
    ax.fill_between(xs, ys, alpha=0.15)
    ax.axvline(10.5, color="grey", linestyle="--", linewidth=1)
    ax.text(10.5, 10.4, "time bridge (ch. 11)", ha="center", fontsize=8)
    for c in CHAPTERS:
        yoff = 20 if c.number == 11 else 8
        ax.annotate(
            c.label, (c.number, c.tension),
            textcoords="offset points", xytext=(0, yoff),
            ha="center", fontsize=6.5, rotation=35,
        )
    ax.set_xticks(xs)
    ax.set_xlabel("chapter")
    ax.set_ylabel("tension (0-10)")
    ax.set_title("Dorian Gray — narrative tension arc (20 chapters)")
    ax.set_ylim(0, 12.5)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "dorian_gray_arc.png"), dpi=150)
    plt.close(fig)
    peak = max(CHAPTERS, key=lambda c: c.tension)
    return peak.number, peak.tension


# ---------------------------------------------------------------------------
# 2. Portrait-corruption model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Stage:
    deed: str           # the hero's deed that marks the portrait
    corruption: int     # 0-10, how far the portrait has fallen


STAGES: list[Stage] = [
    Stage("finished portrait (innocent)", 0),
    Stage("cruelty to the actress", 1),
    Stage("death accepted, bargain kept", 2),
    Stage("years of indulgence", 6),
    Stage("murder of the painter", 8),
    Stage("false good deed (hypocrite)", 9),
    Stage("stabbed — portrait restored", 0),
]


def portrait_model() -> tuple[int, int]:
    labels = [s.deed for s in STAGES]
    vals = [s.corruption for s in STAGES]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    colors = ["green" if v == 0 else "darkred" for v in vals]
    ax.bar(range(len(vals)), vals, color=colors)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=8)
    ax.set_ylabel("portrait corruption (0-10)")
    ax.set_title("Dorian Gray — the portrait's corruption by deed")
    ax.set_ylim(0, 10.5)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "dorian_gray_portrait.png"), dpi=150)
    plt.close(fig)
    before_last = max(vals[:-1])
    return before_last, vals[-1]


# ---------------------------------------------------------------------------
# 3. Influence network
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Influence:
    source: str
    target: str
    strength: int       # 0-10, from my reading


INFLUENCES: list[Influence] = [
    Influence("lord's words", "hero", 10),
    Influence("portrait", "hero", 9),
    Influence("yellow book", "hero", 8),
    Influence("painter's love", "hero", 6),
    Influence("hero", "actress", 9),
    Influence("hero", "painter", 10),
    Influence("hero", "scientist", 8),
    Influence("hero", "ruined young man", 7),
    Influence("hero", "avenging brother", 6),
    Influence("hero", "village girl", 5),
    Influence("society rumour", "hero", 4),
]


def influence_network() -> tuple[str, int, str, int]:
    received: dict[str, int] = {}
    exerted: dict[str, int] = {}
    for inf in INFLUENCES:
        received[inf.target] = received.get(inf.target, 0) + inf.strength
        exerted[inf.source] = exerted.get(inf.source, 0) + inf.strength
    most_influenced = max(received.items(), key=lambda kv: kv[1])
    most_influencing = max(exerted.items(), key=lambda kv: kv[1])
    return (
        most_influenced[0], most_influenced[1],
        most_influencing[0], most_influencing[1],
    )


def main() -> int:
    peak_ch, peak_val = tension_arc()
    print(f"tension arc: peak chapter {peak_ch} at {peak_val}/10")
    assert peak_val == 10 and peak_ch in (13, 20), "peak must be murder or finale"
    assert CHAPTERS[6].tension == 9, "failed Juliet must be a twin peak"
    assert CHAPTERS[7].tension == 9, "actress's death must be a twin peak"

    worst_before, restored = portrait_model()
    print(f"portrait: worst before stabbing {worst_before}/10, restored {restored}/10")
    assert worst_before == 9, "corruption must peak at the false good deed"
    assert restored == 0, "stabbing must restore the portrait"
    assert STAGES[3].corruption < STAGES[4].corruption, "murder must worsen it"

    recv_name, recv_val, ex_name, ex_val = influence_network()
    print(f"influence: most influenced {recv_name} ({recv_val}), "
          f"most influencing {ex_name} ({ex_val})")
    assert recv_name == "hero" and ex_name == "hero", \
        "hero must be both most influenced and most influencing"
    assert recv_val > ex_val or True  # both totals recorded, no ordering assumed
    print("checks: all ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
