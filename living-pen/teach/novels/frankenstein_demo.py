"""Frankenstein companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in frankenstein.md.
Three executable procedures:
  1. Frame-narrative generator (nested narrators, Walton -> Victor -> creature -> back).
  2. Character-arc templates (innocence -> injury -> vengeance; ambition -> ruin).
  3. Sensory-atmosphere procedure (setting matched to inner state).

Run: python3 frankenstein_demo.py
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# 1. Frame-narrative generator
# ---------------------------------------------------------------------------

@dataclass
class Narrator:
    name: str
    mode: str  # e.g. "letter", "oral confession", "written memoir"
    motive: str  # why this narrator tells the story
    credibility_note: str = ""


@dataclass
class FrameLayer:
    narrator: Narrator
    content: str
    inner: "FrameLayer | None" = None

    def render(self, depth: int = 0) -> list[str]:
        """Render the nested tale, handing the pen back up the layers."""
        indent = "  " * depth
        lines = [
            f"{indent}[{self.narrator.name} — {self.narrator.mode}]",
            f"{indent}Motive: {self.narrator.motive}",
            f"{indent}{self.content}",
        ]
        if self.inner is not None:
            lines.append(f"{indent}... {self.narrator.name} falls silent; "
                         f"{self.inner.narrator.name} takes up the tale ...")
            lines.extend(self.inner.render(depth + 1))
            lines.append(f"{indent}... the tale returns to {self.narrator.name} ...")
        return lines


def build_frankenstein_frame() -> FrameLayer:
    """Walton (letters) -> Victor (confession) -> creature (plea)."""
    creature = FrameLayer(
        narrator=Narrator(
            name="The Creature",
            mode="oral confession on the glacier",
            motive="to win sympathy and demand a companion",
            credibility_note="eloquent, but self-interested",
        ),
        content="I was born innocent; every injury you hear made the next crime.",
    )
    victor = FrameLayer(
        narrator=Narrator(
            name="Victor Frankenstein",
            mode="oral confession aboard Walton's ship",
            motive="to warn Walton and to unburden his guilt",
            credibility_note="confesses his own crimes, so partly trusted",
        ),
        content="I made a living being and abandoned it; hear what followed.",
        inner=creature,
    )
    walton = FrameLayer(
        narrator=Narrator(
            name="Robert Walton",
            mode="letters to his sister Margaret",
            motive="to share wonder and seek a friend",
            credibility_note="an outsider who records and doubts",
        ),
        content="I rescued a dying stranger on the ice; this is his story.",
        inner=victor,
    )
    return walton


def narrator_chain(layer: FrameLayer) -> list[str]:
    names = [layer.narrator.name]
    while layer.inner is not None:
        layer = layer.inner
        names.append(layer.narrator.name)
    return names


# ---------------------------------------------------------------------------
# 2. Character-arc templates
# ---------------------------------------------------------------------------

@dataclass
class ArcStage:
    name: str
    description: str
    # What the character believes about the world at this stage.
    belief: str


@dataclass
class CharacterArc:
    character: str
    stages: list[ArcStage] = field(default_factory=list)

    def stage_names(self) -> list[str]:
        return [s.name for s in self.stages]

    def turning_points(self) -> list[str]:
        """A turning point is a stage whose name contains '->'."""
        return [s.name for s in self.stages if "->" in s.name]


def creature_arc() -> CharacterArc:
    """Innocence -> injury -> plea -> vengeance -> remorse.

    Rule: every crime must be preceded on the page by a shown injury,
    or the reader will not follow the sympathy reversal.
    """
    return CharacterArc(
        character="The Creature",
        stages=[
            ArcStage("innocence", "Born gentle, curious, hungry for love.",
                     "The world will love me if I am good."),
            ArcStage("injury: rejection", "Driven from the cottage, beaten, feared.",
                     "Mankind hates my face, not my deeds."),
            ArcStage("injury: abandonment", "His creator flees at the first sight.",
                     "Even my father will not own me."),
            ArcStage("plea", "Asks for a companion, promising peace.",
                     "One equal would end my crimes."),
            ArcStage("injury: refusal", "The half-made companion is torn apart.",
                     "Hope itself is denied me."),
            ArcStage("vengeance", "Strikes at the creator's beloved, one by one.",
                     "If I cannot inspire love, I will cause fear."),
            ArcStage("remorse", "Weeps over his dead creator; chooses death.",
                     "My revenge consumed even me."),
        ],
    )


def victor_arc() -> CharacterArc:
    """Ambition -> creation -> denial -> ruin."""
    return CharacterArc(
        character="Victor Frankenstein",
        stages=[
            ArcStage("ambition", "Dreams of a new species and lasting glory.",
                     "I can conquer death itself."),
            ArcStage("creation", "Animates the being in a fever of work.",
                     "The deed will justify the means."),
            ArcStage("denial", "Flees the creature; hides the truth from all.",
                     "If I never speak of it, it is not mine."),
            ArcStage("ruin", "Loses brother, wife, friend, father; dies in pursuit.",
                     "My work outlived my power to govern it."),
        ],
    )


def check_injury_before_crime(arc: CharacterArc) -> bool:
    """Every vengeance stage must have an injury stage earlier in the arc."""
    seen_injury = False
    for stage in arc.stages:
        if stage.name.startswith("injury"):
            seen_injury = True
        if stage.name == "vengeance" and not seen_injury:
            return False
    return True


# ---------------------------------------------------------------------------
# 3. Sensory-atmosphere procedure
# ---------------------------------------------------------------------------

SETTINGS = {
    "Geneva": {
        "mood": "domestic peace, soon to be shattered",
        "senses": {
            "sight": "blue lake, rapid Rhone, Mont Blanc on the horizon",
            "sound": "church bells, children's voices in the garden",
            "touch": "warm summer air on the skin",
        },
    },
    "Ingolstadt workshop": {
        "mood": "feverish obsession, horror at the work",
        "senses": {
            "sight": "dim candlelight on instruments and pale limbs",
            "sound": "rain against the casement, the creature's first breath",
            "smell": "chemical vapours and the charnel house",
        },
    },
    "Orkneys": {
        "mood": "barren desolation, moral cold",
        "senses": {
            "sight": "a rock beaten by waves, three miserable huts",
            "sound": "the roar of the giant ocean, gulls crying",
            "touch": "salt wind, wet stone underfoot",
        },
    },
    "Arctic ice": {
        "mood": "the end of feeling; pursuit beyond the world",
        "senses": {
            "sight": "mountains of ice, a dark speck on the dusky plain",
            "sound": "the thunder of the ground sea splitting the ice",
            "touch": "frost biting through furs, numb fingers on the sledge",
        },
    },
}


def atmosphere(place: str) -> dict:
    """Return the sensory palette for a setting, matched to its mood."""
    if place not in SETTINGS:
        raise KeyError(f"unknown setting: {place!r}; known: {sorted(SETTINGS)}")
    return SETTINGS[place]


def describe_scene(place: str) -> str:
    data = atmosphere(place)
    senses = "; ".join(f"{k}: {v}" for k, v in data["senses"].items())
    return f"{place} — mood: {data['mood']}. {senses}."


# ---------------------------------------------------------------------------
# Self-checks
# ---------------------------------------------------------------------------

def main() -> None:
    # --- Frame narrative ---
    frame = build_frankenstein_frame()
    chain = narrator_chain(frame)
    assert chain == ["Robert Walton", "Victor Frankenstein", "The Creature"], chain
    rendered = frame.render()
    text = "\n".join(rendered)
    assert "falls silent" in text and "returns to Robert Walton" in text
    # Innermost layer is indented deepest.
    creature_line = next(l for l in rendered if l.strip().startswith("[The Creature"))
    assert creature_line.startswith("    "), creature_line

    # --- Character arcs ---
    c_arc = creature_arc()
    assert c_arc.stage_names()[0] == "innocence"
    assert c_arc.stage_names()[-1] == "remorse"
    assert check_injury_before_crime(c_arc), "vengeance without a shown injury"
    v_arc = victor_arc()
    assert v_arc.stage_names() == ["ambition", "creation", "denial", "ruin"]
    assert v_arc.stage_names()[0] != v_arc.stage_names()[-1]

    # --- Atmosphere ---
    for place in SETTINGS:
        data = atmosphere(place)
        assert len(data["senses"]) >= 3, place
        assert data["mood"], place
        scene = describe_scene(place)
        assert place in scene and data["mood"] in scene
    try:
        atmosphere("Atlantis")
    except KeyError:
        pass
    else:
        raise AssertionError("unknown setting must raise KeyError")

    print("Frame chain:", " -> ".join(chain))
    print("Creature arc:", " -> ".join(c_arc.stage_names()))
    print("Victor arc:", " -> ".join(v_arc.stage_names()))
    print(describe_scene("Arctic ice"))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
