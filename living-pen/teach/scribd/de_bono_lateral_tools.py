#!/usr/bin/env python3
"""Lateral-thinking tools after Edward de Bono (as taught in Peter Fritz
Walter, "Edward de Bono and the Mechanism of Mind", Great Minds Series
Vol. 5, CC-BY 4.0).

Tools implemented:
  1. Random Entry  -- unconnected input opens a new line of thinking.
  2. Provocation (Po) -- deliberate "impossible" statements + Movement
     (extract a principle / take a feature / look at the difference) to
     turn the provocation into a workable idea.
  3. Alternatives + Concept extraction -- generate alternatives, extract
     the concept behind a group of them, use the concept to breed more.
  4. Challenge -- question the dominant idea ("we have always done it
     this way") and list what is taken for granted.
  5. Six Thinking Hats -- a structured parallel-thinking session.
  6. Harvesting -- collect ideas at the end of a session, including the
     half-formed ones, with a checklist (after Serious Creativity).

Run:  python3 de_bono_lateral_tools.py
All output is deterministic when a seed is given (default seed 42).
"""

from __future__ import annotations

import random
import textwrap
from dataclasses import dataclass, field

# ---------------------------------------------------------------- random word bank
RANDOM_WORDS = [
    "bridge", "umbrella", "mirror", "river", "lantern", "seed", "compass",
    "feather", "anchor", "ladder", "candle", "garden", "key", "window",
    "clock", "kite", "harbour", "thread", "volcano", "market", "echo",
    "island", "staircase", "magnet", "forest", "baker", "telescope",
]

# ---------------------------------------------------------------- data classes
@dataclass
class Idea:
    text: str
    source: str          # e.g. "random-entry", "provocation", "alternative"
    strength: str = "seed"   # seed | developing | workable
    notes: str = ""


@dataclass
class Harvest:
    workable: list = field(default_factory=list)
    developing: list = field(default_factory=list)
    seeds: list = field(default_factory=list)

    def add(self, idea: Idea) -> None:
        {"workable": self.workable, "developing": self.developing,
         "seed": self.seeds}[idea.strength].append(idea)

    def report(self) -> str:
        lines = ["HARVEST", "=" * 40]
        for title, bucket in (("Workable now", self.workable),
                              ("Developing -- revisit later", self.developing),
                              ("Seeds -- half-formed, keep them", self.seeds)):
            lines.append(f"\n{title} ({len(bucket)}):")
            for idea in bucket:
                lines.append(f"  - [{idea.source}] {idea.text}"
                             + (f"  ({idea.notes})" if idea.notes else ""))
        return "\n".join(lines)


# ---------------------------------------------------------------- 1. random entry
def random_entry(focus: str, rng: random.Random, n: int = 3):
    """Pick n unconnected words and force a link to the focus problem."""
    words = rng.sample(RANDOM_WORDS, n)
    prompts = []
    for w in words:
        prompts.append(
            f"Random word: '{w}'. How could '{w}' change the way we "
            f"think about '{focus}'? What does '{w}' do that '{focus}' "
            f"could borrow?")
    return words, prompts


# ---------------------------------------------------------------- 2. provocation
PROVOCATION_TEMPLATES = [
    ("reversal",   "Po: {focus} works in the exact opposite way."),
    ("exaggeration", "Po: {focus} is ten times bigger / faster / more "
                     "expensive than it is now."),
    ("distortion", "Po: {focus} has no {missing} at all."),
    ("wishful",    "Po: {focus} happens by itself, with no effort from anyone."),
    ("escape",     "Po: we are not allowed to use {dominant} any more."),
]


def provocations(focus: str, dominant: str = "the usual method",
                 missing: str = "cost") -> list:
    return [label + " -- " + t.format(focus=focus, dominant=dominant,
                                      missing=missing)
            for label, t in PROVOCATION_TEMPLATES]


MOVEMENT_MOVES = [
    "Extract a principle: what general principle hides inside this "
    "provocation, even if the provocation itself is impossible?",
    "Take a feature: pick ONE feature of the provocation and use only that.",
    "Look at the difference: what is different between the provocation "
    "and the normal situation? That difference is the new idea.",
    "Moment to moment: imagine the provocation is true for a moment -- "
    "what happens next, step by step?",
    "Value check: what value would this provocation deliver if it were true?",
]


def movement(provocation: str) -> str:
    """Apply the five classic movement operations to a provocation."""
    return "\n".join(f"  * {m}" for m in MOVEMENT_MOVES)


