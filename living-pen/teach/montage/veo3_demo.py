"""veo3_demo.py — Prompt-builder / validator for Google Veo 3 prompts.

Original code written for the Living Pen lesson on
"Mastering Google Veo 3" (Riadh Daly, 2025). Nothing copied from the
book: the rules below are re-implemented from the book's teaching in
our own words, and the example prompts are re-built from the book's
worked examples (panther, detective, deer, eagle, forest, city).

The procedure:
  1. A Veo prompt is an anatomy of five slots, in canonical order:
     Subject -> Action -> Setting -> Style/Mood -> Technical Directives.
  2. build() assembles the slots into one coherent prompt string.
  3. validate() checks the prompt the way the book's troubleshooting
     chapter does: required slots present, no contradictions, one
     coherent scene, valid parameters, negative prompt sane.
  4. A "visual bible" keeps one fixed description per character/object/
     setting and re-uses it verbatim across every shot of a sequence,
     so a narrative stays consistent.
  5. A layered builder handles complex scenes with explicit
     foreground / midground / background spatial labels.

Run:  python3 veo3_demo.py
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Vocabulary taken from the book's own tables and lists
# ---------------------------------------------------------------------------

VALID_ASPECT_RATIOS = {"16:9", "9:16", "1:1", "4:3", "21:9"}
VALID_SHOT_TYPES = {
    "extreme wide shot", "establishing shot", "wide shot", "full shot",
    "medium shot", "medium close-up", "close-up", "extreme close-up",
    "macro shot",
}
VALID_ANGLES = {
    "eye level", "low angle", "high angle", "bird's eye view",
    "overhead shot", "worm's eye view", "dutch angle",
}
VALID_MOVEMENTS = {
    "static shot", "pan", "tilt", "dolly", "tracking shot",
    "crane shot", "zoom", "handheld camera",
}

# Contradiction pairs the book warns about explicitly, in our own words:
# sunny day vs heavy rain; bright sunlight vs low key lighting;
# static shot vs tracking shot; extreme wide vs close-up in one segment.
CONTRADICTIONS = [
    ({"sunny", "bright sunlight", "clear blue sky", "daylight"},
     {"heavy rain", "rainstorm", "night", "darkness"},
     "weather/light: day vs night-or-storm"),
    ({"bright sunlight", "high key lighting"},
     {"low key lighting", "candlelight", "darkness"},
     "lighting: bright vs low-key"),
    ({"static shot", "locked off camera", "camera is still"},
     {"tracking shot", "dolly", "pan", "tilt", "crane shot", "handheld camera"},
     "camera: static vs moving in the same segment"),
    ({"extreme wide shot", "establishing shot"},
     {"close-up", "extreme close-up", "macro shot"},
     "framing: extreme wide vs close-up in the same segment"),
]

VAGUE_WORDS = {"nice", "good", "thing", "stuff", "some", "a person",
               "a car", "a city", "a forest"}


# ---------------------------------------------------------------------------
# 1. The five-slot anatomy
# ---------------------------------------------------------------------------

@dataclass
class VeoPrompt:
    subject: str = ""
    action: str = ""
    setting: str = ""
    style_mood: str = ""
    technical: str = ""          # camera angle / shot / movement / lighting
    duration_s: int | None = None
    aspect_ratio: str | None = None
    seed: int | None = None
    negative: str = ""

    def build(self) -> str:
        """Canonical order: [Subject] [Action] [Setting], [Style/Mood],
        [Technical Directives].  (Book, Anatomy chapter.)"""
        parts = [self.subject, self.action, self.setting]
        core = " ".join(p for p in parts if p).strip()
        tail = ", ".join(p for p in (self.style_mood, self.technical) if p)
        text = core + (", " + tail if tail else "")
        params = []
        if self.duration_s is not None:
            params.append(f"[duration: {self.duration_s}s]")
        if self.aspect_ratio:
            params.append(f"[aspect_ratio: {self.aspect_ratio}]")
        if self.seed is not None:
            params.append(f"[seed: {self.seed}]")
        if params:
            text += " " + " ".join(params)
        if self.negative:
            text += f"\nNegative prompt: {self.negative}"
        return text

    # -- validation ------------------------------------------------------
    def validate(self) -> list[str]:
        """Return a list of problems; empty list means the prompt is sound
        by the book's own checks."""
        problems: list[str] = []
        if not self.subject.strip():
            problems.append("missing subject: Veo cannot know what to focus on")
        if not self.action.strip():
            problems.append("missing action: without one the clip may be static")
        if not self.setting.strip():
            problems.append("missing setting: no backdrop or context")
        if self.duration_s is not None and not (1 <= self.duration_s <= 60):
            problems.append(f"duration {self.duration_s}s outside 1-60s range")
        if self.aspect_ratio and self.aspect_ratio not in VALID_ASPECT_RATIOS:
            problems.append(f"unknown aspect ratio {self.aspect_ratio!r}")
        lowered = self.build().lower()
        for group_a, group_b, label in CONTRADICTIONS:
            hit_a = [t for t in group_a if t in lowered]
            hit_b = [t for t in group_b if t in lowered]
            if hit_a and hit_b:
                problems.append(
                    f"contradiction ({label}): {hit_a[0]!r} vs {hit_b[0]!r}")
        # Negative prompt must not negate something the positive asks for.
        if self.negative:
            neg_words = set(re.findall(r"[a-z]+", self.negative.lower()))
            pos_words = set(re.findall(r"[a-z]+", lowered))
            clash = sorted(neg_words & pos_words - {"a", "the", "and", "of"})
            # only flag content-word clashes, e.g. negating "trees" in a forest
            for word in clash:
                if word in lowered and word in self.negative.lower():
                    problems.append(
                        f"negative prompt negates a positive term: {word!r}")
                    break
        # Vagueness check: a bare generic subject with no adjectives.
        if self.subject.strip().lower() in VAGUE_WORDS:
            problems.append(f"subject too vague: {self.subject!r}")
        return problems


