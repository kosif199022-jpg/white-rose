#!/usr/bin/env python3
"""FFmpeg lesson demo — original code written for the Living Pen lesson.

What it proves, end to end, with the local ffmpeg 8.1.2:
  1. ffprobe: read a file's streams/codecs/duration as JSON.
  2. Generate a synthetic source (lavfi testsrc2 + sine tone) — no camera needed.
  3. Encode a 9:16 vertical "reel" clip: scale + crop, drawtext title,
     fade in/out (video + audio), libx264 CRF 23, yuv420p, AAC 128k,
     +faststart for web playback.
  4. Render Arabic text the RIGHT way: Pillow/raqm -> transparent PNG ->
     overlay (drawtext cannot shape Arabic — it draws unjoined glyphs).
  5. Frame extraction (thumbnail at t=2s).
  6. Trim two segments and join them with the concat demuxer.
  7. EBU R128 loudness: two-pass loudnorm to I=-16 LUFS, then re-measure
     to verify the result.

Run:  python3 ffmpeg_video_demo.py
Outputs land in ./ffmpeg-demo-out/ next to this script.
No FFmpeg source code is copied here — only its command-line interface
is exercised, exactly as a user would from a shell.
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ffmpeg-demo-out")
os.makedirs(OUT, exist_ok=True)

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"

FONT_LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ARABIC = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"


def run(cmd, what):
    """Run a command, print it, fail loudly on error."""
    print(f"\n$ {' '.join(cmd)}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-3000:])
        raise SystemExit(f"FAILED: {what} (exit {r.returncode})")
    return r


def probe(path):
    """Return ffprobe's JSON for a file."""
    r = run([FFPROBE, "-v", "quiet", "-print_format", "json",
             "-show_format", "-show_streams", path], f"probe {path}")
    return json.loads(r.stdout)


def stream(info, kind):
    return next(s for s in info["streams"] if s["codec_type"] == kind)


def duration(info):
    return float(info["format"]["duration"])


def approx(a, b, tol=0.35):
    assert abs(a - b) <= tol, f"duration {a} not within {tol}s of {b}"


