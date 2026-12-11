"""Moby-Dick companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in moby-dick-melville.md.
Three executable procedures:
  1. Tension curve — the novel's eight movements plotted as a tension
     curve (departure -> oath -> digressions -> hunts -> omens ->
     relenting -> three-day chase), saved as moby_dick_tension.png.
  2. Obsession vs. humanity — the captain's obsession rising while his
     relenting humanity spikes once (the Symphony) and then collapses
     in the chase, saved as moby_dick_obsession.png.
  3. Symbol reader + digression check + whale taxonomy — one object
     read three ways (literal / omen / mirror of the reader); every
     digression must return to the hunt; whales classified by size
     into Folio / Octavo / Duodecimo books, after the Cetology chapter.

Run: python3 moby_dick_melville_demo.py
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. Tension curve across the novel's eight movements
# ---------------------------------------------------------------------------

MOVEMENTS = [
    ("Departure\n(New Bedford)", 2),
    ("Shipping\n(the Pequod)", 3),
    ("The oath\n(quarter-deck)", 6),
    ("Cetology &\ndigressions", 4),
    ("Hunts &\nmeetings", 6),
    ("Omens &\nprophecies", 8),
    ("Relenting\n(the Symphony)", 5),
    ("The Chase\n(three days)", 10),
]


def tension_curve() -> list[int]:
    """Tension per movement, 0-10. Must rise overall, dip only where
    the novel itself dips (digressions, relenting), and end at 10."""
    values = [t for _, t in MOVEMENTS]
    assert values[-1] == 10, "the chase must be the peak"
    assert values[0] < values[-1], "tension must rise from departure"
    assert values[3] < values[2], "digressions must let tension fall"
    assert values[6] < values[5], "the relenting must dip before the end"
    return values


def plot_tension(path: str) -> str:
    values = tension_curve()
    labels = [m for m, _ in MOVEMENTS]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(range(len(values)), values, marker="o", linewidth=2)
    ax.fill_between(range(len(values)), values, alpha=0.15)
    ax.set_xticks(range(len(values)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylim(0, 11)
    ax.set_ylabel("Tension (0-10)")
    ax.set_title("Moby-Dick — narrative tension across the eight movements")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 2. Obsession vs. humanity for the captain
# ---------------------------------------------------------------------------

STAGES = [
    "ashore",
    "oath",
    "hunts",
    "omens",
    "symphony",
    "chase 1",
    "chase 2",
    "chase 3",
]

OBSESSION = [3, 7, 7, 9, 6, 9, 10, 10]
HUMANITY = [4, 2, 2, 1, 9, 2, 1, 0]


def plot_obsession(path: str) -> str:
    assert len(STAGES) == len(OBSESSION) == len(HUMANITY)
    assert HUMANITY[4] == max(HUMANITY), "the relenting is the humanity peak"
    assert HUMANITY[-1] == 0, "no humanity is left on the third day"
    assert OBSESSION[-1] == 10 and OBSESSION[0] < OBSESSION[-1]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(STAGES, OBSESSION, marker="o", linewidth=2, label="Obsession")
    ax.plot(STAGES, HUMANITY, marker="s", linewidth=2, label="Humanity")
    ax.set_ylim(0, 11)
    ax.set_ylabel("Intensity (0-10)")
    ax.set_title("The captain — obsession against humanity")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# 3. Symbol reader, digression check, whale taxonomy
# ---------------------------------------------------------------------------

def read_symbol(obj: str) -> dict[str, str]:
    """Read one object three ways (the Doubloon rule): literally,
    as an omen, and as a mirror of whoever looks at it."""
    return {
        "literal": f"{obj} as a thing in itself: gold, weight, craft",
        "omen": f"{obj} as a sign: what it foretells for the voyage",
        "mirror": f"{obj} as a mirror: each watcher finds his own self in it",
    }


def check_digression(digression: str, returns_to_hunt: bool) -> bool:
    """A digression earns its place only if it returns to the hunt
    (the Cetology rule)."""
    if not returns_to_hunt:
        raise ValueError(f"digression never returns to the hunt: {digression}")
    return True


def whale_taxonomy(name: str, size: str) -> str:
    """Classify a whale by bulk into Folio / Octavo / Duodecimo,
    after the Cetology chapter's book sizes."""
    books = {"folio": "Folio", "octavo": "Octavo", "duodecimo": "Duodecimo"}
    key = size.strip().lower()
    if key not in books:
        raise ValueError(f"unknown whale size: {size!r}")
    return f"{name}: {books[key]} Whale"


def main() -> None:
    tension = tension_curve()
    print("Tension curve:", tension)
    p1 = plot_tension(os.path.join(HERE, "moby_dick_tension.png"))
    print("Figure saved:", p1)
    p2 = plot_obsession(os.path.join(HERE, "moby_dick_obsession.png"))
    print("Figure saved:", p2)

    coin = read_symbol("the gold doubloon")
    for mode, reading in coin.items():
        print(f"Doubloon [{mode}]: {reading}")
    assert len(coin) == 3, "a symbol needs all three readings"

    assert check_digression("cetology (whale science)", True)
    assert check_digression("whale pictures, true and false", True)
    try:
        check_digression("a stray anecdote that goes nowhere", False)
    except ValueError as exc:
        print("Rejected as expected:", exc)
    else:  # pragma: no cover
        raise AssertionError("a dead-end digression must be rejected")

    print(whale_taxonomy("Sperm Whale", "folio"))
    print(whale_taxonomy("Grampus", "octavo"))
    print(whale_taxonomy("Porpoise", "duodecimo"))
    try:
        whale_taxonomy("Mystery Fish", "quarto")
    except ValueError as exc:
        print("Rejected as expected:", exc)
    else:  # pragma: no cover
        raise AssertionError("an unknown size must be rejected")

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
