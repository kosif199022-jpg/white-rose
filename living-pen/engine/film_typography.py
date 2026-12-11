"""Living Pen — film_typography: lyric / caption typography rules.

Lyric videos live or die by their type, so the numbers are pinned
down here instead of guessed per video. The rules come from the
studied caption/karaoke skills (motion-skills caption-animation +
kinetic-typography, video-editor-skills captions, video-talkcraft
subtitles, lemomo-opuscar readcheck, open-video-edit captions):

- one line, max 42 characters (a sentence's last word may stretch
  the line to ~50 rather than sit alone);
- min 0.9 s on screen, end +0.25 s after the last word;
- type >= 3% of frame height; subtitles >= 56 px (>= 5.2% of 1080p
  height, 60 px recommended); karaoke words 56-80 px, stroke 2-6 px;
- 9:16 safe box 900x1400 (top ~120 px, bottom ~320 px, right ~120 px
  clear); 9:16 caption band 55-70% of frame height;
- keyword-pop highlight at most 3 times per film;
- plain subtitles: no punctuation at all (half-width dots between
  digits/model numbers excepted);
- word-level karaoke: word timings from the transcript, never an
  even split; per-word pop spring (damping 12, mass 0.6, stiffness
  200), scale 0.6 -> 1 with overshoot, active word #FFE45E;
- live-lyrics scroll (motionboard lyrics-animation recipe, MIT —
  model + numbers only): lines step every 1.2 s from 1.6 s, 0.5 s
  power3.inOut slide over 150 px, active line pinned at y=540 px,
  inactive lines 0.88 scale fading 35/22/12/7/4% with 1.6-6 px blur
  by distance, active-line words 45% -> 100% over 0.22 s starting
  0.34 s after each step, beat pulse every 1.2 s, 18 hearts 36-66 px
  bursting at 5.05 s in coral #ff5b79.
- caption cleaning: clean, not verbatim (stutters, cut-off words,
  drawn-out fillers and self-corrections removed; grammar fixed,
  voice kept).
- kashida justification (textsynth Kashida model, MIT — model +
  numbers only): an Arabic caption line is stretched to a target
  width with tatweel (U+0640) at the joins that allow it, never by
  splitting a word and never by widening the spaces; the stretch is
  spread round-robin across all valid joins, at most 6 tatweels at
  any one join, and the merged-form dot shift (0.5) means the render
  must be shaped (RAQM) — a bare tatweel draws the bar but does not
  move the dots. Kashida is applied LAST, after wrapping.
- Arabic copy lint (Persian Motion Director model, MIT — model +
  rules only, no code copied; LICENSE verified live 2026-12-09):
  the source's copy linter guards Arabic/Persian on-screen text —
  HarfBuzz shaping (the Pen already shapes via arabic_shape.shape /
  RAQM), kashida-not-letter-spacing (the Pen already justifies with
  justify_arabic_line), and a lint over the lyric source itself:
  no tatweel in the source (justification adds it), no pre-shaped
  presentation forms, no letter-spacing on Arabic, one digit style
  per line, whole-line-or-no tashkeel, no bidi controls, Arabic
  punctuation next to Arabic letters, no repeated word, and every
  line on screen long enough to read.
- ASS karaoke export (mihaly-ma/karaoke-video-maker, MIT — model +
  numbers only): the triples are the ONLY source of truth and the
  .ass file is generated fresh one-way on every export, never parsed
  back. Every automatic value carries (value, source, locked):
  re-running an automatic step touches only locked=false fields,
  locks are keyed by content (word + start_ms), never by position,
  and orphaned locks go on a visible list, never silently dropped.
  Timing is integer ms internally; centiseconds exist only at ASS
  serialization, derived by rounding CUMULATIVE timestamps (not
  per-word durations — rounding each duration separately drifts up
  to 9 ms per syllable). Gaps between words are preserved: no sweep
  while nobody sings.
- Arabic word-level kinetic type (alfaris/full-production-studio
  arabic-motion-typography + arabic-captions, MIT — model + rules
  only, no code copied; licence verified live 2026-12-09): Arabic
  kinetic text animates by WORD, never split into letters — a
  letter-split disconnects the joins and reverses the order.
  Highlights run word by word, one at a time; punctuation stays
  attached to its word (the ffmpeg default-caption bug — a Latin
  term jumps to the end of the sentence, the question mark lands
  mid-sentence — is caught here as a word-order / orphan-punctuation
  error before export). A slide enters from the reading-start side:
  from the right for Arabic, from the left for Latin. Word timings
  come from the transcript, never an even split.
- RTL captions + the ffmpeg caption-order fix (same alfaris
  full-production-studio arabic-captions source, MIT — model + rules
  only, no code copied; licence verified live 2026-12-09): ffmpeg's
  drawtext/subtitles render the logical string as-is — no shaping,
  no bidi — so an Arabic caption comes out disconnected and
  reversed, a Latin term jumps to the end of the sentence and the
  question mark lands mid-sentence. The fix is to burn the shaped
  visual string instead: ``arabic_shape.shape`` turns the logical
  text into presentation forms in visual order, which drawtext
  renders correctly. The check below re-derives the expected visual
  order from the logical words (runs laid right-to-left, Latin runs
  kept in logical order, punctuation attached to its word) and
  compares it with what the export actually burned in, so a raw
  logical dump or a shuffled render blocks shipping before export.

All functions are pure Python (no rendering). Arabic text is never
split into letters: paging and wrapping work on whole words.
"""

from __future__ import annotations

import math
import re
import unicodedata

from living_pen.calligraphy import TATWEEL, kashida_slots
from motion_tracks import ease_in_out_cubic, glyph_advance_px  # power3.inOut == cubic in-out

__all__ = [
    "wrap_caption",
    "clean_caption",
    "plain_subtitle",
    "page_words",
    "detect_even_split",
    "check_karaoke_timing",
    "karaoke_triples",
    "ass_time_cs",
    "ass_karaoke_line",
    "ass_karaoke_export",
    "apply_karaoke_update",
    "ass_export_check",
    "pop_scale",
    "karaoke_frame",
    "live_lyrics_plan",
    "live_lyrics_frame",
    "live_lyrics_check",
    "justify_arabic_line",
    "justify_arabic_check",
    "arabic_copy_plan",
    "arabic_copy_check",
    "arabic_copy_report",
    "arabic_copy_text",
    "ARABIC_COPY_RULES",
    "measure_arabic_width",
    "min_type_px",
    "subtitle_min_px",
    "caption_safe_box",
    "caption_band_9_16",
    "read_time_s",
    "validate_caption",
    "check_film_captions",
    "MAX_CHARS_PER_LINE",
    "MAX_CHARS_LAST_WORD_STRETCH",
    "MIN_ON_SCREEN_S",
    "TAIL_S",
    "MIN_TYPE_FRACTION",
    "SUBTITLE_MIN_PX",
    "SUBTITLE_MIN_FRACTION",
    "KARAOKE_MIN_PX",
    "KARAOKE_MAX_PX",
    "KARAOKE_STROKE_MIN_PX",
    "KARAOKE_STROKE_MAX_PX",
    "KARAOKE_HIGHLIGHT",
    "KEYWORD_POP_MAX_PER_FILM",
    "SAFE_BOX_W",
    "SAFE_BOX_H",
    "CAPTION_BAND_9_16_TOP",
    "CAPTION_BAND_9_16_BOTTOM",
    "POP_DAMPING",
    "POP_MASS",
    "POP_STIFFNESS",
    "POP_START_SCALE",
    "KARAOKE_MAX_WORDS_PER_PAGE",
    "KARAOKE_PAGE_GAP_S",
    "ASS_CS_PER_S",
    "ASS_MAX_DRIFT_MS",
    "KARAOKE_SOURCES",
    "ASS_STYLE_FONT",
    "ASS_STYLE_FONT_PX",
    "LYRICS_SCROLL_STEP_S",
    "LYRICS_SCROLL_FIRST_STEP_S",
    "LYRICS_SCROLL_TRANSITION_S",
    "LYRICS_SCROLL_TRAVEL_PX",
    "LYRICS_SCROLL_ACTIVE_Y_PX",
    "LYRICS_SCROLL_INACTIVE_SCALE",
    "LYRICS_SCROLL_INACTIVE_OPACITIES",
    "LYRICS_SCROLL_BLUR_MIN_PX",
    "LYRICS_SCROLL_BLUR_MAX_PX",
    "LYRICS_WORD_FADE_DELAY_S",
    "LYRICS_WORD_FADE_S",
    "LYRICS_WORD_FADE_FROM",
    "LYRICS_BEAT_PULSE_S",
    "KASHIDA_FREQUENCY",
    "KASHIDA_CONTRAST",
    "KASHIDA_DOT_SHIFT",
    "KASHIDA_ADVANCE_EM",
    "LYRICS_HEART_COUNT",
    "LYRICS_HEART_MIN_PX",
    "LYRICS_HEART_MAX_PX",
    "LYRICS_HEART_T_S",
    "LYRICS_HEART_BURST_S",
    "LYRICS_ACCENT",
    # Audit 2026-12-09: live public functions that were missing from
    # __all__ -- `from film_typography import *` silently dropped them.
    "arabic_shaping_conformance_check",
    "arabic_shaping_conformance_plan",
    "arabic_shaping_conformance_report",
    "arabic_shaping_conformance_text",
    "caption_qc_plan",
    "kinetic_phrase_check",
    "subtitle_format_loss_plan",
    "arabic_kinetic_plan",
    "arabic_kinetic_check",
    "arabic_kinetic_report",
    "arabic_kinetic_text",
    "ARABIC_KINETIC_MOTIONS",
    "ARABIC_KINETIC_FORBIDDEN_MOTIONS",
    "ARABIC_KINETIC_MIN_WORD_S",
    "ARABIC_KINETIC_ENTER_S",
    "ARABIC_KINETIC_EXIT_S",
    "rtl_caption_plan",
    "rtl_caption_check",
    "rtl_caption_report",
    "rtl_caption_text",
    "rtl_caption_ffmpeg_text",
    "rtl_visual_order",
    "RTL_MAX_SWITCHES",
    "TASHKEEL_MARKS",
    "TASHKEEL_EXTENSION_MARKS",
    "SHADDA_LIGATURES",
    "is_tashkeel_mark",
    "tashkeel_mark_name",
    "shadda_ligature",
    "tashkeel_plan",
    "tashkeel_check",
    "tashkeel_report",
    "tashkeel_text",
    "LYRIC_ALIGN_SOURCES",
    "LYRIC_FILL_LIFT_PX",
    "LYRIC_FILL_MAX_LIFT_PX",
    "LYRIC_FILL_LIFT_S",
    "lyric_align_plan",
    "lyric_align_check",
    "lyric_align_report",
    "lyric_align_text",
    "lyric_fill_frame",
    "LYRIC_STORY_PRESETS",
    "LYRIC_STORY_DEFAULT_PRESET",
    "LYRIC_STORY_EVENT_KINDS",
    "LYRIC_STORY_STYLE_KEYS",
    "LYRIC_STORY_LOOK_STILLS",
    "LYRIC_STORY_PREVIEW_MIN_S",
    "LYRIC_STORY_WORD_MIN_S",
    "LYRIC_STORY_GUARANTEES",
    "lyric_story_plan",
    "lyric_story_check",
    "lyric_story_report",
    "lyric_story_text",
    "lyric_story_coverage",
]

MAX_CHARS_PER_LINE = 42
MAX_CHARS_LAST_WORD_STRETCH = 50  # last word may stretch a line to ~50
MIN_ON_SCREEN_S = 0.9      # shortest time a caption stays on screen
TAIL_S = 0.25              # caption ends 0.25 s after the last word
MIN_TYPE_FRACTION = 0.03   # type >= 3% of frame height
SUBTITLE_MIN_PX = 56       # subtitles >= 56 px at 1080p height
SUBTITLE_MIN_FRACTION = 0.052  # ... >= 5.2% of 1080p frame height
KARAOKE_MIN_PX = 56        # karaoke words 56-80 px (at 1080x1920)
KARAOKE_MAX_PX = 80
KARAOKE_STROKE_MIN_PX = 2  # 2-6 px solid outline
KARAOKE_STROKE_MAX_PX = 6
KARAOKE_HIGHLIGHT = "#FFE45E"  # active-word accent colour
KEYWORD_POP_MAX_PER_FILM = 3   # keyword-pop highlight, max 3 per film
SAFE_BOX_W = 900.0         # 9:16 universal safe centre (1080x1920 ref)
SAFE_BOX_H = 1400.0
CAPTION_BAND_9_16_TOP = 0.55    # 9:16 captions live at 55-70% height
CAPTION_BAND_9_16_BOTTOM = 0.70
# Per-word pop spring (caption-animation): damping 12, mass 0.6,
# stiffness 200, scale 0.6 -> 1 with overshoot.
POP_DAMPING = 12.0
POP_MASS = 0.6
POP_STIFFNESS = 200.0
POP_START_SCALE = 0.6
KARAOKE_MAX_WORDS_PER_PAGE = 4  # 1-4 word pages
KARAOKE_PAGE_GAP_S = 0.5        # new page at a gap >= 0.5 s
# ASS karaoke export (karaoke-video-maker model, MIT — model +
# numbers only). Timing is integer ms internally; centiseconds
# exist only at serialization. A cumulative timestamp rounds to at
# most 5 ms away from its ms value, so 5 ms is the drift bound.
ASS_CS_PER_S = 100              # centiseconds per second in ASS time
ASS_MAX_DRIFT_MS = 5            # rounding bound for one cs boundary
KARAOKE_SOURCES = ("manual", "whisper", "ass", "lrc", "auto")
ASS_STYLE_FONT = "Amiri"        # default karaoke font (Arabic-capable)
ASS_STYLE_FONT_PX = 64          # default karaoke size at 1080x1920
# Live-lyrics scroll (motionboard lyrics-animation recipe, MIT —
# model + numbers only, at the 1080x1920 reference frame). The source
# pins the integer-distance values; the Pen interpolates linearly
# between them while a line slides (see live_lyrics_frame).
LYRICS_SCROLL_STEP_S = 1.2        # one line per beat
LYRICS_SCROLL_FIRST_STEP_S = 1.6  # first advance at 1.6 s
LYRICS_SCROLL_TRANSITION_S = 0.5  # power3.inOut slide
LYRICS_SCROLL_TRAVEL_PX = 150.0   # line pitch / travel per step
LYRICS_SCROLL_ACTIVE_Y_PX = 540.0  # active line pinned here
LYRICS_SCROLL_INACTIVE_SCALE = 0.88
# Inactive-line opacity by distance from the active line (1..5+).
LYRICS_SCROLL_INACTIVE_OPACITIES = (0.35, 0.22, 0.12, 0.07, 0.04)
LYRICS_SCROLL_BLUR_MIN_PX = 1.6   # blur at distance 1
LYRICS_SCROLL_BLUR_MAX_PX = 6.0   # blur at distance 5+
LYRICS_WORD_FADE_DELAY_S = 0.34  # words start fading this long
LYRICS_WORD_FADE_S = 0.22        # ... after their line's step, over
LYRICS_WORD_FADE_FROM = 0.45     # 45% -> 100%, power1.out (linear)
LYRICS_BEAT_PULSE_S = 1.2        # beat pulse, same grid as the steps
LYRICS_HEART_COUNT = 18          # hearts in the burst
LYRICS_HEART_MIN_PX = 36
LYRICS_HEART_MAX_PX = 66
LYRICS_HEART_T_S = 5.05          # burst time (source)
LYRICS_HEART_BURST_S = 1.2       # burst hold — Pen choice: one beat
LYRICS_ACCENT = "#ff5b79"        # coral accent
# Kashida justification (textsynth Kashida model, MIT — model +
# numbers only; khatt kashida-justify rule). The Pen's reading of
# the source numbers: frequency caps how many tatweels may stack at
# one join; contrast bounds how uneven the stretch may be (longest
# single-join run vs the mean run); dot_shift is the merged-form
# shift — a bare tatweel draws the bar but does NOT move the dots,
# so justified text must be rendered shaped (RAQM), never as raw
# glyphs. Kashida is applied LAST, after wrapping (the source's
# orthographic_variation step strips tatweels, so re-justifying a
# line always starts from tatweel-free text).
KASHIDA_FREQUENCY = 6       # max tatweels at any one join
KASHIDA_CONTRAST = 0.8      # longest run <= (1 + contrast) * mean run
KASHIDA_DOT_SHIFT = 0.5     # merged-form dot shift; needs shaped render
# One tatweel's advance, measured 2026-12-08 on Amiri Bold + RAQM
# at 100 px em: 18.5 px per tatweel (word "الدنيا" 151.7 -> 188.8
# with two tatweels; "بنعيشا" 182.2 -> 237.9 with three).
KASHIDA_ADVANCE_EM = 0.185


# ------------------------------------------------------------------ wrap
def wrap_caption(text, max_chars=MAX_CHARS_PER_LINE):
    """Wrap caption text into lines of at most ``max_chars`` characters.

    Words are never split. A sentence's last word may stretch its
    line to ~50 characters rather than sit alone on a line of its own.
    Returns a list of lines.
    """
    words = str(text).split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for word in words[1:]:
        if len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    # Last-word rule: a lone final word joins the previous line when
    # the stretched line stays within ~50 characters.
    if (len(lines) >= 2 and len(lines[-1].split()) == 1
            and len(lines[-2]) + 1 + len(lines[-1])
            <= MAX_CHARS_LAST_WORD_STRETCH):
        lines[-2] = lines[-2] + " " + lines[-1]
        lines.pop()
    return lines


# -------------------------------------------------------------- cleaning
# A token with one character repeated 3+ times is a drawn-out filler
# ("uuum", "hããã", "ééé") — dropped. Plain "um" is NOT dropped: in
# Portuguese it is the article "a".
_REPEAT_RE = re.compile(r"(.)\1{2,}")
_FILLER_TOKENS = {"uh", "er", "hmm", "umm", "uhh", "erm", "huh"}
_STUTTER_RE = re.compile(r"\b([A-Za-z\u0600-\u06FF]+)-"
                         r"([A-Za-z\u0600-\u06FF]+)\b")
_CORRECTION_RE = re.compile(r"\b(a|an|the), (a|an|the)\b",
                            flags=re.IGNORECASE)


