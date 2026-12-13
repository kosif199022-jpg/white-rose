#!/usr/bin/env python3
"""Six Thinking Hats meeting facilitator / checklist.

Implements Edward de Bono's Six Hats method as taught in the study-notes
compilation (Scribd doc 531745020): parallel thinking — everyone wears the
same hat at the same time, so the group looks in one direction together
instead of arguing from opposite sides.

Usage:
    python3 six_hats.py "Should we launch the new course in June?"
    python3 six_hats.py --demo
"""
import sys
from dataclasses import dataclass, field


@dataclass
class Hat:
    name: str
    colour: str
    question: str
    prompt: str
    minutes: int = 5


HATS = {
    "white": Hat("White", "white",
                 "What do we know? What is missing?",
                 "Facts and figures only. No opinions, no feelings. "
                 "List what is known, what is needed, and how to get it.",
                 minutes=5),
    "red": Hat("Red", "red",
               "How do we feel about this?",
               "Gut feeling, intuition, emotion — stated plainly, no "
               "justification required and no justification demanded.",
               minutes=3),
    "black": Hat("Black", "black",
                 "What could go wrong?",
                 "Cautious, critical judgement: risks, dangers, flaws, "
                 "why an idea may fail. The most powerful hat — use it "
                 "to avoid mistakes, not to kill ideas.",
                 minutes=5),
    "yellow": Hat("Yellow", "yellow",
                  "What are the benefits and values?",
                  "Optimistic, constructive: value, benefits, feasibility, "
                  "why the idea could work and what it is worth.",
                  minutes=5),
    "green": Hat("Green", "green",
                 "What new ideas and alternatives exist?",
                 "Creative thinking: alternatives, possibilities, provocations, "
                 "new approaches. No judgement allowed under this hat.",
                 minutes=7),
    "blue": Hat("Blue", "blue",
                "What is the thinking plan? What have we decided?",
                "Control and organisation: sets the agenda, keeps the "
                "sequence, summarises, and records the outcome.",
                minutes=5),
}

# A good default sequence: Blue opens, White grounds, Green invents,
# Yellow + Black test, Red checks the gut, Blue closes.
DEFAULT_SEQUENCE = ["blue", "white", "green", "yellow", "black", "red", "blue"]


@dataclass
class Meeting:
    topic: str
    sequence: list = field(default_factory=lambda: list(DEFAULT_SEQUENCE))
    notes: dict = field(default_factory=dict)  # hat -> list of notes

    def add_note(self, hat: str, note: str) -> None:
        key = hat.lower()
        if key not in HATS:
            raise ValueError(f"Unknown hat: {hat!r}. Choose from: "
                             + ", ".join(HATS))
        note = note.strip()
        if not note:
            raise ValueError("Note must not be empty.")
        self.notes.setdefault(key, []).append(note)

    def agenda(self) -> list:
        """Timed agenda: list of (hat, minutes, question)."""
        return [(HATS[h].name, HATS[h].minutes, HATS[h].question)
                for h in self.sequence]

    def total_minutes(self) -> int:
        return sum(HATS[h].minutes for h in self.sequence)

    def checklist(self) -> list:
        """One checklist line per hat actually used."""
        lines = []
        for h in dict.fromkeys(self.sequence):  # keep order, dedupe
            hat = HATS[h]
            done = len(self.notes.get(h, []))
            lines.append(f"[{'x' if done else ' '}] {hat.name} hat "
                         f"({hat.minutes} min): {hat.question} "
                         f"— {done} note(s)")
        return lines

    def summary(self) -> str:
        parts = [f"TOPIC: {self.topic}",
                 f"SEQUENCE: {' -> '.join(HATS[h].name for h in self.sequence)}",
                 f"TIME: ~{self.total_minutes()} minutes", ""]
        for h in dict.fromkeys(self.sequence):
            hat = HATS[h]
            parts.append(f"--- {hat.name} hat: {hat.question}")
            for n in self.notes.get(h, []):
                parts.append(f"  - {n}")
            if not self.notes.get(h):
                parts.append("  (no notes yet)")
        return "\n".join(parts)


def demo() -> Meeting:
    m = Meeting("Should we launch the new drawing course in June?")
    m.add_note("white", "12 lessons ready; 3 still in draft; 40 students waitlisted.")
    m.add_note("white", "Missing: final price and platform fee for June.")
    m.add_note("green", "Launch as a 4-week sprint instead of a full course.")
    m.add_note("green", "Offer a free first lesson as the launch event.")
    m.add_note("yellow", "Waitlist shows real demand; June is before summer holidays.")
    m.add_note("black", "Risk: 3 unfinished lessons could delay week 3.")
    m.add_note("black", "Risk: platform fee unknown — could eat the margin.")
    m.add_note("red", "Excited, but uneasy about rushing the last lessons.")
    m.add_note("blue", "Decision: launch the sprint if the 3 drafts finish by May 28.")
    return m


def main(argv) -> int:
    if "--demo" in argv or len(argv) < 2:
        topic = argv[1] if len(argv) >= 2 and argv[1] != "--demo" else None
        m = demo()
        print(m.summary())
        print("\nCHECKLIST:")
        print("\n".join(m.checklist()))
        return 0
    topic = " ".join(argv[1:])
    m = Meeting(topic)
    print(f"Six Hats meeting: {topic}")
    print(f"Planned time: ~{m.total_minutes()} minutes\nAGENDA:")
    for name, mins, q in m.agenda():
        print(f"  {name:6s} ({mins} min) — {q}")
    print("\nUse add_note(hat, note) in code, or run with --demo for a worked example.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
