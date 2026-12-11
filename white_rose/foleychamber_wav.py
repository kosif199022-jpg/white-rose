"""Render declared Foley scenes as stereo PCM from supplied mono PCM clips."""

import argparse
from array import array
from io import BytesIO
import json
from pathlib import Path
import stat
import sys
import wave

from .foleychamber import _num, foleychamber_compile

RATES = (8000, 16000, 22050, 24000, 32000, 44100, 48000)
MAX_SECONDS = 30
MAX_CUES = 32
MAX_WORK = 3_000_000
_FATAL = (
    "bad_chamber", "bad_sources", "bad_keyframes", "duplicate_sources",
    "duplicate_cues", "unknown_sources", "invalid_cues", "timeline_outside",
    "out_of_chamber",
)


def _open_regular(path):
    path = Path(path)
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f"Expected a regular file: {path.name}")
    return path.open("rb")


def _pcm(path, rate, limit):
    with _open_regular(path) as binary, wave.open(binary, "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, rate):
            raise ValueError("Foley stems must be mono PCM16 at the output sample rate")
        count = wav.getnframes()
        if not 0 < count <= limit:
            raise ValueError("Foley stem must fit its declared cue without trimming")
        data = wav.readframes(count)
    if len(data) != count * 2:
        raise ValueError("Truncated Foley stem")
    samples = array("h")
    samples.frombytes(data)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def _motion(samples, when, index):
    while index + 1 < len(samples) - 1 and when >= samples[index+1]["t"]:
        index += 1
    a, b = samples[index:index+2]
    span = b["t"] - a["t"]
    blend = min(1, max(0, (when - a["t"]) / span)) if span else 0
    left, right, door = (a[key] + blend * (b[key]-a[key]) for key in ("left", "right", "door"))
    return index, left, right, door


def render(job, assets, rate=48000):
    """Return WAV bytes; fail rather than clipping, trimming or resampling."""
    if type(rate) is not int or rate not in RATES:
        raise ValueError("Unsupported Foley sample rate")
    if not isinstance(job, dict) or not isinstance(assets, dict):
        raise ValueError("Foley needs a scene and source-to-WAV mapping")
    duration = _num(job.get("duration_s"), "duration_s")
    if not 0 < duration <= MAX_SECONDS:
        raise ValueError("Foley WAV supports scenes up to 30 seconds")
    cues = job.get("cues")
    if not isinstance(cues, list) or not 1 <= len(cues) <= MAX_CUES:
        raise ValueError("Foley WAV needs 1–32 declared cues")
    for field in ("sources", "captions"):
        entries = job.get(field)
        if entries is not None and (not isinstance(entries, list) or len(entries) > 128):
            raise ValueError(f"Foley WAV permits up to 128 {field}")
    for cue in cues:
        if not isinstance(cue, dict) or not 0 < _num(
                cue.get("duration_s"), "cue duration_s") <= duration:
            raise ValueError("Cue duration must fit the scene")
        keys = cue.get("keyframes")
        if not isinstance(keys, list) or not 1 <= len(keys) <= 128:
            raise ValueError("Foley cue needs 1–128 positional keyframes")
    rendered = foleychamber_compile(
        job.get("title"), job.get("sources"), cues, duration,
        fps=job.get("fps", 24), chamber=job.get("chamber"), captions=job.get("captions"),
    )
    if any(rendered["stats"][key] for key in _FATAL):
        raise ValueError("Invalid Foley scene: " + ", ".join(
            key for key in _FATAL if rendered["stats"][key]))
    rows = rendered["cues"]
    if set(assets) != {row["source"] for row in rows}:
        raise ValueError("Supply exactly one mono WAV path per used source")

    total = round(duration * rate)
    if total < 1:
        raise ValueError("Foley output needs at least one sample")
    stems, takes, work = {}, [], 0
    for row in rows:
        start, end = (round(row[k] * rate) for k in ("start_s", "end_s"))
        source = row["source"]
        if source not in stems:
            stems[source] = _pcm(assets[source], rate, end-start)
        pcm = stems[source]
        if len(pcm) > end-start:
            raise ValueError("Foley stem must fit its declared cue without trimming")
        taps = [(round(t["delay_s"] * rate), t["gain"])
                for t in row["echo_taps"] if t["gain"] > 0]
        if any(delay < 1 for delay, _ in taps):
            raise ValueError("Echo delay is shorter than one sample")
        if start + len(pcm) + max((delay for delay, _ in taps), default=0) > total:
            raise ValueError("Foley audio or echo would extend beyond the scene")
        work += len(pcm) * (1 + len(taps))
        if work > MAX_WORK:
            raise ValueError("Foley scene exceeds the local render budget")
        takes.append((row, start, pcm, taps))

    mix = array("d", [0.0]) * (total * 2)
    for row, start, pcm, taps in takes:
        samples = row["samples"]
        index = 0
        for i, sample in enumerate(pcm):
            if sample == 0:
                continue
            index, left, right, door = _motion(samples, (start+i)/rate, index)
            frame = 2*(start+i)
            l, r = sample * left, sample * right
            mix[frame] += l
            mix[frame+1] += r
            for delay, gain in taps:
                target = frame + 2*delay
                reflection = gain * (1 - .5*door)
                mix[target] += l * reflection
                mix[target+1] += r * reflection

    linear = array("h")
    for value in mix:
        value = round(value)
        if not -32768 <= value <= 32767:
            raise ValueError("Foley mix clips; lower source or cue gain")
        linear.append(value)
    if sys.byteorder != "little":
        linear.byteswap()
    buf = BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((2, 2, rate, total, "NONE", "not compressed"))
        wav.writeframes(linear.tobytes())
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scene", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--sample-rate", type=int, choices=RATES, default=48000)
    ap.add_argument("--asset", action="append", nargs=2, metavar=("SOURCE", "WAV"), required=True)
    args = ap.parse_args(argv)
    try:
        with _open_regular(args.scene) as f:
            raw = f.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("Foley scene JSON is too large")
        job = json.loads(raw)
        if not isinstance(job, dict):
            raise ValueError("Foley scene must be a JSON object")
        assets = dict(args.asset)
        if len(assets) != len(args.asset):
            raise ValueError("Each source must have one asset")
        result = render(job, assets, args.sample_rate)
        with args.output.open("xb") as f:
            f.write(result)
    except (ValueError, TypeError, OverflowError, OSError, wave.Error, EOFError) as e:
        ap.exit(2, f"Foley: {e}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