def main():
    src = os.path.join(OUT, "source.mp4")

    # -- 1. Synthetic source: 6 s, 1280x720 landscape, 30 fps, 440 Hz tone --
    run([FFMPEG, "-y", "-v", "error",
         "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=6",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
         "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", src], "make source")
    info = probe(src)
    v, a = stream(info, "video"), stream(info, "audio")
    print(f"probe source: video={v['codec_name']} {v['width']}x{v['height']} "
          f"{v['r_frame_rate']} pix_fmt={v['pix_fmt']} | "
          f"audio={a['codec_name']} {a['sample_rate']} Hz | "
          f"duration={duration(info):.2f}s")
    assert v["codec_name"] == "h264" and a["codec_name"] == "aac"
    approx(duration(info), 6.0)

    # -- 2. Arabic title card via Pillow/raqm (the correct path for Arabic) --
    from PIL import Image, ImageDraw, ImageFont
    card = os.path.join(OUT, "title-ar.png")
    img = Image.new("RGBA", (720, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = ImageFont.truetype(FONT_ARABIC, 90)
    d.text((360, 100), "القلم الحي", fill=(255, 215, 0, 255),
           font=fnt, anchor="mm", direction="rtl", language="ar")
    img.save(card)
    print(f"saved Arabic title card (raqm-shaped): {card}")

    # -- 3. The reel: 720x1280 vertical, title overlays, fades, delivery encode --
    reel = os.path.join(OUT, "reel.mp4")
    vf = (
        "scale=720:1280:force_original_aspect_ratio=increase,"
        "crop=720:1280,"
        "drawtext=fontfile={font}:text='Living Pen':fontsize=64:"
        "fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=110,"
        "fade=t=in:st=0:d=0.5,fade=t=out:st=5.5:d=0.5,format=yuv420p"
    ).format(font=FONT_LATIN)
    # overlay the shaped Arabic PNG at the bottom, fading with the video
    fc = f"[0:v]{vf}[v];[v][1:v]overlay=(W-w)/2:H-260[vout]"
    run([FFMPEG, "-y", "-v", "error", "-i", src, "-i", card,
         "-filter_complex", fc,
         "-map", "[vout]", "-map", "0:a",
         "-af", "afade=t=in:st=0:d=0.5,afade=t=out:st=5.5:d=0.5",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
         "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", "-shortest", reel], "make reel")
    info = probe(reel)
    v = stream(info, "video")
    print(f"probe reel: {v['codec_name']} {v['width']}x{v['height']} "
          f"pix_fmt={v['pix_fmt']} duration={duration(info):.2f}s "
          f"audio={stream(info, 'audio')['codec_name']}")
    assert (v["width"], v["height"]) == (720, 1280)
    assert v["pix_fmt"] == "yuv420p"
    approx(duration(info), 6.0)

    # -- 4. Frame extraction: thumbnail at t = 2 s --
    thumb = os.path.join(OUT, "thumb.png")
    run([FFMPEG, "-y", "-v", "error", "-ss", "2", "-i", reel,
         "-frames:v", "1", thumb], "extract thumbnail")
    assert os.path.getsize(thumb) > 1000, "thumbnail suspiciously small"
    print(f"thumbnail: {thumb} ({os.path.getsize(thumb)} bytes)")

    # -- 5. Trim two 3 s segments, join with the concat demuxer --
    seg1 = os.path.join(OUT, "seg1.mp4")
    seg2 = os.path.join(OUT, "seg2.mp4")
    for seg, ss in ((seg1, "0"), (seg2, "3")):
        run([FFMPEG, "-y", "-v", "error", "-ss", ss, "-i", reel, "-t", "3",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", seg],
            f"trim segment {ss}")
    lst = os.path.join(OUT, "concat.txt")
    with open(lst, "w") as fh:
        fh.write(f"file '{seg1}'\nfile '{seg2}'\n")
    joined = os.path.join(OUT, "joined.mp4")
    run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", lst, "-c", "copy", joined], "concat segments")
    approx(duration(probe(joined)), 6.0)
    print(f"concat: 3s + 3s -> {duration(probe(joined)):.2f}s joined.mp4")

    # -- 6. Loudness: two-pass EBU R128 loudnorm to I=-16 LUFS --
    # Pass 1: measure (JSON is printed to stderr).
    r = run([FFMPEG, "-v", "info", "-i", src, "-vn",
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
             "-f", "null", "-"], "loudnorm measure")
    blob = r.stderr[r.stderr.index("{"):r.stderr.rindex("}") + 1]
    m = json.loads(blob)
    print("loudnorm pass 1 measured:", {k: m[k] for k in
          ("input_i", "input_tp", "input_lra", "input_thresh",
           "target_offset")})
    # Pass 2: linear normalize using the measured values.
    norm = os.path.join(OUT, "norm.m4a")
    af = ("loudnorm=I=-16:TP=-1.5:LRA=11:"
          f"measured_I={m['input_i']}:measured_LRA={m['input_lra']}:"
          f"measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true")
    run([FFMPEG, "-y", "-v", "error", "-i", src, "-vn",
         "-af", af, "-c:a", "aac", "-b:a", "128k", norm],
        "loudnorm normalize")
    # Verify: measure the normalized file.
    r = run([FFMPEG, "-v", "info", "-i", norm, "-vn",
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
             "-f", "null", "-"], "loudnorm verify")
    blob = r.stderr[r.stderr.index("{"):r.stderr.rindex("}") + 1]
    m2 = json.loads(blob)
    print(f"loudnorm verify: input_i={m2['input_i']} LUFS "
          f"(target -16), input_tp={m2['input_tp']} dBTP (limit -1.5)")
    assert abs(float(m2["input_i"]) - (-16.0)) <= 1.0, "loudness off target"
    assert float(m2["input_tp"]) <= -1.0, "true peak too hot"

    print("\nALL CHECKS PASSED")
    print("outputs in:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
