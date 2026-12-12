"""مراجعة زمنية اختيارية بعد الرندر. Source baseline a5ddc5f85c7c0f2d062fc0e1e09bf757fd5208f4.
Original implementation. Python 3.10+ stdlib and existing
FFmpeg CLI (tested 7.1.6, https://ffmpeg.org, LGPL/GPL per build, not bundled).
Run python -m white_rose.temporal_review movie.mp4 --hold 0.5
Use permitted local media. Output JSON, zero-based frames, seconds from first PTS.
Opt-in --chroma also inspects color planes. Intentional holds/flashes and
subtle changes still require human inspection.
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


def analyze(path, hold=0.5, planned_cuts=(), *, chroma=False, board=None):
    source = Path(path).resolve(strict=True)
    if board is not None:
        from .temporal_board import fingerprint, render
        expected = fingerprint(source)
    report = review(decode(source, chroma=chroma), hold, planned_cuts, chroma=chroma)
    if board is not None:
        report["review_board"] = render(source, board, report, expected=expected)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--hold", type=float, default=0.5)
    parser.add_argument("--planned-cut", action="append", type=int, default=[])
    parser.add_argument("--chroma", action="store_true", help="measure color-only discontinuities")
    parser.add_argument("--board", help="write an offline HTML review board")
    options = parser.parse_args()
    try:
        report = analyze(options.path, options.hold, options.planned_cut, chroma=options.chroma, board=options.board)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(report, indent=2))


def handle(payload):
    return analyze(payload["path"], payload.get("hold", 0.5), payload.get("planned_cuts", ()),
                   chroma=payload.get("chroma", False), board=payload.get("board"))


HANDLERS = {"video.temporal_review": handle}
INFO = {"video.temporal_review": ("راجع كل إطار بعد الرندر وحدد الومضات والثبات والقطعات المحتملة عبر FFmpeg", "path, hold?, planned_cuts?, chroma?, board?")}
