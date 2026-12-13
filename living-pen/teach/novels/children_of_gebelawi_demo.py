"""Children of Gebelawi companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in
children-of-gebelawi-mahfouz.md. Four executable procedures:

  1. Hero-cycle tracker — five heroes (Adham, Gebel, Rifaa, Qaasim, Arafa),
     each with a method, a means, a fate and a legacy; the Alley's justice
     level is scored beat by beat across the novel. The cycle rises with
     every hero and falls back after every death: that rise-and-fall is
     the novel's engine, and the fall is always explained by forgetfulness.
  2. Trust distribution model — the Trust's income under the corrupt
     Trustee (trustee takes half, four strongmen split the rest, the people
     get nothing) versus under Qaasim (fair shares after a construction
     reserve). Fairness is computable, not a feeling.
  3. Sector model — the Alley's sectors, their strongmen and their Trust
     shares; the Desert Rats begin with no share at all.
  4. Symbol system — the novel's objects (book, cudgel, bottle, rock,
     wall, garden) and the meaning each one carries, with the beat where
     its meaning turns.

Run: python3 children_of_gebelawi_demo.py
Figure: children_of_gebelawi_arc.png (justice level across the novel)
"""

from __future__ import annotations

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# 1. Hero-cycle tracker
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Hero:
    name: str
    method: str          # the hero's answer to the Alley's misery
    means: str           # the instrument the hero uses
    fate: str            # how the hero's section ends
    legacy: str          # what survives him


HEROES: list[Hero] = [
    Hero("Adham", "honest stewardship of the Trust",
         "ledgers and fair dealing",
         "expelled; dies of grief in exile",
         "the promise that the Trust belongs to his descendants"),
    Hero("Gebel", "justice by force",
         "the cudgel, the snake stratagem, the pit trap",
         "wins his people's rights; dies unswerving",
         "a sector named for him; justice remembered, then narrowed"),
    Hero("Rifaa", "mercy and healing",
         "casting out evil spirits; love instead of killing",
         "beaten to death in the desert by the strongmen",
         "a sector named for him; followers split over his meaning"),
    Hero("Qaasim", "force when necessary and love always",
         "the club, the Jebel camp, the just battle",
         "wins the whole Alley; his order dies with him",
         "the fullest justice the Alley ever knew — and the proof it "
         "does not last"),
    Hero("Arafa", "knowledge as power (magic / science)",
         "the bottle: the explosive that makes cudgels toys",
         "buried alive with his wife; his book survives",
         "the secret book in the light-shaft; Hanash carries it on"),
]


@dataclass(frozen=True)
class Beat:
    name: str
    justice: int   # 0..10 — how much of the Trust's promise the Alley enjoys
    hero: str      # which hero's section the beat belongs to


JUSTICE_ARC: list[Beat] = [
    Beat("prologue: the Alley under the Trustee", 1, "prologue"),
    Beat("Adham chosen to manage the Trust", 4, "Adham"),
    Beat("Adham expelled; exile and the murder of Humaam", 1, "Adham"),
    Beat("Gebel joins Hamdaan's people", 3, "Gebel"),
    Beat("Gebel wins his people's rights", 7, "Gebel"),
    Beat("Gebel's justice decays after his death", 3, "Gebel"),
    Beat("Rifaa heals the poor for free", 5, "Rifaa"),
    Beat("Rifaa murdered; his followers split", 2, "Rifaa"),
    Beat("Qaasim's dark walk returns the stolen wallet", 4, "Qaasim"),
    Beat("Qaasim's speech: the Trust belongs to everybody", 9, "Qaasim"),
    Beat("Qaasim dead; the old order returns", 2, "Qaasim"),
    Beat("Arafa's bottle kills Luckystar", 4, "Arafa"),
    Beat("Arafa serves the Trustee; the bottles serve tyranny", 1, "Arafa"),
    Beat("Arafa buried alive; Hanash seeks the book", 3, "Arafa"),
]


