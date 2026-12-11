"""Jane Eyre companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in jane-eyre-bronte.md.
Three executable procedures:
  1. Five-movement narrative structure (chapter/arc tracker).
  2. First-person voice-shift model (child-immediate / adult-retrospective /
     direct address / withheld disclosure).
  3. Imagery tally over the demo's own paraphrase passages, plus a
     principle-vs-love choice model of Jane's three great refusals.

Run: python3 jane_eyre_demo.py
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# 1. Five-movement narrative structure (chapter / arc tracker)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Movement:
    name: str
    first_chapter: int
    last_chapter: int
    setting: str
    # Jane's standing in the lesson's own model (0-10): how much power,
    # money, kin and freedom she holds at the movement's end.
    standing: int
    arc_stage: str
    turning_point: str


MOVEMENTS = [
    Movement("Gateshead", 1, 4, "Mrs Reed's house; the red room",
             1, "oppression -> resistance",
             "Jane denounces her aunt and leaves."),
    Movement("Lowood", 5, 10, "charity school; typhus; Helen Burns",
             3, "endurance -> education",
             "Helen dies; Jane becomes a teacher."),
    Movement("Thornfield", 11, 27, "Rochester's hall; the third storey",
             5, "love -> discovery -> flight",
             "The wedding is stopped; Jane flees with almost nothing."),
    Movement("Moor House", 28, 35, "the Rivers' home; Morton school",
             8, "destitution -> kinship -> inheritance",
             "Jane refuses a loveless marriage and hears a distant call."),
    Movement("Ferndean", 36, 38, "the ruined hall; the woodland manor",
             10, "return -> equality -> marriage",
             "Jane returns free and equal; the two marry quietly."),
]


def movement_for_chapter(chapter: int) -> Movement:
    """Return the movement containing a chapter number (1-38)."""
    if not 1 <= chapter <= 38:
        raise ValueError(f"Jane Eyre has 38 chapters; got {chapter}")
    for movement in MOVEMENTS:
        if movement.first_chapter <= chapter <= movement.last_chapter:
            return movement
    raise AssertionError(f"chapter {chapter} falls in no movement")


def check_chapters_cover_all() -> bool:
    """Chapters 1-38 must be covered exactly once, with no gaps."""
    covered = []
    for movement in MOVEMENTS:
        covered.extend(range(movement.first_chapter, movement.last_chapter + 1))
    return sorted(covered) == list(range(1, 39)) and len(covered) == 38


def standing_curve() -> list[tuple[str, int]]:
    return [(m.name, m.standing) for m in MOVEMENTS]


# ---------------------------------------------------------------------------
# 2. First-person voice-shift model
# ---------------------------------------------------------------------------

VOICE_MODES = {
    "child-immediate": "the child feels it now, in present-tense heat",
    "adult-retrospective": "the grown narrator judges what the child could not",
    "direct-address": "the narrator turns and speaks straight to the reader",
    "withheld-disclosure": "the narrator knows more than she tells, and says so",
    "prayer-dialogue": "the narrator argues with Heaven as with a person",
}


@dataclass
class VoicePassage:
    mode: str
    # Paraphrase written for this demo, in our own words — never novel text.
    text: str

    def render(self) -> str:
        if self.mode not in VOICE_MODES:
            raise ValueError(f"unknown voice mode: {self.mode!r}")
        return f"[{self.mode}: {VOICE_MODES[self.mode]}] {self.text}"


def voice_shift_sequence() -> list[VoicePassage]:
    """One passage per mode, in the order the novel teaches them."""
    return [
        VoicePassage("child-immediate",
                     "The winter rain beats on the window and I hide behind the curtain with my picture book."),
        VoicePassage("adult-retrospective",
                     "Only years later did I understand that the cruelty I met as a child was fear wearing a fine coat."),
        VoicePassage("direct-address",
                     "Reader, you must judge for yourself whether what I did next was pride or principle."),
        VoicePassage("withheld-disclosure",
                     "What passed between us that night I will not repeat here; the reader may guess the rest."),
        VoicePassage("prayer-dialogue",
                     "Show me the path, I begged; I will follow it, whatever it costs me."),
    ]


# ---------------------------------------------------------------------------
# 3. Imagery tally (over the demo's own paraphrase passages) + choice model
# ---------------------------------------------------------------------------

MOTIFS = {
    "fire": ["fire", "flame", "burn", "ember", "ash"],
    "cold": ["cold", "ice", "frost", "snow", "winter"],
    "bird-cage": ["bird", "cage", "wing", "eagle", "sparrow"],
    "eye-sight": ["eye", "sight", "blind", "see", "gaze"],
    "storm": ["storm", "thunder", "lightning", "rain", "wind"],
}

# Paraphrase passages written for this demo (own words, not novel text),
# one per movement, carrying the imagery that movement is built on.
SAMPLE_PASSAGES = {
    "Gateshead": "A cold winter afternoon, rain on the glass, a child shut in a red room, a caged bird beating its wings against the bars.",
    "Lowood": "Burnt porridge and frozen water, girls shivering in thin dresses, a fever sweeping the dormitory like a winter storm.",
    "Thornfield": "Fire in the master's bed at midnight, flames behind a locked door, a laugh from the third storey, lightning splitting the old chestnut in the orchard.",
    "Moor House": "Snow on the moors, a stranger begging bread at a cottage door, cold wind over the heath and a warm hearth within.",
    "Ferndean": "A blackened ruin where fire once raged, a blind man feeling his way in the rain, and eyes that slowly learn to see again.",
}


def tally_motifs(passages: dict[str, str]) -> dict[str, dict[str, int]]:
    """Count motif keywords per movement in the supplied passages."""
    result: dict[str, dict[str, int]] = {}
    for movement, text in passages.items():
        lowered = text.lower()
        result[movement] = {
            motif: sum(lowered.count(word) for word in words)
            for motif, words in MOTIFS.items()
        }
    return result


@dataclass
class Choice:
    """One of Jane's great decisions, scored on the novel's two axes."""
    name: str
    keeps_principle: bool  # conscience, equality, self-respect
    keeps_love: bool        # the bond with Rochester

    def is_acceptable(self) -> bool:
        """Jane accepts only a course that keeps both principle and love."""
        return self.keeps_principle and self.keeps_love


JANE_CHOICES = [
    Choice("Stay as Rochester's mistress after the stopped wedding",
           keeps_principle=False, keeps_love=True),
    Choice("Marry St John and sail to India as a missionary wife",
           keeps_principle=True, keeps_love=False),
    Choice("Flee Thornfield alone with almost nothing",
           keeps_principle=True, keeps_love=False),
    Choice("Return to Ferndean, free and equal, and marry him",
           keeps_principle=True, keeps_love=True),
]


# ---------------------------------------------------------------------------
# Self-checks
# ---------------------------------------------------------------------------

def main() -> None:
    # --- Structure: 5 movements, 38 chapters, no gaps ---
    assert check_chapters_cover_all(), "movements must cover chapters 1-38 exactly once"
    assert len(MOVEMENTS) == 5
    assert movement_for_chapter(1).name == "Gateshead"
    assert movement_for_chapter(23).name == "Thornfield"  # the proposal
    assert movement_for_chapter(27).name == "Thornfield"  # the flight
    assert movement_for_chapter(36).name == "Ferndean"
    assert movement_for_chapter(38).name == "Ferndean"
    try:
        movement_for_chapter(39)
    except ValueError:
        pass
    else:
        raise AssertionError("chapter 39 must raise ValueError")
    curve = standing_curve()
    assert curve[0][1] < curve[-1][1], "Jane must end with more standing than she began"
    assert curve[-1] == ("Ferndean", 10), curve
    assert all(curve[i][1] <= curve[i + 1][1] for i in range(len(curve) - 1)), curve

    # --- Voice shifts: all five modes render, in order ---
    sequence = voice_shift_sequence()
    assert [p.mode for p in sequence] == list(VOICE_MODES), "one passage per mode"
    rendered = [p.render() for p in sequence]
    assert any("Reader" in line for line in rendered), "direct address must speak to the reader"
    try:
        VoicePassage("omniscient", "x").render()
    except ValueError:
        pass
    else:
        raise AssertionError("unknown voice mode must raise ValueError")

    # --- Imagery tally: computed from the demo's own passages ---
    tallies = tally_motifs(SAMPLE_PASSAGES)
    assert tallies["Thornfield"]["fire"] >= 2, tallies["Thornfield"]
    assert tallies["Gateshead"]["bird-cage"] >= 1, tallies["Gateshead"]
    assert tallies["Ferndean"]["eye-sight"] >= 1, tallies["Ferndean"]
    assert tallies["Moor House"]["cold"] >= 1, tallies["Moor House"]
    total_fire = sum(t["fire"] for t in tallies.values())
    assert total_fire >= 3, total_fire

    # --- Choice model: exactly one course keeps both principle and love ---
    acceptable = [c.name for c in JANE_CHOICES if c.is_acceptable()]
    assert acceptable == ["Return to Ferndean, free and equal, and marry him"], acceptable

    print("Movements:", " | ".join(f"{name} (ch. {m.first_chapter}-{m.last_chapter})"
                                    for name, m in zip([m.name for m in MOVEMENTS], MOVEMENTS)))
    print("Standing curve:", " -> ".join(f"{name}:{score}" for name, score in curve))
    print("Voice modes:", ", ".join(VOICE_MODES))
    for movement, counts in tallies.items():
        top = max(counts, key=counts.get)
        print(f"{movement}: strongest motif {top} ({counts[top]}), fire={counts['fire']}, "
              f"eye-sight={counts['eye-sight']}")
    print("Acceptable choice:", acceptable[0])
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
