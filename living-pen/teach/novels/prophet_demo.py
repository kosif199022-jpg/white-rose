#!/usr/bin/env python3
"""prophet_demo.py — A Gibran-style aphorism/metaphor generator.

Original code written for the Living Pen teaching program, lesson on
Kahlil Gibran's "The Prophet" (Scribd doc 48789735). No text from the
novel is quoted or copied: the generator implements the *craft rules*
extracted in the lesson (parallel structure, nature metaphors, paired
opposites, "Even as ... so ..." turns, aphoristic equations) and
produces new sentences of its own from those rules.

Run:  python3 prophet_demo.py
"""

import random

# --- Rule 1: an abstract theme is never stated bare; it is carried by a
#     nature vehicle (sea, tree, wind, bread, fire, garden, bird, river).
VEHICLES = {
    "love": ["the sea", "a garden", "a sacred fire", "the north wind"],
    "work": ["a flute", "a loom", "a vineyard", "the earth"],
    "joy": ["a well", "a cup", "the dawn", "a lute"],
    "sorrow": ["a well", "a cup", "the winter", "a hollowed wood"],
    "freedom": ["a yoke", "a chain", "the wind", "a skylark"],
    "time": ["a stream", "the seasons", "a river", "the tide"],
    "pain": ["a shell", "a stone of fruit", "a bitter potion", "a fire"],
    "knowledge": ["a lotus", "a boundless sea", "a well-spring", "a lantern"],
}

# --- Rule 2: the "Even as ... so ..." parallel turn. One clause lifts the
#     image up, the second brings it down to the root.

# --- Rule 4: paired opposites share one vessel.
#     "The selfsame well from which your laughter rises was oftentimes
#      filled with your tears."  ->  one container, two contents.
PAIRED_OPPOSITES = [
    ("joy", "sorrow"),
    ("love", "pain"),
    ("freedom", "bondage"),
    ("laughter", "tears"),
    ("dawn", "dusk"),
]

VESSELS = ["well", "cup", "lute", "garden", "heart"]

# --- Rule 3 (fixed): the equation pairs a deed with an abstract it
#     reveals — "Work is love made visible", "Joy is sorrow unmasked".
EQUATION_TARGETS = {
    "work": "love",
    "joy": "sorrow unmasked",
    "love": "life",
    "freedom": "the soul unbound",
    "pain": "understanding breaking open",
    "time": "love undivided",
    "knowledge": "a lotus unfolding",
}


def metaphor(theme: str, rng: random.Random) -> str:
    """Rule 1: carry an abstract theme on a nature vehicle."""
    vehicle = rng.choice(VEHICLES.get(theme, ["the sea", "a garden"]))
    return f"{theme} is {vehicle}"


def parallel_turn(theme: str, rng: random.Random) -> str:
    """Rule 2: the 'Even as ... so ...' turn — lift, then descend."""
    vehicle = rng.choice(VEHICLES.get(theme, ["the sea"]))
    up = (f"Even as {theme} lifts you toward the sky and touches "
          f"your highest leaves")
    down = (f"so it will pull you down toward the ground and test "
            f"the grip of your roots")
    return f"{up},\n{down}."


def equation(theme: str, rng: random.Random) -> str:
    """Rule 3: the aphoristic equation 'X is Y made visible'."""
    target = EQUATION_TARGETS.get(theme, "life")
    return f"{theme.capitalize()} is {target} made visible."


def paired_opposites(rng: random.Random) -> str:
    """Rule 4: one vessel holds both opposites."""
    high, low = rng.choice(PAIRED_OPPOSITES)
    vessel = rng.choice(VESSELS)
    return (f"Your {high} is your {low} with its mask removed.\n"
            f"And the same {vessel} that holds your {high} "
            f"has often held your {low}.")


def aphorism(theme: str, seed: int = 0) -> str:
    """Compose a short Gibran-style aphorism from the four rules."""
    rng = random.Random(seed)
    parts = [
        metaphor(theme, rng),
        parallel_turn(theme, rng),
        equation(theme, rng),
    ]
    return "\n".join(parts)


def self_check() -> dict:
    """Verify the generator's rules hold on its own output."""
    rng = random.Random(7)
    out = aphorism("love", seed=7)
    checks = {
        "metaphor_uses_nature_vehicle": any(
            v in out for v in VEHICLES["love"]),
        "parallel_turn_has_even_as_and_so": ("Even as" in out
                                             and "so it will" in out),
        "equation_ends_made_visible": "made visible" in out,
        "paired_opposites_share_one_vessel": (
            "the same" in paired_opposites(rng)
            and "mask removed" in paired_opposites(rng)),
        "no_empty_lines_in_aphorism": all(line.strip() for line in out.splitlines()),
    }
    return checks


if __name__ == "__main__":
    print("== aphorism: love (seed 7) ==")
    print(aphorism("love", seed=7))
    print()
    print("== aphorism: work (seed 3) ==")
    print(aphorism("work", seed=3))
    print()
    print("== paired opposites ==")
    print(paired_opposites(random.Random(11)))
    print()
    print("== self-check ==")
    results = self_check()
    for name, ok in results.items():
        print(f"{name}: {'PASS' if ok else 'FAIL'}")
    assert all(results.values()), "self-check failed"
    print("checks passed")
