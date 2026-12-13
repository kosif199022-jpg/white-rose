"""Delivery consensus for Living Pen video/audio output.

The delivery values the whole montage school agrees on (verified in the
deep analysis of the montage skills and rebuilt in
``deep/books/02-montage-editing.md``):

- loudness ``-14 LUFS`` integrated, true peak ``-1 dBTP``
- music bed ``-18 dB`` under speech
- video H.264, pixel format ``yuv420p``
- captions: at most 42 characters per line, at most 2 lines,
  each caption on screen 1-7 seconds

:func:`check_delivery` validates a delivery spec against these values and
returns the list of violations (empty means the delivery passes).
"""

from __future__ import annotations

# --- Audio ---------------------------------------------------------------
LOUDNESS_LUFS = -14.0        # integrated loudness target
TRUE_PEAK_DBTP = -1.0        # true-peak ceiling
MUSIC_UNDER_SPEECH_DB = -18.0  # music bed level relative to speech

# --- Video ---------------------------------------------------------------
VIDEO_CODEC = "h264"
VIDEO_PIX_FMT = "yuv420p"

# --- Captions ------------------------------------------------------------
CAPTION_MAX_CHARS = 42       # characters per line
CAPTION_MAX_LINES = 2        # lines per caption
CAPTION_MIN_SECONDS = 1.0    # shortest time on screen
CAPTION_MAX_SECONDS = 7.0    # longest time on screen


def delivery_spec():
    """Return the canonical delivery spec as a plain dict."""
    return {
        "loudness_lufs": LOUDNESS_LUFS,
        "true_peak_dbtp": TRUE_PEAK_DBTP,
        "music_under_speech_db": MUSIC_UNDER_SPEECH_DB,
        "codec": VIDEO_CODEC,
        "pix_fmt": VIDEO_PIX_FMT,
        "caption_max_chars": CAPTION_MAX_CHARS,
        "caption_max_lines": CAPTION_MAX_LINES,
        "caption_min_seconds": CAPTION_MIN_SECONDS,
        "caption_max_seconds": CAPTION_MAX_SECONDS,
    }


def check_caption(caption):
    """Validate one caption ``{"text": str, "duration_s": float}``.

    Returns a list of violation strings (empty when valid).
    """
    violations = []
    text = caption.get("text", "")
    lines = text.split("\n")
    if len(lines) > CAPTION_MAX_LINES:
        violations.append(
            f"caption has {len(lines)} lines (max {CAPTION_MAX_LINES})")
    for line in lines:
        if len(line) > CAPTION_MAX_CHARS:
            violations.append(
                f"caption line of {len(line)} chars "
                f"(max {CAPTION_MAX_CHARS}): {line[:30]!r}...")
    duration = caption.get("duration_s")
    if duration is not None:
        if duration < CAPTION_MIN_SECONDS:
            violations.append(
                f"caption on screen {duration}s "
                f"(min {CAPTION_MIN_SECONDS}s)")
        if duration > CAPTION_MAX_SECONDS:
            violations.append(
                f"caption on screen {duration}s "
                f"(max {CAPTION_MAX_SECONDS}s)")
    return violations


def check_delivery(spec):
    """Validate a delivery spec dict against the consensus.

    Recognised keys: ``loudness_lufs``, ``true_peak_dbtp``,
    ``music_under_speech_db``, ``codec``, ``pix_fmt``, ``captions``
    (a list of caption dicts, see :func:`check_caption`).
    Missing keys are ignored; present keys must match the consensus
    (loudness/peak/music are ceilings — quieter is allowed, louder is not).

    Returns a list of violation strings; an empty list means PASS.
    """
    violations = []
    loudness = spec.get("loudness_lufs")
    if loudness is not None and loudness > LOUDNESS_LUFS:
        violations.append(
            f"loudness {loudness} LUFS exceeds {LOUDNESS_LUFS} LUFS")
    peak = spec.get("true_peak_dbtp")
    if peak is not None and peak > TRUE_PEAK_DBTP:
        violations.append(
            f"true peak {peak} dBTP exceeds {TRUE_PEAK_DBTP} dBTP")
    music = spec.get("music_under_speech_db")
    if music is not None and music > MUSIC_UNDER_SPEECH_DB:
        violations.append(
            f"music bed {music} dB is louder than "
            f"{MUSIC_UNDER_SPEECH_DB} dB under speech")
    codec = spec.get("codec")
    if codec is not None and codec != VIDEO_CODEC:
        violations.append(f"codec {codec!r} is not {VIDEO_CODEC!r}")
    pix_fmt = spec.get("pix_fmt")
    if pix_fmt is not None and pix_fmt != VIDEO_PIX_FMT:
        violations.append(f"pixel format {pix_fmt!r} is not {VIDEO_PIX_FMT!r}")
    for caption in spec.get("captions", []):
        violations.extend(check_caption(caption))
    return violations


def passes(spec):
    """True when *spec* has no delivery violations."""
    return not check_delivery(spec)