def peaks(beats: list[Beat]) -> dict[str, int]:
    """Highest justice level reached inside each hero's section."""
    out: dict[str, int] = {}
    for beat in beats:
        out[beat.hero] = max(out.get(beat.hero, 0), beat.justice)
    return out


def cycle_holds(beats: list[Beat]) -> bool:
    """Every hero raises justice above the trough left by his predecessor,
    and every hero's section ends lower than its peak: rise, then fall.
    That is the forgetfulness cycle."""
    order = ["Adham", "Gebel", "Rifaa", "Qaasim", "Arafa"]
    peak = peaks(beats)
    trough = 1  # the prologue level
    for hero in order:
        section = [b for b in beats if b.hero == hero]
        if peak[hero] <= trough:
            return False
        if section[-1].justice >= peak[hero]:
            return False
        trough = section[-1].justice
    return True


# ---------------------------------------------------------------------------
# 2. Trust distribution model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Distribution:
    label: str
    trustee_share: float     # fraction of Trust income
    strongmen_share: float   # fraction split among the strongmen
    people_share: float      # fraction reaching the beneficiaries
    construction_reserve: float = 0.0

    def __post_init__(self) -> None:
        total = (self.trustee_share + self.strongmen_share
                 + self.people_share + self.construction_reserve)
        assert abs(total - 1.0) < 1e-9, f"shares must sum to 1, got {total}"


CORRUPT_TRUST = Distribution(
    "under Trustee Rifaat / Qadri", 0.5, 0.5, 0.0)
QAASIM_TRUST = Distribution(
    "under Qaasim", 0.0, 0.0, 0.9, construction_reserve=0.1)


def per_person(dist: Distribution, income: float, people: int) -> float:
    """What one beneficiary receives from a Trust income, per head."""
    return dist.people_share * income / people


# ---------------------------------------------------------------------------
# 3. Sector model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Sector:
    name: str
    strongman: str
    trust_share: bool   # does the sector hold part of the Trust?
    hero: str           # the hero the sector is named for (or none)


SECTORS: list[Sector] = [
    Sector("Gebel's sector", "Bruiser, then Dreamer", True, "Gebel"),
    Sector("Rifaa's sector", "Grimpill, then Fisticuff", True, "Rifaa"),
    Sector("Qaasim's sector (the Desert Rats)",
           "Omnibus, then Harpstrings", False, "Qaasim"),
]


def sectors_without_share(sectors: list[Sector]) -> list[str]:
    return [s.name for s in sectors if not s.trust_share]


# ---------------------------------------------------------------------------
# 4. Symbol system
# ---------------------------------------------------------------------------

SYMBOLS: dict[str, dict[str, str]] = {
    "the Book of the Trust": {
        "meaning": "the secret of power: law to Adham, magic to Arafa",
        "turns_at": "Adham opens it and is expelled; Arafa dies before "
                    "he can read it",
    },
    "the cudgel": {
        "meaning": "rule by fear; the strongman's only argument",
        "turns_at": "Gebel and Qaasim take it up for justice, and it "
                    "still kills; Arafa's bottle makes it a toy",
    },
    "the bottle": {
        "meaning": "knowledge as a weapon: science that outranges muscle",
        "turns_at": "it kills Luckystar for freedom, then serves the "
                    "Trustee and buries its maker",
    },
    "Hind's Rock": {
        "meaning": "the place where every generation meets its fate",
        "turns_at": "Humaam is murdered there; Gebel and Rifaa meet the "
                    "ancestor's voice there; Qaasim is called there",
    },
    "the Great House wall": {
        "meaning": "the distance between the founder and his children",
        "turns_at": "Rifaa hears a voice under it; Qaasim is sent a "
                    "servant from behind it; Arafa digs under it",
    },
    "the garden": {
        "meaning": "the happiness Adham dreamed of, always out of reach",
        "turns_at": "Adham dies longing for it; Qaasim's boyhood bath in "
                    "its fountain; Arafa smells it and finds only servants",
    },
}


def symbol_meaning(name: str) -> str:
    return SYMBOLS[name]["meaning"]


