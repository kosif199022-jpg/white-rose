"""Sample a local video into White Rose's existing moviebarcode contract."""
import argparse
import io
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageStat

from .moviebarcode import moviebarcode_compile, moviebarcode_png_bytes

WIDTH, HEIGHT = 96, 54
FRAME_BYTES = WIDTH * HEIGHT * 3
MAX_SAMPLES = 480
CONTAINERS = "mov,matroska,avi,mpegts"


def sample_video(path, rate=2):
    """Return equal-duration samples on a new zero-based frame grid."""
    if type(rate) is not int or not 1 <= rate <= 8:
        raise ValueError("sample rate must be an integer from 1 to 8")
    source = Path(path).resolve()
    if not source.is_file():
        raise ValueError("select an existing local video file")
    command = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file", "-format_whitelist", CONTAINERS,
        "-threads", "1", "-i", str(source), "-map", "0:V:0",
        "-filter_threads", "1",
        "-vf", f"setpts=PTS-STARTPTS,fps={rate}:eof_action=pass,scale={WIDTH}:{HEIGHT}:flags=area,format=rgb24",
        "-frames:v", str(MAX_SAMPLES + 1), "-threads:v", "1",
        "-c:v", "rawvideo", "-f", "rawvideo", "pipe:1",
    ]
    try:
        result = subprocess.run(command, capture_output=True, timeout=90, check=True)
    except FileNotFoundError as exc:
        raise ValueError("FFmpeg is required to decode the local video") from exc
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise ValueError("could not decode the selected local video within the limits") from exc
    raw = result.stdout
    count, remainder = divmod(len(raw), FRAME_BYTES)
    if remainder or not count:
        raise ValueError("decoder returned no complete video samples")
    if count > MAX_SAMPLES:
        raise ValueError("video exceeds 480 samples; lower the rate or use a shorter clip")
    samples = []
    for i in range(count):
        position = i * FRAME_BYTES
        img = Image.frombytes("RGB", (WIDTH, HEIGHT), raw[position:position + FRAME_BYTES])
        rgb = tuple(round(x) for x in ImageStat.Stat(img).mean)
        samples.append({
            "id": f"frame-{i:04d}", "start_s": i / rate,
            "end_s": (i + 1) / rate, "color": "#%02X%02X%02X" % rgb,
        })
    return samples


def _with_time_ticks(png, duration):
    # The source strip labels were designed for a handful of declared
    # swatches. Dense video samples need an uncluttered time axis.
    with Image.open(io.BytesIO(png)) as original:
        image = original.convert("RGB")
    draw = ImageDraw.Draw(image)
    draw.rectangle((50, 214, 1060, 244), fill=(24, 24, 32))
    for step in range(5):
        x = 50 + 250 * step
        draw.line((x, 216, x, 222), fill=(145, 148, 162))
        draw.text((x, 228), f"{duration * step / 4:g}s",
                  anchor="lt" if step < 4 else "rt", fill=(225, 225, 235))
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def render_video_barcode(path, *, title, rate=2):
    """Return decoded-sample report and RGB PNG. Does not modify the input."""
    samples = sample_video(path, rate=rate)
    duration = len(samples) / rate
    return (
        {
            "sample_grid_fps": rate,
            "sample_dimensions": [WIDTH, HEIGHT],
            "timing": "zero-based decoded sample grid; final bin rounded to grid",
            "color": "mean of each downscaled RGB frame; no scene-boundary detection",
            "barcode": moviebarcode_compile(title, samples, duration),
        },
        _with_time_ticks(moviebarcode_png_bytes(title, samples, duration), duration),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("png", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--title", default="Local video")
    parser.add_argument("--rate", type=int, choices=range(1, 9), default=2)
    args = parser.parse_args(argv)
    outputs = [args.png] + ([args.report] if args.report else [])
    if len({p.resolve() for p in outputs}) != len(outputs) or any(p.exists() for p in outputs):
        parser.error("choose distinct, new output files")
    try:
        report, png = render_video_barcode(args.video, title=args.title, rate=args.rate)
        with args.png.open("xb") as out:
            out.write(png)
        if args.report:
            with args.report.open("x", encoding="utf-8") as out:
                json.dump(report, out, ensure_ascii=False, indent=2)
                out.write("\n")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
