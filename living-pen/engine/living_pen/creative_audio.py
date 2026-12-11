"""Bounded local music analysis; attach beat markers to an optional Pen scene."""

import argparse
import copy
import json
import math
from pathlib import Path
import stat

import numpy as np


AUDIO_VERSION = "0.11.0"
MAX_AUDIO = 128 * 1024 * 1024
MAX_SECONDS = 300
ANALYSIS_RATE = 22050
HOP = 256
FORMATS = {"WAV", "WAVEX", "AIFF", "FLAC", "OGG", "MP3"}


def local_file(path, maximum):
    path = Path(path)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= maximum:
        raise ValueError("input must be a nonempty regular local file within its size limit")
    return path


def modules():
    try:
        import librosa
        import soundfile
    except ImportError as exc:
        raise RuntimeError("optional audio profile requires librosa==0.11.0 and SoundFile") from exc
    if librosa.__version__ != AUDIO_VERSION:
        raise RuntimeError("this audio integration was verified with librosa==0.11.0")
    return librosa, soundfile


def read_audio(path, sf):
    path = local_file(path, MAX_AUDIO)
    with sf.SoundFile(path) as stream:
        rate, frames, channels = stream.samplerate, stream.frames, stream.channels
        if stream.format not in FORMATS:
            raise ValueError("supported formats: WAV, AIFF, FLAC, Ogg, MP3")
        if channels not in (1, 2) or not 8000 <= rate <= 96000:
            raise ValueError("audio must be mono or stereo at 8–96 kHz")
        if not rate // 2 <= frames <= rate * MAX_SECONDS:
            raise ValueError("audio duration must be 0.5–300 seconds")
        samples = stream.read(frames, dtype="float32", always_2d=True)
        if samples.shape != (frames, channels) or not np.isfinite(samples).all():
            raise ValueError("invalid decoded audio sample data")
    return samples, rate, frames


def analyse_audio(path, fps=24):
    if type(fps) is not int or not 1 <= fps <= 120:
        raise ValueError("fps must be an integer in the range 1–120")
    librosa, sf = modules()
    samples, rate, frames = read_audio(path, sf)
    # Track the maximum spectral onset over channels. A mono sum could
    # cancel opposite-phase stereo signals and falsely classify them silent.
    signals = samples.T
    if rate != ANALYSIS_RATE:
        signals = librosa.resample(signals, orig_sr=rate, target_sr=ANALYSIS_RATE,
                                   res_type="soxr_hq", axis=-1)
    duration = frames / rate
    beat_frames = []
    tempo = 0.0
    if np.max(np.abs(signals)) > 1e-7:
        onsets = librosa.onset.onset_strength(y=signals, sr=ANALYSIS_RATE, hop_length=HOP)
        onset = np.max(onsets, axis=0)
        raw_tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=ANALYSIS_RATE,
                                                    hop_length=HOP, sparse=True)
        times = librosa.frames_to_time(beats, sr=ANALYSIS_RATE, hop_length=HOP)
        beat_frames = [(int(k), float(t)) for k, t in zip(beats, times) if 0 <= t < duration]
        if beat_frames:
            tempo = float(np.asarray(raw_tempo).reshape(-1)[0])
    if not math.isfinite(tempo) or tempo < 0:
        raise ValueError("invalid tempo returned by librosa")
    frame_count = math.ceil(frames * fps / rate)
    markers = []
    for audio_frame, seconds in beat_frames:
        target = min(frame_count-1, math.floor(seconds * fps + .5))
        if not markers or target > markers[-1]["frame"]:
            markers.append({"frame": target, "seconds": round(seconds, 6), "onset_frame": audio_frame})
    return {
        "schema": "living-pen.beat-timeline.v1", "engine": "librosa", "engine_version": AUDIO_VERSION,
        "fps": fps, "frames": frame_count, "duration_seconds": round(duration, 6),
        "analysis_sample_rate": ANALYSIS_RATE, "analysis_hop_samples": HOP,
        "estimated_bpm": round(tempo, 3), "beats": markers,
        "status": "estimated" if markers else "no_beats_detected",
    }


def apply_reveals(scene, timeline):
    """Schedule currently untimed strokes; never replace an authored reveal."""
    from .unified_scene import LivingPenScene

    parsed = LivingPenScene(scene)
    if parsed.fps != timeline["fps"]:
        raise ValueError("scene fps must match the beat timeline fps")
    cuts = [item["frame"] for item in timeline["beats"] if 0 <= item["frame"] < parsed.n]
    windows = [(a,b) for a,b in zip(cuts,cuts[1:]) if b > a]
    out = copy.deepcopy(scene)
    pending = [r for layer in out["layers"] for r in layer["strokes"] if "reveal" not in r]
    if len(windows) < len(pending):
        raise ValueError("not enough consecutive beats within the scene for untimed strokes")
    for row, (a,b) in zip(pending, windows):
        row["reveal"] = [a,b]
    LivingPenScene(out)
    return out


def _handle(args):
    try:
        if args.out and not args.approve_write:
            raise PermissionError("writing a beat report requires --approve-write")
        result = analyse_audio(args.audio, args.fps)
        if args.scene:
            path = local_file(args.scene, 2 * 1024 * 1024)
            result["reveal_scene"] = apply_reveals(json.loads(path.read_text(encoding="utf-8")), result)
        encoded = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        if args.out:
            with args.out.open("x", encoding="utf-8") as handle:
                handle.write(encoded)
        else:
            print(encoded, end="")
        return 0
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 3 if isinstance(exc, PermissionError) else 1


def register(actions):
    p = actions.add_parser("creative-beats", help="estimate beats in local audio and schedule Pen strokes")
    p.add_argument("audio", type=Path)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--scene", type=Path, help="optional Pen scene for beat-aligned reveals")
    p.add_argument("--out", type=Path, help="new JSON report file; omit for stdout")
    p.add_argument("--approve-write", action="store_true")
    p.set_defaults(ext_func=_handle)
