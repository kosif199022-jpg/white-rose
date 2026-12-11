#!/usr/bin/env python3
"""The Art of Thought — executable creative-process engine (Wallas, 1926).

Companion to the lesson teach/thinking/art-of-thought-wallas.md.
Own code, written for this lesson. No code copied from any source.

Implements Wallas's four stages as executable procedures:
  1. Preparation   — gather knowledge, divide the field, fix a problem-attitude.
  2. Incubation    — voluntary abstention: work on other problems, or rest.
  3. Illumination  — watch the fringe of consciousness (Intimation) and
                     capture the flash the moment it arrives.
  4. Verification  — test the idea with the same strict rules as Preparation.

Plus the supporting machinery from the book:
  - fringe-consciousness / Intimation curve,
  - the warming-up habit (fixed-hour time stimulus),
  - effort vs. energy over a long session (primary fatigue, second wind),
  - the fringe-thought notebook (capture now, sort weekly).

Run:  python3 art_of_thought_wallas.py
Writes 5 PNG figures next to this file and prints a worked example.
"""

from __future__ import annotations

import math
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(1926)


# ------------------------------------------------------------------ stage 1
class Preparation:
    """Stage 1: conscious, voluntary work on the problem.

    `knowledge` — facts/observations gathered (list of short strings).
    `problem`   — the question stated as one sentence (the problem-attitude).
    `divisions` — the field split into sub-questions (logical division).
    """

    def __init__(self, problem: str):
        self.problem = problem
        self.knowledge: list[str] = []
        self.divisions: list[str] = []

    def gather(self, *facts: str) -> None:
        self.knowledge.extend(facts)

    def divide(self, *subquestions: str) -> None:
        self.divisions.extend(subquestions)

    def readiness(self) -> float:
        """0..1: is the mind stocked enough to incubate?"""
        k = min(len(self.knowledge), 10) / 10.0
        d = min(len(self.divisions), 5) / 5.0
        p = 1.0 if self.problem.strip() else 0.0
        return round(0.5 * k + 0.3 * d + 0.2 * p, 3)

    def report(self) -> str:
        return (
            f"PREPARATION: problem='{self.problem}' | "
            f"facts={len(self.knowledge)} divisions={len(self.divisions)} "
            f"readiness={self.readiness()}"
        )


# ------------------------------------------------------------------ stage 2
INCUBATION_MODES = ("other-problems", "relaxation", "passive-reading", "no-break")


def incubation_yield(mode: str, preparation: float, days: int) -> float:
    """Illustrative model of illumination yield per incubation mode.

    Wallas's qualitative findings encoded as numbers (NOT measured data):
    relaxation helps the severest work most; working on other problems
    economises time; industrious passive reading blocks incubation;
    no break at all starves it. Yield grows with preparation and with
    days, then saturates.
    """
    base = {"other-problems": 0.55, "relaxation": 0.85,
            "passive-reading": 0.25, "no-break": 0.15}[mode]
    growth = 1.0 - math.exp(-days / 3.0)
    return round(base * (0.4 + 0.6 * preparation) * growth, 3)


class Incubation:
    """Stage 2: voluntary abstention from conscious thought on the problem."""

    def __init__(self, mode: str, days: int):
        assert mode in INCUBATION_MODES, mode
        self.mode = mode
        self.days = days

    def report(self, preparation: float) -> str:
        return (
            f"INCUBATION: mode={self.mode} days={self.days} "
            f"yield={incubation_yield(self.mode, preparation, self.days)}"
        )


# ------------------------------------------------------------------ stage 3
def intimation_curve(t: float) -> float:
    """Fringe-consciousness level 0..1 as the flash approaches (t in 0..1).

    Rises slowly, then steeply: the 'simmering' Wallas's students report
    ('I know the solution is coming, though I don't know what it is').
    """
    return round(1.0 - math.exp(-4.0 * t * t), 3)


