"""مراجعة زمنية اختيارية بعد الرندر. Source baseline a5ddc5f85c7c0f2d062fc0e1e09bf757fd5208f4.
Original implementation, synthetic tests only. Python 3.10+ stdlib and existing
FFmpeg CLI (tested 7.1.6, https://ffmpeg.org, LGPL/GPL per build, not bundled).
Run python -m white_rose.temporal_review movie.mp4 --hold 0.5
Use permitted local media. Output JSON, zero-based frames, seconds from first PTS.
Review hints only: intentional holds/flashes, small motion and chroma-only
changes require human inspection. Accept when synthetic regression tests pass.
"""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile


def difference(a, b):
    return sum(abs(x-y) for x, y in zip(a, b)) / len(a)


def review(samples, hold=0.5):
    """Stream (presentation time, gray bytes) pairs in display order."""
    if not math.isfinite(hold) or hold <= 0:
        raise ValueError("hold must be finite and positive")
    events = []
    older = previous = None
    pending = still = None
    count = 0
    peak = 0.0

    def emit(kind, point, end):
        events.append(dict(kind=kind, frame=point[0], seconds=round(point[1], 6),
                           last_frame=end[0], last_seconds=round(end[1], 6)))

    def finish(end):
        if still is not None and end[1] - still[1] >= hold - 1e-9:
            emit("possible_freeze", still, end)

    for i, (pts, frame) in enumerate(samples):
        if not frame or not math.isfinite(pts):
            raise ValueError("invalid sample")
        if not i:
            start = pts
        point = (i, pts-start)
        count += 1
        if previous is not None:
            if point[1] <= last[1] or len(frame) != len(previous):
                raise ValueError("inconsistent timestamps or dimensions")
            delta = difference(previous, frame)
            peak = max(peak, delta)
            if delta <= 0.8:
                if still is None:
                    still = last
            else:
                finish(last)
                still = None
            if (pending is not None and delta >= 30
                    and difference(older, frame) <= 8
                    and abs(sum(previous)-sum(frame)) >= 24*len(frame)):
                emit("single_frame_flash", pending, pending)
                pending = None
            else:
                if pending is not None:
                    emit("possible_cut", pending, pending)
                pending = point if delta >= 30 else None
        older, previous, last = previous, frame, point
    if count < 2:
        raise ValueError("need at least two frames")
    finish(last)
    if pending is not None:
        emit("possible_cut", pending, pending)
    return dict(frames=count, last_seconds=last[1], peak_mean_delta=round(peak, 3),
                events=sorted(events, key=lambda e: e["frame"]), visual_review_required=True)


def decode(path):
    source = Path(path).resolve(strict=True)
    if not source.is_file():
        raise ValueError("local file required")
    # Read actual presentation timestamps, including variable frame rates.
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-xerror", "-protocol_whitelist",
            "file", "-i", str(source), "-map", "0:v:0", "-vf",
            "scale=64:64:flags=area,format=gray,showinfo", "-fps_mode", "passthrough",
            "-f", "rawvideo", "-"]
    with tempfile.TemporaryFile() as log, tempfile.TemporaryFile() as raw:
        result = subprocess.run(args, stdout=raw, stderr=log, timeout=300)
        if result.returncode:
            raise ValueError("FFmpeg decode failed")
        raw.seek(0)
        log.seek(0)
        for line in log:
            if b"Parsed_showinfo_" not in line:
                continue
            match = re.search(rb'config in time_base: (\d+)/(\d+)', line)
            if match:
                unit = int(match[1])/int(match[2])
            stamp = re.search(rb'\bn:\s*\d+\s+pts:\s*(-?\d+)', line)
            if stamp:
                frame = raw.read(4096)
                if len(frame) != 4096:
                    raise ValueError("missing frame")
                yield int(stamp[1])*unit, frame
        if raw.read(1):
            raise ValueError("missing timestamp")


def analyze(path, hold=0.5):
    return review(decode(path), hold)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--hold", type=float, default=0.5)
    options = parser.parse_args()
    print(json.dumps(analyze(options.path, options.hold), indent=2))


def handle(payload):
    return analyze(payload["path"], payload.get("hold", 0.5))


HANDLERS = {"video.temporal_review": handle}
INFO = {"video.temporal_review": ("راجع كل إطار بعد الرندر وحدد الومضات والثبات والقطعات المحتملة عبر FFmpeg", "path, hold?")}