# ---------------------------------------------------------------------------
# 2. Layered builder for complex scenes (setting -> entities -> actions
#    -> environment dynamics -> camera/style), with spatial labels.
# ---------------------------------------------------------------------------

@dataclass
class LayeredScene:
    setting: str
    foreground: str = ""
    midground: str = ""
    background: str = ""
    atmosphere: str = ""
    camera: str = ""
    style: str = ""

    def build(self) -> str:
        chunks = [f"Setting: {self.setting}."]
        if self.foreground:
            chunks.append(f"Foreground: {self.foreground}.")
        if self.midground:
            chunks.append(f"Midground: {self.midground}.")
        if self.background:
            chunks.append(f"Background: {self.background}.")
        if self.atmosphere:
            chunks.append(f"Atmosphere: {self.atmosphere}.")
        if self.camera:
            chunks.append(f"Camera: {self.camera}.")
        if self.style:
            chunks.append(self.style + ".")
        return " ".join(chunks)


# ---------------------------------------------------------------------------
# 3. Visual bible: one fixed description per element, re-used verbatim
#    across every shot of a sequence (book, Narrative chapter).
# ---------------------------------------------------------------------------

class VisualBible:
    def __init__(self) -> None:
        self._entries: dict[str, tuple[str, str]] = {}

    def define(self, name: str, description: str, key: str) -> None:
        """key: a short distinctive phrase from the description (e.g. a
        unique prop) that marks any prompt using this element."""
        self._entries[name] = (description, key)

    def describe(self, name: str) -> str:
        return self._entries[name][0]

    def check_sequence(self, prompts: list[str]) -> list[str]:
        """Any prompt that uses an element (its key phrase appears) must
        carry the element's exact fixed wording."""
        problems: list[str] = []
        for name, (desc, key) in self._entries.items():
            for i, p in enumerate(prompts):
                if key in p and desc not in p:
                    problems.append(
                        f"shot {i + 1}: element {name!r} not described with "
                        f"its fixed bible wording")
        return problems


# ---------------------------------------------------------------------------
# 4. Narrative sequence: beats -> one prompt per beat
# ---------------------------------------------------------------------------

def narrative_prompts(beats: list[VeoPrompt]) -> list[str]:
    return [b.build() for b in beats]


# ---------------------------------------------------------------------------
# Self-checks (executed when run as a script)
# ---------------------------------------------------------------------------

def _check(name: str, cond: bool, detail: str = "") -> None:
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    assert cond, f"check failed: {name}"


