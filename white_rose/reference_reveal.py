"""Paint-on reveal from a local PNG; preserve each pixel on the finished canvas."""
import hashlib
import math
from pathlib import Path
import tempfile

from .local_edit import run_tool

PAPER = (248, 243, 233, 255)


def render(source, output, *, fps, frames, ff):
    try:
        from PIL import Image, UnidentifiedImageError
    except ImportError as error:
        raise ValueError("reference reveal requires Pillow") from error
    output = Path(output)
    try:
        with Image.open(source, formats=["PNG"]) as im:
            width, height = im.size
            if not (64 <= width <= 1080 and 64 <= height <= 1920
                    and width % 2 == height % 2 == 0
                    and frames * width * height <= 80_000_000):
                raise ValueError("reveal needs a bounded, even-sized PNG canvas")
            if getattr(im, "n_frames", 1) != 1:
                raise ValueError("reveal needs a still PNG")
            rgba = im.convert("RGBA")
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as error:
        raise ValueError("reveal source is not a usable PNG") from error
    flat = rgba.getchannel("A").getextrema() != (255, 255)
    target = Image.alpha_composite(Image.new("RGBA", rgba.size, PAPER), rgba).convert("RGB")
    canvas = Image.new("RGB", rgba.size, PAPER[:3])
    row_end = [0] * height
    offsets = [.28 * y / (height - 1) + .025 * math.sin(y * .38)
               + .015 * math.sin(y * .91) for y in range(height)]
    target_bytes = target.tobytes()
    last = None
    changed = 0
    # Let the finished illustration hold for the last 16% of the shot.
    finish = max(1, round((frames - 1) * .84))
    with tempfile.TemporaryDirectory(prefix="reference-reveal-", dir=output.parent) as tmp:
        folder = Path(tmp)
        for i in range(frames):
            t = min(1, i / finish)
            edge = -.05 + 1.40 * (t * t * (3 - 2 * t))
            for y, offset in enumerate(offsets):
                end = min(width, max(0, round((edge - offset) * width)))
                start = row_end[y]
                if end > start:
                    box = (start, y, end, y + 1)
                    canvas.paste(target.crop(box), box)
                    row_end[y] = end
            frame_hash = hashlib.sha256(canvas.tobytes()).digest()
            if last is not None and frame_hash != last:
                changed += 1
            last = frame_hash
            canvas.save(folder / f"frame-{i:03}.png", compress_level=1)
        with Image.open(folder / f"frame-{frames-1:03}.png") as final:
            if final.tobytes() != target_bytes:
                raise ValueError("finished reveal canvas does not match its source")
        run_tool(ff, ["-v", "error", "-nostdin", "-protocol_whitelist", "file",
                     "-f", "image2", "-framerate", str(fps), "-start_number", "0",
                     "-i", str(folder / "frame-%03d.png"), "-frames:v", str(frames),
                     "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                     "-pix_fmt", "yuv420p", "-threads", "2", str(output)], timeout=120)
    return {"source_canvas_pixel_exact": True, "alpha_flattened_to_paper": flat,
            "canvas_sha256": hashlib.sha256(target_bytes).hexdigest(),
            "changing_canvas_frames": changed, "video_is_lossy": True}
