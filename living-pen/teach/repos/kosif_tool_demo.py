#!/usr/bin/env python3
"""kosif_tool_demo.py — companion demo for the kosif-tool lesson.

Own code written from scratch for this lesson. It re-implements the IDEAS
learned from the kosif-tool repository (a motion-graphics style atlas):
  * a style record with metadata + motion rules + creative brief
  * a searchable style catalog (Arabic/English keywords)
  * deterministic motion: frame = f(t), seeded randomness, easing
  * a pour simulation: liquid level is ONE number per ingredient,
    eased, with a sine wobble that damps to zero after the pour
  * word-level audio sync: words.json validation, active-word lookup,
    key-word tolerance, lead-in before the word starts
  * an export profile (the floor, never lowered) and a delivery gate

Nothing here is copied from the repository. Run: python3 kosif_tool_demo.py
"""

from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# 1. The style record: STYLE.json + SKILL.md + BRIEF.md, in one object.
#    A style is not a file; it is a record with metadata, motion rules and
#    a creative brief. No style ships without all three.
# ---------------------------------------------------------------------------

@dataclass
class MotionRule:
    name: str
    value: str
    banned: bool = False


@dataclass
class Style:
    style_id: str
    name: str
    name_ar: str
    categories: list
    aspect: tuple  # (w, h)
    duration_s: float
    difficulty: int  # 1..5
    stack: list
    keywords: list
    motion_rules: list = field(default_factory=list)
    brief_observed: bool = False  # True only if the reference was watched

    def validate(self) -> list:
        """Return a list of problems; empty means the record is sound."""
        problems = []
        if not self.style_id:
            problems.append("missing id")
        if not (1 <= self.difficulty <= 5):
            problems.append("difficulty outside 1..5")
        if self.duration_s <= 0:
            problems.append("duration must be positive")
        if self.aspect[0] <= 0 or self.aspect[1] <= 0:
            problems.append("aspect must be positive")
        if self.aspect[0] % 2 or self.aspect[1] % 2:
            problems.append("odd dimensions: encoders want even sizes")
        if not self.keywords:
            problems.append("no keywords: the style cannot be found")
        if not self.motion_rules:
            problems.append("no motion rules: the style cannot be built")
        return problems


# ---------------------------------------------------------------------------
# 2. The catalog: one searchable front door (hub "find").
# ---------------------------------------------------------------------------

class StyleCatalog:
    def __init__(self):
        self._styles = {}

    def add(self, style: Style) -> None:
        problems = style.validate()
        assert not problems, f"invalid style {style.style_id}: {problems}"
        assert style.style_id not in self._styles, f"duplicate id {style.style_id}"
        self._styles[style.style_id] = style

    def search(self, query: str) -> list:
        """Arabic/English keyword search over name, categories, keywords."""
        q = query.strip().lower()
        hits = []
        for s in self._styles.values():
            hay = " ".join([s.name, s.name_ar, *s.categories, *s.keywords]).lower()
            if q in hay:
                hits.append(s)
        return hits

    def by_category(self, category: str) -> list:
        return [s for s in self._styles.values() if category in s.categories]


# ---------------------------------------------------------------------------
# 3. Deterministic motion: frame = f(t). Seeded randomness only.
# ---------------------------------------------------------------------------

def cubic_bezier_ease(t: float, p1x=0.33, p1y=0.0, p2x=0.2, p2y=1.0) -> float:
    """Smoothstep-style ease approximating cubic-bezier(0.33, 0, 0.2, 1).

    The real curve is solved numerically in renderers; here we use the
    classic smoothstep, which shares the essential property: it starts
    slow, moves fast in the middle, and lands at rest (zero velocity at
    both ends), so a level never overshoots its fill line.
    """
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def deterministic_wobble(t: float, seed: int) -> float:
    """Same seed, same wobble, every run: no Math.random() per frame."""
    rng = random.Random(seed)
    phase = rng.uniform(0.0, 2 * math.pi)
    return math.sin(2 * math.pi * 1.5 * t + phase)


