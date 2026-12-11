"""The Trial (Kafka, 1925) companion demo — Living Pen teaching program
(novels track, wave 10, reader W10-303).

Own code, written from the craft rules extracted in
the-trial-kafka.md. Three executable procedures:

  1. Tension-arc tracker — the novel's 10 chapters, each scored for
     narrative tension from my analysis (arrest high, the domestic
     chapter a trough, the cathedral parable near the peak, the final
     chapter the peak). Draws the arc in the_trial_kafka_arc.png.
  2. Three-outcomes model — the painter's three possible endings
     (absolute acquittal, apparent acquittal, deferment), each scored
     for freedom, certainty and effort. Draws grouped bars in
     the_trial_kafka_outcomes.png and checks that no outcome gives
     both full freedom and full certainty.
  3. Gatekeeper-wait model — the parable inside the cathedral: one man
     waits a lifetime at one door; the check verifies that waiting time
     grows while access stays zero, the novel's central mechanism.

Run: python3 the_trial_kafka_demo.py
Figures: the_trial_kafka_arc.png, the_trial_kafka_outcomes.png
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
    number: int          # 1-10
    label: str           # short beat label (my own analysis)
    tension: int         # 0-10, scored from my reading


CHAPTERS: list[Chapter] = [
    Chapter(1, "arrest at home", 7),
    Chapter(2, "first hearing", 8),
    Chapter(3, "empty court + offices", 6),
    Chapter(4, "avoided neighbour", 3),
    Chapter(5, "whip-man", 7),
    Chapter(6, "uncle + lawyer", 6),
    Chapter(7, "lawyer + painter", 8),
    Chapter(8, "Block + dismissal", 7),
    Chapter(9, "cathedral parable", 9),
    Chapter(10, "the end", 10),
]


def tension_arc() -> dict:
    xs = [c.number for c in CHAPTERS]
    ys = [c.tension for c in CHAPTERS]
    labels = [c.label for c in CHAPTERS]

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(xs, ys, marker="o", linewidth=2)
    ax.fill_between(xs, ys, 0, alpha=0.12)
    for x, y, lab in zip(xs, ys, labels):
        ax.annotate(f"{y} — {lab}", (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=8)
    ax.set_xticks(xs)
    ax.set_xlabel("chapter")
    ax.set_ylabel("tension (0-10)")
    ax.set_title("The Trial — tension arc across the 10 chapters")
    ax.set_ylim(0, 11)
    ax.grid(True, alpha=0.3)
    path = os.path.join(HERE, "the_trial_kafka_arc.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)

    peak = max(CHAPTERS, key=lambda c: c.tension)
    trough = min(CHAPTERS, key=lambda c: c.tension)
    mean_t = sum(ys) / len(ys)
    checks = {
        "peak_is_final_chapter": peak.number == 10,
        "cathedral_is_second_peak": sorted(ys)[-2] == 9,
        "trough_is_chapter_4": trough.number == 4,
        "mean_tension": round(mean_t, 2),
    }
    print("tension arc ->", path)
    print("  peak:", peak.number, peak.label, peak.tension)
    print("  trough:", trough.number, trough.label, trough.tension)
    print("  mean tension:", checks["mean_tension"])
    return checks


# ---------------------------------------------------------------------------
# 2. Three-outcomes model (the painter's three endings)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Outcome:
    name: str
    freedom: int      # 0-10: how free the defendant feels
    certainty: int    # 0-10: how sure the outcome holds
    effort: int       # 0-10: how much sustained effort it costs


OUTCOMES: list[Outcome] = [
    Outcome("absolute acquittal", 10, 10, 0),
    Outcome("apparent acquittal", 7, 2, 8),
    Outcome("deferment", 5, 6, 9),
]


def outcomes_model() -> dict:
    names = [o.name for o in OUTCOMES]
    freedom = [o.freedom for o in OUTCOMES]
    certainty = [o.certainty for o in OUTCOMES]
    effort = [o.effort for o in OUTCOMES]

    x = range(len(names))
    width = 0.25
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([i - width for i in x], freedom, width, label="freedom")
    ax.bar([i for i in x], certainty, width, label="certainty")
    ax.bar([i + width for i in x], effort, width, label="effort")
    ax.set_xticks(list(x))
    ax.set_xticklabels(names)
    ax.set_ylabel("score (0-10)")
    ax.set_title("The Trial — the painter's three outcomes")
    ax.set_ylim(0, 11)
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    path = os.path.join(HERE, "the_trial_kafka_outcomes.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)

    # The novel's verdict on the three outcomes: the absolute one is
    # unreachable (no one the painter knows has ever seen one), and the
    # other two trade freedom against certainty while costing effort.
    reachable = [o for o in OUTCOMES if o.name != "absolute acquittal"]
    best_free_certain = max(reachable, key=lambda o: o.freedom + o.certainty)
    checks = {
        "no_reachable_outcome_is_both_free_and_certain":
            all(o.freedom < 10 or o.certainty < 10 for o in reachable),
        "deferment_costs_most_effort":
            max(reachable, key=lambda o: o.effort).name == "deferment",
        "best_reachable_tradeoff": best_free_certain.name,
    }
    print("outcomes ->", path)
    for o in OUTCOMES:
        print(f"  {o.name}: freedom {o.freedom}, certainty {o.certainty}, "
              f"effort {o.effort}")
    print("  best reachable trade-off:", checks["best_reachable_tradeoff"])
    return checks


# ---------------------------------------------------------------------------
# 3. Gatekeeper-wait model (the parable in the cathedral)
# ---------------------------------------------------------------------------

def gatekeeper_wait() -> dict:
    # Years of waiting at the door, from the parable: the man waits days,
    # then years, then a lifetime. Access granted stays 0 throughout.
    years = [0, 1, 5, 10, 20, 40, 60]
    access = [0] * len(years)          # the door never opens for him
    hope = [9, 8, 6, 5, 3, 2, 1]       # hope decays as waiting grows
    checks = {
        "access_never_granted": all(a == 0 for a in access),
        "hope_decays_with_waiting": all(
            hope[i] >= hope[i + 1] for i in range(len(hope) - 1)),
        "waited_a_lifetime": years[-1] >= 40,
    }
    print("gatekeeper wait (years):", years)
    print("  access granted:", access)
    print("  hope:", hope)
    return checks


def main() -> int:
    print("== The Trial — demo ==")
    c1 = tension_arc()
    c2 = outcomes_model()
    c3 = gatekeeper_wait()
    ok = (
        c1["peak_is_final_chapter"]
        and c1["cathedral_is_second_peak"]
        and c1["trough_is_chapter_4"]
        and c2["no_reachable_outcome_is_both_free_and_certain"]
        and c2["deferment_costs_most_effort"]
        and c3["access_never_granted"]
        and c3["hope_decays_with_waiting"]
        and c3["waited_a_lifetime"]
    )
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