def main() -> None:
    # --- Example 1: the book's panther, rebuilt through the anatomy ---
    panther = VeoPrompt(
        subject="a sleek black panther",
        action="stalking",
        setting="through a dense jungle at dusk",
        style_mood="cinematic lighting",
        technical="tracking shot",
        duration_s=5, aspect_ratio="16:9",
    )
    built = panther.build()
    print("built:", built)
    _check("anatomy order subject->action->setting->style->technical",
           built.startswith("a sleek black panther stalking through a dense jungle"))
    _check("valid prompt has no problems", panther.validate() == [],
           str(panther.validate()))
    _check("params appended as bracket tags",
           "[duration: 5s]" in built and "[aspect_ratio: 16:9]" in built)

    # --- Example 2: contradiction detection (book's sunny-day + heavy rain) ---
    bad = VeoPrompt(
        subject="a person", action="walking",
        setting="on a sunny day in heavy rain",
        technical="static shot, tracking shot",
    )
    problems = bad.validate()
    print("bad prompt problems:", problems)
    _check("contradiction sunny/heavy-rain detected",
           any("weather/light" in p for p in problems))
    _check("contradiction static/tracking detected",
           any("camera: static vs moving" in p for p in problems))

    # --- Example 3: negative prompt must not negate a positive term ---
    neg_bad = VeoPrompt(
        subject="a forest scene", action="standing still",
        setting="in an old-growth forest",
        negative="trees, forest",
    )
    _check("negative negating positive term flagged",
           any("negates a positive term" in p for p in neg_bad.validate()))

    # --- Example 4: missing slots flagged ---
    empty = VeoPrompt(subject="a dog")
    _check("missing action and setting flagged",
           len(empty.validate()) == 2, str(empty.validate()))

    # --- Example 5: aspect ratio / duration guards ---
    weird = VeoPrompt(subject="a cat", action="sitting",
                      setting="on a windowsill",
                      duration_s=120, aspect_ratio="3:2")
    _check("bad duration and aspect ratio flagged",
           len(weird.validate()) == 2, str(weird.validate()))

    # --- Example 6: layered complex scene (book's market street) ---
    market = LayeredScene(
        setting="a bustling open-air market street in a Mediterranean town, "
                "late afternoon sun casting long shadows",
        foreground="a fruit vendor stands behind a wooden cart piled high "
                   "with colorful produce, gesturing to a customer",
        midground="pedestrians stroll past; a small brown dog darts playfully "
                 "between legs",
        background="old stone buildings line the street; a vintage car slowly "
                   "drives down the cobblestone road",
        atmosphere="warm, lively, golden hour light",
        camera="eye-level shot, slight pan following the dog briefly",
    )
    layered = market.build()
    print("layered:", layered)
    _check("layered scene keeps setting->foreground->midground->background order",
           layered.index("Setting:") < layered.index("Foreground:")
           < layered.index("Midground:") < layered.index("Background:"))

    # --- Example 7: visual bible + narrative sequence (book's Lost Key) ---
    bible = VisualBible()
    bible.define("hero",
                 "a middle-aged person with short grey hair, wearing a brown "
                 "leather jacket and carrying a worn canvas messenger bag",
                 key="brown leather jacket")
    seq = narrative_prompts([
        VeoPrompt(subject=bible.describe("hero"),
                  action="reaches into their jacket pocket, then looks confused",
                  setting="on the front porch of an old house in the late afternoon sun"),
        VeoPrompt(subject=bible.describe("hero"),
                  action="frantically searches through all their pockets and "
                         "rummages through the messenger bag",
                  setting="on the front porch of an old house",
                  technical="close-up on their searching hands"),
        VeoPrompt(subject=bible.describe("hero"),
                  action="turns sharply away from the door and begins running "
                         "back down the path",
                  setting="on the front porch of an old house",
                  technical="wide shot showing them running away from the house"),
    ])
    _check("narrative sequence has 3 beats", len(seq) == 3)
    _check("bible wording identical in every shot",
           bible.check_sequence(seq) == [], str(bible.check_sequence(seq)))
    drifted = list(seq)
    drifted[1] = drifted[1].replace("short grey hair", "long black hair")
    _check("bible drift is caught",
           len(bible.check_sequence(drifted)) == 1)

    # --- Example 8: book's detective refinement ladder v1 -> v4 ---
    ladder = [
        VeoPrompt(subject="a detective", action="walking",
                  setting="in a city alley at night"),
        VeoPrompt(subject="a lone detective in a trench coat",
                  action="walks purposefully",
                  setting="through a dense, atmospheric fog in a dark, "
                          "neon-drenched city alley at night",
                  style_mood="cinematic lighting, film noir style"),
        VeoPrompt(subject="a lone detective in a trench coat",
                  action="walks purposefully",
                  setting="through a dense, atmospheric fog in a dark, "
                          "neon-drenched city alley at night",
                  style_mood="cinematic lighting, film noir style",
                  technical="low angle shot, following the detective from behind"),
    ]
    for i, p in enumerate(ladder, 1):
        _check(f"ladder v{i} valid", p.validate() == [], str(p.validate()))
    _check("refinement adds slots monotonically",
           all(len(ladder[i].build()) >= len(ladder[i - 1].build())
               for i in range(1, len(ladder))))

    print("\nchecks passed")


if __name__ == "__main__":
    main()