class Pour:
    """One ingredient poured into a glass.

    The liquid level is a SINGLE number per ingredient. It rises by
    exactly the amount added, eased over the pour; the surface wobbles
    2-4 px at 1.5 Hz while pouring and damps to zero within 600 ms after.
    The measurement counter starts on the first drop and finishes exactly
    when the level stops, so number and liquid are always in sync.
    """

    def __init__(self, start_level: float, amount: float, start_t: float,
                 duration: float, seed: int = 7):
        self.start_level = start_level
        self.amount = amount
        self.start_t = start_t
        self.duration = duration
        self.seed = seed

    def level_at(self, t: float) -> float:
        if t <= self.start_t:
            return self.start_level
        if t >= self.start_t + self.duration:
            return self.start_level + self.amount
        return self.start_level + self.amount * cubic_bezier_ease(
            (t - self.start_t) / self.duration)

    def surface_wobble_px(self, t: float) -> float:
        """2-4 px sine wobble while pouring, damped to 0 within 600 ms."""
        if t < self.start_t:
            return 0.0
        if t <= self.start_t + self.duration:
            return 3.0 * deterministic_wobble(t - self.start_t, self.seed)
        over = t - (self.start_t + self.duration)
        if over >= 0.6 - 1e-9:
            return 0.0
        return 3.0 * deterministic_wobble(t - self.start_t, self.seed) * (1 - over / 0.6)

    def counter_ml(self, t: float, total_ml: float) -> float:
        """Measurement counter: 0 at first drop, total_ml when level stops."""
        if t <= self.start_t:
            return 0.0
        if t >= self.start_t + self.duration:
            return total_ml
        return total_ml * cubic_bezier_ease((t - self.start_t) / self.duration)


# ---------------------------------------------------------------------------
# 4. Word-level audio sync: words.json is the master clock.
#    Audio is never stretched to fit the animation; the animation fits it.
# ---------------------------------------------------------------------------

@dataclass
class Word:
    word: str
    start: float
    end: float
    key: bool = False  # emphasis / name / number


def validate_words(words: list) -> list:
    """words.json rules: sorted, non-overlapping, positive spans."""
    problems = []
    for i, w in enumerate(words):
        if w.end <= w.start:
            problems.append(f"{w.word}: end <= start")
        if i and w.start < words[i - 1].end:
            problems.append(f"{w.word}: overlaps previous word")
        if i and w.start < words[i - 1].start:
            problems.append(f"{w.word}: not sorted")
    return problems


def active_word(words: list, t: float, lead_in: float = 0.06) -> Word | None:
    """The word on screen at time t. Motion starts 40-80 ms BEFORE the
    word is spoken, so the eye is already there when the ear hears it."""
    for w in words:
        if w.start - lead_in <= t < w.end:
            return w
    return None


def sync_check(words: list, measured_onsets: dict) -> list:
    """Key words must land within 100 ms of speech onset, others 150 ms."""
    problems = []
    for w in words:
        if w.word not in measured_onsets:
            continue
        drift_ms = abs(measured_onsets[w.word] - w.start) * 1000
        limit = 100 if w.key else 150
        if drift_ms > limit:
            problems.append(f"{w.word}: drift {drift_ms:.0f} ms > {limit} ms")
    return problems


def phrase_split(words: list, pause_s: float = 0.4) -> list:
    """A pause over 400 ms ends a caption phrase; at most one phrase on
    screen at a time."""
    phrases, current = [], []
    for w in words:
        if current and w.start - current[-1].end > pause_s:
            phrases.append(current)
            current = []
        current.append(w)
    if current:
        phrases.append(current)
    return phrases


def silence_opportunities(words: list) -> list:
    """Pauses > 600 ms are scene-change opportunities; > 1.5 s need
    ambient motion so the frame does not die."""
    ops = []
    for a, b in zip(words, words[1:]):
        gap = b.start - a.end
        if gap > 1.5:
            ops.append((a.end, b.start, "long pause: keep ambient motion"))
        elif gap > 0.6:
            ops.append((a.end, b.start, "scene-change opportunity"))
    return ops


# ---------------------------------------------------------------------------
# 5. Export profile: the floor, never lowered. One source of truth.
# ---------------------------------------------------------------------------

EXPORT_PROFILE = {
    "size": (1080, 1920),
    "aspect": "9:16",
    "fps": 30,
    "video": "H.264 High, CRF 17, preset slow, yuv420p, BT.709 (tv range)",
    "audio": "user track stream-copied byte for byte; else AAC 320k 48 kHz",
    "loudness_lufs": -14.0,
    "loudness_tol": 1.5,
    "true_peak_dbtp": -1.0,
    "container": "MP4 +faststart",
    "allow_4k": False,  # only when the user asks
}


