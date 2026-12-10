"""Place authored picture cues in a fixed stereo stage. Does not detect events."""
from array import array
from hashlib import sha256
from math import cos, pi, sin
from pathlib import Path
import sys
import wave

from .local_edit import input_file
from .production import integer, num, seq

RATE = 48000
FADE = 240
KEYS = {"file", "frame", "distance_m", "lateral_m", "level_db"}


def _read(path, limit):
    try:
        with wave.open(path, "rb") as wav:
            if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getcomptype()) != (
                    1, 2, RATE, "NONE"):
                raise ValueError("sound_stage requires mono 48 kHz PCM16 WAV cues")
            n = wav.getnframes()
            if not FADE * 2 <= n <= min(limit, RATE * 5):
                raise ValueError("sound_stage cue must last 10 ms–5 s and fit after its sound delay")
            raw = wav.readframes(n)
            if len(raw) != 2*n:
                raise ValueError("truncated sound_stage WAV")
    except (EOFError, wave.Error) as exc:
        raise ValueError("invalid sound_stage WAV") from exc
    return raw


def mix(spec, root, frames, fps, target):
    cues = seq(spec, 1, 12)
    total = round(frames * RATE / fps)
    # Accumulate without integer truncation until all tracks have been summed.
    bus = array("d", [0]) * (2*total)
    receipts = []
    for cue in cues:
        if not isinstance(cue, dict) or cue.keys() != KEYS:
            raise ValueError("sound_stage cue needs file, frame, distance_m, lateral_m and level_db")
        frame = integer(cue["frame"], 0, frames-1)
        distance = num(cue["distance_m"], 1, 200)
        lateral = num(cue["lateral_m"], -distance, distance)
        level = num(cue["level_db"], -60, 0)
        visual_sample = round(frame * RATE / fps)
        delay = round(distance * RATE / 343)
        start = visual_sample + delay
        src = input_file(cue["file"], root, {".wav"})
        raw = _read(src, total-start)
        samples = array("h")
        samples.frombytes(raw)
        if sys.byteorder != "little":
            samples.byteswap()
        pan = lateral / distance
        theta = (pan+1) * pi/4
        gain = 10**(level/20) / distance
        left, right = gain * cos(theta), gain * sin(theta)
        n = len(samples)
        for j, sample in enumerate(samples):
            # A fixed 5 ms ramp avoids discontinuities at the cue edges.
            scale = min(1, j / FADE, (n-1-j) / FADE)
            at = (start+j)*2
            bus[at] += sample * scale * left
            bus[at+1] += sample * scale * right
        receipts.append({
            "file": Path(src).name, "visual_frame": frame, "visual_sample": visual_sample,
            "heard_start_sample": start, "heard_end_sample_exclusive": start+n,
            "delay_samples": delay, "pan": round(pan, 6), "left_gain": round(left, 9),
            "right_gain": round(right, 9), "input_pcm_sha256": sha256(raw).hexdigest(),
        })
    pcm = array("h")
    peak = 0
    for sample in bus:
        value = round(sample)
        if not -32768 <= value <= 32767:
            raise ValueError("sound_stage mix would clip; reduce cue levels")
        peak = max(peak, abs(value))
        pcm.append(value)
    if sys.byteorder != "little":
        pcm.byteswap()
    data = pcm.tobytes()
    with Path(target).open("xb") as out, wave.open(out, "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(data)
    return {"type": "picture_cue_stereo_stage", "channels": 2, "sample_rate": RATE,
            "sample_count": total, "edge_ramp_samples": FADE, "peak_pcm": peak, "events": receipts,
            "mix_pcm_sha256": sha256(data).hexdigest(), "preserves_original_audio_packets": False}