def clean_caption(text):
    """Clean a caption: clean, not verbatim.

    - stutters ``"pro-product"`` -> ``"product"``, ``"da-da"`` -> ``"da"``
    - cut-off words ``"es--"``, ``"A--"`` -> gone
    - drawn-out fillers ``"uuum"``, ``"hããã"`` -> gone
    - self-corrections ``"get a, an appointment"`` -> ``"get an appointment"``
    - double punctuation ``",,"`` -> ``","``
    Grammar is fixed, voice is kept; expressions and swear words stay.
    """
    out = []
    for token in str(text).split():
        # Cut-off word: ends in -- / —.
        if token.endswith(("--", "—")) or re.search(r"--$", token):
            continue
        # Split off trailing punctuation so "da-da," still stutters.
        m = re.match(r"^(\S+?)([,.!?;:]+)$", token)
        core, punct = (m.group(1), m.group(2)) if m else (token, "")
        if core in _FILLER_TOKENS or _REPEAT_RE.search(core):
            continue
        # Stutter: "pro-product" -> "product" (second part starts with
        # the first, or is identical to it).
        m = _STUTTER_RE.fullmatch(core)
        if m and (m.group(2).startswith(m.group(1))
                  or m.group(2) == m.group(1)):
            core = m.group(2)
        out.append(core + punct)
    text = " ".join(out)
    # Self-correction: "a, an X" -> "an X" (keep the second article).
    text = _CORRECTION_RE.sub(lambda m: m.group(2), text)
    text = text.replace(",,", ",")
    return re.sub(r"\s+", " ", text).strip()


