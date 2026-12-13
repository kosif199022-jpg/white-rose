"""Exact remake of a reel that is ONE still photo panned by the camera (measured, not guessed).

    1. m = motion_measure.measure(ref, mask=caption band)  -> still_photo True, pan_px_s
    2. rows = audio_sync.caption_rows(ref, band, row_bands) -> on/full/out/off per word row,
       plus the words read from the crops (same dialect, same tashkeel)
    3. one new image of the cast in the same place and pose (3:4 for pan room)
    4. render(): the same pan, the words typeset (calligraphy) at the source's times,
       the reference's audio copied untouched (-c:a copy)

usage: python3 -m living_pen.song.remake REF.mp4 BG.png ROWS.json OUT.mp4 --approve-write
       [--pan 4.98] [--start-x 230] [--size 84] [--rows-y 900,1040,1180,1320]

ROWS.json: [{"w": "word", "row": 0, "on": 1.2, "full": 1.4, "out": 3.0, "off": 3.3}, ...]
Writes only OUT (refuses to overwrite).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

from PIL import Image

from living_pen import calligraphy
from living_pen.motion_measure import _probe, measure, pan_crop

W, H, FPS = 1080, 1920, 30


def _clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def row_alpha(r, t):
    """Fade in from on to full, hold, fade out from out to off (the source's own envelope)."""
    if t < r["on"] or t > r["off"]:
        return 0.0
    a_in = _clamp((t - r["on"]) / max(.08, r["full"] - r["on"] + .1))
    a_out = _clamp((r["off"] - t) / max(.08, r["off"] - r["out"]))
    return min(a_in, a_out)


def frame(bg, t, rows, sprites, start_x, pan_out, rows_y):
    x = pan_crop(t, start_x, pan_out)
    x = int(round(_clamp(x, 0, bg.width - W)))
    im = bg.crop((x, 0, x + W, H)).convert("RGBA")
    for r in rows:
        a = row_alpha(r, t)
        if a <= 0:
            continue
        s = sprites[r["w"]]
        if a < 1:
            s = Image.fromarray(calligraphy._scale_alpha(s, a))
        im.alpha_composite(s, ((W - s.width) // 2, rows_y[r["row"]] - s.height // 2))
    return im.convert("RGB")


def render(ref, bg_path, rows, out, approved=False, pan=None, start_x=None, size=84, rows_y=(900, 1040, 1180, 1320),
           duration=None):
    if not approved:
        raise PermissionError("approved=True (--approve-write) required")
    if os.path.exists(out):
        raise FileExistsError(out)
    rw, rh, rdur = _probe(ref)
    dur = duration or rdur
    if pan is None:
        pan = measure(ref)["pan_px_s"][0]
    bg = Image.open(bg_path).convert("RGB")
    bg = bg.resize((max(W, round(bg.width * H / bg.height)), H), Image.LANCZOS)
    pan_out = pan * H / rh                              # source px/s -> remake px/s
    if start_x is None:                                 # leave room for the whole pan
        start_x = min(bg.width - W, max(0, pan_out * dur + (bg.width - W - pan_out * dur) / 2))
    sprites = {r["w"]: calligraphy.word_sprite(r["w"], size, fill=(251, 251, 247, 255), stroke=2,
                                               stroke_fill=(0, 0, 0, 140)) for r in rows}
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", ref, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(round(dur * FPS))):
        p.stdin.write(frame(bg, k / FPS, rows, sprites, start_x, pan_out, rows_y).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    return dict(out=out, pan_out_px_s=round(pan_out, 3), start_x=round(start_x, 1), frames=int(round(dur * FPS)))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="living_pen.song.remake")
    ap.add_argument("ref"); ap.add_argument("bg"); ap.add_argument("rows"); ap.add_argument("out")
    ap.add_argument("--approve-write", action="store_true")
    ap.add_argument("--pan", type=float); ap.add_argument("--start-x", type=float)
    ap.add_argument("--size", type=int, default=84)
    ap.add_argument("--rows-y", default="900,1040,1180,1320")
    a = ap.parse_args(argv)
    with open(a.rows, encoding="utf-8") as f:
        rows = json.load(f)
    try:
        r = render(a.ref, a.bg, rows, a.out, a.approve_write, a.pan, a.start_x, a.size,
                   [int(v) for v in a.rows_y.split(",")])
    except (PermissionError, FileExistsError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
