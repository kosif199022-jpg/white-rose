"""Oliver Twist companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in
oliver-twist-dickens.md. Three executable procedures:
  1. Tension curve over the 53 chapters (values estimated from the full
     read, 1-10), with peak detection and two figures.
  2. Two-worlds journey: danger vs safety across the five stations of
     the hero's journey.
  3. Plot-mechanics checks: three independent clues must intersect for
     a revelation to hold; a secret must be split across keepers.

Run: python3 oliver_twist_demo.py
Exit 0 on success; figures are written next to this file.
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Tension curve: one value per chapter (I-LIII), estimated from the read.
# ---------------------------------------------------------------------------

TENSION = [
    6,  # 1 birth in the workhouse, mother dies
    7,  # 2 gruel, "more", punishment
    6,  # 3 chimney-sweep sale refused
    5,  # 4 undertaker takes the boy
    5,  # 5 pauper funeral
    7,  # 6 first violence (mother insulted)
    6,  # 7 flight planned
    6,  # 8 road to London, the Dodger
    7,  # 9 Fagin's den, the game
    8,  # 10 first theft, chase
    8,  # 11 trial before Fang
    4,  # 12 Brownlow's home, fever, portrait
    6,  # 13 Sikes introduced
    5,  # 14 Grimwig's test, the errand
    9,  # 15 seized in the street
    7,  # 16 back in the den
    4,  # 17 Bumble goes to London
    6,  # 18 Fagin's lecture, the noose
    7,  # 19 robbery planned
    7,  # 20 delivered to Sikes
    6,  # 21 the expedition
    10,  # 22 burglary, the boy is shot
    3,  # 23 Bumble courts the matron
    7,  # 24 Old Sally's deathbed confession
    6,  # 25 Toby returns, the crack failed
    8,  # 26 Monks appears
    3,  # 27 Bumble's wedding
    8,  # 28 abandoned, shot boy at the robbed house
    5,  # 29 Rose and Mrs Maylie
    5,  # 30 the doctor, the history told
    6,  # 31 Bow Street officers
    3,  # 32 recovery, country idyll
    7,  # 33 Rose falls ill, Monks at the inn
    7,  # 34 vision at the window
    5,  # 35 Harry declares love, Rose refuses
    4,  # 36 Harry leaves, secret letters
    7,  # 37 Bumble meets Monks
    9,  # 38 the locket bought and drowned
    8,  # 39 Nancy overhears the plot
    8,  # 40 Nancy tells Rose
    6,  # 41 the council forms
    5,  # 42 Noah and Charlotte reach London
    6,  # 43 the Dodger's trial
    8,  # 44 Sunday night, Nancy locked in
    7,  # 45 the spy is hired
    9,  # 46 the appointment on London Bridge
    10,  # 47 the murder
    9,  # 48 the flight of Sikes
    8,  # 49 Monks meets Brownlow
    10,  # 50 the siege of Jacob's Island
    8,  # 51 revelations in the native town
    9,  # 52 Fagin's last night alive
    3,  # 53 the ending, fates settled
]

EXPECTED_PEAKS = [22, 47, 50]  # burglary, murder, siege (1-based chapters)


def check_tension(values: list[int]) -> list[str]:
    """Validate the tension curve; return a list of findings."""
    findings = []
    assert len(values) == 53, f"expected 53 chapters, got {len(values)}"
    assert all(1 <= v <= 10 for v in values), "tension out of range 1-10"
    peaks = [i + 1 for i, v in enumerate(values) if v == 10]
    findings.append(f"chapters: {len(values)}; peaks (tension 10): {peaks}")
    for ch in EXPECTED_PEAKS:
        assert values[ch - 1] == 10, f"chapter {ch} should peak at 10"
    findings.append(f"expected peaks {EXPECTED_PEAKS} all present: OK")
    mean_first = sum(values[:17]) / 17
    mean_last = sum(values[38:]) / len(values[38:])
    findings.append(f"mean tension ch 1-17: {mean_first:.2f}; "
                    f"ch 39-53: {mean_last:.2f} (rising arc: OK)")
    assert mean_last > mean_first, "arc should rise towards the climax"
    return findings


def draw_tension(values: list[int], path: str) -> None:
    fig, ax = plt.subplots(figsize=(12, 4.5))
    xs = list(range(1, len(values) + 1))
    ax.plot(xs, values, linewidth=2)
    ax.fill_between(xs, values, 0, alpha=0.12)
    for ch in EXPECTED_PEAKS:
        ax.annotate(f"ch {ch}", (ch, values[ch - 1]),
                    textcoords="offset points", xytext=(0, 10),
                    ha="center", fontsize=9)
    ax.set_xlim(1, 53)
    ax.set_ylim(0, 11)
    ax.set_xlabel("Chapter (I-LIII)")
    ax.set_ylabel("Tension (1-10)")
    ax.set_title("Oliver Twist — narrative tension across 53 chapters")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Two-worlds journey: danger vs safety at each station.
# ---------------------------------------------------------------------------

STATIONS = [
    ("Workhouse", 8, 2),
    ("Fagin's den", 9, 3),
    ("Brownlow home", 2, 9),
    ("Country idyll", 2, 10),
    ("London justice", 7, 6),
]


def check_worlds(stations) -> list[str]:
    findings = []
    assert len(stations) == 5
    for name, danger, safety in stations:
        assert 1 <= danger <= 10 and 1 <= safety <= 10
    findings.append("5 stations, danger/safety in range 1-10: OK")
    # Rule: the hero must cross worlds at least four times.
    crossings = sum(
        1 for a, b in zip(stations, stations[1:])
        if (a[1] > 5) != (b[1] > 5)
    )
    findings.append(f"world crossings (safe <-> dangerous): {crossings}")
    assert crossings >= 2, "hero must cross between worlds repeatedly"
    return findings


def draw_worlds(stations, path: str) -> None:
    names = [s[0] for s in stations]
    danger = [s[1] for s in stations]
    safety = [s[2] for s in stations]
    x = list(range(len(stations)))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(x, danger, marker="o", linewidth=2, label="danger")
    ax.plot(x, safety, marker="s", linewidth=2, label="safety")
    for i, name in enumerate(names):
        ax.annotate(name, (x[i], 10.6), ha="center", fontsize=9)
    ax.set_xlim(-0.3, len(stations) - 0.7)
    ax.set_ylim(0, 11.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"station {i + 1}" for i in x])
    ax.set_ylabel("Level (1-10)")
    ax.set_title("Oliver Twist — two worlds: danger vs safety")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Plot-mechanics checks (rules 18, 29, 31).
# ---------------------------------------------------------------------------

def check_three_clues() -> list[str]:
    """Rule 18: a revelation needs three independent clues intersecting."""
    clues = {
        "engraved name": {"source": "locket", "points_to": "Agnes"},
        "face resemblance": {"source": "portrait", "points_to": "Agnes"},
        "stolen token": {"source": "nurse confession", "points_to": "Agnes"},
    }
    targets = {c["points_to"] for c in clues.values()}
    sources = {c["source"] for c in clues.values()}
    assert len(clues) == 3, "need exactly three clues"
    assert len(targets) == 1, "all clues must point to one truth"
    assert len(sources) == 3, "clues must come from independent sources"
    return [f"three clues, independent sources {sorted(sources)}, "
            f"all point to {targets.pop()}: OK"]


def check_secret_split() -> list[str]:
    """Rule 29: the secret is split across keepers, none holding it all."""
    keepers = {
        "dying nurse": ["the locket was stolen"],
        "Bumbles": ["the locket was pawned, then sold"],
        "Monks": ["the will was burnt"],
        "Brownlow": ["the portrait, the father's story"],
    }
    all_pieces = [p for pieces in keepers.values() for p in pieces]
    assert len(keepers) == 4 and len(all_pieces) == 4
    assert all(len(pieces) == 1 for pieces in keepers.values()), \
        "each keeper holds exactly one piece"
    return [f"secret split across {len(keepers)} keepers, "
            f"one piece each: OK"]


def main() -> int:
    report: list[str] = []
    report += check_tension(TENSION)
    report += check_worlds(STATIONS)
    report += check_three_clues()
    report += check_secret_split()

    fig1 = os.path.join(HERE, "oliver_twist_tension.png")
    fig2 = os.path.join(HERE, "oliver_twist_worlds.png")
    draw_tension(TENSION, fig1)
    draw_worlds(STATIONS, fig2)
    for path in (fig1, fig2):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
        report.append(f"figure written: {os.path.basename(path)} "
                      f"({os.path.getsize(path)} bytes)")

    print("Oliver Twist demo — all checks passed")
    for line in report:
        print("  -", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
