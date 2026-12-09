"""Verify and join local rendered MP4 frame ranges without re-encoding."""
import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from .local_edit import input_file, run_tool
from .production import integer


def _digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _scan(ff, path, fps, count):
    raw = run_tool(ff, ["-v", "error", "-xerror", "-nostdin",
                        "-protocol_whitelist", "file", "-f", "mov", "-threads", "2",
                        "-i", str(path), "-map", "0:v:0", "-an", "-sn", "-dn",
                        "-fps_mode", "passthrough", "-enc_time_base", f"1:{fps}",
                        "-c:v", "rawvideo", "-pix_fmt", "yuv420p", "-threads", "1",
                        "-frames:v", str(count + 1), "-f", "framehash", "-hash", "sha256", "-"],
                   stdout=True, timeout=90)
    hashes = []
    for line in raw.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        row = [cell.strip() for cell in line.split(",")]
        if len(row) != 6 or row[0] != "0" or int(row[2]) != len(hashes) or not re.fullmatch(r"[0-9a-f]{64}", row[5]):
            raise ValueError("shards must have continuous presentation timestamps")
        hashes.append(row[5])
    if len(hashes) != count:
        raise ValueError("declared range does not match decoded frame count")
    return hashes


def _format(fp, path, fps):
    opts = ["-v", "error", "-protocol_whitelist", "file", "-f", "mov",
            "-show_entries", "stream=codec_type,codec_name,width,height,pix_fmt,avg_frame_rate",
            "-of", "json", str(path)]
    streams = json.loads(run_tool(fp, opts, stdout=True))["streams"]
    if (len(streams) != 1 or streams[0].get("codec_type") != "video"
            or streams[0].get("codec_name") != "h264" or streams[0].get("pix_fmt") != "yuv420p"):
        raise ValueError("shards must be video-only H.264 yuv420p MP4s")
    v = streams[0]
    w, h = v.get("width", 0), v.get("height", 0)
    if not (64 <= w <= 1920 and 64 <= h <= 1920 and w * h <= 2073600
            and w % 2 == h % 2 == 0):
        raise ValueError("unsupported shard dimensions")
    rate = v.get("avg_frame_rate", "0/1")
    try:
        same_rate = Fraction(rate) == fps
    except (ValueError, ZeroDivisionError):
        same_rate = False
    if not same_rate:
        raise ValueError("shard frame rate does not match the manifest")
    return w, h


def join(manifest, output):
    manifest = Path(manifest).resolve(strict=True)
    with manifest.open("rb") as file:
        raw = file.read(65537)
    if len(raw) > 65536:
        raise ValueError("shard manifest exceeds 64 KiB")
    cfg = json.loads(raw)
    if not isinstance(cfg, dict) or set(cfg) != {"fps", "shards"}:
        raise ValueError("shard manifest requires fps and shards")
    fps = integer(cfg["fps"], 12, 30)
    rows = cfg["shards"]
    if not isinstance(rows, list) or not 2 <= len(rows) <= 16:
        raise ValueError("expected 2–16 shards")
    fmt = {"file", "start_frame", "end_frame_exclusive", "sha256"}
    last, size, sources = 0, 0, []
    for row in rows:
        if not isinstance(row, dict) or set(row) != fmt:
            raise ValueError("each shard needs a filename, frame range and checksum")
        start, end = (integer(row[k], 0, fps*30)
                      for k in ("start_frame", "end_frame_exclusive"))
        if start != last or end <= start:
            raise ValueError("frame ranges must be contiguous, ordered and start at 0")
        signature = row["sha256"]
        if not isinstance(signature, str) or not re.fullmatch(r"[0-9a-f]{64}", signature):
            raise ValueError("shard checksum must be lowercase SHA-256")
        source = Path(input_file(row["file"], manifest.parent, {".mp4"}))
        if source in sources:
            raise ValueError("shard files must be distinct")
        sources.append(source)
        size += source.stat().st_size
        last = end
    if size > 360_000_000:
        raise ValueError("combined shard size exceeds 360 MB")
    output = Path(output).absolute()
    side = output.with_suffix(".receipt.json")
    if output.suffix.lower() != ".mp4" or any(p.exists() or p.is_symlink() for p in (output, side)):
        raise ValueError("choose a new MP4 output with no existing receipt")
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ff or not fp:
        raise ValueError("FFmpeg and ffprobe are required")
    with tempfile.TemporaryDirectory(prefix=".white-rose-join-", dir=output.parent) as tmp:
        folder = Path(tmp)
        shape, expected, lines = None, [], []
        for i, (row, src) in enumerate(zip(rows, sources)):
            local = folder / f"shard{i:02d}.mp4"
            shutil.copyfile(src, local)
            if _digest(local) != row["sha256"]:
                raise ValueError("shard checksum mismatch")
            info = _format(fp, local, fps)
            if shape is not None and shape != info:
                raise ValueError("all shards must have the same video format")
            shape = info
            expected.extend(_scan(ff, local, fps, row["end_frame_exclusive"] - row["start_frame"]))
            lines.append(f"file {local.name}\n")
        listing, joined = folder / "segments.txt", folder / "joined.mp4"
        listing.write_text("".join(lines), encoding="ascii")
        run_tool(ff, ["-v", "error", "-xerror", "-nostdin", "-protocol_whitelist", "file",
                      "-safe", "1", "-f", "concat", "-i", str(listing), "-map", "0:v:0",
                      "-c:v", "copy", "-movflags", "+faststart", str(joined)], timeout=60)
        if _scan(ff, joined, fps, last) != expected:
            raise ValueError("decoded frame sequence changed during stream-copy join")
        result = {"file": output.name, "frames": last, "fps": fps, "width": shape[0],
                  "height": shape[1], "stream_copy": True, "decoded_frames_exact": True,
                  "frame_sequence_sha256": hashlib.sha256(bytes.fromhex("".join(expected))).hexdigest(),
                  "sha256": _digest(joined), "shards": rows}
        proof = folder / "proof.json"
        proof.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        os.link(proof, side)
        try:
            os.link(joined, output)
        except OSError:
            side.unlink()
            raise
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(join(args.manifest, args.output), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
        p.exit(2, f"White Rose shard join: {e}\n")


if __name__ == "__main__":
    main()
