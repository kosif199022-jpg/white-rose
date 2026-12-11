"""Mix prepared music, SFX and optional dialogue to stereo PCM from a cue plan."""

import argparse
from array import array
from io import BytesIO
import json
from pathlib import Path
import sys
import wave

from .foleychamber_wav import RATES, _open_regular
from .reelcue import _num, reelcue_compile

MAX_SECONDS = 60
MAX_CUES = 32
MAX_SAMPLE_WORK = 6_000_000
_FATAL = ("bad_cues", "bad_tempos", "bad_dialogue", "duplicate_cues", "timeline_outside")


def _read_stem(path, rate, expected):
    with _open_regular(path) as src, wave.open(src, "rb") as pcm:
        channels = pcm.getnchannels()
        if channels not in (1, 2) or (pcm.getsampwidth(), pcm.getframerate()) != (2, rate):
            raise ValueError("Supply mono or stereo PCM16 at the output sample rate")
        if pcm.getnframes() != expected:
            raise ValueError("WAV has to match its declared sample duration; no trim or resample")
        raw = pcm.readframes(expected)
    if len(raw) != expected * channels * 2:
        raise ValueError("Truncated PCM input")
    values = array("h")
    values.frombytes(raw)
    if sys.byteorder != "little":
        values.byteswap()
    return channels, values


def _ranges(rows, cue_id, rate):
    spans = []
    for start, end in sorted((round(row["start_s"] * rate), round(row["end_s"] * rate))
                             for row in rows if row["cue"] == cue_id and row["ducked"]):
        if end <= start:
            continue
        if spans and start <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(spans[-1][1], end))
        else:
            spans.append((start, end))
    return spans


def render(job, stems, rate=48000, voice=None):
    """Return PCM16 stereo bytes from declared audio only; no tempo or pitch change."""
    if not isinstance(job, dict) or not isinstance(stems, dict):
        raise ValueError("Supply a ReelCue scene and cue-to-WAV mapping")
    if type(rate) is not int or rate not in RATES:
        raise ValueError("Unsupported ReelCue sample rate")
    duration = _num(job.get("duration_s"), "duration_s")
    if not 0 < duration <= MAX_SECONDS:
        raise ValueError("ReelCue WAV supports scenes up to 60 seconds")
    cues = job.get("cues")
    if not isinstance(cues, list) or not 1 <= len(cues) <= MAX_CUES:
        raise ValueError("ReelCue WAV needs 1–32 declared cues")
    for key in ("dialogue", "captions"):
        if job.get(key) is not None and (not isinstance(job[key], list) or len(job[key]) > 128):
            raise ValueError(f"ReelCue WAV supports up to 128 {key} rows")
    for row in cues:
        if not isinstance(row, dict):
            raise ValueError("ReelCue cue must be a mapping")
        hits = row.get("hit_points")
        if hits is not None and (not isinstance(hits, list) or len(hits) > 256):
            raise ValueError("ReelCue WAV supports up to 256 hit points per cue")
    compiled = reelcue_compile(job.get("title"), cues, duration, fps=job.get("fps", 24),
                               dialogue=job.get("dialogue"), captions=job.get("captions"))
    issues = [name for name in _FATAL if compiled["stats"][name]]
    if issues:
        raise ValueError("Invalid ReelCue scene: " + ", ".join(issues))
    rows = compiled["cues"]
    if set(stems) != {row["id"] for row in rows}:
        raise ValueError("Supply exactly one WAV per cue ID")
    total = round(duration * rate)
    spans = [(round(row["start_s"] * rate), round(row["end_s"] * rate)) for row in rows]
    if total < 1 or any(not 0 <= a < b <= total for a, b in spans):
        raise ValueError("All cues must fit the output and contain at least one sample")
    if sum(b-a for a, b in spans) + (total if voice else 0) > MAX_SAMPLE_WORK:
        raise ValueError("ReelCue scene exceeds the local render budget")

    mix = array("d", [0.0]) * (total * 2)
    if voice is not None:
        channels, direct = _read_stem(voice, rate, total)
        for i in range(total):
            mix[2*i] = direct[channels*i]
            mix[2*i+1] = direct[channels*i+channels-1]

    for row, (start, end) in zip(rows, spans):
        count = end-start
        channels, values = _read_stem(stems[row["id"]], rate, count)
        gain = 10 ** (row["gain_db"] / 20)
        duck = 10 ** (row["duck_db"] / 20)
        fade_in, fade_out = (round(rate * row[k]) for k in ("fade_in_s", "fade_out_s"))
        reductions = _ranges(compiled["ducking"], row["id"], rate)
        index = 0
        for i in range(count):
            t = start+i
            scale = gain
            if i < fade_in:
                scale *= i / max(1, fade_in-1)
            remaining = count-1-i
            if remaining < fade_out:
                scale *= remaining / max(1, fade_out-1)
            while index < len(reductions) and t >= reductions[index][1]:
                index += 1
            if index < len(reductions):
                a, b = reductions[index]
                if a <= t < b:
                    # A short ramp inside each merged dialogue window avoids hard cuts.
                    ramp = min(round(.015*rate), (b-a-1)//2)
                    strength = min(1.0, (t-a)/ramp, (b-1-t)/ramp) if ramp else 1.0
                    scale *= 1.0 - strength * (1.0-duck)
            mix[2*t] += values[channels*i] * scale
            mix[2*t+1] += values[channels*i+channels-1] * scale

    linear = array("h")
    for value in mix:
        rounded = round(value)
        if not -32768 <= rounded <= 32767:
            raise ValueError("ReelCue mix clips; lower the cue gain or dialogue level")
        linear.append(rounded)
    if sys.byteorder != "little":
        linear.byteswap()
    buf = BytesIO()
    with wave.open(buf, "wb") as dest:
        dest.setparams((2, 2, rate, total, "NONE", "not compressed"))
        dest.writeframes(linear.tobytes())
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("job", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--stem", action="append", nargs=2, required=True, metavar=("CUE", "WAV"))
    ap.add_argument("--voice", type=Path, help="Optional pre-aligned full-length dialogue WAV")
    ap.add_argument("--sample-rate", type=int, choices=RATES, default=48000)
    args = ap.parse_args(argv)
    try:
        with _open_regular(args.job) as src:
            raw = src.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("ReelCue JSON is too large")
        stems = dict(args.stem)
        if len(stems) != len(args.stem):
            raise ValueError("Specify each cue WAV once")
        result = render(json.loads(raw), stems, args.sample_rate, args.voice)
        with args.output.open("xb") as dest:
            dest.write(result)
    except (ValueError, TypeError, OverflowError, OSError, EOFError, wave.Error) as e:
        ap.exit(2, f"ReelCue: {e}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
