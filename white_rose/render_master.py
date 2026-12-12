"""Encode a silent FFV1 master only from a complete verified PNG checkpoint."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .render_resume import MAX_BYTES, _read_json, check


def _fps(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,6}(?:/[0-9]{1,6})?", value):
        raise ValueError("fps must be an integer or a fraction such as 24000/1001")
    try:
        result = Fraction(value)
    except ZeroDivisionError as exc:
        raise ValueError("fps denominator must be positive") from exc
    if not 1 <= result <= 240:
        raise ValueError("fps must be between 1 and 240")
    return str(result)


def _require_complete(report):
    if report["rerender"]:
        first = report["rerender"][0]
        raise ValueError(f'{len(report["rerender"])} frames need rerender; first: {first["name"]} ({first["reason"]})')


def encode(plan, root, checkpoint, output, fps):
    """Stage and recheck exact inputs, then publish a complete silent master."""
    fps = _fps(fps)
    output = output.absolute()
    if output.suffix.lower() != ".mkv" or output.exists() or output.is_symlink():
        raise ValueError("choose a new .mkv output")
    # Reject incomplete checkpoints before creating an output or calling FFmpeg.
    verified = check(plan, root, checkpoint)
    _require_complete(verified)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg is required on PATH")
    ffmpeg = str(Path(ffmpeg).absolute())
    count = len(verified["reuse"])
    with TemporaryDirectory(prefix="wr-master-", dir=output.parent) as tmp:
        stage = Path(tmp)
        for name in verified["reuse"]:
            src = root / name
            if src.is_symlink() or not src.is_file():
                raise ValueError(f"input changed during staging: {name}")
            with src.open("rb") as inp:
                raw = inp.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise ValueError(f"input changed during staging: {name}")
            if len(raw) < 26 or raw[24] != 8 or raw[25] not in (2, 6):
                raise ValueError(f"expected 8-bit RGB/RGBA PNG input: {name}")
            (stage / name).write_bytes(raw)
        _require_complete(check(plan, stage, checkpoint))
        master = stage / "master.mkv"
        subprocess.run(
            [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror",
             "-framerate", fps, "-start_number", str(verified["plan"]["first_frame"]),
             "-start_number_range", "1", "-i", "frame_%06d.png", "-map", "0:v:0", "-an",
             "-frames:v", str(count), "-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgra", "master.mkv"],
            cwd=stage, check=True, timeout=900,
        )
        # Publish without a partial master or replacement if another job won the race.
        os.link(master, output)
    return {"codec": "ffv1", "fps": fps, "frames": count, "audio": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("frames", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fps", required=True)
    args = parser.parse_args(argv)
    try:
        result = encode(_read_json(args.plan), args.frames, _read_json(args.checkpoint),
                        args.output, args.fps)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