# ---------------------------------------------------------------- 3. alternatives
def extract_concept(alternatives: list) -> str:
    """Toy concept extraction: find the shared words across alternatives."""
    from collections import Counter
    stop = {"the", "a", "an", "to", "of", "and", "for", "in", "on", "with",
            "we", "our", "by", "is", "it", "at"}
    counts = Counter()
    for alt in alternatives:
        for word in alt.lower().replace(",", " ").split():
            word = word.strip(".;:!?")
            if word and word not in stop:
                counts[word] += 1
    shared = [w for w, c in counts.items() if c >= 2]
    return ("Shared concept words: " + ", ".join(sorted(shared))
            if shared else "No shared word found -- the alternatives "
                           "belong to different concepts.")


# ---------------------------------------------------------------- 4. challenge
def challenge(dominant_idea: str) -> list:
    return [
        f"Challenge: why do we do it this way -- '{dominant_idea}'?",
        "What is taken for granted here? List three assumptions.",
        "What would happen if we simply stopped doing it?",
        "Is the current way necessarily the best way, or just the "
        "first way that worked?",
        "Challenge is not attack: nobody is blamed; we explore "
        "whether alternatives exist.",
    ]


# ---------------------------------------------------------------- 5. six hats
HATS = {
    "White":  "Facts only: what do we know? What is missing? No opinions.",
    "Red":    "Feelings and intuition: gut reaction, no justification needed.",
    "Black":  "Caution: what can go wrong? Risks, difficulties, why it may fail.",
    "Yellow": "Benefits: why will this work? Value, optimism, feasibility.",
    "Green":  "Creativity: new ideas, alternatives, provocations, possibilities.",
    "Blue":   "Control: what is the agenda? What have we decided? Next steps.",
}


def six_hats_session(topic: str, contributions: dict) -> str:
    """Run a hats session. `contributions` maps hat colour -> list of notes."""
    lines = [f"SIX HATS SESSION -- topic: {topic}", "=" * 50]
    for hat, desc in HATS.items():
        lines.append(f"\n[{hat} Hat] {desc}")
        for note in contributions.get(hat, ["(no contribution recorded)"]):
            lines.append(f"  - {note}")
    lines.append("\n[Blue Hat summary] Decision recorded under Blue; "
                 "revisit Black risks before committing.")
    return "\n".join(lines)


# ---------------------------------------------------------------- demo
def main() -> None:
    rng = random.Random(42)
    focus = "a hotel that wants more repeat guests"

    print("=" * 60)
    print("LATERAL THINKING TOOLKIT -- de Bono")
    print("=" * 60)

    print("\n--- 1. RANDOM ENTRY ---")
    words, prompts = random_entry(focus, rng)
    for p in prompts:
        print(textwrap.fill(p, 70))
        print()

    print("--- 2. PROVOCATION + MOVEMENT ---")
    prov = provocations(focus, dominant="discounts", missing="a reception desk")
    print(prov[0])
    print("Movement on it:")
    print(movement(prov[0]))

    print("\n--- 3. ALTERNATIVES + CONCEPT ---")
    alts = [
        "offer guests a free local walking tour",
        "offer guests a free cooking class with a local chef",
        "offer guests a free bicycle for the day",
    ]
    for a in alts:
        print("  -", a)
    print(extract_concept(alts))
    print("New alternative from the concept 'free + local experience': "
          "offer guests a free ticket to a local theatre night.")

    print("\n--- 4. CHALLENGE ---")
    for line in challenge("we win guests back with discounts"):
        print(" ", line)

    print("\n--- 5. SIX HATS ---")
    print(six_hats_session(
        "Should the hotel drop discounts and sell experiences instead?",
        {
            "White": ["Repeat-guest rate is 18%.", "Discounts cost 12% of revenue."],
            "Red": ["Guests feel bought, not welcomed."],
            "Black": ["Experiences cost staff time; quality may vary."],
            "Yellow": ["Experiences are hard for rivals to copy."],
            "Green": ["Po: the hotel IS the destination, not the bed."],
            "Blue": ["Decide: pilot experiences in one wing for 3 months."],
        }))

    print("\n--- 6. HARVEST ---")
    h = Harvest()
    h.add(Idea("Pilot local-experience packages in one wing",
               "six-hats", "workable", "owner: front-desk manager"))
    h.add(Idea("Po: the hotel IS the destination", "provocation",
               "developing", "needs a costed version"))
    h.add(Idea("Random word 'lantern' -> night garden walks",
               "random-entry", "seed"))
    print(h.report())


if __name__ == "__main__":
    main()