class Illumination:
    """Stage 3: the flash, with its fringe (Intimation) before and after it."""

    def __init__(self):
        self.intimations: list[tuple[float, str]] = []
        self.flash: str | None = None

    def note_intimation(self, t: float, feeling: str) -> None:
        """Log a fringe event instead of digging it up (Graves's bird)."""
        self.intimations.append((round(t, 2), feeling))

    def capture(self, idea: str) -> str:
        self.flash = idea
        return f"ILLUMINATION (flash): {idea}"

    def report(self) -> str:
        lines = [f"  t={t}: fringe={intimation_curve(t)} — {f}"
                 for t, f in self.intimations]
        lines.append(f"  flash: {self.flash}")
        return "ILLUMINATION:\n" + "\n".join(lines)


# ------------------------------------------------------------------ stage 4
class Verification:
    """Stage 4: conscious testing with Preparation's rules (Poincare)."""

    CHECKS = ("consistent", "deduced", "tested", "reduced-to-form")

    def __init__(self, idea: str):
        self.idea = idea
        self.results: dict[str, bool] = {}

    def run(self, **outcomes: bool) -> dict[str, bool]:
        for check in self.CHECKS:
            self.results[check] = bool(outcomes.get(check, False))
        return self.results

    def passed(self) -> bool:
        return all(self.results.get(c, False) for c in self.CHECKS)

    def report(self) -> str:
        done = sum(self.results.values())
        verdict = "PASS — keep, then loop back to Preparation for the next problem"
        if not self.passed():
            verdict = "FAIL — return the idea to Incubation / re-Prepare"
        return f"VERIFICATION: {done}/{len(self.CHECKS)} checks passed — {verdict}"


# ------------------------------------------------------- supporting machinery
def warming_up_minutes(day: int, start: float = 45.0, floor: float = 8.0) -> float:
    """Minutes to 'warm up' when work starts at the same hour every day.

    A fixed-hour time stimulus builds the habit: warm-up time decays
    exponentially toward a floor. (Ch. VI: the novelist at 9 a.m.)
    """
    return round(floor + (start - floor) * math.exp(-day / 6.0), 1)


def session_energy(hour: float) -> tuple[float, float]:
    """(effort, energy) during one long work session, hour 0..8.

    Effort stays high while willed; energy dips at primary fatigue
    (~hour 2) and recovers in the 'second wind' (~hour 4-5).
    """
    effort = 0.9 - 0.05 * hour
    energy = 0.55 + 0.45 * math.sin(math.pi * min(hour, 8) / 8.0) ** 2
    energy -= 0.25 * math.exp(-((hour - 2.0) ** 2) / 0.8)  # primary fatigue
    energy += 0.15 * math.exp(-((hour - 5.0) ** 2) / 1.2)  # second wind
    return round(effort, 3), round(max(0.05, min(1.0, energy)), 3)


class FringeNotebook:
    """Wallas's square-bracket fringe thoughts + Darwin's folders.

    Capture in the thinker's own shorthand, sort once a week into
    labelled folders; unassigned items go to 'Redistribute'.
    """

    def __init__(self):
        self.folders: dict[str, list[str]] = {"Redistribute": []}

    def jot(self, thought: str, folder: str | None = None) -> None:
        self.folders.setdefault(folder or "Redistribute", []).append(thought)

    def weekly_sort(self) -> dict[str, int]:
        return {k: len(v) for k, v in self.folders.items() if v}


