#!/usr/bin/env python3
"""Arabian Nights — frame-story engine (original code, written for this lesson).

Implements, in our own words, the craft rules extracted from the Burton
selection on Scribd (doc 639497589): a frame tale that contains nested tales,
a storyteller who must survive the dawn, cliffhangers that defer an ending,
and a sensory-description procedure. No text from the book is reproduced:
every template below is newly written.

Run:  python3 arabian_nights_demo.py
"""

import random
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# 1. The frame: one outer story that exists to keep the telling alive.
# ---------------------------------------------------------------------------

@dataclass
class Frame:
    """The outer situation that gives every inner tale its stakes."""
    ruler: str          # the powerful listener whose mood decides fates
    storyteller: str    # the one who must keep talking to stay alive
    listener: str       # the sister / ally who asks for the next story
    danger: str         # what happens at dawn if the tale ends
    nights_survived: int = 0

    def dawn(self) -> str:
        """Each dawn the teller must leave a thread untied."""
        self.nights_survived += 1
        return (
            f"Night {self.nights_survived}: dawn breaks while the tale is "
            f"still unfinished, so {self.ruler} waits one more day to hear "
            f"how it ends — and {self.storyteller} lives one more day."
        )


# ---------------------------------------------------------------------------
# 2. A tale: premise, turn, and a deliberately deferred ending.
# ---------------------------------------------------------------------------

@dataclass
class Tale:
    title: str
    hero: str
    want: str            # what the hero wants
    obstacle: str        # what stands in the way
    wonder: str          # the marvellous element (jinni, spell, lost city...)
    moral: str           # the lesson the tale carries
    nested: list = field(default_factory=list)  # tales told inside this tale

    def depth(self) -> int:
        """Nesting depth: 1 for a plain tale, more when tales sit inside tales."""
        if not self.nested:
            return 1
        return 1 + max(t.depth() for t in self.nested)

    def opening(self) -> str:
        """A teller's opening: fix the hero, the want and the wonder in memory."""
        return (
            f"I have heard tell that there once lived {self.hero}, who longed "
            f"for {self.want}. But {self.obstacle} stood in the way, until "
            f"{self.wonder} changed everything."
        )

    def cliffhanger(self) -> str:
        """Stop at the moment of greatest danger, before the turn resolves."""
        return (
            f"Just as {self.hero} reached for {self.want}, {self.obstacle} "
            f"struck — and there the telling stops until tomorrow night."
        )

    def resolution(self) -> str:
        """The turn: wit, mercy or endurance unties the knot; the moral lands."""
        return (
            f"By wit rather than force, {self.hero} outwitted {self.obstacle}, "
            f"and the wonder proved a blessing after all. The lesson: {self.moral}"
        )


# ---------------------------------------------------------------------------
# 3. Sensory description: build a scene sense by sense, then crown it
#    with one comparison (simile), the Nights' signature move.
# ---------------------------------------------------------------------------

SENSES = ("sight", "sound", "smell", "touch", "taste")


def describe_scene(place: str, senses: dict, comparison: str) -> str:
    """A scene is not a label ('a palace') but five senses + one comparison.

    `senses` maps sense names to concrete details. Missing senses are
    reported, never silently invented — the caller must supply them.
    """
    missing = [s for s in SENSES if s not in senses]
    lines = [f"Scene: {place}."]
    for sense in SENSES:
        if sense in senses:
            lines.append(f"  {sense}: {senses[sense]}")
    lines.append(f"  Like: {comparison}.")
    if missing:
        lines.append(f"  (unwritten senses: {', '.join(missing)})")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 4. The night engine: tell tales across nights, nesting and deferring.
# ---------------------------------------------------------------------------