def plain_subtitle(text):
    """Plain subtitles: no punctuation at all.

    Half-width dots between digits/model numbers are excepted
    (``"3.5"``, ``"v2.0"`` keep their dot). Hyphens/dashes become
    spaces so words never glue together.
    """
    text = str(text)
    text = re.sub(r"(?<!\d)\.(?!\d)", "", text)  # dots not between digits
    text = re.sub(r"[,!?;:'\"()\[\]{}]", "", text)
    text = re.sub(r"[-–—]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


# --------------------------------------------------------------- karaoke
def page_words(word_times, max_words=KARAOKE_MAX_WORDS_PER_PAGE,
               max_gap_s=KARAOKE_PAGE_GAP_S):
    """Page word timings into 1-4 word pages.

    ``word_times`` is ``[(word, start_s, end_s), ...]`` in time order.
    A new page starts after ``max_words`` words or a gap >=
    ``max_gap_s`` between words. Returns a list of pages (each a list
    of ``(word, start, end)`` tuples).
    """
    pages = []
    cur = []
    prev_end = None
    for item in word_times:
        word, start, end = item[0], float(item[1]), float(item[2])
        if cur and (len(cur) >= max_words
                    or (prev_end is not None
                        and start - prev_end >= max_gap_s)):
            pages.append(cur)
            cur = []
        cur.append((word, start, end))
        prev_end = end
    if cur:
        pages.append(cur)
    return pages


def detect_even_split(word_times, tolerance_s=0.001):
    """Even-split fakery detector: True when every word has the same
    duration (to ``tolerance_s``) while the words differ in length.

    Word-level timing must come from the transcript; an even split
    drifts visibly. Returns False for a single word or empty input.
    """
    if len(word_times) < 2:
        return False
    durations = [float(w[2]) - float(w[1]) for w in word_times]
    words = [str(w[0]) for w in word_times]
    if len(set(words)) < 2:
        return False
    first = durations[0]
    return all(abs(d - first) <= tolerance_s for d in durations)


def check_karaoke_timing(word_times):
    """Validate word-level karaoke timings; returns violation strings.

    Flags even-split fakery, overlapping words, and zero-length words.
    """
    violations = []
    if detect_even_split(word_times):
        violations.append(
            "even-split karaoke: all words share one duration — "
            "re-transcribe for real word timings, never fake them")
    prev_end = None
    for word, start, end in word_times:
        start, end = float(start), float(end)
        if end <= start:
            violations.append(f"word {word!r} has zero/negative duration")
        if prev_end is not None and start < prev_end:
            violations.append(
                f"word {word!r} starts at {start}s before the previous "
                f"word ends at {prev_end}s")
        prev_end = end if prev_end is None else max(prev_end, end)
    return violations


def pop_scale(elapsed_s, duration_s=0.35):
    """Per-word pop spring: scale 0.6 -> 1 with overshoot.

    Closed-form underdamped spring (stiffness 200, damping 12,
    mass 0.6): 0.6 at t=0, overshoots past 1.0, settles at 1.0.
    ``duration_s`` is the pop length; after it the scale is 1.0.
    """
    t = float(elapsed_s)
    if t <= 0:
        return POP_START_SCALE
    if t >= duration_s:
        return 1.0
    w0 = math.sqrt(POP_STIFFNESS / POP_MASS)
    zeta = POP_DAMPING / (2.0 * math.sqrt(POP_STIFFNESS * POP_MASS))
    wd = w0 * math.sqrt(1.0 - zeta * zeta)
    decay = math.exp(-zeta * w0 * t)
    s = 1.0 - decay * (math.cos(wd * t)
                       + (zeta / math.sqrt(1.0 - zeta * zeta))
                       * math.sin(wd * t))
    return round(POP_START_SCALE + (1.0 - POP_START_SCALE) * s, 4)


def karaoke_frame(word_times, t):
    """The active karaoke word at time ``t``: ``{word, index, scale}``,
    or None when no word is active. The active word pops (scale from
    :func:`pop_scale`) and takes the ``#FFE45E`` highlight."""
    for i, (word, start, end) in enumerate(word_times):
        if float(start) <= float(t) < float(end):
            return {"word": word, "index": i,
                    "scale": pop_scale(float(t) - float(start)),
                    "highlight": KARAOKE_HIGHLIGHT}
    return None


# ------------------------------------------- ASS karaoke export (triples)
def karaoke_triples(word_times, sources=None, locked=None):
    """Build (value, source, locked) triples for word timings.

    ``word_times`` is ``[(word, start_s, end_s), ...]`` in time
    order. Each triple is a dict ``{word, start_ms, end_ms, source,
    locked, key}``; timing is integer ms internally (seconds are
    rounded once, on entry, never again). ``sources`` maps a word
    index (or word) to one of ``KARAOKE_SOURCES`` (default
    ``"auto"``); ``locked`` is a set of indices (or words) the user
    pinned by hand. The lock key is content — ``"word@start_ms"`` —
    never a position, so re-paging never moves a lock onto another
    word. Raises ValueError on an unknown source or a bad interval.
    """
    sources = sources or {}
    locked = locked or set()
    triples = []
    for i, (word, start, end) in enumerate(word_times):
        start_ms = int(round(float(start) * 1000))
        end_ms = int(round(float(end) * 1000))
        if end_ms <= start_ms:
            raise ValueError(
                f"word {word!r} has zero/negative duration "
                f"({start_ms}..{end_ms} ms)")
        if i in sources:
            source = sources[i]
        elif word in sources:
            source = sources[word]
        else:
            source = "auto"
        if source not in KARAOKE_SOURCES:
            raise ValueError(f"unknown karaoke source {source!r}")
        is_locked = i in locked or word in locked
        triples.append({
            "word": str(word), "start_ms": start_ms, "end_ms": end_ms,
            "source": source, "locked": bool(is_locked),
            "key": f"{word}@{start_ms}",
        })
    return triples


def ass_time_cs(ms):
    """Format integer ms as an ASS timestamp ``H:MM:SS.cc``.

    Rounds the CUMULATIVE timestamp to centiseconds (round-half-up),
    never a duration: a word's ``\\k`` length is the difference of
    two cumulative boundaries, so per-word rounding error never
    accumulates down a line.
    """
    cs = (int(ms) + 5) // 10
    hours, rem = divmod(cs, 3600 * ASS_CS_PER_S)
    minutes, rem = divmod(rem, 60 * ASS_CS_PER_S)
    seconds, centis = divmod(rem, ASS_CS_PER_S)
    return f"{hours}:{minutes:02d}:{seconds:02d}.{centis:02d}"


def _cs(ms):
    """Integer ms -> cumulative centiseconds (round-half-up)."""
    return (int(ms) + 5) // 10


def ass_karaoke_line(triples, style="Default"):
    """One ASS Dialogue event for one page of triples.

    The line starts at the first word and ends at the last word;
    gaps between words stay gaps (no ``\\k`` covers silence — the
    sweep runs only while somebody sings). Each word's ``\\k`` is
    the difference of its cumulative cs boundaries, so the ``\\k``
    values sum exactly to the line's cs length when there is no gap.
    Returns the full ``Dialogue: ...`` line (no trailing newline).
    """
    if not triples:
        raise ValueError("ass_karaoke_line needs at least one triple")
    parts = []
    for triple in triples:
        k = _cs(triple["end_ms"]) - _cs(triple["start_ms"])
        parts.append("{\\k%d}%s" % (k, triple["word"]))
    text = " ".join(parts)
    return ("Dialogue: 0,%s,%s,%s,,0,0,0,,%s"
            % (ass_time_cs(triples[0]["start_ms"]),
               ass_time_cs(triples[-1]["end_ms"]),
               style, text))


def ass_karaoke_export(triples, title="Living Pen karaoke",
                       style_name="Default", font=ASS_STYLE_FONT,
                       font_px=ASS_STYLE_FONT_PX):
    """Generate a whole .ass file (one-way) from karaoke triples.

    The triples are the ONLY source of truth: this text is written
    fresh on every export and is never parsed back for editing (a
    check may read it, :func:`ass_export_check`). Pages come from
    :func:`page_words` (max 4 words, new page at a >= 0.5 s gap).
    Returns a dict with ``ass_text``, ``dialogue_count``,
    ``word_count``, ``max_drift_ms`` (worst |cs*10 - ms| over all
    word boundaries, bounded by ``ASS_MAX_DRIFT_MS``) and ``pages``.
    """
    if not triples:
        raise ValueError("ass_karaoke_export needs at least one triple")
    word_times = [(t["word"], t["start_ms"] / 1000.0,
                   t["end_ms"] / 1000.0) for t in triples]
    pages = page_words(word_times)
    by_key = {}
    for triple in triples:
        by_key.setdefault((triple["word"], triple["start_ms"]), triple)
    lines = []
    for page in pages:
        page_triples = [by_key[(w, int(round(s * 1000)))]
                        for (w, s, _e) in page]
        lines.append(ass_karaoke_line(page_triples, style=style_name))
    max_drift = 0
    for triple in triples:
        for ms in (triple["start_ms"], triple["end_ms"]):
            max_drift = max(max_drift, abs(_cs(ms) * 10 - ms))
    header = (
        "[Script Info]\n"
        "; Generated one-way by the Living Pen from karaoke triples.\n"
        "; Never parsed back: the triples are the source of truth.\n"
        f"Title: {title}\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "WrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, "
        "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding\n"
        f"Style: {style_name},{font},{font_px},&H00FFFFFF,&H00FFE45E,"
        "&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,40,40,120,1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
        "MarginV, Effect, Text\n"
    )
    return {
        "ass_text": header + "\n".join(lines) + "\n",
        "dialogue_count": len(lines),
        "word_count": len(triples),
        "max_drift_ms": max_drift,
        "pages": len(pages),
    }


def apply_karaoke_update(triples, updates):
    """Re-run an automatic step over locked triples.

    ``updates`` is a list of ``{key, start_ms, end_ms, source}``
    dicts (keys are the content keys from :func:`karaoke_triples`).
    Only ``locked == False`` triples take the new values; locked
    ones keep theirs and are reported in ``skipped_locked``. A
    locked triple whose key is absent from the updates is an
    orphaned lock: it is reported in ``orphaned_locks`` and kept
    as-is, never silently dropped. Returns
    ``(new_triples, skipped_locked, orphaned_locks)``; the input
    list is not mutated.
    """
    by_key = {u["key"]: u for u in updates}
    new_triples = []
    skipped_locked = []
    orphaned_locks = []
    for triple in triples:
        if triple["locked"]:
            if triple["key"] not in by_key:
                orphaned_locks.append(triple["key"])
            else:
                skipped_locked.append(triple["key"])
            new_triples.append(dict(triple))
            continue
        update = by_key.get(triple["key"])
        if update is None:
            new_triples.append(dict(triple))
            continue
        start_ms = int(update["start_ms"])
        end_ms = int(update["end_ms"])
        if end_ms <= start_ms:
            raise ValueError(
                f"update for {triple['key']} has zero/negative duration")
        new_triples.append({
            "word": triple["word"], "start_ms": start_ms,
            "end_ms": end_ms,
            "source": update.get("source", triple["source"]),
            "locked": False,
            "key": f"{triple['word']}@{start_ms}",
        })
    return new_triples, skipped_locked, orphaned_locks


def ass_export_check(export, triples=None):
    """Validate a generated ASS export; returns violation strings.

    Check-only: reading the text back here never feeds an edit —
    the triples stay the source of truth. Flags dialogue events
    out of order or overlapping, a line whose ``\\k`` values exceed
    its cs length, empty dialogue text, and (when ``triples`` are
    given) ``(k, word)`` pairs that differ from the triples or a
    boundary drift over ``ASS_MAX_DRIFT_MS``.
    """
    violations = []
    text = export["ass_text"] if isinstance(export, dict) else str(export)
    dialogues = []
    for raw in text.splitlines():
        if not raw.startswith("Dialogue:"):
            continue
        fields = raw[len("Dialogue:"):].split(",", 9)
        if len(fields) < 10:
            violations.append(f"malformed Dialogue line: {raw!r}")
            continue
        start, end, body = fields[1].strip(), fields[2].strip(), fields[9]
        dialogues.append((start, end, body))
        if not body.strip():
            violations.append(f"empty Dialogue text at {start}")
    if not dialogues:
        violations.append("export has no Dialogue events")
        return violations

    def _to_cs(stamp):
        try:
            hours, minutes, rest = stamp.split(":")
            seconds, centis = rest.split(".")
            return ((int(hours) * 60 + int(minutes)) * 60
                    + int(seconds)) * 100 + int(centis)
        except ValueError:
            return None

    prev_end_cs = None
    for start, end, body in dialogues:
        start_cs, end_cs = _to_cs(start), _to_cs(end)
        if start_cs is None or end_cs is None:
            violations.append(f"unparsable Dialogue times: {start}..{end}")
            continue
        if end_cs <= start_cs:
            violations.append(
                f"Dialogue {start}..{end} has zero/negative length")
        if prev_end_cs is not None and start_cs < prev_end_cs:
            violations.append(
                f"Dialogue at {start} overlaps the previous event")
        prev_end_cs = end_cs if prev_end_cs is None \
            else max(prev_end_cs, end_cs)
        pairs = [(int(k), w.strip()) for k, w in
                 re.findall(r"\{\\k(\d+)\}([^{]*)", body)]
        if not pairs:
            violations.append(f"Dialogue at {start} has no \\k timing")
        elif sum(k for k, _w in pairs) > end_cs - start_cs:
            violations.append(
                f"Dialogue at {start}: \\k sum "
                f"{sum(k for k, _w in pairs)} cs exceeds line length "
                f"{end_cs - start_cs} cs")
    if triples is not None:
        expected = [(_cs(t["end_ms"]) - _cs(t["start_ms"]), t["word"])
                    for t in triples]
        seen = []
        for _start, _end, body in dialogues:
            seen.extend((int(k), w.strip()) for k, w in
                        re.findall(r"\{\\k(\d+)\}([^{]*)", body))
        if seen != expected:
            violations.append(
                f"export (k, word) pairs {seen} != triples {expected}")
        for triple in triples:
            for ms in (triple["start_ms"], triple["end_ms"]):
                if abs(_cs(ms) * 10 - ms) > ASS_MAX_DRIFT_MS:
                    violations.append(
                        f"word {triple['word']!r} drifts "
                        f"{abs(_cs(ms) * 10 - ms)} ms > "
                        f"{ASS_MAX_DRIFT_MS} ms at {ms} ms")
    return violations


# --------------------------------------------------- live-lyrics scroll
def _heart_size(i):
    """Deterministic heart size in [36, 66] px (golden-ratio spread,
    no random state — the same index always draws the same heart)."""
    frac = (i * 0.618033988749895) % 1.0
    return round(LYRICS_HEART_MIN_PX
                 + (LYRICS_HEART_MAX_PX - LYRICS_HEART_MIN_PX) * frac, 1)


def live_lyrics_plan(lines, step_times=None, frame_width=1080,
                     frame_height=1920):
    """Build a live-lyrics scroll plan (motionboard recipe numbers).

    ``lines`` is the lyric lines in order (whole words, never split —
    Arabic included). Each step advances the active line by one:
    by default the first step is at 1.6 s and steps follow every
    1.2 s, so ``len(step_times) == len(lines) - 1``. The active line
    is pinned at y=540 px (at 1080x1920) and lines sit 150 px apart;
    all vertical px values scale with ``frame_height / 1920``.
    The plan holds the last line for one beat, so ``duration_s`` is
    the last step + 1.2 s. Beats coincide with steps (same 1.2 s
    grid). Raises ValueError on fewer than 2 lines, a step-count
    mismatch, or non-increasing step times.
    """
    lines = [str(x) for x in lines]
    if len(lines) < 2:
        raise ValueError("live-lyrics scroll needs at least 2 lines")
    if step_times is None:
        step_times = [round(LYRICS_SCROLL_FIRST_STEP_S
                            + i * LYRICS_SCROLL_STEP_S, 3)
                      for i in range(len(lines) - 1)]
    step_times = [round(float(t), 3) for t in step_times]
    if len(step_times) != len(lines) - 1:
        raise ValueError(
            f"{len(step_times)} step times for {len(lines)} lines — "
            "need one step per line after the first")
    if any(b <= a for a, b in zip(step_times, step_times[1:])):
        raise ValueError("step times must be strictly increasing")
    sy = float(frame_height) / 1920.0
    return {
        "lines": lines,
        "step_times": step_times,
        "duration_s": round(step_times[-1] + LYRICS_SCROLL_STEP_S, 3),
        "frame_width": float(frame_width),
        "frame_height": float(frame_height),
        "scale": sy,
        "step_s": LYRICS_SCROLL_STEP_S,
        "transition_s": LYRICS_SCROLL_TRANSITION_S,
        "travel_px": LYRICS_SCROLL_TRAVEL_PX * sy,
        "active_y_px": LYRICS_SCROLL_ACTIVE_Y_PX * sy,
        "beat_times": list(step_times),
        "beat_pulse_s": LYRICS_BEAT_PULSE_S,
        "hearts": {"count": LYRICS_HEART_COUNT,
                   "at_s": LYRICS_HEART_T_S,
                   "burst_s": LYRICS_HEART_BURST_S,
                   "sizes_px": [_heart_size(i)
                                for i in range(LYRICS_HEART_COUNT)],
                   "accent": LYRICS_ACCENT},
    }


def _scroll_opacity(dist):
    """Inactive-line opacity at float distance ``dist`` from the
    active line: 1.0 at 0, the recipe buckets 35/22/12/7/4% at
    distances 1..5, interpolated while sliding, 4% beyond 5."""
    pts = [(0.0, 1.0)] + [(float(i + 1), op) for i, op
                          in enumerate(LYRICS_SCROLL_INACTIVE_OPACITIES)]
    if dist <= 0.0:
        return 1.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if dist <= x1:
            return y0 + (y1 - y0) * (dist - x0) / (x1 - x0)
    return LYRICS_SCROLL_INACTIVE_OPACITIES[-1]


def _scroll_blur(dist, scale):
    """Blur px at float distance ``dist``: 0 on the active line,
    1.6 px at distance 1 rising linearly to 6 px at distance 5+."""
    if dist <= 0.0:
        return 0.0
    d = min(dist, 5.0)
    return (LYRICS_SCROLL_BLUR_MIN_PX
            + (LYRICS_SCROLL_BLUR_MAX_PX - LYRICS_SCROLL_BLUR_MIN_PX)
            * (d - 1.0) / 4.0) * scale


def _word_fade_factor(plan, line_index, t):
    """Word-brightness factor for one line: its words sit at 45%
    until 0.34 s after the line's own step, then ramp linearly to
    100% over 0.22 s (power1.out). Line 0 activates at t=0."""
    step = 0.0 if line_index == 0 else plan["step_times"][line_index - 1]
    start = step + LYRICS_WORD_FADE_DELAY_S
    if t < start:
        return LYRICS_WORD_FADE_FROM
    if t >= start + LYRICS_WORD_FADE_S:
        return 1.0
    return (LYRICS_WORD_FADE_FROM
            + (1.0 - LYRICS_WORD_FADE_FROM)
            * (t - start) / LYRICS_WORD_FADE_S)


def live_lyrics_frame(plan, t):
    """Per-line render state of the scroll at time ``t``.

    Returns ``{t, active_index, beat_phase, hearts_visible, hearts,
    rows}`` where each row is ``{index, text, y, scale, opacity,
    blur_px, words: [{word, opacity}]}``. ``y`` is the line's centre
    in frame px; the active line sits at ``active_y_px`` (540 px at
    1080x1920) and the stack slides 150 px per step over 0.5 s with
    power3.inOut. ``beat_phase`` is 0..1 inside the 1.2 s beat grid
    (0 exactly on a step/beat). ``hearts`` lists the 18 deterministic
    heart sizes while the burst at 5.05 s is visible, else ``[]``.
    """
    t = float(t)
    steps = plan["step_times"]
    active = sum(1 for s in steps if s <= t)
    # Float slide position: k -> k+1 eased over the 0.5 s transition.
    pos = float(active)
    for k, s in enumerate(steps):
        if s <= t < s + LYRICS_SCROLL_TRANSITION_S:
            pos = k + ease_in_out_cubic(
                (t - s) / LYRICS_SCROLL_TRANSITION_S)
            break
        if t < s:
            break
    first = steps[0]
    beat_phase = ((t - first) % LYRICS_BEAT_PULSE_S) / LYRICS_BEAT_PULSE_S
    beat_phase = round(beat_phase, 4)
    if beat_phase >= 1.0:  # float noise at an exact beat (e.g. t=2.8)
        beat_phase = 0.0
    hearts = plan.get("hearts") or {}
    at_s = float(hearts.get("at_s", LYRICS_HEART_T_S))
    burst_s = float(hearts.get("burst_s", LYRICS_HEART_BURST_S))
    hearts_visible = at_s <= t < at_s + burst_s
    sy = float(plan.get("scale", 1.0))
    active_y = float(plan.get("active_y_px",
                             LYRICS_SCROLL_ACTIVE_Y_PX * sy))
    travel = float(plan.get("travel_px", LYRICS_SCROLL_TRAVEL_PX * sy))
    rows = []
    for i, line in enumerate(plan["lines"]):
        dist = abs(i - pos)
        opacity = _scroll_opacity(dist)
        factor = _word_fade_factor(plan, i, t)
        rows.append({
            "index": i,
            "text": line,
            "y": active_y + (i - pos) * travel,
            "scale": 1.0 - (1.0 - LYRICS_SCROLL_INACTIVE_SCALE)
                     * min(1.0, dist),
            "opacity": round(opacity, 4),
            "blur_px": round(_scroll_blur(dist, sy), 2),
            "words": [{"word": w,
                       "opacity": round(opacity * factor, 4)}
                      for w in line.split()],
        })
    return {"t": t, "active_index": active, "beat_phase": beat_phase,
            "hearts_visible": hearts_visible,
            "hearts": list(hearts.get("sizes_px", []))
                      if hearts_visible else [],
            "rows": rows}


def live_lyrics_check(plan, frame_width=1080, frame_height=1920):
    """Validate a live-lyrics scroll plan; returns violation strings.

    Checks: one step per line after the first; steps strictly
    increasing with gaps >= the 0.5 s transition (slides never
    overlap); each line's word fade (step + 0.34 s + 0.22 s) finishes
    before the next step; after every transition settles, the new
    active line sits exactly at y=540 px at full opacity; opacity
    falls and blur rises with distance from the active line; the
    heart burst is 18 hearts sized 36-66 px; the plan holds the last
    line a full beat; no line exceeds the 42-character maximum.
    """
    violations = []
    lines = [str(x) for x in plan.get("lines", [])]
    steps = [float(t) for t in plan.get("step_times", [])]
    if len(lines) < 2:
        return ["live-lyrics scroll needs at least 2 lines"]
    if len(steps) != len(lines) - 1:
        violations.append(
            f"{len(steps)} step times for {len(lines)} lines — need "
            "one step per line after the first")
        return violations
    if any(b <= a for a, b in zip(steps, steps[1:])):
        violations.append("step times must be strictly increasing")
        return violations
    sy = float(frame_height) / 1920.0
    active_y = LYRICS_SCROLL_ACTIVE_Y_PX * sy
    for a, b in zip(steps, steps[1:]):
        if b - a < LYRICS_SCROLL_TRANSITION_S - 1e-9:
            violations.append(
                f"steps at {a}s and {b}s are {b - a:.2f}s apart, under "
                f"the {LYRICS_SCROLL_TRANSITION_S}s transition — slides "
                "overlap")
    for k, s in enumerate(steps):
        nxt = steps[k + 1] if k + 1 < len(steps) else s + LYRICS_SCROLL_STEP_S
        fade_end = s + LYRICS_WORD_FADE_DELAY_S + LYRICS_WORD_FADE_S
        if fade_end > nxt + 1e-9:
            violations.append(
                f"word fade after the step at {s}s ends at {fade_end:.2f}s, "
                f"past the next step at {nxt}s")
        settled = live_lyrics_frame(plan, s + LYRICS_SCROLL_TRANSITION_S)
        row = settled["rows"][k + 1]
        if abs(row["y"] - active_y) > 0.5:
            violations.append(
                f"after the step at {s}s the active line sits at "
                f"y={row['y']:.1f}px, not y={active_y:.0f}px")
        if abs(row["opacity"] - 1.0) > 1e-9:
            violations.append(
                f"after the step at {s}s the active line opacity is "
                f"{row['opacity']}, not 1.0")
    # Fade with distance, at a settled moment.
    settled = live_lyrics_frame(plan, steps[0] + LYRICS_SCROLL_TRANSITION_S)
    rows = settled["rows"]
    act = settled["active_index"]
    opac = [r["opacity"] for r in rows]
    for side in (range(act - 1, -1, -1), range(act + 1, len(rows))):
        prev = 1.0
        for j in side:
            if opac[j] > prev + 1e-9:
                violations.append(
                    "inactive opacity rises with distance from the "
                    f"active line (line {j}: {opac[j]})")
                break
            prev = opac[j]
    blurs = [r["blur_px"] for r in rows]
    for side in (range(act - 1, -1, -1), range(act + 1, len(rows))):
        prev = 0.0
        for j in side:
            if blurs[j] < prev - 1e-9:
                violations.append(
                    "inactive blur falls with distance from the active "
                    f"line")
                break
            prev = blurs[j]
    hearts = plan.get("hearts", {})
    if hearts.get("count", 0) != LYRICS_HEART_COUNT:
        violations.append(
            f"heart burst has {hearts.get('count')} hearts, need "
            f"{LYRICS_HEART_COUNT}")
    for size in hearts.get("sizes_px", []):
        if not (LYRICS_HEART_MIN_PX <= size <= LYRICS_HEART_MAX_PX):
            violations.append(f"heart size {size}px outside 36-66px")
            break
    duration = float(plan.get("duration_s", 0.0))
    if duration < steps[-1] + LYRICS_SCROLL_STEP_S - 1e-9:
        violations.append(
            f"plan ends at {duration:.2f}s, before the last line's full "
            f"beat ({steps[-1] + LYRICS_SCROLL_STEP_S:.2f}s)")
    for i, line in enumerate(lines):
        if len(line) > MAX_CHARS_PER_LINE:
            violations.append(
                f"line {i} is {len(line)} chars, over the "
                f"{MAX_CHARS_PER_LINE}-char maximum")
    return violations


# ------------------------------------------------------------------ sizes
def min_type_px(frame_height):
    """Minimum readable type: >= 3% of frame height (in px)."""
    return MIN_TYPE_FRACTION * float(frame_height)


def subtitle_min_px(frame_height):
    """Subtitle minimum: >= 56 px, i.e. >= 5.2% of 1080p height,
    scaled to the frame height."""
    return max(SUBTITLE_MIN_PX,
               SUBTITLE_MIN_FRACTION * float(frame_height))


def caption_safe_box(width, height):
    """The 9:16 universal safe box (900x1400 at 1080x1920), scaled.

    Returns ``(x, y, w, h)`` in frame pixels, centred. At 1080x1920
    this is x=90, y=260, w=900, h=1400.

    Single source of truth for the safe box: :mod:`film_check`
    re-exports this function (and ``SAFE_BOX_W``/``SAFE_BOX_H``)
    instead of defining its own copy (audit 2026-12-07).
    """
    sx = float(width) / 1080.0
    sy = float(height) / 1920.0
    w = SAFE_BOX_W * sx
    h = SAFE_BOX_H * sy
    return ((float(width) - w) / 2.0, (float(height) - h) / 2.0, w, h)


def caption_band_9_16(frame_height):
    """9:16 caption band: 55-70% of frame height. Returns ``(y_top,
    y_bottom)`` in frame pixels."""
    return (CAPTION_BAND_9_16_TOP * float(frame_height),
            CAPTION_BAND_9_16_BOTTOM * float(frame_height))


def read_time_s(word_count):
    """Read time: ``max(1.5, words x 0.35 + 0.5)`` seconds."""
    return max(1.5, float(word_count) * 0.35 + 0.5)


# -------------------------------------------------------------- validation
def validate_caption(caption, frame_width=1080, frame_height=1920):
    """Validate one caption ``{text, start_s, end_s, ...}``.

    Optional keys: ``font_size_px``, ``last_word_end_s`` (the last
    word's end — the caption must end >= 0.25 s after it), ``x``/``y``/
    ``w``/``h`` (box — must sit inside the 9:16 safe box),
    ``keyword_pop`` (bool). Returns a list of violation strings.
    """
    violations = []
    text = str(caption.get("text", ""))
    for line in text.split("\n"):
        if len(line) > MAX_CHARS_PER_LINE:
            violations.append(
                f"line of {len(line)} chars exceeds the "
                f"{MAX_CHARS_PER_LINE}-char maximum: {line[:30]!r}...")
    start = float(caption.get("start_s", 0.0))
    end = float(caption.get("end_s", 0.0))
    if end - start < MIN_ON_SCREEN_S:
        violations.append(
            f"caption on screen {end - start:.2f}s, under the "
            f"{MIN_ON_SCREEN_S}s minimum")
    last_word_end = caption.get("last_word_end_s")
    if last_word_end is not None and end < float(last_word_end) + TAIL_S:
        violations.append(
            f"caption ends {end:.2f}s, under last-word end "
            f"{float(last_word_end):.2f}s + {TAIL_S}s tail")
    font_size = caption.get("font_size_px")
    if font_size is not None and float(font_size) < min_type_px(frame_height):
        violations.append(
            f"type {font_size}px is under 3% of frame height "
            f"({min_type_px(frame_height):.1f}px)")
    if all(k in caption for k in ("x", "y", "w", "h")):
        bx, by, bw, bh = caption_safe_box(frame_width, frame_height)
        x, y, w, h = (float(caption[k]) for k in ("x", "y", "w", "h"))
        if (x < bx or y < by or x + w > bx + bw or y + h > by + bh):
            violations.append(
                "caption box leaves the 9:16 safe box "
                f"({bx:.0f},{by:.0f} {bw:.0f}x{bh:.0f})")
    return violations


def check_film_captions(captions, frame_width=1080, frame_height=1920):
    """Validate a film's captions; returns ``{violations, keyword_pops}``.

    Per-caption violations from :func:`validate_caption`, plus the
    film-level rule: keyword-pop highlight at most 3 times per film.
    """
    violations = []
    pops = 0
    for caption in captions:
        violations.extend(validate_caption(caption, frame_width,
                                           frame_height))
        if caption.get("keyword_pop"):
            pops += 1
    if pops > KEYWORD_POP_MAX_PER_FILM:
        violations.append(
            f"keyword-pop used {pops} times, over the "
            f"{KEYWORD_POP_MAX_PER_FILM}-per-film maximum")
    return {"violations": violations, "keyword_pops": pops}


def kinetic_phrase_check(phrases, enter_s=0.25, exit_s=0.15):
    """Check kinetic-type phrases (words themselves are the picture).

    Each phrase is a dict with text/start_s/end_s and optional
    hero_words (list of indices). Rules, from scratch: 1-4 words and
    at most 3 lines on screen at once; exactly one hero word; the
    readable hold (duration minus entrance and exit) is at least
    max(0.35s, 0.3s per word); a single-word label stays >= 0.8s in
    total; phrases do not overlap. Returns a list of violations.
    """
    violations = []
    prev_end = None
    for i, ph in enumerate(phrases):
        text = str(ph.get("text", ""))
        words = text.split()
        start = float(ph.get("start_s", 0.0))
        end = float(ph.get("end_s", 0.0))
        dur = end - start
        if not 1 <= len(words) <= 4:
            violations.append(
                f"phrase {i}: {len(words)} words, outside 1-4")
        if text.count("\n") + 1 > 3:
            violations.append(f"phrase {i}: over 3 lines")
        heroes = ph.get("hero_words", [0] if words else [])
        if len(heroes) != 1:
            violations.append(
                f"phrase {i}: {len(heroes)} hero words, need exactly 1")
        elif words and not 0 <= int(heroes[0]) < len(words):
            violations.append(f"phrase {i}: hero index out of range")
        hold = dur - float(enter_s) - float(exit_s)
        need = max(0.35, 0.3 * len(words))
        if hold < need:
            violations.append(
                f"phrase {i}: readable hold {hold:.2f}s under {need:.2f}s "
                f"for {len(words)} word(s) - cut words, do not speed up")
        if len(words) == 1 and dur < 0.8:
            violations.append(
                f"phrase {i}: single-word label {dur:.2f}s under 0.8s")
        if prev_end is not None and start < prev_end:
            violations.append(f"phrase {i}: overlaps the previous phrase")
        prev_end = max(prev_end or end, end)
    return violations


def caption_qc_plan(captions, max_cps=20.0, max_line_chars=42,
                    min_duration_s=0.8, max_duration_s=7.0,
                    min_gap_s=0.08):
    """QC a caption track: reading speed, line length, timing hygiene.

    Each caption is a dict with text/start_s/end_s. Reports per-caption
    characters-per-second (visible chars, newlines excluded), the
    longest line, and violations: over max_cps, line over
    max_line_chars, duration outside [min,max], overlap with the
    previous caption, or a gap under min_gap_s (flicker). Pure plan;
    nothing is retimed.
    """
    if max_cps <= 0 or max_line_chars <= 0:
        raise ValueError("max_cps and max_line_chars must be positive")
    if not 0 < min_duration_s <= max_duration_s or min_gap_s < 0:
        raise ValueError("bad duration/gap limits")
    rows, violations, prev_end = [], [], None
    for i, cap in enumerate(captions):
        text = str(cap.get("text", ""))
        start, end = float(cap["start_s"]), float(cap["end_s"])
        dur = end - start
        if dur <= 0:
            raise ValueError(f"caption {i}: end_s must exceed start_s")
        chars = len(text.replace("\n", ""))
        cps = chars / dur
        longest = max((len(ln) for ln in text.split("\n")), default=0)
        gap = None if prev_end is None else start - prev_end
        rows.append({"index": i, "duration_s": dur, "chars": chars,
                     "cps": cps, "longest_line": longest, "gap_s": gap})
        if cps > max_cps:
            violations.append(f"caption {i}: {cps:.1f} cps over {max_cps}")
        if longest > max_line_chars:
            violations.append(
                f"caption {i}: line {longest} chars over {max_line_chars}")
        if dur < min_duration_s:
            violations.append(f"caption {i}: {dur:.2f}s under minimum")
        if dur > max_duration_s:
            violations.append(f"caption {i}: {dur:.2f}s over maximum")
        if gap is not None and gap < 0:
            violations.append(f"caption {i}: overlaps previous caption")
        elif gap is not None and gap < min_gap_s:
            violations.append(f"caption {i}: gap {gap:.3f}s flickers")
        prev_end = max(prev_end or end, end)
    return {"rows": rows, "violations": violations,
            "ok": not violations,
            "max_cps_seen": max((r["cps"] for r in rows), default=0.0)}


_FORMAT_FEATURES = {
    "srt": {"timing", "plain_text"},
    "vtt": {"timing", "plain_text", "position", "bold_italic"},
    "ass": {"timing", "plain_text", "position", "bold_italic", "colour",
            "karaoke_sweep", "font", "outline", "animation_tags"},
    "ttml": {"timing", "plain_text", "position", "colour", "font"},
}


def subtitle_format_loss_plan(features, target):
    """Report what a subtitle export target cannot carry.

    ``features`` is an iterable of feature names the track uses;
    ``target`` one of srt/vtt/ass/ttml. Returns kept vs lost (sorted)
    and lossless flag, so an export never silently drops karaoke
    sweeps or styling. Unknown target/feature raises ValueError.
    """
    target = str(target).lower()
    if target not in _FORMAT_FEATURES:
        raise ValueError(f"unknown subtitle format: {target}")
    used = {str(f) for f in features}
    known = set().union(*_FORMAT_FEATURES.values())
    unknown = used - known
    if unknown:
        raise ValueError(f"unknown features: {sorted(unknown)}")
    kept = sorted(used & _FORMAT_FEATURES[target])
    lost = sorted(used - _FORMAT_FEATURES[target])
    return {"target": target, "kept": kept, "lost": lost,
            "lossless": not lost}


# ------------------------------------------------------- kashida justify
def measure_arabic_width(text, font_px):
    """Model width of a line in px, at ``font_px`` em.

    Same advance model as the arc warp (motion_tracks): Arabic
    0.62 em, Latin 0.55 em, space 0.30 em — except a tatweel, which
    advances KASHIDA_ADVANCE_EM (measured 0.185 em on Amiri Bold),
    and combining marks, which ride on their base letter (0).
    A planning measurement, not a font metric: the renderer (RAQM)
    owns the true width.
    """
    em = float(font_px)
    if em <= 0:
        raise ValueError("font_px must be positive")
    total = 0.0
    for ch in str(text):
        if ch == TATWEEL:
            total += KASHIDA_ADVANCE_EM * em
        elif unicodedata.category(ch) == "Mn":
            continue
        else:
            total += glyph_advance_px(ch, em)
    return total


def justify_arabic_line(line, target_width_px, font_px):
    """Stretch an Arabic caption line to ``target_width_px`` with kashida.

    Tatweels (U+0640) are inserted only at the joins that allow them
    (living_pen.calligraphy.kashida_slots: a joining letter plus its
    marks, followed by a letter) — never after a non-joining letter,
    never inside tashkeel, never by splitting a word, and never by
    widening the spaces. The stretch is spread round-robin across
    all valid joins, at most KASHIDA_FREQUENCY tatweels at any one
    join, so no single join hogs the elongation. Existing tatweels
    are stripped first: kashida goes LAST, after wrapping.

    Returns a plan: the justified ``text``, model widths, per-word
    and per-slot kashida counts, the dot-shift requirement, and
    ``justified`` (False with a ``reason`` when the line is already
    wide enough, has no valid join, or the per-join cap is hit
    before the target is reached).
    """
    if not isinstance(line, str) or not line.strip():
        raise ValueError("line must be a non-empty string")
    target = float(target_width_px)
    em = float(font_px)
    if target <= 0 or em <= 0:
        raise ValueError("target_width_px and font_px must be positive")
    base = line.replace(TATWEEL, "")
    natural = measure_arabic_width(base, em)
    words = base.split(" ")
    slots_per_word = [kashida_slots(w) for w in words]
    plan = {"line": base, "text": base, "target_width_px": target,
            "font_px": em, "natural_width_px": natural,
            "width_px": natural, "kashida_count": 0,
            "per_word": [{"index": i, "word": w, "kashidas": 0,
                          "slots": len(slots_per_word[i])}
                         for i, w in enumerate(words)],
            "slot_counts": [[0] * len(s) for s in slots_per_word],
            "justified": False, "reason": None,
            "dot_shift": KASHIDA_DOT_SHIFT,
            "requires_shaped_render": True}
    if natural >= target:
        plan["reason"] = "already wide enough"
        return plan
    total_slots = sum(len(s) for s in slots_per_word)
    if total_slots == 0:
        plan["reason"] = "no kashida slots"
        return plan
    deficit = target - natural
    needed = math.ceil(deficit / (KASHIDA_ADVANCE_EM * em))
    place = min(needed, total_slots * KASHIDA_FREQUENCY)
    counts = [[0] * len(s) for s in slots_per_word]
    placed = 0
    while placed < place:
        progressed = False
        for wi, slots in enumerate(slots_per_word):
            for si in range(len(slots)):
                if placed >= place:
                    break
                if counts[wi][si] < KASHIDA_FREQUENCY:
                    counts[wi][si] += 1
                    placed += 1
                    progressed = True
            if placed >= place:
                break
        if not progressed:
            break
    out_words, per_word = [], []
    for wi, word in enumerate(words):
        w = word
        for si in range(len(slots_per_word[wi]) - 1, -1, -1):
            c = counts[wi][si]
            if c:
                j = slots_per_word[wi][si]
                w = w[:j] + TATWEEL * c + w[j:]
        out_words.append(w)
        per_word.append({"index": wi, "word": word,
                         "kashidas": sum(counts[wi]),
                         "slots": len(slots_per_word[wi])})
    text = " ".join(out_words)
    width = measure_arabic_width(text, em)
    plan.update({"text": text, "width_px": width,
                 "kashida_count": placed, "per_word": per_word,
                 "slot_counts": counts,
                 "justified": width >= target - 1e-9})
    if not plan["justified"]:
        plan["reason"] = "per-join cap reached"
    return plan


def justify_arabic_check(plan, tolerance_px=1.0):
    """Validate a kashida-justification plan; returns violations ([]) .

    Re-derives the justified text from the plan's own slot counts
    and checks: the words are unchanged (tatweels stripped), every
    tatweel sits at a valid join, no join exceeds
    KASHIDA_FREQUENCY, the stretch is even (longest run at most
    (1 + KASHIDA_CONTRAST) x the mean run), the recorded counts and
    width match the text, a justified plan reaches its target, and
    an unjustified plan says why.
    """
    issues = []
    line = str(plan.get("line", ""))
    text = str(plan.get("text", ""))
    target = float(plan.get("target_width_px", 0) or 0)
    em = float(plan.get("font_px", 0) or 0)
    if em <= 0 or target <= 0:
        return ["plan needs a positive target_width_px and font_px"]
    base = line.replace(TATWEEL, "")
    if text.replace(TATWEEL, "") != base:
        issues.append("justified text changes the words")
    words = base.split(" ")
    slots_per_word = [kashida_slots(w) for w in words]
    counts = plan.get("slot_counts", [])
    if len(counts) != len(words) or any(
            len(counts[i]) != len(slots_per_word[i])
            for i in range(len(words))):
        issues.append("slot_counts do not match the line's valid joins")
        return issues
    rebuilt = []
    for wi, word in enumerate(words):
        w = word
        for si in range(len(slots_per_word[wi]) - 1, -1, -1):
            c = counts[wi][si]
            if c:
                j = slots_per_word[wi][si]
                w = w[:j] + TATWEEL * c + w[j:]
        rebuilt.append(w)
    if " ".join(rebuilt) != text:
        issues.append("text does not match the recorded slot counts")
    flat = [c for row in counts for c in row]
    total = sum(flat)
    if total != plan.get("kashida_count"):
        issues.append("kashida_count does not match the slot counts")
    if total != text.count(TATWEEL):
        issues.append("kashida_count does not match the tatweels in text")
    if flat and max(flat) > KASHIDA_FREQUENCY:
        issues.append(
            f"a join carries {max(flat)} tatweels over the "
            f"{KASHIDA_FREQUENCY} cap")
    runs = [c for c in flat if c > 0]
    if runs:
        mean_run = sum(runs) / len(runs)
        if max(runs) > (1.0 + KASHIDA_CONTRAST) * mean_run:
            issues.append(
                f"stretch is uneven: longest run {max(runs)} over "
                f"{(1.0 + KASHIDA_CONTRAST):.1f}x the mean {mean_run:.2f}")
    width = measure_arabic_width(text, em)
    if abs(width - float(plan.get("width_px", width))) > tolerance_px:
        issues.append("width_px does not match the text")
    if plan.get("dot_shift") != KASHIDA_DOT_SHIFT:
        issues.append("dot_shift is not the merged-form value")
    if not plan.get("requires_shaped_render"):
        issues.append("justified text must be rendered shaped (RAQM)")
    if plan.get("justified"):
        if width < target - tolerance_px:
            issues.append("plan claims justified but misses the target")
    elif not plan.get("reason"):
        issues.append("unjustified plan gives no reason")
    return issues


# ------------------------------------------- Arabic copy lint (Persian
# Motion Director model, MIT — model + rules only, no code copied).
# The source's copy linter guards Arabic/Persian on-screen text:
# HarfBuzz shaping (the Pen already shapes via arabic_shape.shape /
# RAQM), kashida-not-letter-spacing (the Pen already justifies with
# justify_arabic_line), and a lint over the lyric source itself.
# The linter reads the SOURCE text, before justification: a tatweel
# in the source is a mistake (justify_arabic_line adds tatweels at
# render time), pre-shaped presentation forms double-shape, and
# letter-spacing on Arabic breaks the joining the shaping just did.
ARABIC_COPY_RULES = (
    ("empty-line", "error",
     "a blank caption line ships nothing"),
    ("tatweel-in-source", "error",
     "tatweel belongs to justification only, never to the lyric source"),
    ("presentation-forms", "error",
     "pre-shaped glyphs double-shape; source text stays logical-order"),
    ("letter-spacing-arabic", "error",
     "letter-spacing breaks Arabic joining; stretch with kashida"),
    ("too-fast-to-read", "error",
     "the line leaves before it can be read"),
    ("mixed-digits", "warning",
     "Western and Arabic-Indic digits in one line"),
    ("partial-tashkeel", "warning",
     "some words vocalised and some not in one line"),
    ("bidi-controls", "warning",
     "explicit bidi controls are a copy-paste artifact"),
    ("western-punctuation", "warning",
     "Western punctuation next to Arabic letters"),
    ("repeated-word", "warning",
     "the same word twice in a row"),
    ("double-space", "warning",
     "double or edge spaces"),
)

_ARABIC_COPY_SEVERITY = {code: sev
                         for code, sev, _ in ARABIC_COPY_RULES}
_BIDI_CONTROLS = frozenset(
    "\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
_WESTERN_PUNCT = frozenset(",.?;:")
_ARABIC_INDIC_DIGITS = frozenset("٠١٢٣٤٥٦٧٨٩")
_EXTENDED_ARABIC_INDIC_DIGITS = frozenset("۰۱۲۳۴۵۶۷۸۹")


def _is_arabic_letter(ch):
    return ("\u0600" <= ch <= "\u06ff" or "\u0750" <= ch <= "\u077f"
            or "\u08a0" <= ch <= "\u08ff") and ch.isalpha()


def _is_arabic_script(ch):
    return ("\u0600" <= ch <= "\u06ff" or "\u0750" <= ch <= "\u077f"
            or "\u08a0" <= ch <= "\u08ff")


def _is_diacritic(ch):
    return "\u064b" <= ch <= "\u0655" or ch == "\u0670"


def _has_presentation_form(text):
    return any("\ufb50" <= ch <= "\ufdff" or "\ufe70" <= ch <= "\ufeff"
               for ch in text)


def _arabic_copy_line_findings(text, index, duration_s):
    """One line's findings; ``duration_s`` None skips the read-time rule."""
    findings = []

    def add(code, message, hint):
        findings.append({"line": index, "code": code,
                         "severity": _ARABIC_COPY_SEVERITY[code],
                         "message": message, "hint": hint})

    if not text.strip():
        add("empty-line", "line %d is blank" % index,
            "drop the blank line or fill it")
        return findings
    if text != text.strip() or "  " in text:
        add("double-space", "line %d has double or edge spaces" % index,
            "collapse the spaces to one, no leading/trailing space")
    if TATWEEL in text:
        word = next((w for w in text.split() if TATWEEL in w), text)
        add("tatweel-in-source",
            "tatweel in %r on line %d" % (word, index),
            "remove the tatweel from the lyric source; "
            "justify_arabic_line adds it at render time")
    if _has_presentation_form(text):
        add("presentation-forms",
            "presentation-form glyphs on line %d" % index,
            "retype the line in logical order; the renderer shapes it")
    words = text.split()
    for i, word in enumerate(words):
        if i and word == words[i - 1]:
            add("repeated-word",
                "%r twice in a row on line %d" % (word, index),
                "delete the repeated word")
            break
    has_arabic_digits = any(
        ch in _ARABIC_INDIC_DIGITS or ch in _EXTENDED_ARABIC_INDIC_DIGITS
        for ch in text)
    has_western_digits = any(ch.isascii() and ch.isdigit() for ch in text)
    if has_arabic_digits and has_western_digits:
        add("mixed-digits",
            "Western and Arabic-Indic digits on line %d" % index,
            "pick one digit style for the line")
    vocalised = [w for w in words
                 if any(_is_diacritic(ch) for ch in w)]
    if vocalised and len(vocalised) < len(words):
        add("partial-tashkeel",
            "%d of %d words vocalised on line %d"
            % (len(vocalised), len(words), index),
            "vocalise the whole line or none of it")
    if any(ch in _BIDI_CONTROLS for ch in text):
        add("bidi-controls",
            "bidi control characters on line %d" % index,
            "delete the bidi controls; the renderer orders the runs")
    for i, ch in enumerate(text):
        if ch in _WESTERN_PUNCT:
            before = text[i - 1] if i else ""
            after = text[i + 1] if i + 1 < len(text) else ""
            if _is_arabic_script(before) or _is_arabic_script(after):
                add("western-punctuation",
                    "%r next to Arabic on line %d" % (ch, index),
                    "use ، for a comma, ؟ for a question, "
                    "؛ for a semicolon")
                break
    if duration_s is not None:
        need = read_time_s(len(words))
        if float(duration_s) < need:
            add("too-fast-to-read",
                "line %d needs %.1f s to read, on screen %.1f s"
                % (index, need, float(duration_s)),
                "hold the line longer or split it")
    return findings


def arabic_copy_plan(lines, letter_spacing_px=0.0):
    """Lint Arabic lyric/caption source lines before they are rendered.

    ``lines`` is a list of strings or ``{"text": ..., "duration_s": ...}``
    dicts (``start_s``/``end_s`` also derive a duration).
    ``letter_spacing_px`` is the render setting for the whole block:
    any positive spacing on Arabic text is an error — Arabic stretches
    with kashida (see :func:`justify_arabic_line`), never by spacing
    the letters apart. Errors block shipping; warnings do not.
    A single string or dict is accepted as a one-line plan.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    if letter_spacing_px is None:
        letter_spacing_px = 0.0
    spacing = float(letter_spacing_px)
    if spacing < 0:
        raise ValueError("letter_spacing_px must be >= 0")
    rows, findings = [], []
    for i, raw in enumerate(lines):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            duration = raw.get("duration_s")
            if duration is None and raw.get("start_s") is not None \
                    and raw.get("end_s") is not None:
                duration = float(raw["end_s"]) - float(raw["start_s"])
        else:
            text, duration = str(raw), None
        row_findings = _arabic_copy_line_findings(text, i, duration)
        rows.append({"index": i, "text": text, "words": text.split(),
                     "duration_s": duration,
                     "read_time_s": read_time_s(len(text.split())),
                     "findings": row_findings})
        findings.extend(row_findings)
    if spacing > 0 and any(any(_is_arabic_letter(ch) for ch in row["text"])
                           for row in rows):
        findings.append({"line": None, "code": "letter-spacing-arabic",
                         "severity": "error",
                         "message": "letter-spacing %.1f px on Arabic text"
                         % spacing,
                         "hint": "set letter-spacing to 0 and stretch "
                         "with justify_arabic_line (kashida)"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "arabic_copy", "letter_spacing_px": spacing,
            "lines": rows, "findings": findings,
            "errors": errors, "warnings": warnings, "ok": errors == 0}


def arabic_copy_check(plan):
    """Validate an :func:`arabic_copy_plan` dict; returns the gate result."""
    if not isinstance(plan, dict) or plan.get("kind") != "arabic_copy":
        raise ValueError("not an arabic_copy_plan dict")
    findings = plan.get("findings", [])
    errors = sum(1 for f in findings if f.get("severity") == "error")
    warnings = sum(1 for f in findings if f.get("severity") == "warning")
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings}


def arabic_copy_report(plan):
    """Gate result + per-rule counts for one arabic-copy plan."""
    result = arabic_copy_check(plan)
    by_rule = {}
    for f in result["findings"]:
        by_rule[f["code"]] = by_rule.get(f["code"], 0) + 1
    result["by_rule"] = by_rule
    result["text"] = arabic_copy_text(plan)
    return result


def arabic_copy_text(plan):
    """One-line summary + one line per finding."""
    result = arabic_copy_check(plan)
    lines = ["arabic copy: %d error(s), %d warning(s) — %s"
             % (result["errors"], result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        where = "line %d" % f["line"] if f["line"] is not None else "plan"
        lines.append("%s [%s] %s" % (where, f["code"], f["message"]))
    return "\n".join(lines)


# --------------------------------------- Arabic shaping conformance
# HarfAra (harfara/harfara, MIT source + UNICODE LICENSE V3 for ucd/)
# holds Arabic shaping to a conformance floor: shaping diffed against
# HarfBuzz, 19,346/19,346 line breaks, 1944/1944 + 512/512
# word/sentence breaks, joining/cursive tests. The Pen cannot run
# HarfBuzz, but it can hold its own shaper (arabic_shape.shape) to the
# same discipline: a fixed probe set whose expected presentation forms
# were hand-verified against the Unicode joining rules, lam-alef
# ligatures, tashkeel preservation, no double-shaping, and line-break
# counts from wrap_caption. Targets are 100% -- correctness is a
# floor, not a score. V language bars any code port; the numbers and
# the discipline are the value.

# One probe per word: the expected presentation forms, as a set of
# code points (visual order is reversed for RTL, so the check compares
# multisets, never the string). Hand-verified against the Unicode
# joining rules: سلام س initial U+FEB3 + lam-alef final U+FEFC + م
# isolated U+FEE1; كتاب ك initial + ت medial + ا final + ب isolated;
# رأيت ر and أ isolated (right-joining only) + ي initial + ت final;
# بسم ب initial + س medial + م final; الله ا isolated + ل initial +
# ل medial + ه final; محمد م initial + ح medial + م medial + د final;
# بيت ب initial + ي medial + ت final; قلب ق initial + ل medial + ب
# final; لا is the isolated lam-alef ligature U+FEFB; السلام carries
# the final ligature U+FEFC; مُحَمَّد keeps all 4 diacritics.
ARABIC_SHAPING_WORD_PROBES = (
    {"word": "سلام", "kind": "joining",
     "forms": frozenset({0xFEB3, 0xFEFC, 0xFEE1})},
    {"word": "كتاب", "kind": "joining",
     "forms": frozenset({0xFEDB, 0xFE98, 0xFE8E, 0xFE8F})},
    {"word": "رأيت", "kind": "joining",
     "forms": frozenset({0xFEAD, 0xFE83, 0xFEF3, 0xFE96})},
    {"word": "بسم", "kind": "joining",
     "forms": frozenset({0xFE91, 0xFEB4, 0xFEE2})},
    {"word": "الله", "kind": "joining",
     "forms": frozenset({0xFE8D, 0xFEDF, 0xFEE0, 0xFEEA})},
    {"word": "محمد", "kind": "joining",
     "forms": frozenset({0xFEE3, 0xFEA4, 0xFEE4, 0xFEAA})},
    {"word": "بيت", "kind": "joining",
     "forms": frozenset({0xFE91, 0xFEF4, 0xFE96})},
    {"word": "قلب", "kind": "joining",
     "forms": frozenset({0xFED7, 0xFEE0, 0xFE90})},
    {"word": "لا", "kind": "lam_alef",
     "forms": frozenset({0xFEFB}), "ligature": 0xFEFB},
    {"word": "السلام", "kind": "lam_alef",
     "forms": frozenset({0xFE8D, 0xFEDF, 0xFEB4, 0xFEFC, 0xFEE1}),
     "ligature": 0xFEFC},
    {"word": "مُحَمَّد", "kind": "tashkeel",
     "forms": frozenset({0xFEE3, 0xFEA4, 0xFEE4, 0xFEAA}),
     "diacritics": 4},
)

# Line-break probes: expected wraps hand-computed from wrap_caption's
# documented rules (greedy fit, words never split, a lone final word
# joins the previous line when the stretched line stays within ~50).
ARABIC_SHAPING_LINE_BREAK_PROBES = (
    {"text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 20,
     "lines": ["السلام عليكم ورحمة", "الله وبركاته"]},
    {"text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 10,
     "lines": ["السلام", "عليكم", "ورحمة الله وبركاته"]},
    {"text": "بسم الله الرحمن الرحيم", "max_chars": 42,
     "lines": ["بسم الله الرحمن الرحيم"]},
    {"text": "", "max_chars": 20, "lines": []},
)

ARABIC_SHAPING_TARGETS = {
    "pass_rate": 1.0,
    "max_unsupported": 0,
    "word_probes": len(ARABIC_SHAPING_WORD_PROBES),
    "line_break_probes": len(ARABIC_SHAPING_LINE_BREAK_PROBES),
    "reference_line_breaks": (19346, 19346),
    "reference_word_breaks": (1944, 1944),
    "reference_sentence_breaks": (512, 512),
    "reference": "harfara/harfara (MIT), HarfBuzz-diffed",
}

_ARABIC_SHAPING_CODES = {
    "joining-form": "error",
    "lam-alef-ligature": "error",
    "tashkeel-lost": "error",
    "unsupported-codepoint": "error",
    "double-shape": "error",
    "line-break-count": "error",
    "line-break-content": "error",
}


def _shaping_probe_forms(visual):
    """Presentation-form code points in a shaped visual string."""
    return sorted({ord(ch) for ch in visual
                   if 0xFB50 <= ord(ch) <= 0xFDFF
                   or 0xFE70 <= ord(ch) <= 0xFEFF})


def _shaping_probe_diacritics(text):
    return sum(1 for ch in text if _is_diacritic(ch))


def _shaping_probe_row(probe, index):
    """Run one word probe through arabic_shape.shape; return its row."""
    from arabic_shape import shape
    word = probe["word"]
    shaped = shape(word)
    visual = shaped["visual"]
    actual_forms = _shaping_probe_forms(visual)
    expected_forms = sorted(probe["forms"])
    row = {"index": index, "kind": probe["kind"], "word": word,
           "expected_forms": ["U+%04X" % cp for cp in expected_forms],
           "actual_forms": ["U+%04X" % cp for cp in actual_forms],
           "unsupported": list(shaped["unsupported"]),
           "findings": []}
    if probe["kind"] == "tashkeel":
        row["diacritics_expected"] = probe["diacritics"]
        row["diacritics_actual"] = _shaping_probe_diacritics(visual)
    if probe["kind"] == "lam_alef":
        row["ligature"] = "U+%04X" % probe["ligature"]

    def add(code, message, hint):
        row["findings"].append(
            {"probe": index, "code": code,
             "severity": _ARABIC_SHAPING_CODES[code],
             "message": message, "hint": hint})

    if actual_forms != expected_forms:
        add("joining-form",
            "%r shaped to %s, expected %s"
            % (word, ", ".join("U+%04X" % cp for cp in actual_forms)
               or "nothing",
               ", ".join("U+%04X" % cp for cp in expected_forms)),
            "fix the joining table in arabic_shape; the probe is "
            "hand-verified against the Unicode joining rules")
    unshaped = [ch for ch in visual if _is_arabic_letter(ch)]
    if unshaped:
        add("joining-form",
            "%r leaves logical letters unshaped: %s"
            % (word, ", ".join("U+%04X" % ord(ch) for ch in unshaped)),
            "every Arabic letter must reach a presentation form")
    if probe["kind"] == "lam_alef" \
            and chr(probe["ligature"]) not in visual:
        add("lam-alef-ligature",
            "%r has no lam-alef ligature U+%04X"
            % (word, probe["ligature"]),
            "lam + alef must fuse into one ligature glyph")
    if probe["kind"] == "tashkeel" \
            and row["diacritics_actual"] != probe["diacritics"]:
        add("tashkeel-lost",
            "%r keeps %d of %d diacritics"
            % (word, row["diacritics_actual"], probe["diacritics"]),
            "tashkeel rides with its base letter through shaping")
    if shaped["unsupported"]:
        add("unsupported-codepoint",
            "%r has unsupported code points: %s"
            % (word, ", ".join(shaped["unsupported"])),
            "add the missing joining forms to arabic_shape, or "
            "reject the character before shaping")
    reshaped = shape(visual)
    if reshaped["changed"] or reshaped["visual"] != visual:
        add("double-shape",
            "%r shapes twice: second pass changes the output"
            % word,
            "shaping already-shaped text must be a no-op")
    row["passed"] = not row["findings"]
    return row


def _shaping_break_row(probe, index):
    """Run one line-break probe through wrap_caption; return its row."""
    actual = wrap_caption(probe["text"], probe["max_chars"])
    expected = list(probe["lines"])
    row = {"index": index, "text": probe["text"],
           "max_chars": probe["max_chars"],
           "expected_lines": expected, "actual_lines": actual,
           "findings": []}

    def add(code, message, hint):
        row["findings"].append(
            {"probe": index, "code": code,
             "severity": _ARABIC_SHAPING_CODES[code],
             "message": message, "hint": hint})

    if len(actual) != len(expected):
        add("line-break-count",
            "%d line(s) for %r at %d chars, expected %d"
            % (len(actual), probe["text"], probe["max_chars"],
               len(expected)),
            "fix wrap_caption; the expected wrap is hand-computed "
            "from its documented rules")
    elif actual != expected:
        add("line-break-content",
            "wrap of %r at %d chars is %r, expected %r"
            % (probe["text"], probe["max_chars"], actual, expected),
            "a word moved to the wrong line; check the greedy fit "
            "and the last-word stretch rule")
    split = [w for line in actual for w in line.split()
             if w not in probe["text"].split()]
    if split:
        add("line-break-content",
            "wrap splits a word: %r" % split[0],
            "words are never split across lines")
    row["passed"] = not row["findings"]
    return row


def arabic_shaping_conformance_plan(word_probes=None,
                                     line_break_probes=None):
    """Run the Pen's shaper over the Arabic shaping conformance set.

    ``word_probes`` / ``line_break_probes`` default to the fixed
    hand-verified sets; callers may pass their own probes of the same
    shape (word probes need ``word``, ``kind`` and ``forms``; lam-alef
    probes also need ``ligature``, tashkeel probes ``diacritics``;
    line-break probes need ``text``, ``max_chars`` and ``lines``).
    Every finding is an error: correctness is a floor, so the plan
    ships only when every probe passes.
    """
    if word_probes is None:
        word_probes = ARABIC_SHAPING_WORD_PROBES
    if line_break_probes is None:
        line_break_probes = ARABIC_SHAPING_LINE_BREAK_PROBES
    word_rows, findings = [], []
    for i, probe in enumerate(word_probes):
        if not isinstance(probe, dict) or not isinstance(
                probe.get("word"), str) or not probe["word"]:
            raise ValueError("word probe %d needs a non-empty 'word'"
                             % i)
        if probe.get("kind") not in ("joining", "lam_alef", "tashkeel"):
            raise ValueError(
                "word probe %d kind must be joining, lam_alef or "
                "tashkeel" % i)
        forms = probe.get("forms")
        if not isinstance(forms, (set, frozenset)) or not forms \
                or not all(isinstance(cp, int) for cp in forms):
            raise ValueError(
                "word probe %d needs 'forms' as a non-empty set of "
                "code points" % i)
        probe = dict(probe, forms=frozenset(forms))
        if probe["kind"] == "lam_alef" \
                and not isinstance(probe.get("ligature"), int):
            raise ValueError(
                "lam_alef probe %d needs an int 'ligature'" % i)
        if probe["kind"] == "tashkeel" \
                and not isinstance(probe.get("diacritics"), int):
            raise ValueError(
                "tashkeel probe %d needs an int 'diacritics'" % i)
        row = _shaping_probe_row(probe, i)
        word_rows.append(row)
        findings.extend(row["findings"])
    break_rows = []
    for i, probe in enumerate(line_break_probes):
        if not isinstance(probe, dict) or not isinstance(
                probe.get("text"), str) \
                or not isinstance(probe.get("max_chars"), int) \
                or probe["max_chars"] <= 0 \
                or not isinstance(probe.get("lines"), (list, tuple)):
            raise ValueError(
                "line-break probe %d needs 'text', a positive "
                "'max_chars' and a 'lines' list" % i)
        row = _shaping_break_row(probe, i)
        break_rows.append(row)
        findings.extend(row["findings"])
    passed = sum(1 for r in word_rows + break_rows if r["passed"])
    total = len(word_rows) + len(break_rows)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"kind": "arabic_shaping_conformance",
            "targets": dict(ARABIC_SHAPING_TARGETS),
            "word_probes": word_rows,
            "line_break_probes": break_rows,
            "findings": findings,
            "probes": total, "passed": passed,
            "errors": errors, "warnings": 0,
            "ok": errors == 0 and total > 0}


def arabic_shaping_conformance_check(plan):
    """Validate an :func:`arabic_shaping_conformance_plan` dict."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "arabic_shaping_conformance":
        raise ValueError("not an arabic_shaping_conformance_plan dict")
    findings = plan.get("findings", [])
    errors = sum(1 for f in findings if f.get("severity") == "error")
    warnings = sum(1 for f in findings
                   if f.get("severity") == "warning")
    return {"ok": errors == 0 and plan.get("probes", 0) > 0,
            "errors": errors, "warnings": warnings,
            "probes": plan.get("probes", 0),
            "passed": plan.get("passed", 0),
            "findings": findings}


def arabic_shaping_conformance_report(plan):
    """Gate result + per-code counts + reference numbers for one plan."""
    result = arabic_shaping_conformance_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["reference"] = {
        "harfara_line_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_line_breaks"],
        "harfara_word_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_word_breaks"],
        "harfara_sentence_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_sentence_breaks"],
        "source": ARABIC_SHAPING_TARGETS["reference"]}
    result["text"] = arabic_shaping_conformance_text(plan)
    return result


