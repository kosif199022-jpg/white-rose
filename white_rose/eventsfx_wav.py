"""Place approved sound variants at the event times scored by White Rose."""

import argparse
from array import array
from io import BytesIO
import json
from pathlib import Path
import sys
import wave

from .eventsfx import (EVENTSFX_DEFAULT_MAX_VOICES, EVENTSFX_SYNC_TOLERANCE_MS,
                       _num, eventsfx_compile)
from .foleychamber_wav import RATES, _open_regular
from .reelcue_wav import _read_stem

_FATAL = ("bad_events", "bad_sounds", "duplicate_events", "duplicate_sounds",
          "no_events", "no_sounds", "strict_cooldown_violations", "sync_off",
          "timeline_outside", "unknown_sounds")
MAX_SECONDS = 60
MAX_EVENT_SAMPLES = 6_000_000


def render(job, assets, rate=48000):
    """Create the event-sound stem as PCM16 stereo (no retiming or detection)."""
    if not isinstance(job, dict) or not isinstance(assets, dict):
        raise ValueError("Supply an EventSFX scene and a (sound ID, variant) asset mapping")
    if type(rate) is not int or rate not in RATES:
        raise ValueError("Unsupported EventSFX sample rate")
    duration = _num(job.get("duration_s"), "duration_s")
    if not 0 < duration <= MAX_SECONDS:
        raise ValueError("EventSFX WAV supports scenes up to 60 seconds")
    for name, limit in (("sounds", 128), ("events", 512), ("captions", 128)):
        value = job.get(name)
        if value is None and name == "captions":
            continue
        if not isinstance(value, list) or len(value) > limit:
            raise ValueError(f"Invalid or too many {name} rows")
    compiled = eventsfx_compile(
        job.get("title"), job["sounds"], job["events"], duration,
        fps=job.get("fps", 24), captions=job.get("captions"),
        max_voices=job.get("max_voices", EVENTSFX_DEFAULT_MAX_VOICES),
        strict_cooldown=job.get("strict_cooldown", False),
        sync_tolerance_ms=job.get("sync_tolerance_ms", EVENTSFX_SYNC_TOLERANCE_MS),
    )
    issues = [k for k in _FATAL if compiled["stats"][k]]
    if issues:
        raise ValueError("Invalid EventSFX scene: " + ", ".join(issues))
    total = round(duration * rate)
    if total < 1:
        raise ValueError("EventSFX output needs at least one sample")
    durations = {row["id"]: round(row["duration_s"] * rate) for row in compiled["sounds"]}
    limits = {row["id"]: row["variations"] for row in compiled["sounds"]}
    for key in assets:
        if (type(key) is not tuple or len(key) != 2 or type(key[0]) is not str
                or type(key[1]) is not int or not 1 <= key[1] <= limits.get(key[0], 0)):
            raise ValueError("Asset IDs and variants must be declared")

    slices, samples, loaded = [], 0, 0
    sizes = {}
    for cue in compiled["track"]:
        sound = cue["sound"]
        key = (sound, cue["variation"])
        start, natural, stop = (round(cue[name] * rate)
                                for name in ("start_s", "end_s", "effective_end_s"))
        if not 0 <= start <= stop <= natural <= total or natural <= start:
            raise ValueError("EventSFX cue must fit the scene and span at least one sample")
        if stop == start:
            continue  # a same-sample preemption has no audible contribution
        if key not in assets:
            raise ValueError(f"Missing selected sound variant: {sound} #{key[1]}")
        size = durations[sound]
        if size < 1:
            raise ValueError("EventSFX source duration must span at least one sample")
        if key not in sizes:
            loaded += size
            sizes[key] = size
        samples += min(size, stop-start)
        if max(loaded, samples) > MAX_EVENT_SAMPLES:
            raise ValueError("EventSFX exceeds the local render budget")
        slices.append((cue, key, start, stop))

    decoded = {}
    mix = array("d", [0.0]) * (2*total)
    for cue, key, start, stop in slices:
        if key not in decoded:
            channels, values = _read_stem(assets[key], rate, sizes[key])
            if channels != 1:
                raise ValueError("EventSFX variants must be mono to use event panning")
            decoded[key] = values
        gain = 10 ** (cue["effective_gain_db"]/20)
        left, right = gain*cue["pan_left"], gain*cue["pan_right"]
        values = decoded[key]
        count = min(stop-start, len(values))
        # Keep onset and stop fixed; soften the edge of a preempted sound only.
        fade = min(round(.005*rate), count-1) if cue["stolen"] and count == stop-start else 0
        for i in range(count):
            ramp = min(1, (count-1-i)/fade) if fade else 1
            frame = 2*(start+i)
            sample = values[i]*ramp
            mix[frame] += sample*left
            mix[frame+1] += sample*right

    linear = array("h")
    for sample in mix:
        rounded = round(sample)
        if not -32768 <= rounded <= 32767:
            raise ValueError("EventSFX mix clips; lower the declared sound gain")
        linear.append(rounded)
    if sys.byteorder != "little":
        linear.byteswap()
    buf = BytesIO()
    with wave.open(buf, "wb") as out:
        out.setparams((2, 2, rate, total, "NONE", "not compressed"))
        out.writeframes(linear.tobytes())
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("job", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--sample-rate", type=int, choices=RATES, default=48000)
    ap.add_argument("--asset", nargs=3, action="append", required=True, metavar=("SOUND", "VARIANT", "WAV"))
    args = ap.parse_args(argv)
    try:
        with _open_regular(args.job) as src:
            raw = src.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("EventSFX JSON is too large")
        assets = {(sid, int(variant)): path for sid, variant, path in args.asset}
        if len(assets) != len(args.asset):
            raise ValueError("Specify each variant once")
        payload = render(json.loads(raw), assets, args.sample_rate)
        with args.output.open("xb") as dst:
            dst.write(payload)
    except (ValueError, TypeError, OverflowError, OSError, EOFError, wave.Error) as exc:
        ap.exit(2, f"EventSFX: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