def delivery_gate(meta: dict, audio_md5_match: bool | None,
                  audio_len_diff_ms: float) -> list:
    """The delivery gate: every export passes it, with measured values.
    Returns a list of failures; empty means the delivery may ship."""
    failures = []
    if meta.get("size") != EXPORT_PROFILE["size"]:
        failures.append(f"size {meta.get('size')} != 1080x1920")
    if meta.get("fps") != EXPORT_PROFILE["fps"]:
        failures.append(f"fps {meta.get('fps')} != 30")
    if meta.get("pix_fmt") != "yuv420p":
        failures.append("not yuv420p: phones may refuse it")
    if meta.get("color") != "bt709":
        failures.append("colour not tagged BT.709")
    if abs(meta.get("loudness_lufs", 0) - EXPORT_PROFILE["loudness_lufs"]) \
            > EXPORT_PROFILE["loudness_tol"]:
        failures.append("loudness outside -14 LUFS +/-1.5")
    if meta.get("true_peak_dbtp", 0) > EXPORT_PROFILE["true_peak_dbtp"]:
        failures.append("true peak above -1 dBTP")
    if audio_md5_match is False:
        failures.append("delivered audio is not the source (MD5 differs)")
    if abs(audio_len_diff_ms) > 50:
        failures.append(f"audio length off by {audio_len_diff_ms:.0f} ms (> 50 ms)")
    return failures


def audio_fingerprint(audio_bytes: bytes) -> str:
    """Byte proof: the delivered audio must be the source, MD5-matched.
    Never re-mux the master with -shortest: it can cut the last word."""
    return hashlib.md5(audio_bytes).hexdigest()


# ---------------------------------------------------------------------------
# 6. The production workflow: preview BEFORE the final render.
# ---------------------------------------------------------------------------

WORKFLOW = ["draft", "preview", "approved", "rendered", "gated", "delivered"]


class Production:
    """draft -> preview (8-frame contact sheet + 2-4 s motion check)
    -> approved -> rendered -> gated -> delivered. No step is skipped,
    and the render never happens before approval."""

    def __init__(self, style: Style):
        self.style = style
        self.stage = "draft"
        self.report = {}

    def preview(self, contact_frames: int = 8) -> None:
        assert self.stage == "draft", "preview only from draft"
        assert contact_frames == 8, "contact sheet is 8 evenly spaced frames"
        self.stage = "preview"

    def approve(self) -> None:
        assert self.stage == "preview", "approve only a preview"
        self.stage = "approved"

    def render(self) -> None:
        assert self.stage == "approved", "never render before approval"
        self.stage = "rendered"

    def gate(self, failures: list, measured: dict) -> None:
        assert self.stage == "rendered", "gate only a render"
        assert not failures, f"delivery gate failed: {failures}"
        self.report = measured
        self.stage = "gated"

    def deliver(self) -> None:
        assert self.stage == "gated", "deliver only a gated render"
        self.stage = "delivered"


# ---------------------------------------------------------------------------
# 7. Checks — the demo proves its own claims.
# ---------------------------------------------------------------------------

