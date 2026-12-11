#!/usr/bin/env python3
"""Worked example 3 — a minimal vertical title-cards reel (starter demo).

Renders Arabic lines (one per line in a text file) as gold 1080x1920
title cards with PIL (raqm shaping, bundled Amiri-Bold) and assembles
them into an H.264 MP4 with ffmpeg. Optionally muxes an audio file
with `-c:a copy` (audio is never re-encoded, cut or faded).

Run from the program root:
    python3 examples/make_reel.py
    python3 examples/make_reel.py --lines examples/sample-lines.txt --audio my-audio.m4a --out examples/output/reel.mp4

This is a STARTER DEMO, not the dua-reel pipeline. The real dua
pipeline (private Red Rose repo) needs: the approved footage library,
the reference's own audio, the V69 dua gate, and the owner's avatar
for the outro. This example only proves the text-rendering + ffmpeg
assembly path works on this machine.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H, FPS = 1080, 1920, 30


def font_path() -> Path:
    for cand in (ROOT / "fonts-installed" / "Amiri-Bold.ttf",
                 ROOT / "fonts" / "Amiri-Bold.ttf"):
        if cand.exists():
            return cand
    raise FileNotFoundError("Amiri-Bold.ttf not found — run install.py first.")


def card(line: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    img = Image.new("RGB", (W, H), (24, 8, 12))
    px = img.load()
    for y in range(H):  # vertical burgundy-to-black gradient
        r = int(24 + 30 * (1 - y / H))
        g = int(8 + 10 * (1 - y / H))
        b = int(12 + 14 * (1 - y / H))
        for x in range(0, W, 4):
            px[x, y] = (r, g, b)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(80, 700), (1000, 700)], fill=(212, 175, 55, 255), width=4)
    d.line([(80, 1220), (1000, 1220)], fill=(212, 175, 55, 255), width=4)
    bbox = d.textbbox((0, 0), line, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) / 2 - bbox[0], (H - th) / 2 - bbox[1]), line,
           font=font, fill=(245, 222, 160, 255))
    return img


def main() -> int:
    ap = argparse.ArgumentParser(description="Living Pen minimal reel demo")
    ap.add_argument("--lines", default="examples/sample-lines.txt")
    ap.add_argument("--seconds-per-line", type=float, default=3.0)
    ap.add_argument("--audio", default=None)
    ap.add_argument("--out", default="examples/output/reel.mp4")
    args = ap.parse_args()

    lines = [ln.strip() for ln in Path(ROOT / args.lines).read_text(
        encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        print("no lines in the lines file")
        return 2
    font = ImageFont.truetype(str(font_path()), 110)
    frames_per_line = int(args.seconds_per_line * FPS)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "1080x1920",
           "-framerate", str(FPS), "-i", "-"]
    if args.audio:
        cmd += ["-i", args.audio, "-map", "0:v", "-map", "1:a",
                "-c:a", "copy", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", args.out]
    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for line in lines:
        frame = card(line, font)
        for _ in range(frames_per_line):
            proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0 or not out_path.exists():
        print("ffmpeg failed")
        return 1
    print(f"OK: {out_path} ({len(lines)} cards x {args.seconds_per_line}s, "
          f"{W}x{H}@{FPS}fps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
