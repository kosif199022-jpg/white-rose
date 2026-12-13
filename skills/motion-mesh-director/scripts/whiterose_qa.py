"""White Rose cadence + temporal review, bundled for StarParcel (owner's own code).
Ported verbatim in logic from kosif199022-jpg/white-rose @ 29a171e42fd5e4d9327347a3b229c23547d2e82a:
white_rose/video_cadence.py (check) and white_rose/temporal_review.py (review, decode).
Set WHITE_ROSE=/path/to/white-rose to run the live package instead (qa_director.py).
"""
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


import math
from pathlib import Path
import re
import subprocess
import tempfile


def difference(a, b):
    return sum(abs(x-y) for x, y in zip(a, b)) / len(a)


def review(samples, hold=0.5, planned_cuts=(), *, chroma=False):
    """Stream (PTS, gray or planar YUV444 bytes) pairs in display order."""
    if not math.isfinite(hold) or hold <= 0:
        raise ValueError("hold must be finite and positive")
    if type(chroma) is not bool:
        raise ValueError("chroma must be a boolean")
    if (not isinstance(planned_cuts, (list, tuple)) or len(planned_cuts) > 1000
            or any(type(n) is not int or not 1 <= n < 24000 for n in planned_cuts)):
        raise ValueError("planned cuts must be positive frame indices")
    planned_cuts = set(planned_cuts)
    events = []
    cuts = []
    older = previous = None
    pending = still = anchor = None
    count = 0
    peak = 0.0
    peak_chroma = 0.0

    def plane_deltas(a, b):
        return [difference(left, right) for left, right in zip(a, b)]

    def fraction_changed(a, b, threshold):
        return sum(abs(x-y) >= threshold for x, y in zip(a, b)) * 4 >= len(a)

    def emit(kind, point, end):
        events.append(dict(kind=kind, frame=point[0], seconds=round(point[1], 6),
                           last_frame=end[0], last_seconds=round(end[1], 6)))

    def finish(end):
        if still is not None and end[1] - still[1] >= hold - 1e-9:
            emit("possible_freeze", still, end)

    for i, (pts, sample) in enumerate(samples):
        if i >= 24000:
            raise ValueError("at most 24000 frames are supported")
        if not sample or not math.isfinite(pts) or (chroma and len(sample) % 3):
            raise ValueError("invalid sample")
        n = len(sample)//3 if chroma else len(sample)
        frame = tuple(sample[j:j+n] for j in range(0, len(sample), n))
        if not i:
            start = pts
        point = (i, pts-start)
        count += 1
        if previous is not None:
            if point[1] <= last[1] or n != len(previous[0]):
                raise ValueError("inconsistent timestamps or dimensions")
            deltas = plane_deltas(previous, frame)
            delta = deltas[0]
            peak = max(peak, delta)
            if chroma:
                peak_chroma = max(peak_chroma, *deltas[1:])
            if still is not None and (max(deltas) > 0.8 or max(plane_deltas(anchor, frame)) > 1.25):
                finish(last)
                still = anchor = None
            if still is None and max(deltas) <= 0.8:
                still, anchor = last, previous
            if (pending is not None and delta >= 30
                    and max(plane_deltas(older, frame)) <= 8
                    and abs(sum(previous[0])-sum(frame[0])) >= 24*n):
                emit("single_frame_flash", pending[0], pending[0])
                pending = None
            else:
                if pending is not None:
                    cuts.append(pending)
                # A change can be clear in part of a dark frame long before its
                # whole-frame mean reaches 30 grayscale levels.
                scores = [d for d, a, b, threshold in zip(
                    deltas, previous, frame, (12, 18, 18)
                ) if d >= threshold and fraction_changed(a, b, 20 if threshold == 12 else 24)]
                pending = (point, max(scores)) if scores else None
        older, previous, last = previous, frame, point
    if count < 2:
        raise ValueError("need at least two frames")
    finish(last)
    if pending is not None:
        cuts.append(pending)
    if any(n >= count for n in planned_cuts):
        raise ValueError("planned cut lies outside the decoded clip")
    groups = []
    for point, score in cuts:
        if not groups or point[0] != groups[-1][-1][0][0]+1:
            groups.append([])
        groups[-1].append((point, score))
    detected = set()
    for group in groups:
        point, _ = max(group, key=lambda pair: pair[1])
        detected.add(point[0])
        kind = "planned_cut_detected" if point[0] in planned_cuts else "possible_cut"
        emit(kind, point, point)
    report = dict(frames=count, last_seconds=last[1], peak_mean_delta=round(peak, 3),
                  events=sorted(events, key=lambda e: e["frame"]),
                  planned_cuts_not_detected=sorted(planned_cuts-detected),
                  visual_review_required=True)
    if chroma:
        report["peak_chroma_delta"] = round(peak_chroma, 3)
    return report


def decode(path, *, chroma=False):
    source = Path(path).resolve(strict=True)
    if not source.is_file() or not 0 < source.stat().st_size <= 1 << 30:
        raise ValueError("local video up to 1 GiB required")
    # Read actual presentation timestamps, including variable frame rates.
    sample_filter = ("scale=64:64:flags=area:out_range=full,format=yuv444p"
                     if chroma else "scale=64:64:flags=area,format=gray")
    frame_bytes = 12288 if chroma else 4096
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-xerror", "-protocol_whitelist",
            "file", "-format_whitelist", "mov,matroska,webm", "-i", str(source), "-map", "0:v:0", "-vf",
            sample_filter + ",showinfo", "-fps_mode", "passthrough",
            "-frames:v", "24001", "-f", "rawvideo", "-"]
    with tempfile.TemporaryFile() as log, tempfile.TemporaryFile() as raw:
        result = subprocess.run(args, stdout=raw, stderr=log, timeout=300)
        if result.returncode:
            raise ValueError("FFmpeg decode failed")
        raw.seek(0)
        log.seek(0)
        unit = None
        for line in log:
            if b"Parsed_showinfo_" not in line:
                continue
            match = re.search(rb'config in time_base: (\d+)/(\d+)', line)
            if match:
                value = int(match[1])/int(match[2])
                if unit is not None and unit != value:
                    raise ValueError("changed decoder time base")
                unit = value
            stamp = re.search(rb'\bn:\s*\d+\s+pts:\s*(-?\d+)', line)
            if stamp:
                if unit is None:
                    raise ValueError("missing decoder time base")
                frame = raw.read(frame_bytes)
                if len(frame) != frame_bytes:
                    raise ValueError("missing frame")
                yield int(stamp[1])*unit, frame
        if raw.read(1):
            raise ValueError("missing timestamp")