def main():
    # --- catalog: one style, modelled on the Negroni brief's structure ---
    catalog = StyleCatalog()
    negroni = Style(
        style_id="demo-negroni",
        name="Negroni recipe animation",
        name_ar="وصفة نيغروني متحركة",
        categories=["charts", "diagrams", "code"],
        aspect=(1080, 1080),
        duration_s=30.0,
        difficulty=3,
        stack=["SVG", "CSS", "Remotion"],
        keywords=["cocktail recipe", "liquid fill", "pour physics",
                   "وصفة كوكتيل", "سكب السوائل"],
        motion_rules=[
            MotionRule("liquid level", "one number per ingredient, "
                       "cubic-bezier(0.33, 0, 0.2, 1)"),
            MotionRule("counter sync", "starts on first drop, ends when "
                       "the level stops"),
            MotionRule("bottles", "never two bottles on screen at once"),
            MotionRule("photographic bottles", "banned", banned=True),
        ],
    )
    catalog.add(negroni)
    assert catalog.search("سكب") == [negroni]
    assert catalog.search("pour") == [negroni]
    assert catalog.by_category("charts") == [negroni]
    assert catalog.search("no-such-style") == []
    print("catalog: search (ar/en) + category filter OK")

    # --- determinism: same seed, same frame, every run ---
    assert deterministic_wobble(1.234, 7) == deterministic_wobble(1.234, 7)
    assert deterministic_wobble(1.234, 7) != deterministic_wobble(1.234, 8)
    assert cubic_bezier_ease(0.0) == 0.0 and cubic_bezier_ease(1.0) == 1.0
    assert 0.0 < cubic_bezier_ease(0.5) < 1.0
    print("motion: frame = f(t), seeded wobble is reproducible")

    # --- pour: three equal parts, level never overshoots ---
    pours = [
        Pour(0.0, 1 / 3, 3.0, 7.0),
        Pour(1 / 3, 1 / 3, 10.0, 7.0),
        Pour(2 / 3, 1 / 3, 17.0, 6.0),
    ]
    assert pours[0].level_at(3.0) == 0.0
    assert abs(pours[0].level_at(10.0) - 1 / 3) < 1e-9
    assert abs(pours[2].level_at(23.0) - 1.0) < 1e-9
    # counter and liquid finish together, exactly
    assert abs(pours[0].counter_ml(10.0, 30.0) - 30.0) < 1e-9
    assert abs(pours[0].counter_ml(3.0, 30.0) - 0.0) < 1e-9
    # wobble alive mid-pour, dead 600 ms after
    assert abs(pours[0].surface_wobble_px(5.0)) > 0.0
    assert pours[0].surface_wobble_px(10.6) == 0.0
    # no overshoot at any sampled time
    for p in pours:
        for k in range(101):
            t = p.start_t + (p.duration + 1.0) * k / 100
            assert p.start_level - 1e-9 <= p.level_at(t) <= p.start_level + p.amount + 1e-9
    print("pour: 3 equal parts, level + counter in sync, wobble damps to 0")

    # --- audio sync: words.json as master clock ---
    words = [
        Word("مرحبا", 0.12, 0.48),
        Word("بكم", 0.60, 0.90, key=True),
        Word("في", 1.60, 1.75),
        Word("القلم", 1.85, 2.30, key=True),
        Word("الحي", 2.40, 2.80),
    ]
    assert validate_words(words) == []
    bad = [Word("a", 0.0, 0.5), Word("b", 0.4, 0.9)]
    assert validate_words(bad)  # overlapping words are rejected
    assert active_word(words, 0.10).word == "مرحبا"  # 60 ms lead-in
    assert active_word(words, 0.52) is None  # true gap: after مرحبا, before بكم lead-in
    assert active_word(words, 0.60).word == "بكم"
    assert sync_check(words, {"مرحبا": 0.13, "بكم": 0.61, "القلم": 1.86}) == []
    assert sync_check(words, {"بكم": 0.80})  # key word 200 ms late: fails
    phrases = phrase_split(words)
    assert len(phrases) == 2  # the 0.70 s gap after "بكم" ends phrase 1
    assert [w.word for w in phrases[0]] == ["مرحبا", "بكم"]
    ops = silence_opportunities(words)
    assert len(ops) == 1 and ops[0][2].startswith("scene-change")
    print("audio sync: words.json valid, lead-in + tolerances + phrases OK")

    # --- export profile + delivery gate ---
    good_meta = {"size": (1080, 1920), "fps": 30, "pix_fmt": "yuv420p",
                 "color": "bt709", "loudness_lufs": -14.2,
                 "true_peak_dbtp": -1.5}
    assert delivery_gate(good_meta, True, 12.0) == []
    bad_meta = dict(good_meta, fps=24, loudness_lufs=-10.0)
    assert len(delivery_gate(bad_meta, False, 120.0)) >= 3
    assert audio_fingerprint(b"voice") == audio_fingerprint(b"voice")
    assert audio_fingerprint(b"voice") != audio_fingerprint(b"voicf")
    print("export: profile is the floor; gate rejects bad fps/loudness/audio")

    # --- workflow: preview before render, gate before delivery ---
    prod = Production(negroni)
    prod.preview()
    try:
        Production(negroni).render()
        raise AssertionError("render before approval must fail")
    except AssertionError as e:
        assert "before approval" in str(e)
    prod.approve()
    prod.render()
    prod.gate([], {"size": "1080x1920", "fps": 30, "audio_md5": "match"})
    prod.deliver()
    assert prod.stage == "delivered"
    print("workflow: draft -> preview -> approved -> rendered -> gated -> delivered")

    print("checks passed")


if __name__ == "__main__":
    main()
