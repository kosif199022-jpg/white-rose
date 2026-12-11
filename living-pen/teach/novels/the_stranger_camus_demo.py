"""The Stranger (Camus, 1942) companion demo — Living Pen teaching program
(novels track, wave 10, reader W10-104).

Own code, written from the craft rules extracted in
the-stranger-camus.md. Three executable procedures:

  1. Tension-arc tracker — the novel's 11 chapters (Part One 6 + Part Two 5)
     each scored for narrative tension from my analysis (ordinary life low,
     funeral and beach high, the shots the Part One peak, the trial the
     novel's peak, the cell a trough, the outburst and the final calm a
     quiet last peak). Draws the arc in the_stranger_arc.png with a
     divider between the two parts.
  2. Trial-witness model — every witness called at the trial, the direction
     of their testimony (against / for / neutral) and its subject (the
     funeral, the killing, or the defendant's character). Draws the bars
     in the_stranger_trial.png and computes that most testimony was about
     the funeral, not the killing.
  3. Sun-as-agent model — the scenes where the sun acts as a physical force
     (funeral, beach, courtroom, cell), each with an intensity and a role,
     checked to peak in the killing scene itself.

Run: python3 the_stranger_camus_demo.py
Figures: the_stranger_arc.png, the_stranger_trial.png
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
    part: int
    number: int          # chapter number within its part
    label: str           # short beat label (my own analysis)
    tension: int         # 0-10, scored from my reading


CHAPTERS: list[Chapter] = [
    # Part One — ordinary life, rising heat
    Chapter(1, 1, "telegram + vigil", 4),
    Chapter(1, 2, "funeral + swim", 6),
    Chapter(1, 3, "Sunday balcony", 2),
    Chapter(1, 4, "Raymond + letter", 4),
    Chapter(1, 5, "lost dog + marriage", 3),
    Chapter(1, 6, "beach + shots", 9),
    # Part Two — the retelling, the trial, the cell
    Chapter(2, 1, "magistrate", 5),
    Chapter(2, 2, "prison months", 3),
    Chapter(2, 3, "trial day 1", 7),
    Chapter(2, 4, "speeches + verdict", 10),
    Chapter(2, 5, "chaplain + calm", 8),
]


def check_arc() -> list[str]:
    """Invariants of the two-part hinge structure (rules 13, 14, 20)."""
    out: list[str] = []
    assert len(CHAPTERS) == 11, f"expected 11 chapters, got {len(CHAPTERS)}"
    out.append("11 chapters (6 + 5) present")
    part1 = [c for c in CHAPTERS if c.part == 1]
    part2 = [c for c in CHAPTERS if c.part == 2]
    assert len(part1) == 6 and len(part2) == 5
    out.append("Part One 6 chapters, Part Two 5 chapters")
    # The hinge: chapter 6 of Part One is the single highest point of Part One.
    assert max(part1, key=lambda c: c.tension).number == 6
    out.append("hinge: Part One peaks at its last chapter (the shots)")
    # The novel's peak is the verdict, not the killing: the trial outranks
    # the act (rule 15 — the courtroom matters more than the beach).
    assert max(CHAPTERS, key=lambda c: c.tension).label == "speeches + verdict"
    out.append("novel peak is the verdict (10), above the shots (9)")
    # The ending is a state, not a collapse: tension stays high but the
    # last chapter is calmer than the verdict (rule 20).
    assert CHAPTERS[-1].tension < CHAPTERS[-2].tension
    out.append("final chapter calmer than the verdict (a state, not an event)")
    # Ordinary life stays low: the Sunday-balcony chapter is the trough.
    assert min(CHAPTERS, key=lambda c: c.tension).label == "Sunday balcony"
    out.append("trough is the Sunday-balcony chapter (pure watching, rule 32)")
    return out


def draw_arc() -> str:
    xs = list(range(1, len(CHAPTERS) + 1))
    ys = [c.tension for c in CHAPTERS]
    labels = [f"P{c.part}.{c.number}\n{c.label}" for c in CHAPTERS]
    fig, ax = plt.subplots(figsize=(12, 5.0))
    ax.plot(xs, ys, marker="o", linewidth=2)
    ax.fill_between(xs, ys, 0, alpha=0.12)
    ax.axvline(6.5, color="crimson", linestyle="--", linewidth=1.4)
    ax.text(6.5, 10.4, "the hinge: the shots", ha="center", color="crimson",
            fontsize=9, bbox=dict(facecolor="white", edgecolor="none",
                                  alpha=0.9, pad=1.5))
    for x, y in zip(xs, ys):
        ax.annotate(str(y), (x, y), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5, rotation=35, ha="right")
    ax.set_ylabel("narrative tension (0-10, my scoring)")
    ax.set_ylim(0, 11)
    ax.set_title("The Stranger — tension arc across the 11 chapters")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    path = os.path.join(HERE, "the_stranger_arc.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 2. Trial-witness model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Witness:
    name: str
    direction: str       # "against" | "for" | "neutral"
    subject: str         # "funeral" | "killing" | "character"


WITNESSES: list[Witness] = [
    Witness("home warden", "against", "funeral"),
    Witness("doorkeeper", "against", "funeral"),
    Witness("Thomas Perez", "against", "funeral"),
    Witness("Celeste", "for", "character"),
    Witness("Marie", "against", "funeral"),
    Witness("Masson", "for", "character"),
    Witness("Salamano", "for", "character"),
    Witness("Raymond", "neutral", "killing"),
]


def check_witnesses() -> list[str]:
    out: list[str] = []
    assert len(WITNESSES) == 8, f"expected 8 witnesses, got {len(WITNESSES)}"
    out.append("8 trial witnesses present")
    funeral = [w for w in WITNESSES if w.subject == "funeral"]
    killing = [w for w in WITNESSES if w.subject == "killing"]
    # Rule 15: the court tries the funeral, not the killing.
    assert len(funeral) > len(killing), "funeral testimony should dominate"
    out.append(
        f"funeral testimony: {len(funeral)} witnesses; "
        f"killing testimony: {len(killing)} — the trial tries the funeral"
    )
    against = [w for w in WITNESSES if w.direction == "against"]
    assert all(w.subject == "funeral" for w in against)
    out.append("every witness against the defendant testifies on the funeral")
    return out


def draw_witnesses() -> str:
    subjects = ["funeral", "killing", "character"]
    counts = {s: sum(1 for w in WITNESSES if w.subject == s) for s in subjects}
    against = {s: sum(1 for w in WITNESSES
                      if w.subject == s and w.direction == "against")
               for s in subjects}
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = range(len(subjects))
    ax.bar(x, [counts[s] for s in subjects], color="steelblue",
           label="witnesses on this subject")
    ax.bar(x, [against[s] for s in subjects], color="crimson",
           label="of them, testifying against")
    for i, s in enumerate(subjects):
        ax.text(i, counts[s] + 0.15, str(counts[s]), ha="center", fontsize=11)
    ax.set_xticks(list(x))
    ax.set_xticklabels(subjects)
    ax.set_ylabel("witnesses")
    ax.set_title("The Stranger — what the trial actually tried")
    ax.legend(fontsize=9)
    ax.set_ylim(0, 5.5)
    fig.tight_layout()
    path = os.path.join(HERE, "the_stranger_trial.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 3. Sun-as-agent model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SunScene:
    scene: str
    intensity: int       # 0-10
    role: str


SUN_SCENES: list[SunScene] = [
    SunScene("funeral procession", 8, "presses on the mourners"),
    SunScene("Sunday balcony", 3, "watches, does not act"),
    SunScene("beach walk + shots", 10, "blinds, drives the act"),
    SunScene("courtroom heat", 6, "stifles, slows thought"),
    SunScene("death-row cell sky", 4, "measured, watched for dawn"),
]


def check_sun() -> list[str]:
    out: list[str] = []
    assert len(SUN_SCENES) == 5
    out.append("5 sun-as-agent scenes present")
    peak = max(SUN_SCENES, key=lambda s: s.intensity)
    assert peak.scene == "beach walk + shots" and peak.intensity == 10
    out.append("sun peaks at the killing scene (rule 5)")
    assert SUN_SCENES[0].intensity > SUN_SCENES[-1].intensity
    out.append("sun is fiercer at the funeral than in the death cell")
    return out


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> int:
    print("The Stranger (Camus) — companion demo")
    print("=" * 52)
    for line in check_arc():
        print("[arc]       ", line)
    for line in check_witnesses():
        print("[witnesses] ", line)
    for line in check_sun():
        print("[sun]       ", line)
    arc = draw_arc()
    trial = draw_witnesses()
    for path in (arc, trial):
        size = os.path.getsize(path)
        assert size > 0, f"empty figure: {path}"
        print(f"[figure]    {os.path.basename(path)} — {size} bytes")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
