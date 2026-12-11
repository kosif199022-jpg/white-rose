"""Random External Stimulus Technique (REST) — companion demo.

Original code written for the Living Pen lesson on the book
"Lateral Thinking Course" (Lateral Thinking Mind, 2014).
Nothing copied from the book: the book contains no code.
It implements, from scratch, the procedure the book teaches:

  1. Define the problem clearly (before any stimulus).
  2. Take a RANDOM word -- never choose one you like.
  3. Exhaust that word through the book's four ways of using
     a word: ASSOCIATION, FUNCTION, DIRECT, PUN/HUMOUR.
  4. Force a link between each extraction and the problem,
     in the IDEA stage, with judgment suspended.
  5. Only afterwards enter the PROCESSING (logical) stage
     and evaluate the gathered ideas.

Run:  python3 lateral_thinking_demo.py
"""

import random
import re
import sys

# Nouns that appear as examples in the book (sandpaper, fox,
# curtain, ripple, manikin, filibuster, ...). The bank is a
# teaching aid; the technique works with any noun list.
NOUN_BANK = [
    "sandpaper", "fox", "curtain", "ripple", "manikin", "filibuster",
    "bonus", "germ", "sieve", "proposal", "dynamite", "exploration",
    "dice", "hurricane", "harness", "sauce", "latch", "driftwood",
    "slide", "sauna", "chicken", "penny", "toothpick", "rope",
    "toboggan", "lottery", "ball", "comb", "wheel", "screw",
]

# The book's four ways of using a word (chapter "WHAT IS IN A WORD").
FOUR_WAYS = ("association", "function", "direct", "pun")

# Small, generic extraction tables used only to demonstrate the
# mechanics of each way. A real session is done by a human mind;
# the demo shows the *procedure*, not a substitute for thinking.
_EXTRACTIONS = {
    "fox": {
        "association": ["cleverness", "fur", "hunting chickens"],
        "function": ["keeps warm (fur)", "hunts", "hides"],
        "direct": ["be clever", "hide well", "move quietly"],
        "pun": ["foxy lady", "outfox the competition"],
    },
    "curtain": {
        "association": ["theatre", "privacy", "window"],
        "function": ["protects from sun", "creates privacy", "hangs on rollers"],
        "direct": ["cover it up", "draw it back", "reveal the stage"],
        "pun": ["curtain call", "behind the curtain"],
    },
    "ripple": {
        "association": ["pond", "widening circles", "stone thrown in water"],
        "function": ["spreads outward", "disturbs calm water"],
        "direct": ["start small, spread wide", "drop a stone"],
        "pun": ["ripple effect"],
    },
    "sandpaper": {
        "association": ["roughness", "polishing", "woodwork", "beach"],
        "function": ["abrades", "smooths by friction", "removes layers"],
        "direct": ["smooth the rough edges", "rub away the old surface"],
        "pun": ["rough around the edges"],
    },
}


def pick_random_word(rng, used):
    """Pick a word by chance only. Never by preference.

    The book's rule: take the word as it comes; do not pass over
    a word you dislike for one you like better -- that destroys
    the randomness. Words are not repeated until the bank is
    exhausted.
    """
    remaining = [w for w in NOUN_BANK if w not in used]
    if not remaining:
        raise ValueError("word bank exhausted: refill before continuing")
    word = rng.choice(remaining)
    used.add(word)
    return word


def extract_four_ways(word):
    """Extract material from ONE word through all four ways.

    Returns a dict way -> list of extractions. Unknown words get
    generic prompts so the session never stalls on an unfamiliar
    word (the book: learn the word, then use it anyway).
    """
    known = _EXTRACTIONS.get(word)
    if known is not None:
        return {way: list(known[way]) for way in FOUR_WAYS}
    return {
        "association": [f"what does '{word}' remind you of?"],
        "function": [f"what does '{word}' do? what is it for?"],
        "direct": [f"do what '{word}' suggests as a command"],
        "pun": [f"wordplay on '{word}'"],
    }


def force_link(problem, word, extraction, way):
    """Force a link between a random-word extraction and the problem.

    This is the heart of REST: the link is MADE, not found.
    In the idea stage no link is rejected for being silly --
    judgment is suspended (see LateralSession).
    """
    return (
        f"[{way}] random word '{word}' -> '{extraction}' "
        f"applied to problem '{problem}'"
    )


def provocation(subject, verb_phrase):
    """Build an 'impossible idea' provocation, the book's pattern.

    E.g. the book's "Lottery is an excellent meal, when broiled
    on a toboggan" and "COMB HAIR WITH A BALL". An impossible
    idea is a stepping stone, not a claim: it is used to move the
    mind, then left behind.
    """
    return f"{subject} {verb_phrase} -- impossible on purpose: use it as a stepping stone."