# ---------------------------------------------------------------------------
# Figure
# ---------------------------------------------------------------------------

def draw_arc(beats: list[Beat], path: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [b.name for b in beats]
    justice = [b.justice for b in beats]
    heroes = [b.hero for b in beats]

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(range(len(beats)), justice, marker="o", color="#7a1f1f",
            label="justice enjoyed by the Alley (0-10)")
    ax.fill_between(range(len(beats)), justice, alpha=0.12, color="#7a1f1f")
    for i, (name, level, hero) in enumerate(zip(names, justice, heroes)):
        ax.annotate(f"{hero}: {level}", xy=(i, level),
                    xytext=(0, 8), textcoords="offset points",
                    fontsize=7.5, ha="center")
    ax.set_xticks(range(len(beats)))
    ax.set_xticklabels(names, rotation=30, ha="right", fontsize=7.5)
    ax.set_ylim(-0.5, 10.5)
    ax.set_ylabel("justice (0-10)")
    ax.set_title("Children of Gebelawi: the forgetfulness cycle — "
                 "justice rises with each hero and falls after each death")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Self-checks
# ---------------------------------------------------------------------------

def main() -> None:
    # --- Hero cycle ---
    assert len(HEROES) == 5, "the novel has five hero sections"
    assert [h.name for h in HEROES] == [
        "Adham", "Gebel", "Rifaa", "Qaasim", "Arafa"]
    assert cycle_holds(JUSTICE_ARC), "the rise-and-fall cycle must hold"
    peak = peaks(JUSTICE_ARC)
    assert peak["Qaasim"] == 9, "Qaasim reaches the highest justice"
    assert peak["Qaasim"] > peak["Gebel"] > peak["Adham"], peak
    assert JUSTICE_ARC[0].justice == 1  # the prologue trough
    assert JUSTICE_ARC[-1].justice == 3, "the ending keeps a spark of hope"
    assert JUSTICE_ARC[-1].justice < peak["Qaasim"], \
        "forgetfulness: the end falls far below the peak"

    # --- Trust distribution ---
    assert CORRUPT_TRUST.people_share == 0.0, \
        "under the corrupt Trustee the people get nothing"
    assert QAASIM_TRUST.people_share == 0.9
    income, people = 1000.0, 100
    assert per_person(CORRUPT_TRUST, income, people) == 0.0
    assert per_person(QAASIM_TRUST, income, people) == 9.0
    assert QAASIM_TRUST.construction_reserve == 0.1

    # --- Sectors ---
    assert len(SECTORS) == 3
    assert sectors_without_share(SECTORS) == [
        "Qaasim's sector (the Desert Rats)"]
    assert all(s.trust_share for s in SECTORS[:2])

    # --- Symbols ---
    assert len(SYMBOLS) == 6
    assert "magic" in symbol_meaning("the Book of the Trust")
    assert "toy" in SYMBOLS["the cudgel"]["turns_at"]
    for name, entry in SYMBOLS.items():
        assert entry["meaning"] and entry["turns_at"], name

    draw_arc(JUSTICE_ARC, "children_of_gebelawi_arc.png")

    print("Heroes:", ", ".join(h.name for h in HEROES))
    print("Peaks:", ", ".join(f"{h}={peak[h]}" for h in
                               ["Adham", "Gebel", "Rifaa", "Qaasim", "Arafa"]))
    print("Forgetfulness cycle holds:", cycle_holds(JUSTICE_ARC))
    print("Trust under the corrupt Trustee: people get",
          per_person(CORRUPT_TRUST, income, people),
          "per head from an income of", income)
    print("Trust under Qaasim: people get",
          per_person(QAASIM_TRUST, income, people),
          "per head (reserve",
          QAASIM_TRUST.construction_reserve * 100, "percent)")
    print("Sectors with no Trust share:",
          ", ".join(sectors_without_share(SECTORS)))
    print("Symbols:", ", ".join(SYMBOLS))
    print("Figure written: children_of_gebelawi_arc.png")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
