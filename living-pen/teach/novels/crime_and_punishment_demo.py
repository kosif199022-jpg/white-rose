"""Crime and Punishment companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in
crime-and-punishment-dostoevsky.md. Three executable procedures:

  1. Theory-vs-conscience arc tracker — the hero's idea and his conscience
     are scored beat by beat; the crossing point is where the novel turns.
  2. Confession / pursuit structure — Porfiry's siege method (suspicion is
     not proof) and the three-stage confession: private, refused, public.
  3. Petersburg-as-pressure model — settings scored for confinement,
     crowding, heat and noise; pressure explains flight and return.

Run: python3 crime_and_punishment_demo.py
Figure: crime_and_punishment_arc.png (theory vs conscience across the beats)
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# 1. Theory-vs-conscience arc tracker
# ---------------------------------------------------------------------------

@dataclass
class Beat:
    name: str
    theory: int       # 0..10 — strength of the hero's justifying idea
    conscience: int   # 0..10 — pressure of guilt / other people / life

    def __post_init__(self) -> None:
        for value in (self.theory, self.conscience):
            assert 0 <= value <= 10, f"score out of range in beat {self.name!r}"

    @property
    def tension(self) -> int:
        """Positive while the idea still rules; negative once conscience rules."""
        return self.theory - self.conscience


RASKOLNIKOV_ARC: list[Beat] = [
    Beat("garret deliberation", 9, 2),
    Beat("mare dream / renunciation", 5, 6),
    Beat("tavern arithmetic", 8, 3),
    Beat("the murder", 9, 1),
    Beat("fever and police summons", 6, 6),
    Beat("Porfiry cat-and-mouse", 5, 7),
    Beat("Lazarus reading", 3, 8),
    Beat("confession to Sonia", 2, 9),
    Beat("Porfiry's invitation", 2, 9),
    Beat("Svidrigailov's death", 1, 9),
    Beat("kneeling in the Haymarket", 1, 10),
    Beat("confession at the police office", 0, 10),
    Beat("Siberia riverbank", 0, 10),
]


def crossing_beat(beats: list[Beat]) -> Beat:
    """The LASTING crossing: first beat after the murder where conscience
    overtakes theory and never gives the lead back.

    The mare dream crosses early and fails — theory recovers at the tavern
    and rules again at the murder. Only after the deed does the crossing
    hold. That is the novel's real turn.
    """
    murder_i = next(i for i, b in enumerate(beats) if b.name == "the murder")
    for i in range(murder_i + 1, len(beats)):
        if beats[i].tension < 0 and all(b.tension <= 0 for b in beats[i:]):
            return beats[i]
    raise ValueError("conscience never takes lasting hold in this arc")


def arc_summary(beats: list[Beat]) -> str:
    cross = crossing_beat(beats)
    return (
        f"theory {beats[0].theory} -> {beats[-1].theory}; "
        f"conscience {beats[0].conscience} -> {beats[-1].conscience}; "
        f"crossing at {cross.name!r} (theory {cross.theory}, "
        f"conscience {cross.conscience})"
    )


# ---------------------------------------------------------------------------
# 2. Confession / pursuit structure
# ---------------------------------------------------------------------------

@dataclass
class Evidence:
    kind: str          # "rumour", "article", "character", "small fact"
    concrete: bool     # a concrete, checkable fact (a bell, a stone, a pledge)
    description: str


PORFIRY_SIEGE: list[Evidence] = [
    Evidence("rumour", False, "talk in the police office and the tavern"),
    Evidence("article", False, "the hero's own published theory of great men"),
    Evidence("character", False, "irritability, laughter, the fainting fit"),
    Evidence("small fact", True, "the ringing of door-bells in delirium"),
    Evidence("small fact", True, "the stone under which the loot was hidden"),
]


def case_status(evidence: list[Evidence]) -> str:
    """Suspicion is not proof: only concrete facts make a case.

    A hundred suspicions never make a proof — the rule Porfiry states
    aloud. Returns 'suspicion' until at least one concrete fact exists.
    """
    if any(item.concrete for item in evidence):
        return "proof"
    return "suspicion"


@dataclass
class Confession:
    stage: str         # "private", "refused", "public"
    listener: str
    publicness: int    # 0..10 — how many witnesses the telling has

    def __post_init__(self) -> None:
        assert 0 <= self.publicness <= 10


CONFESSION_STAGES: list[Confession] = [
    Confession("private", "Sonia, alone in her room", 1),
    Confession("refused", "Porfiry's open invitation, declined", 2),
    Confession("public", "the police office, before strangers", 10),
]


def confession_requires(conf: Confession) -> list[str]:
    """What a confession needs at each stage: a listener, safety, cost."""
    needs = ["a listener who will not flinch"]
    if conf.publicness >= 5:
        needs.append("acceptance of the public cost (shame, sentence)")
    if conf.stage == "refused":
        needs.append("a reason to wait — the offer stays open")
    return needs


# ---------------------------------------------------------------------------
# 3. Petersburg-as-pressure model
# ---------------------------------------------------------------------------

@dataclass
class Setting:
    name: str
    confinement: int   # 0..10 — low ceilings, narrow rooms, locked doors
    crowding: int      # 0..10 — crowds, noise, onlookers
    heat: int          # 0..10 — stuffiness, fever air, summer stench
    pulls_back: bool   # does the place drag the hero back to it?

    def pressure(self) -> int:
        return self.confinement + self.crowding + self.heat


SETTINGS: dict[str, Setting] = {
    "the garret": Setting("the garret", 10, 2, 8, False),
    "the Haymarket": Setting("the Haymarket", 2, 10, 7, True),
    "the police office": Setting("the police office", 7, 6, 8, True),
    "the canal bank": Setting("the canal bank", 1, 4, 5, True),
    "Sonia's room": Setting("Sonia's room", 9, 1, 4, True),
    "the murder flat": Setting("the murder flat", 8, 3, 6, True),
    "the Siberian riverbank": Setting("the Siberian riverbank", 0, 0, 0, False),
}


def most_pressing(settings: dict[str, Setting]) -> Setting:
    return max(settings.values(), key=lambda s: s.pressure())


def places_that_pull_back(settings: dict[str, Setting]) -> list[str]:
    """Scenes of the crime and of confession pull the hero back to them."""
    return [s.name for s in settings.values() if s.pulls_back]


# ---------------------------------------------------------------------------
# Figure
# ---------------------------------------------------------------------------

def draw_arc(beats: list[Beat], path: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [b.name for b in beats]
    theory = [b.theory for b in beats]
    conscience = [b.conscience for b in beats]

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(range(len(beats)), theory, marker="o", label="theory (the idea)")
    ax.plot(range(len(beats)), conscience, marker="s",
            label="conscience (guilt / other people)")
    cross = beats.index(crossing_beat(beats))
    ax.axvline(cross, color="grey", linestyle="--", linewidth=1)
    ax.annotate("crossing:\nconscience takes over",
                xy=(cross, beats[cross].conscience),
                xytext=(cross + 0.6, 8.5),
                fontsize=9, arrowprops={"arrowstyle": "->", "color": "grey"})
    ax.set_xticks(range(len(beats)))
    ax.set_xticklabels(names, rotation=28, ha="right", fontsize=8)
    ax.set_ylim(-0.5, 10.5)
    ax.set_ylabel("strength (0-10)")
    ax.set_title("Raskolnikov: theory vs conscience across the novel")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Self-checks
# ---------------------------------------------------------------------------

def main() -> None:
    # --- Arc tracker ---
    assert RASKOLNIKOV_ARC[0].theory > RASKOLNIKOV_ARC[0].conscience
    assert RASKOLNIKOV_ARC[-1].theory == 0
    assert RASKOLNIKOV_ARC[-1].conscience == 10
    # Theory falls overall, conscience rises overall.
    assert RASKOLNIKOV_ARC[0].theory > RASKOLNIKOV_ARC[-1].theory
    assert RASKOLNIKOV_ARC[0].conscience < RASKOLNIKOV_ARC[-1].conscience
    # The crossing happens after the murder, not before it — and it holds.
    cross = crossing_beat(RASKOLNIKOV_ARC)
    murder_i = next(i for i, b in enumerate(RASKOLNIKOV_ARC)
                    if b.name == "the murder")
    cross_i = RASKOLNIKOV_ARC.index(cross)
    assert cross_i > murder_i, "the idea must rule until the deed is done"
    assert cross.name == "Porfiry cat-and-mouse", cross
    assert all(b.tension <= 0 for b in RASKOLNIKOV_ARC[cross_i:])
    # But there IS an early, failed crossing before the murder: the mare
    # dream renounces the deed, then theory recovers. A renunciation that
    # does not hold is a beat, not a turn.
    early = [b for b in RASKOLNIKOV_ARC[:murder_i] if b.tension < 0]
    assert [b.name for b in early] == ["mare dream / renunciation"], early
    assert RASKOLNIKOV_ARC[murder_i].tension > 0  # theory rules at the deed

    # --- Pursuit / confession ---
    assert case_status(PORFIRY_SIEGE[:3]) == "suspicion"
    assert case_status(PORFIRY_SIEGE) == "proof"
    assert case_status([]) == "suspicion"
    publicness = [c.publicness for c in CONFESSION_STAGES]
    assert publicness == sorted(publicness), "confession must grow more public"
    assert CONFESSION_STAGES[-1].stage == "public"
    assert CONFESSION_STAGES[-1].listener.startswith("the police office")
    for stage in CONFESSION_STAGES:
        needs = confession_requires(stage)
        assert "a listener who will not flinch" in needs
    assert "acceptance of the public cost (shame, sentence)" in \
        confession_requires(CONFESSION_STAGES[-1])

    # --- Petersburg as pressure ---
    worst = most_pressing(SETTINGS)
    assert worst.name == "the police office", worst  # 7+6+8 = 21, the top total
    assert SETTINGS["the garret"].confinement == 10  # highest confinement
    assert SETTINGS["the garret"].pressure() == 20
    assert SETTINGS["the Siberian riverbank"].pressure() == 0
    pulls = places_that_pull_back(SETTINGS)
    assert "the murder flat" in pulls and "the police office" in pulls
    assert "the garret" not in pulls
    assert "the Siberian riverbank" not in pulls

    draw_arc(RASKOLNIKOV_ARC, "crime_and_punishment_arc.png")

    print("Arc:", arc_summary(RASKOLNIKOV_ARC))
    print("Case with rumours/article/character only:",
          case_status(PORFIRY_SIEGE[:3]))
    print("Case with concrete facts added:", case_status(PORFIRY_SIEGE))
    print("Confession stages:",
          " -> ".join(f"{c.stage} ({c.publicness})" for c in CONFESSION_STAGES))
    print("Most pressing setting:", worst.name,
          f"(pressure {worst.pressure()})")
    print("Places that pull the hero back:", ", ".join(pulls))
    print("Figure written: crime_and_punishment_arc.png")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