# ------------------------------------------------------------------- figures
def fig_four_stages(path: str) -> None:
    stages = ["Preparation", "Incubation", "Illumination", "Verification"]
    starts = [0, 3, 7, 8]
    ends = [4, 8, 8.5, 12]
    colors = ["#2e6da4", "#5cb85c", "#f0ad4e", "#d9534f"]
    plt.figure(figsize=(8, 3.6))
    for i, (s, e, c) in enumerate(zip(starts, ends, colors)):
        plt.barh(i, e - s, left=s, height=0.55, color=c)
        plt.text((s + e) / 2, i, stages[i], ha="center", va="center",
                 color="white", fontsize=10, fontweight="bold")
    plt.yticks([])
    plt.xlabel("time (days of one achievement of thought)")
    plt.title("Wallas's four stages — overlapping, with Verification looping back")
    plt.annotate("verify → re-prepare", xy=(12, 3), xytext=(9.5, 0.2),
                 arrowprops=dict(arrowstyle="->", color="#d9534f"))
    plt.xlim(0, 12.5)
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_fringe(path: str) -> None:
    ts = [i / 100 for i in range(101)]
    vals = [intimation_curve(t) for t in ts]
    plt.figure(figsize=(8, 4.2))
    plt.axhspan(0.0, 0.25, color="#eeeeee")
    plt.axhspan(0.25, 0.6, color="#ffe9b0")
    plt.axhspan(0.6, 1.05, color="#cfe8c9")
    plt.plot(ts, vals, color="#2e6da4", linewidth=2.5)
    plt.scatter([1.0], [1.0], color="#d9534f", zorder=5, s=60)
    plt.annotate("FLASH (click)", (1.0, 1.0), textcoords="offset points",
                 xytext=(-70, 10), fontsize=10, fontweight="bold")
    plt.annotate("Intimation: 'solution is coming,\nthough I don't know what it is'",
                 (0.55, 0.55), textcoords="offset points", xytext=(-180, 25))
    plt.text(0.02, 0.12, "unconscious", fontsize=9)
    plt.text(0.02, 0.42, "fringe / foreconscious", fontsize=9)
    plt.text(0.02, 0.85, "focal consciousness", fontsize=9)
    plt.xlabel("approach to the flash (0 = train begins, 1 = flash)")
    plt.ylabel("fringe-consciousness level")
    plt.title("Intimation: the rising fringe before Illumination")
    plt.ylim(0, 1.18)  # headroom so the FLASH label is not clipped by the top spine
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_incubation(path: str) -> None:
    modes = ["other\nproblems", "relaxation\n(walk / rest)", "passive\nreading", "no break\n(industry)"]
    keys = ["other-problems", "relaxation", "passive-reading", "no-break"]
    yields = [incubation_yield(k, 0.8, 5) for k in keys]
    plt.figure(figsize=(8, 4.2))
    bars = plt.bar(modes, yields, color=["#5cb85c", "#2e6da4", "#f0ad4e", "#d9534f"])
    for b, y in zip(bars, yields):
        plt.text(b.get_x() + b.get_width() / 2, y + 0.02, f"{y:.2f}",
                 ha="center", fontsize=10)
    plt.ylabel("illustrative illumination yield (0..1)")
    plt.ylim(0, 1.0)
    plt.title("Incubation modes after 5 days (preparation 0.8) — model, not data")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_warming_up(path: str) -> None:
    days = list(range(0, 31))
    mins = [warming_up_minutes(d) for d in days]
    plt.figure(figsize=(8, 4.2))
    plt.plot(days, mins, color="#2e6da4", linewidth=2.5)
    plt.axhline(8, color="#d9534f", linestyle="--")
    plt.text(20, 10, "floor ≈ 8 min", color="#d9534f")
    # label moved to clear space above the decay curve (curve at day 12-18
    # is at 15->10 min; text at y=38 is well above it) — was an annotate
    # whose curve struck through the "(" of "(time stimulus)"
    plt.text(12, 38, "same hour every day\n(time stimulus)")
    plt.xlabel("days of fixed-hour work")
    plt.ylabel("minutes to warm up")
    plt.title("The warming-up habit: fixed hour, faster start")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def fig_effort_energy(path: str) -> None:
    hours = [i / 10 for i in range(81)]
    eff = [session_energy(h)[0] for h in hours]
    ene = [session_energy(h)[1] for h in hours]
    plt.figure(figsize=(8, 4.2))
    plt.plot(hours, eff, label="effort (willed)", color="#d9534f", linewidth=2)
    plt.plot(hours, ene, label="energy (felt)", color="#2e6da4", linewidth=2.5)
    plt.annotate("primary fatigue", (2.0, session_energy(2.0)[1]),
                 textcoords="offset points", xytext=(-60, -30),
                 arrowprops=dict(arrowstyle="->"))
    plt.annotate("second wind", (5.0, session_energy(5.0)[1]),
                 textcoords="offset points", xytext=(10, -30),
                 arrowprops=dict(arrowstyle="->"))
    plt.xlabel("hours into one long session")
    plt.ylabel("level (0..1)")
    plt.ylim(0, 1.05)
    plt.legend()
    plt.title("Effort ≠ energy: ease can mean rise or fall of energy")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