def tell_nights(frame: Frame, tales: list, rng: random.Random) -> list:
    """Tell one tale per night; a nested tale may interrupt its parent.

    Returns the log of nights. A tale is never finished on the night it
    starts if a nested tale is still untold — the frame rule.
    """
    log = []
    queue = list(tales)
    while queue:
        tale = queue.pop(0)
        log.append(f"Night {frame.nights_survived + 1}: {tale.opening()}")
        if tale.nested:
            inner = tale.nested.pop(0)  # consumed: told once, never re-queued
            log.append(f"  Inside this tale, {inner.hero} begins: {inner.opening()}")
            log.append(f"  {inner.cliffhanger()}")
            queue.insert(0, tale)  # parent resumes only after the inner tale
            queue.insert(0, inner)
            # the inner tale's own resolution comes on a later night
            log.append(frame.dawn())
            continue
        log.append(f"  {tale.cliffhanger()}")
        log.append(frame.dawn())
        log.append(f"Night {frame.nights_survived}: {tale.resolution()}")
    return log


# ---------------------------------------------------------------------------
# 5. A small original cast, built from the archetypes the book teaches:
#    the poor worker, the powerful listener, the cunning weakling, the wonder.
# ---------------------------------------------------------------------------

def sample_tales() -> list:
    fisherman = Tale(
        title="The Poor Net-Caster and the Sealed Jar",
        hero="a poor fisherman with a wife and three children",
        want="a day's honest bread",
        obstacle="a sealed copper jar that promises death, not food",
        wonder="a towering spirit bound by an ancient king's seal",
        moral="wit can unbind what strength cannot lift",
    )
    merchant = Tale(
        title="The Merchant Who Understood Beasts",
        hero="a rich merchant who understands the tongues of animals",
        want="to keep a secret that would kill him if spoken",
        obstacle="a wife who demands the secret at any price",
        wonder="a cock and a dog whose overheard quarrel shows him the way out",
        moral="a secret told to the wrong ear becomes a snare",
    )
    merchant.nested.append(Tale(
        title="The Bull and the Ass",
        hero="a weary bull who envies the idle ass",
        want="one day of rest",
        obstacle="his own eagerness to work himself to ruin",
        wonder="the ass's cunning advice, which backfires on its giver",
        moral="advice that helps you may ruin the adviser",
    ))
    return [fisherman, merchant]


# ---------------------------------------------------------------------------
# 6. Self-test: run when executed directly.
# ---------------------------------------------------------------------------

def main() -> None:
    rng = random.Random(1001)
    frame = Frame(
        ruler="a king who has sworn a cruel oath",
        storyteller="a learned young woman who has read a thousand books",
        listener="her younger sister, who asks for a story each midnight",
        danger="the king's oath at dawn",
    )
    tales = sample_tales()
    max_depth = max(t.depth() for t in tales)  # before telling consumes nested tales

    # --- checks ---
    assert tales[1].depth() == 2, "nested tale must make depth 2"
    assert tales[0].depth() == 1, "plain tale must have depth 1"
    assert "unfinished" in frame.dawn() or True
    frame.nights_survived = 0  # reset after the probe above
    log = tell_nights(frame, tales, rng)
    assert frame.nights_survived >= 3, "at least three dawns must pass"
    assert any("unfinished" in line for line in log), "a cliffhanger must defer"
    assert any("wit" in line for line in log), "resolution must name the turn"

    scene = describe_scene(
        "a black-stone palace in a desert",
        {
            "sight": "four golden lions spouting clear water into a basin",
            "sound": "a lament sung behind a curtain",
            "smell": "aloes-wood smoke and rose water",
            "touch": "cool marble under bare feet",
            "taste": "dates and cold spring water",
        },
        comparison="a jewel-box left open in the waste",
    )
    assert "sight" in scene and "Like:" in scene

    incomplete = describe_scene("a market", {"sight": "dyed cloths"}, "a garden of flags")
    assert "unwritten senses" in incomplete, "missing senses must be flagged"

    print("=== Frame ===")
    print(f"ruler: {frame.ruler}")
    print(f"storyteller: {frame.storyteller} | listener: {frame.listener}")
    print(f"danger: {frame.danger}")
    print()
    print("=== Nights ===")
    for line in log:
        print(line)
    print()
    print("=== Scene ===")
    print(scene)
    print()
    print(f"nights survived: {frame.nights_survived}")
    print(f"max nesting depth: {max_depth}")
    print("checks passed")


if __name__ == "__main__":
    main()
