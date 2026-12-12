"""Measure decoded video presentation cadence independently of average FPS."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess

MAX_FRAMES = 24_000
MAX_FILE = 1 << 30


def _rate(value):
    try:
        r = Fraction(value)
    except (ValueError, TypeError, ZeroDivisionError) as exc:
        raise ValueError("FPS must be an integer or rational") from exc
    if not 1 <= r <= 240 or r.denominator > 100_000:
        raise ValueError("expected FPS outside supported range")
    return r


def check(video, *, fps, expected_frames=None):
    fps = _rate(fps)
    if expected_frames is not None and (type(expected_frames) is not int
                                        or not 2 <= expected_frames <= MAX_FRAMES):
        raise ValueError("invalid expected frame count")
    path = Path(video)
    if not path.is_file() or not 0 < path.stat().st_size <= MAX_FILE:
        raise ValueError("expected a local nonempty video no larger than 1 GiB")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise ValueError("ffprobe is not installed")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-protocol_whitelist", "file",
         "-format_whitelist", "mov,matroska,webm",
         "-select_streams", "v:0", "-show_streams", "-show_frames",
         "-show_entries", "stream=time_base:frame=best_effort_timestamp",
         "-of", "json", str(path.resolve())],
        capture_output=True, timeout=120, check=False,
    )
    if proc.returncode or proc.stderr:
        raise ValueError("ffprobe could not decode the video cleanly")
    data = json.loads(proc.stdout)
    frames = data.get("frames", [])
    streams = data.get("streams", [])
    if len(streams) != 1 or not 2 <= len(frames) <= MAX_FRAMES:
        raise ValueError("expected 2..24000 decoded frames in the first video stream")
    try:
        base = Fraction(streams[0]["time_base"])
    except (KeyError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("missing or invalid stream time base") from exc
    if not 0 < base < 1 / fps:
        raise ValueError("time base too coarse for the requested cadence")
    pts = [frame.get("best_effort_timestamp") for frame in frames]
    if any(type(t) is not int for t in pts):
        raise ValueError("decoded frames need integer presentation timestamps")
    # The first PTS is not necessarily zero. Quantization at both ends of a
    # relative interval can account for a difference of up to one clock tick.
    offsets = [(ts-pts[0])*base - i/fps for i, ts in enumerate(pts)]
    bad = [i for i, offset in enumerate(offsets)
           if abs(offset) > base or (i and pts[i] <= pts[i-1])]
    count_ok = expected_frames is None or len(pts) == expected_frames
    return {
        "fps": str(fps), "time_base": str(base), "decoded_frames": len(pts),
        "first_pts": pts[0], "frame_count_ok": count_ok,
        "cadence_ok": not bad, "ok": count_ok and not bad,
        "max_cadence_error_ms": round(float(max(map(abs, offsets)))*1000, 6),
        "first_bad_frame_indices": bad[:100], "bad_frame_count": len(bad),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--fps", required=True)
    parser.add_argument("--frames", type=int)
    args = parser.parse_args(argv)
    try:
        report = check(args.video, fps=args.fps, expected_frames=args.frames)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