# ------------------------------------------------------------------- self-test
def self_test() -> None:
    prep = Preparation("How can a drawing student learn to see like an artist?")
    prep.gather("Loomis proportions", "Bridgman anatomy", "Hogarth heads")
    prep.divide("what is seen?", "what is constructed?", "what is verified?")
    assert prep.readiness() > 0.5, prep.readiness()
    assert incubation_yield("relaxation", 0.8, 5) > incubation_yield("no-break", 0.8, 5)
    assert incubation_yield("relaxation", 0.8, 5) > incubation_yield("passive-reading", 0.8, 5)
    assert intimation_curve(0.0) == 0.0 and intimation_curve(1.0) > 0.98
    assert warming_up_minutes(30) < warming_up_minutes(0)
    assert warming_up_minutes(30) >= 8.0
    e0, n0 = session_energy(0.0)
    assert 0.0 < e0 <= 1.0 and 0.0 < n0 <= 1.0
    v = Verification("test idea")
    v.run(consistent=True, deduced=True, tested=True, **{"reduced-to-form": True})
    assert v.passed()
    v2 = Verification("weak idea")
    v2.run(consistent=True)
    assert not v2.passed()
    nb = FringeNotebook()
    nb.jot("draw the hand as a mitten first", folder="drawing")
    nb.jot("stray: why do we say 'warm up'?")
    assert nb.weekly_sort() == {"Redistribute": 1, "drawing": 1}
    print("self-test: 10/10 checks passed")


def main() -> int:
    self_test()

    # Worked example: one achievement of thought, end to end.
    prep = Preparation("Design a 4-week drawing course for a beginner")
    prep.gather("keys to drawing: contour", "negative space",
                "sight-size measuring", "value scale", "gesture in 30 seconds")
    prep.divide("what can the eye measure?", "what must the hand rehearse?",
                "what proves the student sees?")
    print(prep.report())

    inc = Incubation("relaxation", days=5)
    print(inc.report(prep.readiness()))

    ill = Illumination()
    ill.note_intimation(0.4, "simmering: something about measuring")
    ill.note_intimation(0.7, "solution is coming — a ruler held at arm's length?")
    print(ill.capture("Teach sight-size first: every lesson opens by measuring "
                      "one real object against the thumb."))
    print(ill.report())

    ver = Verification(ill.flash or "")
    ver.run(consistent=True, deduced=True, tested=True, **{"reduced-to-form": True})
    print(ver.report())

    nb = FringeNotebook()
    nb.jot("fringe: students confuse 'looking' with 'naming'", folder="course")
    print("fringe notebook:", nb.weekly_sort())

    figs = {
        "wallas_four_stages.png": fig_four_stages,
        "wallas_fringe_consciousness.png": fig_fringe,
        "wallas_incubation_modes.png": fig_incubation,
        "wallas_warming_up.png": fig_warming_up,
        "wallas_effort_energy.png": fig_effort_energy,
    }
    for name, fn in figs.items():
        path = os.path.join(HERE, name)
        fn(path)
        size = os.path.getsize(path)
        assert size > 5000, (name, size)
        print(f"figure: {name} ({size} bytes)")

    print("demo OK: 5 figures written next to the script")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