class LateralSession:
    """One REST session: idea stage first, processing stage second.

    The two stages must never be mixed: evaluating an idea while
    generating ideas kills the flow (the book: logic is the judge,
    jury and executioner -- keep it out of the idea stage).
    """

    def __init__(self, problem, seed=0):
        if not problem or not problem.strip():
            raise ValueError("define the problem clearly before starting")
        self.problem = problem.strip()
        self.rng = random.Random(seed)
        self.used_words = set()
        self.ideas = []          # idea stage: everything is kept
        self.evaluated = []      # processing stage: (idea, verdict)
        self.stage = "idea"

    def stimulate(self, n_words=1):
        """Run n random words through all four ways, gathering ideas."""
        if self.stage != "idea":
            raise RuntimeError("idea stage is over; start a new session")
        for _ in range(n_words):
            word = pick_random_word(self.rng, self.used_words)
            for way, items in extract_four_ways(word).items():
                for item in items:
                    self.ideas.append(force_link(self.problem, word, item, way))
        return self.ideas

    def provoke(self, subject, verb_phrase):
        """Add an impossible-idea stepping stone to the idea pool."""
        if self.stage != "idea":
            raise RuntimeError("idea stage is over; start a new session")
        idea = provocation(subject, verb_phrase)
        self.ideas.append(idea)
        return idea

    def evaluate(self, keep):
        """Processing stage: judge the gathered ideas, keep some.

        `keep` is a predicate idea -> bool. Nothing is deleted from
        the idea pool; evaluation only sorts it into kept / set aside.
        """
        if self.stage != "idea":
            raise RuntimeError("already evaluated")
        self.stage = "processing"
        self.evaluated = [(idea, bool(keep(idea))) for idea in self.ideas]
        return [idea for idea, ok in self.evaluated if ok]


def _check():
    # 1. Same seed -> same words (reproducible chance, not preference).
    a = LateralSession("motivate factory workers", seed=7)
    a.stimulate(2)
    b = LateralSession("motivate factory workers", seed=7)
    b.stimulate(2)
    assert a.ideas == b.ideas, "same seed must give same session"
    assert len(a.used_words) == 2, "two words used"

    # 2. No word repeats until the bank is exhausted.
    s = LateralSession("bored at home", seed=1)
    seen = [pick_random_word(s.rng, s.used_words) for _ in range(len(NOUN_BANK))]
    assert len(set(seen)) == len(NOUN_BANK), "every word used exactly once"
    try:
        pick_random_word(s.rng, s.used_words)
        raise AssertionError("exhausted bank must raise")
    except ValueError:
        pass

    # 3. One word is exhausted through all four ways before moving on.
    ex = extract_four_ways("fox")
    assert set(ex) == set(FOUR_WAYS), "exactly the book's four ways"
    assert all(ex[w] for w in FOUR_WAYS), "each way yields material"

    # 4. Idea stage suspends judgment: silly links are kept, not filtered.
    s2 = LateralSession("find a new job", seed=3)
    s2.stimulate(1)
    assert len(s2.ideas) >= 4, "at least one idea per way"
    assert all("applied to problem" in i for i in s2.ideas)

    # 5. Provocation is kept as a stepping stone, flagged as impossible.
    p = s2.provoke("LOTTERY", "is an excellent meal, when broiled on a toboggan")
    assert "stepping stone" in p and p in s2.ideas

    # 6. Evaluation happens only in the processing stage, and
    #    evaluating twice / stimulating after evaluating is an error.
    kept = s2.evaluate(lambda idea: "function" in idea)
    assert kept and all("function" in k for k in kept)
    assert len(s2.evaluated) == len(s2.ideas), "every idea judged once"
    try:
        s2.stimulate(1)
        raise AssertionError("stimulating after evaluation must fail")
    except RuntimeError:
        pass

    # 7. A session without a clear problem is refused.
    try:
        LateralSession("   ")
        raise AssertionError("empty problem must fail")
    except ValueError:
        pass

    # 8. The book's worked example: FOX on "motivate factory workers".
    fox = extract_four_ways("fox")
    assert "cleverness" in fox["association"], "book's fox -> cleverness"
    assert any("fur" in x for x in fox["association"]), "book's fox -> fur"

    print("session(seed=7) ideas:", len(a.ideas))
    print("first idea:", a.ideas[0])
    print("fox four ways:", {k: len(v) for k, v in fox.items()})
    print("provocation:", p)
    print("kept after evaluation:", len(kept), "of", len(s2.ideas))
    print("checks passed")


if __name__ == "__main__":
    _check()
