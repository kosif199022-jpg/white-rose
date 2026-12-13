"""The Metamorphosis (Kafka, 1915) companion demo — Living Pen teaching program
(novels track, wave 10, reader W10-302).

Own code, written from the craft rules extracted in
metamorphosis-kafka.md. Two executable procedures:

  1. Tension-arc tracker — the novella's 12 beats across its three parts,
     each scored for narrative tension from my analysis (the waking and
     transformation high, the missed train low, the manager's visit rising,
     the door opening and the apple bombardment the two peaks at 10, the
     lodgers and the violin high, the sister's verdict near-peak, the death
     and the tram ride a release). Draws the arc in metamorphosis_arc.png
     with dividers between the three parts.
  2. Family-stance model — each family member's stance toward the son in
     each part (mother, sister, father; +2 full care down to -2 rejection).
     Draws grouped bars in metamorphosis_family.png and checks that the
     sister's stance falls strictly across the three parts, that the
     father's stance is negative in every part, and that the mother's
     stance never rises.

Run: python3 metamorphosis_kafka_demo.py
Figures: metamorphosis_arc.png, metamorphosis_family.png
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
class Beat:
    part: int
    label: str           # short beat label (my own analysis)
    tension: int         # 0-10, scored from my reading


BEATS = [
    Beat(1, "Waking\ntransformed", 9),
    Beat(1, "Missed\ntrain", 6),
    Beat(1, "Knocks\nat doors", 7),
    Beat(1, "Manager\narrives", 8),
    Beat(1, "Door\nopens", 10),
    Beat(1, "Father\ndrives back", 8),
    Beat(2, "Milk refused\nrotten food", 5),
    Beat(2, "Furniture\nremoved", 7),
    Beat(2, "Apple\nbombardment", 10),
    Beat(3, "Lodgers\nviolin", 8),
    Beat(3, "Sister's\nverdict", 9),
    Beat(3, "Death\ntram ride", 4),
]


def draw_arc(path: str) -> None:
    xs = list(range(len(BEATS)))
    ys = [b.tension for b in BEATS]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(xs, ys, marker="o", linewidth=2)
    for x, y in zip(xs, ys):
        ax.annotate(str(y), (x, y), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    # Part dividers: after beat 6 (index 5) and after beat 9 (index 8).
    for cut, name in ((5.5, "Part II"), (8.5, "Part III")):
        ax.axvline(cut, color="gray", linestyle="--", linewidth=1)
        ax.text(cut + 0.1, 10.6, name, fontsize=9, color="gray")
    ax.set_xticks(xs)
    ax.set_xticklabels([b.label for b in BEATS], fontsize=8)
    ax.set_ylim(0, 11.5)
    ax.set_ylabel("Tension (0-10)")
    ax.set_title("The Metamorphosis — tension arc across the three parts")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Family-stance model
# ---------------------------------------------------------------------------

PARTS = ["Part I", "Part II", "Part III"]
# Stance toward the son: +2 full care, +1 torn care, 0 torn/neutral,
# -1 turning away, -2 rejection. Scored from my reading.
STANCE = {
    "Mother": [1, 0, -1],
    "Sister": [2, 1, -2],
    "Father": [-2, -1, -1],
}


def draw_family(path: str) -> None:
    n = len(PARTS)
    width = 0.25
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, (name, values) in enumerate(STANCE.items()):
        xs = [j + (i - 1) * width for j in range(n)]
        ax.bar(xs, values, width, label=name)
        for x, v in zip(xs, values):
            ax.text(x, v + (0.12 if v >= 0 else -0.22), str(v),
                    ha="center", fontsize=9)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(list(range(n)))
    ax.set_xticklabels(PARTS)
    ax.set_ylim(-2.6, 2.6)
    ax.set_ylabel("Stance toward the son (+2 care .. -2 rejection)")
    ax.set_title("The Metamorphosis — the family's stance, part by part")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def main() -> int:
    checks = []

    def check(name: str, ok: bool) -> None:
        checks.append((name, ok))
        print(("PASS" if ok else "FAIL"), "-", name)

    # Arc structure.
    check("12 beats in 3 parts (6 + 3 + 3)",
          [b.part for b in BEATS] == [1] * 6 + [2] * 3 + [3] * 3)
    check("tension scores all within 0-10",
          all(0 <= b.tension <= 10 for b in BEATS))
    peaks = [b for b in BEATS if b.tension == 10]
    check("exactly two peaks at 10: door opening and apple bombardment",
          len(peaks) == 2 and peaks[0].label.startswith("Door")
          and peaks[1].label.startswith("Apple"))
    check("final beat (death and tram ride) calmer than opening beat",
          BEATS[-1].tension < BEATS[0].tension)
    check("part II trough (milk refused) is the lowest beat of Part II",
          min((b for b in BEATS if b.part == 2),
              key=lambda b: b.tension).label.startswith("Milk"))

    # Family stances.
    check("sister's stance falls strictly across the parts",
          STANCE["Sister"] == sorted(STANCE["Sister"], reverse=True)
          and len(set(STANCE["Sister"])) == 3)
    check("father's stance is negative in every part",
          all(v < 0 for v in STANCE["Father"]))
    check("mother's stance never rises across the parts",
          STANCE["Mother"] == sorted(STANCE["Mother"], reverse=True))
    check("sister starts as the most caring and ends as the most rejecting",
          STANCE["Sister"][0] == max(v for vs in STANCE.values() for v in vs)
          and STANCE["Sister"][-1] == min(v for vs in STANCE.values() for v in vs))

    # Figures.
    arc_path = os.path.join(HERE, "metamorphosis_arc.png")
    fam_path = os.path.join(HERE, "metamorphosis_family.png")
    draw_arc(arc_path)
    draw_family(fam_path)
    for path in (arc_path, fam_path):
        check(f"figure written and non-empty: {os.path.basename(path)}",
              os.path.isfile(path) and os.path.getsize(path) > 0)

    failed = [name for name, ok in checks if not ok]
    if failed:
        print(f"FAILED: {len(failed)} of {len(checks)} checks")
        return 1
    print(f"ALL CHECKS PASSED ({len(checks)}/{len(checks)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
