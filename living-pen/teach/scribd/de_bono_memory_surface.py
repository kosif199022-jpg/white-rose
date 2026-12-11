#!/usr/bin/env python3
"""Toy model of de Bono's 'special memory-surface' from The Mechanism of
Mind (1969), as summarised in Peter Fritz Walter, "Edward de Bono and the
Mechanism of Mind", Great Minds Series Vol. 5 (CC-BY 4.0).

The point of the model (not a neuroscience claim):
  * Information arrives as a sequence of symbols and the surface
    self-organises: the first sequence carves a channel (a pattern).
  * Later input is captured by the existing channel -- even when a
    better arrangement exists. That is the system's great efficiency
    AND its inbuilt fault: poor self-updating, polarisation, cliche
    patterns that take over and direct what information can be accepted.
  * Lateral thinking is the deliberate disruption of the sequence so a
    new pattern can form. A random entry is the disruption used here.

Run:  python3 de_bono_memory_surface.py
Deterministic (seed 7). No third-party packages.
"""

from __future__ import annotations

import random


class MemorySurface:
    """A tiny self-organising pattern surface.

    `channels` maps a current symbol to the symbol the surface expects
    next (the carved pattern). `strength` counts how often a channel
    was used -- the more it is used, the deeper it gets, and the more
    it captures new input.
    """

    def __init__(self) -> None:
        self.channels: dict[str, str] = {}
        self.strength: dict[str, int] = {}

    def absorb(self, sequence: list[str]) -> list[str]:
        """Feed a sequence in; return what the surface actually 'saw'.

        Each step: if the previous symbol has a carved channel, the
        surface follows the channel instead of the incoming symbol
        (capture). Otherwise it records the incoming transition.
        """
        seen = []
        prev = None
        for symbol in sequence:
            if prev is not None and prev in self.channels:
                # The pattern takes over: input is re-interpreted.
                symbol = self.channels[prev]
                self.strength[prev] += 1
            seen.append(symbol)
            if prev is not None and prev not in self.channels:
                self.channels[prev] = symbol
                self.strength[prev] = 1
            prev = symbol
        return seen

    def disrupt(self, rng: random.Random, alphabet: list[str]) -> str:
        """Lateral disruption: inject a random, unconnected symbol.

        It must be genuinely unconnected -- a word with no carved
        channel yet. If the 'random' word already has a channel, the
        old pattern captures it again and nothing changes; that is
        itself part of the lesson.
        """
        fresh = [w for w in alphabet if w not in self.channels]
        return rng.choice(fresh) if fresh else rng.choice(alphabet)

    def report(self) -> str:
        lines = ["Carved channels (pattern -> expected next, strength):"]
        for src, dst in sorted(self.channels.items()):
            lines.append(f"  {src!r} -> {dst!r}   (used "
                         f"{self.strength[src]}x)")
        return "\n".join(lines)


def main() -> None:
    rng = random.Random(7)
    alphabet = ["rain", "roof", "river", "road", "rose", "rock"]

    surface = MemorySurface()

    print("=" * 64)
    print("THE SPECIAL MEMORY-SURFACE -- a toy self-organising model")
    print("=" * 64)

    # 1. First experience carves the pattern.
    first = ["rain", "roof", "river", "road"]
    print("\n1) First experience carves a pattern:")
    print("   input :", first)
    print("   seen  :", surface.absorb(first))
    print(surface.report())

    # 2. A better arrangement exists, but the old pattern captures it.
    better = ["rain", "rose", "river", "rock"]
    print("\n2) A new, better arrangement arrives -- but the old pattern")
    print("   captures it (the surface 'sees what it is prepared to see'):")
    print("   input :", better)
    print("   seen  :", surface.absorb(better))
    print("   The novel symbols 'rose' and 'rock' were swallowed by the")
    print("   carved channel rain->roof. The surface cannot update itself.")

    # 3. Lateral disruption: a random entry breaks the chain.
    print("\n3) Lateral disruption -- a genuinely unconnected random entry:")
    intruder = surface.disrupt(rng, alphabet)
    print(f"   random entry: {intruder!r} (no channel carved for it yet)")
    fresh = surface.absorb([intruder, "rock"])
    print("   input after disruption:", [intruder, "rock"])
    print("   seen  :", fresh)
    print("   A new channel is carved beside the old one -- the new")
    print("   pattern forms only because the entry was truly unconnected.")
    print("   (If the random word had already had a channel, the old")
    print("   pattern would have captured it again -- see step 2.)")

    print("\n" + surface.report())
    print("\nLesson: the system is excellent at developing a pattern and")
    print("poor at generating a new one. That gap is exactly what lateral")
    print("thinking is for: deliberate disruption, not harder logic.")
    print("As de Bono puts it (paraphrased): you cannot look in the right")
    print("direction by looking more efficiently in the wrong direction.")


if __name__ == "__main__":
    main()