def arabic_shaping_conformance_text(plan):
    """One-line summary + one line per finding."""
    result = arabic_shaping_conformance_check(plan)
    lines = ["arabic shaping: %d/%d probes pass, %d error(s) — %s"
             % (result["passed"], result["probes"], result["errors"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("probe %d [%s] %s"
                     % (f["probe"], f["code"], f["message"]))
    return "\n".join(lines)


# --------------------------------------- Arabic word-level kinetic type
# alfaris/full-production-studio arabic-motion-typography +
# arabic-captions (MIT — model + rules only, no code copied; licence
# verified live 2026-12-09): Arabic kinetic text animates by WORD,
# never split into letters. Highlights run word by word, one at a
# time; punctuation stays attached to its word; a slide enters from
# the reading-start side (right for Arabic, left for Latin); word
# timings come from the transcript, never an even split.

# Whole-word motions only. Anything that splits a word into letters
# disconnects the joins and reverses the order, so it is an error.
ARABIC_KINETIC_MOTIONS = ("fade", "rise", "pop", "slide", "highlight",
                          "underline-sweep", "scale-in")
ARABIC_KINETIC_FORBIDDEN_MOTIONS = ("letter-split", "letter-stagger",
                                    "letter-rotate", "typewriter-letter",
                                    "char-fade", "letter-pop")
ARABIC_KINETIC_MIN_WORD_S = 0.35   # a word stays readable >= 0.35 s
ARABIC_KINETIC_ENTER_S = 0.25      # entrance, matches kinetic phrases
ARABIC_KINETIC_EXIT_S = 0.15       # exit, faster than the entrance


def _kinetic_word_script(word):
    """'arabic' / 'latin' / 'mixed' / 'punct' / 'other' for one word."""
    has_ar = any(_is_arabic_letter(ch) for ch in word)
    has_la = any(ch.isalpha() and not _is_arabic_letter(ch)
                 for ch in word)
    if has_ar and has_la:
        return "mixed"
    if has_ar:
        return "arabic"
    if has_la:
        return "latin"
    if any(unicodedata.category(ch).startswith("P") for ch in word):
        return "punct"
    return "other"


def _kinetic_slide_side(script):
    """Reading-start side a slide enters from: right for Arabic."""
    return "right" if script in ("arabic", "mixed") else "left"


def _arabic_kinetic_line_findings(rows, line_index, enter_s, exit_s):
    """Findings for one line's word rows; re-derived from the raw
    fields every time, so a hand-edited derived value cannot pass."""
    findings = []

    def add(code, message, hint, severity="error"):
        findings.append({"line": line_index, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    if not rows:
        add("kinetic-missing-timings",
            "line has no word timings",
            "give every word its transcript start_s/end_s; "
            "never derive timings from an even split")
        return findings
    in_order = [r.get("logical_index", i) for i, r in enumerate(rows)]
    if in_order != list(range(len(rows))):
        add("kinetic-out-of-order",
            "words are not in logical order %s" % (in_order,),
            "keep the words in spoken (logical) order; a Latin term "
            "or a question mark that jumped place blocks shipping")
    prev_start = None
    for pos, row in enumerate(rows):
        word = str(row.get("word", ""))
        start = float(row.get("start_s", 0.0))
        end = float(row.get("end_s", 0.0))
        motion = str(row.get("motion", "fade"))
        script = _kinetic_word_script(word)
        if prev_start is not None and start <= prev_start:
            add("kinetic-out-of-order",
                "word %d %r starts at %.2fs, not after the previous "
                "word" % (pos, word, start),
                "word starts must increase in logical order")
            break
        prev_start = start
        if motion in ARABIC_KINETIC_FORBIDDEN_MOTIONS:
            add("kinetic-letter-split",
                "word %d %r uses %r" % (pos, word, motion),
                "animate the whole word, never split it into "
                "letters — splitting disconnects the joins")
        elif motion not in ARABIC_KINETIC_MOTIONS:
            add("kinetic-unknown-motion",
                "word %d %r uses unknown motion %r" % (pos, word, motion),
                "use one of %s" % (", ".join(ARABIC_KINETIC_MOTIONS),))
        if script == "punct":
            add("kinetic-orphan-punctuation",
                "word %d %r is punctuation on its own"
                % (pos, word),
                "keep punctuation attached to its word, or it lands "
                "mid-sentence on export")
            continue
        duration = end - start
        if duration < ARABIC_KINETIC_MIN_WORD_S:
            add("kinetic-short-word",
                "word %d %r is on screen %.2fs, under %.2fs"
                % (pos, word, duration, ARABIC_KINETIC_MIN_WORD_S),
                "cut words, do not speed the line up")
            continue
        hold = duration - float(enter_s) - float(exit_s)
        if hold < ARABIC_KINETIC_MIN_WORD_S:
            add("kinetic-short-hold",
                "word %d %r holds %.2fs, under %.2fs"
                % (pos, word, hold, ARABIC_KINETIC_MIN_WORD_S),
                "the readable hold is duration minus entrance "
                "(%.2fs) and exit (%.2fs)"
                % (float(enter_s), float(exit_s)))
        if motion == "slide":
            side = _kinetic_slide_side(script)
            if str(row.get("direction", side)) != side:
                add("kinetic-wrong-slide-side",
                    "word %d %r slides from the %s, not the %s"
                    % (pos, word, row.get("direction"), side),
                    "a slide enters from the reading-start side: "
                    "right for Arabic, left for Latin")
    highlighted = [r for r in rows if r.get("highlight")]
    for a, b in zip(highlighted, highlighted[1:]):
        a_end = float(a.get("end_s", 0.0)) - float(exit_s)
        b_start = float(b.get("start_s", 0.0)) + float(enter_s)
        if b_start < a_end:
            add("kinetic-highlight-overlap",
                "highlights %r and %r overlap"
                % (a.get("word"), b.get("word")),
                "highlight one word at a time")
    return findings


def arabic_kinetic_plan(lines,
                        enter_s=ARABIC_KINETIC_ENTER_S,
                        exit_s=ARABIC_KINETIC_EXIT_S):
    """Plan word-level kinetic animation for Arabic lyric/caption lines.

    ``lines`` is a list of dicts: {"text": ..., "words": [{"word": ...,
    "start_s": ..., "end_s": ..., "motion": "rise", "highlight": bool,
    "direction": "right"}]}. A line without word timings records a
    kinetic-missing-timings error — timings come from the transcript,
    never an even split. Motion defaults to "fade"; direction defaults
    to the reading-start side (right for Arabic, left for Latin).
    The plan derives per word: logical_index, script, direction,
    hold_s (duration minus entrance and exit). Errors block shipping;
    warnings do not. A single dict or string is accepted as a
    one-line plan.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    if float(enter_s) < 0 or float(exit_s) < 0:
        raise ValueError("enter_s and exit_s must be >= 0")
    enter = float(enter_s)
    exit_ = float(exit_s)
    rows_out, findings = [], []
    for i, raw in enumerate(lines):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            words_raw = raw.get("words")
        else:
            text, words_raw = str(raw), None
        rows = []
        if words_raw:
            for pos, w in enumerate(words_raw):
                word = str(w.get("word", ""))
                start = w.get("start_s")
                end = w.get("end_s")
                if start is None or end is None:
                    findings.append(
                        {"line": i, "code": "kinetic-missing-timings",
                         "severity": "error",
                         "message": "word %d %r has no start_s/end_s"
                         % (pos, word),
                         "hint": "give every word its transcript "
                         "start_s/end_s; never derive timings from "
                         "an even split"})
                    continue
                script = _kinetic_word_script(word)
                direction = w.get("direction")
                if direction is None:
                    direction = _kinetic_slide_side(script)
                rows.append({
                    "index": pos, "logical_index": pos, "word": word,
                    "script": script,
                    "start_s": float(start), "end_s": float(end),
                    "duration_s": float(end) - float(start),
                    "motion": str(w.get("motion", "fade")),
                    "direction": str(direction),
                    "highlight": bool(w.get("highlight", False)),
                    "hold_s": float(end) - float(start) - enter - exit_,
                })
        line_findings = _arabic_kinetic_line_findings(
            rows, i, enter, exit_)
        findings.extend(line_findings)
        rows_out.append({"index": i, "text": text, "words": rows,
                         "findings": line_findings})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "arabic_kinetic", "enter_s": enter, "exit_s": exit_,
            "lines": rows_out, "findings": findings,
            "words": sum(len(r["words"]) for r in rows_out),
            "errors": errors, "warnings": warnings, "ok": errors == 0}


def arabic_kinetic_check(plan):
    """Validate an :func:`arabic_kinetic_plan` dict; findings are
    re-derived from the stored word rows, never trusted from the
    plan's own findings list."""
    if not isinstance(plan, dict) or plan.get("kind") != "arabic_kinetic":
        raise ValueError("not an arabic_kinetic_plan dict")
    enter = float(plan.get("enter_s", ARABIC_KINETIC_ENTER_S))
    exit_ = float(plan.get("exit_s", ARABIC_KINETIC_EXIT_S))
    findings = []
    for line in plan.get("lines", []):
        findings.extend(_arabic_kinetic_line_findings(
            line.get("words", []), line.get("index", 0), enter, exit_))
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    words = sum(len(line.get("words", []))
                for line in plan.get("lines", []))
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "words": words,
            "lines": len(plan.get("lines", []))}


def arabic_kinetic_report(plan):
    """Gate result + per-code counts for one arabic-kinetic plan."""
    result = arabic_kinetic_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = arabic_kinetic_text(plan)
    return result


def arabic_kinetic_text(plan):
    """One-line summary + one line per finding."""
    result = arabic_kinetic_check(plan)
    lines = ["arabic kinetic: %d word(s), %d error(s), %d warning(s) — %s"
             % (result["words"], result["errors"], result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("line %d [%s] %s"
                     % (f["line"], f["code"], f["message"]))
    return "\n".join(lines)


# ------------------------------------------- RTL captions + ffmpeg fix
# ffmpeg's drawtext/subtitles render the logical string as-is: no
# shaping, no bidi. An Arabic caption burned that way comes out
# disconnected and reversed, a Latin term jumps to the end of the
# sentence and the question mark lands mid-sentence. The fix is to
# burn the shaped visual string instead (arabic_shape.shape turns
# logical text into presentation forms in visual order, which
# drawtext renders correctly). The check re-derives the expected
# visual order from the logical words and compares it with what the
# export actually burned in.
RTL_BIDI_CONTROLS = frozenset(
    "\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
    "\u2066\u2067\u2068\u2069")
RTL_MAX_SWITCHES = 2  # more script switches than this warns; one
# embedded Latin term switches twice (Arabic -> Latin -> Arabic)


def _rtl_base_direction(text):
    """'rtl' when the first strong alphabetic character is Arabic."""
    for ch in str(text):
        if ch.isalpha():
            return "rtl" if _is_arabic_letter(ch) else "ltr"
    return "ltr"


def _rtl_word_runs(words):
    """Group consecutive words by script; a punctuation-only word
    rides with the run before it (punctuation stays attached)."""
    runs = []
    for word in words:
        script = _kinetic_word_script(word)
        if script == "punct" and runs:
            runs[-1].append(word)
            continue
        if runs and _kinetic_word_script(runs[-1][0]) == script:
            runs[-1].append(word)
        else:
            runs.append([word])
    return runs


def rtl_visual_order(words, base="rtl"):
    """Expected left-to-right visual word order for a caption line.

    RTL base: runs are laid right-to-left (run order reversed);
    inside an Arabic run the words run right-to-left too, while a
    Latin/number run keeps its logical order. LTR base: identity.
    """
    words = [str(w) for w in words]
    if base != "rtl" or not words:
        return list(words)
    visual = []
    for run in reversed(_rtl_word_runs(words)):
        if _kinetic_word_script(run[0]) == "arabic":
            visual.extend(reversed(run))
        else:
            visual.extend(run)
    return visual


def rtl_caption_ffmpeg_text(text):
    """The ffmpeg-safe string for one caption line: shaped visual
    text for Arabic (presentation forms in visual order, which
    drawtext renders correctly), unchanged for Latin-only lines.
    This is the fix for the ffmpeg default-caption bug — never burn
    the raw logical string."""
    text = str(text)
    if not any(_is_arabic_letter(ch) for ch in text):
        return text
    from arabic_shape import shape
    shaped = shape(text)
    if isinstance(shaped, dict):
        return str(shaped.get("visual", text))
    return str(shaped)


def _rtl_caption_line_findings(text, rendered_text, line_index):
    """Findings for one caption line, re-derived from the raw
    fields every time, so a hand-edited derived value cannot pass."""
    findings = []

    def add(code, message, hint, severity="error"):
        findings.append({"line": line_index, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    text = str(text)
    if not text.strip():
        add("rtl-empty-line", "caption line is empty",
            "drop the empty line or give it its caption text")
        return findings
    if any(ch in RTL_BIDI_CONTROLS for ch in text):
        add("rtl-bidi-control",
            "line contains a bidi control character",
            "remove the explicit bidi controls — direction comes "
            "from the first strong letter, never from controls")
    if len(text) > MAX_CHARS_LAST_WORD_STRETCH:
        add("rtl-line-too-long",
            "line is %d chars, over the %d-char stretch limit"
            % (len(text), MAX_CHARS_LAST_WORD_STRETCH),
            "re-wrap with wrap_caption so the line fits %d chars"
            % MAX_CHARS_PER_LINE)
    elif len(text) > MAX_CHARS_PER_LINE:
        add("rtl-long-line",
            "line is %d chars, over the %d-char line limit"
            % (len(text), MAX_CHARS_PER_LINE),
            "re-wrap with wrap_caption unless this is the stretched "
            "final line of its caption",
            severity="warning")
    words = text.split()
    for pos, word in enumerate(words):
        if _kinetic_word_script(word) == "punct":
            add("rtl-orphan-punctuation",
                "word %d %r is punctuation on its own"
                % (pos, word),
                "keep punctuation attached to its word — a lone "
                "؟ lands mid-sentence in the render")
            break
    runs = _rtl_word_runs(words)
    switches = len(runs) - 1
    if switches > RTL_MAX_SWITCHES:
        add("rtl-many-switches",
            "line switches script %d times" % switches,
            "a caption line reads best with at most %d script "
            "switches (one embedded Latin term); split the line or "
            "drop the extra Latin terms" % RTL_MAX_SWITCHES,
            severity="warning")
    if rendered_text is not None:
        rendered = str(rendered_text)
        if any(_is_arabic_letter(ch) for ch in text):
            expected = rtl_caption_ffmpeg_text(text)
            if rendered == text:
                add("rtl-unshaped-export",
                    "rendered text is the raw logical string",
                    "burn rtl_caption_ffmpeg_text(text) instead — "
                    "the raw string renders disconnected and "
                    "reversed in ffmpeg drawtext")
            elif rendered != expected:
                add("rtl-order-mismatch",
                    "rendered order %r does not match the expected "
                    "visual order %r"
                    % (rendered.split(), expected.split()),
                    "re-render from rtl_caption_ffmpeg_text(text); "
                    "a Latin term or a ؟ that jumped place blocks "
                    "shipping")
        elif rendered != text:
            add("rtl-order-mismatch",
                "Latin line rendered as %r, expected %r"
                % (rendered, text),
                "burn the caption text as written")
    return findings


def rtl_caption_plan(lines, source_text=None):
    """Plan RTL-safe captions for a track of caption lines.

    ``lines`` is a list of dicts: {"text": ..., "start_s": ...,
    "end_s": ..., "rendered_text": ...} or plain strings. The
    rendered_text is what the export actually burned in (read back
    from the ASS/drawtext string); when it is missing, the order
    checks are skipped and only the line rules run. ``source_text``
    is the unwrapped caption the lines were wrapped from: when
    given, the plan also checks no word was split across lines.
    The plan derives per line: base direction, logical words,
    expected visual order and the ffmpeg-safe string. Errors block
    shipping; warnings do not. A single dict or string is accepted
    as a one-line plan.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    rows_out, findings = [], []
    for i, raw in enumerate(lines):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            rendered = raw.get("rendered_text")
            start = raw.get("start_s")
            end = raw.get("end_s")
        else:
            text, rendered, start, end = str(raw), None, None, None
        words = text.split()
        base = _rtl_base_direction(text)
        line_findings = _rtl_caption_line_findings(
            text, rendered, i)
        findings.extend(line_findings)
        rows_out.append({
            "index": i, "text": text,
            "rendered_text": rendered,
            "start_s": start, "end_s": end,
            "base": base, "words": words,
            "visual_words": rtl_visual_order(words, base),
            "ffmpeg_text": rtl_caption_ffmpeg_text(text),
            "findings": line_findings,
        })
    if source_text is not None:
        source_words = str(source_text).split()
        plan_words = [w for row in rows_out for w in row["words"]]
        if plan_words != source_words:
            bad = next((i for i, (a, b)
                        in enumerate(zip(plan_words, source_words))
                        if a != b),
                       min(len(plan_words), len(source_words)))
            line_no = 0
            seen = 0
            for row in rows_out:
                seen += len(row["words"])
                if bad < seen:
                    line_no = row["index"]
                    break
            findings.append({
                "line": line_no, "code": "rtl-split-word",
                "severity": "error",
                "message": "wrapped lines do not rejoin the source "
                           "words at word %d" % bad,
                "hint": "wrap with wrap_caption — words are never "
                        "split across lines"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "rtl_caption", "lines": rows_out,
            "source_text": source_text, "findings": findings,
            "words": sum(len(r["words"]) for r in rows_out),
            "errors": errors, "warnings": warnings, "ok": errors == 0}


def rtl_caption_check(plan):
    """Validate an :func:`rtl_caption_plan` dict; findings are
    re-derived from the stored line texts and rendered texts,
    never trusted from the plan's own findings list."""
    if not isinstance(plan, dict) or plan.get("kind") != "rtl_caption":
        raise ValueError("not an rtl_caption_plan dict")
    findings = []
    for line in plan.get("lines", []):
        findings.extend(_rtl_caption_line_findings(
            line.get("text", ""), line.get("rendered_text"),
            line.get("index", 0)))
    source_text = plan.get("source_text")
    if source_text is not None:
        source_words = str(source_text).split()
        plan_words = [w for line in plan.get("lines", [])
                      for w in str(line.get("text", "")).split()]
        if plan_words != source_words:
            bad = next((i for i, (a, b)
                        in enumerate(zip(plan_words, source_words))
                        if a != b),
                       min(len(plan_words), len(source_words)))
            line_no = 0
            seen = 0
            for line in plan.get("lines", []):
                seen += len(str(line.get("text", "")).split())
                if bad < seen:
                    line_no = line.get("index", 0)
                    break
            findings.append({
                "line": line_no, "code": "rtl-split-word",
                "severity": "error",
                "message": "wrapped lines do not rejoin the source "
                           "words at word %d" % bad,
                "hint": "wrap with wrap_caption — words are never "
                        "split across lines"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    words = sum(len(str(line.get("text", "")).split())
                for line in plan.get("lines", []))
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "words": words,
            "lines": len(plan.get("lines", []))}


def rtl_caption_report(plan):
    """Gate result + per-code counts for one rtl-caption plan."""
    result = rtl_caption_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = rtl_caption_text(plan)
    return result


def rtl_caption_text(plan):
    """One-line summary + one line per finding."""
    result = rtl_caption_check(plan)
    lines = ["rtl caption: %d word(s), %d error(s), %d warning(s) — %s"
             % (result["words"], result["errors"], result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("line %d [%s] %s"
                     % (f["line"], f["code"], f["message"]))
    return "\n".join(lines)


# --- tashkeel (Arabic diacritics) -------------------------------------------
# Model: AmmrFX/arabicgo (MIT, verified live 2026-12-09) — a Go Quranic
# shaping library with a complete tashkeel engine: 14 diacritical marks,
# shadda+vowel ligatures combined into single presentation-form
# characters (6 combos, U+FC5E–U+FC63), Lam-Alef and Allah ligatures,
# Arabic-Indic numeral conversion and a simplified Unicode BiDi. The
# Go code is not embedded — the Pen is Python, and the tables and rules
# below are re-implemented from the model, cross-checked against the
# Pen's own arabic_shape.py, which keeps tashkeel with its base letter
# when shaping (and whose _is_diacritic only covers U+064B–U+0655 +
# U+0670, so it misses subscript alef and inverted damma — this table
# is the complete one). arabicgo also names Noon Ghunna among its
# marks: that is U+0658 ARABIC MARK NOON GHUNNA, a combining mark (not
# the letter U+06BA), kept here as a recognised extension so Quranic
# text using it is not flagged unknown. The check re-derives every
# finding from the stored line texts, so a hand-edited plan cannot pass.
#
# Why this gates shipping: a vocalised dua line is only readable when
# every mark sits on its own base letter in canonical order. A mark at
# a word start has no letter to sit on; two vowels on one letter
# contradict each other; a vowel written before its shadda breaks the
# shadda+vowel ligature (the presentation forms U+FC5E–U+FC63 are
# defined for shadda-then-vowel); an unlisted combining mark is a
# font gamble; a mark on a Latin letter or a digit is nonsense.

# code point -> (name, kind); kind "vowel"/"tanween"/"sukun" is one
# vocalisation — at most one per base letter. "shadda" may sit with
# exactly one vocalisation; "maddah"/"hamza"/"alef"/"ghunna" are their
# own classes and may coexist with a vocalisation.
TASHKEEL_MARKS = {
    0x064B: ("FATHATAN", "tanween"),
    0x064C: ("DAMMATAN", "tanween"),
    0x064D: ("KASRATAN", "tanween"),
    0x064E: ("FATHA", "vowel"),
    0x064F: ("DAMMA", "vowel"),
    0x0650: ("KASRA", "vowel"),
    0x0651: ("SHADDA", "shadda"),
    0x0652: ("SUKUN", "sukun"),
    0x0653: ("MADDAH", "maddah"),
    0x0654: ("HAMZA ABOVE", "hamza"),
    0x0655: ("HAMZA BELOW", "hamza"),
    0x0656: ("SUBSCRIPT ALEF", "alef"),
    0x0657: ("INVERTED DAMMA", "vowel"),
    0x0670: ("SUPERSCRIPT ALEF", "alef"),
}

# Recognised Quranic mark outside the arabicgo 14 (see the note above).
TASHKEEL_EXTENSION_MARKS = {
    0x0658: ("NOON GHUNNA", "ghunna"),
}

# (shadda, vowel) -> presentation-form ligature code point. Only the
# six vowels with a defined isolated form exist: fathatan has none.
SHADDA_LIGATURES = {
    (0x0651, 0x064C): 0xFC5E,  # shadda + dammatan
    (0x0651, 0x064D): 0xFC5F,  # shadda + kasratan
    (0x0651, 0x064E): 0xFC60,  # shadda + fatha
    (0x0651, 0x064F): 0xFC61,  # shadda + damma
    (0x0651, 0x0650): 0xFC62,  # shadda + kasra
    (0x0651, 0x0670): 0xFC63,  # shadda + superscript alef
}

_TASHKEEL_VOCALISATION_KINDS = ("vowel", "tanween", "sukun")

# Combining-mark ranges a stray mark can hide in (Arabic marks block,
# superscript alef, Quranic annotation signs). A mark here that is in
# neither table is tashkeel-unknown-mark.
_TASHKEEL_UNKNOWN_RANGES = (
    (0x064B, 0x065F), (0x0670, 0x0670), (0x06D6, 0x06DC),
    (0x06DF, 0x06E8), (0x06EA, 0x06ED),
)


def is_tashkeel_mark(ch):
    """True for a diacritic in the 14-mark table or the extension."""
    cp = ord(ch)
    return cp in TASHKEEL_MARKS or cp in TASHKEEL_EXTENSION_MARKS


def tashkeel_mark_name(ch):
    """'FATHA', 'SHADDA', ... for a known mark; None otherwise."""
    entry = (TASHKEEL_MARKS.get(ord(ch))
             or TASHKEEL_EXTENSION_MARKS.get(ord(ch)))
    return entry[0] if entry else None


def shadda_ligature(vowel_ch):
    """The presentation-form ligature character for shadda + this
    vowel, or None when the pair has no ligature (fathatan, sukun,
    maddah, hamza, subscript alef, inverted damma, or a non-vowel)."""
    cp = SHADDA_LIGATURES.get((0x0651, ord(vowel_ch)))
    return chr(cp) if cp is not None else None


def _tashkeel_mark_kind(ch):
    """Table kind for a known mark, 'unknown' for an unlisted
    combining mark in the Arabic mark ranges, else None."""
    entry = (TASHKEEL_MARKS.get(ord(ch))
             or TASHKEEL_EXTENSION_MARKS.get(ord(ch)))
    if entry is not None:
        return entry[1]
    if unicodedata.category(ch) in ("Mn", "Me") or any(
            lo <= ord(ch) <= hi for lo, hi in _TASHKEEL_UNKNOWN_RANGES):
        return "unknown"
    return None


def _tashkeel_word_rows(word):
    """Scan one word: per base letter, its marks in order, plus the
    shadda+vowel ligatures the word carries. Tatweel (U+0640) is
    transparent — it stretches the previous letter, it is not a base
    and it does not reset the base a mark attaches to."""
    bases = []  # {"char", "index", "marks": [(char, kind, pos)]}
    current = None
    for pos, ch in enumerate(word):
        if ch == "\u0640":
            continue
        kind = _tashkeel_mark_kind(ch)
        if kind is not None:
            if current is None:
                bases.append({"char": None, "index": pos,
                              "marks": [(ch, kind, pos)]})
                current = bases[-1]
            else:
                current["marks"].append((ch, kind, pos))
            continue
        current = {"char": ch, "index": pos, "marks": []}
        bases.append(current)
    ligatures = []
    for base in bases:
        if base["char"] is None:
            continue
        kinds = [kind for _, kind, _ in base["marks"]]
        if "shadda" not in kinds:
            continue
        for ch, kind, _ in base["marks"]:
            if kind in ("vowel", "tanween", "alef"):
                lig = shadda_ligature(ch)
                if lig is not None:
                    ligatures.append({
                        "base": base["char"], "vowel": ch,
                        "ligature": lig,
                        "ligature_cp": "U+%04X" % ord(lig)})
    return bases, ligatures


def _tashkeel_line_findings(text, line_index):
    """Findings for one caption line, re-derived from the raw text
    every time, so a hand-edited derived value cannot pass."""
    findings = []

    def add(code, message, hint):
        findings.append({"line": line_index, "code": code,
                         "severity": "error", "message": message,
                         "hint": hint})

    text = str(text)
    if not text.strip():
        add("tashkeel-empty-line", "caption line is empty",
            "drop the empty line or give it its caption text")
        return findings
    for word in text.split():
        bases, _ = _tashkeel_word_rows(word)
        for base in bases:
            if base["char"] is None:
                for ch, kind, _ in base["marks"]:
                    name = tashkeel_mark_name(ch) or "U+%04X" % ord(ch)
                    if kind == "unknown":
                        add("tashkeel-unknown-mark",
                            "mark U+%04X at the start of word %r is "
                            "not in the 14-mark tashkeel table"
                            % (ord(ch), word),
                            "check the mark against the tashkeel "
                            "table — an unlisted combining mark is a "
                            "font gamble")
                    else:
                        add("tashkeel-leading-mark",
                            "mark %s at the start of word %r has no "
                            "base letter" % (name, word),
                            "a tashkeel mark sits on a letter — move "
                            "it after its base letter")
                continue
            if not _is_arabic_letter(base["char"]):
                for ch, kind, _ in base["marks"]:
                    if kind == "unknown":
                        continue
                    name = tashkeel_mark_name(ch) or "U+%04X" % ord(ch)
                    add("tashkeel-mark-on-non-letter",
                        "mark %s sits on %r, which is not an Arabic "
                        "letter" % (name, base["char"]),
                        "tashkeel belongs on Arabic letters only — "
                        "drop the mark or fix the base letter")
                continue
            kinds = [kind for _, kind, _ in base["marks"]]
            vocalisations = [k for k in kinds
                             if k in _TASHKEEL_VOCALISATION_KINDS]
            if len(vocalisations) > 1:
                add("tashkeel-double-vocalisation",
                    "base %r carries two vocalisations in word %r"
                    % (base["char"], word),
                    "one base letter takes one vocalisation — keep "
                    "the one the recitation needs and drop the other")
            if kinds.count("shadda") > 1:
                add("tashkeel-double-shadda",
                    "base %r carries two shaddas in word %r"
                    % (base["char"], word),
                    "one shadda per base letter — drop the duplicate")
            if "shadda" in kinds and vocalisations:
                first_vowel = next(
                    i for i, k in enumerate(kinds)
                    if k in _TASHKEEL_VOCALISATION_KINDS)
                first_shadda = kinds.index("shadda")
                if first_vowel < first_shadda:
                    add("tashkeel-shadda-after-vowel",
                        "base %r has its vowel before its shadda in "
                        "word %r" % (base["char"], word),
                        "canonical order is shadda first, then the "
                        "vowel — that is the order the U+FC5E–U+FC63 "
                        "ligatures are defined for")
            for ch, kind, _ in base["marks"]:
                if kind == "unknown":
                    add("tashkeel-unknown-mark",
                        "mark U+%04X on base %r is not in the "
                        "14-mark tashkeel table" % (ord(ch),
                                                    base["char"]),
                        "check the mark against the tashkeel table — "
                        "an unlisted combining mark is a font gamble")
    return findings


def tashkeel_plan(lines):
    """Plan tashkeel validation for a track of caption lines.

    ``lines`` is a list of dicts {"text": ...} or plain strings. The
    plan derives per line: per-word base letters with their marks in
    order, the shadda+vowel ligatures the line carries (U+FC5E–
    U+FC63), and the findings. Errors block shipping. A single dict
    or string is accepted as a one-line plan.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    rows_out, findings = [], []
    for i, raw in enumerate(lines):
        text = str(raw.get("text", "")) if isinstance(raw, dict) \
            else str(raw)
        line_findings = _tashkeel_line_findings(text, i)
        findings.extend(line_findings)
        words_out = []
        ligatures = []
        for word in text.split():
            bases, word_ligatures = _tashkeel_word_rows(word)
            ligatures.extend(word_ligatures)
            words_out.append({
                "word": word,
                "bases": [{"char": b["char"],
                           "marks": [tashkeel_mark_name(c)
                                     or "U+%04X" % ord(c)
                                     for c, _, _ in b["marks"]]}
                          for b in bases]})
        rows_out.append({
            "index": i, "text": text, "words": words_out,
            "marks": sum(len(b["marks"]) for w in words_out
                         for b in w["bases"]),
            "ligatures": ligatures,
            "findings": line_findings,
        })
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "tashkeel", "lines": rows_out,
            "findings": findings,
            "marks": sum(r["marks"] for r in rows_out),
            "ligatures": sum(len(r["ligatures"]) for r in rows_out),
            "errors": errors, "warnings": warnings, "ok": errors == 0}


def tashkeel_check(plan):
    """Validate a :func:`tashkeel_plan` dict; findings are re-derived
    from the stored line texts, never trusted from the plan's own
    findings list."""
    if not isinstance(plan, dict) or plan.get("kind") != "tashkeel":
        raise ValueError("not a tashkeel_plan dict")
    findings = []
    for line in plan.get("lines", []):
        findings.extend(_tashkeel_line_findings(
            line.get("text", ""), line.get("index", 0)))
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    marks = 0
    ligatures = 0
    for line in plan.get("lines", []):
        for word in str(line.get("text", "")).split():
            bases, word_ligatures = _tashkeel_word_rows(word)
            ligatures += len(word_ligatures)
            marks += sum(len(b["marks"]) for b in bases)
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "marks": marks,
            "ligatures": ligatures,
            "lines": len(plan.get("lines", []))}


def tashkeel_report(plan):
    """Gate result + per-code counts for one tashkeel plan."""
    result = tashkeel_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = tashkeel_text(plan)
    return result


def tashkeel_text(plan):
    """One-line summary + one line per finding."""
    result = tashkeel_check(plan)
    lines = ["tashkeel: %d mark(s), %d ligature(s) in %d line(s), "
             "%d error(s), %d warning(s) — %s"
             % (result["marks"], result["ligatures"],
                result["lines"], result["errors"],
                result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("line %d [%s] %s"
                     % (f["line"], f["code"], f["message"]))
    return "\n".join(lines)


# ------------------------------------------- Lyric alignment: align-then-render
# iLyrics model (x96x64/iLyrics, Apache-2.0 — model + rules only, no code
# copied): alignment first, rendering second. A recording + plain lyrics
# go through forced alignment; every word's timing is either ALIGNED
# (measured from the audio) or PLACED (fallback timing for a line the
# aligner could not resolve). Placed lines are reported in the alignment
# report — never silently faked as aligned — and they fill steadily
# across the line instead of word by word. The render stage reads this
# plan (the inspectable word-timed intermediate) and nothing else, so a
# lyric video cannot ship with timings nobody checked. On screen each
# aligned word fills 0..1 across its sung span and lifts as it finishes;
# a placed word never lifts — it has no reliable sung moment.
LYRIC_ALIGN_SOURCES = ("aligned", "placed")
LYRIC_FILL_LIFT_PX = 12.0       # how far a finished word lifts
LYRIC_FILL_MAX_LIFT_PX = 24.0   # a lift above this is a layout error
LYRIC_FILL_LIFT_S = 0.15        # lift ramps over the last 0.15 s sung


def _lyric_align_line_findings(rows, line_index):
    """Findings for one line's word rows; re-derived from the raw
    fields every time, so a hand-edited derived value cannot pass."""
    findings = []

    def add(code, message, hint, severity="error"):
        findings.append({"line": line_index, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    if not rows:
        add("lyric_align-missing-timings",
            "line has no word timings",
            "give every word its transcript start_s/end_s with a "
            "source; never derive timings from an even split")
        return findings
    placed = [r for r in rows if r.get("source") == "placed"]
    if len(placed) >= 2 and detect_even_split(
            [(r.get("word", ""), float(r.get("start_s", 0.0)),
              float(r.get("end_s", 0.0))) for r in placed]):
        add("lyric_align-even-split-placed",
            "placed words share one duration — the fallback "
            "timing is an even split",
            "re-align the line, or keep the placed words but give "
            "them measured (uneven) fallback spans")
    prev_end = None
    for pos, row in enumerate(rows):
        word = str(row.get("word", ""))
        source = row.get("source")
        if source is None:
            add("lyric_align-missing-source",
                "word %d %r has no timing source" % (pos, word),
                "declare 'aligned' or 'placed' for every word — an "
                "undeclared timing reads as aligned and hides faked "
                "timings")
        elif source not in LYRIC_ALIGN_SOURCES:
            add("lyric_align-unknown-source",
                "word %d %r uses unknown source %r" % (pos, word, source),
                "use one of %s" % (", ".join(LYRIC_ALIGN_SOURCES),))
        start = row.get("start_s")
        end = row.get("end_s")
        if start is None or end is None:
            add("lyric_align-missing-timings",
                "word %d %r has no start_s/end_s" % (pos, word),
                "give every word its transcript start_s/end_s; "
                "never derive timings from an even split")
            continue
        start, end = float(start), float(end)
        if end <= start:
            add("lyric_align-bad-duration",
                "word %d %r has zero/negative duration (%.2fs..%.2fs)"
                % (pos, word, start, end),
                "a sung word needs a positive span")
        if prev_end is not None and start < prev_end:
            add("lyric_align-overlap",
                "word %d %r starts at %.2fs before the previous "
                "word ends at %.2fs" % (pos, word, start, prev_end),
                "word spans must not overlap in sung order")
        prev_end = end if prev_end is None else max(prev_end, end)
        fill = str(row.get("fill", "steady" if source == "placed"
                           else "word"))
        if fill not in ("word", "steady"):
            add("lyric_align-unknown-fill",
                "word %d %r uses unknown fill %r" % (pos, word, fill),
                "use 'word' (per-word fill + lift, aligned only) "
                "or 'steady' (line fill, placed)")
        elif source == "placed" and fill == "word":
            add("lyric_align-placed-per-word-fill",
                "placed word %d %r fills word by word"
                % (pos, word),
                "a placed word has no reliable sung moment — fill "
                "the line steadily instead")
    if placed and len(placed) == len(rows):
        add("lyric_align-all-placed",
            "every word in this line is placed — the line fills "
            "steadily, word timings are fallback",
            "re-align the line when you can; shippable as steady "
            "fill",
            severity="warning")
    return findings


def _lyric_align_placed(rows_by_line):
    """The placed report, re-derived from the stored word rows."""
    placed = []
    for i, rows in enumerate(rows_by_line):
        for r in rows:
            if r.get("source") == "placed":
                placed.append({"line": i, "word": str(r.get("word", ""))})
    return placed


def lyric_align_plan(lines, lift_px=LYRIC_FILL_LIFT_PX,
                     lift_s=LYRIC_FILL_LIFT_S):
    """Plan align-then-render lyric lines with placed-not-aligned
    honesty.

    ``lines`` is a list of dicts: {"text": ..., "words": [{"word": ...,
    "start_s": ..., "end_s": ..., "source": "aligned" | "placed",
    "fill": "word" | "steady"}]}. ``source`` is mandatory per word —
    an undeclared timing is an error, never silently "aligned".
    ``fill`` defaults to "word" for aligned words (per-word fill +
    lift) and "steady" for placed words (the whole line fills
    steadily). A single dict or string is accepted as a one-line
    plan. The plan derives per word: duration_s, fill, and the
    placed report (every placed word listed); errors block shipping,
    warnings do not. ``lift_px`` must be 0..24 and ``lift_s``
    0..0.5 s.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    lift_px = float(lift_px)
    lift_s = float(lift_s)
    if lift_px < 0 or lift_px > LYRIC_FILL_MAX_LIFT_PX:
        raise ValueError("lift_px must be 0..%s"
                         % LYRIC_FILL_MAX_LIFT_PX)
    if lift_s < 0 or lift_s > 0.5:
        raise ValueError("lift_s must be 0..0.5 s")
    rows_out, findings = [], []
    for i, raw in enumerate(lines):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            words_raw = raw.get("words")
        else:
            text, words_raw = str(raw), None
        rows = []
        if words_raw:
            for pos, w in enumerate(words_raw):
                word = str(w.get("word", ""))
                source = w.get("source")
                fill = w.get("fill")
                if fill is None:
                    fill = "steady" if source == "placed" else "word"
                start = w.get("start_s")
                end = w.get("end_s")
                rows.append({
                    "index": pos, "word": word,
                    "start_s": (float(start) if start is not None
                                else None),
                    "end_s": (float(end) if end is not None else None),
                    "duration_s": (
                        float(end) - float(start)
                        if start is not None and end is not None
                        else None),
                    "source": source, "fill": str(fill),
                })
        line_findings = _lyric_align_line_findings(rows, i)
        findings.extend(line_findings)
        span = None
        starts = [r["start_s"] for r in rows
                  if r["start_s"] is not None]
        ends = [r["end_s"] for r in rows if r["end_s"] is not None]
        if starts and ends:
            span = (min(starts), max(ends))
        rows_out.append({"index": i, "text": text, "words": rows,
                         "span_s": span, "findings": line_findings})
    placed = _lyric_align_placed([r["words"] for r in rows_out])
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "lyric_align", "lift_px": lift_px,
            "lift_s": lift_s, "lines": rows_out, "placed": placed,
            "findings": findings,
            "words": sum(len(r["words"]) for r in rows_out),
            "placed_words": len(placed),
            "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def lyric_align_check(plan):
    """Validate a :func:`lyric_align_plan` dict; findings are
    re-derived from the stored word rows, never trusted from the
    plan's own findings list — including the placed report, which
    must match the placed words in the rows."""
    if not isinstance(plan, dict) or plan.get("kind") != "lyric_align":
        raise ValueError("not a lyric_align_plan dict")
    findings = []
    rows_by_line = []
    for line in plan.get("lines", []):
        rows = line.get("words", [])
        rows_by_line.append(rows)
        findings.extend(_lyric_align_line_findings(
            rows, line.get("index", 0)))
    lift_px = float(plan.get("lift_px", LYRIC_FILL_LIFT_PX))
    lift_s = float(plan.get("lift_s", LYRIC_FILL_LIFT_S))
    if lift_px < 0 or lift_px > LYRIC_FILL_MAX_LIFT_PX \
            or lift_s < 0 or lift_s > 0.5:
        findings.append({"line": 0, "code": "lyric_align-bad-lift",
                         "severity": "error",
                         "message": "lift_px %.1f / lift_s %.2f out "
                         "of range" % (lift_px, lift_s),
                         "hint": "lift_px must be 0..%s, lift_s "
                         "0..0.5 s" % LYRIC_FILL_MAX_LIFT_PX})
    stored_placed = plan.get("placed", [])
    derived_placed = _lyric_align_placed(rows_by_line)
    if sorted((p.get("line"), p.get("word")) for p in stored_placed) != \
            sorted((p.get("line"), p.get("word"))
                   for p in derived_placed):
        findings.append({"line": 0,
                         "code": "lyric_align-placed-unreported",
                         "severity": "error",
                         "message": "the stored placed report does "
                         "not match the placed words in the rows",
                         "hint": "the placed report is re-derived "
                         "from the word rows; never hand-edit it"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    words = sum(len(rows) for rows in rows_by_line)
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "words": words,
            "placed": len(derived_placed),
            "lines": len(plan.get("lines", []))}


def lyric_align_report(plan):
    """Gate result + per-code counts for one lyric-align plan."""
    result = lyric_align_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = lyric_align_text(plan)
    return result


def lyric_align_text(plan):
    """One-line summary + one line per finding."""
    result = lyric_align_check(plan)
    lines = ["lyric align: %d word(s), %d placed, %d error(s), "
             "%d warning(s) — %s"
             % (result["words"], result["placed"], result["errors"],
                result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("line %d [%s] %s"
                     % (f["line"], f["code"], f["message"]))
    return "\n".join(lines)


def lyric_fill_frame(plan, line_index, t):
    """Deterministic fill+lift frame for one lyric line at time ``t``.

    A pure function of ``t``: an aligned word fills 0..1 across its
    sung span and lifts ``lift_px`` over its last ``lift_s``, staying
    lifted once sung; a placed word fills steadily across the whole
    line span and never lifts. Returns ``{"line", "t", "words":
    [{"word", "fill", "lift_px", "state"}]}`` with state "waiting" /
    "filling" / "lifted" (aligned) or "steady" (placed). Raises
    ValueError when the plan does not pass :func:`lyric_align_check`
    — render reads alignment, never guesses.
    """
    if not isinstance(plan, dict) or plan.get("kind") != "lyric_align":
        raise ValueError("not a lyric_align_plan dict")
    result = lyric_align_check(plan)
    if not result["ok"]:
        raise ValueError(
            "lyric_align plan has %d error(s): %s"
            % (result["errors"], ", ".join(sorted(
                {f["code"] for f in result["findings"]
                 if f["severity"] == "error"}))))
    lines = plan.get("lines", [])
    if line_index < 0 or line_index >= len(lines):
        raise IndexError("line_index out of range")
    rows = lines[line_index].get("words", [])
    t = float(t)
    starts = [r["start_s"] for r in rows if r.get("start_s") is not None]
    ends = [r["end_s"] for r in rows if r.get("end_s") is not None]
    span_start, span_end = min(starts), max(ends)
    lift_px = float(plan.get("lift_px", LYRIC_FILL_LIFT_PX))
    lift_s = float(plan.get("lift_s", LYRIC_FILL_LIFT_S))
    out = []
    for r in rows:
        word = str(r.get("word", ""))
        start = float(r["start_s"])
        end = float(r["end_s"])
        if r.get("source") == "placed":
            if span_end > span_start:
                fill = min(1.0, max(0.0, (t - span_start)
                                    / (span_end - span_start)))
            else:
                fill = 0.0
            out.append({"word": word, "fill": round(fill, 4),
                        "lift_px": 0.0, "state": "steady"})
            continue
        if t < start:
            fill, lift, state = 0.0, 0.0, "waiting"
        elif t < end:
            fill = (t - start) / (end - start) if end > start else 1.0
            if lift_s > 0:
                lift = lift_px * min(1.0, max(
                    0.0, (t - (end - lift_s)) / lift_s))
            else:
                lift = 0.0
            state = "filling"
        else:
            fill, lift, state = 1.0, lift_px, "lifted"
        out.append({"word": word, "fill": round(fill, 4),
                    "lift_px": round(lift, 4), "state": state})
    return {"line": line_index, "t": t, "words": out}


# ------------------------------------------- Lyric story contract + look gate
# Model: BalRpehh/lyric-code-video (STUDIED 212, MIT) — the story.json
# contract (word ranges "w", "err" squiggles, "hl" highlights,
# autocomplete/glitch/bug events, zoom-out windows, 15-preset style
# objects) + its look check (render --preview: six stills + an 8 s
# preview before the final render); contact-sheet QA after a code
# render: alesha-pro/tools lyric-music-video (STUDIED 213, MIT);
# delivery-probe pass criteria: iamaanahmad/agents-video-editing-skills
# video-qa probe.py (STUDIED 214, MIT). Model + contracts only — no
# code copied from any of the three repos. The Pen's own lyric timing
# (beat_sync / lyric_align / arabic_kinetic) already supplies word
# times; this family gates the story that carries them: every word
# keeps its own start/end, typing follows each word's own timing
# (never an even spread over the phrase), and the final render waits
# for the look sheet + preview to be approved.
LYRIC_STORY_PRESETS = (
    ("vscode-dark", "VS Code dark"),
    ("glitch", "glitch"),
    ("light", "light"),
    ("dracula", "Dracula"),
    ("nord", "Nord"),
    ("gruvbox", "Gruvbox"),
    ("monokai", "Monokai"),
    ("synthwave", "synthwave"),
    ("cyberpunk", "cyberpunk"),
    ("macos", "macOS window"),
    ("pastel", "pastel"),
    ("terminal", "terminal"),
    ("matrix", "Matrix"),
    ("amber-crt", "amber CRT"),
    ("vim", "Vim"),
)
LYRIC_STORY_PRESET_SLUGS = frozenset(s for s, _ in LYRIC_STORY_PRESETS)
LYRIC_STORY_DEFAULT_PRESET = "vscode-dark"
LYRIC_STORY_EVENT_KINDS = frozenset(("autocomplete", "glitch", "bug"))
LYRIC_STORY_STYLE_KEYS = frozenset((
    "background", "text_color", "highlight_color", "font", "font_px",
    "window", "caret_color", "line_spacing"))
LYRIC_STORY_LOOK_STILLS = 6
LYRIC_STORY_PREVIEW_MIN_S = 8.0
LYRIC_STORY_WORD_MIN_S = 0.08
LYRIC_STORY_GUARANTEES = (
    ("words", "every word has an id and its own start/end inside "
     "its chunk, in order, never overlapping"),
    ("marks", "highlights and squiggles name real words of their "
     "chunk"),
    ("events", "events are known kinds inside their chunk; zoom "
     "windows sit inside the film and never overlap"),
    ("typing", "typing follows each word's own timing, never an "
     "even spread over the phrase"),
    ("style", "the preset is one of the 15 and style overrides use "
     "only known keys"),
    ("look", "the final render passes the look gate: 6 stills, an "
     "8 s preview, approved"),
)


def _lyric_story_num(value, default=None):
    """A float, or *default* when the value is missing or not a number."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _lyric_story_findings(story):
    """Findings for a normalised lyric-story dict (shared by the plan
    and the check, so the check re-derives them instead of trusting
    the plan's own list)."""
    findings = []

    def add(code, severity, message, hint, chunk=None, word=None):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "chunk": chunk, "word": word})

    title = story.get("title", "")
    if not isinstance(title, str) or not title.strip():
        add("lyric-story-no-title", "error", "story has no title",
            "name the song/story in 'title'")
    duration = _lyric_story_num(story.get("duration_s"), 0.0) or 0.0
    if duration <= 0:
        add("lyric-story-bad-duration", "error",
            "duration_s is %s, not a positive number" % (duration,),
            "give the story its song duration in seconds")
    preset = story.get("preset")
    if preset is None:
        add("lyric-story-preset-default", "warning",
            "no preset declared; using '%s'"
            % LYRIC_STORY_DEFAULT_PRESET,
            "declare one of the 15 presets in 'preset'")
    elif preset not in LYRIC_STORY_PRESET_SLUGS:
        add("lyric-story-unknown-preset", "error",
            "preset %r is not one of the 15" % (preset,),
            "pick one of the 15 preset slugs, e.g. 'vscode-dark'")
    chunks = story.get("chunks", []) or []
    if not chunks:
        add("lyric-story-no-chunks", "error", "story has no chunks",
            "split the lyrics into chunks with word ranges")
    prev_chunk_end = None
    for ci, chunk in enumerate(chunks):
        cid = chunk.get("id") or "chunk %d" % ci
        cstart = _lyric_story_num(chunk.get("start_s"))
        cend = _lyric_story_num(chunk.get("end_s"))
        if cstart is None or cend is None:
            add("lyric-story-chunk-no-times", "error",
                "chunk %r has no start_s/end_s" % (cid,),
                "give every chunk its start_s/end_s",
                chunk=cid)
            cstart = cstart if cstart is not None else 0.0
            cend = cend if cend is not None else 0.0
        elif cstart < 0 or cend <= cstart or (
                duration > 0 and cend > duration):
            add("lyric-story-chunk-outside", "error",
                "chunk %r spans %.2f-%.2f s, outside the %.2f s film"
                % (cid, cstart, cend, duration),
                "keep every chunk inside 0..duration_s",
                chunk=cid)
        if prev_chunk_end is not None and cstart < prev_chunk_end:
            add("lyric-story-chunk-overlap", "error",
                "chunk %r starts at %.2f s, before the previous "
                "chunk ends at %.2f s" % (cid, cstart, prev_chunk_end),
                "order chunks by time with no overlap",
                chunk=cid)
        prev_chunk_end = max(prev_chunk_end or 0.0, cend)
        words = chunk.get("words", []) or []
        if not words:
            add("lyric-story-chunk-no-words", "error",
                "chunk %r has no words" % (cid,),
                "give every chunk its word ranges ('w')",
                chunk=cid)
        word_ids = set()
        prev_word_end = None
        for wi, w in enumerate(words):
            wid = w.get("id")
            if not wid:
                add("lyric-story-word-no-id", "error",
                    "chunk %r word %d has no id" % (cid, wi),
                    "give every word an id; highlights and "
                    "squiggles refer to words by id",
                    chunk=cid)
            elif wid in word_ids:
                add("lyric-story-word-duplicate-id", "error",
                    "chunk %r repeats word id %r" % (cid, wid),
                    "give every word a unique id",
                    chunk=cid, word=wid)
            else:
                word_ids.add(wid)
            wstart = _lyric_story_num(w.get("start_s"))
            wend = _lyric_story_num(w.get("end_s"))
            if wstart is None or wend is None:
                add("lyric-story-word-no-times", "error",
                    "chunk %r word %r has no start_s/end_s"
                    % (cid, wid),
                    "give every word its transcript start_s/end_s; "
                    "never derive timings from an even split",
                    chunk=cid, word=wid)
                continue
            if wend <= wstart:
                add("lyric-story-word-bad-span", "error",
                    "chunk %r word %r spans %.2f-%.2f s"
                    % (cid, wid, wstart, wend),
                    "every word needs end_s after start_s",
                    chunk=cid, word=wid)
            elif wstart < cstart or wend > cend:
                add("lyric-story-word-outside-chunk", "error",
                    "chunk %r word %r spans %.2f-%.2f s, outside "
                    "its chunk %.2f-%.2f s"
                    % (cid, wid, wstart, wend, cstart, cend),
                    "keep every word range inside its chunk",
                    chunk=cid, word=wid)
            if prev_word_end is not None and wstart < prev_word_end:
                add("lyric-story-word-overlap", "error",
                    "chunk %r word %r starts at %.2f s, before the "
                    "previous word ends at %.2f s"
                    % (cid, wid, wstart, prev_word_end),
                    "order words by time with no overlap",
                    chunk=cid, word=wid)
            if wend > wstart and wend - wstart < LYRIC_STORY_WORD_MIN_S:
                add("lyric-story-word-very-short", "warning",
                    "chunk %r word %r lasts %.2f s, too fast to "
                    "type and read" % (cid, wid, wend - wstart),
                    "a word under %.2f s is unreadable; check the "
                    "alignment" % LYRIC_STORY_WORD_MIN_S,
                    chunk=cid, word=wid)
            if prev_word_end is None or wend > prev_word_end:
                prev_word_end = wend
        for hid in chunk.get("highlights", []) or []:
            if hid not in word_ids:
                add("lyric-story-highlight-unknown-word", "error",
                    "chunk %r highlights word %r, which is not one "
                    "of its words" % (cid, hid),
                    "highlight only words the chunk actually has",
                    chunk=cid, word=hid)
        for sid in chunk.get("squiggles", []) or []:
            if sid not in word_ids:
                add("lyric-story-squiggle-unknown-word", "error",
                    "chunk %r squiggles word %r, which is not one "
                    "of its words" % (cid, sid),
                    "squiggle only words the chunk actually has",
                    chunk=cid, word=sid)
        typing = chunk.get("typing", "per-word")
        if typing == "even":
            add("lyric-story-typing-even-spread", "error",
                "chunk %r types its words on an even spread over "
                "the phrase" % (cid,),
                "set typing to 'per-word' so each word types on "
                "its own start/end",
                chunk=cid)
        elif typing != "per-word":
            add("lyric-story-typing-unknown", "error",
                "chunk %r typing %r is neither 'per-word' nor "
                "'even'" % (cid, typing),
                "declare typing 'per-word'",
                chunk=cid)
        for ev in chunk.get("events", []) or []:
            kind = ev.get("kind")
            at = _lyric_story_num(ev.get("at_s"))
            if kind not in LYRIC_STORY_EVENT_KINDS:
                add("lyric-story-event-unknown-kind", "error",
                    "chunk %r event kind %r is not one of "
                    "autocomplete/glitch/bug" % (cid, kind),
                    "use autocomplete, glitch or bug",
                    chunk=cid)
            if at is None or at < cstart or at > cend:
                add("lyric-story-event-outside", "error",
                    "chunk %r event %r at %s s sits outside its "
                    "chunk %.2f-%.2f s" % (cid, kind, at, cstart, cend),
                    "place every event inside its chunk",
                    chunk=cid)
        prev_zoom_end = None
        for z in chunk.get("zoom_outs", []) or []:
            zstart = _lyric_story_num(z.get("start_s"))
            zend = _lyric_story_num(z.get("end_s"))
            if zstart is None or zend is None or zend <= zstart \
                    or zstart < 0 or (duration > 0 and zend > duration):
                add("lyric-story-zoom-outside", "error",
                    "chunk %r zoom window %s-%s s sits outside the "
                    "film" % (cid, z.get("start_s"), z.get("end_s")),
                    "keep every zoom-out window inside 0..duration_s",
                    chunk=cid)
            elif prev_zoom_end is not None and zstart < prev_zoom_end:
                add("lyric-story-zoom-overlap", "error",
                    "chunk %r zoom window starts at %.2f s, before "
                    "the previous one ends at %.2f s"
                    % (cid, zstart, prev_zoom_end),
                    "order zoom-out windows by time with no overlap",
                    chunk=cid)
            if zend is not None and (prev_zoom_end is None
                                     or zend > prev_zoom_end):
                prev_zoom_end = zend
    for key in (story.get("style", {}) or {}):
        if key not in LYRIC_STORY_STYLE_KEYS:
            add("lyric-story-style-unknown-key", "error",
                "style override %r is not a known style key" % (key,),
                "override only %s"
                % ", ".join(sorted(LYRIC_STORY_STYLE_KEYS)))
    look = story.get("look")
    final = bool(story.get("final_render", False))
    if look is None:
        if final:
            add("lyric-story-look-missing", "error",
                "final render requested with no look sheet — render "
                "%d stills + a %.0f s preview first"
                % (LYRIC_STORY_LOOK_STILLS, LYRIC_STORY_PREVIEW_MIN_S),
                "run the look check (render --preview) and approve "
                "it before the final render")
        else:
            add("lyric-story-look-pending", "warning",
                "look sheet not rendered yet — render %d stills + "
                "a %.0f s preview before the final render"
                % (LYRIC_STORY_LOOK_STILLS, LYRIC_STORY_PREVIEW_MIN_S),
                "run the look check before the final render")
    else:
        stills = look.get("stills", []) or []
        if len(stills) < LYRIC_STORY_LOOK_STILLS:
            add("lyric-story-look-few-stills", "error",
                "look sheet has %d still(s), need %d"
                % (len(stills), LYRIC_STORY_LOOK_STILLS),
                "render %d stills across the film"
                % LYRIC_STORY_LOOK_STILLS)
        for t in stills:
            tv = _lyric_story_num(t)
            if tv is None or tv < 0 or (duration > 0 and tv > duration):
                add("lyric-story-look-still-outside", "error",
                    "look still at %s s sits outside the %.2f s film"
                    % (t, duration),
                    "place every look still inside 0..duration_s")
        preview = _lyric_story_num(look.get("preview_s"))
        if preview is None or preview < LYRIC_STORY_PREVIEW_MIN_S:
            add("lyric-story-look-short-preview", "error",
                "look preview is %s s, need at least %.0f s"
                % (preview, LYRIC_STORY_PREVIEW_MIN_S),
                "render a preview of at least %.0f s"
                % LYRIC_STORY_PREVIEW_MIN_S)
        if not look.get("approved", False):
            add("lyric-story-look-not-approved", "error",
                "look sheet + preview are not approved yet",
                "approve the look sheet before the final render")
    return findings


def _lyric_story_normalise(story):
    """Normalise a raw story.json-style dict into the plan's stored
    shape; findings are computed from this shape, never from the raw
    dict, so the check can re-derive them."""
    if not isinstance(story, dict):
        raise ValueError("story must be a dict")
    chunks = []
    for ci, raw in enumerate(story.get("chunks", []) or []):
        raw = raw if isinstance(raw, dict) else {}
        words = []
        for w in raw.get("words", []) or []:
            w = w if isinstance(w, dict) else {}
            words.append({
                "id": w.get("id"),
                "text": str(w.get("text", "")),
                "start_s": _lyric_story_num(w.get("start_s")),
                "end_s": _lyric_story_num(w.get("end_s"))})
        events = []
        for e in raw.get("events", []) or []:
            e = e if isinstance(e, dict) else {}
            events.append({"kind": str(e.get("kind", "")),
                           "at_s": _lyric_story_num(e.get("at_s"))})
        zooms = []
        for z in raw.get("zoom_outs", []) or []:
            z = z if isinstance(z, dict) else {}
            zooms.append({
                "start_s": _lyric_story_num(z.get("start_s")),
                "end_s": _lyric_story_num(z.get("end_s"))})
        chunks.append({
            "index": ci,
            "id": str(raw.get("id", "chunk %d" % ci)),
            "start_s": _lyric_story_num(raw.get("start_s")),
            "end_s": _lyric_story_num(raw.get("end_s")),
            "words": words,
            "highlights": list(raw.get("highlights", []) or []),
            "squiggles": list(raw.get("squiggles", []) or []),
            "events": events,
            "zoom_outs": zooms,
            "typing": str(raw.get("typing", "per-word"))})
    look = story.get("look")
    if isinstance(look, dict):
        look = {"stills": [_lyric_story_num(t) for t in
                           look.get("stills", []) or []],
                "preview_s": _lyric_story_num(look.get("preview_s")),
                "approved": bool(look.get("approved", False))}
    else:
        look = None
    return {
        "title": str(story.get("title", "")),
        "duration_s": _lyric_story_num(story.get("duration_s"), 0.0)
        or 0.0,
        "preset": story.get("preset"),
        "chunks": chunks,
        "style": dict(story.get("style", {}) or {}),
        "look": look,
        "final_render": bool(story.get("final_render", False))}


def lyric_story_plan(story, final_render=None):
    """Plan a lyric story contract (story.json) for a lyric video.

    ``story`` is a dict: {"title", "duration_s", "preset" (one of the
    15 slugs, default vscode-dark), "chunks": [{"id", "start_s",
    "end_s", "words": [{"id", "text", "start_s", "end_s"}],
    "highlights": [word ids], "squiggles": [word ids], "events":
    [{"kind": autocomplete/glitch/bug, "at_s"}], "zoom_outs":
    [{"start_s", "end_s"}], "typing": "per-word"}], "style":
    {known override keys}, "look": {"stills": [times], "preview_s",
    "approved": bool}, "final_render": bool}. ``final_render`` here
    overrides the story's own flag. Errors block shipping; warnings
    do not. A word's typing follows its own start/end — never an even
    spread over the phrase — and the final render waits for the look
    gate: 6 stills, an 8 s preview, approved.
    """
    normalised = _lyric_story_normalise(story)
    if final_render is not None:
        normalised["final_render"] = bool(final_render)
    findings = _lyric_story_findings(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    normalised.update({
        "kind": "lyric_story", "findings": findings,
        "words": sum(len(c["words"]) for c in normalised["chunks"]),
        "errors": errors, "warnings": warnings,
        "ok": errors == 0})
    return normalised


def lyric_story_check(plan):
    """Validate a :func:`lyric_story_plan` dict; findings are
    re-derived from the stored story, never trusted from the plan's
    own findings list."""
    if not isinstance(plan, dict) or plan.get("kind") != "lyric_story":
        raise ValueError("not a lyric_story_plan dict")
    findings = _lyric_story_findings(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    words = sum(len(c.get("words", []))
                for c in plan.get("chunks", []))
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "words": words,
            "chunks": len(plan.get("chunks", [])),
            "coverage": lyric_story_coverage()}


def lyric_story_report(plan):
    """Gate result + per-code counts for one lyric-story plan."""
    result = lyric_story_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = lyric_story_text(plan)
    return result


def lyric_story_text(plan):
    """One-line summary + one line per finding."""
    result = lyric_story_check(plan)
    lines = ["lyric story: %d chunk(s), %d word(s), %d error(s), "
             "%d warning(s) — %s"
             % (result["chunks"], result["words"], result["errors"],
                result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def lyric_story_coverage():
    """The six lyric-story guarantees, all enforced by this gate,
    plus the honest pipeline coverage behind them: the story contract
    and the look gate are covered; prepare (transcription) and the
    render engine are only partial (the Pen aligns words and renders
    per-frame, it does not transcribe audio or port engine.js);
    the 15 presets are named but rendered only by recipe; tap-along
    manual timing is not in the Pen at all."""
    return {"total": len(LYRIC_STORY_GUARANTEES),
            "enforced": len(LYRIC_STORY_GUARANTEES),
            "guarantees": [g[0] for g in LYRIC_STORY_GUARANTEES],
            "pipeline": [
                {"stage": "prepare", "status": "partial",
                 "note": "Pen aligns words (beat_sync/lyric_align); "
                 "Whisper transcription stays outside"},
                {"stage": "story_contract", "status": "covered",
                 "note": "lyric_story_plan/check gates the story.json "
                 "contract"},
                {"stage": "look_gate", "status": "covered",
                 "note": "6 stills + 8 s preview + approval gate the "
                 "final render"},
                {"stage": "engine", "status": "partial",
                 "note": "Pen renders per-frame from plans; no JS "
                 "engine.js port"},
                {"stage": "presets", "status": "recipe",
                 "note": "15 preset slugs named; style keys gated, "
                 "presets not rendered"},
                {"stage": "tap_along", "status": "new",
                 "note": "no tap-along manual timing in the Pen"}]}
